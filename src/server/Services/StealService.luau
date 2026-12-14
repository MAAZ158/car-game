-- Stealing (design doc sections 5-7): random world spawns (Phase 3) and other players' cars (Phase 4).
-- Every car in workspace.Cars gets one "Steal" prompt (F). Triggering it starts an attempt; the server picks the
-- target zones and checks the presses itself (shared/UnlockBar), so the client can't simply claim hits.
-- Targets ("kind"):
--   spawn:  a world spawn still up for grabs (CarSpawnService).
--   player: another player's car (CarUuid + OwnerUserId). Safe if IsStealable says so. A driven one needs the jack
--           window: slow (trusted speed < JackSpeedThreshold) for JackHoldTime with the thief on foot within JackRange.
--   hot:    a stolen car (Phase 3 HotSpawnCar or a HotPlayerCar). Anyone can steal it again; the original owner
--           doing so gets it back at once.
-- The owner (and the driver) get a StealAlert; the attempt is cancelled if the car speeds up, the thief leaves
-- JackRange or gets in a seat, or the car becomes safe. On success the driver is ejected beside the car, the car turns
-- Hot under the thief, and it's theirs only after delivery to their garage after DealershipLockTime
-- (DealershipService -> DeliverStolen, which moves the record out of the original owner's data, even offline).
-- A Hot car left without its driver for AbandonTime, or whose thief leaves the game, is removed: a stolen player car
-- simply goes back to its owner's garage (it never left their data).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Config = require(ReplicatedStorage.Shared.Config)
local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
local CarReach = require(ReplicatedStorage.Shared.CarReach)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local UnlockBar = require(ReplicatedStorage.Shared.UnlockBar)
local RateLimit = require(ServerScriptService.Util.RateLimit)
local CarSpawnService = require(script.Parent.CarSpawnService)
local DataService = require(script.Parent.DataService)
local DealershipService = require(script.Parent.DealershipService)
local VehicleService = require(script.Parent.VehicleService)
local ProgressService = require(script.Parent.ProgressService)

type Kind = "spawn" | "player" | "hot"
type Attempt = {
	player: Player, model: Model, key: number, kind: Kind, spawn: CarSpawnService.Spawn?, recover: boolean,
	startedAt: number, zones: { number }, width: number, alerted: { Player },
}
-- The owner's record of a player car, kept from the start of an attempt until the car is delivered or returned, so
-- delivery works after the owner has left the game.
type OwnerInfo = { ownerId: number, ownerName: string, uuid: string, record: { [string]: any } }

local StealService = {}
local cfg = Config.Steal
local PING_ALLOWANCE = 0.5 -- seconds; the client's clock starts after the server's, so this only adds slack

local attempts: { [Player]: Attempt } = {}
local unlocking: { [Model]: Player } = {} -- non-spawn cars being broken into (spawns use spawn.unlocking)
local hotCars: { [Model]: { thief: Player, lastDriven: number } } = {}
local ownerInfo: { [Model]: OwnerInfo } = {}
-- CarKey -> os.clock() when the player may retry that car. Keyed by number: Instance keys in a weak table can be
-- collected while the car still exists, which would skip the cooldown.
local cooldowns: { [Player]: { [number]: number } } = {}
local speeds: { [Model]: { pos: Vector3, t: number, speed: number } } = {}
local jack: { [Player]: { [Model]: { since: number, open: boolean } } } = {}
local nextKey = 0

-- Set by ChaseService. OnSteal: after a first steal (kind "spawn" or "player"; re-steals of Hot cars don't call it).
-- CanSteal: returns why this player may not start an unlock on this car (a registered chaser), or nil.
StealService.OnSteal = nil :: ((model: Model, thief: Player, kind: string) -> ())?
StealService.CanSteal = nil :: ((player: Player, model: Model) -> string?)?

local function notify(player: Player?, text: string)
	if player and player.Parent == Players then
		Remotes.Notify:FireClient(player, text)
	end
end

local function rootOf(player: Player): BasePart?
	return player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
end

local function seatOf(model: Model): VehicleSeat?
	return model:FindFirstChildWhichIsA("VehicleSeat", true)
end

local function carName(model: Model): string
	local car = CarCatalog[model:GetAttribute("CarId")]
	return car and car.Name or "car"
end

local function copyRecord(record: { [string]: any }): { [string]: any }
	local copy = table.clone(record)
	copy.Customization = table.clone(record.Customization or {})
	copy.Tuning = table.clone(record.Tuning or {})
	return copy
end

-- The live saved record of a player car (owner in this server), else the copy kept since the steal started.
local function recordOf(model: Model): { [string]: any }?
	local owner = Players:GetPlayerByUserId(model:GetAttribute("OwnerUserId") or 0)
	local data = owner and DataService.GetData(owner)
	local live = data and data.Cars[model:GetAttribute("CarUuid") or ""]
	if live then
		return live
	end
	local info = ownerInfo[model]
	return info and info.record
end

local function kindOf(model: Model): (Kind?, CarSpawnService.Spawn?)
	local spawn = CarSpawnService.GetSpawn(model:GetAttribute("SpawnId"))
	if spawn and spawn.model == model then
		return "spawn", spawn
	elseif model:GetAttribute("State") == "Hot" then
		return "hot", nil
	elseif model:GetAttribute("CarUuid") and model:GetAttribute("OwnerUserId") then
		return "player", nil
	end
	return nil, nil
end

-- The speed the server trusts (studs/s): the smaller of the reported velocity (from the driver's client physics,
-- which a cheater can fake) and the distance the car really moved over the last tick. Faking either one can only
-- make the car look slower, never faster, so a fake velocity can't keep the jack window shut or cancel a steal.
function StealService.TrustedSpeed(model: Model): number
	local s = speeds[model]
	return s and s.speed or 0
end

-- Design doc section 5: whether this car can be stolen right now (the server checks it again at every step).
-- Safe: a beginner car, a car in its owner's dealership (InDealership, set by DealershipService on the owner's plot),
-- a locked (LockedUntil) or protected (ProtectedUntil) car, the owner's chase car (CutsceneCar) and a car held during
-- a chase cutscene (ChaseHold). A Hot car is otherwise always stealable, wherever it is.
function StealService.IsStealable(model: Model): boolean
	if not model.Parent or model:GetAttribute("Listed") or model:GetAttribute("CutsceneCar") or model:GetAttribute("Storing")
		or model:GetAttribute("ChaseHold") or model:GetAttribute("ContractId") then -- a car on a contract, Normal or Hot
		return false
	end
	local kind = kindOf(model)
	if kind == "spawn" or kind == "hot" then
		return true
	elseif kind ~= "player" or model:GetAttribute("InDealership") then
		return false
	end
	local record = recordOf(model)
	local now = os.time()
	return record ~= nil and not record.IsBeginner
		and (record.LockedUntil or 0) <= now and (record.ProtectedUntil or 0) <= now
end

local function jackOpen(player: Player, model: Model): boolean
	local pair = jack[player] and jack[player][model]
	return pair ~= nil and pair.open
end

-- Ends the attempt's bookkeeping and turns the owner's alarm off. failed: start the retry cooldown, and remove a
-- player car that nobody owns any more (its owner left, or took out another car, while it was protected).
local function endAttempt(attempt: Attempt, failed: boolean)
	local player, model = attempt.player, attempt.model
	if attempts[player] == attempt then
		attempts[player] = nil
	end
	if attempt.spawn and attempt.spawn.unlocking == player then
		attempt.spawn.unlocking = nil
	end
	if unlocking[model] == player then
		unlocking[model] = nil
		model:SetAttribute("BeingStolen", nil)
	end
	for _, p in attempt.alerted do
		if p.Parent == Players then
			Remotes.StealAlert:FireClient(p, { active = false })
		end
	end
	if not failed then
		return
	end
	cooldowns[player] = cooldowns[player] or {}
	cooldowns[player][attempt.key] = os.clock() + cfg.RetryCooldown
	-- Lets the client show the countdown on that car's Steal prompt.
	player:SetAttribute("StealCooldownId", model:GetAttribute("CarKey"))
	player:SetAttribute("StealCooldownUntil", workspace:GetServerTimeNow() + cfg.RetryCooldown)
	if attempt.kind == "player" and model.Parent and model:GetAttribute("State") ~= "Hot" then
		local owner = Players:GetPlayerByUserId(model:GetAttribute("OwnerUserId") or 0)
		if not owner or VehicleService.GetActiveCar(owner) ~= model then
			ownerInfo[model] = nil
			model:Destroy()
		end
	end
end

-- Server-side cancel: closes the thief's bar (no submit) and tells them why.
local function cancel(attempt: Attempt, text: string)
	endAttempt(attempt, true)
	if attempt.player.Parent == Players then
		Remotes.UnlockEnded:FireClient(attempt.player, attempt.key)
	end
	notify(attempt.player, ("%s Try again in %ds."):format(text, cfg.RetryCooldown))
end

local function startUnlock(player: Player, model: Model)
	if not RateLimit.Allow(player, "StartUnlock", 1) then
		return
	end
	if not CarSpawnService.OnFoot(player) then
		notify(player, "Get out of your car to steal.")
		return
	end
	local kind, spawn = kindOf(model)
	if not kind then
		return
	end
	local root, primary = rootOf(player), model.PrimaryPart
	local range = if kind == "spawn" then Config.Spawn.InteractRange else cfg.JackRange
	if not root or not primary or CarReach.Distance(model, root.Position) > range + 2 then
		return
	end
	local holderId = model:GetAttribute("OwnerUserId")
	if kind ~= "spawn" and holderId == player.UserId then
		return -- your own car, or the one you just stole
	end
	local refused = StealService.CanSteal and StealService.CanSteal(player, model)
	if refused then
		notify(player, refused)
		return
	end
	local recover = kind == "hot" and model:GetAttribute("OriginalOwnerUserId") == player.UserId
	local old = attempts[player]
	if old then -- restarting mid-attempt counts as a failed attempt, so it can't skip the cooldown
		endAttempt(old, true)
	end
	local wait = (cooldowns[player] and cooldowns[player][model:GetAttribute("CarKey")] or 0) - os.clock()
	if wait > 0 then
		notify(player, ("Wait %ds before trying this car again."):format(math.ceil(wait)))
		return
	end
	local busy = if spawn then spawn.unlocking else unlocking[model]
	if busy and busy ~= player and busy.Parent == Players then
		notify(player, "Someone is already breaking into this car.")
		return
	end
	if not StealService.IsStealable(model) then
		notify(player, "This car can't be stolen right now.")
		return
	end
	local seat = seatOf(model)
	local driver = seat and seat.Occupant
	if kind ~= "spawn" and driver and not jackOpen(player, model) then
		notify(player, "Wait for the car to slow down.")
		return
	end
	if not recover and not DealershipService.GarageHasRoom(player) then
		notify(player, "Your garage is full.")
		return
	end

	-- Who hears the alarm: the driver, the owner of a player car, and for a Hot car its thief and original owner.
	local alerted: { Player } = {}
	local function alert(p: Player?)
		if p and p ~= player and p.Parent == Players and not table.find(alerted, p) then
			table.insert(alerted, p)
		end
	end
	if kind ~= "spawn" then
		alert(driver and Players:GetPlayerFromCharacter(driver.Parent))
		alert(Players:GetPlayerByUserId(holderId or 0))
		alert(Players:GetPlayerByUserId(model:GetAttribute("OriginalOwnerUserId") or 0))
	end
	if kind == "player" then
		local owner = Players:GetPlayerByUserId(holderId)
		local record = recordOf(model)
		if not owner or not record then
			return
		end
		ownerInfo[model] = { ownerId = holderId, ownerName = owner.DisplayName, uuid = model:GetAttribute("CarUuid"),
			record = copyRecord(record) }
	end

	local width = cfg.UnlockZone[model:GetAttribute("Rarity")] or cfg.UnlockZone.Stock
	local attempt: Attempt = {
		player = player, model = model, key = model:GetAttribute("CarKey"), kind = kind, spawn = spawn,
		recover = recover, startedAt = os.clock(), width = width, alerted = alerted,
		zones = UnlockBar.NewZones(cfg.UnlockHitsNeeded, width),
	}
	attempts[player] = attempt
	if spawn then
		spawn.unlocking = player
	else
		unlocking[model] = player
		if kind == "player" then
			model:SetAttribute("BeingStolen", true) -- VehicleService won't despawn it now (owner leaving can't save it)
		end
	end
	for _, p in alerted do
		Remotes.StealAlert:FireClient(p, { active = true, carName = carName(model), thiefName = player.DisplayName })
	end
	Remotes.UnlockStarted:FireClient(player, {
		id = attempt.key, zones = attempt.zones, width = width, speed = cfg.MarkerSpeed,
		hitsNeeded = cfg.UnlockHitsNeeded, maxPresses = cfg.MaxUnlockPresses, timeout = cfg.UnlockTimeout,
	})
end

-- Removes whoever is driving and returns their humanoid and the spot beside the car (left, on the ground) where they
-- will stand. The client moves its own character out of the seat, so the server move waits for that.
local function eject(model: Model): Humanoid?
	local seat = seatOf(model)
	local humanoid = seat and seat.Occupant
	if not seat or not humanoid then
		return nil
	end
	local _, size = model:GetBoundingBox()
	local side = (seat.CFrame * CFrame.new(-(size.X / 2 + 4), 0, 0)).Position
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	local exclude: { Instance } = { workspace:FindFirstChild("Cars") :: Instance }
	for _, p in Players:GetPlayers() do
		if p.Character then
			table.insert(exclude, p.Character)
		end
	end
	params.FilterDescendantsInstances = exclude
	local hit = workspace:Raycast(side + Vector3.new(0, 10, 0), Vector3.new(0, -40, 0), params)
	local stand = CFrame.new((if hit then hit.Position else side) + Vector3.new(0, 3, 0))
	local weld = seat:FindFirstChild("SeatWeld")
	if weld then
		weld:Destroy()
	end
	humanoid.Sit = false
	-- shortcut: fixed 0.5 s (same as DealershipService store); wait for the client's seat exit if it misfires.
	task.delay(0.5, function()
		local character = humanoid.Parent
		if character and character.Parent and humanoid.Health > 0 then
			(character :: Model):PivotTo(stand)
		end
	end)
	return humanoid
end

-- Seats the new driver once the seat is free (the ejected driver takes a moment to leave it).
local function seatThief(model: Model, player: Player)
	local humanoid = CarSpawnService.OnFoot(player)
	local seat = seatOf(model)
	if not humanoid or not seat then
		return
	end
	task.spawn(function()
		local t = 0
		while seat.Occupant and t < 2 and model.Parent do
			t += task.wait()
		end
		VehicleService.SeatDriver(model, humanoid)
	end)
end

local function steal(attempt: Attempt)
	local player, model = attempt.player, attempt.model
	local name = carName(model)
	-- Daily challenges / Profile: counted now; the victim (a world spawn, or the player who held it) counts once.
	local carId = model:GetAttribute("CarId")
	local stealInfo = { carId = carId, rarity = model:GetAttribute("Rarity") or (CarCatalog[carId] or {}).Rarity,
		value = (CarCatalog[carId] or {}).BaseValue or 0,
		key = if attempt.spawn then "spawn:" .. attempt.spawn.id else "user:" .. tostring(model:GetAttribute("OwnerUserId")) }
	if attempt.spawn then
		CarSpawnService.EndSpawn(attempt.spawn, "stolen", false) -- cancels the countdown and all bids; nobody pays
		model:SetAttribute("HotSpawnCar", true)
		model:SetAttribute("StolenAt", workspace:GetServerTimeNow())
		VehicleService.ClaimWorldCar(model, player, nil, true)
		hotCars[model] = { thief = player, lastDriven = os.clock() }
		seatThief(model, player)
		Remotes.Notify:FireAllClients(("%s stole the %s!"):format(player.DisplayName, name))
		ProgressService.Event(player, "steal", stealInfo)
		if StealService.OnSteal then
			StealService.OnSteal(model, player, "spawn")
		end
		return
	end

	local victim = Players:GetPlayerByUserId(model:GetAttribute("OwnerUserId") or 0)
	eject(model)
	if attempt.recover then
		-- The original owner took it back: an ordinary car of theirs again (it never left their data).
		hotCars[model], ownerInfo[model] = nil, nil
		for _, attr in { "HotPlayerCar", "OriginalOwnerUserId", "StolenAt", "AbandonAt" } do
			model:SetAttribute(attr, nil)
		end
		VehicleService.ClaimWorldCar(model, player, model:GetAttribute("CarUuid"), false)
		seatThief(model, player)
		notify(player, ("You got your %s back!"):format(name))
		notify(victim, ("%s took their %s back."):format(player.DisplayName, name))
		return
	end
	if attempt.kind == "player" then
		local record = recordOf(model)
		local info = ownerInfo[model]
		if info and record then
			info.record = copyRecord(record) -- the freshest copy; it's what the thief gets on delivery
		end
		VehicleService.ReleaseActive(model)
		model:SetAttribute("HotPlayerCar", true)
		model:SetAttribute("OriginalOwnerUserId", model:GetAttribute("OwnerUserId"))
	end
	-- First steal and re-steal alike: the new thief's DealershipLockTime starts now.
	model:SetAttribute("StolenAt", workspace:GetServerTimeNow())
	model:SetAttribute("AbandonAt", nil)
	VehicleService.ClaimWorldCar(model, player, model:GetAttribute("CarUuid"), true)
	model:SetAttribute("BeingStolen", nil) -- after State = Hot, so it's never unprotected in between
	hotCars[model] = { thief = player, lastDriven = os.clock() }
	seatThief(model, player)
	Remotes.Notify:FireAllClients(("%s stole %s's %s!"):format(player.DisplayName,
		victim and victim.DisplayName or "someone", name))
	ProgressService.Event(player, "steal", stealInfo)
	if attempt.kind == "player" and StealService.OnSteal then
		StealService.OnSteal(model, player, "player")
	end
end

local function onSubmitUnlock(player: Player, id: unknown, presses: unknown)
	if not RateLimit.Allow(player, "SubmitUnlock", 0.5) then
		return
	end
	local attempt = attempts[player]
	if not attempt or attempt.key ~= id or typeof(presses) ~= "table" then
		return
	end
	local model = attempt.model
	local gone = if attempt.spawn then CarSpawnService.GetSpawn(attempt.spawn.id) ~= attempt.spawn
		else model.Parent == nil
	if gone then
		endAttempt(attempt, false)
		notify(player, "Too late, the car is gone.")
		return
	end
	-- Every way out below except the steal is a failed attempt and starts the retry cooldown.
	local function fail(text: string?)
		endAttempt(attempt, true)
		if text then
			notify(player, ("%s Try again in %ds."):format(text, cfg.RetryCooldown))
		end
	end
	local elapsed = os.clock() - attempt.startedAt
	if elapsed > cfg.UnlockTimeout + PING_ALLOWANCE then
		fail("Too slow.")
		return
	end
	local list = {}
	for i, t in presses :: { any } do
		if typeof(i) ~= "number" or i > cfg.MaxUnlockPresses + 1 then
			fail(nil)
			return
		end
		list[i] = t
	end
	local ok = UnlockBar.Check(list, attempt.zones, attempt.width, cfg.MarkerSpeed, cfg.UnlockHitsNeeded,
		cfg.MinPressGap, cfg.MaxUnlockPresses, elapsed + PING_ALLOWANCE)
	if not ok then
		fail("Unlock failed.")
		return
	end
	if not CarSpawnService.OnFoot(player) then
		fail(nil)
		return
	end
	local root, primary = rootOf(player), model.PrimaryPart
	local range = if attempt.spawn then Config.Spawn.InteractRange else cfg.JackRange
	if not root or not primary or CarReach.Distance(model, root.Position) > range + 4 then
		fail("You moved away from the car.")
		return
	end
	if not attempt.spawn and (not StealService.IsStealable(model)
		or StealService.TrustedSpeed(model) > cfg.JackSpeedThreshold) then
		fail("The car got away.")
		return
	end
	endAttempt(attempt, false)
	steal(attempt)
end

-- Gives a stolen player car back to its original owner (abandoned, or its thief left): the model goes; their data
-- never lost it.
local function returnToOwner(model: Model)
	local info = ownerInfo[model]
	hotCars[model], ownerInfo[model] = nil, nil
	local name = carName(model)
	model:Destroy()
	if info then
		notify(Players:GetPlayerByUserId(info.ownerId), ("Your %s was returned to your garage."):format(name))
	end
end

-- Called by DealershipService when the thief drives a HotPlayerCar into their garage after the lock time.
-- Moves the record: out of the original owner's data (directly if they're here, else by a ProfileStore message
-- applied when they next load or by the server they're on), then into the thief's. The message goes first, so a
-- crash in between loses the car instead of duplicating it. Yields. Returns the thief's new uuid.
local function deliverStolen(thief: Player, model: Model): string?
	local info = ownerInfo[model]
	if not info then
		return nil
	end
	local name = carName(model)
	local owner = Players:GetPlayerByUserId(info.ownerId)
	local ownerData = owner and DataService.GetData(owner)
	local record
	if ownerData then
		record = ownerData.Cars[info.uuid]
		if not record then
			notify(thief, "This car can't be delivered.")
			return nil
		end
		ownerData.Cars[info.uuid] = nil
		notify(owner, ("Your %s was stolen by %s."):format(name, thief.DisplayName))
	else
		if not DataService.SendCarStolen(info.ownerId, info.uuid, model:GetAttribute("CarId"), thief.DisplayName) then
			notify(thief, "Delivery failed, drive in again.")
			return nil
		end
		record = info.record
	end
	-- shortcut: if the thief left during the DataStore call the car is lost (no one gets it); rare, revisit if seen.
	local uuid = thief.Parent == Players and DataService.AddRecord(thief, record) or nil
	if uuid then
		hotCars[model], ownerInfo[model] = nil, nil
		VehicleService.ApplyLook(model, nil) -- the thief's car now: default look (answer 4)
	end
	return uuid
end

-- After a CarStolen message removed a car from this player's data (they were away or in another server).
local function onCarTaken(player: Player, message: { [string]: any })
	local active = VehicleService.GetActiveCar(player)
	if active and active:GetAttribute("CarUuid") == message.CarUuid then
		VehicleService.Despawn(active)
	end
	-- shortcut: on join the client may not listen yet; a fixed wait is enough for now, queue it if it gets missed.
	task.wait(5)
	local car = CarCatalog[message.CarId]
	notify(player, ("Your %s was stolen by %s."):format(car and car.Name or "car", tostring(message.ThiefName)))
end

-- Every car gets one Steal prompt; clients show it only when it's usable (UnlockBarController), the server decides.
local function watchCar(model: Instance)
	if not model:IsA("Model") or model:FindFirstChild("StealPrompt", true) then
		return
	end
	local seat = seatOf(model)
	if not seat then
		return
	end
	nextKey += 1
	model:SetAttribute("CarKey", nextKey)
	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = "StealPrompt"
	prompt.ActionText = "Steal"
	prompt.ObjectText = carName(model)
	prompt.KeyboardKeyCode = Enum.KeyCode.F -- E is the Drive / Garage key
	prompt.MaxActivationDistance = cfg.JackRange
	prompt.RequiresLineOfSight = false
	prompt.Enabled = false -- each client turns it on for itself
	-- On an attachment: parented straight to the seat part it didn't show for other clients (playtest, Phase 4).
	local point = Instance.new("Attachment")
	point.Name = "StealPoint"
	point.Parent = seat
	prompt.Parent = point
	prompt.Triggered:Connect(function(player)
		startUnlock(player, model)
	end)
	model.Destroying:Connect(function()
		hotCars[model], ownerInfo[model], speeds[model], unlocking[model] = nil, nil, nil, nil
	end)
end

-- Purchase protection (Phase 7): a shield above a protected player car, seen by everyone (IsStealable already keeps
-- its Steal prompt off and refuses a forced steal).
local function updateShield(model: Model)
	local record = kindOf(model) == "player" and recordOf(model)
	local on = record and (record.ProtectedUntil or 0) > os.time()
	local board = model:FindFirstChild("ShieldBoard")
	if on and not board and model.PrimaryPart then
		local gui = Instance.new("BillboardGui")
		gui.Name = "ShieldBoard"
		gui.Size = UDim2.fromScale(2.5, 2.5) -- studs
		gui.StudsOffsetWorldSpace = Vector3.new(0, 6, 0)
		gui.MaxDistance = 150
		gui.LightInfluence = 0
		local icon = Instance.new("TextLabel")
		icon.Size = UDim2.fromScale(1, 1)
		icon.BackgroundTransparency = 1
		icon.TextScaled = true
		icon.Text = "🛡️"
		icon.Parent = gui
		gui.Adornee = model.PrimaryPart
		gui.Parent = model
	elseif not on and board then
		board:Destroy()
	end
end

-- 5 Hz: trusted speeds, the Stealable attribute, the protection shield, jack windows, and cancelling attempts.
local function fastUpdate()
	local cars = workspace:FindFirstChild("Cars")
	if not cars then
		return
	end
	local now = os.clock()
	local driven: { [Model]: Player? } = {}
	for _, model in cars:GetChildren() do
		local primary = model:IsA("Model") and model.PrimaryPart
		if not primary then
			continue
		end
		local s = speeds[model]
		if s and now > s.t then
			local measured = (primary.Position - s.pos).Magnitude / (now - s.t)
			s.speed = math.min(measured, primary.AssemblyLinearVelocity.Magnitude)
			s.pos, s.t = primary.Position, now
		elseif not s then
			speeds[model] = { pos = primary.Position, t = now, speed = 0 }
		end
		local stealable = StealService.IsStealable(model)
		if model:GetAttribute("Stealable") ~= stealable then
			model:SetAttribute("Stealable", stealable)
		end
		updateShield(model)
		local seat = seatOf(model)
		local driver = seat and seat.Occupant
		if stealable and driver and kindOf(model) ~= "spawn" then
			driven[model] = Players:GetPlayerFromCharacter(driver.Parent)
		end
	end

	-- Jack windows: per (thief on foot, driven car) pair.
	for _, player in Players:GetPlayers() do
		local pairs_ = jack[player] or {}
		jack[player] = pairs_
		local root = if CarSpawnService.OnFoot(player) then rootOf(player) else nil
		for model, driverPlayer in driven do
			local ok = root ~= nil and driverPlayer ~= player and model:GetAttribute("OwnerUserId") ~= player.UserId
				and CarReach.Distance(model, root.Position) <= cfg.JackRange
				and StealService.TrustedSpeed(model) <= cfg.JackSpeedThreshold
			local pair = pairs_[model]
			if ok and not pair then
				pairs_[model] = { since = now, open = false }
			elseif ok and pair and not pair.open and now - pair.since >= cfg.JackHoldTime then
				pair.open = true
				Remotes.JackWindow:FireClient(player, model, true)
			elseif not ok and pair then
				pairs_[model] = nil
				if pair.open then
					Remotes.JackWindow:FireClient(player, model, false)
				end
			end
		end
		for model, pair in pairs_ do
			if not driven[model] then -- parked, gone or safe now
				pairs_[model] = nil
				if pair.open and model.Parent then
					Remotes.JackWindow:FireClient(player, model, false)
				end
			end
		end
	end

	-- Cancel attempts on player / Hot cars (nobody can drive a world spawn off).
	for player, attempt in attempts do
		if attempt.spawn then
			continue
		end
		local model = attempt.model
		local root, primary = rootOf(player), model.PrimaryPart
		if not model.Parent or not primary then
			cancel(attempt, "The car is gone.")
		elseif StealService.TrustedSpeed(model) > cfg.JackSpeedThreshold then
			cancel(attempt, "The owner got away.")
		elseif not CarSpawnService.OnFoot(player) or not root
			or CarReach.Distance(model, root.Position) > cfg.JackRange + 2 then
			cancel(attempt, "You moved away from the car.")
		elseif not StealService.IsStealable(model) then
			cancel(attempt, "The car is safe now.")
		end
	end
end

-- 2 Hz: abandon timers and unlock timeouts.
local function update()
	local now = os.clock()
	for model, hot in hotCars do
		local seat = seatOf(model)
		local driver = seat and seat.Occupant
		if model:GetAttribute("State") ~= "Hot" then
			hotCars[model] = nil -- delivered or recovered
		elseif driver and driver.Parent == hot.thief.Character then
			hot.lastDriven = now
			if model:GetAttribute("AbandonAt") then
				model:SetAttribute("AbandonAt", nil)
			end
		elseif now - hot.lastDriven >= cfg.AbandonTime then
			if model:GetAttribute("HotPlayerCar") then
				notify(hot.thief, "You left the stolen car too long, so it went back to its owner.")
				returnToOwner(model)
			else
				hotCars[model] = nil
				model:Destroy()
				notify(hot.thief, "You left the stolen car too long, so it's gone.")
			end
		elseif not model:GetAttribute("AbandonAt") then
			-- Server time, so the client HUD can count down.
			model:SetAttribute("AbandonAt", workspace:GetServerTimeNow() + cfg.AbandonTime - (now - hot.lastDriven))
		end
	end
	for _, attempt in attempts do
		if now - attempt.startedAt > cfg.UnlockTimeout + 2 then
			endAttempt(attempt, true) -- the client never sent its presses
		end
	end
end

-- ── Chase endings (ChaseService) ───────────────────────────────────────────

-- Ends a Hot car's run: the driver is put beside it, a stolen player car goes back to its owner's garage, a stolen
-- spawn is removed.
function StealService.ReturnCar(model: Model)
	eject(model)
	if model:GetAttribute("HotPlayerCar") then
		returnToOwner(model)
	else
		hotCars[model] = nil
		model:Destroy()
	end
end

-- Hands a Hot car to another player on the spot (a chase's top hitter): the driver is ejected, the new holder is
-- taken out of whatever they drive (their own car goes back to their garage) and seated in it; their
-- DealershipLockTime starts.
function StealService.Handover(model: Model, player: Player)
	eject(model)
	local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	local own = humanoid and humanoid.SeatPart
	if own then
		local weld = own:FindFirstChild("SeatWeld")
		if weld then
			weld:Destroy()
		end
		(humanoid :: Humanoid).Sit = false
	end
	VehicleService.ReturnActive(player)
	model:SetAttribute("StolenAt", workspace:GetServerTimeNow())
	model:SetAttribute("AbandonAt", nil)
	model:SetAttribute("OwnerUserId", player.UserId)
	hotCars[model] = { thief = player, lastDriven = os.clock() }
	local seat = seatOf(model)
	if not humanoid or not seat then
		return
	end
	task.spawn(function()
		local t = 0
		while (seat.Occupant or humanoid.SeatPart) and t < 2 and model.Parent do
			t += task.wait()
		end
		VehicleService.SeatDriver(model, humanoid)
	end)
end

-- Makes a Hot car the player's own now, as a delivery would (a chase won outright, or its owner left): a stolen
-- player car's record moves out of the original owner's data, a stolen spawn is added as a new car. The model stays
-- in the world as the player's active car. Yields. Returns false if it couldn't be given (nothing changed).
function StealService.GiveCar(model: Model, player: Player): boolean
	local uuid
	if model:GetAttribute("HotPlayerCar") then
		uuid = deliverStolen(player, model)
	elseif model:GetAttribute("HotSpawnCar") then
		uuid = DataService.AddCar(player, model:GetAttribute("CarId"), false)
		if uuid then
			DataService.MarkStolen(player, uuid)
		end
	end
	if not uuid or not model.Parent then
		return false
	end
	hotCars[model], ownerInfo[model] = nil, nil
	for _, attr in { "HotPlayerCar", "HotSpawnCar", "OriginalOwnerUserId", "StolenAt", "AbandonAt" } do
		model:SetAttribute(attr, nil)
	end
	VehicleService.ClaimWorldCar(model, player, uuid, false)
	notify(player, ("The %s is yours now!"):format(carName(model)))
	return true
end

-- Studio dev panel: ends the abandon timer of the player's Hot cars that nobody is driving (removed on the next update).
function StealService.ExpireAbandon(player: Player): number
	local n = 0
	for _, hot in hotCars do
		if hot.thief == player then
			hot.lastDriven = -math.huge
			n += 1
		end
	end
	return n
end

function StealService.Init()
	DealershipService.DeliverStolen = deliverStolen
	DataService.OnCarTaken = onCarTaken
	Remotes.SubmitUnlock.OnServerEvent:Connect(onSubmitUnlock)
	Players.PlayerRemoving:Connect(function(player)
		local attempt = attempts[player]
		if attempt then
			endAttempt(attempt, true)
		end
		cooldowns[player], jack[player] = nil, nil
		for model, hot in hotCars do
			if hot.thief == player then
				if model:GetAttribute("HotPlayerCar") then
					returnToOwner(model)
				else
					hotCars[model] = nil
					model:Destroy() -- a stolen spawn has no owner to return to; Despawn refuses Hot cars on purpose
				end
			end
		end
	end)
end

function StealService.Start()
	local cars = workspace:WaitForChild("Cars")
	cars.ChildAdded:Connect(watchCar)
	for _, model in cars:GetChildren() do
		watchCar(model)
	end
	task.spawn(function()
		while true do
			task.wait(0.2)
			fastUpdate()
		end
	end)
	while true do
		task.wait(0.5)
		update()
	end
end

return StealService

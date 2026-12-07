-- Stealing (design doc sections 5-7). Phase 3 part: stealing a random world spawn with the unlock bar.
-- The "Steal" prompt on a spawn (CarSpawnService) starts an attempt; the server picks the target zones and checks the
-- presses itself (shared/UnlockBar), so the client can't simply claim hits. On success the car becomes Hot and the
-- thief drives off. It's theirs only after delivery to their own garage (DealershipService, after DealershipLockTime).
-- A Hot spawn car left without its driver for Steal.AbandonTime is removed; so is it when the thief leaves the game.
-- (From Phase 4 a stolen player-owned car returns to its real owner's garage instead.)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Config = require(ReplicatedStorage.Shared.Config)
local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local UnlockBar = require(ReplicatedStorage.Shared.UnlockBar)
local RateLimit = require(ServerScriptService.Util.RateLimit)
local CarSpawnService = require(script.Parent.CarSpawnService)
local DealershipService = require(script.Parent.DealershipService)
local VehicleService = require(script.Parent.VehicleService)

type Attempt = { player: Player, spawn: CarSpawnService.Spawn, startedAt: number, zones: { number }, width: number }

local StealService = {}
local cfg = Config.Steal
local PING_ALLOWANCE = 0.5 -- seconds; the client's clock starts after the server's, so this only adds slack

local attempts: { [Player]: Attempt } = {}
local hotCars: { [Model]: { thief: Player, lastDriven: number } } = {}
local cooldowns: { [Player]: { [number]: number } } = {} -- spawn id -> os.clock() when the player may retry it

local function notify(player: Player, text: string)
	Remotes.Notify:FireClient(player, text)
end

local function endAttempt(attempt: Attempt)
	if attempts[attempt.player] == attempt then
		attempts[attempt.player] = nil
	end
	if attempt.spawn.unlocking == attempt.player then
		attempt.spawn.unlocking = nil
	end
end

-- A failed (or abandoned) attempt: this player waits Steal.RetryCooldown before trying the same car again.
-- The attributes let the client show the countdown on the Steal prompt.
local function startCooldown(player: Player, spawn: CarSpawnService.Spawn)
	cooldowns[player] = cooldowns[player] or {}
	cooldowns[player][spawn.id] = os.clock() + cfg.RetryCooldown
	player:SetAttribute("StealCooldownId", spawn.id)
	player:SetAttribute("StealCooldownUntil", workspace:GetServerTimeNow() + cfg.RetryCooldown)
end

local function startUnlock(player: Player, spawn: CarSpawnService.Spawn)
	if not RateLimit.Allow(player, "StartUnlock", 1) then
		return
	end
	if not CarSpawnService.OnFoot(player) then
		notify(player, "Get out of your car to steal.")
		return
	end
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	local primary = spawn.model.PrimaryPart
	if not root or not primary or (root.Position - primary.Position).Magnitude > Config.Spawn.InteractRange + 2 then
		return
	end
	local old = attempts[player]
	if old then -- restarting mid-attempt counts as a failed attempt, so it can't skip the cooldown
		endAttempt(old)
		startCooldown(player, old.spawn)
	end
	local wait = (cooldowns[player] and cooldowns[player][spawn.id] or 0) - os.clock()
	if wait > 0 then
		notify(player, ("Wait %ds before trying this car again."):format(math.ceil(wait)))
		return
	end
	if spawn.unlocking and spawn.unlocking ~= player and spawn.unlocking.Parent == Players then
		notify(player, "Someone is already breaking into this car.")
		return
	end
	if not DealershipService.GarageHasRoom(player) then
		notify(player, "Your garage is full.")
		return
	end
	local rarity = spawn.model:GetAttribute("Rarity")
	local width = cfg.UnlockZone[rarity] or cfg.UnlockZone.Stock
	local attempt: Attempt = {
		player = player, spawn = spawn, startedAt = os.clock(), width = width,
		zones = UnlockBar.NewZones(cfg.UnlockHitsNeeded, width),
	}
	attempts[player] = attempt
	spawn.unlocking = player
	Remotes.UnlockStarted:FireClient(player, {
		id = spawn.id, zones = attempt.zones, width = width, speed = cfg.MarkerSpeed,
		hitsNeeded = cfg.UnlockHitsNeeded, maxPresses = cfg.MaxUnlockPresses, timeout = cfg.UnlockTimeout,
	})
end

local function steal(player: Player, spawn: CarSpawnService.Spawn)
	local model = spawn.model
	CarSpawnService.EndSpawn(spawn, "stolen", false) -- cancels the countdown and all bids; nobody pays
	model:SetAttribute("HotSpawnCar", true)
	model:SetAttribute("StolenAt", workspace:GetServerTimeNow())
	VehicleService.ClaimWorldCar(model, player, nil, true)
	hotCars[model] = { thief = player, lastDriven = os.clock() }
	model.Destroying:Connect(function()
		hotCars[model] = nil
	end)
	local humanoid = CarSpawnService.OnFoot(player)
	if humanoid then
		task.spawn(VehicleService.SeatDriver, model, humanoid)
	end
	Remotes.Notify:FireAllClients(("%s stole the %s!"):format(player.DisplayName, CarCatalog[spawn.carId].Name))
end

local function onSubmitUnlock(player: Player, id: unknown, presses: unknown)
	if not RateLimit.Allow(player, "SubmitUnlock", 0.5) then
		return
	end
	local attempt = attempts[player]
	if not attempt or attempt.spawn.id ~= id or typeof(presses) ~= "table" then
		return
	end
	endAttempt(attempt) -- one submission per attempt
	local spawn = attempt.spawn
	if CarSpawnService.GetSpawn(spawn.id) ~= spawn then
		notify(player, "Too late, the car is gone.")
		return
	end
	-- Every way out below except the steal is a failed attempt and starts the retry cooldown.
	local function fail(text: string?)
		startCooldown(player, spawn)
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
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	local primary = spawn.model.PrimaryPart
	if not root or not primary or (root.Position - primary.Position).Magnitude > Config.Spawn.InteractRange + 4 then
		fail("You moved away from the car.")
		return
	end
	steal(player, spawn)
end

-- Abandon timer and unlock timeouts (2 Hz).
local function update()
	local now = os.clock()
	for model, hot in hotCars do
		local seat = model:FindFirstChildWhichIsA("VehicleSeat", true)
		local driver = seat and seat.Occupant
		if model:GetAttribute("State") ~= "Hot" then
			hotCars[model] = nil -- delivered
		elseif driver and driver.Parent == hot.thief.Character then
			hot.lastDriven = now
			if model:GetAttribute("AbandonAt") then
				model:SetAttribute("AbandonAt", nil)
			end
		elseif now - hot.lastDriven >= cfg.AbandonTime then
			hotCars[model] = nil
			model:Destroy()
			notify(hot.thief, "You left the stolen car too long, so it's gone.")
		elseif not model:GetAttribute("AbandonAt") then
			-- Server time, so the client HUD can count down.
			model:SetAttribute("AbandonAt", workspace:GetServerTimeNow() + cfg.AbandonTime - (now - hot.lastDriven))
		end
	end
	for _, attempt in attempts do
		if now - attempt.startedAt > cfg.UnlockTimeout + 2 then
			endAttempt(attempt) -- the client never sent its presses
			startCooldown(attempt.player, attempt.spawn)
		end
	end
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
	CarSpawnService.OnStealPrompt = startUnlock
	Remotes.SubmitUnlock.OnServerEvent:Connect(onSubmitUnlock)
	Players.PlayerRemoving:Connect(function(player)
		cooldowns[player] = nil
		local attempt = attempts[player]
		if attempt then
			endAttempt(attempt)
		end
		for model, hot in hotCars do
			if hot.thief == player then
				hotCars[model] = nil
				model:Destroy() -- a stolen spawn has no owner to return to; Despawn refuses Hot cars on purpose
			end
		end
	end)
end

function StealService.Start()
	while true do
		task.wait(0.5)
		update()
	end
end

return StealService

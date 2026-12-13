-- Contracts (PHASE6_PLAN.md §C). The contract board at your garage terminal offers deliveries in one of your own
-- cars: pick it from car cards and it spawns at your garage (DealershipService.SpawnOwnedCar), then drive it through
-- Config.Contracts.Checkpoints car-spawn points in order. The contract starts once you're in the car. During any
-- contract the car can't be stolen (StealService.IsStealable checks ContractId) or stored, and it is never removed
-- when the contract ends. Out of the car for AbandonTime s fails the contract (the client shows a countdown).
-- Hot contracts pay more and everyone sees them (marker, HP bar, mini map); other players' cars damage them with the
-- chase hit check (ChaseService.Targets). At HP 0 the contract fails and the player with the most hits (ties: the
-- last hit) takes the car: its record (stored earnings too) moves to their garage with the stolen-car sell hold, the
-- model is removed. Full garage: nobody gets it. Beginner cars can't go on Hot contracts. Server checks: checkpoints in order, a minimum
-- time and a trusted distance per leg, an hourly cap per player per type (saved), never the same destination twice
-- in a row.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Config = require(ReplicatedStorage.Shared.Config)
local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
local CarStats = require(ReplicatedStorage.Shared.CarStats)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local RateLimit = require(ServerScriptService.Util.RateLimit)
local ChaseService = require(script.Parent.ChaseService)
local DataService = require(script.Parent.DataService)
local DealershipService = require(script.Parent.DealershipService)
local VehicleService = require(script.Parent.VehicleService)
local ProgressService = require(script.Parent.ProgressService)

local cfg = Config.Contracts
local LENGTHS = { "Short", "Medium", "Long" }
local RED = Color3.fromRGB(230, 40, 50) -- the chase HP bar's colours (ChaseController)
local ContractService = {}

type Offer = { hot: boolean, length: string, pay: number, from: Vector3, points: { Vector3 }, key: string, distance: number }
type Contract = { player: Player, model: Model, carId: string, offer: Offer, next: number, started: boolean,
	out: boolean, legStart: number, lastDriven: number, legDist: number, lastPos: Vector3, lastT: number, top: number,
	hp: number, target: any? }

local offers: { [Player]: { Offer } } = {}
local contracts: { [Player]: Contract } = {}
ContractService.Contracts = contracts -- read by playtest checks
local nextId = 0

local function notify(player: Player?, text: string, kind: string?)
	if player and player.Parent == Players then
		Remotes.Notify:FireClient(player, text, kind)
	end
end

local function money(n: number): string
	local s = tostring(math.floor(n))
	repeat
		local k
		s, k = s:gsub("^(%d+)(%d%d%d)", "%1,%2")
	until k == 0
	return "$" .. s
end

local function flat(v: Vector3): number
	return Vector3.new(v.X, 0, v.Z).Magnitude
end

local function pointKey(p: Vector3): string
	return ("%d,%d"):format(math.floor(p.X + 0.5), math.floor(p.Z + 0.5))
end

-- Cash still payable to this player for this contract type in the current window. Prunes old log entries.
function ContractService.CapLeft(player: Player, hot: boolean): number
	local data = DataService.GetData(player)
	if not data then
		return 0
	end
	local since = os.time() - cfg.CapWindow
	local used = 0
	for i = #data.ContractLog, 1, -1 do
		local e = data.ContractLog[i]
		if e.t <= since then
			table.remove(data.ContractLog, i)
		elseif e.h == hot then
			used += e.a
		end
	end
	return math.max(0, (if hot then cfg.HotHourlyCap else cfg.HourlyCap) - used)
end

-- Pays up to `want` within the player's cap for that type and logs it. Returns what was paid.
local function payCapped(player: Player, want: number, hot: boolean): number
	local data = DataService.GetData(player)
	local pay = math.min(want, ContractService.CapLeft(player, hot))
	if not data or pay <= 0 or not DataService.AddCash(player, pay) then
		return 0
	end
	table.insert(data.ContractLog, { t = os.time(), a = pay, h = hot })
	return pay
end

-- Checkpoints from `from` to `dest`: the in-between ones are the spawn points nearest to evenly spaced spots on
-- the straight line, each further along than the one before and not far off the line (no backtracking). Returns the
-- points (dest last) and the driven length through them.
local function route(from: Vector3, dest: Vector3, all: { Vector3 }): ({ Vector3 }, number)
	local line = Vector3.new(dest.X - from.X, 0, dest.Z - from.Z)
	local len = line.Magnitude
	local dir = line.Unit
	local points, progress = {}, 0
	for i = 1, cfg.Checkpoints - 1 do
		local spot = from:Lerp(dest, i / cfg.Checkpoints)
		local best, bestD = nil, math.huge
		for _, p in all do
			local rel = Vector3.new(p.X - from.X, 0, p.Z - from.Z)
			local along = rel:Dot(dir) / len
			local off = (rel - dir * rel:Dot(dir)).Magnitude
			local d = flat(p - spot)
			if along > progress + 0.1 and along < 0.9 and off < len * 0.35 and d < bestD then
				best, bestD = p, d
			end
		end
		if best then
			table.insert(points, best)
			progress = Vector3.new(best.X - from.X, 0, best.Z - from.Z):Dot(dir) / len
		end
	end
	table.insert(points, dest)
	local distance, at = 0, from
	for _, p in points do
		distance += flat(p - at)
		at = p
	end
	return points, distance
end

-- A route from `from` to a random car-spawn point whose driven length fits the length band. nil if none fits.
local function makeOffer(from: Vector3, length: string, hot: boolean, avoid: { [string]: boolean }): Offer?
	local band = cfg.Length[length]
	local all = {}
	for _, p in CollectionService:GetTagged("CarSpawnPoint") do
		if p:IsA("BasePart") then
			table.insert(all, p.Position)
		end
	end
	local order = table.clone(all)
	for i = #order, 2, -1 do
		local j = math.random(i)
		order[i], order[j] = order[j], order[i]
	end
	for _, dest in order do
		if flat(dest - from) <= band[2] and not avoid[pointKey(dest)] then
			local points, distance = route(from, dest, all)
			if distance >= band[1] and distance <= band[2] then
				return { hot = hot, length = length, pay = cfg.Pay[length] * (if hot then cfg.HotMultiplier else 1),
					from = from, points = points, key = pointKey(dest), distance = math.floor(distance) }
			end
		end
	end
	return nil
end

local function sendState(player: Player, c: Contract?)
	if player.Parent ~= Players then
		return
	end
	if not c then
		Remotes.ContractState:FireClient(player, nil)
		return
	end
	Remotes.ContractState:FireClient(player, { pay = c.offer.pay, hot = c.offer.hot, carId = c.carId, from = c.offer.from,
		points = c.offer.points, next = c.next, started = c.started, hp = if c.offer.hot then c.hp else nil,
		maxHp = if c.offer.hot then cfg.HotHP else nil,
		outUntil = if c.out then workspace:GetServerTimeNow() + cfg.AbandonTime - (os.clock() - c.lastDriven) else nil })
end

-- Your cars that can go on a contract: every car in your data that isn't out stolen (a car in a chase is).
local function carsFor(player: Player): { { uuid: string, carId: string } }
	local data = DataService.GetData(player)
	local stolen = DealershipService.StolenUuids(player)
	local list = {}
	for uuid, record in data and data.Cars or {} do
		if not stolen[uuid] and not record.ForSale and CarCatalog[record.ModelId] and not DataService.ShownSlot(data, uuid) then
			table.insert(list, { uuid = uuid, carId = record.ModelId, beginner = record.IsBeginner })
		end
	end
	return list
end

local function openBoard(player: Player)
	if not RateLimit.Allow(player, "ContractBoard", 1) then
		return
	end
	local data = DataService.GetData(player)
	local spawn = DealershipService.GetGarageSpawn(player)
	if not data or not spawn then
		return
	end
	local avoid = { [data.LastContractRoute] = true }
	local list = {}
	for _, spec in { { "Short", false }, { "Medium", false }, { "Long", false }, { LENGTHS[math.random(3)], true } } do
		local offer = makeOffer(spawn.Position, spec[1], spec[2], avoid)
		if offer then
			avoid[offer.key] = true
			table.insert(list, offer)
		end
	end
	offers[player] = list
	local rows = {}
	for i, o in list do
		rows[i] = { hot = o.hot, length = o.length, pay = o.pay, distance = o.distance }
	end
	Remotes.ContractBoard:FireClient(player, { offers = rows, cars = carsFor(player),
		capLeft = ContractService.CapLeft(player, false), hotCapLeft = ContractService.CapLeft(player, true),
		busy = contracts[player] ~= nil })
end

-- Hot marker with the HP bar under it, built on the server so every player sees them; the HP bar looks like the
-- chase one (ChaseController). Lifted by its own height (SizeOffset, in pixels at any distance) so it sits above
-- the car-earnings bar (EarningsService, same 7 studs).
local function addHotGuis(model: Model, pay: number)
	local gui = Instance.new("BillboardGui")
	gui.Name = "HotMarker"
	gui.Size = UDim2.fromOffset(200, 64)
	gui.StudsOffset = Vector3.new(0, 7, 0)
	gui.SizeOffset = Vector2.new(0, 1)
	gui.AlwaysOnTop = true
	gui.MaxDistance = cfg.MarkerDistance
	gui.Adornee = model.PrimaryPart
	local label = Instance.new("TextLabel")
	label.BackgroundColor3 = Color3.fromRGB(255, 120, 20)
	label.BackgroundTransparency = 0.15
	label.Size = UDim2.new(1, 0, 0, 36)
	label.Font = Enum.Font.GothamBlack
	label.TextScaled = true
	label.TextColor3 = Color3.new(1, 1, 1)
	label.Text = "HOT CONTRACT " .. money(pay)
	label.Parent = gui
	Instance.new("UICorner", label).CornerRadius = UDim.new(0, 8)
	local back = Instance.new("Frame")
	back.Name = "Back"
	back.Size = UDim2.fromOffset(140, 22)
	back.Position = UDim2.fromOffset(30, 42)
	back.BackgroundColor3 = Color3.fromRGB(40, 10, 14)
	back.BorderSizePixel = 0
	back.Parent = gui
	Instance.new("UICorner", back).CornerRadius = UDim.new(0, 6)
	local fill = Instance.new("Frame")
	fill.Name = "Fill"
	fill.Size = UDim2.fromScale(1, 1)
	fill.BackgroundColor3 = RED
	fill.BorderSizePixel = 0
	fill.Parent = back
	Instance.new("UICorner", fill).CornerRadius = UDim.new(0, 6)
	gui.Parent = model
end

-- Ends the contract's hold on the car. The car stays where it is, still the player's active car.
local function finish(c: Contract)
	if contracts[c.player] == c then
		contracts[c.player] = nil
	end
	ChaseService.Targets[c.model] = nil
	local model = c.model
	if model.Parent then
		model:SetAttribute("ContractId", nil)
		model:SetAttribute("ContractHP", nil)
		model:SetAttribute("LeftGarage", false) -- parked in the garage when it ended: stays out, not stored
		local gui = model:FindFirstChild("HotMarker")
		if gui then
			gui:Destroy()
		end
	end
	sendState(c.player, nil)
	if c.offer.hot and c.player.Parent then
		c.player:SetAttribute("HotContract", nil)
	end
end

local function fail(c: Contract, text: string)
	finish(c)
	notify(c.player, text, "contract")
end

local function complete(c: Contract)
	finish(c)
	local pay = payCapped(c.player, c.offer.pay, c.offer.hot)
	notify(c.player, if pay <= 0 then "Contract done, but you've hit the hourly cap: no pay."
		elseif pay < c.offer.pay then ("Contract done! +%s (hourly cap reached)"):format(money(pay))
		else ("Contract done! +%s"):format(money(pay)), "contract")
	ProgressService.Event(c.player, "contract", { hot = c.offer.hot }) -- completing means it was never wrecked
	ProgressService.Event(c.player, "income", { amount = pay })
end

-- A ram on a Hot contract car (ChaseService hit check). At HP 0 the player with the most hits takes the car.
local function onHit(c: Contract, hitter: Player)
	if contracts[c.player] ~= c then
		return
	end
	c.hp = math.max(0, c.hp - Config.Chase.DamagePerHit)
	c.model:SetAttribute("ContractHP", c.hp)
	local marker = c.model:FindFirstChild("HotMarker")
	local fill = marker and marker:FindFirstChild("Fill", true) :: Frame?
	if fill then
		fill.Size = UDim2.fromScale(c.hp / cfg.HotHP, 1)
	end
	sendState(c.player, c)
	if c.hp > 0 then
		return
	end
	local top, best = nil, nil
	for p, part in c.target.parts do
		if p.Parent == Players and part.hits > 0 and (not best or part.hits > best.hits
			or (part.hits == best.hits and part.lastHit > best.lastHit)) then
			top, best = p, part
		end
	end
	top = top or hitter
	for p, part in c.target.parts do
		if part.hits > 0 then
			ProgressService.Event(p, "contractWreck") -- everyone who hit it
		end
	end
	local name = (CarCatalog[c.carId] or {}).Name or c.carId
	local uuid = c.model:GetAttribute("CarUuid")
	local data = DataService.GetData(c.player)
	local record = data and uuid and data.Cars[uuid]
	finish(c) -- clears ContractId first, so Despawn isn't refused
	if not record or top.Parent ~= Players or not DealershipService.GarageHasRoom(top)
		or not VehicleService.Despawn(c.model) then
		notify(top, ("You wrecked %s's %s, but your garage is full: nobody gets it."):format(c.player.DisplayName, name))
		notify(c.player, ("%s wrecked your %s. Contract failed."):format(top.DisplayName, name))
		return
	end
	-- Model gone (the driver is left on foot); no yield: the record leaves the driver's data as the copy (StoredCash
	-- and all) lands in the hitter's. AddRecord sets StolenDeliveredAt: the stolen-car sell hold.
	if DataService.AddRecord(top, record) then
		data.Cars[uuid] = nil
	end
	notify(c.player, ("%s wrecked your car and took it"):format(top.DisplayName))
	notify(top, ("You took %s!"):format(name))
end

local function onTake(player: Player, index: unknown, uuid: unknown)
	if not RateLimit.Allow(player, "TakeContract", cfg.TakeCooldown) then
		notify(player, "Wait a moment before taking a contract.")
		return
	end
	local list = offers[player]
	local offer = list and typeof(index) == "number" and list[index]
	local data = DataService.GetData(player)
	if not offer or not data or typeof(uuid) ~= "string" then
		return
	end
	local record = data.Cars[uuid]
	if not record or not CarCatalog[record.ModelId] then
		return
	end
	if offer.hot and record.IsBeginner then
		notify(player, "Hot contracts need a car that isn't your beginner car.")
		return
	end
	if record.ForSale then
		notify(player, "That car is listed for sale. Unlist it first.")
		return
	end
	if contracts[player] then
		notify(player, "Finish your current contract first.")
		return
	end
	if player:GetAttribute("InChase") then
		notify(player, "You can't take a contract during a chase.")
		return
	end
	if ContractService.CapLeft(player, offer.hot) <= 0 then
		notify(player, ("You've hit the hourly %scontract cap. Try again later."):format(if offer.hot then "Hot " else ""))
		return
	end
	if offer.key == data.LastContractRoute then
		return
	end
	local zone = DealershipService.GetGarageZone(player)
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not zone or not root then
		return
	end
	if (root.Position - zone.Position).Magnitude > Config.Garage.RequestRange then
		notify(player, "Go to your garage to take a contract.")
		return
	end
	local model = DealershipService.SpawnOwnedCar(player, uuid) -- refuses a stolen car
	if not model then
		return
	end
	offers[player] = nil -- one contract per board visit
	nextId += 1
	model:SetAttribute("ContractId", nextId)
	data.LastContractRoute = offer.key
	local now = os.clock()
	local c: Contract = { player = player, model = model, carId = record.ModelId, offer = offer, next = 1, started = false,
		out = true, legStart = now, lastDriven = now, legDist = 0, lastPos = model:GetPivot().Position, lastT = now,
		top = CarStats.TopSpeedStuds(CarCatalog[record.ModelId]) * cfg.SpeedFactor, hp = cfg.HotHP, target = nil }
	contracts[player] = c
	if offer.hot then
		player:SetAttribute("HotContract", true) -- SORA closes and refuses while it's set (PadService.Allowed)
		model:SetAttribute("ContractHP", c.hp)
		addHotGuis(model, offer.pay)
		c.target = { driver = player, parts = {}, onHit = function(hitter)
			onHit(c, hitter)
		end }
		ChaseService.Targets[model] = c.target
	end
	sendState(player, c)
	notify(player, if offer.hot then ("Hot contract: %s. Everyone can see you, and ram you!"):format(money(offer.pay))
		else ("Contract: %s. Drive through the checkpoints."):format(money(offer.pay)))
end

-- 5 Hz: in or out of the car, abandonment, distance, checkpoints.
local function step()
	local now = os.clock()
	for player, c in contracts do
		local model = c.model
		if not model.Parent then
			fail(c, "Contract failed: your car is gone.")
			continue
		end
		local seat = model:FindFirstChildWhichIsA("VehicleSeat", true) :: VehicleSeat?
		local occupant = seat and seat.Occupant
		local driving = occupant ~= nil and Players:GetPlayerFromCharacter(occupant.Parent) == player
		local primary = model.PrimaryPart
		if driving then
			c.lastDriven = now
			if not c.started and primary then -- the contract starts once you're in the car
				c.started, c.legStart, c.legDist, c.lastPos, c.lastT = true, now, 0, primary.Position, now
			end
			if c.out then
				c.out = false
				sendState(player, c)
			end
		elseif now - c.lastDriven > cfg.AbandonTime then
			fail(c, "Contract failed: you were out of your car too long.")
			continue
		elseif not c.out then
			c.out = true
			sendState(player, c)
		end
		if not c.started or not primary then
			continue
		end
		-- Distance really travelled this leg; a step faster than the car can go counts 0.
		local moved = flat(primary.Position - c.lastPos)
		if moved <= c.top * (now - c.lastT) then
			c.legDist += moved
		end
		c.lastPos, c.lastT = primary.Position, now
		local target = c.offer.points[c.next]
		if driving and flat(primary.Position - target) <= cfg.CheckpointRadius then
			local from = if c.next == 1 then c.offer.from else c.offer.points[c.next - 1]
			local legLength = flat(target - from)
			if now - c.legStart < legLength / c.top or c.legDist < legLength * cfg.LegDistanceShare then
				fail(c, "Contract failed: that leg was impossibly fast.")
				continue
			end
			c.next += 1
			c.legStart = now
			c.legDist = 0
			if c.next > #c.offer.points then
				complete(c)
			else
				sendState(player, c)
			end
		end
	end
end

local function sendMap()
	local list = {}
	for _, c in contracts do
		local primary = c.model.PrimaryPart
		if c.offer.hot and primary then
			table.insert(list, { math.floor(primary.Position.X), math.floor(primary.Position.Z) })
		end
	end
	Remotes.HotContracts:FireAllClients(list)
end

function ContractService.Init()
	DealershipService.OpenContracts = openBoard
	Remotes.TakeContract.OnServerEvent:Connect(onTake)
	Players.PlayerRemoving:Connect(function(player)
		offers[player] = nil
		local c = contracts[player]
		if c then
			finish(c)
		end
	end)
end

function ContractService.Start()
	local acc = 0
	while true do
		acc += task.wait(0.2)
		local ok, err = pcall(step) -- one bad contract must not stop every other one's checks
		if not ok then
			warn("[ContractService]", err)
		end
		if acc >= 1 / cfg.MapRate then
			acc = 0
			sendMap()
		end
	end
end

return ContractService

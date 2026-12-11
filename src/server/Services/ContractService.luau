-- Contracts (PHASE6_PLAN.md §C). The contract board at your garage terminal offers job-car deliveries: drive the
-- job car through Config.Contracts.Checkpoints car-spawn points in order. Normal contracts can't be stolen. Hot
-- contracts pay more, show to everyone (a marker over the car and on every mini map) and can be stolen like a stolen
-- car (State "Hot", StealService kind "hot"): whoever holds the job car when it reaches the last checkpoint is paid,
-- and the courier gets nothing. Server checks: checkpoints in order, a minimum time per leg, an hourly cap per player
-- for each type (saved, so rejoining doesn't reset it), and never the same destination twice in a row.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Config = require(ReplicatedStorage.Shared.Config)
local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
local CarStats = require(ReplicatedStorage.Shared.CarStats)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local RateLimit = require(ServerScriptService.Util.RateLimit)
local DataService = require(script.Parent.DataService)
local DealershipService = require(script.Parent.DealershipService)
local VehicleService = require(script.Parent.VehicleService)

local cfg = Config.Contracts
local LENGTHS = { "Short", "Medium", "Long" }
local ContractService = {}

type Offer = { hot: boolean, length: string, pay: number, from: Vector3, points: { Vector3 }, key: string, distance: number }
type Contract = { model: Model, courier: Player, holder: Player?, offer: Offer, next: number, legStart: number,
	lastDriven: number, legDist: number, lastPos: Vector3, lastT: number }

local offers: { [Player]: { Offer } } = {}
local contracts: { [Model]: Contract } = {}
ContractService.Contracts = contracts -- read by playtest checks
local nextId = 0

local function notify(player: Player?, text: string)
	if player and player.Parent == Players then
		Remotes.Notify:FireClient(player, text)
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

-- The contract this player drives or is responsible for (as its courier, or holding a stolen Hot one).
local function activeFor(player: Player): Contract?
	for _, c in contracts do
		if c.courier == player or c.holder == player then
			return c
		end
	end
	return nil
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

local function sendState(player: Player?, c: Contract?)
	if not player or player.Parent ~= Players then
		return
	end
	Remotes.ContractState:FireClient(player, c and { pay = c.offer.pay, hot = c.offer.hot, from = c.offer.from,
		points = c.offer.points, next = c.next } or nil)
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
	Remotes.ContractBoard:FireClient(player, { offers = rows, capLeft = ContractService.CapLeft(player, false),
		hotCapLeft = ContractService.CapLeft(player, true), busy = activeFor(player) ~= nil })
end

-- Hot marker over the job car (every player sees it; the mini map gets HotContracts).
local function addMarker(model: Model, pay: number)
	local gui = Instance.new("BillboardGui")
	gui.Name = "HotMarker"
	gui.Size = UDim2.fromOffset(200, 36)
	gui.StudsOffset = Vector3.new(0, 10, 0)
	gui.AlwaysOnTop = true
	gui.MaxDistance = cfg.MarkerDistance
	gui.Adornee = model.PrimaryPart
	local label = Instance.new("TextLabel")
	label.BackgroundColor3 = Color3.fromRGB(255, 120, 20)
	label.BackgroundTransparency = 0.15
	label.Size = UDim2.fromScale(1, 1)
	label.Font = Enum.Font.GothamBlack
	label.TextScaled = true
	label.TextColor3 = Color3.new(1, 1, 1)
	label.Text = "HOT CONTRACT " .. money(pay)
	label.Parent = gui
	Instance.new("UICorner", label).CornerRadius = UDim.new(0, 8)
	gui.Parent = model
end

-- Gets the driver out (A-Chassis removes its gauges when the SeatWeld goes), then removes the job car.
local function removeCar(model: Model)
	local seat = model:FindFirstChildWhichIsA("VehicleSeat", true)
	local weld = seat and seat:FindFirstChild("SeatWeld")
	if weld then
		weld:Destroy()
	end
	model:SetAttribute("Storing", true) -- nothing else picks it up meanwhile
	task.delay(0.5, function()
		if model.Parent then
			model:Destroy()
		end
	end)
end

local function fail(c: Contract, text: string)
	contracts[c.model] = nil
	notify(c.holder, text)
	if c.courier ~= c.holder then
		notify(c.courier, text)
	end
	sendState(c.holder, nil)
	sendState(c.courier, nil)
	if c.model.Parent then
		removeCar(c.model)
	end
end

local function complete(c: Contract, holder: Player)
	contracts[c.model] = nil
	local hot = c.offer.hot
	local data = DataService.GetData(holder)
	local pay = math.min(c.offer.pay, ContractService.CapLeft(holder, hot))
	if data and pay > 0 and DataService.AddCash(holder, pay) then
		table.insert(data.ContractLog, { t = os.time(), a = pay, h = hot })
		notify(holder, if pay < c.offer.pay then ("Contract done! +%s (hourly cap reached)"):format(money(pay))
			else ("Contract done! +%s"):format(money(pay)))
	else
		notify(holder, "Contract done, but you've hit the hourly cap: no pay.")
	end
	if c.courier ~= holder then
		notify(c.courier, ("%s delivered your Hot contract and took the pay."):format(holder.DisplayName))
	end
	sendState(holder, nil)
	sendState(c.courier, nil)
	removeCar(c.model)
end

local function onTake(player: Player, index: unknown)
	if not RateLimit.Allow(player, "TakeContract", cfg.TakeCooldown) then
		notify(player, "Wait a moment before taking a contract.")
		return
	end
	local list = offers[player]
	local offer = list and typeof(index) == "number" and list[index]
	local data = DataService.GetData(player)
	if not offer or not data then
		return
	end
	if activeFor(player) then
		notify(player, "Finish your current contract first.")
		return
	end
	if ContractService.CapLeft(player, offer.hot) <= 0 then
		notify(player, ("You've hit the hourly %scontract cap. Try again later."):format(if offer.hot then "Hot " else ""))
		return
	end
	if offer.key == data.LastContractRoute then
		return
	end
	local zone, spawn = DealershipService.GetGarageZone(player), DealershipService.GetGarageSpawn(player)
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	if not zone or not spawn or not root or not humanoid then
		return
	end
	if (root.Position - zone.Position).Magnitude > Config.Garage.RequestRange then
		notify(player, "Go to your garage to take a contract.")
		return
	end
	if DealershipService.BayBlocked(player) then
		notify(player, "Your garage is blocked by another car.")
		return
	end
	offers[player] = nil -- one contract per board visit
	local model = VehicleService.SpawnCar(player, cfg.JobCarId, spawn.CFrame, nil)
	if not model then
		return
	end
	nextId += 1
	model:SetAttribute("ContractId", nextId)
	if offer.hot then
		model:SetAttribute("HotContract", true)
		model:SetAttribute("State", "Hot") -- anyone can steal it (StealService kind "hot"); never stored in a garage
		addMarker(model, offer.pay)
	end
	data.LastContractRoute = offer.key
	local now = os.clock()
	local c: Contract = { model = model, courier = player, holder = player, offer = offer, next = 1, legStart = now,
		lastDriven = now, legDist = 0, lastPos = spawn.Position, lastT = now }
	contracts[model] = c
	task.spawn(VehicleService.SeatDriver, model, humanoid)
	sendState(player, c)
	notify(player, if offer.hot then ("Hot contract: %s. Everyone can see you, and steal it!"):format(money(offer.pay))
		else ("Contract: %s. Drive through the checkpoints."):format(money(offer.pay)))
end

-- 5 Hz: holders, abandonment, checkpoints.
local function step()
	local now = os.clock()
	local top = CarStats.TopSpeedStuds(CarCatalog[cfg.JobCarId]) * cfg.SpeedFactor
	for model, c in contracts do
		if not model.Parent then
			fail(c, "Contract failed: the job car is gone.")
			continue
		end
		local holder = Players:GetPlayerByUserId(model:GetAttribute("OwnerUserId") or 0)
		if holder ~= c.holder then -- a Hot contract was stolen (or taken back)
			sendState(c.holder, nil)
			if c.courier ~= holder then
				notify(c.courier, "Your Hot contract car was stolen! Take it back.")
			end
			c.holder = holder
			c.lastDriven = now
			sendState(holder, c)
			if holder and holder ~= c.courier then
				notify(holder, ("Finish this Hot contract and the %s is yours!"):format(money(c.offer.pay)))
			end
		end
		local seat = model:FindFirstChildWhichIsA("VehicleSeat", true) :: VehicleSeat?
		local occupant = seat and seat.Occupant
		local driver = occupant and Players:GetPlayerFromCharacter(occupant.Parent)
		if driver and driver == holder then
			c.lastDriven = now
		elseif now - c.lastDriven > cfg.AbandonTime then
			fail(c, "Contract failed: the job car was left behind.")
			continue
		end
		local primary = model.PrimaryPart
		if primary then -- distance really travelled this leg; a step faster than the car can go counts 0
			local moved = flat(primary.Position - c.lastPos)
			if moved <= top * (now - c.lastT) then
				c.legDist += moved
			end
			c.lastPos, c.lastT = primary.Position, now
		end
		local target = c.offer.points[c.next]
		if holder and driver == holder and primary and flat(primary.Position - target) <= cfg.CheckpointRadius then
			local from = if c.next == 1 then c.offer.from else c.offer.points[c.next - 1]
			local legLength = flat(target - from)
			if now - c.legStart < legLength / top or c.legDist < legLength * cfg.LegDistanceShare then
				fail(c, "Contract failed: that leg was impossibly fast.")
				continue
			end
			c.next += 1
			c.legStart = now
			c.legDist = 0
			if c.next > #c.offer.points then
				complete(c, holder)
			else
				sendState(holder, c)
			end
		end
	end
end

local function sendMap()
	local list = {}
	for model, c in contracts do
		local primary = model.PrimaryPart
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
		for _, c in contracts do
			if c.holder == player then
				fail(c, "Contract failed: the driver left.")
			elseif c.courier == player then
				c.courier = c.holder :: Player -- a thief still holds it; nobody to tell about it any more
			end
		end
	end)
end

function ContractService.Start()
	local acc = 0
	while true do
		acc += task.wait(0.2)
		step()
		if acc >= 1 / cfg.MapRate then
			acc = 0
			sendMap()
		end
	end
end

return ContractService

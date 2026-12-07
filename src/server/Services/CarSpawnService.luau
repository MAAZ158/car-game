-- Random world car spawns (design doc section 4): weighted rarity, a radius alert for everyone, a countdown started
-- by the first player to reach the car, and bidding. Stealing a spawn (unlock bar) lives in StealService.
-- Bids: the first bid is at least the car's BaseValue, each next one beats the top bid by Spawn.MinBidStep, and no bid
-- may exceed the bidder's cash. Only the winner pays (money leaves the game). Bidding needs the player on foot.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Config = require(ReplicatedStorage.Shared.Config)
local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local RateLimit = require(ServerScriptService.Util.RateLimit)
local DataService = require(script.Parent.DataService)
local DealershipService = require(script.Parent.DealershipService)
local VehicleService = require(script.Parent.VehicleService)

type Bid = { player: Player, amount: number }
export type Spawn = {
	id: number, carId: string, model: Model, point: BasePart, zone: Vector3, spawnedAt: number,
	countdownEnd: number?, bids: { Bid }, unlocking: Player?, lastBroadcast: number,
}

local CarSpawnService = {}
local cfg = Config.Spawn

local spawns: { [number]: Spawn } = {}
local nextId = 0

-- Set by StealService: called when a player triggers a spawn's "Steal" prompt.
CarSpawnService.OnStealPrompt = nil :: ((player: Player, spawn: Spawn) -> ())?

local function notifyAll(text: string)
	Remotes.Notify:FireAllClients(text)
end

-- On foot = alive and not sitting in any seat (SeatPart can be stale after an odd exit, so check the seat too).
function CarSpawnService.OnFoot(player: Player): Humanoid?
	local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	if not humanoid or humanoid.Health <= 0 or not humanoid.RootPart then
		return nil
	end
	local seat = humanoid.SeatPart
	if seat and seat.Parent and (seat :: any).Occupant == humanoid then
		return nil
	end
	return humanoid
end

local function inRange(player: Player, spawn: Spawn): boolean
	local humanoid = CarSpawnService.OnFoot(player)
	local primary = spawn.model.PrimaryPart
	return humanoid ~= nil and primary ~= nil
		and (humanoid.RootPart.Position - primary.Position).Magnitude <= cfg.InteractRange
end

function CarSpawnService.GetSpawn(id: unknown): Spawn?
	return if typeof(id) == "number" then spawns[id] else nil
end

-- The lowest valid next bid.
function CarSpawnService.MinNextBid(spawn: Spawn): number
	local top = spawn.bids[#spawn.bids]
	return if top then top.amount + cfg.MinBidStep else CarCatalog[spawn.carId].BaseValue
end

local function info(spawn: Spawn)
	local car = CarCatalog[spawn.carId]
	return { id = spawn.id, carId = spawn.carId, name = car.Name, rarity = car.Rarity, minBid = car.BaseValue,
		zone = spawn.zone, radius = cfg.RadiusSize }
end

local function broadcastCountdown(spawn: Spawn)
	local top = spawn.bids[#spawn.bids]
	spawn.lastBroadcast = os.clock()
	Remotes.CountdownUpdate:FireAllClients({
		id = spawn.id,
		timeLeft = spawn.countdownEnd and math.max(0, spawn.countdownEnd - os.clock()) or nil,
		topBid = top and top.amount, topBidder = top and top.player.DisplayName,
		minNext = CarSpawnService.MinNextBid(spawn),
	})
end

-- Removes a spawn from the active list. reason: "sold" | "stolen" | "gone". destroy: also remove the model.
function CarSpawnService.EndSpawn(spawn: Spawn, reason: string, destroy: boolean)
	if spawns[spawn.id] ~= spawn then
		return
	end
	spawns[spawn.id] = nil
	if destroy and spawn.model.Parent then
		spawn.model:Destroy()
	end
	local prompt = spawn.model:FindFirstChild("StealPrompt", true)
	if prompt then
		prompt:Destroy()
	end
	spawn.model:SetAttribute("SpawnId", nil)
	Remotes.SpawnEnded:FireAllClients(spawn.id, reason)
end

-- ── Spawning ────────────────────────────────────────────────────────────────

-- Weighted rarity roll (Config.RarityWeights). Only rarities that have a car in the catalog can come up.
function CarSpawnService.RollRarity(rng: Random?): string
	rng = rng or Random.new()
	local total, options = 0, {}
	for rarity, weight in Config.RarityWeights do
		for _, car in CarCatalog do
			if car.Rarity == rarity then
				total += weight
				table.insert(options, { rarity = rarity, upTo = total })
				break
			end
		end
	end
	table.sort(options, function(a, b) return a.upTo < b.upTo end)
	local roll = (rng :: Random):NextNumber() * total
	for _, o in options do
		if roll < o.upTo then
			return o.rarity
		end
	end
	return options[#options].rarity
end

function CarSpawnService.GetSpawns(): { [number]: Spawn }
	return spawns
end

local function randomCar(rarity: string): string
	local ids = {}
	for id, car in CarCatalog do
		if car.Rarity == rarity then
			table.insert(ids, id)
		end
	end
	table.sort(ids)
	return ids[math.random(#ids)]
end

CarSpawnService.RandomCar = randomCar

-- A CarSpawnPoint with no car (or active spawn) within 30 studs.
local function freePoints(): { BasePart }
	local points = CollectionService:GetTagged("CarSpawnPoint")
	table.sort(points, function(a, b) return a:GetFullName() < b:GetFullName() or (a:GetFullName() == b:GetFullName() and a.Position.X < b.Position.X) end)
	local cars = workspace:FindFirstChild("Cars")
	local free = {}
	for _, point in points do
		local taken = false
		for _, model in cars and cars:GetChildren() or {} do
			local p = model:IsA("Model") and model.PrimaryPart
			if p and (p.Position - point.Position).Magnitude < 30 then
				taken = true
				break
			end
		end
		if not taken then
			table.insert(free, point)
		end
	end
	return free
end
CarSpawnService.FreePoints = freePoints

-- Spawns carId (random by rarity roll if nil) at CarSpawnPoint number pointIndex, or at that point if a part is given
-- (random free point if nil). Test hook: called from a server eval or the Studio dev panel, never from a live remote.
function CarSpawnService.SpawnNow(carId: string?, pointIndex: (number | BasePart)?): Spawn?
	carId = carId or randomCar(CarSpawnService.RollRarity())
	local point
	if typeof(pointIndex) == "Instance" then
		point = pointIndex
	elseif pointIndex then
		local all = CollectionService:GetTagged("CarSpawnPoint")
		table.sort(all, function(a, b) return a:GetFullName() < b:GetFullName() or (a:GetFullName() == b:GetFullName() and a.Position.X < b.Position.X) end)
		point = all[pointIndex]
	else
		local free = freePoints()
		point = free[math.random(#free)]
	end
	if not point or not CarCatalog[carId :: string] then
		return nil
	end
	local model = VehicleService.SpawnWorldCar(carId :: string, point.CFrame)
	if not model then
		return nil
	end
	nextId += 1
	local angle, dist = math.random() * math.pi * 2, math.sqrt(math.random()) * cfg.ZoneJitter
	local spawn: Spawn = {
		id = nextId, carId = carId :: string, model = model, point = point, spawnedAt = os.clock(), bids = {},
		zone = point.Position + Vector3.new(math.cos(angle) * dist, 0, math.sin(angle) * dist), lastBroadcast = 0,
	}
	model:SetAttribute("SpawnId", spawn.id)
	spawns[spawn.id] = spawn

	local seat = model:FindFirstChildWhichIsA("VehicleSeat", true)
	if seat then
		local prompt = Instance.new("ProximityPrompt")
		prompt.Name = "StealPrompt"
		prompt.ActionText = "Steal"
		prompt.ObjectText = CarCatalog[carId :: string].Name
		prompt.KeyboardKeyCode = Enum.KeyCode.F -- E is the Drive / Garage key
		prompt.MaxActivationDistance = cfg.InteractRange
		prompt.RequiresLineOfSight = false
		prompt.Parent = seat
		prompt.Triggered:Connect(function(player)
			if spawns[spawn.id] == spawn and CarSpawnService.OnStealPrompt then
				CarSpawnService.OnStealPrompt(player, spawn)
			end
		end)
	end
	model.Destroying:Connect(function()
		CarSpawnService.EndSpawn(spawn, "gone", false)
	end)
	Remotes.CarSpawned:FireAllClients(info(spawn))
	return spawn
end

-- ── Bidding ─────────────────────────────────────────────────────────────────

local function onPlaceBid(player: Player, id: unknown, amount: unknown)
	if not RateLimit.Allow(player, "PlaceBid", cfg.BidRateLimit) then
		return
	end
	local spawn = CarSpawnService.GetSpawn(id)
	if not spawn or typeof(amount) ~= "number" or amount ~= amount or math.floor(amount) ~= amount then
		return
	end
	if not spawn.countdownEnd or os.clock() >= spawn.countdownEnd then
		Remotes.Notify:FireClient(player, "Bidding opens when someone reaches the car.")
		return
	end
	if not CarSpawnService.OnFoot(player) then
		Remotes.Notify:FireClient(player, "Get out of your car to bid.")
		return
	end
	if not inRange(player, spawn) then
		Remotes.Notify:FireClient(player, "Stand at the car to bid.")
		return
	end
	local minNext = CarSpawnService.MinNextBid(spawn)
	if amount < minNext then
		Remotes.Notify:FireClient(player, ("Bid at least $%d."):format(minNext))
		return
	end
	local data = DataService.GetData(player)
	if not data or amount > data.Cash then
		Remotes.Notify:FireClient(player, "You don't have that much cash.")
		return
	end
	if not DealershipService.GarageHasRoom(player) then
		Remotes.Notify:FireClient(player, "Your garage is full.")
		return
	end
	table.insert(spawn.bids, { player = player, amount = amount })
	broadcastCountdown(spawn)
end

-- Countdown over: the highest bidder who's still here, on foot, has room and can pay gets the car.
local function resolve(spawn: Spawn)
	for i = #spawn.bids, 1, -1 do
		local bid = spawn.bids[i]
		local player = bid.player
		if player.Parent ~= Players or not spawn.model.Parent then
			continue
		end
		-- On foot again at the end, so a won car never replaces a car the winner is sitting in.
		if not CarSpawnService.OnFoot(player) then
			Remotes.Notify:FireClient(player, "You were in a car when bidding ended, so your bid didn't count.")
			continue
		end
		if not DealershipService.GarageHasRoom(player) or not DataService.AddCash(player, -bid.amount) then
			Remotes.Notify:FireClient(player, "You couldn't pay your bid, so the car went to the next bidder.")
			continue
		end
		local uuid = DataService.AddCar(player, spawn.carId, false)
		if not uuid then
			DataService.AddCash(player, bid.amount) -- refund; data vanished mid-way
			continue
		end
		VehicleService.ClaimWorldCar(spawn.model, player, uuid, false)
		CarSpawnService.EndSpawn(spawn, "sold", false)
		notifyAll(("%s sold to %s for $%d"):format(CarCatalog[spawn.carId].Name, player.DisplayName, bid.amount))
		return
	end
	-- Nobody won: the car keeps waiting until DespawnAfter.
	spawn.countdownEnd = nil
	spawn.bids = {}
	broadcastCountdown(spawn)
end

-- ── Loops ───────────────────────────────────────────────────────────────────

local function update()
	local now = os.clock()
	for _, spawn in spawns do
		if not spawn.model.Parent then
			CarSpawnService.EndSpawn(spawn, "gone", false)
		elseif spawn.countdownEnd then
			if now >= spawn.countdownEnd then
				resolve(spawn)
			elseif now - spawn.lastBroadcast >= 1 then
				broadcastCountdown(spawn)
			end
		elseif not spawn.unlocking and now - spawn.spawnedAt >= cfg.DespawnAfter then
			CarSpawnService.EndSpawn(spawn, "gone", true)
		else
			for _, player in Players:GetPlayers() do
				if inRange(player, spawn) then
					spawn.countdownEnd = now + cfg.Countdown
					broadcastCountdown(spawn)
					break
				end
			end
		end
	end
end

function CarSpawnService.Init()
	Remotes.PlaceBid.OnServerEvent:Connect(onPlaceBid)
	Players.PlayerAdded:Connect(function(player)
		for _, spawn in spawns do
			Remotes.CarSpawned:FireClient(player, info(spawn))
			if spawn.countdownEnd then
				broadcastCountdown(spawn)
			end
		end
	end)
end

function CarSpawnService.Start()
	task.spawn(function()
		while true do
			task.wait(math.random(cfg.IntervalMin, cfg.IntervalMax))
			local count = 0
			for _ in spawns do
				count += 1
			end
			if count < cfg.MaxActiveSpawns and #Players:GetPlayers() > 0 then
				CarSpawnService.SpawnNow()
			end
		end
	end)
	while true do
		task.wait(0.2)
		update()
	end
end

return CarSpawnService

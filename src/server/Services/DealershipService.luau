-- Dealership plots (one per player, random on join, freed on leave), spawning at your dealership, the beginner
-- car pick, and the mini garage: take an owned car out via the terminal menu; parked back in it, the garage offers
-- Store and Customize (ShopService). A stolen car is delivered and stored as soon as it is driven in.
-- "Stored" is the default: saved data never marks a car as out. A car in the world is just a model with a CarUuid
-- attribute; when it despawns (stored, owner left, server shut down) it is back in the garage.
-- Geometry comes from tools/BuildDealerships.luau (workspace.Dealerships.<PlotId>), or from DealershipKit when
-- Config.Dealership.New is on.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Config = require(ReplicatedStorage.Shared.Config)
local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local RateLimit = require(ServerScriptService.Util.RateLimit)
local DataService = require(script.Parent.DataService)
local DealershipKit = require(script.Parent.DealershipKit)
local VehicleService = require(script.Parent.VehicleService)
local ProgressService = require(script.Parent.ProgressService)

type Plot = { id: string | number, marker: BasePart, model: Model?, owner: Player?, carPrompts: { ProximityPrompt }, carSpot: Attachment? }

local DealershipService = {}
local OWNER_PROMPTS = { GaragePrompt = true, ContractPrompt = true, StorePrompt = true, CustomizePrompt = true }

local plots: { Plot } = {}
local kit = false -- the new dealerships are in use
local building = false -- they are still being built; a plot joins `plots` when its building is finished
local playerPlot: { [Player]: Plot } = {}

local function part(plot: Plot, name: string): BasePart?
	return plot.model and plot.model:FindFirstChild(name) :: BasePart?
end

-- The plot's frame at ground level: x across, z from the street (-60) to the back (60).
local function plotBase(plot: Plot): CFrame
	return plot.marker.CFrame * CFrame.new(0, -0.75, 0)
end

local function inBox(box: BasePart, pos: Vector3): boolean
	local p = box.CFrame:PointToObjectSpace(pos)
	local h = box.Size / 2
	return math.abs(p.X) <= h.X and math.abs(p.Y) <= h.Y and math.abs(p.Z) <= h.Z
end

local function inPlotArea(plot: Plot, pos: Vector3): boolean -- ignores height
	local p = plot.marker.CFrame:PointToObjectSpace(pos)
	return math.abs(p.X) <= plot.marker.Size.X / 2 and math.abs(p.Z) <= plot.marker.Size.Z / 2
end

local function notify(player: Player, text: string)
	Remotes.Notify:FireClient(player, text)
end

-- The car folder child that a part belongs to, or nil.
local function carOf(p: BasePart): Model?
	local cars = workspace:FindFirstChild("Cars")
	local node: Instance? = p
	while node and node.Parent ~= cars do
		node = node.Parent
	end
	return node :: Model?
end

-- ── Public hooks for later phases ──────────────────────────────────────────

-- The owner's garage interior (store zone; Phase 5 chase delivery point).
function DealershipService.GetGarageZone(player: Player): BasePart?
	local plot = playerPlot[player]
	return plot and part(plot, "GarageZone")
end

-- A named part of the player's dealership model (Phase 7: DisplaySpot1..4).
function DealershipService.GetPlotPart(player: Player, name: string): BasePart?
	local plot = playerPlot[player]
	return plot and part(plot, name)
end

-- The frame of the player's plot at ground level, and its dealership model.
function DealershipService.GetPlotBase(player: Player): (CFrame?, Model?)
	local plot = playerPlot[player]
	if not plot then
		return nil, nil
	end
	return plotBase(plot), plot.model
end

-- Where a car taken out of the owner's garage appears.
function DealershipService.GetGarageSpawn(player: Player): BasePart?
	local plot = playerPlot[player]
	return plot and part(plot, "GarageSpawn")
end

-- The PlayerSpawn marker of a plot (Studio dev panel teleport). Only the number counts: 5, "05" and "D05" are the same.
function DealershipService.GetPlotSpawn(plotId: string | number): BasePart?
	local function number(id: any): number?
		return tonumber(tostring(id):match("%d+"))
	end
	for _, plot in plots do
		if number(plot.id) == number(plotId) then
			return part(plot, "PlayerSpawn")
		end
	end
	return nil
end

-- Cars in the garage (owned and not out in the world) < Dealership.GarageSize. Phase 3+ checks this before adding a car.
function DealershipService.GarageHasRoom(player: Player): boolean
	local data = DataService.GetData(player)
	if not data then
		return false
	end
	local active = VehicleService.GetActiveCar(player)
	local outUuid = active and active:GetAttribute("CarUuid")
	local stored = 0
	for uuid in data.Cars do
		if uuid ~= outUuid then
			stored += 1
		end
	end
	return stored < data.Dealership.GarageSize
end

-- Set by StealService: moves a delivered stolen player car (HotPlayerCar) from its original owner's data to the
-- thief's. Yields (the owner may be offline). Returns the thief's new uuid, or nil if it can't be delivered.
DealershipService.DeliverStolen = nil :: ((thief: Player, model: Model) -> string?)?

-- Set by ContractService: opens the contract board for the plot's owner.
DealershipService.OpenContracts = nil :: ((player: Player) -> ())?

-- Set by EconomyService: extra fields for one garage-list row (sell price, can it be sold, why not, hold left).
DealershipService.SellInfo = nil :: ((player: Player, uuid: string, record: any, stolen: { [string]: boolean }) -> { [string]: any })?

-- Set by ListingService: listing columns for one garage-list row (listed, can it be listed, minimum price, free spots).
DealershipService.ListInfo = nil :: ((player: Player, uuid: string, record: any, stolen: { [string]: boolean }) -> { [string]: any })?

-- uuid -> true for this player's cars that are out in the world stolen (Hot, still in their data until delivery).
local function stolenUuids(player: Player): { [string]: boolean }
	local set = {}
	local cars = workspace:FindFirstChild("Cars")
	for _, m in cars and cars:GetChildren() or {} do
		local uuid = m:GetAttribute("CarUuid")
		if uuid and m:GetAttribute("HotPlayerCar") and m:GetAttribute("OriginalOwnerUserId") == player.UserId then
			set[uuid] = true
		end
	end
	return set
end

DealershipService.StolenUuids = stolenUuids

-- The player's own car standing in their garage with them by it: what Store and Customize work on. Else nil and why.
function DealershipService.CarInGarage(player: Player): (Model?, string?)
	local data = DataService.GetData(player)
	local zone = DealershipService.GetGarageZone(player)
	local car = VehicleService.GetActiveCar(player)
	local primary = car and car.Parent and car.PrimaryPart
	local record = data and primary and data.Cars[car:GetAttribute("CarUuid") or ""]
	if not record or not zone or car:GetAttribute("OwnerUserId") ~= player.UserId or not inBox(zone, primary.Position) then
		return nil, "Park one of your cars in your garage first."
	elseif VehicleService.IsProtected(car) or car:GetAttribute("ContractId") or car:GetAttribute("Storing") or record.ForSale
		or stolenUuids(player)[car:GetAttribute("CarUuid")] then
		return nil, "Not with this car right now."
	elseif primary.AssemblyLinearVelocity.Magnitude > Config.Customize.MaxSpeed then
		return nil, "Stop the car first."
	end
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root or (root.Position - primary.Position).Magnitude > Config.Customize.UseRange then
		return nil, "Stay with your car."
	end
	return car, nil
end

local lastWarn: { [Model]: number } = setmetatable({}, { __mode = "k" }) :: any -- weak: removed cars drop out

-- Whether driving this car into the owner's garage stores it.
-- A stolen car (a world spawn: HotSpawnCar, or another player's car: HotPlayerCar) can be stored once
-- Steal.DealershipLockTime has passed since StolenAt and the garage has room; storing it is what moves it into the
-- thief's data. Other Hot cars are refused (chase rules, Phase 5).
function DealershipService.CanStore(player: Player, model: Model): boolean
	local data = DataService.GetData(player)
	if not data then
		return false
	end
	if model:GetAttribute("HotSpawnCar") or model:GetAttribute("HotPlayerCar") then
		local wait = Config.Steal.DealershipLockTime - (workspace:GetServerTimeNow() - (model:GetAttribute("StolenAt") or 0))
		local problem = if wait > 0 then ("Wait %ds before you can store this car."):format(math.ceil(wait))
			elseif not DealershipService.GarageHasRoom(player) then "Your garage is full." else nil
		if problem and os.clock() - (lastWarn[model] or 0) > 3 then
			lastWarn[model] = os.clock()
			notify(player, problem)
		end
		return problem == nil
	end
	local uuid = model:GetAttribute("CarUuid")
	return uuid ~= nil and data.Cars[uuid] ~= nil and model:GetAttribute("State") ~= "Hot"
		and not model:GetAttribute("ContractId") -- stays out until the contract ends
end

-- ── Plots and spawning ─────────────────────────────────────────────────────

local function spawnAtDealership(player: Player, character: Model)
	local plot = playerPlot[player]
	local spawn = plot and part(plot, "PlayerSpawn")
	if not spawn then
		return
	end
	pcall(player.RequestStreamAroundAsync, player, spawn.Position) -- StreamingEnabled: load the plot before arriving
	if character.Parent and character:WaitForChild("HumanoidRootPart", 5) then
		character:PivotTo(spawn.CFrame)
	end
end

local function freePlots(): { Plot }
	local free = {}
	for _, plot in plots do
		if not plot.owner and not table.find(Config.BlockedPlots, plot.id) then
			table.insert(free, plot)
		end
	end
	return free
end

local function onPlayerAdded(player: Player)
	local free = freePlots()
	while #free == 0 and building do -- right after the start: wait for the next finished building
		task.wait()
		free = freePlots()
	end
	if not player.Parent then
		return -- left meanwhile
	end
	if #free == 0 then
		warn("[DealershipService] no free plot for", player.Name)
	else
		local plot = free[math.random(#free)]
		plot.owner = player
		if kit then
			DealershipKit.Open(plot.model :: Model, plotBase(plot), player.DisplayName)
		end
		playerPlot[player] = plot
		player:SetAttribute("PlotId", plot.id)
		for _, prompt in plot.model and plot.model:GetDescendants() or {} do
			if OWNER_PROMPTS[prompt.Name] then
				prompt:SetAttribute("OwnerUserId", player.UserId) -- clients hide prompts of plots that aren't theirs
			end
		end
	end
	player.CharacterAdded:Connect(function(character)
		spawnAtDealership(player, character)
	end)
	if player.Character then
		task.spawn(spawnAtDealership, player, player.Character)
	end
end

local function onPlayerRemoving(player: Player)
	local plot = playerPlot[player]
	if plot then
		if kit then
			DealershipKit.Close(plot.model :: Model, plotBase(plot))
		end
		plot.owner = nil
		for _, prompt in plot.model and plot.model:GetDescendants() or {} do
			if OWNER_PROMPTS[prompt.Name] then
				prompt:SetAttribute("OwnerUserId", nil)
			end
		end
	end
	playerPlot[player] = nil
end

-- ── Garage menu and spawning ───────────────────────────────────────────────

-- One row per owned car: the garage menu and SORA's Garage / My Dealership apps.
function DealershipService.GarageRows(player: Player): { { [string]: any } }?
	local data = DataService.GetData(player)
	if not data then
		return nil
	end
	local active = VehicleService.GetActiveCar(player)
	local outUuid = active and active:GetAttribute("CarUuid")
	local stolen = stolenUuids(player)
	local list = {}
	for uuid, record in data.Cars do
		local row = { uuid = uuid, carId = record.ModelId, out = uuid == outUuid, stolen = stolen[uuid],
			shown = DataService.ShownSlot(data, uuid) }
		for _, hook in { DealershipService.SellInfo, DealershipService.ListInfo } do
			for k, v in hook(player, uuid, record, stolen) do
				row[k] = v
			end
		end
		table.insert(list, row)
	end
	return list
end

local function openGarage(player: Player, plot: Plot)
	local list = plot.owner == player and DealershipService.GarageRows(player)
	if list then
		Remotes.OpenGarage:FireClient(player, list)
	end
end

-- Re-sends the garage menu (after a sale).
function DealershipService.OpenGarage(player: Player)
	local plot = playerPlot[player]
	if plot then
		openGarage(player, plot)
	end
end

local CAR_BOX = Vector3.new(9, 6, 20) -- room one car needs (studs)
local SPOT_STEP = 12 -- studs between the spots tried around the bay

-- Nothing solid in a car-sized box at cf (lifted off the ground, so the road doesn't count). ignore: a car being moved.
local function isFree(cf: CFrame, ignore: Instance?): boolean
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = if ignore then { ignore } else {}
	params.RespectCanCollide = true
	return #workspace:GetPartBoundsInBox(cf * CFrame.new(0, CAR_BOX.Y / 2 + 1.5, 0), CAR_BOX, params) == 0
end

-- New dealerships: fixed spots on the plot, first free one wins (plot space x, z; cars stand across, nose to the lane):
-- two behind the garage and two at the back of the plot.
local KIT_SPOTS = { { 41, -14 }, { 41, -5 }, { 30, 46 }, { 30, 55 } }

local function kitSpot(plot: Plot, ignore: Instance?): CFrame?
	-- The exact test: the garage's outline box is larger than the garage. Lifted like isFree's box.
	local probe = Instance.new("Part")
	probe.Anchored, probe.CanCollide, probe.CanTouch, probe.Transparency, probe.Size = true, false, false, 1, CAR_BOX
	probe.Parent = workspace
	local params = OverlapParams.new()
	params.FilterDescendantsInstances = if ignore then { ignore } else {}
	params.RespectCanCollide = true
	local found
	for _, s in KIT_SPOTS do
		local cf = plotBase(plot) * CFrame.lookAlong(Vector3.new(s[1], 0.2, s[2]), Vector3.new(-1, 0, 0))
		probe.CFrame = cf * CFrame.new(0, CAR_BOX.Y / 2 + 1.5, 0)
		if #workspace:GetPartsInPart(probe, params) == 0 then
			found = cf
			break
		end
	end
	probe:Destroy()
	return found
end

-- The nearest free spot around the bay (outside it), same heading. Falls back to the bay itself.
-- shortcut: a fixed 7 x 7 grid around the bay; widen it if a crowded plot ever runs out of spots.
local function spotBeside(plot: Plot, spawn: BasePart, zone: BasePart, ignore: Instance?): CFrame
	if kit then
		return kitSpot(plot, ignore) or spawn.CFrame
	end
	local tries = {}
	for x = -3, 3 do
		for z = -3, 3 do
			table.insert(tries, Vector3.new(x * SPOT_STEP, 0, z * SPOT_STEP * 2))
		end
	end
	table.sort(tries, function(a, b)
		return a.Magnitude < b.Magnitude
	end)
	for _, offset in tries do
		local cf = spawn.CFrame * CFrame.new(offset)
		if not inBox(zone, cf.Position) and isFree(cf, ignore) then
			return cf
		end
	end
	return spawn.CFrame
end

-- Where the player's car appears: their bay, after other players' empty cars are moved out of it to the nearest free
-- spot. If someone is driving a car in the bay, or a player stands in it, the nearest free spot beside it. Never
-- refused because of another player.
local function spawnSpot(player: Player, plot: Plot): CFrame?
	local zone, spawn = part(plot, "GarageZone"), part(plot, "GarageSpawn")
	if not zone or not spawn then
		return nil
	end
	local active = VehicleService.GetActiveCar(player)
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { workspace:FindFirstChild("Cars") }
	local blocked, seen = false, {}
	for _, p in workspace:GetPartBoundsInBox(zone.CFrame, zone.Size, params) do
		local car = carOf(p)
		if not car or seen[car] or (car == active and not VehicleService.IsProtected(car)) then
			continue -- SpawnCar returns the player's own active car to the garage
		end
		seen[car] = true
		local seat = car:FindFirstChildWhichIsA("VehicleSeat", true) :: VehicleSeat?
		if (seat and seat.Occupant) or car:GetAttribute("BeingStolen") or car:GetAttribute("ChaseHold")
			or car:GetAttribute("CutsceneCar") or car:GetAttribute("Storing") then
			blocked = true -- not ours to move
		else
			VehicleService.MoveCar(car, spotBeside(plot, spawn, zone, car))
		end
	end
	for _, other in Players:GetPlayers() do
		local root = other ~= player and other.Character and other.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if root and inBox(zone, root.Position) then
			blocked = true
		end
	end
	return if blocked then spotBeside(plot, spawn, zone) else spawn.CFrame
end

-- Spawns one of the player's cars at their garage (bay rules above) and seats them. Range and rate checks are the
-- caller's. Used by the garage menu and contracts.
function DealershipService.SpawnOwnedCar(player: Player, uuid: string): Model?
	local data = DataService.GetData(player)
	local record = data and data.Cars[uuid]
	local plot = playerPlot[player]
	local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	if not record or not plot or not humanoid or not CarCatalog[record.ModelId] then
		return nil
	end
	if stolenUuids(player)[uuid] then
		notify(player, "That car has been stolen.")
		return nil
	end
	if record.ForSale then
		notify(player, "That car is listed for sale. Unlist it first.")
		return nil
	end
	if DataService.ShownSlot(data, uuid) then -- shown cars are locked (PHASE9_PLAN.md answer 1)
		notify(player, "That car is on display. Take it off first: SORA → My Dealership → Showroom.")
		return nil
	end
	local spot = spawnSpot(player, plot)
	local model = spot and VehicleService.SpawnCar(player, record.ModelId, spot, uuid)
	if model then
		model:SetAttribute("LeftGarage", false)
		task.spawn(VehicleService.SeatDriver, model, humanoid)
	end
	return model
end

local function onSpawnOwnedCar(player: Player, uuid: unknown)
	if not RateLimit.Allow(player, "SpawnOwnedCar", Config.Garage.SpawnCooldown) then
		notify(player, "Wait a moment before taking out another car.")
		return
	end
	local data = DataService.GetData(player)
	local zone = DealershipService.GetGarageZone(player)
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if typeof(uuid) ~= "string" or not data or not data.Cars[uuid] or not zone or not root then
		return
	end
	if (root.Position - zone.Position).Magnitude > Config.Garage.RequestRange then
		notify(player, "Go to your garage to take out a car.")
		return
	end
	local active = VehicleService.GetActiveCar(player)
	if active and active:GetAttribute("ContractId") then
		notify(player, "Finish your contract first.")
		return
	end
	DealershipService.SpawnOwnedCar(player, uuid)
end

local function onPickBeginnerCar(player: Player, carId: unknown)
	if not RateLimit.Allow(player, "PickBeginnerCar", Config.Garage.PickCooldown) then
		return
	end
	local data = DataService.GetData(player)
	local car = typeof(carId) == "string" and CarCatalog[carId]
	if not data or data.HasPickedBeginner or not car or not car.IsBeginner then
		return
	end
	if DataService.AddCar(player, carId :: string, true) then
		data.HasPickedBeginner = true
		player:SetAttribute("HasPickedBeginner", true)
	end
end

-- ── Storing, delivering + safe flag (5 Hz) ────────────────────────────────────

local finishStore

local function store(player: Player, plot: Plot, model: Model)
	-- Delivered while its chase is still on, or after escaping one (EscapedBy): the "escape and deliver" challenge.
	local escaped = model:GetAttribute("ChaseId") ~= nil or model:GetAttribute("EscapedBy") == player.UserId
	if model:GetAttribute("HotPlayerCar") then
		-- Delivered: the record moves from the original owner's data to the thief's (may wait on a DataStore call).
		model:SetAttribute("Storing", true) -- update() skips it meanwhile, so it can't be delivered twice
		task.spawn(function()
			local uuid = DealershipService.DeliverStolen and DealershipService.DeliverStolen(player, model)
			if not uuid or not model.Parent then
				model:SetAttribute("Storing", nil)
				return
			end
			model:SetAttribute("CarUuid", uuid)
			model:SetAttribute("HotPlayerCar", nil)
			model:SetAttribute("OriginalOwnerUserId", nil)
			model:SetAttribute("State", "Parked")
			notify(player, "Delivered! The car is yours.")
			ProgressService.Event(player, "deliver", { escaped = escaped })
			finishStore(player, plot, model)
		end)
		return
	end
	if model:GetAttribute("HotSpawnCar") then
		-- Delivered: the stolen spawn becomes a normal car in the thief's data, then is stored like any other.
		local uuid = DataService.AddCar(player, model:GetAttribute("CarId"), false)
		if not uuid then
			return
		end
		DataService.MarkStolen(player, uuid)
		model:SetAttribute("CarUuid", uuid)
		model:SetAttribute("HotSpawnCar", nil)
		model:SetAttribute("State", "Parked")
		notify(player, "Delivered! The car is yours.")
		ProgressService.Event(player, "deliver", { escaped = escaped })
	end
	if VehicleService.IsProtected(model) then
		return
	end
	finishStore(player, plot, model)
end

function finishStore(player: Player, plot: Plot, model: Model)
	model:SetAttribute("Storing", true) -- update() skips it from now on
	local seat = model:FindFirstChildWhichIsA("VehicleSeat", true)
	local driver = seat and seat.Occupant
	-- Unseat normally first: A-Chassis removes the driver's gauges when the SeatWeld goes, not when the car is destroyed.
	local weld = seat and seat:FindFirstChild("SeatWeld")
	if weld then
		weld:Destroy()
	end
	local spawn = part(plot, "PlayerSpawn")
	-- The client moves its character out of the seat itself; a server move before that is overwritten.
	-- shortcut: fixed 0.5 s delay, fine at normal ping; wait for the client's seat exit if players report it.
	task.delay(0.5, function()
		VehicleService.Despawn(model)
		if driver and spawn and driver.Parent and driver.Health > 0 then
			driver.Parent:PivotTo(spawn.CFrame)
		end
	end)
	notify(player, "Car stored in your garage.")
end

-- New dealerships: a free plot's garage door comes down once no car and no player is in there.
local function shutGarages(cars: Instance)
	for _, plot in plots do
		local shell = plot.model
		if plot.owner or not shell or shell:FindFirstChild("GarageShutter") then
			continue
		end
		local base, empty = plotBase(plot), true
		local function look(pos: Vector3)
			local p = base:PointToObjectSpace(pos)
			if p.X > 17 and p.X < 51 and p.Z > -60 and p.Z < -18 then -- driveway included: nothing stands under the door
				empty = false
			end
		end
		for _, car in cars:GetChildren() do
			if car:IsA("Model") then
				look(car:GetPivot().Position)
			end
		end
		for _, player in Players:GetPlayers() do
			local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
			if root then
				look(root.Position)
			end
		end
		if empty then
			DealershipKit.Shut(shell, base)
		end
	end
end

local function update()
	local cars = workspace:FindFirstChild("Cars")
	if not cars then
		return
	end
	if kit then
		shutGarages(cars)
	end
	for _, plot in plots do
		local car = plot.owner and DealershipService.CarInGarage(plot.owner)
		local ready = car ~= nil
		if car and plot.carSpot then -- in front of the nose: the garage is tight, the camera sits right above the car
			plot.carSpot.WorldPosition = (car.PrimaryPart.CFrame * CFrame.new(0, 2, -9)).Position
		end
		for _, prompt in plot.carPrompts do
			prompt:SetAttribute("Ready", ready)
		end
	end
	for _, model in cars:GetChildren() do
		local seat = model:IsA("Model") and model.PrimaryPart
		if not seat or model:GetAttribute("Storing") then
			continue
		end
		local pos = seat.Position
		local ownerId = model:GetAttribute("OwnerUserId")
		local owner = ownerId and Players:GetPlayerByUserId(ownerId)
		local plot = owner and playerPlot[owner]
		-- Safe only on its OWNER'S plot (garage included); another player's plot gives no cover during a chase.
		local inDealership = plot ~= nil and inPlotArea(plot, pos)
		if model:GetAttribute("InDealership") ~= inDealership then
			model:SetAttribute("InDealership", inDealership) -- safe from stealing (Phase 4 reads this)
		end

		local storable = model:GetAttribute("CarUuid") or model:GetAttribute("HotSpawnCar")
		local zone = storable and plot and part(plot, "GarageZone")
		if zone then
			if not inBox(zone, pos) then
				model:SetAttribute("LeftGarage", true)
			elseif (model:GetAttribute("HotSpawnCar") or model:GetAttribute("HotPlayerCar"))
				and model:GetAttribute("LeftGarage") and DealershipService.CanStore(owner, model) then
				store(owner, plot, model) -- delivered; the owner's own cars wait for the Store prompt
			end
		end
	end
end

local function addPlot(marker: BasePart, model: Model?)
	local plot: Plot = { id = marker:GetAttribute("PlotId"), marker = marker, model = model, owner = nil, carPrompts = {} }
	-- For the car parked in the garage: usable while it stands there with its owner by it ("Ready", update()); only
	-- the owner sees them (GarageController). Own keys: E is the car's Drive prompt.
	local zone = part(plot, "GarageZone")
	local function carPrompt(name: string, text: string, key: Enum.KeyCode, pad: Enum.KeyCode, x: number, act: (Player) -> ())
		local prompt = Instance.new("ProximityPrompt")
		prompt.Name = name
		prompt.ActionText = text
		prompt.ObjectText = "Garage"
		prompt.KeyboardKeyCode, prompt.GamepadKeyCode = key, pad
		prompt.Exclusivity = Enum.ProximityPromptExclusivity.AlwaysShow
		prompt.UIOffset = Vector2.new(x, 0)
		prompt.MaxActivationDistance = Config.Customize.PromptRange
		prompt.RequiresLineOfSight = false
		prompt:SetAttribute("Ready", false)
		prompt.Parent = plot.carSpot
		prompt.Triggered:Connect(function(player)
			if plot.owner == player then
				act(player)
			end
		end)
		table.insert(plot.carPrompts, prompt)
	end
	if zone then
		plot.carSpot = Instance.new("Attachment")
		plot.carSpot.Name = "CarSpot"
		plot.carSpot.Parent = zone
		carPrompt("StorePrompt", "Store", Enum.KeyCode.X, Enum.KeyCode.DPadLeft, -95, function(player)
			local car, why = DealershipService.CarInGarage(player)
			if car then
				finishStore(player, plot, car)
			else
				notify(player, why :: string)
			end
		end)
		carPrompt("CustomizePrompt", "Customize", Enum.KeyCode.C, Enum.KeyCode.DPadRight, 95, function(player)
			DealershipService.OpenCustomize(player)
		end)
	end
	local terminal = part(plot, "GarageTerminal")
	if terminal then
		local prompt = Instance.new("ProximityPrompt")
		prompt.Name = "GaragePrompt"
		prompt.ActionText = "Garage"
		prompt.ObjectText = "Your cars"
		prompt.MaxActivationDistance = Config.Garage.PromptRange
		prompt.RequiresLineOfSight = false
		prompt.Parent = terminal
		prompt.Triggered:Connect(function(player)
			openGarage(player, plot)
		end)
		-- The contract board: a second prompt (G; C is the A-Chassis clutch) on the terminal, a little higher so the
		-- two don't overlap.
		local board = Instance.new("Attachment")
		board.Name = "ContractBoard"
		board.Position = Vector3.new(0, 3, 0)
		board.Parent = terminal
		local contracts = Instance.new("ProximityPrompt")
		contracts.Name = "ContractPrompt"
		contracts.ActionText = "Contracts"
		contracts.ObjectText = "Contract board"
		contracts.KeyboardKeyCode = Enum.KeyCode.G
		contracts.MaxActivationDistance = Config.Garage.PromptRange
		contracts.RequiresLineOfSight = false
		contracts.Parent = board
		contracts.Triggered:Connect(function(player)
			if plot.owner == player and DealershipService.OpenContracts then
				DealershipService.OpenContracts(player)
			end
		end)
	end
	table.insert(plots, plot)
end

function DealershipService.Init()
	local folder = workspace:FindFirstChild("Dealerships")
	local markers = CollectionService:GetTagged("DealershipPlot")
	kit = DealershipKit.Prepare()
	if kit then
		building = true
		Random.new():Shuffle(markers) -- the first players get the first finished plots: not always the same ones
		task.spawn(function()
			for _, marker in markers do
				local ok, shell = pcall(DealershipKit.Shell, marker, marker.CFrame * CFrame.new(0, -0.75, 0))
				if ok then
					addPlot(marker, shell)
				else
					warn("[DealershipService] plot", marker:GetAttribute("PlotId"), "not built:", shell)
				end
				task.wait()
			end
			building = false
		end)
	else
		for _, marker in markers do
			addPlot(marker, folder and folder:FindFirstChild(tostring(marker:GetAttribute("PlotId"))))
		end
	end
	if not folder then
		warn("[DealershipService] workspace.Dealerships missing: run tools/BuildDealerships.luau in edit mode")
	end

	Remotes.SpawnOwnedCar.OnServerEvent:Connect(onSpawnOwnedCar)
	Remotes.PickBeginnerCar.OnServerEvent:Connect(onPickBeginnerCar)
	Players.PlayerAdded:Connect(onPlayerAdded)
	Players.PlayerRemoving:Connect(onPlayerRemoving)
	for _, player in Players:GetPlayers() do
		task.spawn(onPlayerAdded, player)
	end
end

function DealershipService.Start()
	while true do
		task.wait(0.2)
		update()
	end
end

return DealershipService

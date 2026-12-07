-- Spawns/despawns cars from ReplicatedStorage.CarModels and tags them with ownership attributes.
-- Replace rule: each player has one active safe car. A Hot or in-chase car is never despawned by a new spawn.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
local CarStats = require(ReplicatedStorage.Shared.CarStats)

local VehicleService = {}

local activeCars: { [Player]: Model } = {}
local carsFolder: Folder

-- Stolen/hot or in-chase cars belong to the chase, not to the owner's "active car" slot. A car someone is breaking
-- into (BeingStolen, set by StealService) is protected too, so leaving the game or spawning another car can't save it.
function VehicleService.IsProtected(model: Model): boolean
	return model:GetAttribute("State") == "Hot" or model:GetAttribute("InChase") == true
		or model:GetAttribute("BeingStolen") == true
end

-- Takes a car out of its player's active slot without removing it (it was just stolen).
function VehicleService.ReleaseActive(model: Model)
	for player, car in activeCars do
		if car == model then
			activeCars[player] = nil
		end
	end
end

-- Returns false (and does nothing) for a protected car.
function VehicleService.Despawn(model: Model?): boolean
	if not model or not model.Parent then
		return true
	end
	if VehicleService.IsProtected(model) then
		return false
	end
	for player, car in activeCars do
		if car == model then
			activeCars[player] = nil
		end
	end
	model:Destroy()
	return true
end

function VehicleService.GetActiveCar(player: Player): Model?
	return activeCars[player]
end

-- Same position/heading, lifted so the tyres rest on whatever is below (no float-then-drop on spawn).
local function onGround(model: Model, cframe: CFrame): CFrame
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	local exclude = { carsFolder }
	for _, p in Players:GetPlayers() do
		table.insert(exclude, p.Character)
	end
	params.FilterDescendantsInstances = exclude
	local hit = workspace:Raycast(cframe.Position + Vector3.new(0, 10, 0), Vector3.new(0, -60, 0), params)
	if not hit then
		return cframe
	end
	local lowest = math.huge
	for _, wheel in model.Wheels:GetChildren() do
		if wheel:IsA("BasePart") then
			lowest = math.min(lowest, wheel.Position.Y - wheel.Size.Y / 2)
		end
	end
	local rideHeight = model.PrimaryPart.Position.Y - lowest -- seat to tyre bottom
	return cframe.Rotation + Vector3.new(cframe.X, hit.Position.Y + rideHeight, cframe.Z)
end

-- Seats the humanoid in the car's driver seat. A-Chassis keeps the seat disabled for its first moments, so this
-- waits (up to 5 s) until it is ready. Does nothing if the seat is taken or the humanoid already sits in it.
function VehicleService.SeatDriver(model: Model, humanoid: Humanoid)
	local seat = model:FindFirstChildWhichIsA("VehicleSeat", true)
	if not seat or humanoid.Health <= 0 then
		return
	end
	-- SeatPart can be left stale after an interrupted sit; only a seat this humanoid really occupies counts.
	local inSeat = humanoid.SeatPart and humanoid.SeatPart.Occupant == humanoid
	if seat.Occupant or inSeat then
		return
	end
	local waited = 0
	while seat.Disabled and waited < 5 and model.Parent do
		waited += task.wait()
	end
	if model.Parent and not seat.Disabled and not seat.Occupant and humanoid.Health > 0 then
		seat:Sit(humanoid)
	end
end

-- Builds a car model from CarCatalog (attributes, tune values, Drive prompt) and parents it to workspace.Cars.
-- ownerUserId nil = a world spawn nobody owns yet (its Drive prompt stays off until it gets an owner).
local function build(carId: string, cframe: CFrame, ownerUserId: number?, state: string, carUuid: string?): Model?
	local car = CarCatalog[carId]
	local models = ReplicatedStorage:FindFirstChild("CarModels")
	local template = car and models and models:FindFirstChild(car.ModelName)
	if not template then
		warn("[VehicleService] no model for car", carId)
		return nil
	end

	local model = template:Clone()
	model.ModelStreamingMode = Enum.ModelStreamingMode.Atomic -- always streams in whole
	model:SetAttribute("CarId", carId)
	model:SetAttribute("OwnerUserId", ownerUserId)
	model:SetAttribute("Rarity", car.Rarity)
	model:SetAttribute("State", state)
	model:SetAttribute("InChase", false)
	model:SetAttribute("CarUuid", carUuid)
	-- Read by the patched A-Chassis Tune (tools/BuildCars.luau) and DriftController.
	for name, value in CarStats.TuneValues(car) do
		model:SetAttribute(name, value)
	end
	model:PivotTo(onGround(model, cframe))
	-- A-Chassis Initialize disables the seat on start and enables it when ready. Disable it already, so a SeatDriver
	-- call right after spawning waits for that instead of seating the driver just before Initialize ejects them.
	local driveSeat = model:FindFirstChildWhichIsA("VehicleSeat", true)
	if driveSeat then
		driveSeat.Disabled = true
	end
	model.Parent = carsFolder

	local seat = model:FindFirstChildWhichIsA("VehicleSeat", true)
	if seat then
		-- Enter by prompt: the seat is enclosed by the body, so walking into it never seats you.
		-- Only the owner (OwnerUserId) can drive; others take cars through the steal flow. Clients hide the prompt on
		-- cars that aren't theirs (UnlockBarController).
		local prompt = Instance.new("ProximityPrompt")
		prompt.Name = "DrivePrompt"
		prompt.ActionText = "Drive"
		prompt.ObjectText = car.Name
		prompt.MaxActivationDistance = Config.Vehicle.EnterRange
		prompt.RequiresLineOfSight = false
		local door = Instance.new("Attachment") -- driver's door (left side), so the prompt shows next to the car
		door.Name = "DriverDoor"
		door.Position = Vector3.new(-4.5, 1.5, 0)
		door.Parent = seat
		prompt.Parent = door
		prompt.Triggered:Connect(function(who)
			local humanoid = who.Character and who.Character:FindFirstChildOfClass("Humanoid")
			if who.UserId ~= model:GetAttribute("OwnerUserId") or not humanoid then
				return
			end
			VehicleService.SeatDriver(model, humanoid)
		end)
		local function refresh()
			prompt.Enabled = seat.Occupant == nil and model:GetAttribute("OwnerUserId") ~= nil
		end
		model:GetAttributeChangedSignal("OwnerUserId"):Connect(refresh)
		local lastDriver: Humanoid? = nil
		seat:GetPropertyChangedSignal("Occupant"):Connect(function()
			refresh()
			-- On exit, put the driver beside the car (left side), not inside the body.
			if not seat.Occupant and lastDriver and lastDriver.Parent and lastDriver.RootPart then
				local _, size = model:GetBoundingBox()
				local side = (seat.CFrame * CFrame.new(-(size.X / 2 + 3), 0, 0)).Position
				lastDriver.RootPart.CFrame = CFrame.new(side + Vector3.new(0, 3, 0)) -- upright even if the car is tilted
			end
			lastDriver = seat.Occupant
			local state = model:GetAttribute("State")
			if state ~= "Hot" and state ~= "WorldSpawn" then
				model:SetAttribute("State", seat.Occupant and "Driven" or "Parked")
			end
		end)
		refresh()
	end
	return model
end

-- Returns the player's current active car to the garage (unless it's Hot / in a chase, which stays in the world).
local function replaceActive(player: Player)
	local old = activeCars[player]
	if old then
		if VehicleService.IsProtected(old) then
			activeCars[player] = nil -- leave it in the world; the chase owns it now
		else
			VehicleService.Despawn(old)
		end
	end
end

-- carUuid: the player's saved car record this model represents (Cars[carUuid] in DataService).
function VehicleService.SpawnCar(player: Player, carId: string, cframe: CFrame, carUuid: string?): Model?
	if not CarCatalog[carId] then
		return nil
	end
	replaceActive(player)
	local model = build(carId, cframe, player.UserId, "Parked", carUuid)
	activeCars[player] = model
	return model
end

-- A random world spawn (Phase 3): no owner, State "WorldSpawn". It's anchored once A-Chassis has set it up
-- (Initialize unanchors the car itself), so nobody can push it away before it's won or stolen.
function VehicleService.SpawnWorldCar(carId: string, cframe: CFrame): Model?
	local model = build(carId, cframe, nil, "WorldSpawn", nil)
	local seat = model and model:FindFirstChildWhichIsA("VehicleSeat", true)
	if seat then
		task.spawn(function()
			local waited = 0
			while seat.Disabled and waited < 10 and model.Parent do
				waited += task.wait()
			end
			if model.Parent and model:GetAttribute("State") == "WorldSpawn" then
				seat.Anchored = true -- the whole car is welded to the seat
			end
		end)
	end
	return model
end

-- Hands a world spawn to a player. Won by bid (carUuid set): it becomes their active car (replace rule applies).
-- Stolen (hot = true): State "Hot", not their active car and not in their data until they deliver it.
function VehicleService.ClaimWorldCar(model: Model, player: Player, carUuid: string?, hot: boolean?)
	if not hot then
		replaceActive(player)
		activeCars[player] = model
	end
	model:SetAttribute("CarUuid", carUuid)
	model:SetAttribute("State", if hot then "Hot" else "Parked")
	model:SetAttribute("OwnerUserId", player.UserId)
	local seat = model:FindFirstChildWhichIsA("VehicleSeat", true)
	if seat then
		seat.Anchored = false
	end
end

function VehicleService.Init()
	carsFolder = workspace:FindFirstChild("Cars") or Instance.new("Folder")
	carsFolder.Name = "Cars"
	carsFolder.Parent = workspace

	Players.PlayerRemoving:Connect(function(player)
		VehicleService.Despawn(activeCars[player]) -- protected cars stay (chase rules decide, Phase 5)
		activeCars[player] = nil
	end)
end

return VehicleService

-- Spawns/despawns cars from ReplicatedStorage.CarModels and tags them with ownership attributes.
-- Replace rule: each player has one active safe car. A Hot or in-chase car is never despawned by a new spawn.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
local Remotes = require(ReplicatedStorage.Shared.Remotes)

local VehicleService = {}

local activeCars: { [Player]: Model } = {}
local lastTestRequest: { [Player]: number } = {}
local carsFolder: Folder

-- Stolen/hot or in-chase cars belong to the chase, not to the owner's "active car" slot.
function VehicleService.IsProtected(model: Model): boolean
	return model:GetAttribute("State") == "Hot" or model:GetAttribute("InChase") == true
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

function VehicleService.SpawnCar(player: Player, carId: string, cframe: CFrame): Model?
	local car = CarCatalog[carId]
	local models = ReplicatedStorage:FindFirstChild("CarModels")
	local template = car and models and models:FindFirstChild(car.ModelName)
	if not template then
		warn("[VehicleService] no model for car", carId)
		return nil
	end

	local old = activeCars[player]
	if old then
		if VehicleService.IsProtected(old) then
			activeCars[player] = nil -- leave it in the world; the chase owns it now
		else
			VehicleService.Despawn(old)
		end
	end

	local model = template:Clone()
	model.ModelStreamingMode = Enum.ModelStreamingMode.Atomic -- always streams in whole
	model:SetAttribute("CarId", carId)
	model:SetAttribute("OwnerUserId", player.UserId)
	model:SetAttribute("Rarity", car.Rarity)
	model:SetAttribute("State", "Parked")
	model:SetAttribute("InChase", false)
	-- Read by the patched A-Chassis Tune (tools/BuildCars.luau). 1 stud = 0.28 m, so km/h = studs/s * 1.008.
	model:SetAttribute("TuneSpeedLimit", car.TopSpeed * 1.008)
	model:SetAttribute("TuneWeight", car.Weight)
	model:SetAttribute("TuneTorqueScale", 0.5 + 0.5 * (car.TopSpeed - 110) / 100) -- Stock 0.5x .. Hyper 1x power
	model:PivotTo(cframe)
	model.Parent = carsFolder
	activeCars[player] = model

	local seat = model:FindFirstChildWhichIsA("VehicleSeat", true)
	if seat then
		-- Enter by prompt: the seat is enclosed by the body, so walking into it never seats you.
		-- Only the owner can drive for now (others take cars through the steal flow, Phase 3-4).
		-- shortcut: other players still see the prompt (it does nothing for them); hide it client-side in Phase 4.
		local prompt = Instance.new("ProximityPrompt")
		prompt.ActionText = "Drive"
		prompt.ObjectText = car.Name
		prompt.MaxActivationDistance = Config.Vehicle.EnterRange
		prompt.RequiresLineOfSight = false
		prompt.Enabled = false -- A-Chassis keeps the seat disabled until it has initialised
		local door = Instance.new("Attachment") -- driver's door (left side), so the prompt shows next to the car
		door.Name = "DriverDoor"
		door.Position = Vector3.new(-4.5, 1.5, 0)
		door.Parent = seat
		prompt.Parent = door
		prompt.Triggered:Connect(function(who)
			local humanoid = who.Character and who.Character:FindFirstChildOfClass("Humanoid")
			if who.UserId ~= model:GetAttribute("OwnerUserId") or not humanoid or humanoid.Health <= 0 then
				return
			end
			if seat.Occupant or seat.Disabled or humanoid.SeatPart then
				return
			end
			seat:Sit(humanoid)
		end)
		local function refresh()
			prompt.Enabled = not seat.Disabled and seat.Occupant == nil
		end
		seat:GetPropertyChangedSignal("Disabled"):Connect(refresh)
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
			if model:GetAttribute("State") ~= "Hot" then
				model:SetAttribute("State", seat.Occupant and "Driven" or "Parked")
			end
		end)
		refresh()
	end
	return model
end

local function onTestCarRequest(player: Player, carId: unknown)
	if typeof(carId) ~= "string" or not CarCatalog[carId] then
		return
	end
	local now = os.clock()
	if lastTestRequest[player] and now - lastTestRequest[player] < Config.Vehicle.TestCarCooldown then
		return
	end
	lastTestRequest[player] = now

	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
	if not root then
		return
	end
	local look = root.CFrame.LookVector * Vector3.new(1, 0, 1)
	if look.Magnitude < 0.01 then
		look = Vector3.new(0, 0, -1)
	end
	look = look.Unit
	local right = look:Cross(Vector3.yAxis)
	-- First spot (right, left, behind, ahead) whose car-sized box is free of buildings, props and other cars.
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	local old = activeCars[player]
	local replaced = old and not VehicleService.IsProtected(old) and old or nil -- it is about to be despawned
	params.FilterDescendantsInstances = { player.Character, replaced }
	local chosen
	for _, offset in { right * 14, -right * 14, -look * 20, look * 20 } do
		for _, facing in { look, right, -right, -look } do -- e.g. along a narrow street rather than across it
			local cf = CFrame.lookAt(root.Position + offset, root.Position + offset + facing)
			if #workspace:GetPartBoundsInBox(cf, Vector3.new(9, 4, 34), params) == 0 then -- car + room to drive off
				chosen = cf
				break
			end
		end
		if chosen then
			break
		end
	end
	-- No clear spot: fall back to the right side so a car still appears (the player can reverse out).
	chosen = chosen or CFrame.lookAt(root.Position + right * 14, root.Position + right * 14 + look)
	VehicleService.SpawnCar(player, carId, chosen + Vector3.new(0, 1, 0))
end

function VehicleService.Init()
	carsFolder = workspace:FindFirstChild("Cars") or Instance.new("Folder")
	carsFolder.Name = "Cars"
	carsFolder.Parent = workspace

	Remotes.RequestTestCar.OnServerEvent:Connect(onTestCarRequest)
	Players.PlayerRemoving:Connect(function(player)
		VehicleService.Despawn(activeCars[player]) -- protected cars stay (chase rules decide, Phase 5)
		activeCars[player] = nil
		lastTestRequest[player] = nil
	end)
end

return VehicleService

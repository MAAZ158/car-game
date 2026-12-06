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
		seat:GetPropertyChangedSignal("Occupant"):Connect(function()
			if model:GetAttribute("State") ~= "Hot" then
				model:SetAttribute("State", seat.Occupant and "Driven" or "Parked")
			end
		end)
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
	local pos = root.Position + root.CFrame.RightVector * 14 + Vector3.new(0, 3, 0)
	VehicleService.SpawnCar(player, carId, CFrame.lookAt(pos, pos + look.Unit))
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

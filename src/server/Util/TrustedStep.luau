-- Real driving, as the server sees it (car earnings and the drive/drift daily challenges). A step between two server
-- samples counts only if the car moved no faster than its top speed x CarEarnings.SpeedFactor (a teleport or speed
-- hack counts 0), it is upright (UpVector.Y >= MinUpright) and there is ground within GroundRay studs below it.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
local CarStats = require(ReplicatedStorage.Shared.CarStats)

local cfg = Config.CarEarnings
local TrustedStep = {}

-- Ray params that ignore every car and character (refresh once per sampling pass).
function TrustedStep.Params(): RaycastParams
	local exclude: { Instance } = { workspace:FindFirstChild("Cars") :: Instance }
	for _, p in Players:GetPlayers() do
		if p.Character then
			table.insert(exclude, p.Character)
		end
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = exclude
	return params
end

function TrustedStep.Counts(carId: string, primary: BasePart, moved: number, dt: number, params: RaycastParams): boolean
	local car = CarCatalog[carId]
	return car ~= nil and dt > 0
		and moved / dt <= CarStats.TopSpeedStuds(car) * cfg.SpeedFactor
		and primary.CFrame.UpVector.Y >= cfg.MinUpright
		and workspace:Raycast(primary.Position, Vector3.new(0, -cfg.GroundRay, 0), params) ~= nil
end

return TrustedStep

-- Soft dark shape on the road under every car near you, on this screen only: it makes a car sit on the ground, in shade and
-- at night too, where Roblox's own shadow is weak (owner's reference, 2026-12-30: "ambient occlusion").
-- Lies on whatever is below the car, follows its slope, and fades when the car leaves the ground.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local LookAssets = require(ReplicatedStorage.Shared.LookAssets)
local Settings = require(script.Parent.Parent.Settings)

local CarShadowController = {}

-- [TUNE] Range: studs from the camera. Most: cars at once. Dark: 0 (none) to 1. Fade: studs of height until it's gone.
local RANGE, MOST, DARK, FADE = 140, 12, 0.85, 6
local GROUND = 1.2 -- seat height above the road (BuildCars)

type Shadow = { part: Part, decal: Decal, size: Vector3 }
local shadows: { [Model]: Shadow } = {}
local folder: Folder
local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude
params.RespectCanCollide = true

local function make(model: Model): Shadow
	local hull = model:FindFirstChild("CarHull") :: BasePart?
	local size = if hull then hull.Size else Vector3.new(7.2, 3, 16)
	local part = Instance.new("Part")
	part.Name = "CarShadow"
	part.Size = Vector3.new(size.X * 1.3, 0.05, size.Z * 1.15)
	part.Transparency = 1
	part.Anchored = true
	part.CanCollide, part.CanTouch, part.CanQuery, part.CastShadow = false, false, false, false
	local decal = Instance.new("Decal")
	decal.Face = Enum.NormalId.Top
	decal.Texture = LookAssets.CarShadow
	decal.Parent = part
	part.Parent = folder
	return { part = part, decal = decal, size = size }
end

local function update()
	local cars, camera = workspace:FindFirstChild("Cars"), workspace.CurrentCamera
	if not cars or not camera then
		return
	end
	local near = {}
	for _, model in cars:GetChildren() do
		local primary = model:IsA("Model") and model.PrimaryPart
		if primary then
			local d = (primary.Position - camera.CFrame.Position).Magnitude
			if d < RANGE then
				table.insert(near, { model = model, primary = primary, d = d })
			end
		end
	end
	table.sort(near, function(a, b)
		return a.d < b.d
	end)
	local characters = {}
	for _, player in game:GetService("Players"):GetPlayers() do
		table.insert(characters, player.Character)
	end
	params.FilterDescendantsInstances = { cars, folder, table.unpack(characters) }
	local used = {}
	for i = 1, math.min(#near, if Settings.Get("LowEffects") then 3 else MOST) do
		local model, primary = near[i].model, near[i].primary
		local frame = primary.CFrame
		local hit = workspace:Raycast(frame.Position, Vector3.new(0, -(GROUND + FADE), 0), params)
		if not hit or hit.Normal.Y < 0.5 then
			continue
		end
		local shadow = shadows[model] or make(model)
		shadows[model] = shadow
		used[model] = true
		local forward = frame.LookVector - hit.Normal * frame.LookVector:Dot(hit.Normal)
		if forward.Magnitude > 0.1 then
			shadow.part.CFrame = CFrame.lookAlong(hit.Position + hit.Normal * 0.04, forward.Unit, hit.Normal)
		end
		local lift = math.clamp((hit.Distance - GROUND - 0.4) / FADE, 0, 1)
		shadow.decal.Transparency = 1 - DARK * (1 - lift)
	end
	for model, shadow in shadows do
		if not used[model] then
			shadow.part:Destroy()
			shadows[model] = nil
		end
	end
end

function CarShadowController.Start()
	if LookAssets.CarShadow == "" then
		return
	end
	folder = Instance.new("Folder")
	folder.Name = "CarShadows"
	folder.Parent = workspace
	RunService.PreRender:Connect(update)
end

return CarShadowController

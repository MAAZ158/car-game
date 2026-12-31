-- Edit mode, once after every BuildCars: makes the paint of all car templates glossy (owner's reference, 2026-12-30).
-- Same gloss on every car; a fine metallic sparkle only from Sport up (never shown as a rarity). The pictures can only be
-- set in edit mode, so they sit in the templates (ReplicatedStorage.CarModels). The colour stays the part's own.
-- Also the other surfaces, so each catches light in its own way (keyword 1, PBR): rims, chrome and brake discs as polished
-- metal, matt rubber tyres, darker glass that mirrors the sky. The rims keep the colour chosen in the garage.
-- Can be run again at any time. Undo: run BuildCars.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
local LookAssets = require(ReplicatedStorage.Shared.LookAssets)

local PAINT = { Body_Paint = true, Door_FL = true, Door_FR = true, Door_RL = true, Door_RR = true, Tailgate = true }
local FLAKE = { Sport = true, Super = true, Hyper = true }

assert(LookAssets.PaintRough ~= "" and LookAssets.PaintFlake ~= "", "fill in shared/LookAssets first")

-- Metal through a SurfaceAppearance without a colour picture: the part's own colour stays. Without LookAssets.Metal: sky shine.
local function metal(p: BasePart, shine: number)
	if LookAssets.Metal ~= "" and p:IsA("MeshPart") then
		local look = p:FindFirstChildOfClass("SurfaceAppearance") or Instance.new("SurfaceAppearance")
		look.AlphaMode = Enum.AlphaMode.Overlay
		look.MetalnessMap, look.RoughnessMap = LookAssets.Metal, LookAssets.PaintRough
		look.Parent = p
	else
		p.Reflectance = shine
	end
end
local others = 0
local function surface(p: BasePart)
	if p.Name == "Rim" then
		metal(p, 0.25)
	elseif p.Name == "BrakeDisc" then
		metal(p, 0.2)
	elseif p.Name == "Chrome" then
		metal(p, 0.45)
	elseif p.Name == "Tyre" then
		p.Material = Enum.Material.Rubber
	elseif p.Name == "Glass" or p.Name:match("_Glass$") then
		p.Color, p.Reflectance = Color3.fromRGB(24, 28, 33), 0.18
	else
		return
	end
	others += 1
end

local report = {}
for id, car in CarCatalog do
	local model = ReplicatedStorage.CarModels:FindFirstChild(car.ModelName)
	local body = model and model:FindFirstChild("Body")
	local count = 0
	for _, p in body and body:GetChildren() or {} do
		if p:IsA("MeshPart") and PAINT[p.Name] then
			local look = p:FindFirstChildOfClass("SurfaceAppearance")
			if not look then -- a part without lines: colour only
				look = Instance.new("SurfaceAppearance")
				look.AlphaMode = Enum.AlphaMode.Overlay
				look.Parent = p
			end
			look.RoughnessMap = LookAssets.PaintRough
			look.MetalnessMap = LookAssets.PaintMetal -- deeper colour that shifts with the light
			look.NormalMap = if FLAKE[car.Rarity] then LookAssets.PaintFlake else ""
			count += 1
		end
	end
	others = 0
	for _, p in model and model:GetDescendants() or {} do
		if p:IsA("BasePart") then
			surface(p)
		end
	end
	table.insert(report, ("%s: %d painted parts, %d other surfaces%s"):format(id, count, others, if FLAKE[car.Rarity] then ", sparkle" else ""))
end
table.sort(report)
return table.concat(report, "\n")

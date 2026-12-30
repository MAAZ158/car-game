-- Edit mode, once after every BuildCars: makes the paint of all car templates glossy (owner's reference, 2026-12-30).
-- Same gloss on every car; a fine metallic sparkle only from Sport up (never shown as a rarity). The pictures can only be
-- set in edit mode, so they sit in the templates (ReplicatedStorage.CarModels). The colour stays the part's own.
-- Can be run again at any time. Undo: run BuildCars.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
local LookAssets = require(ReplicatedStorage.Shared.LookAssets)

local PAINT = { Body_Paint = true, Door_FL = true, Door_FR = true, Door_RL = true, Door_RR = true, Tailgate = true }
local FLAKE = { Sport = true, Super = true, Hyper = true }

assert(LookAssets.PaintRough ~= "" and LookAssets.PaintFlake ~= "", "fill in shared/LookAssets first")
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
			look.NormalMap = if FLAKE[car.Rarity] then LookAssets.PaintFlake else ""
			count += 1
		end
	end
	table.insert(report, ("%s: %d painted parts%s"):format(id, count, if FLAKE[car.Rarity] then ", sparkle" else ""))
end
table.sort(report)
return table.concat(report, "\n")

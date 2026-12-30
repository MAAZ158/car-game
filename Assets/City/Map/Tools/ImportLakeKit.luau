--!nocheck
-- Lake Sakuya, step 3: puts the rowing boat into ServerStorage.ForestKit and notes the caustics picture for the players' screens. Run in EDIT mode in
-- CarGame_MapV2 as the account that owns the uploads. Files: branch props, Assets/Props/Rowing_Boat/Export and Assets/Props/Lake_Light/Export. Safe to run again.
assert(game.PlaceId == 101347881120570, "ImportLakeKit: wrong place, only CarGame_MapV2 (101347881120570)")
local BOAT = 81272209366784 -- Rowing_Boat.fbx
local COLOUR, NORMAL, ROUGH = 136231148041328, 117955080576566, 87428744732365 -- Rowing_Boat.png, Rowing_Boat_Normal.png, Rowing_Boat_Rough.png
local CAUSTICS = 116571001504193 -- Caustics.png
for name, id in { BOAT = BOAT, COLOUR = COLOUR, NORMAL = NORMAL, ROUGH = ROUGH, CAUSTICS = CAUSTICS } do
	assert(id > 0, "ImportLakeKit: fill in the id of " .. name)
end
local kit = assert(game:GetService("ServerStorage"):FindFirstChild("ForestKit"), "ImportLakeKit: no ForestKit")
workspace.City:SetAttribute("CausticsPicture", "rbxassetid://" .. CAUSTICS)
if kit:FindFirstChild("Rowing_Boat") then
	return "ImportLakeKit: boat is there already; caustics picture noted"
end
local m = Instance.new("Model")
m.Name = "Rowing_Boat"
for _, raw in game:GetObjects("rbxassetid://" .. BOAT)[1]:GetDescendants() do
	if raw:IsA("MeshPart") then
		local p = game:GetService("AssetService"):CreateMeshPartAsync(Content.fromUri(raw.MeshId), { CollisionFidelity = Enum.CollisionFidelity.Hull, RenderFidelity = Enum.RenderFidelity.Automatic })
		p.Name, p.Size, p.CFrame, p.PivotOffset = raw.Name, raw.Size, raw.CFrame, raw.PivotOffset
		p.Anchored, p.CanTouch, p.Material, p.Color, p.DoubleSided = true, false, Enum.Material.SmoothPlastic, Color3.new(1, 1, 1), true
		local s = Instance.new("SurfaceAppearance")
		s.Name = "Boat_Body"
		s.ColorMap, s.NormalMap, s.RoughnessMap = "rbxassetid://" .. COLOUR, "rbxassetid://" .. NORMAL, "rbxassetid://" .. ROUGH
		s.Parent = p
		p.Parent = m
	end
end
m.WorldPivot = CFrame.new()
m:ScaleTo(1 / 0.28)
m.Parent = kit
local cf, s = m:GetBoundingBox()
return ("ImportLakeKit: Rowing_Boat %.1f x %.1f x %.1f, foot %.2f (should be about 5.4 x 14.3 x 2.6, foot 0); caustics picture noted"):format(s.X, s.Z, s.Y, cf.Y - s.Y / 2)

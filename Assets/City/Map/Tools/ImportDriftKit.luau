--!nocheck
-- Drift track: the light maple into ServerStorage.ForestKit (with the bark and leaf pictures of KiriKit.Maple_Tree) and the ids of the two skid mark pictures.
-- Run in EDIT mode in CarGame_MapV2 as the account that owns the uploads. Files: branch props, Assets/Props/Maple_Tree/Export and Assets/Props/Track_Marks/Export.
assert(game.PlaceId == 101347881120570, "ImportDriftKit: wrong place, only CarGame_MapV2 (101347881120570)")
local MAPLE = 133493134569973 -- Maple_Tree_V1_LOD.fbx
local BEND, STRAIGHT = 126239274588872, 127952573091152 -- Track_Skids_Bend.png, Track_Skids_Straight.png
for name, id in { MAPLE = MAPLE, BEND = BEND, STRAIGHT = STRAIGHT } do
	assert(id > 0, "ImportDriftKit: fill in the id of " .. name)
end
local store = game:GetService("ServerStorage")
local kit = assert(store:FindFirstChild("ForestKit"), "ImportDriftKit: no ForestKit")
kit:SetAttribute("SkidBend", "rbxassetid://" .. BEND)
kit:SetAttribute("SkidStraight", "rbxassetid://" .. STRAIGHT)
if kit:FindFirstChild("Maple_Tree_V1_LOD") then
	return "ImportDriftKit: maple is there already; pictures noted"
end
local full = assert(store:FindFirstChild("KiriKit") and store.KiriKit:FindFirstChild("Maple_Tree"), "ImportDriftKit: no KiriKit.Maple_Tree")
local m = Instance.new("Model")
m.Name = "Maple_Tree_V1_LOD"
for _, raw in game:GetObjects("rbxassetid://" .. MAPLE)[1]:GetDescendants() do
	if raw:IsA("MeshPart") then
		local like = assert(full:FindFirstChild(raw.Name), "ImportDriftKit: unexpected part " .. raw.Name)
		local trunk = raw.Name == "Trunk"
		local p = game:GetService("AssetService"):CreateMeshPartAsync(Content.fromUri(raw.MeshId), {
			CollisionFidelity = if trunk then Enum.CollisionFidelity.Hull else Enum.CollisionFidelity.Box,
			RenderFidelity = Enum.RenderFidelity.Automatic,
		})
		p.Name, p.Size, p.CFrame, p.PivotOffset = raw.Name, raw.Size, raw.CFrame, raw.PivotOffset
		p.Anchored, p.CanTouch, p.CanCollide, p.CanQuery = true, false, trunk, trunk
		p.Material, p.Color, p.DoubleSided = Enum.Material.SmoothPlastic, Color3.new(1, 1, 1), like.DoubleSided
		like:FindFirstChildOfClass("SurfaceAppearance"):Clone().Parent = p
		p.Parent = m
	end
end
m.WorldPivot = CFrame.new()
m:ScaleTo(1 / 0.28)
m.Parent = kit
local cf, s = m:GetBoundingBox()
return ("ImportDriftKit: Maple_Tree_V1_LOD %.1f x %.1f x %.1f, foot %.2f; pictures noted"):format(s.X, s.Z, s.Y, cf.Y - s.Y / 2)

--!nocheck
-- Bamboo for the bamboo forest: puts Bamboo_V3 to V6 with their light models into ServerStorage.BambooKit. Run in EDIT mode in CarGame_MapV2 as the account that
-- owns the uploads. Files: branch props, Assets/Props/Bamboo/Export. Safe to run again.
assert(game.PlaceId == 101347881120570, "ImportBambooKit: wrong place, only CarGame_MapV2 (101347881120570)")
local MODELS = {
	Bamboo_V3 = 108802689933039, -- Bamboo_V3.fbx
	Bamboo_V3_LOD = 100554003532258, -- Bamboo_V3_LOD.fbx
	Bamboo_V4 = 77298404356453, -- Bamboo_V4.fbx
	Bamboo_V4_LOD = 134627949616128, -- Bamboo_V4_LOD.fbx
	Bamboo_V5 = 118449874381137, -- Bamboo_V5.fbx
	Bamboo_V5_LOD = 71907369324919, -- Bamboo_V5_LOD.fbx
	Bamboo_V6 = 117873704618098, -- Bamboo_V6.fbx
	Bamboo_V6_LOD = 107991842879698, -- Bamboo_V6_LOD.fbx
}
local PICTURES = {
	Leaves = 115344927779004, -- Bamboo_Leaves.png
	LeavesDry = 119203719307398, -- Bamboo_Leaves_Dry.png
	LeavesNormal = 130193594111073, -- Bamboo_Leaves_Normal.png
	LeavesRough = 122736704818509, -- Bamboo_Leaves_Rough.png
	Stalk = 140688428532081, -- Bamboo_Stalk.png
	StalkDry = 139254262390278, -- Bamboo_Stalk_Dry.png
	StalkNormal = 112127841564240, -- Bamboo_Stalk_Normal.png
	StalkRough = 79744301516016, -- Bamboo_Stalk_Rough.png
	Litter = 97126367397677, -- Bamboo_Litter.png
}
for _, list in { MODELS, PICTURES } do
	for name, id in list do
		assert(id > 0, "ImportBambooKit: fill in the id of " .. name)
	end
end
local store, Assets = game:GetService("ServerStorage"), game:GetService("AssetService")
local kit = store:FindFirstChild("BambooKit") or Instance.new("Folder")
kit.Name, kit.Parent = "BambooKit", store
kit:SetAttribute("LitterPicture", "rbxassetid://" .. PICTURES.Litter)
local function look(name, colour, normal, rough, leaves)
	local s = Instance.new("SurfaceAppearance")
	s.Name, s.ColorMap, s.NormalMap, s.RoughnessMap = name, "rbxassetid://" .. colour, "rbxassetid://" .. normal, "rbxassetid://" .. rough
	if leaves then
		s.AlphaMode = Enum.AlphaMode.Transparency
	end
	return s
end
local L = { look("Bamboo_Leaves", PICTURES.Leaves, PICTURES.LeavesNormal, PICTURES.LeavesRough, true), look("Bamboo_Leaves_Dry", PICTURES.LeavesDry, PICTURES.LeavesNormal, PICTURES.LeavesRough, true) }
local S = { look("Bamboo_Stalk", PICTURES.Stalk, PICTURES.StalkNormal, PICTURES.StalkRough), look("Bamboo_Stalk_Dry", PICTURES.StalkDry, PICTURES.StalkNormal, PICTURES.StalkRough) }
local report = {}
for name, id in MODELS do
	if kit:FindFirstChild(name) then
		continue
	end
	local m = Instance.new("Model")
	m.Name = name
	for _, raw in game:GetObjects("rbxassetid://" .. id)[1]:GetDescendants() do
		if raw:IsA("MeshPart") then
			local trunk, leaves = raw.Name == "Trunk", raw.Name == "Leaves"
			local p = Assets:CreateMeshPartAsync(Content.fromUri(raw.MeshId), {
				CollisionFidelity = if trunk then Enum.CollisionFidelity.Hull else Enum.CollisionFidelity.Box,
				RenderFidelity = Enum.RenderFidelity.Automatic,
			})
			p.Name, p.Size, p.CFrame, p.PivotOffset = raw.Name, raw.Size, raw.CFrame, raw.PivotOffset
			p.Anchored, p.CanTouch, p.CanCollide, p.CanQuery = true, false, trunk, trunk
			p.Material, p.Color, p.DoubleSided = Enum.Material.SmoothPlastic, Color3.new(1, 1, 1), leaves;
			(if leaves then L else S)[1]:Clone().Parent = p
			p.Parent = m
		end
	end
	assert(m:FindFirstChild("Trunk") and m:FindFirstChild("Branches") and m:FindFirstChild("Leaves"), name .. ": Trunk, Branches or Leaves is missing")
	m.WorldPivot = CFrame.new()
	m:ScaleTo(1 / 0.28)
	m.Parent = kit
	local cf, size = m:GetBoundingBox()
	table.insert(report, ("%s %.1f x %.1f x %.1f, foot %.2f"):format(name, size.X, size.Z, size.Y, cf.Y - size.Y / 2))
end
if not kit:FindFirstChild("Bamboo_V3_LOD_Dry") then
	local m = kit.Bamboo_V3_LOD:Clone()
	m.Name = "Bamboo_V3_LOD_Dry"
	for _, p in m:GetChildren() do
		if p:IsA("BasePart") then
			p:FindFirstChildOfClass("SurfaceAppearance"):Destroy();
			(if p.Name == "Leaves" then L else S)[2]:Clone().Parent = p
		end
	end
	m.Parent = kit
end
table.sort(report)
return "ImportBambooKit (W x D x H; V3 about 23 x 23 x 45, V4 and V5 36 x 61 x 80, V6 34 x 34 x 80, foot 0):\n" .. (if #report > 0 then table.concat(report, "\n") else "all were there")

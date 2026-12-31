--!nocheck
-- Trees for the mountain forests: ServerStorage.MountainKit. Run in EDIT mode in CarGame_MapV2 as the account that owns the uploads. Safe to run again.
-- Files: branch props, Assets/Props/<name>/Export. The bark and needle pictures are up already: they are taken from ForestKit and KiriKit.
assert(game.PlaceId == 101347881120570, "ImportMountainKit: wrong place, only CarGame_MapV2 (101347881120570)")
local MODELS = { -- id, look of bark and crown
	Cedar_Tree_V1 = { 82934627688127, "Cedar" }, -- Cedar_Tree_V1.fbx
	Cedar_Tree_V1_LOD = { 92995533801708, "Cedar" }, -- Cedar_Tree_V1_LOD.fbx
	Cedar_Tree_V2 = { 126126527464562, "Cedar" }, -- Cedar_Tree_V2.fbx
	Cedar_Tree_V2_LOD = { 71526659742253, "Cedar" }, -- up already (ForestKit)
	Mountain_Pine_V1 = { 93205876443127, "Pine" }, -- Mountain_Pine_V1.fbx
	Mountain_Pine_V1_LOD = { 131303822849806, "Pine" }, -- Mountain_Pine_V1_LOD.fbx
	Mountain_Pine_V2 = { 105524200125777, "Pine" }, -- Mountain_Pine_V2.fbx
	Mountain_Pine_V2_LOD = { 95864005823170, "Pine" }, -- Mountain_Pine_V2_LOD.fbx
	Zelkova_Tree_V1 = { 117882773168013, "Zelkova" }, -- Zelkova_Tree_V1.fbx
	Zelkova_Tree_V1_LOD = { 99051094418357, "Zelkova" }, -- up already (ForestKit)
	Maple_Tree_V1 = { 79000353077384, "Maple" }, -- Maple_Tree_V1.fbx
	Maple_Tree_V1_LOD = { 82011713732658, "Maple" }, -- Maple_Tree_V1_LOD.fbx
	Far_Cedar_V1 = { 101380651262662, "Card" }, -- Forest_Far/Export/Far_Cedar_V1.fbx
	Far_Cedar_V2 = { 122952291412413, "Card" }, -- Forest_Far/Export/Far_Cedar_V2.fbx
	Far_Pine_V1 = { 94816422909159, "Card" }, -- Forest_Far/Export/Far_Pine_V1.fbx
	Far_Pine_V2 = { 138601061520927, "Card" }, -- Forest_Far/Export/Far_Pine_V2.fbx
	Far_Zelkova_V1 = { 96311247284624, "Card" }, -- Forest_Far/Export/Far_Zelkova_V1.fbx
	Far_Maple_V1 = { 115529333059975, "Card" }, -- Forest_Far/Export/Far_Maple_V1.fbx
}
local FAR_PICTURE = 73932459732785 -- Forest_Far/Export/Forest_Far_C.png (before: Forest_Far_B 138162277683781)
for name, d in MODELS do
	assert(d[1] > 0, "ImportMountainKit: fill in the id of " .. name)
end
assert(FAR_PICTURE > 0, "ImportMountainKit: fill in the id of Forest_Far_C.png")
local store, Assets = game:GetService("ServerStorage"), game:GetService("AssetService")
local kit = store:FindFirstChild("MountainKit") or Instance.new("Folder")
kit.Name, kit.Parent = "MountainKit", store
-- the looks: bark from a trunk, crown from the leaves of a tree that is there
local function from(model, part)
	local p = assert(model and model:FindFirstChild(part, true), "ImportMountainKit: no part " .. part .. " to take the pictures from")
	return assert(p:FindFirstChildOfClass("SurfaceAppearance"), "ImportMountainKit: " .. part .. " has no pictures")
end
local forest, kiri = assert(store:FindFirstChild("ForestKit"), "no ForestKit"), assert(store:FindFirstChild("KiriKit"), "no KiriKit")
local function look(model, crown)
	return { bark = from(model, "Trunk"), crown = from(model, crown) }
end
local LOOK = {
	Cedar = look(forest:FindFirstChild("Cedar_Tree_V2_LOD"), "Leaves"),
	Pine = look(forest:FindFirstChild("Pine_Tree_V1_LOD"), "Needles"),
	Zelkova = look(forest:FindFirstChild("Zelkova_Tree_V1_LOD"), "Leaves"),
	Maple = look(kiri:FindFirstChild("Maple_Tree"), "Leaves"),
}
local card = Instance.new("SurfaceAppearance")
card.Name, card.ColorMap, card.AlphaMode = "Forest_Far", "rbxassetid://" .. FAR_PICTURE, Enum.AlphaMode.Transparency
local report = {}
for name, d in MODELS do
	if kit:FindFirstChild(name) then
		continue
	end
	local m = Instance.new("Model")
	m.Name = name
	for _, raw in game:GetObjects("rbxassetid://" .. d[1])[1]:GetDescendants() do
		if raw:IsA("MeshPart") then
			local flat, trunk = d[2] == "Card", raw.Name == "Trunk"
			local p = Assets:CreateMeshPartAsync(Content.fromUri(raw.MeshId), {
				CollisionFidelity = if trunk then Enum.CollisionFidelity.Hull else Enum.CollisionFidelity.Box,
				RenderFidelity = Enum.RenderFidelity.Automatic,
			})
			p.Name, p.Size, p.CFrame, p.PivotOffset = if flat then "Card" else raw.Name, raw.Size, raw.CFrame, raw.PivotOffset
			p.Anchored, p.CanTouch, p.CanCollide, p.CanQuery, p.CastShadow = true, false, trunk, trunk, not flat
			local crown = flat or raw.Name == "Leaves" or raw.Name == "Needles"
			p.Material, p.Color, p.DoubleSided = Enum.Material.SmoothPlastic, Color3.new(1, 1, 1), crown
			local s = if flat then card elseif crown then LOOK[d[2]].crown else LOOK[d[2]].bark
			s:Clone().Parent = p
			p.Parent = m
		end
	end
	assert(#m:GetChildren() == (if d[2] == "Card" then 1 else 3), name .. " has not the parts it should have")
	m.WorldPivot = CFrame.new()
	m:ScaleTo(1 / 0.28)
	m.Parent = kit
	local cf, size = m:GetBoundingBox()
	table.insert(report, ("%s %.1f x %.1f x %.1f, foot %.2f"):format(name, size.X, size.Z, size.Y, cf.Y - size.Y / 2))
end
table.sort(report)
return "ImportMountainKit (W x D x H; cedars 54 and 61 high, pines 56 and 65, zelkova 40, maple 25, each card within 2 of its tree, foot 0):\n" .. (if #report > 0 then table.concat(report, "\n") else "all were there")

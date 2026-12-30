--!nocheck
-- Sakura polish, step 1: the cherry trees again, twigs turned towards the viewer (they lay flat and were seen edge-on, as bright streaks), and the grass tufts
-- for the lawns. Run in EDIT mode in CarGame_MapV2 as the account that owns the uploads. The new trees go into ServerStorage.ForestKit under the OLD names, the
-- ones of 29 Dec move to ServerStorage.ForestKit_Old2 (never delete: SwapCrowns2.luau needs them, also to go back). Safe to run again.
-- Files: branch props, Assets/Props/Sakura_Cloud/Export and Sakura_Fractal/Export (6 models each, same names, NEW content), Meadow_Tuft/Export (2 models). No pictures.
assert(game.PlaceId == 101347881120570, "ImportCrowns2: wrong place, only CarGame_MapV2 (101347881120570)")
local SOFT, PALE, NORMAL, ROUGH = 77158076806202, 74547392006353, 136810884042793, 122422179288723 -- Sakura_Blossom_Soft.png, _Pale.png, _Normal.png, _Rough.png
local MODELS = { -- name in the kit = id of the file named behind it
	Sakura_Tree_B_V1 = 95111420476771, -- Sakura_Cloud_V1.fbx, uploaded again
	Sakura_Tree_B_V1_LOD = 81760104135561, -- Sakura_Cloud_V1_LOD.fbx, uploaded again
	Sakura_Tree_B_V2 = 76514483692116, -- Sakura_Cloud_V2.fbx, uploaded again
	Sakura_Tree_B_V2_LOD = 137788431545876, -- Sakura_Cloud_V2_LOD.fbx, uploaded again
	Sakura_Tree_B_V3 = 95485826484340, -- Sakura_Cloud_V3.fbx, uploaded again
	Sakura_Tree_B_V3_LOD = 83775851009926, -- Sakura_Cloud_V3_LOD.fbx, uploaded again
	Sakura_Fractal_V1 = 93304962187857, -- Sakura_Fractal_V1.fbx, uploaded again
	Sakura_Fractal_V1_LOD = 114347549312243, -- Sakura_Fractal_V1_LOD.fbx, uploaded again
	Sakura_Fractal_V2 = 82728159912365, -- Sakura_Fractal_V2.fbx, uploaded again
	Sakura_Fractal_V2_LOD = 110482697540162, -- Sakura_Fractal_V2_LOD.fbx, uploaded again
	Sakura_Fractal_V3 = 75606609714456, -- Sakura_Fractal_V3.fbx, uploaded again
	Sakura_Fractal_V3_LOD = 71236347373634, -- Sakura_Fractal_V3_LOD.fbx, uploaded again
}
local TUFTS = {
	Meadow_Tuft_V1 = 111122224173294, -- Meadow_Tuft_V1.fbx
	Meadow_Tuft_V2 = 93184476681777, -- Meadow_Tuft_V2.fbx
}
for name, id in TUFTS do
	assert(id > 0, "ImportCrowns2: fill in the id of " .. name)
end
for name, id in { SOFT = SOFT, PALE = PALE, NORMAL = NORMAL, ROUGH = ROUGH } do
	assert(id > 0, "ImportCrowns2: fill in the id of " .. name)
end
for name, id in MODELS do
	assert(id > 0, "ImportCrowns2: fill in the id of " .. name)
end
local store, Assets = game:GetService("ServerStorage"), game:GetService("AssetService")
local kit = assert(store:FindFirstChild("ForestKit"), "ImportCrowns2: no ForestKit")
local old = store:FindFirstChild("ForestKit_Old2") or Instance.new("Folder")
old.Name, old.Parent = "ForestKit_Old2", store
local TINT = { { PALE, Color3.fromRGB(255, 255, 255) }, { SOFT, Color3.fromRGB(255, 255, 255) }, { SOFT, Color3.fromRGB(255, 226, 236) } }
local looks = {} -- one SurfaceAppearance for each tint, cloned
for n, t in TINT do
	local s = Instance.new("SurfaceAppearance")
	s.Name = "Sakura_Blossom_T" .. n
	s.ColorMap, s.NormalMap, s.RoughnessMap = "rbxassetid://" .. t[1], "rbxassetid://" .. NORMAL, "rbxassetid://" .. ROUGH
	s.AlphaMode, s.Color = Enum.AlphaMode.Transparency, t[2]
	looks[n] = s
end
local report = {}
for name, id in MODELS do
	if old:FindFirstChild(name .. "_T1") then
		continue -- done before
	end
	local before = assert(kit:FindFirstChild(name .. "_T1"), "ImportCrowns2: not in ForestKit: " .. name)
	local m = Instance.new("Model")
	for _, raw in game:GetObjects("rbxassetid://" .. id)[1]:GetDescendants() do
		if raw:IsA("MeshPart") then
			local like = assert(before:FindFirstChild(raw.Name), name .. " has an unexpected part " .. raw.Name)
			local trunk = raw.Name == "Trunk"
			local p = Assets:CreateMeshPartAsync(Content.fromUri(raw.MeshId), {
				CollisionFidelity = if trunk then Enum.CollisionFidelity.Hull else Enum.CollisionFidelity.Box,
				RenderFidelity = Enum.RenderFidelity.Automatic,
			})
			p.Name, p.Size, p.CFrame, p.PivotOffset = raw.Name, raw.Size, raw.CFrame, raw.PivotOffset
			p.Anchored, p.CanTouch, p.CanCollide, p.CanQuery = true, false, trunk, trunk
			p.Material, p.Color, p.DoubleSided = Enum.Material.SmoothPlastic, Color3.new(1, 1, 1), raw.Name == "Blossom"
			if raw.Name ~= "Blossom" then
				like:FindFirstChildOfClass("SurfaceAppearance"):Clone().Parent = p
			end
			p.Parent = m
		end
	end
	assert(m:FindFirstChild("Trunk") and m:FindFirstChild("Branches") and m:FindFirstChild("Blossom"), name .. ": Trunk, Branches or Blossom is missing")
	m.WorldPivot = CFrame.new()
	m:ScaleTo(1 / 0.28)
	for n = 1, 3 do
		local was = assert(kit:FindFirstChild(name .. "_T" .. n), "ImportCrowns2: not in ForestKit: " .. name .. "_T" .. n)
		local c = m:Clone()
		c.Name = name .. "_T" .. n
		looks[n]:Clone().Parent = c.Blossom
		was.Parent = old
		c.Parent = kit
	end
	local cf, s = m:GetBoundingBox()
	table.insert(report, ("%s %.1f x %.1f x %.1f, foot %.2f"):format(name, s.X, s.Z, s.Y, cf.Y - s.Y / 2))
end
for name, id in TUFTS do
	if kit:FindFirstChild(name) then
		continue
	end
	local m = Instance.new("Model")
	m.Name = name
	for _, raw in game:GetObjects("rbxassetid://" .. id)[1]:GetDescendants() do
		if raw:IsA("MeshPart") then
			local p = Assets:CreateMeshPartAsync(Content.fromUri(raw.MeshId), { CollisionFidelity = Enum.CollisionFidelity.Box, RenderFidelity = Enum.RenderFidelity.Automatic })
			p.Name, p.Size, p.CFrame, p.PivotOffset = raw.Name, raw.Size, raw.CFrame, raw.PivotOffset
			p.Anchored, p.CanTouch, p.CanCollide, p.CanQuery, p.CastShadow, p.DoubleSided = true, false, false, false, false, true
			p.Material, p.Color = Enum.Material.SmoothPlastic, if raw.Name == "Flowers" then Color3.fromRGB(240, 236, 220) else Color3.fromRGB(82, 112, 52)
			p.Parent = m
		end
	end
	assert(m:FindFirstChild("Blades") and m:FindFirstChild("Flowers"), name .. ": Blades or Flowers is missing")
	m.WorldPivot = CFrame.new()
	m:ScaleTo(1 / 0.28)
	m.Parent = kit
	local cf, size = m:GetBoundingBox()
	table.insert(report, ("%s %.1f x %.1f x %.1f, foot %.2f (about 9 to 10 wide, 1.5 to 1.8 high, foot 0)"):format(name, size.X, size.Z, size.Y, cf.Y - size.Y / 2))
end
table.sort(report)
return "ImportCrowns2, new trees (W x D x H):\n" .. (if #report > 0 then table.concat(report, "\n") else "none, all were there") 

--!nocheck
-- New cherry trees for the sakura forests: round blossom clusters instead of flat sheets. Run in EDIT mode in CarGame_MapV2 as the account that owns the uploads.
-- Puts them into ServerStorage.ForestKit under the OLD names, so that BuildForest and BuildLakeForest use them too; the old ones move to ServerStorage.ForestKit_Old
-- (never delete: SwapCrowns.luau needs them to know which tree is which, and to go back). Safe to run again.
-- Files: branch props, Assets/Props/Sakura_Blossom/Export (4 pictures), Sakura_Cloud/Export and Sakura_Fractal/Export (6 models each). The bark pictures are up already.
assert(game.PlaceId == 101347881120570, "ImportCrowns: wrong place, only CarGame_MapV2 (101347881120570)")
local SOFT, PALE, NORMAL, ROUGH = 77158076806202, 74547392006353, 136810884042793, 122422179288723 -- Sakura_Blossom_Soft.png, _Pale.png, _Normal.png, _Rough.png
local MODELS = { -- name in the kit = id of the file named behind it
	Sakura_Tree_B_V1 = 78608275097260, -- Sakura_Cloud_V1.fbx
	Sakura_Tree_B_V1_LOD = 75851329887978, -- Sakura_Cloud_V1_LOD.fbx
	Sakura_Tree_B_V2 = 87401587268805, -- Sakura_Cloud_V2.fbx
	Sakura_Tree_B_V2_LOD = 113173005449368, -- Sakura_Cloud_V2_LOD.fbx
	Sakura_Tree_B_V3 = 83235806444739, -- Sakura_Cloud_V3.fbx
	Sakura_Tree_B_V3_LOD = 137851313169953, -- Sakura_Cloud_V3_LOD.fbx
	Sakura_Fractal_V1 = 99378838509314, -- Sakura_Fractal_V1.fbx, the new file
	Sakura_Fractal_V1_LOD = 76094566500083, -- Sakura_Fractal_V1_LOD.fbx, new
	Sakura_Fractal_V2 = 138977141364193, -- Sakura_Fractal_V2.fbx, new
	Sakura_Fractal_V2_LOD = 84502578850038, -- Sakura_Fractal_V2_LOD.fbx, new
	Sakura_Fractal_V3 = 105391548485715, -- Sakura_Fractal_V3.fbx, new
	Sakura_Fractal_V3_LOD = 121827710500759, -- Sakura_Fractal_V3_LOD.fbx, new
}
for name, id in { SOFT = SOFT, PALE = PALE, NORMAL = NORMAL, ROUGH = ROUGH } do
	assert(id > 0, "ImportCrowns: fill in the id of " .. name)
end
for name, id in MODELS do
	assert(id > 0, "ImportCrowns: fill in the id of " .. name)
end
local store, Assets = game:GetService("ServerStorage"), game:GetService("AssetService")
local kit = assert(store:FindFirstChild("ForestKit"), "ImportCrowns: no ForestKit")
local old = store:FindFirstChild("ForestKit_Old") or Instance.new("Folder")
old.Name, old.Parent = "ForestKit_Old", store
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
	local before = assert(kit:FindFirstChild(name .. "_T1"), "ImportCrowns: not in ForestKit: " .. name)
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
		local was = assert(kit:FindFirstChild(name .. "_T" .. n), "ImportCrowns: not in ForestKit: " .. name .. "_T" .. n)
		local c = m:Clone()
		c.Name = name .. "_T" .. n
		looks[n]:Clone().Parent = c.Blossom
		was.Parent = old
		c.Parent = kit
	end
	local cf, s = m:GetBoundingBox()
	table.insert(report, ("%s %.1f x %.1f x %.1f, foot %.2f"):format(name, s.X, s.Z, s.Y, cf.Y - s.Y / 2))
end
table.sort(report)
return "ImportCrowns, new trees (W x D x H):\n" .. (if #report > 0 then table.concat(report, "\n") else "none, all were there") 

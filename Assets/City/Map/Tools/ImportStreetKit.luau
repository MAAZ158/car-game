--!nocheck
-- Shinbaya's road wear and paving -> ServerStorage.StreetKit and two MaterialVariants. Run in EDIT mode in CarGame_MapV2 as the account that owns the uploads. Safe to run again.
-- Files: branch props, Assets/Props/Street_Kit/Export (1 .fbx with 25 flat meshes, 10 .png).
assert(game.PlaceId == 101347881120570, "ImportStreetKit: wrong place, only CarGame_MapV2 (101347881120570)")
local MODEL = 139527610579425 -- Street_Sheets.fbx
local PICTURES = { -- ids of the images, not of the decals
	Road_Wear = 139291987778849, Road_Wear_Normal = 106986366576429, Road_Wear_Rough = 115589818635722, Road_Wear_Metal = 121718652582759,
	Street_Pavers = 97567564062621, Street_Pavers_Normal = 131715038567999, Street_Pavers_Rough = 112647326277436,
	Street_Tactile = 124842881228353, Street_Tactile_Normal = 108727411627114, Street_Tactile_Rough = 84045448480436,
}
local TINT = Color3.new(1, 1, 1) -- [TUNE] of the road wear: darker if patches are much lighter than the road, never so dark that they vanish
local TABLE = { -- size x, y, z, middle x, z in studs; lies flat, forward = -Z
	Long_1 = { 19.538, 0.012, 48, -0.81, 0 },
	Long_2 = { 20.153, 0.012, 48, 0.564, 0 },
	Long_3 = { 18.644, 0.012, 48, -1.179, 0 },
	Long_4 = { 20.548, 0.012, 48, 0.588, 0 },
	Long_5 = { 20.118, 0.012, 48, 0.127, 0 },
	Long_6 = { 19.77, 0.012, 48, 0.692, 0 },
	Long_7 = { 16.256, 0.012, 48, -1.949, 0 },
	Long_8 = { 20.17, 0.012, 48, 0.495, 0 },
	Long_9 = { 21.37, 0.012, 48, -0.286, 0 },
	Long_10 = { 15.938, 0.012, 48, 0.738, 0 },
	Short_1 = { 18.74, 0, 13.494, -0.289, -1.662 },
	Short_2 = { 19.867, 0, 15.322, -0.613, -1.276 },
	Short_3 = { 18.855, 0, 18.86, -0.673, -0.028 },
	Short_4 = { 10.071, 0, 17.563, -1.645, -1.034 },
	Short_5 = { 18.74, 0, 16.121, 0.383, -1.636 },
	Short_6 = { 20.428, 0, 18.148, 0.586, 0.208 },
	Grate = { 1.3, 0, 2.6, -0, 0 },
	Tomare = { 4.6, 0, 12.6, -0, 0 },
	Speed30 = { 5, 0, 10, -0, 0 },
	Speed40 = { 5, 0, 10, -0, 0 },
	Arrow = { 2.8, 0, 11.2, -0, 0 },
	Tactile_8 = { 1.07, 0, 8, -0, 0 },
	Tactile_16 = { 1.07, 0, 16, -0, 0 },
	Tactile_32 = { 1.07, 0, 32, -0, 0 },
	Tactile_64 = { 1.07, 0, 64, -0, 0 },
}
assert(MODEL > 0, "ImportStreetKit: fill in the id of Street_Sheets.fbx")
for name, id in PICTURES do
	assert(id > 0, "ImportStreetKit: fill in the id of " .. name)
end
local store, Assets, MS = game:GetService("ServerStorage"), game:GetService("AssetService"), game:GetService("MaterialService")
local function link(name)
	return "rbxassetid://" .. PICTURES[name]
end
local v = MS:FindFirstChild("TokyoPavers") or Instance.new("MaterialVariant")
v.Name, v.BaseMaterial, v.StudsPerTile, v.MaterialPattern = "TokyoPavers", Enum.Material.Pavement, 8.5, Enum.MaterialPattern.Regular
v.ColorMap, v.NormalMap, v.RoughnessMap, v.Parent = link("Street_Pavers"), link("Street_Pavers_Normal"), link("Street_Pavers_Rough"), MS
if store:FindFirstChild("StreetKit") then
	store.StreetKit:Destroy()
end
local kit = Instance.new("Folder")
kit.Name = "StreetKit"
local wear, tactile = Instance.new("SurfaceAppearance"), Instance.new("SurfaceAppearance")
wear.Name, wear.ColorMap, wear.NormalMap, wear.RoughnessMap, wear.MetalnessMap = "Wear", link("Road_Wear"), link("Road_Wear_Normal"), link("Road_Wear_Rough"), link("Road_Wear_Metal")
wear.AlphaMode, wear.Color = Enum.AlphaMode.Transparency, TINT
tactile.Name, tactile.ColorMap, tactile.NormalMap, tactile.RoughnessMap = "Tactile", link("Street_Tactile"), link("Street_Tactile_Normal"), link("Street_Tactile_Rough")
local made, wrong = 0, {}
for _, raw in game:GetObjects("rbxassetid://" .. MODEL)[1]:GetDescendants() do
	if not raw:IsA("MeshPart") then
		continue
	end
	local t = TABLE[raw.Name]
	local size = raw.Size / 0.28
	if not t or math.abs(size.X - t[1]) > 0.3 or math.abs(size.Z - t[3]) > 0.3 or raw.CFrame.LookVector.Z > -0.99 then
		table.insert(wrong, ("%s: size %s, looks to %s"):format(raw.Name, tostring(size), tostring(raw.CFrame.LookVector)))
		continue
	end
	local p = Assets:CreateMeshPartAsync(Content.fromUri(raw.MeshId), { CollisionFidelity = Enum.CollisionFidelity.Box, RenderFidelity = Enum.RenderFidelity.Precise })
	p.Name, p.Size = raw.Name, Vector3.new(t[1], math.max(t[2], 0.01), t[3])
	p:SetAttribute("Middle", Vector3.new(t[4], 0, t[5]))
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow, p.Color, p.Material = true, false, false, false, false, Color3.new(1, 1, 1), Enum.Material.SmoothPlastic
	local s = (if raw.Name:match("^Tactile") then tactile else wear):Clone()
	s.Parent = p
	p.Transparency = if raw.Name:match("^Tactile") then 0 else 0.02 -- at exactly 0 Roblox cuts the picture off at half see-through: hard edges, holes in the paint
	p.Parent = kit
	made += 1
end
kit.Parent = store
local msg = ("ImportStreetKit: %d of 25 sheets; wrong: %s"):format(made, if #wrong > 0 then table.concat(wrong, "; ") else "nothing")
print(msg)
return msg

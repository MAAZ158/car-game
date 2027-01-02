--!nocheck
-- Shinbaya's new fronts: 26 looks for the 7 common buildings -> ServerStorage.TokyoKit. Run in EDIT mode in CarGame_MapV2 as the account that owns the uploads.
-- Files: branch props, Assets/Props/Tokyo_Kit/Export (7 .fbx with several meshes each, 8 .png). Safe to run again: it makes the kit new.
-- Every building is 3 parts: Walls (box, collides, throws the shadow), Details (pipes, AC units, rails, sign boxes: only to look at), Lit (rooms, shops, signs: one picture that glows).
-- Places and sizes come from the table below, not from the import: the meshes of one file lie on top of each other.
assert(game.PlaceId == 101347881120570, "ImportTokyoKit: wrong place, only CarGame_MapV2 (101347881120570)")
local MODELS = { Slim = 97247528348965, Shops = 119136299031634, Corner = 119619799555736, Hotel = 71739078683080, Office = 130085287628826, Tower = 72410439002688, High = 75783748308103, Track = 123105143738825 } -- Tokyo_<name>.fbx; Track: made by trim_tokyo.py
local PICTURES = { -- .png; ids of the images, not of the decals
	Tokyo_Wall = 101824895357708, Tokyo_Wall_Normal = 115035261199201, Tokyo_Wall_Rough = 100679894507049,
	Tokyo_Lit_A = 140344601901475, Tokyo_Lit_A_Glow = 82563710769669, Tokyo_Lit_B = 132201099492710, Tokyo_Lit_B_Glow = 111505940403436, Tokyo_Lit_Rough = 105842679848394,
}
local NIGHT = 0.9 -- [TUNE] EmissiveStrength at night; above about 2 the signs turn white
local TABLE = { -- size x, y, z, middle x, y, z in studs; foot at 0, front -Z
	Slim_V1_Walls = { 26, 72, 38, -0, 36, 0 },
	Slim_V1_Details = { 28.893, 87.714, 44.636, -0, 44.214, -1.354 },
	Slim_V1_Lit = { 24.429, 67.071, 41.743, -0, 33.893, -2.657 },
	Slim_V2_Walls = { 26, 72, 38, -0, 36, 0 },
	Slim_V2_Details = { 28.893, 87.714, 44.636, -0, 44.214, -1.354 },
	Slim_V2_Lit = { 24.429, 63.018, 41.743, -0, 31.866, -2.657 },
	Slim_V3_Walls = { 26, 72, 38, -0, 36, 0 },
	Slim_V3_Details = { 29.411, 77.714, 44.636, -0.259, 39.214, -1.354 },
	Slim_V3_Lit = { 24.429, 67.071, 41.743, -0, 33.893, -2.657 },
	Slim_V4_Walls = { 26, 72, 38, -0, 36, 0 },
	Slim_V4_Details = { 29.411, 85.929, 43.95, -0.259, 43.321, -1.011 },
	Slim_V4_Lit = { 24.429, 66.464, 41.057, -0, 33.589, -2.314 },
	Slim_V5_Walls = { 26, 72, 38, -0, 36, 0 },
	Slim_V5_Details = { 28.893, 87.714, 43.357, -0, 44.214, -0.714 },
	Slim_V5_Lit = { 24.429, 62.661, 40.371, -0, 31.688, -1.971 },
	Slim_V6_Walls = { 26, 72, 38, -0, 36, 0 },
	Slim_V6_Details = { 29.411, 87.714, 44.636, -0.259, 44.214, -1.354 },
	Slim_V6_Lit = { 24.429, 67.071, 41.743, -0, 33.893, -2.657 },
	Shops_V1_Walls = { 34, 100, 46, -0, 50, 0 },
	Shops_V1_Details = { 37.411, 115.714, 52.636, -0.259, 58.214, -1.354 },
	Shops_V1_Lit = { 32.429, 95.071, 49.743, -0, 47.893, -2.657 },
	Shops_V2_Walls = { 34, 100, 46, -0, 50, 0 },
	Shops_V2_Details = { 37.411, 115.714, 52.636, -0.259, 58.214, -1.354 },
	Shops_V2_Lit = { 32.429, 94.464, 49.743, -0, 47.589, -2.657 },
	Shops_V3_Walls = { 34, 100, 46, -0, 50, 0 },
	Shops_V3_Details = { 37.411, 113.929, 52.636, -0.259, 57.321, -1.354 },
	Shops_V3_Lit = { 32.429, 92.781, 49.743, -0, 46.747, -2.657 },
	Shops_V4_Walls = { 34, 100, 46, -0, 50, 0 },
	Shops_V4_Details = { 36.893, 115.714, 52.636, -0, 58.214, -1.354 },
	Shops_V4_Lit = { 32.429, 95.071, 49.743, -0, 47.893, -2.657 },
	Shops_V5_Walls = { 34, 100, 46, -0, 50, 0 },
	Shops_V5_Details = { 37.411, 115.714, 52.636, -0.259, 58.214, -1.354 },
	Shops_V5_Lit = { 33.643, 95.857, 49.743, 0, 48.286, -2.657 },
	Corner_V1_Walls = { 44, 125, 44, -0, 62.5, 0 },
	Corner_V1_Details = { 50.786, 140.714, 50.636, -0, 70.714, -1.354 },
	Corner_V1_Lit = { 45.514, 120.857, 48.636, -0, 60.786, -2.211 },
	Corner_V2_Walls = { 44, 125, 44, -0, 62.5, 0 },
	Corner_V2_Details = { 48.107, 140.714, 50.636, -1.339, 70.714, -1.354 },
	Corner_V2_Lit = { 45.514, 120.071, 48.636, -0, 60.393, -2.211 },
	Corner_V3_Walls = { 44, 125, 44, -0, 62.5, 0 },
	Corner_V3_Details = { 48.107, 140.714, 49.357, 1.339, 70.714, -0.714 },
	Corner_V3_Lit = { 45.514, 119.464, 47.264, -0, 60.089, -1.525 },
	Corner_V4_Walls = { 44, 125, 44, -0, 62.5, 0 },
	Corner_V4_Details = { 50.786, 138.929, 50.636, -0, 69.821, -1.354 },
	Corner_V4_Lit = { 45.514, 120.071, 48.636, -0, 60.393, -2.211 },
	Hotel_V1_Walls = { 46, 150, 46, -0, 75, 0 },
	Hotel_V1_Details = { 52.786, 163.929, 52.636, -0, 82.321, -1.354 },
	Hotel_V1_Lit = { 47.514, 142.484, 50.636, -0, 71.599, -2.211 },
	Hotel_V2_Walls = { 46, 150, 46, -0, 75, 0 },
	Hotel_V2_Details = { 52.786, 163.929, 55.036, -0, 82.321, -2.554 },
	Hotel_V2_Lit = { 47.514, 142.484, 53.036, -0, 71.599, -3.411 },
	Hotel_V3_Walls = { 46, 150, 46, -0, 75, 0 },
	Hotel_V3_Details = { 52.786, 165.714, 55.036, -0, 83.214, -2.554 },
	Hotel_V3_Lit = { 47.514, 142.484, 53.036, -0, 71.599, -3.411 },
	Office_V1_Walls = { 60, 190, 56, -0, 95, 0 },
	Office_V1_Details = { 66.786, 205.714, 61.95, -0, 103.214, -1.011 },
	Office_V1_Lit = { 61.514, 184.464, 59.95, -0, 92.589, -1.868 },
	Office_V2_Walls = { 60, 190, 56, -0, 95, 0 },
	Office_V2_Details = { 64.107, 205.714, 62.636, -1.339, 103.214, -1.354 },
	Office_V2_Lit = { 61.514, 185.857, 60.636, -0, 93.286, -2.211 },
	Office_V3_Walls = { 60, 190, 56, -0, 95, 0 },
	Office_V3_Details = { 66.786, 205.714, 62.636, -0, 103.214, -1.354 },
	Office_V3_Lit = { 61.514, 184.464, 60.636, -0, 92.589, -2.211 },
	Tower_V1_Walls = { 64, 280, 64, -0, 140, 0 },
	Tower_V1_Details = { 68.393, 295.714, 77.036, 1.196, 148.214, -4.554 },
	Tower_V1_Lit = { 65.514, 274.464, 75.036, -0, 137.589, -5.411 },
	Tower_V2_Walls = { 64, 280, 64, -0, 140, 0 },
	Tower_V2_Details = { 70.786, 295.714, 77.036, -0, 148.214, -4.554 },
	Tower_V2_Lit = { 65.514, 275.857, 75.036, -0, 138.286, -5.411 },
	Tower_V3_Walls = { 64, 280, 64, -0, 140, 0 },
	Tower_V3_Details = { 70.786, 293.929, 77.036, -0, 147.321, -4.554 },
	Tower_V3_Lit = { 65.514, 274.464, 75.036, -0, 137.589, -5.411 },
	High_V1_Walls = { 80, 380, 80, -0, 190, 0 },
	High_V1_Details = { 86.786, 395.714, 93.036, -0, 198.214, -4.554 },
	High_V1_Lit = { 81.514, 375.857, 91.036, -0, 188.286, -5.411 },
	High_V2_Walls = { 80, 380, 80, -0, 190, 0 },
	High_V2_Details = { 86.786, 393.929, 93.036, -0, 197.321, -4.554 },
	High_V2_Lit = { 81.514, 374.464, 91.036, -0, 187.589, -5.411 },
	-- beside the railway: the same looks without the signs that stick out more than 3.6 (the train would drive through them); walls are those of the look itself
	ShopsT_V2_Details = { 37.411, 115.714, 51.357, -0.259, 58.214, -0.714 },
	ShopsT_V2_Lit = { 32.429, 94.464, 45.971, -0, 47.589, -0.771 },
	ShopsT_V4_Details = { 36.893, 115.714, 49.411, -0, 58.214, 0.259 },
	ShopsT_V4_Lit = { 32.429, 95.071, 45.971, -0, 47.893, -0.771 },
	ShopsT_V5_Details = { 37.411, 115.714, 51.357, -0.259, 58.214, -0.714 },
	ShopsT_V5_Lit = { 33.643, 95.857, 45.971, -0, 48.286, -0.771 },
	OfficeT_V2_Details = { 64.107, 205.714, 61.357, -1.339, 103.214, -0.714 },
	OfficeT_V2_Lit = { 61.514, 185.857, 56.864, -0, 93.286, -0.325 },
	OfficeT_V3_Details = { 66.786, 205.714, 61.357, -0, 103.214, -0.714 },
	OfficeT_V3_Lit = { 61.514, 184.464, 56.864, -0, 92.589, -0.325 },
	TowerT_V1_Details = { 68.393, 295.714, 66.964, 1.196, 148.214, 0.482 },
	TowerT_V1_Lit = { 65.514, 274.464, 64.864, -0, 137.589, -0.325 },
	TowerT_V2_Details = { 70.786, 295.714, 66.679, -0, 148.214, 0.625 },
	TowerT_V2_Lit = { 65.514, 275.857, 64.864, -0, 138.286, -0.325 },
	HighT_V1_Details = { 86.786, 395.714, 85.357, -0, 198.214, -0.714 },
	HighT_V1_Lit = { 81.514, 375.857, 80.864, -0, 188.286, -0.325 },
}
for _, list in { MODELS, PICTURES } do
	for name, id in list do
		assert(id > 0, "ImportTokyoKit: fill in the id of " .. name)
	end
end
local store, Assets = game:GetService("ServerStorage"), game:GetService("AssetService")
local function link(name)
	return "rbxassetid://" .. PICTURES[name]
end
if store:FindFirstChild("TokyoKit") then
	store.TokyoKit:Destroy()
end
local kit = Instance.new("Folder")
kit.Name = "TokyoKit"
-- One surface each, everything else is a clone: too many new SurfaceAppearances at once stay without a picture in the live game
local looks = Instance.new("Folder")
looks.Name, looks.Parent = "Looks", kit
local function surface(name, map, normal, rough, glow)
	local s = Instance.new("SurfaceAppearance")
	s.Name, s.ColorMap, s.RoughnessMap = name, link(map), link(rough)
	if normal then
		s.NormalMap = link(normal)
	end
	if glow then
		s.EmissiveMaskContent, s.EmissiveStrength = Content.fromUri(link(glow)), NIGHT
	end
	s.Parent = looks
end
surface("Wall", "Tokyo_Wall", "Tokyo_Wall_Normal", "Tokyo_Wall_Rough")
surface("LitA", "Tokyo_Lit_A", nil, "Tokyo_Lit_Rough", "Tokyo_Lit_A_Glow")
surface("LitB", "Tokyo_Lit_B", nil, "Tokyo_Lit_Rough", "Tokyo_Lit_B_Glow")
kit:SetAttribute("Night", NIGHT)
local made, wrong = 0, {}
for kind, id in MODELS do
	for _, raw in game:GetObjects("rbxassetid://" .. id)[1]:GetDescendants() do
		local t = raw:IsA("MeshPart") and TABLE[raw.Name]
		if not t then
			if raw:IsA("MeshPart") then
				table.insert(wrong, raw.Name .. " not in the table")
			end
			continue
		end
		local look, what = raw.Name:match("^(.-)_(%a+)$")
		local size = Vector3.new(t[1], t[2], t[3])
		local off = raw.Size / 0.28 - size
		if off.Magnitude > 0.5 or raw.CFrame.LookVector.Z > -0.99 then
			table.insert(wrong, ("%s is %s turned %s, should be %s"):format(raw.Name, tostring(raw.Size / 0.28), tostring(raw.CFrame.LookVector), tostring(size)))
		end
		local m = kit:FindFirstChild(look)
		if not m then
			m = Instance.new("Model")
			m.Name, m.WorldPivot, m.Parent = look, CFrame.identity, kit
		end
		local p = Assets:CreateMeshPartAsync(Content.fromUri(raw.MeshId), { CollisionFidelity = Enum.CollisionFidelity.Box, RenderFidelity = if what == "Details" then Enum.RenderFidelity.Automatic else Enum.RenderFidelity.Precise }) -- lighter versions of flat pieces turn into boxes (grass of the beach)
		p.Name, p.Size, p.CFrame = what, size, CFrame.new(t[4], t[5], t[6])
		p.Anchored, p.CanTouch, p.Color, p.Material = true, false, Color3.new(1, 1, 1), Enum.Material.SmoothPlastic
		p.CanCollide, p.CanQuery, p.CastShadow = what == "Walls", what == "Walls", what == "Walls"
		p.Parent = m
		made += 1
	end
end
for _, m in kit:GetChildren() do
	local kind, v = m.Name:match("^(%a+)T_(V%d)$")
	if kind then
		kit[kind .. "_" .. v].Walls:Clone().Parent = m
	end
end
local need = 0
for _ in TABLE do
	need += 1
end
kit.Parent = store
local msg = ("ImportTokyoKit: %d of %d parts; wrong: %s"):format(made, need, if #wrong > 0 then table.concat(wrong, "; ") else "nothing")
print(msg)
return msg

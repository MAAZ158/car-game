--!nocheck
-- Shinbaya's street clutter -> ServerStorage.ClutterKit. Run in EDIT mode in CarGame_MapV2 as the account that owns the uploads. Safe to run again.
-- Files: branch props, Assets/Props/Clutter_Kit/Export (Clutter.fbx with all meshes, 4 .png). One surface for everything.
assert(game.PlaceId == 101347881120570, "ImportClutterKit: wrong place, only CarGame_MapV2 (101347881120570)")
local MODEL = 126965872481791 -- Clutter.fbx
local PICTURES = { Clutter = 85137045550425, Clutter_Rough = 120618150427110, Clutter_Metal = 77500083926944, Clutter_Glow = 112195723818273 } -- ids of the images, not of the decals
local TABLE = { -- size x, y, z, middle x, y, z in studs; foot at 0, front -Z
	Pole_Shaft = { 1.681, 39.286, 1.357, -0.195, 19.643, 0 },
	Pole_Top_1 = { 3.421, 37.357, 7, -0.817, 18.678, -2.214 },
	Pole_Top_2 = { 3.313, 37.357, 7, -0.871, 18.678, -2.214 },
	Pole_Top_3 = { 3.313, 37.357, 7, -0.871, 18.678, -2.214 },
	Wires = { 85.746, 15.147, 5.611, -42.857, 29.827, -2.602 },
	Wires_House = { 35.737, 6.906, 0.864, -17.847, 25.534, 0.032 },
	Bikes_1 = { 5.818, 3.668, 6.602, -0.011, 1.856, 0.137 },
	Bikes_2 = { 9.29, 3.668, 6.754, -0.022, 1.856, 0.107 },
	Bikes_3 = { 6.408, 3.668, 1.989, -0.042, 1.856, 0 },
	Railing = { 23.092, 3.046, 0.271, -0, 1.523, 0 },
	Board_1 = { 2.887, 3.857, 3.325, -0.372, 1.929, 1.02 },
	Board_2 = { 2.887, 3.857, 3.325, -0.372, 1.929, 1.02 },
	Board_3 = { 2.887, 3.857, 3.325, -0.372, 1.929, 1.02 },
	Board_4 = { 2.887, 3.857, 3.325, -0.372, 1.929, 1.02 },
	Board_5 = { 2.887, 3.857, 3.325, -0.372, 1.929, 1.02 },
	Board_6 = { 2.887, 3.857, 3.325, -0.372, 1.929, 1.02 },
	Lantern_1 = { 1.421, 2.733, 1.925, -0, 8.902, -0.962 },
	Lantern_2 = { 1.421, 2.733, 1.925, -0, 8.902, -0.962 },
	Lantern_3 = { 1.421, 2.733, 1.925, -0, 8.902, -0.962 },
	Lantern_4 = { 1.421, 2.733, 1.925, -0, 8.902, -0.962 },
	Lanterns_Row_1 = { 40.733, 3.749, 1.207, -0, -0.054, 0 },
	Lanterns_Row_2 = { 40.733, 3.749, 1.207, -0, -0.054, 0 },
	Crates = { 7.346, 4.393, 1.426, -1.333, 2.196, 0.006 },
	Plants_1 = { 8.838, 3.836, 2.914, 0.077, 1.918, 0.139 },
	Plants_2 = { 5.442, 5.444, 3.111, -0.18, 2.722, -0.035 },
	Bags = { 7.812, 4.02, 3.286, -0.737, 1.895, -0.286 },
	Bins = { 5.714, 3.286, 1.864, -0, 1.75, -0.004 },
	Cabinet = { 4.286, 5.357, 1.929, -0, 2.679, 0 },
	Flag_1 = { 2.953, 8.929, 1.385, 0.37, 4.464, 0.022 },
	Flag_2 = { 2.953, 8.929, 1.385, 0.37, 4.464, 0.022 },
	Flag_3 = { 2.953, 8.929, 1.385, 0.37, 4.464, 0.022 },
	Flag_4 = { 2.953, 8.929, 1.385, 0.37, 4.464, 0.022 },
	Flag_5 = { 2.953, 8.929, 1.385, 0.37, 4.464, 0.022 },
	Flag_6 = { 2.953, 8.929, 1.385, 0.37, 4.464, 0.022 },
	Sign_NoParking = { 2.143, 10.357, 0.35, -0, 5.179, -0.061 },
	Signal_Shaft = { 1.143, 23.571, 1.464, -0, 11.786, -0.339 },
	Signal_Arm = { 16.611, 12.317, 1.685, -8.127, 15.444, -0.485 },
	Signal_Green = { 1.071, 1.071, 0, -12.25, 20.268, -0.554 },
	Signal_Amber = { 1.071, 1.071, 0, -13.75, 20.268, -0.554 },
	Signal_Red = { 1.071, 1.071, 0, -15.25, 20.268, -0.554 },
}
assert(MODEL > 0, "ImportClutterKit: fill in the id of Clutter.fbx")
for name, id in PICTURES do
	assert(id > 0, "ImportClutterKit: fill in the id of " .. name)
end
local store, Assets = game:GetService("ServerStorage"), game:GetService("AssetService")
if store:FindFirstChild("ClutterKit") then
	store.ClutterKit:Destroy()
end
local kit = Instance.new("Folder")
kit.Name = "ClutterKit"
local look = Instance.new("SurfaceAppearance")
look.ColorMap, look.RoughnessMap, look.MetalnessMap = "rbxassetid://" .. PICTURES.Clutter, "rbxassetid://" .. PICTURES.Clutter_Rough, "rbxassetid://" .. PICTURES.Clutter_Metal
look.EmissiveMaskContent, look.EmissiveStrength = Content.fromUri("rbxassetid://" .. PICTURES.Clutter_Glow), 0.9
local made, need, wrong = 0, 0, {}
for _ in TABLE do
	need += 1
end
for _, raw in game:GetObjects("rbxassetid://" .. MODEL)[1]:GetDescendants() do
	if not raw:IsA("MeshPart") then
		continue
	end
	local t = TABLE[raw.Name]
	local size = raw.Size / 0.28
	if not t or (size - Vector3.new(t[1], t[2], t[3])).Magnitude > 0.5 or raw.CFrame.LookVector.Z > -0.99 then
		table.insert(wrong, ("%s: size %s, looks to %s"):format(raw.Name, tostring(size), tostring(raw.CFrame.LookVector)))
		continue
	end
	local p = Assets:CreateMeshPartAsync(Content.fromUri(raw.MeshId), { CollisionFidelity = Enum.CollisionFidelity.Box, RenderFidelity = Enum.RenderFidelity.Precise })
	p.Name, p.Size = raw.Name, Vector3.new(math.max(t[1], 0.01), math.max(t[2], 0.01), math.max(t[3], 0.01))
	p:SetAttribute("Middle", Vector3.new(t[4], t[5], t[6]))
	local solid = raw.Name:match("_Shaft$") ~= nil
	p.Anchored, p.CanTouch, p.CanCollide, p.CanQuery, p.CastShadow, p.Color, p.Material = true, false, solid, solid, solid, Color3.new(1, 1, 1), Enum.Material.SmoothPlastic
	local surface = look:Clone()
	if raw.Name:match("^Lantern") then
		surface.EmissiveTint = Color3.fromRGB(205, 160, 112) -- [TUNE] paper, not a lamp: white ones burnt out at night
	end
	surface.Parent = p
	p.Parent = kit
	made += 1
end
kit.Parent = store
local msg = ("ImportClutterKit: %d of %d; wrong: %s"):format(made, need, if #wrong > 0 then table.concat(wrong, "; ") else "nothing")
print(msg)
return msg

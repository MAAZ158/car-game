--!nocheck
-- Fills ServerStorage.MidKit, the glass towers of Midtown and their street tree. Run in EDIT mode in CarGame_MapV2 as the account that owns the uploads (private).
-- Ids that are 0 have to be filled in after uploading; a model without an id is left out and listed. A rerun only adds what is missing.
-- FBX files: branch props, Assets/Props/<Name>/Export, 1 m = 1 stud, front at -Z, pivot at the foot. Mid_*_Palette pictures are not needed.
assert(game.PlaceId == 101347881120570, "ImportMidKit: wrong place, only CarGame_MapV2 (101347881120570)")
local Assets, store = game:GetService("AssetService"), game:GetService("ServerStorage")
local WHITE, WARM = Color3.new(1, 1, 1), Color3.fromRGB(255, 214, 158)
local GLOW = { Mid_Sheet = { 0.7, WHITE }, Mid_Office_Outside = { 0.7, WHITE }, Room_Sheet = { 0.7, WARM }, LightPanel = { 1, WARM } } -- by day and night the same
local IMAGES = {
	-- the same file in all towers: upload once, from Mid_Round/Export
	Mid_Sheet = 134372609731177,
	Mid_Sheet_Normal = 115459446048960,
	Mid_Sheet_Rough = 70508033495294,
	Mid_Sheet_Metal = 95916468283845,
	Mid_Sheet_Emissive = 101338434602618,
	-- from Mid_Office/Export
	Mid_Office_Outside = 119657093836546,
	Mid_Office_Outside_Normal = 88888464373588,
	Mid_Office_Outside_Rough = 120738521585975,
	Mid_Office_Outside_Metal = 82205010014287,
	Mid_Office_Outside_Emissive = 73276854567765,
	-- Zelkova_Tree/Export
	Zelkova_Bark = 103815415813254,
	Zelkova_Bark_Normal = 87190396951760,
	Zelkova_Bark_Rough = 75522901140483,
	Zelkova_Leaves = 116053820469357,
	Zelkova_Leaves_Normal = 126935623879345,
	Zelkova_Leaves_Rough = 111547491458412,
	-- already uploaded for Ginmon (ImportGinKit); same files
	Room_Sheet = 74388306608705,
	Room_Sheet_Normal = 139904433271296,
	Room_Sheet_Rough = 114061933087738,
	Room_Sheet_Metal = 85822822180054,
	Room_Sheet_Emissive = 83389629285006,
	LightPanel = 73113451840699,
	LightPanel_Normal = 81123791345245,
	LightPanel_Rough = 108049456189911,
	LightPanel_Metal = 74993966553663,
	LightPanel_Emissive = 128917794365179,
}
local BOX, HULL, PRECISE = Enum.CollisionFidelity.Box, Enum.CollisionFidelity.Hull, Enum.CollisionFidelity.PreciseConvexDecomposition
local BLUE, GOLD = Color3.fromRGB(120, 165, 200), Color3.fromRGB(255, 189, 107) -- light lines as in the owner's pictures
-- fit = collision of the Body, trim = colour of the light lines
local MODELS = { -- file name on branch props = name in the kit
	Mid_Round = { id = 119912129187208, fit = BOX, trim = BLUE },
	Mid_Slab = { id = 80649046220598, fit = BOX, trim = BLUE },
	Mid_Office = { id = 78164055191365, fit = BOX, trim = BLUE, sheet = "Mid_Office_Outside" },
	Mid_Step = { id = 140454769110809, fit = BOX, trim = BLUE },
	Mid_Twin = { id = 110562719315941, fit = PRECISE, trim = BLUE },
	Mid_Gate = { id = 139251223327856, fit = PRECISE, trim = GOLD },
	Mid_Exchange = { id = 107480385725170, fit = BOX, trim = BLUE },
	Mid_SkyTower = { id = 91719230911723, fit = HULL, trim = GOLD },
	Zelkova_Tree_V3 = { id = 112856508987300, tree = true },
}
local MAPS = { Panels = "LightPanel", Rooms = "Room_Sheet", Trunk = "Zelkova_Bark", Branches = "Zelkova_Bark", Leaves = "Zelkova_Leaves" }
local LEAF = Color3.fromRGB(117, 148, 48)

local kit = store:FindFirstChild("MidKit") or Instance.new("Folder")
kit.Name, kit.Parent = "MidKit", store
local prototypes = {}
for _, s in kit:GetDescendants() do
	if s:IsA("SurfaceAppearance") then
		prototypes[s.Name] = prototypes[s.Name] or s
	end
end
local function url(name)
	local id = IMAGES[name]
	assert(id and id > 0, "ImportMidKit: no picture id for " .. name)
	return "rbxassetid://" .. id
end
local function appearance(p, map) -- surfaces with the same pictures are clones of one prototype (rate limit, see ImportShinKit)
	local s = prototypes[map]
	if s then
		s = s:Clone()
	else
		s = Instance.new("SurfaceAppearance")
		s.Name = map
		s.ColorMap, s.NormalMap, s.RoughnessMap = url(map), url(map .. "_Normal"), url(map .. "_Rough")
		if IMAGES[map .. "_Metal"] then
			s.MetalnessMap = url(map .. "_Metal")
		end
		if GLOW[map] then
			s.EmissiveMaskContent, s.EmissiveStrength, s.EmissiveTint = Content.fromUri(url(map .. "_Emissive")), GLOW[map][1], GLOW[map][2]
		end
		if map == "Zelkova_Leaves" then
			s.AlphaMode = Enum.AlphaMode.Transparency
		end
		prototypes[map] = s
	end
	s.Parent = p
end
local report, waiting = {}, {}
for name, d in MODELS do
	if kit:FindFirstChild(name) then
		continue
	elseif d.id == 0 then
		table.insert(waiting, name)
		continue
	end
	local m, count = Instance.new("Model"), 0
	m.Name = name
	for _, raw in game:GetObjects("rbxassetid://" .. d.id)[1]:GetDescendants() do
		if not raw:IsA("MeshPart") then
			continue
		end
		local neon = if raw.Name == "Trim_Light" then d.trim elseif raw.Name == "Helipad_Light" then Color3.fromRGB(255, 209, 140) else nil
		local map = if raw.Name == "Body" then d.sheet or "Mid_Sheet" else MAPS[raw.Name]
		assert(neon or map, name .. " has an unexpected part " .. raw.Name)
		count += 1
		local solid = raw.Name == "Body" or raw.Name == "Trunk"
		local fit = if raw.Name == "Body" then d.fit elseif raw.Name == "Trunk" then HULL else BOX
		-- Automatic: far away Roblox shows fewer triangles by itself
		local p = Assets:CreateMeshPartAsync(Content.fromUri(raw.MeshId), { CollisionFidelity = fit, RenderFidelity = Enum.RenderFidelity.Automatic })
		p.Name, p.Size, p.CFrame, p.PivotOffset = raw.Name, raw.Size, raw.CFrame, raw.PivotOffset
		p.Anchored, p.CanTouch, p.CanCollide, p.CanQuery, p.CastShadow = true, false, solid, solid, solid or raw.Name == "Leaves"
		if neon then
			p.Material, p.Color = Enum.Material.Neon, neon
		else
			p.Material, p.Color, p.DoubleSided = Enum.Material.SmoothPlastic, if raw.Name == "Leaves" then LEAF else WHITE, raw.Name == "Leaves"
			appearance(p, map)
		end
		p.Parent = m
	end
	m.WorldPivot = CFrame.new()
	m:ScaleTo(1 / 0.28)
	m.Parent = kit
	local cf, s = m:GetBoundingBox()
	table.insert(report, ("%s %.1f x %.1f x %.1f, foot %.2f, %d parts"):format(name, s.X, s.Z, s.Y, cf.Y - s.Y / 2, count))
end
table.sort(report)
table.sort(waiting)
return "ImportMidKit, added (W x D x H):\n" .. table.concat(report, "\n") .. "\nwithout id: " .. table.concat(waiting, ", ")

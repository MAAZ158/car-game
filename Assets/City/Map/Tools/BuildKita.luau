--!nocheck
-- Kita, step 2: buildings, ways to the doors, trees, lantern strings, red gates, the garden bridge. Run in EDIT mode in CarGame_MapV2 after BuildKitaGround
-- and ImportKitaKit. Reads ServerStorage.MapV2Data.KitaBuildings (Data/kita_buildings.json as text; made by Tools/kita/houses.py).
-- A rerun replaces City.Kita.Buildings. It cuts ground that would come up through a floor; for the untouched ground run BuildKitaGround first.
assert(game.PlaceId == 101347881120570, "BuildKita: wrong place, only CarGame_MapV2 (101347881120570)")
local CS, HS, store = game:GetService("CollectionService"), game:GetService("HttpService"), game:GetService("ServerStorage")
local D = HS:JSONDecode(store:WaitForChild("MapV2Data"):WaitForChild("KitaBuildings").Value)
local kits = {}
for _, k in { "KitaKit", "MidKit", "MapKit", "CityKit", "KiriKit", "NishiKit" } do
	table.insert(kits, store:FindFirstChild(k))
end
local TAG, M = "MapV2Kita", Enum.Material
local district = assert(workspace.City:FindFirstChild("Kita"), "BuildKita: run BuildKitaGround first")
local base = assert(district:FindFirstChild("Ground"), "BuildKita: run BuildKitaGround first")
local old = district:FindFirstChild("Buildings")
if old then
	old:Destroy()
end
local root = Instance.new("Folder")
root.Name = "Buildings"
root.Parent = district
local rgb = Color3.fromRGB
local STONE, STEP, PAVE, STEEL, WOOD, WARM = rgb(112, 107, 99), rgb(146, 138, 125), rgb(128, 121, 110), rgb(74, 82, 84), rgb(92, 58, 42), rgb(255, 176, 96)
local made, missing = { parts = 0 }, {}
local up = Vector3.yAxis
local V3 = Vector3.new

local terrain, solid, others = RaycastParams.new(), RaycastParams.new(), OverlapParams.new()
terrain.FilterType, terrain.FilterDescendantsInstances, terrain.IgnoreWater = Enum.RaycastFilterType.Include, { workspace.Terrain }, true
solid.FilterType, solid.FilterDescendantsInstances = Enum.RaycastFilterType.Exclude, { workspace.Terrain, root }
others.FilterType, others.FilterDescendantsInstances = Enum.RaycastFilterType.Exclude, { workspace.Terrain, root }
local function land(x, z) -- the terrain alone
	local t = workspace:Raycast(V3(x, 130, z), V3(0, -200, 0), terrain)
	return if t then t.Position.Y else 30
end
local GHOST = { CanCollide = false, CanQuery = false }
local function part(name, size, cf, color, mat, more, parent)
	local p = Instance.new("Part")
	p.Name, p.Anchored, p.CanTouch, p.Size, p.CFrame, p.Color, p.Material, p.CastShadow = name, true, false, size, cf, color, mat, false
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	for k, v in more or {} do
		p[k] = v
	end
	if mat == M.Neon then
		p:SetAttribute("NeonColor", color)
		CS:AddTag(p, "StreetLight")
	end
	p.Parent = parent or root
	made.parts += 1
	return p
end
local function cylinder(name, d, h, at --[[foot]], color, mat, more, parent)
	local p = part(name, Vector3.new(h, d, d), CFrame.new(at + Vector3.new(0, h / 2, 0)) * CFrame.Angles(0, 0, math.pi / 2), color, mat, more, parent)
	p.Shape = Enum.PartType.Cylinder
	return p
end
local function place(name, cf, scale)
	local src
	for _, k in kits do
		src = src or k:FindFirstChild(name)
	end
	if not src then
		missing[name] = (missing[name] or 0) + 1
		return nil
	end
	local m = src:Clone()
	if scale then
		m:ScaleTo(m:GetScale() * scale)
	end
	m:PivotTo(cf)
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") and p.Material == M.Neon and p.Name ~= "Hot" and not p:GetAttribute("NeonColor") then -- Hot: glowing metal, by day too
			p:SetAttribute("NeonColor", p.Color)
			CS:AddTag(p, "StreetLight")
		end
	end
	m.Parent = root
	return m
end

local function air(cf, size)
	workspace.Terrain:FillBlock(cf, size, M.Air)
end
local function clear(cf, w, len, top) -- ground that would come up through a slab goes
	for _, deeper in { 0, 2, 4 } do
		local high = false
		for u = -0.48, 0.481, 0.12 do
			for v = -0.48, 0.481, 0.12 do
				local q = cf * V3(u * w, 0, v * len)
				high = high or land(q.X, q.Z) > q.Y - 0.05
			end
		end
		if not high then
			return
		end
		air(cf * CFrame.new(0, (top or 9) / 2 - 2 - deeper / 2, 0), V3(w + 1, (top or 9) + deeper, len))
		if deeper < 4 then
			task.wait(0.1) -- raycasts see dug ground only some frames later; without this it always digs 6 deep
		end
	end
end


local function lamp(at, range, bright, color, night) -- night: on with the street lamps, else always
	local p = part("RoomLight", Vector3.one * 0.4, CFrame.new(at), WARM, if night then M.Neon else M.SmoothPlastic, { Transparency = 1, CanCollide = false, CanQuery = false })
	local l = Instance.new("PointLight")
	l.Range, l.Brightness, l.Color, l.Shadows, l.Parent = range, bright, color or rgb(255, 200, 130), false, p
end

-- 1. Buildings: { kind, x, z, height of the floor, angle, look, planned ground before the door (-1 = stands on a finished yard) }
local SIZE = {
	House = { 27, 33 }, House_B = { 27, 33 }, HillHouse = { 31, 31 }, Bar = { 18, 22 }, Shop = { 21, 37 }, RowHouse = { 21, 37 }, CornerStore = { 29, 29 }, ModernHouse = { 25, 29 }, OldHouse = { 31, 31 },
	Apartment = { 47, 33 }, Storehouse = { 19, 29 }, TeaHouse = { 43, 31 },
}
local LOOK = { -- dark wood, honey wood, cream plaster
	House = { "Kita_House_V1", "Kita_House_V2_Honey", "Kita_House_V1_Cream", "Kita_House_V2", "Kita_House_V1_Honey", "Kita_House_V2_Cream" },
	House_B = { "Kita_House_B_Cream", "Kita_House_B", "Kita_House_B_Honey" },
	HillHouse = { "Kita_HillHouse", "Kita_HillHouse_Honey" },
	Bar = { "Kita_Bar_V1", "Kita_Bar_V2_Honey", "Kita_Bar_V1_Honey", "Kita_Bar_V2" },
}
local KIRI = { Shop = true, RowHouse = true, ModernHouse = true, CornerStore = true, Apartment = true, OldHouse = true, Storehouse = true, TempleHall = true }
local OUT, IN = rgb(255, 215, 162), rgb(255, 214, 158)
-- real lights { x, y, z in studs seen from the foot, front at -Z; range, brightness, 1 = only at night }; few, for phones
local LIGHTS = {
	Inn = { { 0, 9, -8, 30, 0.2 }, { 0, 14, -34, 46, 0.4, 1 }, { -36, 30, 0, 40, 0.32, 1 }, { 36, 30, 0, 40, 0.32, 1 } },
	Salon = { { 0, 8, -1, 26, 0.18 }, { 0, 9, -18, 26, 0.28, 1 } },
	Arcade = { { 0, 10, 2, 34, 0.14 }, { 0, 12, -30, 44, 0.4, 1 }, { 34, 12, 0, 40, 0.36, 1 } },
	BathHouse = { { 0, 14, -2, 40, 0.16 }, { 0, 12, -33, 44, 0.36, 1 }, { 32, 15, 0, 34, 0.24, 1 }, { -32, 15, 0, 34, 0.24, 1 } },
	MusicHall = { { 0, 17, 6, 50, 0.14 }, { 0, 13, -39, 46, 0.36, 1 }, { 41, 11, 0, 34, 0.24, 1 }, { -41, 11, 0, 34, 0.24, 1 } },
	TeaHouse = { { 0, 7, 0, 26, 0.16 }, { 0, 8, -14, 30, 0.32, 1 }, { 0, 8, 14, 26, 0.24, 1 } },
	FireTower = { { 0, 74, 0, 50, 0.36, 1 } },
	Bar = { { 0, 7, 0, 16, 0.16 }, { 0, 8, -12, 22, 0.24, 1 } },
}
local PINK = { Arcade = rgb(255, 120, 200) }
local LEG0, LEG1 = 3.18, 2.4
local function tower(m, cf) -- Roblox closes the hatch in the platform with the body's collision: invisible boxes instead, the steps keep their own. In metres
	m.Body.CanCollide, m.Body.CanQuery = false, false
	local function block(x0, x1, y0, y1, z0, z1)
		part("TowerBlock", V3(x1 - x0, y1 - y0, z1 - z0) / 0.28, cf * CFrame.new(V3(x0 + x1, y0 + y1, z0 + z1) / 0.56), STONE, M.SmoothPlastic, { Transparency = 1, CanQuery = false }, m)
	end
	block(-3.4, 3.4, 19.4, 19.6, -3.4, 1.84) -- platform around the hatch
	block(1, 3.4, 19.4, 19.6, 1.84, 3.4)
	block(-3.4, -1.6, 19.4, 19.6, 1.84, 3.4)
	block(-1.6, 1, 19.4, 19.6, 3.26, 3.4)
	block(-1.75, 1.75, 19.6, 23, -1.75, 1.75) -- closed room
	block(1, 1.08, 19.6, 20.7, 1.8, 3.4) -- rail of the hatch
	for _, u in { -3.35, 3.25 } do
		block(-3.4, 3.4, 19.6, 20.72, u, u + 0.1)
		block(u, u + 0.1, 19.6, 20.72, -3.4, 3.4)
	end
	for _, u in { -1, 1 } do
		for _, v in { -1, 1 } do
			local a, b = cf * (V3(u * LEG0, 0, v * LEG0) / 0.28), cf * (V3(u * LEG1, 19.4, v * LEG1) / 0.28)
			part("TowerBlock", V3(1.3, 1.3, (b - a).Magnitude), CFrame.lookAt((a + b) / 2, b), STONE, M.SmoothPlastic, { Transparency = 1, CanQuery = false }, m)
		end
	end
end
local BATH = { -- the bath house as boxes in metres { x0, x1, y0, y1, z0, z1 }, front at -Z: its own collision lay as a slope over the lockers
	{ -6.85, 6.85, 0, 0.24, -5.33, 4.1 }, { -3, 3, 0, 0.24, -7.3, -5.3 }, { -4, 4, 0, 0.12, -8.35, -7.3 }, -- floor, porch, step
	{ -6.9, -6.7, 0, 5.4, -5.375, 4.175 }, { 6.7, 6.9, 0, 5.4, -5.375, 4.175 }, { -6.9, 6.9, 0, 5.4, 4, 4.175 }, -- walls
	{ -6.9, -2.2, 0, 5.4, -5.375, -5.2 }, { 2.2, 6.9, 0, 5.4, -5.375, -5.2 }, { -2.2, 2.2, 3, 5.4, -5.375, -5.2 },
	{ -3, -2.84, 0, 3.1, -7.1, -5.375 }, { 2.84, 3, 0, 3.1, -7.1, -5.375 }, { -3, 3, 3.1, 3.3, -8.4, -5.375 }, -- porch: sides, roof, doors, shoe lockers
	{ -2.84, -1.42, 0, 3, -7.1, -7 }, { 1.42, 2.84, 0, 3, -7.1, -7 }, { -2.84, -2.48, 0.24, 2.06, -6.9, -5.32 }, { 2.48, 2.84, 0.24, 2.06, -6.9, -5.32 },
	{ -2.3, 2.3, 0.24, 0.84, -2.52, -2.33 }, { -2.3, 2.3, 0.24, 0.84, 0.43, 0.62 }, { -2.32, -2.13, 0.24, 0.84, -2.5, 0.6 }, { 2.13, 2.32, 0.24, 0.84, -2.5, 0.6 }, -- big tub, its step
	{ 0.85, 1.75, 0.24, 0.54, 0.63, 0.97 },
	{ -3.2, 2.45, 0.24, 0.9, 2.72, 2.9 }, { -3.2, -3, 0.24, 0.9, 2.9, 4 }, { 2.25, 2.45, 0.24, 0.9, 2.9, 4 }, { -0.05, 0.95, 0.24, 0.56, 2.36, 2.72 }, -- second bath, its step
	{ -6.7, -6.16, 0.24, 0.88, -3.53, 2.35 }, { 6.16, 6.7, 0.24, 0.88, -0.6, 2.34 }, -- washing places
	{ 6.1, 6.7, 0.24, 2.55, -5, -2.4 }, { 4.62, 5, 0.24, 0.7, -4.6, -3 }, { 4.35, 6.7, 0.24, 2.6, 2.95, 4 }, -- lockers, bench, store room
	{ -3.52, -3.24, 0.24, 4.2, -3.73, -3.47 }, { 3.24, 3.52, 0.24, 4.2, -3.73, -3.47 }, { -3.52, -3.24, 0.24, 4.2, 0.07, 0.33 }, { 3.24, 3.52, 0.24, 4.2, 0.07, 0.33 }, -- posts
	{ -3.52, -3.24, 0.24, 4.2, 3.74, 4 }, { 3.24, 3.52, 0.24, 4.2, 3.74, 4 },
	{ -3.4, 3.3, 0, 3.6, 4.175, 7.92 }, { 3.3, 6.75, 0, 3.3, 4.175, 7.12 }, { -6.38, -4.22, 0, 0.66, 5.82, 7.98 }, { -5.8, -4.8, 0.66, 12, 6.4, 7.4 }, -- sheds, chimney
}
local function bath(m, cf)
	m.Body.CanCollide, m.Body.CanQuery = false, false
	for _, b in BATH do
		part("BathBlock", V3(b[2] - b[1], b[4] - b[3], b[6] - b[5]) / 0.28, cf * CFrame.new(V3(b[1] + b[2], b[3] + b[4], b[5] + b[6]) / 0.56), STONE, M.SmoothPlastic, { Transparency = 1, CanQuery = false }, m)
	end
end
local floors, count, onStreet, high, moved = {}, 0, {}, 0, 0
local streets = RaycastParams.new()
streets.FilterType, streets.FilterDescendantsInstances = Enum.RaycastFilterType.Include, { base }
local function way(x, z) -- a street, step, yard or path of the ground step here
	local hit = workspace:Raycast(V3(x, 130, z), up * -200, streets)
	local n = hit and hit.Instance.Name
	return if n == "Street" or n == "Step" or n == "Path" or n == "StairWall" or n == "RoadWall" or n == "CuttingWall" then hit else nil
end
local function slab(q, y) -- the street surface where way q starts, up to 6 inside it; y = about the height of the house
	local out = (V3(q[1], 0, q[2]) - V3(q[3], 0, q[4])).Unit
	for d = 0, 6, 0.5 do
		local p = V3(q[1], y + 14, q[2]) + out * d
		local hit = workspace:Raycast(p, up * -30, solid)
		local n = hit and hit.Instance.Name
		if hit and hit.Instance.CanCollide and hit.Normal.Y > 0.8 and n ~= "StreetKerb" and n ~= "KerbBevel" and n ~= "RoadWall" and n ~= "GuardRail" and hit.Position.Y - land(p.X, p.Z) < 9 then -- the ground is dug out under and beside a slab
			return hit.Position + up * 0.03
		end
	end
	return nil
end
local wayOf = {}
for _, q in D.ways do
	wayOf[q[5]] = q
end
for i, q in D.items do
	local kind, x, z, y, a, look, plan = table.unpack(q)
	local cf = CFrame.new(x, y, z) * CFrame.Angles(0, math.rad(a), 0)
	local s = SIZE[kind]
	if plan < 0 then -- yards were measured or laid by step 1: stand on them
		local hit = workspace:Raycast(V3(x, y + 4, z), up * -8, streets)
		y = if hit then hit.Position.Y else y
		cf = CFrame.new(x, y, z) * cf.Rotation
	elseif s then
		local f = cf * V3(0, 0, -s[2] / 2 - 1.5)
		local d = math.clamp(land(f.X, f.Z) - plan, -2.5, 2.5) -- the ground was corrected after the plan
		local from = d < 0 and wayOf[i] and slab(wayOf[i], y)
		if from then -- no lower than the street: the ditch beside its slab is not the ground
			d = math.max(d, math.min(0, from.Y + 0.1 - y))
		end
		moved = math.max(moved, math.abs(d))
		cf += up * d
		y += d
		local low = y
		for u = -0.5, 0.5, 0.25 do
			for v = -0.5, 0.5, 0.25 do
				local p = cf * V3(u * s[1], 0, v * s[2])
				low = math.min(low, land(p.X, p.Z))
				if math.abs(u) < 0.5 and math.abs(v) < 0.5 and way(p.X, p.Z) then
					onStreet[("%s (%d, %d)"):format(kind, x, z)] = 1
				end
			end
		end
		high = math.max(high, y - low)
		clear(cf, s[1] + (if kind == "Bar" then 4 else 0), s[2] + (if kind == "Bar" then 2 else 0), 14) -- the bars are open to walk in
		local h = y - low + 3
		part("Foot", V3(s[1], h, s[2]), cf * CFrame.new(0, -h / 2, 0), STONE, M.Slate) -- stone wall that levels the slope
		if y - low > 3 then
			part("FootEdge", V3(s[1] + 0.8, 0.7, s[2] + 0.8), cf * CFrame.new(0, -0.37, 0), STEP, M.Slate)
		end
	end
	floors[i] = cf
	local list = LOOK[kind]
	local m = place(if list then list[look % #list + 1] elseif KIRI[kind] then "Kiri_" .. kind elseif kind == "Playground" then "Nishi_Playground" else "Kita_" .. kind, cf)
	if m then
		count += 1
		if kind == "FireTower" then
			tower(m, cf)
		elseif kind == "BathHouse" then
			bath(m, cf)
		end
		local rooms = m:FindFirstChild("Rooms")
		if rooms and kind ~= "MusicHall" then -- its posters and lit windows are in Rooms; far away a plain warm block shows instead of the furniture (GinRooms.client.luau)
			CS:AddTag(rooms, "GinRooms")
			part("RoomsFar", rooms.Size * V3(0.85, 0.6, 0.75), rooms.CFrame, rgb(150, 122, 88), M.Neon, { Transparency = 1, CanCollide = false, CanQuery = false, CastShadow = false }, m)
		end
		for k, l in LIGHTS[kind] or {} do
			if kind ~= "Bar" or l[6] or look % 2 == 0 then
				lamp(cf * V3(l[1], l[2], l[3]), l[4], l[5], if l[6] then PINK[kind] or OUT else IN, l[6] == 1)
			end
		end
	end
	if i % 25 == 0 then
		task.wait()
	end
end

local removed = store:FindFirstChild("Kita_Removed") or Instance.new("Folder")
removed.Name, removed.Parent = "Kita_Removed", store
local opened = 0
local RAIL, STAIR = { RoadWall = true, GuardRail = true }, { StairWall = true }
local function openWall(a, b, w, names) -- cuts the way from a to b out of the walls and rails beside the streets; the originals go to Kita_Removed
	local dir, len = ((b - a) * V3(1, 0, 1)).Unit, ((b - a) * V3(1, 0, 1)).Magnitude
	local params = OverlapParams.new()
	params.FilterType, params.FilterDescendantsInstances = Enum.RaycastFilterType.Exclude, { workspace.Terrain, root }
	for _, p in workspace:GetPartBoundsInBox(CFrame.lookAt((a + b) / 2, (a + b) / 2 + dir), V3(w, 24, len + 8), params) do
		if (names or RAIL)[p.Name] then
			local alongX = p.Size.X > p.Size.Z
			local axis, long = if alongX then p.CFrame.RightVector else p.CFrame.LookVector, math.max(p.Size.X, p.Size.Z)
			local from, to
			for t = -long / 2, long / 2, 0.25 do
				local v = (p.Position + axis * t - a) * V3(1, 0, 1)
				local s = v:Dot(dir)
				if s > -4 and s < len + 4 and (v - dir * s).Magnitude < w / 2 + 0.3 then
					from, to = from or t, t
				end
			end
			if from then
				for _, q in { { -long / 2, from }, { to, long / 2 } } do
					if q[2] - q[1] > 0.4 then
						local k = p:Clone()
						k.Size = if alongX then V3(q[2] - q[1], p.Size.Y, p.Size.Z) else V3(p.Size.X, p.Size.Y, q[2] - q[1])
						k.CFrame = p.CFrame + axis * ((q[1] + q[2]) / 2)
						k.Parent = p.Parent
					end
				end
				p.Parent = removed
				opened += 1
			end
		end
	end
end
-- 2. Ways from the street to the door { street x, z, front x, z, number of the building, width }: a stone path, steps where it is steep
local steep = 0
local function lay(a, b, w) -- a stone path from a to b, steps where it is steep
	local flat = ((a - b) * V3(1, 0, 1)).Magnitude
	local rise = b.Y - a.Y
	if math.abs(rise) / flat < 0.3 then
		local cf, len = CFrame.lookAt((a + b) / 2, b), (b - a).Magnitude
		clear(cf, w, len)
		part("DoorWay", V3(w, 2, len + 0.3), cf * CFrame.new(0, -1, 0), PAVE, M.Pavement)
	else
		steep += 1
		local n = math.ceil(math.abs(rise) / 0.9)
		local dir = ((b - a) * V3(1, 0, 1)).Unit
		for i = 1, n do
			local at = a + dir * ((i - 0.5) * flat / n) + up * (rise * (if rise > 0 then i / n else (i - 1) / n))
			local cf = CFrame.lookAt(at, at + dir)
			clear(cf, w, math.max(flat / n, 1), 8)
			part("DoorStep", V3(w, 3, flat / n + 0.3), cf * CFrame.new(0, -1.5, 0), STEP, M.Slate)
		end
	end
end
for _, q in D.ways do
	local floor = floors[q[5]]
	local b = V3(q[3], floor.Y + 0.02, q[4])
	openWall(V3(q[1], b.Y, q[2]), b, q[6])
	local a = slab(q, b.Y) or V3(q[1], land(q[1], q[2]) + 0.1, q[2])
	lay(a, b, q[6])
end
-- the open places have no way in the data: a wide path from the bar or the edge of the yard to the street before it
local FRONT = { Bar = 17, Arcade = 44, BathHouse = 26, TempleHall = 16 }
local list = {}
for i, q in D.items do
	table.insert(list, { q[1], floors[i], FRONT[q[1]] })
	if q[1] == "Arcade" then -- open on its right side too
		table.insert(list, { q[1], floors[i] * CFrame.Angles(0, -math.pi / 2, 0), 40 })
	end
end
for _, q in list do
	local w = q[3]
	if w then
		local cf = q[2]
		local from, to, y0, y1 = if q[1] == "Bar" then SIZE.Bar[2] / 2 else nil, nil, cf.Y, nil
		for _, u in { 0, -0.48, 0.48 } do -- until its whole width has reached the street
			for t = if q[1] == "Bar" then 11 else 12, 48, 0.25 do
				local p = cf * V3(u * w, 0, -t)
				local hit = workspace:Raycast(V3(p.X, cf.Y + 9, p.Z), up * -20, solid)
				if hit and hit.Instance.Name == "Yard" then
					if u == 0 then
						from, y0 = t, hit.Position.Y
					end
				elseif hit and hit.Normal.Y > 0.8 and (hit.Instance.Name == "Street" or hit.Instance:GetAttribute("RoadId") ~= nil) and not RAIL[hit.Instance.Name] then
					if not to or t > to then
						to, y1 = t, hit.Position.Y
					end
					break
				end
			end
		end
		if from and to and to - from < 30 then
			lay(cf * V3(0, y1 + 0.03 - cf.Y, -to - 0.5), cf * V3(0, y0 + 0.02 - cf.Y, -from + 0.3), w)
		end
	elseif q[1] == "Inn" or q[1] == "Salon" then -- their yards lie beside a stair: the low wall between them opens before the door
		local cf = q[2]
		local gap = if q[1] == "Inn" then 14 else 10
		openWall((cf * CFrame.new(0, 0, -40)).Position, (cf * CFrame.new(0, 0, -28)).Position, gap, STAIR)
		local from
		for t = 20, 42, 0.25 do
			local p = cf * V3(0, 0, -t)
			local hit = workspace:Raycast(V3(p.X, cf.Y + 9, p.Z), up * -14, streets)
			if hit and hit.Instance.Name == "Yard" then
				from = t
			elseif from and hit and hit.Instance.Name == "Step" then
				part("DoorWay", V3(gap, 2, t - from + 0.8), cf * CFrame.new(0, -1.08, -(from + t) / 2), PAVE, M.Pavement)
				break
			end
		end
	end
end

-- 3. Trees, bushes, garden walls, hedges, machines, food carts
local solidRoot = RaycastParams.new()
solidRoot.FilterType, solidRoot.FilterDescendantsInstances = Enum.RaycastFilterType.Include, { root }
local TREES = { "Maple_Tree", "Pine_Tree", "Zelkova_Tree_V3", "Sakura_Tree_B" } -- the last one: plum garden
local trees = 0
local function free(x, z) -- 4 beside every street, step and path
	for k = 0, 7 do
		if way(x + math.cos(k * math.pi / 4) * 4, z + math.sin(k * math.pi / 4) * 4) then
			return false
		end
	end
	local hit = workspace:Raycast(V3(x, 130, z), up * -200, solidRoot)
	return not way(x, z) and not (hit and (hit.Instance.Name == "Body" or hit.Instance.Name == "Foot" or hit.Instance.Name == "FootEdge" or hit.Instance.Name == "DoorWay" or hit.Instance.Name == "DoorStep"))
end
for i, t in D.trees do
	for r = 1, 6 do -- a trunk beside a lane moves away from it
		if free(t[1], t[2]) then
			break
		end
		for k = 0, 7 do
			local x, z = t[1] + math.cos(k * math.pi / 4) * r * 1.5, t[2] + math.sin(k * math.pi / 4) * r * 1.5
			if free(x, z) then
				t[1], t[2] = x, z
				break
			end
		end
	end
	if not way(t[1], t[2]) and place(TREES[t[3]], CFrame.new(t[1], land(t[1], t[2]) - 0.4, t[2]) * CFrame.Angles(0, i * 2.4, 0), t[4]) then
		trees += 1
	end
end
local rng = Random.new(9)
for _, b in D.bushes do
	if not way(b[1], b[2]) then
		local k = rng:NextNumber(0.85, 1.15)
		local p = part("Bush", Vector3.one * b[3] * 2.4, CFrame.new(b[1], land(b[1], b[2]) + b[3] * 0.6, b[2]) * CFrame.Angles(0, rng:NextNumber(0, 6), 0), rgb(58 * k, 92 * k, 46 * k), M.LeafyGrass, { CanCollide = false, CanQuery = false })
		p.Shape = Enum.PartType.Ball
	end
end
for _, w in D.walls do -- 1 stone wall, 2 hedge; in two pieces, they follow the slope
	local m = { (w[1] + w[3]) / 2, (w[2] + w[4]) / 2 }
	for _, q in { { w[1], w[2], m[1], m[2] }, { m[1], m[2], w[3], w[4] } } do
		local a, b = V3(q[1], land(q[1], q[2]), q[2]), V3(q[3], land(q[3], q[4]), q[4])
		local cf, len = CFrame.lookAt((a + b) / 2, b), (b - a).Magnitude
		if math.abs(a.Y - b.Y) < len * 0.7 and not way(q[1], q[2]) and not way(q[3], q[4]) then
			if w[5] == 1 then
				part("GardenWall", V3(0.9, 5.5, len + 0.2), cf * CFrame.new(0, 1.2, 0), STONE, M.Slate)
			else
				part("Hedge", V3(2.2, 5, len + 0.2), cf * CFrame.new(0, 1.5, 0), rgb(56, 88, 46), M.LeafyGrass)
			end
		end
	end
end
local function onFloor(x, z, y) -- the foot of the house, a way or the ground
	local hit = workspace:Raycast(V3(x, y + 3, z), up * -9, streets)
	return math.max(land(x, z), if hit then hit.Position.Y else -99)
end
for _, v in D.vend do
	if not way(v[1], v[2]) then
		place("Kiri_VendingMachine", CFrame.new(v[1], onFloor(v[1], v[2], v[3]), v[2]) * CFrame.Angles(0, math.rad(v[4]), 0))
	end
end
for _, c in D.carts do
	place(c[1], CFrame.new(c[2], onFloor(c[2], c[3], c[5]), c[3]) * CFrame.Angles(0, math.rad(c[4]), 0))
end

-- 4. Strings of small red lanterns across the alley; red gates over the lantern stairs { x, z, angle }; bridge in the plum garden
local RED, GATE = rgb(255, 92, 52), rgb(168, 52, 38)
for k, q in D.strings do
	local y = land((q[1] + q[3]) / 2, (q[2] + q[4]) / 2)
	local a, b = V3(q[1], y + 15.5, q[2]), V3(q[3], y + 15.5, q[4])
	for _, p in { a, b } do
		local g = land(p.X, p.Z)
		cylinder("StringPost", 0.6, y + 16 - g, V3(p.X, g - 0.5, p.Z), WOOD, M.Wood)
	end
	local last = a
	for i = 1, 6 do -- hangs through a little
		local t = i / 6
		local p = a:Lerp(b, t) - up * (4 * t * (1 - t) * 1.6)
		part("String", V3(0.12, 0.12, (p - last).Magnitude), CFrame.lookAt((p + last) / 2, p), rgb(40, 34, 32), M.SmoothPlastic, GHOST)
		if i < 6 then
			part("StringLantern", V3(1.3, 1.6, 1.3), CFrame.new(p - up * 1), if (i + k) % 3 == 0 then WARM else RED, M.Neon, GHOST)
		end
		last = p
	end
	if k % 2 == 0 then
		lamp((a + b) / 2 - up * 3, 26, 0.3, rgb(255, 150, 90), true)
	end
end
for _, g in D.gates do
	local cf = CFrame.new(g[1], 0, g[2]) * CFrame.Angles(0, math.rad(g[3]), 0)
	for k = 0, 16 do -- a foot in the mouth of another stair: the gate moves along the stairs
		local try = cf * CFrame.new(0, 0, (k // 2 + k % 2) * (if k % 2 == 0 then 1 else -1))
		local busy = false
		for _, u in { -12.2, -11, -9.8, 9.8, 11, 12.2 } do
			for _, v in { -1.2, 0, 1.2 } do
				local p = try * V3(u, 0, v)
				busy = busy or workspace:Raycast(V3(p.X, 130, p.Z), up * -200, streets) ~= nil
			end
		end
		if not busy then
			cf = try
			break
		end
	end
	local y = 999
	for _, u in { -11, 11 } do
		local p = cf * V3(u, 0, 0)
		y = math.min(y, land(p.X, p.Z))
	end
	local gate = cf + up * (y - 1)
	for _, u in { -11, 11 } do
		cylinder("Gate", 2, 21, gate * V3(u, 0, 0), GATE, M.Wood)
		cylinder("GateFoot", 2.7, 2.4, gate * V3(u, 0, 0), rgb(48, 44, 44), M.Slate)
	end
	part("Gate", V3(25, 1.5, 1.4), gate * CFrame.new(0, 15.5, 0), GATE, M.Wood)
	part("Gate", V3(1.6, 3.2, 1.2), gate * CFrame.new(0, 17.8, 0), GATE, M.Wood)
	part("Gate", V3(30, 1.9, 2), gate * CFrame.new(0, 20.2, 0), GATE, M.Wood)
	part("GateTop", V3(32, 0.8, 2.8), gate * CFrame.new(0, 21.5, 0), rgb(44, 40, 40), M.Wood)
end
do
	local b = D.bridge
	place("Kita_RedBridge", CFrame.new(b[1], math.max(b[4], land(b[1], b[2] - 19), land(b[1], b[2] + 19)) - 0.1, b[2]) * CFrame.Angles(0, math.rad(b[3]), 0))
end

-- 5. Poles with wires along the narrow lanes
local poles = 0
for _, row in D.poles do
	local last
	for _, q in row do
		if way(q[1], q[2]) then
			continue
		end
		local at = V3(q[1], land(q[1], q[2]), q[2])
		local cf = CFrame.lookAt(at, at + V3(q[3], 0, q[4]))
		cylinder("Pole", 1.2, 33, at - up, rgb(122, 118, 110), M.Concrete)
		part("PoleBar", V3(7, 0.5, 0.5), cf * CFrame.new(0, 29, 0), STEEL, M.Metal, GHOST)
		if poles % 3 == 1 then
			cylinder("PoleBox", 2.4, 3.4, (cf * CFrame.new(1.8, 23, 0)).Position, rgb(104, 108, 112), M.Metal)
		end
		poles += 1
		local tips = {}
		for k, u in { -3, 0, 3 } do
			local e = part("WireEnd", Vector3.one * 0.3, cf * CFrame.new(u, 29.4, 0), STEEL, M.Metal, GHOST)
			tips[k] = Instance.new("Attachment")
			tips[k].Parent = e
			if last then
				local r = Instance.new("RopeConstraint")
				r.Attachment0, r.Attachment1, r.Visible, r.Thickness, r.Color = last[k], tips[k], true, 0.18, BrickColor.new("Black")
				r.Length = (last[k].WorldPosition - tips[k].WorldPosition).Magnitude * 1.015
				r.Parent = e
			end
		end
		last = tips
	end
end

local function join(t)
	local list = {}
	for k, n in t do
		table.insert(list, ("%s x%d"):format(k, n))
	end
	table.sort(list)
	return if #list > 0 then table.concat(list, "; ") else "none"
end
local msg = ("BuildKita: %d of %d buildings, %d trees, %d poles, %d ways with steps, %d walls and rails opened, %d plain parts; highest foot %.1f, floors moved by %.1f at most; missing: %s\nbuildings on a street, step or path: %s"):format(
	count, #D.items, trees, poles, steep, opened, made.parts, high, moved, join(missing), join(onStreet))
print(msg)
return msg

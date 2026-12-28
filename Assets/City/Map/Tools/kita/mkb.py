T='/home/claude/car-game/Assets/City/Map/Tools/';s=open(T+'BuildNishi.luau').read()
def cut(a,b): i=s.index(a);return s[i:s.index(b,i)]
a=cut('local CS, HS','-- 1. Buildings:').replace('Nishi','Kita').replace('V3(x, 70, z), V3(0, -140, 0)','V3(x, 130, z), V3(0, -200, 0)').replace('else 18','else 30').replace('"KiriKit", "TekkoKit"','"KiriKit", "NishiKit"')
i=a.index('local CONCRETE');j=a.index('local made, missing')
a=a[:i]+'''local STONE, STEP, PAVE, STEEL, WOOD, WARM = rgb(112, 107, 99), rgb(146, 138, 125), rgb(128, 121, 110), rgb(74, 82, 84), rgb(92, 58, 42), rgb(255, 176, 96)
'''+a[j:]
i=a.index('local function light(at, range, bright)');a=a[:i]
a=a[:a.index('local function light(parent')]+a[a.index('local function place('):]
i=a.index('local function ground(x, z)');j=a.index('local GHOST');a=a[:i]+a[j:]
i=a.index('local NOROAD');j=a.index('local function air(');a=a[:i]+a[j:]
head='''--!nocheck
-- Kita, step 2: buildings, ways to the doors, trees, lantern strings, red gates, the garden bridge. Run in EDIT mode in CarGame_MapV2 after BuildKitaGround
-- and ImportKitaKit. Reads ServerStorage.MapV2Data.KitaBuildings (Data/kita_buildings.json as text; made by Tools/kita/houses.py).
-- A rerun replaces City.Kita.Buildings. It cuts ground that would come up through a floor; for the untouched ground run BuildKitaGround first.
assert(game.PlaceId == 101347881120570, "BuildKita: wrong place, only CarGame_MapV2 (101347881120570)")
'''
body=r'''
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
	Inn = { { 0, 9, -8, 30, 0.5 }, { 0, 14, -34, 46, 1, 1 }, { -36, 30, 0, 40, 0.8, 1 }, { 36, 30, 0, 40, 0.8, 1 } },
	Salon = { { 0, 8, -1, 26, 0.45 }, { 0, 9, -18, 26, 0.7, 1 } },
	Arcade = { { 0, 10, 2, 34, 0.35 }, { 0, 12, -30, 44, 1, 1 }, { 34, 12, 0, 40, 0.9, 1 } },
	BathHouse = { { 0, 14, -2, 40, 0.4 }, { 0, 12, -33, 44, 0.9, 1 }, { 32, 15, 0, 34, 0.6, 1 }, { -32, 15, 0, 34, 0.6, 1 } },
	MusicHall = { { 0, 17, 6, 50, 0.35 }, { 0, 13, -39, 46, 0.9, 1 }, { 41, 11, 0, 34, 0.6, 1 }, { -41, 11, 0, 34, 0.6, 1 } },
	TeaHouse = { { 0, 7, 0, 26, 0.4 }, { 0, 8, -14, 30, 0.8, 1 }, { 0, 8, 14, 26, 0.6, 1 } },
	FireTower = { { 0, 74, 0, 50, 0.9, 1 } },
	Bar = { { 0, 7, 0, 16, 0.4 }, { 0, 8, -12, 22, 0.6, 1 } },
}
local PINK = { Arcade = rgb(255, 120, 200) }
local floors, count, onStreet, high, moved = {}, 0, {}, 0, 0
local streets = RaycastParams.new()
streets.FilterType, streets.FilterDescendantsInstances = Enum.RaycastFilterType.Include, { base }
local function way(x, z) -- a street, step, yard or path of the ground step here
	local hit = workspace:Raycast(V3(x, 130, z), up * -200, streets)
	local n = hit and hit.Instance.Name
	return if n == "Street" or n == "Step" or n == "Path" or n == "StairWall" or n == "RoadWall" or n == "CuttingWall" then hit else nil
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
		clear(cf, s[1], s[2], 14)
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

-- 2. Ways from the street to the door { street x, z, front x, z, number of the building, width }: a stone path, steps where it is steep
local steep = 0
for _, q in D.ways do
	local floor = floors[q[5]]
	local b = V3(q[3], floor.Y + 0.02, q[4])
	local out = (V3(q[1], 0, q[2]) - V3(q[3], 0, q[4])).Unit
	local a
	for d = 0, 6, 0.5 do -- up to the slab itself
		local p = V3(q[1], b.Y + 14, q[2]) + out * d
		local hit = workspace:Raycast(p, up * -30, solid)
		if hit and hit.Instance.CanCollide and hit.Normal.Y > 0.8 and hit.Instance.Name ~= "StreetKerb" and hit.Instance.Name ~= "KerbBevel" and math.abs(hit.Position.Y - land(p.X, p.Z)) < 4 then
			a = hit.Position + up * 0.03
			break
		end
	end
	a = a or V3(q[1], land(q[1], q[2]) + 0.1, q[2])
	local flat = ((a - b) * V3(1, 0, 1)).Magnitude
	local rise = b.Y - a.Y
	if math.abs(rise) / flat < 0.3 then
		local cf, len = CFrame.lookAt((a + b) / 2, b), (b - a).Magnitude
		clear(cf, q[6], len)
		part("DoorWay", V3(q[6], 2, len + 0.3), cf * CFrame.new(0, -1, 0), PAVE, M.Pavement)
	else
		steep += 1
		local n = math.ceil(math.abs(rise) / 0.9)
		local dir = ((b - a) * V3(1, 0, 1)).Unit
		for i = 1, n do
			local at = a + dir * ((i - 0.5) * flat / n) + up * (rise * (if rise > 0 then i / n else (i - 1) / n))
			local cf = CFrame.lookAt(at, at + dir)
			clear(cf, q[6], math.max(flat / n, 1), 8)
			part("DoorStep", V3(q[6], 3, flat / n + 0.3), cf * CFrame.new(0, -1.5, 0), STEP, M.Slate)
		end
	end
end

-- 3. Trees, bushes, garden walls, hedges, machines, food carts
local TREES = { "Maple_Tree", "Pine_Tree", "Zelkova_Tree_V3", "Sakura_Tree_B" } -- the last one: plum garden
local trees = 0
for i, t in D.trees do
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
		lamp((a + b) / 2 - up * 3, 26, 0.7, rgb(255, 150, 90), true)
	end
end
for _, g in D.gates do
	local cf = CFrame.new(g[1], 0, g[2]) * CFrame.Angles(0, math.rad(g[3]), 0)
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

'''
import re
sec=cut('-- 5. Poles with wires','-- 6. Shrine:').replace("		q[1], q[2] = aside(q[1], q[2], 0.9)\n","")
sec=sec.replace("		local at = V3(q[1], land(q[1], q[2]), q[2])","		if way(q[1], q[2]) then\n			continue\n		end\n		local at = V3(q[1], land(q[1], q[2]), q[2])")
j=cut('local function join(t)','local msg =')
end=r'''local msg = ("BuildKita: %d of %d buildings, %d trees, %d poles, %d ways with steps, %d plain parts; highest foot %.1f, floors moved by %.1f at most; missing: %s\nbuildings on a street, step or path: %s"):format(
	count, #D.items, trees, poles, steep, made.parts, high, moved, join(missing), join(onStreet))
print(msg)
return msg
'''
open(T+'BuildKita.luau','w').write(head+a+body+sec+j+end)

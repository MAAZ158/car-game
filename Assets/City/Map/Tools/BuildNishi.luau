--!nocheck
-- Nishi, step 2: buildings, yards, trees between the houses, poles, shrine, ramp to the parking roof. Run in EDIT mode in CarGame_MapV2 after
-- BuildNishiGround and ImportNishiKit. Reads ServerStorage.MapV2Data.NishiBuildings (Data/nishi_buildings.json as text).
-- A rerun replaces City.Nishi.Buildings. It cuts ground that would come up through a floor; for the untouched ground run BuildNishiGround first.
assert(game.PlaceId == 101347881120570, "BuildNishi: wrong place, only CarGame_MapV2 (101347881120570)")
local CS, HS, store = game:GetService("CollectionService"), game:GetService("HttpService"), game:GetService("ServerStorage")
local D = HS:JSONDecode(store:WaitForChild("MapV2Data"):WaitForChild("NishiBuildings").Value)
local kits = {}
for _, k in { "NishiKit", "MidKit", "MapKit", "CityKit", "KiriKit", "TekkoKit" } do
	table.insert(kits, store:FindFirstChild(k))
end
local TAG, M = "MapV2Nishi", Enum.Material
local district = assert(workspace.City:FindFirstChild("Nishi"), "BuildNishi: run BuildNishiGround first")
local base = assert(district:FindFirstChild("Ground"), "BuildNishi: run BuildNishiGround first")
local old = district:FindFirstChild("Buildings")
if old then
	old:Destroy()
end
local root = Instance.new("Folder")
root.Name = "Buildings"
root.Parent = district
local rgb = Color3.fromRGB
local CONCRETE, ASPHALT, LANE, EDGE, PAVE, BANK = rgb(100, 94, 87), rgb(62, 62, 66), rgb(84, 80, 77), rgb(132, 127, 118), rgb(122, 115, 104), rgb(96, 90, 83)
local STEEL, SAND, PATH, WOOD, WATER, LINE = rgb(74, 82, 84), rgb(170, 146, 104), rgb(150, 132, 102), rgb(124, 74, 52), rgb(44, 84, 92), rgb(206, 204, 196)
local WARM = rgb(200, 120, 70)
local made, missing = { parts = 0 }, {}
local up = Vector3.yAxis
local V3 = Vector3.new

local terrain, solid, others = RaycastParams.new(), RaycastParams.new(), OverlapParams.new()
terrain.FilterType, terrain.FilterDescendantsInstances, terrain.IgnoreWater = Enum.RaycastFilterType.Include, { workspace.Terrain }, true
solid.FilterType, solid.FilterDescendantsInstances = Enum.RaycastFilterType.Exclude, { workspace.Terrain, root }
others.FilterType, others.FilterDescendantsInstances = Enum.RaycastFilterType.Exclude, { workspace.Terrain, root }
local function land(x, z) -- the terrain alone
	local t = workspace:Raycast(V3(x, 70, z), V3(0, -140, 0), terrain)
	return if t then t.Position.Y else 18
end
local function ground(x, z) -- terrain, or a road or pavement slab up to 3 above it
	local y = land(x, z)
	local s = workspace:Raycast(V3(x, y + 3, z), V3(0, -6, 0), solid)
	if s and s.Normal.Y > 0.9 and s.Instance.CanCollide and s.Instance.Name ~= "GuardRail" then
		y = math.max(y, s.Position.Y)
	end
	return y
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
local function light(parent, range, bright, angle, color)
	local l = Instance.new(if angle then "SpotLight" else "PointLight")
	l.Range, l.Brightness, l.Color, l.Shadows = range, bright, color or rgb(255, 214, 160), false
	if angle then
		l.Face, l.Angle = Enum.NormalId.Bottom, angle
	end
	l.Parent = parent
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

local NOROAD = { StreetKerb = true, KerbBevel = true, GuardRail = true }
local function isRoad(hit) -- own streets carry Drive, the city's roads only RoadId
	return hit ~= nil and not NOROAD[hit.Instance.Name] and (hit.Instance:GetAttribute("Drive") == true or hit.Instance:GetAttribute("RoadId") ~= nil)
end
local function air(cf, size)
	workspace.Terrain:FillBlock(cf, size, M.Air)
end
local function clear(cf, w, len, top) -- ground that would come up through a slab goes
	for _, deeper in { 0, 2, 4 } do
		local high = false
		for _, u in { -0.48, -0.24, 0, 0.24, 0.48 } do
			for _, v in { -0.48, -0.24, 0, 0.24, 0.48 } do
				local q = cf * V3(u * w, 0, v * len)
				high = high or land(q.X, q.Z) > q.Y - 0.05
			end
		end
		if not high then
			return
		end
		air(cf * CFrame.new(0, (top or 9) / 2 - 2 - deeper / 2, 0), V3(w - 1, (top or 9) + deeper, len))
		if deeper < 4 then
			task.wait()
		end
	end
end

local function light(at, range, bright)
	local p = part("RoomLight", Vector3.one * 0.4, at, WARM, M.SmoothPlastic, { Transparency = 1, CanCollide = false, CanQuery = false, CastShadow = false })
	local l = Instance.new("PointLight")
	l.Range, l.Brightness, l.Color, l.Shadows, l.Parent = range, bright, rgb(255, 194, 112), false, p
end

-- 1. Buildings: { kind, x, z, height of the floor, angle, look }. foot = { width, depth } of the concrete under it
local SIZE = {
	Garage = { 47, 37 }, Garage_B = { 47, 37 }, Factory = { 61, 32 }, House = { 24, 34 }, Danchi = { 155, 34 }, PartsMall = { 137, 79 }, TyreShop = { 57, 37 }, Bowling = { 133, 91 },
	ParkingTower = { 36, 36 }, UsedCars = { 53, 32 }, Shop = { 21, 31 }, ModernHouse = { 25, 29 }, CornerStore = { 29, 29 }, Apartment = { 47, 33 }, OldHouse = { 31, 31 }, TempleHall = { 53, 45 },
}
local LOOK = {
	Garage = { "Nishi_Garage_V1", "Nishi_Garage_V2", "Nishi_Garage_V3" },
	Garage_B = { "Nishi_Garage_B", "Nishi_Garage_B_Teal", "Nishi_Garage_B_Ochre" },
	Factory = { "Nishi_Factory", "Nishi_Factory_GreyGreen", "Nishi_Factory_Cream" },
	House = { "Nishi_House_V1", "Nishi_House_V2_House_Grey", "Nishi_House_V1_House_Brown", "Nishi_House_V2", "Nishi_House_V1_House_Grey", "Nishi_House_V2_House_Brown" },
	ParkingTower = { "Nishi_ParkingTower_Tower_Blue", "Nishi_ParkingTower" },
	FoodTruck = { "Nishi_FoodTruck_Truck_Red", "Nishi_FoodTruck_Truck_Yellow", "Nishi_FoodTruck_Truck_Blue" },
}
local KIRI = { Shop = true, ModernHouse = true, CornerStore = true, Apartment = true, OldHouse = true, TempleHall = true }
local SCALE = { Danchi = 0.9, PartsMall = 0.9 }
local function modelName(kind, look)
	local list = LOOK[kind]
	return if list then list[look % #list + 1] elseif KIRI[kind] then "Kiri_" .. kind else "Nishi_" .. kind
end
local count, onStreet, high = 0, {}, 0
local streets = RaycastParams.new()
streets.FilterType, streets.FilterDescendantsInstances = Enum.RaycastFilterType.Include, { base }
for i, q in D.items do
	local kind, x, z, y, a, look = table.unpack(q)
	local cf = CFrame.new(x, y, z) * CFrame.Angles(0, math.rad(a), 0)
	local s = SIZE[kind]
	if s then
		local low = y
		for u = -0.5, 0.5, 0.25 do
			for v = -0.5, 0.5, 0.25 do
				local p = cf * V3(u * s[1], 0, v * s[2])
				low = math.min(low, land(p.X, p.Z))
				local hit = workspace:Raycast(p + up * 6, up * -12, streets)
				if hit and hit.Instance.Name == "Street" then
					onStreet[("%s (%d, %d)"):format(kind, x, z)] = 1
				end
			end
		end
		high = math.max(high, y - low)
		clear(cf, s[1], s[2], 12)
		local h = y - low + 2
		part("Foot", V3(s[1], h, s[2]), cf * CFrame.new(0, -h / 2, 0), CONCRETE, M.Concrete)
	end
	local m = place(modelName(kind, look), cf, SCALE[kind])
	if m then
		count += 1
		local rooms = m:FindFirstChild("Rooms")
		if rooms then -- far away a plain warm block shows instead of the furniture (GinRooms.client.luau)
			CS:AddTag(rooms, "GinRooms")
			local far = part("RoomsFar", rooms.Size * V3(0.9, 0.6, 0.8), rooms.CFrame, rgb(150, 122, 88), M.Neon, { Transparency = 1, CanCollide = false, CanQuery = false, CastShadow = false })
			far.Parent = m
			local n = if rooms.Size.X > 90 then 2 else 1
			for k = 1, n do
				light(rooms.CFrame * CFrame.new(if n == 1 then 0 else (k * 2 - 3) * rooms.Size.X * 0.25, rooms.Size.Y * 0.28, 0), 30, if kind == "Bowling" then 0.15 else 0.4) -- weak and warm, as in the diner; the hall is nearly white inside
			end
		end
	end
	if i % 25 == 0 then
		task.wait()
	end
end

local function aside(x, z, r) -- poles and machines stand beside streets, walks and paths, not on them
	local function onWay(px, pz)
		for _, o in { { 0, 0 }, { r, 0 }, { -r, 0 }, { 0, r }, { 0, -r } } do
			local hit = workspace:Raycast(V3(px + o[1], 60, pz + o[2]), up * -80, streets)
			if hit and (hit.Instance.Name == "Street" or hit.Instance.Name == "Walk" or hit.Instance.Name == "Path" or hit.Instance.Name == "RiverWalk") then
				return true
			end
		end
		return false
	end
	for d = 0, 8 do
		for a = 0, 315, 45 do
			local px, pz = x + d * math.cos(math.rad(a)), z + d * math.sin(math.rad(a))
			if not onWay(px, pz) then
				return px, pz
			end
		end
	end
	return x, z
end

-- 2. Yards: concrete from the street to the front { street x, z, y, front x, z, y, width, 1 = cars drive over it }
for _, q in D.yards do
	local hit = workspace:Raycast(V3(q[1], q[3] + 5, q[2]), up * -10, streets) or workspace:Raycast(V3(q[1], q[3] + 5, q[2]), up * -10, solid)
	local a = V3(q[1], if hit and math.abs(hit.Position.Y - q[3]) < 2 then hit.Position.Y + 0.02 else q[3], q[2])
	local b = V3(q[4], q[6], q[5])
	local out = ((a - b) * V3(1, 0, 1)).Unit
	if not isRoad(hit) then -- beside the old streets the yard ended in the grass, up to 16 before the road: on to the road
		local far, y = 0, nil
		for _, u in { -0.45, 0, 0.45 } do
			for d = 0, 20, 0.25 do
				local p = a + out * d + out:Cross(up) * (u * q[7])
				local r = workspace:Raycast(p + up * 5, up * -10, solid)
				if isRoad(r) then
					if d > far then
						far = d
					end
					y = math.max(y or -99, r.Position.Y)
					break
				end
			end
		end
		if y then
			a = V3(a.X, y + 0.04, a.Z) + out * (far + 0.5)
		end
	end
	if q[8] == 1 then -- level with the building's floor, some lie 0.36 above their foot
		local floor = RaycastParams.new()
		floor.FilterType, floor.FilterDescendantsInstances = Enum.RaycastFilterType.Include, { root }
		for _, u in { -8, 8 } do
			local r = workspace:Raycast(b - out * 3 + out:Cross(up) * u + up * 3, up * -5, floor)
			if r and r.Instance.Name == "Body" and r.Position.Y > b.Y and r.Position.Y < b.Y + 0.6 then
				b = V3(b.X, r.Position.Y - 0.02, b.Z)
				break
			end
		end
	end
	local cf, len = CFrame.lookAt((a + b) / 2, b), (b - a).Magnitude
	clear(cf, q[7], len)
	part("Yard", V3(q[7], 2, len + 0.4), cf * CFrame.new(0, -1, 0), if q[8] == 1 then rgb(106, 101, 95) else PAVE, if q[8] == 1 then M.Concrete else M.Pavement):SetAttribute("Drive", if q[8] == 1 then true else nil)
end

-- 3. Round ramp up to the parking roof { x, z, y }; walls on both sides, a column in the middle
do
	local P = {}
	for i, q in D.ramp do
		P[i] = V3(q[1], q[3], q[2])
	end
	local W = 20
	for i = 2, #P do
		local a, b = P[i - 1], P[i]
		local function turn(j)
			if not P[j - 1] or not P[j + 1] then
				return 0
			end
			return math.acos(math.clamp(((P[j] - P[j - 1]) * V3(1, 0, 1)).Unit:Dot(((P[j + 1] - P[j]) * V3(1, 0, 1)).Unit), -1, 1))
		end
		local over = math.tan(math.max(turn(i - 1), turn(i)) / 2)
		local cf, len = CFrame.lookAt((a + b) / 2, b), (b - a).Magnitude
		clear(cf, W, len)
		part("RoofRamp", V3(W, 1.4, len + 0.1 + W * over), cf * CFrame.new(0, -0.7, 0), rgb(104, 100, 95), M.Concrete):SetAttribute("Drive", true)
		if i < #P - 1 then
			for _, u in { -1, 1 } do
				if not (i == 2) then -- the first piece lies between the walls of the roof
					part("RampWall", V3(0.8, 4.4, len + 0.1 + (W + 0.8) * over), cf * CFrame.new(u * (W / 2 - 0.4), 1, 0), EDGE, M.Concrete)
				end
			end
		end
	end
	local c, t = D.column, D.ramp[1][3]
	local foot = land(c[1], c[2]) - 2
	cylinder("RampColumn", 14, t - foot - 2, V3(c[1], foot, c[2]), CONCRETE, M.Concrete)
	for _, d in { 45, 225, 315 } do -- not at 135: the lower end of the ramp runs through there
		local x, z = c[1] + math.cos(math.rad(d)) * 38.2, c[2] + math.sin(math.rad(d)) * 38.2
		local f = land(x, z) - 1
		cylinder("RampPost", 2, t - f - 2, V3(x, f, z), EDGE, M.Concrete)
	end
end

-- 4. Between the houses: trees, bushes, garden walls, machines, vegetable beds
local TREES = { "Zelkova_Tree_V3", "Maple_Tree", "Zelkova_Tree_V3", "Pine_Tree" }
local trees = 0
for i, t in D.trees do
	if place(TREES[t[3]], CFrame.new(t[1], land(t[1], t[2]) - 0.3, t[2]) * CFrame.Angles(0, i * 2.4, 0), t[4]) then
		trees += 1
	end
end
local rng = Random.new(9)
for _, b in D.bushes do
	local k = rng:NextNumber(0.85, 1.15)
	local p = part("Bush", Vector3.one * b[3] * 2.4, CFrame.new(b[1], land(b[1], b[2]) + b[3] * 0.6, b[2]) * CFrame.Angles(0, rng:NextNumber(0, 6), 0), rgb(58 * k, 92 * k, 46 * k), M.LeafyGrass, { CanCollide = false, CanQuery = false })
	p.Shape = Enum.PartType.Ball
end
for _, w in D.walls do -- 1 block wall, 2 hedge
	local a, b = V3(w[1], land(w[1], w[2]), w[2]), V3(w[3], land(w[3], w[4]), w[4])
	local cf, len = CFrame.lookAt((a + b) / 2, b), (b - a).Magnitude
	if w[5] == 1 then
		part("GardenWall", V3(0.7, 5.5, len), cf * CFrame.new(0, 1.7, 0), rgb(134, 129, 120), M.Concrete)
	else
		part("Hedge", V3(2.2, 5, len), cf * CFrame.new(0, 1.5, 0), rgb(56, 88, 46), M.LeafyGrass)
	end
end
for _, v in D.vend do
	v[1], v[2] = aside(v[1], v[2], 2.4)
	place("Kiri_VendingMachine", CFrame.new(v[1], math.max(v[3] - 0.1, land(v[1], v[2])), v[2]) * CFrame.Angles(0, math.rad(v[4]), 0))
end
for _, b in D.beds do
	local y = land(b[1], b[2])
	part("Bed", V3(b[3], 1.6, b[4]), CFrame.new(b[1], y - 0.2, b[2]), rgb(82, 62, 46), M.Ground)
	local green = { rgb(86, 124, 54), rgb(112, 142, 66), rgb(70, 104, 50), rgb(142, 132, 62) }
	for u = -0.45, 0.45, 0.15 do
		local p = part("Plant", V3(3.4, 2, 3), CFrame.new(b[1] + u * b[3], y + 1.2, b[2]) * CFrame.Angles(0, u * 40, 0), green[b[5] + 1], M.LeafyGrass, { CanCollide = false, CanQuery = false })
		p.Shape = Enum.PartType.Ball
	end
end
for _, c in D.cars do
	place("Traffic_KeiVan_V" .. c[4] + 1, CFrame.new(c[1], land(c[1], c[2]), c[2]) * CFrame.Angles(0, math.rad(c[3]), 0) + up * math.max(0, (workspace:Raycast(V3(c[1], 60, c[2]), up * -60, streets) or { Position = V3(0, land(c[1], c[2]), 0) }).Position.Y - land(c[1], c[2])))
end

-- 5. Poles with wires along the narrow lanes
local poles = 0
for _, row in D.poles do
	local last
	for _, q in row do
		q[1], q[2] = aside(q[1], q[2], 0.9)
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

-- 6. Shrine: path, red gate, lanterns. Start lights beside the start line of the drag strip
do
	local y = land(-1560, 1962)
	for i = 0, 5 do
		local x = -1543 - i * 6
		part("ShrinePath", V3(5.4, 1, 9), CFrame.new(x, land(x, 1962) - 0.3, 1962), rgb(128, 124, 116), M.Slate)
	end
	local RED = rgb(168, 52, 38)
	for _, v in { -7, 7 } do
		cylinder("Torii", 1.6, 17, V3(-1553, y - 1, 1962 + v), RED, M.Wood)
	end
	part("Torii", V3(1.4, 1.4, 18), CFrame.new(-1553, y + 12, 1962), RED, M.Wood)
	part("Torii", V3(2, 1.8, 23), CFrame.new(-1553, y + 16.6, 1962), RED, M.Wood)
	part("Torii", V3(2.6, 0.7, 24.5), CFrame.new(-1553, y + 17.8, 1962), rgb(44, 40, 40), M.Wood)
	for _, s in D.shrine do
		place("Kiri_Lamp_Shrine", CFrame.new(s[1], land(s[1], s[2]), s[2]) * CFrame.Angles(0, -math.pi / 2, 0))
	end
	for _, l in D.lights do
		place("Nishi_StartLights", CFrame.new(l[1], land(l[1], l[2]), l[2]))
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
local msg = ("BuildNishi: %d of %d buildings, %d trees, %d poles, %d plain parts; highest foot %.1f; missing: %s\nbuildings on a street: %s"):format(
	count, #D.items, trees, poles, made.parts, high, join(missing), join(onStreet))
print(msg)
return msg

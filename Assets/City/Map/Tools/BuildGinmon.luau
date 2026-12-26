--!nocheck
-- G2/G3: Ginmon, the premium district. Run in EDIT mode in CarGame_MapV2. Reads ServerStorage.MapV2Data.Ginmon (Data/ginmon.json as text); buildings come
-- from ServerStorage.GinKit, the car park from CityKit. Streets keep their shape; pavements become pale stone and the ground inside buildings is cut out. A rerun replaces everything it made.
-- Gin_Lamp, Gin_Tree, Gin_Fountain and Gin_Arcade have plain stand-ins, used only if the model is not in the kit.
local RADIUS = math.huge -- around Ginmon Crossing: 430 = the test street, math.huge = the whole district
assert(game.PlaceId == 101347881120570, "BuildGinmon: wrong place, only CarGame_MapV2 (101347881120570)")
local CS, H, store = game:GetService("CollectionService"), game:GetService("HttpService"), game:GetService("ServerStorage")
local D = H:JSONDecode(store:WaitForChild("MapV2Data"):WaitForChild("Ginmon").Value)
local kits = { assert(store:FindFirstChild("GinKit"), "BuildGinmon: no GinKit"), store:FindFirstChild("CityKit") }
local TAG, M, CX, CZ = "MapV2Ginmon", Enum.Material, -960, 1538
for _, old in CS:GetTagged(TAG) do
	old:Destroy()
end
local root = Instance.new("Folder")
root.Name = "Ginmon"
CS:AddTag(root, TAG)
root.Parent = workspace.City
local MARBLE, BRONZE, STONE, GOLD = Color3.fromRGB(226, 216, 198), Color3.fromRGB(150, 104, 58), Color3.fromRGB(176, 166, 150), Color3.fromRGB(200, 120, 70)
local made, missing, blocked = { buildings = 0, parts = 0, lamps = 0, planters = 0 }, {}, {}
local function near(x: number, z: number): boolean
	return (x - CX) ^ 2 + (z - CZ) ^ 2 < RADIUS ^ 2
end

local terrain, solid, others = RaycastParams.new(), RaycastParams.new(), OverlapParams.new()
terrain.FilterType, terrain.FilterDescendantsInstances, terrain.IgnoreWater = Enum.RaycastFilterType.Include, { workspace.Terrain }, true
solid.FilterType, solid.FilterDescendantsInstances = Enum.RaycastFilterType.Exclude, { workspace.Terrain, root }
others.FilterType, others.FilterDescendantsInstances = Enum.RaycastFilterType.Exclude, { workspace.Terrain, root }
local function ground(x: number, z: number): number -- terrain, or a road or pavement slab up to 3 above it
	local t = workspace:Raycast(Vector3.new(x, 70, z), Vector3.new(0, -140, 0), terrain)
	local y = if t then t.Position.Y else 20
	local s = workspace:Raycast(Vector3.new(x, y + 3, z), Vector3.new(0, -6, 0), solid)
	if s and s.Normal.Y > 0.9 and s.Instance.CanCollide and s.Instance.Name ~= "GuardRail" then
		y = math.max(y, s.Position.Y)
	end
	return y
end
local GHOST = { CanCollide = false, CanQuery = false }
local function part(name: string, size: Vector3, cf: CFrame, color: Color3, mat: Enum.Material, more: { [string]: any }?, parent: Instance?)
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
local function cylinder(name: string, d: number, h: number, at: Vector3 --[[foot]], color: Color3, mat: Enum.Material, more: { [string]: any }?)
	local p = part(name, Vector3.new(h, d, d), CFrame.new(at + Vector3.new(0, h / 2, 0)) * CFrame.Angles(0, 0, math.pi / 2), color, mat, more)
	p.Shape = Enum.PartType.Cylinder
	return p
end
local function light(parent: BasePart, range: number, bright: number, angle: number?)
	local l = Instance.new(if angle then "SpotLight" else "PointLight")
	l.Range, l.Brightness, l.Color, l.Shadows = range, bright, Color3.fromRGB(255, 196, 128), false
	if angle then
		l.Face, l.Angle = Enum.NormalId.Bottom, angle
	end
	l.Parent = parent
end
local function place(name: string, cf: CFrame, wanted: boolean?): Model?
	local src
	for _, k in kits do
		src = src or k:FindFirstChild(name)
	end
	if not src then
		if wanted then
			missing[name] = (missing[name] or 0) + 1
		end
		return nil
	end
	local m = src:Clone()
	m:PivotTo(cf)
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") and p.Material == M.Neon and not p:GetAttribute("NeonColor") then
			p:SetAttribute("NeonColor", p.Color)
			CS:AddTag(p, "StreetLight")
		end
	end
	m.Parent = root
	return m
end
local function taken(name: string, cf: CFrame, size: Vector3): boolean
	local hit = workspace:GetPartBoundsInBox(cf * CFrame.new(0, size.Y / 2 + 1.5, 0), size * 0.96, others)
	if #hit > 0 then
		table.insert(blocked, ("%s at (%d, %d): %s"):format(name, cf.X, cf.Z, hit[1]:GetFullName()))
	end
	return #hit > 0
end

local offRoad = {} -- fronts of the buildings that were left out
local function onRoad(name: string, cf: CFrame, w: number, d: number): boolean -- nothing may stand on a road cars drive on (the roundabout north of Market Street)
	for u = -0.5, 0.5, 0.125 do
		for v = -0.5, 0.5, 0.125 do
			local hit = workspace:Raycast(cf * Vector3.new(u * w, 8, v * d), Vector3.new(0, -16, 0), solid)
			if hit and hit.Instance:GetAttribute("Drive") then
				table.insert(blocked, ("%s at (%d, %d): on the road, left out"):format(name, cf.X, cf.Z))
				return true
			end
		end
	end
	return false
end

-- The untouched ground comes back first, so a rerun starts from the same heights
local before = store:FindFirstChild("Ginmon_Terrain_before")
if before then
	workspace.Terrain:PasteRegion(before, Vector3int16.new(-380, -3, 260), true)
	task.wait(0.5) -- raycasts see changed terrain only some frames later
end
-- Old earth on the roundabout north of Market Street
local ring = 0
for pass = 0, 3 do -- terrain comes in steps of 4, so where earth is left the next pass cuts a little deeper into the thickness of the road
	for _, p in workspace.City:GetDescendants() do
		if p:IsA("Part") and p:GetAttribute("Drive") and p.CFrame.UpVector.Y > 0.9 and (p.Position - Vector3.new(-950, p.Position.Y, 1108)).Magnitude < 150 then
			local t = p.CFrame * CFrame.new(0, p.Size.Y / 2, 0)
			local nu, nv = math.ceil(p.Size.X / 4), math.ceil(p.Size.Z / 4)
			for i = 0, nu do
				for k = 0, nv do
					local at = t * Vector3.new((i / nu - 0.5) * 0.98 * p.Size.X, 0, (k / nv - 0.5) * 0.98 * p.Size.Z)
					if workspace:Raycast(at + Vector3.new(0, 12, 0), Vector3.new(0, -11.98, 0), terrain) then
						workspace.Terrain:FillBlock(CFrame.new(at + Vector3.new(0, 4 - pass, 0)) * t.Rotation, Vector3.new(6, 9, 6), M.Air)
						ring += 1
					end
				end
			end
		end
	end
	task.wait(0.5)
end

-- 0. Pale stone instead of grey: Limestone is used nowhere else in this map's terrain, so its colour is free (Concrete has 3 cells beside the mountain road at 3714, -2400)
local X0, Z0, X1, Z1 = -1512, 1044, -340, 2720
if RADIUS < math.huge then
	X0, Z0, X1, Z1 = CX - 428, CZ - 428, CX + 428, CZ + 428
end
workspace.Terrain:SetMaterialColor(M.Limestone, Color3.fromRGB(172, 156, 132))
for x = X0, X1 - 1, 256 do
	for z = Z0, Z1 - 1, 256 do
		local region = Region3.new(Vector3.new(x, 0, z), Vector3.new(math.min(x + 256, X1), 48, math.min(z + 256, Z1))):ExpandToGrid(4)
		workspace.Terrain:ReplaceMaterial(region, 4, M.Pavement, M.Limestone)
	end
	task.wait()
end
local stones = 0
for _, p in workspace.City:GetDescendants() do
	if p:IsA("BasePart") and (p.Name == "Pavement" or p.Name == "StreetKerb" or p.Name == "KerbBevel" or p.Name == "CornerPatch") then
		local q = p.Position
		if q.X > X0 and q.X < X1 and q.Z > Z0 and q.Z < Z1 then
			p.Color = if p.Name == "Pavement" or p.Name == "CornerPatch" then Color3.fromRGB(190, 178, 158) else Color3.fromRGB(214, 204, 186)
			stones += 1
		end
	end
end

-- 1. Buildings. FAR: the warm block behind the windows for far away (GinRooms.client.luau); the single big ones always show their rooms
local SIZE = { Gin_Flagship = { 60, 56, 74, true }, Gin_PanelTower = { 44, 44, 96, true }, Gin_Salon = { 50, 36, 62, true }, Gin_Boutique = { 34, 36, 46, true },
	Gin_Townhouse = { 30, 36, 62, true }, Gin_Clock = { 80, 80, 64 }, Gin_Hotel = { 200, 80, 104 }, Gin_Theatre = { 130, 90, 60 }, Gin_Department = { 130, 70, 80 },
	Shin_ParkingGarage = { 150, 100, 44 } }
local garageY
local cut = 0
for _, b in D.buildings do
	local name, x, z, look = b[1], b[2], b[3], Vector3.new(b[4], 0, b[5])
	if not near(x, z) then
		continue
	end
	local s
	for k, v in SIZE do
		if name:sub(1, #k) == k then
			s = v
		end
	end
	local side = Vector3.new(-look.Z, 0, look.X)
	local top, low, back = -math.huge, math.huge, -math.huge -- higher ground inside is cut away below
	for _, u in { -0.5, -0.25, 0, 0.25, 0.5 } do
		for _, v in { -0.5, 0, 0.5, 0.5 + 2 / s[2] } do
			local g = ground(x + side.X * u * s[1] + look.X * v * s[2], z + side.Z * u * s[1] + look.Z * v * s[2])
			low, back = math.min(low, g), math.max(back, g)
		end
	end
	-- the shop floor is level with the pavement: the middle value of nine points 5 studs in front (single bumps don't count)
	local line = {}
	for i = 0, 8 do
		local u = (i / 8 - 0.5) * 0.94 * s[1]
		line[i + 1] = ground(x + side.X * u + look.X * (s[2] / 2 + 5), z + side.Z * u + look.Z * (s[2] / 2 + 5))
	end
	table.sort(line)
	top = line[5]
	low = math.min(low, top)
	local at = Vector3.new(x, top + 0.05, z)
	local cf = CFrame.lookAt(at, at + look)
	if onRoad(name, cf, s[1], s[2]) then
		table.insert(offRoad, at + look * s[2] / 2)
		continue
	end
	taken(name, cf, Vector3.new(s[1], s[3] - 4, s[2]))
	local m = place(name, cf, true)
	if m then
		made.buildings += 1
		part("Foundation", Vector3.new(s[1] - 0.6, top - low + 2, s[2] - 1.2), cf * CFrame.new(0, -(top - low + 2) / 2, 0), STONE, M.Marble)
		-- a level strip of pale stone in front of the whole shop
		workspace.Terrain:FillBlock(cf * CFrame.new(0, 3, -s[2] / 2 - 1), Vector3.new(s[1] - 1, 6, 9), M.Air)
		part("Threshold", Vector3.new(s[1], 3, 6), cf * CFrame.new(0, -1.62, -s[2] / 2 - 2), Color3.fromRGB(172, 156, 132), M.Limestone)
		if back > top - 0.6 then -- ground inside the building: out
			workspace.Terrain:FillBlock(cf * CFrame.new(0, back - top + 3, 1.5), Vector3.new(s[1] - 3, 2 * (back - top) + 6, s[2] - 5), M.Air)
			cut += 1
		end
		local rooms = m:FindFirstChild("Rooms")
		if s[4] and rooms then
			CS:AddTag(rooms, "GinRooms")
			-- top 8 below the nominal height: the roofs of flagship and panel tower lie 5 to 6 below it. The colour is what the lit rooms look like from far away
			part("RoomsFar", Vector3.new(s[1] - 4, s[3] - 10, s[2] - 10), cf * CFrame.new(0, s[3] / 2 - 3, 0), Color3.fromRGB(125, 110, 95), M.Neon, { Transparency = 1, CanCollide = false, CanQuery = false }, m)
		end
		if name == "Shin_ParkingGarage" then
			garageY = at.Y
			for _, floor in { 10, 23, 36 } do
				for _, u in { -40, 40 } do
					local p = part("LightSpot", Vector3.one * 0.4, cf * CFrame.new(u, floor, 0), GOLD, M.SmoothPlastic, { Transparency = 1, CanCollide = false, CanQuery = false })
					light(p, 50, 0.7)
					p:SetAttribute("NeonColor", GOLD)
					CS:AddTag(p, "StreetLight")
				end
			end
		elseif name == "Gin_Theatre" then -- warm light on the columns
			for _, u in { -45, -15, 15, 45 } do
				light(part("PorchLamp", Vector3.new(2, 0.3, 2), cf * CFrame.new(u, 49, -36), GOLD, M.Neon, GHOST), 50, 1, 80)
			end
			-- invisible front behind the columns: the window frames beside the door are open
			part("FrontWall", Vector3.new(129, 54, 1), cf * CFrame.new(0, 27, -13), MARBLE, M.SmoothPlastic, { Transparency = 1, CanQuery = false })
		end
	end
	if made.buildings % 25 == 0 then
		task.wait()
	end
end

-- 1b. Gold panels in bronze frames on blank side walls that look at a street. The panel is the glowing face of the panel tower, made smaller
local tower = kits[1]:FindFirstChild("Gin_PanelTower")
local face = tower and tower:FindFirstChild("Panels")
local panels = 0
if face then
	local turn = tower:GetPivot():ToObjectSpace(face.CFrame).Rotation
	assert(face.Size.Y > face.Size.X and face.Size.X > face.Size.Z, "BuildGinmon: the panel's axes are not width, height, depth")
	for _, g in D.gables do
		if not near(g[1], g[2]) then
			continue
		end
		local n = Vector3.new(g[3], 0, g[4])
		local at = Vector3.new(g[1], ground(g[1] + n.X * 3, g[2] + n.Z * 3), g[2])
		local w, h = g[5] * 0.42, g[6] * 0.56
		local cf = CFrame.lookAt(at, at + n) * CFrame.new(0, g[6] * 0.36 + h / 2, -0.25)
		local p = face:Clone()
		p.Size, p.CFrame, p.CanQuery = Vector3.new(w, h, face.Size.Z), cf * turn, false
		p.Parent = root
		for _, u in { -1, 1 } do
			part("PanelFrame", Vector3.new(0.9, h + 1.8, 0.9), cf * CFrame.new(u * (w / 2 + 0.45), 0, 0), BRONZE, M.Metal, GHOST)
			part("PanelFrame", Vector3.new(w + 1.8, 0.9, 0.9), cf * CFrame.new(0, u * (h / 2 + 0.45), 0), BRONZE, M.Metal, GHOST)
		end
		panels += 1
	end
end

-- 2. Red carpets with gold edges, from the door to the pavement
for _, c in D.carpets do
	local gone = false
	for _, p in offRoad do
		gone = gone or (p.X - c[1]) ^ 2 + (p.Z - c[2]) ^ 2 < 25
	end
	if not gone and near(c[1], c[2]) then
		local look = Vector3.new(c[3], 0, c[4])
		local a = Vector3.new(c[1], 0, c[2]) + look * 5
		local y = -math.huge
		for _, u in { -0.5, 0, 0.5 } do
			for _, v in { -5, 0, 5 } do
				y = math.max(y, ground(a.X - look.Z * u * c[5] + look.X * v, a.Z + look.X * u * c[5] + look.Z * v))
			end
		end
		local cf = CFrame.lookAt(Vector3.new(a.X, y + 0.06, a.Z), Vector3.new(a.X, y + 0.06, a.Z) + look)
		part("Carpet", Vector3.new(c[5], 0.12, 10), cf, Color3.fromRGB(150, 16, 26), M.Fabric, GHOST)
		part("CarpetStep", Vector3.new(c[5] + 1, 3, 10.4), cf * CFrame.new(0, -1.57, 0), MARBLE, M.Marble)
		light(part("DoorLight", Vector3.one * 0.4, cf * CFrame.new(0, 13, 2), GOLD, M.Neon, { Transparency = 1, CanCollide = false, CanQuery = false }), 34, 0.8)
		for _, u in { -1, 1 } do
			part("CarpetEdge", Vector3.new(0.4, 0.14, 10), cf * CFrame.new(u * (c[5] / 2 - 0.5), 0.01, 0), Color3.fromRGB(196, 150, 70), M.Metal, GHOST)
		end
	end
end

-- 3. Bronze double lamps
for _, l in D.lamps do
	local dx = math.abs(l[1] - (D.forecourt[1] + D.forecourt[3]) / 2)
	local inDrive = math.abs(dx - 72) < 22 and l[2] > D.forecourt[2] - 25 and l[2] < D.forecourt[2] + 3 -- mouths of the hotel forecourt
	if inDrive or not near(l[1], l[2]) then
		continue
	end
	local at = Vector3.new(l[1], ground(l[1], l[2]), l[2])
	local cf = CFrame.lookAt(at, at + Vector3.new(l[3], 0, l[4]))
	if onRoad("lamp", cf, 1.4, 1.4) or taken("lamp", cf, Vector3.new(1.4, 18, 1.4)) then
		continue
	end
	made.lamps += 1
	local model = place("Gin_Lamp", cf)
	if model then
		light(model:FindFirstChild("Lamps"), 48, 1.6, 140)
	else
		cylinder("LampFoot", 1.5, 1.6, at, BRONZE, M.Metal)
		cylinder("LampPole", 0.55, 17, at, BRONZE, M.Metal, { CanCollide = false })
		part("LampArm", Vector3.new(6.4, 0.4, 0.4), cf * CFrame.new(0, 16.6, 0), BRONZE, M.Metal, GHOST)
		for _, u in { -2.9, 2.9 } do
			part("LampCap", Vector3.new(1.9, 0.35, 1.9), cf * CFrame.new(u, 16.2, 0), BRONZE, M.Metal, GHOST)
			local g = part("Lantern", Vector3.new(1.3, 2, 1.3), cf * CFrame.new(u, 15, 0), GOLD, M.Neon, GHOST)
			if u > 0 then
				light(g, 38, 1.3, 130)
			end
		end
	end
end

-- 4. Marble planters; the gold tree comes with Gin_Tree
local function planter(x: number, z: number, look: Vector3)
	local top, low = -math.huge, math.huge -- the verges slope: stand on the highest point, with a foot down to the lowest
	for _, u in { -3.4, 0, 3.4 } do
		for _, v in { -3.4, 0, 3.4 } do
			local g = ground(x + u * look.Z + v * look.X, z - u * look.X + v * look.Z)
			top, low = math.max(top, g), math.min(low, g)
		end
	end
	local at = Vector3.new(x, top, z)
	local cf = CFrame.lookAt(at, at + look)
	if onRoad("planter", cf, 7.2, 7.2) or taken("planter", cf, Vector3.new(7.2, 3, 7.2)) then
		return
	end
	made.planters += 1
	if top - low > 0.15 then
		part("PlanterFoot", Vector3.new(7, top - low + 1, 7), cf * CFrame.new(0, -(top - low + 1) / 2, 0), STONE, M.Marble)
	end
	if not place("Gin_Tree", cf) then
		part("Planter", Vector3.new(7.1, 2.5, 7.1), cf * CFrame.new(0, 1.35, 0), MARBLE, M.Marble)
		part("PlanterGlow", Vector3.new(6.8, 0.2, 6.8), cf * CFrame.new(0, 0.05, 0), GOLD, M.Neon, GHOST)
		part("Hedge", Vector3.new(6, 1.4, 6), cf * CFrame.new(0, 3, 0), Color3.fromRGB(58, 92, 50), M.Grass, GHOST)
	end
end
for _, p in D.planters do
	if near(p[1], p[2]) then
		planter(p[1], p[2], Vector3.new(p[3], 0, p[4]))
	end
end

-- 5. Glass roof over Tsukimi Street: cars drive through under it
local A = D.arcade
local glassRoof = near((A[1] + A[2]) / 2, A[3])
if glassRoof and kits[1]:FindFirstChild("Gin_Arcade_V1") then -- pieces of 40, fronts to the west; the last one has columns at both ends
	local n = math.floor((A[2] - A[1]) / 40)
	local x0, y = (A[1] + A[2]) / 2 - n * 20, math.huge
	for i = 0, n do
		for _, s in { -20, 20 } do
			y = math.min(y, ground(x0 + i * 40, A[3] + s))
		end
	end
	for i = 1, n do
		local at = Vector3.new(x0 + i * 40 - 20, y, A[3])
		for _, s in { -20, 20 } do
			taken("arcade column", CFrame.new(at.X - 20, y, A[3] + s), Vector3.new(1, 16, 1))
		end
		local m = place(if i == n then "Gin_Arcade_V2" else "Gin_Arcade_V1", CFrame.lookAt(at, at - Vector3.xAxis), true)
		local ring = m and m:FindFirstChild("Ring")
		if ring then
			light(ring, 34, 0.9)
		end
	end
elseif glassRoof then
	local n = math.round((A[2] - A[1]) / 20)
	local step, base = (A[2] - A[1]) / n, -math.huge
	for i = 0, n do
		base = math.max(base, ground(A[1] + i * step, A[3]))
	end
	local eave, ridge, half = base + 25, base + 33, 20.6
	local slope = math.atan2(ridge - eave, half)
	local len = math.sqrt(half ^ 2 + (ridge - eave) ^ 2)
	for i = 0, n do
		local x = A[1] + i * step
		for _, s in { -1, 1 } do
			local z = A[3] + s * half
			local g = ground(x, z)
			if not taken("arcade column", CFrame.new(x, g, z), Vector3.new(1, 16, 1)) then
				cylinder("ArcadeColumn", 1.1, eave - g, Vector3.new(x, g, z), BRONZE, M.Metal)
			end
			part("ArcadeRib", Vector3.new(0.7, 0.9, len), CFrame.new(x, (eave + ridge) / 2, A[3] + s * half / 2) * CFrame.Angles(s * slope, 0, 0), BRONZE, M.Metal, GHOST)
		end
		if i % 2 == 1 then
			part("ArcadeRod", Vector3.new(0.2, 5, 0.2), CFrame.new(x, ridge - 2.5, A[3]), BRONZE, M.Metal, GHOST)
			local l = cylinder("ArcadeLamp", 5, 0.5, Vector3.new(x, ridge - 5.5, A[3]), GOLD, M.Neon, GHOST)
			light(l, 34, 0.9)
		end
	end
	local mid = (A[1] + A[2]) / 2
	for _, s in { -1, 1 } do
		part("ArcadeGlass", Vector3.new(A[2] - A[1], 0.25, len), CFrame.new(mid, (eave + ridge) / 2 + 0.5, A[3] + s * half / 2) * CFrame.Angles(s * slope, 0, 0), Color3.fromRGB(222, 206, 176), M.Glass, { Transparency = 0.72, CanQuery = false })
		part("ArcadeBeam", Vector3.new(A[2] - A[1], 1, 1), CFrame.new(mid, eave, A[3] + s * half), BRONZE, M.Metal, GHOST)
		part("ArcadeLine", Vector3.new(A[2] - A[1], 0.25, 0.25), CFrame.new(mid, eave - 0.7, A[3] + s * (half - 0.4)), GOLD, M.Neon, GHOST)
	end
	part("ArcadeRidge", Vector3.new(A[2] - A[1], 0.9, 0.9), CFrame.new(mid, ridge, A[3]), BRONZE, M.Metal, GHOST)
end

-- A flat slab over uneven ground; y = its top
local function slab(name: string, x0: number, z0: number, x1: number, z1: number, y: number, color: Color3, mat: Enum.Material)
	return part(name, Vector3.new(x1 - x0, 3, z1 - z0), CFrame.new((x0 + x1) / 2, y - 1.5, (z0 + z1) / 2), color, mat)
end
local function highest(x0: number, z0: number, x1: number, z1: number): number
	local y = -math.huge
	for i = 0, 8 do
		for k = 0, 8 do
			y = math.max(y, ground(x0 + (x1 - x0) * i / 8, z0 + (z1 - z0) * k / 8))
		end
	end
	return y
end
local function fountain(at: Vector3)
	if place("Gin_Fountain", CFrame.new(at)) then
		return
	end
	cylinder("FountainRim", 22, 2.2, at, MARBLE, M.Marble)
	cylinder("FountainWater", 20, 0.2, at + Vector3.new(0, 2.05, 0), Color3.fromRGB(110, 170, 190), M.Glass, { Transparency = 0.25, CanCollide = false })
	cylinder("FountainGlow", 22.6, 0.25, at, GOLD, M.Neon, GHOST)
	cylinder("FountainFoot", 4, 6, at, MARBLE, M.Marble)
	cylinder("FountainBowl", 11, 0.9, at + Vector3.new(0, 5, 0), MARBLE, M.Marble)
	cylinder("FountainFoot", 2, 9, at, BRONZE, M.Metal)
	cylinder("FountainBowl", 5.4, 0.7, at + Vector3.new(0, 8.4, 0), BRONZE, M.Metal)
end
-- A drive from (x, za) at height ya down or up to the ground at zb, 11 % at most
local function drive(name: string, x: number, za: number, zb: number, w: number, ya: number)
	local dir = math.sign(zb - za)
	local n = math.max(2, math.ceil(math.abs(zb - za) / 6))
	local step, y = math.abs(zb - za) / n, {}
	for k = 0, n do
		y[k] = -math.huge
		for _, u in { -0.48, -0.25, 0, 0.25, 0.48 } do
			y[k] = math.max(y[k], ground(x + u * w, za + dir * k * step) + 0.08)
		end
	end
	y[0] = math.max(y[0], ya)
	for k = 1, n do
		y[k] = math.max(y[k], y[k - 1] - 0.11 * step)
	end
	for k = n - 1, 0, -1 do
		y[k] = math.max(y[k], y[k + 1] - 0.11 * step)
	end
	for k = 1, n do
		local p, q = Vector3.new(x, y[k - 1], za + dir * (k - 1) * step), Vector3.new(x, y[k], za + dir * k * step)
		part(name, Vector3.new(w, 2.4, (q - p).Magnitude + 0.1), CFrame.lookAt((p + q) / 2, q) * CFrame.new(0, -1.2, 0), Color3.fromRGB(58, 56, 56), M.Asphalt)
	end
	for _, q in workspace:GetPartBoundsInBox(CFrame.new(x, ya + 4, (za + zb) / 2), Vector3.new(w - 1, 6, math.abs(zb - za)), others) do
		table.insert(blocked, ("%s: %s"):format(name, q:GetFullName()))
	end
end

-- 6. The hotel's forecourt: in and out on both sides, round island with a fountain. Meeting place for expensive cars
local F = D.forecourt
if near((F[1] + F[3]) / 2, (F[2] + F[4]) / 2) then
	local y = highest(F[1], F[2], F[3], F[4] + 3) + 0.1
	slab("Forecourt", F[1], F[2], F[3], F[4] + 3, y, STONE, M.Marble)
	local c = Vector3.new((F[1] + F[3]) / 2, y, (F[2] + F[4]) / 2)
	cylinder("IslandEdge", 40, 1, c, MARBLE, M.Marble)
	cylinder("Island", 38, 1.2, c, Color3.fromRGB(70, 104, 58), M.Grass)
	fountain(c + Vector3.new(0, 1.1, 0))
	for _, s in { -1, 1 } do
		drive("ForecourtDrive", c.X + s * 72, F[2] + 1, F[2] - 23, 40, y)
		for _, dz in { -36, -12, 12, 36 } do -- a row of bays on both sides
			part("BayLine", Vector3.new(24, 0.06, 0.4), CFrame.new(c.X + s * 86, y + 0.03, c.Z + dz), Color3.fromRGB(196, 150, 70), M.Metal, GHOST)
		end
	end
end

-- 7. Garden: lawn, paths, fountain, trees in planters, benches, cafe
local G = D.garden
if near(G.c[1], G.c[2]) then
	local x0, z0, x1, z1 = -872, 2189, -564, 2284
	local y = highest(x0, z0, x1, z1) + 0.1
	workspace.Terrain:FillBlock(CFrame.new((x0 + x1) / 2, y + 0.5, (z0 + z1) / 2), Vector3.new(x1 - x0 - 6, 7, z1 - z0 - 6), M.Air) -- nothing shows through from far away
	slab("Lawn", x0, z0, x1, z1, y, Color3.fromRGB(74, 108, 60), M.Grass)
	slab("GardenStep", x1, z0, x1 + 5.2, z1, y, STONE, M.Marble) -- closes the ditch between lawn and pavement
	slab("Path", x0, G.c[2] - 6, x1, G.c[2] + 6, y + 0.12, STONE, M.Marble)
	slab("Path", G.c[1] - 6, z0, G.c[1] + 6, z1, y + 0.12, STONE, M.Marble)
	cylinder("Round", 52, 0.2, Vector3.new(G.c[1], y, G.c[2]), STONE, M.Marble)
	fountain(Vector3.new(G.c[1], y + 0.2, G.c[2]))
	for _, t in G.trees do
		planter(t[1], t[2], Vector3.zAxis)
	end
	for k = 0, 5 do
		local a = math.pi / 6 + k * math.pi / 3
		local out = Vector3.new(math.cos(a), 0, math.sin(a))
		local p = Vector3.new(G.c[1], y + 0.2, G.c[2]) + out * 21
		place("Street_Bench_Wood", CFrame.lookAt(p, p - out))
	end
	for _, c in G.cafes do -- the open one looks at the fountain, the other one stands on the street corner
		local at = Vector3.new(c[2], y + 0.05, c[3])
		place(c[1], CFrame.lookAt(at, at + Vector3.new(c[4], 0, c[5])), true)
	end
end

-- 8. Drive of the car park
if garageY then
	drive("ParkingDrive", D.drive[1], D.drive[2], D.drive[4], 48, garageY)
end
local gone = {}
for n, c in missing do
	table.insert(gone, n .. " x" .. c)
end
return ("BuildGinmon: %d buildings (ground cut out of %d), %d pavement parts pale, %d gold wall panels, %d spots of earth off the roundabout, %d lamps, %d planters, %d plain parts; missing: %s\nblocked %d:\n%s"):format(made.buildings, cut, stones, panels, ring, made.lamps, made.planters, made.parts,
	if #gone > 0 then table.concat(gone, ", ") else "nothing", #blocked, table.concat(blocked, "\n"))

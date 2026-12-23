--!nocheck
-- M6b/M6c: Minato Docks, the whole waterfront from z 206 to 2724: container yards, warehouses, petrol station, cranes, ships, quay wall. Run in EDIT mode in CarGame_MapV2, and again after every BuildRoads run.
-- Reads ServerStorage.MapV2Data.Docks (Data/docks.json as text) and copies models from ServerStorage.MapKit:
-- Cargo_Container_Red, _Blue, _Yellow, _Green, Cargo_Ship, Streetlight_Single,
-- Dock_Warehouse, Dock_Warehouse_Drive, Quay_Crane, Petrol_Station, (scaled to studs, WorldPivot at the foot, front towards -Z).
-- A rerun replaces everything it made. The map's roads aren't changed: the paving lies 0.05 over Quay Road and Pier 3's land end.
assert(game.PlaceId == 101347881120570, "BuildDocks: wrong place, only CarGame_MapV2 (101347881120570)")
local CS, H, store = game:GetService("CollectionService"), game:GetService("HttpService"), game:GetService("ServerStorage")
local D = H:JSONDecode(store:WaitForChild("MapV2Data"):WaitForChild("Docks").Value)
local kit = assert(store:FindFirstChild("MapKit"), "ServerStorage.MapKit is missing")
local TAG = "MapV2Docks"
for _, p in CS:GetTagged(TAG) do
	p:Destroy()
end
local root = Instance.new("Folder")
root.Name = "Docks"
CS:AddTag(root, TAG)
root.Parent = workspace.City
local made = { parts = 0, containers = 0, warehouses = 0, cranes = 0, lamps = 0, rails = 0, trimmed = 0 }
local missing = {}
local function part(name: string, size: Vector3, cf: CFrame, color: Color3, mat: Enum.Material, class: string?)
	local p = Instance.new(class or "Part")
	p.Name, p.Anchored, p.Size, p.CFrame, p.Color, p.Material = name, true, size, cf, color, mat
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.CanTouch = false
	p.Parent = root
	made.parts += 1
	return p
end
local function place(name: string, cf: CFrame): Model?
	local src = kit:FindFirstChild(name)
	if not src then
		missing[name] = (missing[name] or 0) + 1
		return nil
	end
	local m = src:Clone()
	m:PivotTo(cf)
	m.Parent = root
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") then
			p.Anchored, p.CanTouch = true, false
			made.parts += 1
		end
	end
	return m
end

local terrain = workspace.Terrain
local function westEdge(z: number): number -- where Docks Road's asphalt begins, seen from the west
	for i = 2, #D.west do
		local a, b = D.west[i - 1], D.west[i]
		if z <= b[2] then
			return a[1] + (b[1] - a[1]) * (z - a[2]) / (b[2] - a[2])
		end
	end
	return D.west[#D.west][1]
end
-- No ground or grass may show through the paving (as BuildRoads does under its slabs)
local function clear(x0: number, x1: number, z0: number, z1: number)
	terrain:FillBlock(CFrame.new((x0 + x1) / 2, D.ground + 2.5, (z0 + z1) / 2), Vector3.new(x1 - x0, 11, z1 - z0), Enum.Material.Air)
end

-- Old rails inside the yard and along the warehouses, and the walls of Pier 3 (and the ends of piers 2 and 4) as far as they stand on land
local TOP, QX, Y = D.ground, D.quay_x, D.yard
local MORE = D.more -- both ends of the waterfront, on sloping ground (docks_ends.py)
local function onStrip(z: number): boolean
	for _, q in MORE.west_rails do
		if z > q[1] and z < q[2] then
			return true
		end
	end
	return false
end
local Z0, Z1 = Y[1][2], Y[#Y][2]
for _, p in workspace.City:GetDescendants() do
	if p:IsA("BasePart") and not p:IsDescendantOf(root) then
		local c = p.Position
		if p.Name == "GuardRail" and c.Z > MORE.rails[1] and c.Z < MORE.rails[2] and c.X > 3794 and c.X < QX + 6 then
			p:Destroy()
			made.rails += 1
		elseif p.Name == "GuardRail" and p:GetAttribute("RoadId") == "docks_rd" and c.Z > D.west[1][2] and c.Z < D.west[#D.west][2] and c.X < westEdge(c.Z) + 20 then
			p:Destroy()
			made.rails += 1
		elseif p.Name == "GuardRail" and p:GetAttribute("RoadId") == "docks_rd" and onStrip(c.Z) and c.X < 3794 + 14 then
			p:Destroy()
			made.rails += 1
		elseif p.Name == "DeckWall" and tostring(p:GetAttribute("RoadId")):match("^pier_") then
			local dir, half = p.CFrame.LookVector, p.Size.Z / 2 -- walls run along their Z
			local a, b = c + dir * half, c - dir * half
			if a.X > b.X then
				a, b = b, a
			end
			if b.X <= QX + 1 then
				p:Destroy()
				made.rails += 1
			elseif a.X < QX then
				a = a:Lerp(b, (QX - a.X) / (b.X - a.X))
				p.Size, p.CFrame = Vector3.new(p.Size.X, p.Size.Y, (b - a).Magnitude), CFrame.lookAt((a + b) / 2, b)
				made.trimmed += 1
			end
		end
	end
end

-- Paving: concrete panels, flush with Docks Road, a wedge along its slanting edge
local TONES = { Color3.fromRGB(158, 157, 151), Color3.fromRGB(151, 150, 145), Color3.fromRGB(163, 161, 154) }
for i = 2, #Y do
	local x0, z0, x1, z1 = Y[i - 1][1], Y[i - 1][2], Y[i][1], Y[i][2]
	local from, len = math.max(x0, x1), z1 - z0
	local n = 3
	local w = (QX - from) / n
	for k = 1, n do
		part("Paving", Vector3.new(w, 1, len), CFrame.new(from + w * (k - 0.5), TOP - 0.5, (z0 + z1) / 2), TONES[(i + k * 2) % 3 + 1], Enum.Material.Concrete)
	end
	clear(from, QX, z0, z1)
	local gap = math.abs(x1 - x0)
	if gap > 0.05 then -- right triangle: its square corner lies at (from, the end where the road is nearer the yard's far side)
		local wide = if x0 < x1 then z0 else z1 -- the end where the yard reaches further towards the road
		local toWide = Vector3.new(0, 0, if wide == z0 then -1 else 1)
		-- wedge: Y axis along -X (tall side), Z axis along the road, X axis up
		local y, z = Vector3.new(-1, 0, 0), toWide
		local x = y:Cross(z)
		part("Paving", Vector3.new(1, gap, len), CFrame.fromMatrix(Vector3.new(from - gap / 2, TOP - 0.5, (z0 + z1) / 2), x, y, z), TONES[1], Enum.Material.Concrete, "WedgePart")
	end
end

-- close the ditches between the yards and Pier 4, on both sides of it; they lie under the paving and the road
part("Paving", Vector3.new(16, 1, 10), CFrame.new(QX - 8, TOP - 0.65, Z1 + 4.5), TONES[1], Enum.Material.Concrete)
part("Paving", Vector3.new(100, 1, 10), CFrame.new(3890, TOP - 0.85, Z1 + 4.5), TONES[1], Enum.Material.Concrete)
part("Paving", Vector3.new(100, 1, 8), CFrame.new(3890, TOP - 0.85, 2046), TONES[1], Enum.Material.Concrete)

-- The same along the other side of Docks Road, for the warehouses: 6 thick, because the ground lies up to 4 lower there
local W, BACK = D.west, D.west_back
for i = 2, #W do
	local x0, z0, x1, z1 = W[i - 1][1], W[i - 1][2], W[i][1], W[i][2]
	local to, len = math.min(x0, x1), z1 - z0
	local w = (to - BACK) / 3
	for k = 1, 3 do
		part("Paving", Vector3.new(w, 6, len), CFrame.new(BACK + w * (k - 0.5), TOP - 3, (z0 + z1) / 2), TONES[(i + k * 2) % 3 + 1], Enum.Material.Concrete)
	end
	clear(BACK, to, z0, z1)
	local gap = math.abs(x1 - x0)
	if gap > 0.05 then
		local toWide = Vector3.new(0, 0, if x0 > x1 then -1 else 1)
		local y, z = Vector3.new(1, 0, 0), toWide
		part("Paving", Vector3.new(1, gap, len), CFrame.fromMatrix(Vector3.new(to + gap / 2, TOP - 0.5, (z0 + z1) / 2), y:Cross(z), y, z), TONES[1], Enum.Material.Concrete, "WedgePart")
	end
end
-- Slopes down to the ground at the back and at both ends, so cars get on and off everywhere
local function slope(a: Vector3, b: Vector3, out: Vector3) -- a to b: the paving's edge
	local mid = (a + b) / 2
	local top, low = mid, mid + out * 24 - Vector3.new(0, 5.2, 0)
	local cf = CFrame.lookAt((top + low) / 2, low)
	part("PavingSlope", Vector3.new((b - a).Magnitude, 1, (low - top).Magnitude), cf * CFrame.new(0, -0.5, 0), TONES[2], Enum.Material.Concrete)
end
local wz0, wz1 = W[1][2], W[#W][2]
slope(Vector3.new(BACK, TOP, wz0), Vector3.new(BACK, TOP, wz1), Vector3.new(-1, 0, 0))
slope(Vector3.new(BACK, TOP, wz0), Vector3.new(W[1][1], TOP, wz0), Vector3.new(0, 0, -1))
slope(Vector3.new(BACK, TOP, wz1), Vector3.new(W[#W][1], TOP, wz1), Vector3.new(0, 0, 1))

-- The quay: the rough bank in front of the yard goes, a straight concrete wall with rubber fenders stands there instead.
-- It also closes the air pockets under the ground behind it. Blocks on the 4-stud terrain grid.
local function height(z: number): number -- top of the quay
	for i = 2, #D.quay do
		local a, b = D.quay[i - 1], D.quay[i]
		if z >= a[1] and z <= b[1] then
			return a[2] + (b[2] - a[2]) * (z - a[1]) / (b[1] - a[1])
		end
	end
	return if z < D.quay[1][1] then D.quay[1][2] else D.quay[#D.quay][2]
end
local WALL0, WALL1 = MORE.wall[1], MORE.wall[2]
for z = math.ceil(WALL0 / 4) * 4, WALL1 - 4, 64 do
	local len = math.min(64, math.floor(WALL1 / 4) * 4 - z)
	terrain:FillBlock(CFrame.new(3976, 4, z + len / 2), Vector3.new(48, 72, len), Enum.Material.Air) -- from -32 up to 40 first (water only fills air), and 4 behind the wall's face, or earth bulges through it
	terrain:FillBlock(CFrame.new(3978, -16, z + len / 2), Vector3.new(44, 32, len), Enum.Material.Water)
end
for z = WALL0, WALL1 - 1, 48 do
	local z1 = math.min(z + 48, WALL1)
	local a, b = Vector3.new(QX - 1, height(z) - 1, z), Vector3.new(QX - 1, height(z1) - 1, z1)
	local tall = math.max(a.Y, b.Y) + 34
	part("QuayWall", Vector3.new(3, tall, (b - a).Magnitude + 0.1), CFrame.lookAt((a + b) / 2, b) * CFrame.new(0, -tall / 2, 0), Color3.fromRGB(122, 121, 116), Enum.Material.Concrete)
end

-- Paving on sloping ground: [x0, x1, z0, z1, height at (x0,z0), (x1,z0), (x0,z1), (x1,z1), thickness]
for i, t in MORE.tiles do
	local x0, x1, z0, z1 = t[1], t[2], t[3], t[4]
	local mid = Vector3.new((x0 + x1) / 2, (t[5] + t[6] + t[7] + t[8]) / 4, (z0 + z1) / 2)
	local right = Vector3.new(x1 - x0, (t[6] + t[8] - t[5] - t[7]) / 2, 0)
	local back = Vector3.new(0, (t[7] + t[8] - t[5] - t[6]) / 2, z1 - z0)
	local up = back:Cross(right).Unit
	local cf = CFrame.fromMatrix(mid, right.Unit, up, right.Unit:Cross(up))
	part("Paving", Vector3.new(right.Magnitude + 0.04, t[9], back.Magnitude + 0.04), cf * CFrame.new(0, -t[9] / 2, 0), TONES[(i + i // 3) % 3 + 1], Enum.Material.Concrete)
	-- keep 4 off the back edge of the strips, so no ditch opens beside them
	local cut = if x0 <= D.west_back + 1 then 4 else 0
	terrain:FillBlock(cf * CFrame.new(cut / 2, 2.5, 0), Vector3.new(right.Magnitude - cut, 11, back.Magnitude), Enum.Material.Air)
	if z0 == 70 then -- the hill stands higher than the north edge: take it down to the paving's height for 4 studs, or it bulges over the edge
		terrain:FillBlock(cf * CFrame.new(0, 4, -back.Magnitude / 2 - 1), Vector3.new(right.Magnitude, 8, 6), Enum.Material.Air)
	end
	-- the west strips stand up to 2.4 over the ground: slopes along their back and at their ends, like the first strip has
	if x1 < 3800 then
		local function skirt(a: Vector3, b: Vector3, out: Vector3)
			local along, down = (b - a).Unit, (out * 24 - Vector3.new(0, 5.2, 0)).Unit
			local n = along:Cross(down).Unit
			if n.Y < 0 then
				along, n = -along, -n
			end
			part("PavingSlope", Vector3.new((b - a).Magnitude + 0.04, 1, 24.6), CFrame.fromMatrix((a + b) / 2 + down * 12.3 - n * 0.5, along, n, along:Cross(n)), TONES[2], Enum.Material.Concrete)
		end
		local nw, ne = Vector3.new(x0, t[5], z0), Vector3.new(x1, t[6], z0)
		local sw, se = Vector3.new(x0, t[7], z1), Vector3.new(x1, t[8], z1)
		if x0 <= D.west_back + 1 then
			skirt(nw, sw, Vector3.new(-1, 0, 0))
		end
		for _, q in MORE.west_rails do -- where each strip begins and ends
			if math.abs(z0 - q[1]) < 1 and z0 ~= 2284 then
				skirt(nw, ne, Vector3.new(0, 0, -1))
			elseif math.abs(z1 - q[2]) < 1 and z1 ~= 912 then
				skirt(sw, se, Vector3.new(0, 0, 1))
			end
		end
	end
end
-- behind the quay wall's southern end, where the yard has stopped: the cleared bank would be a trench there
part("Paving", Vector3.new(13, 6, WALL1 - 2664), CFrame.new(QX - 6.5, 9.95 - 3, (2664 + WALL1) / 2), TONES[1], Enum.Material.Concrete)
-- and in front of its northern end, where clearing the terrain leaves a hole between the paving and the hill
part("Paving", Vector3.new(11, 6, 5), CFrame.new(QX - 5.5, 24.05 - 3, 204), TONES[1], Enum.Material.Concrete)

-- Edge: a low wall you can see, and an invisible one above it, so no car falls into the bay (owner, 23 Dec)
local EDGE, STRIPE = Color3.fromRGB(134, 132, 126), Color3.fromRGB(222, 178, 48)
local function edge(a: Vector3, b: Vector3, visible: boolean)
	local mid, len = (a + b) / 2, (b - a).Magnitude
	local cf = CFrame.lookAt(mid, b)
	if visible then
		part("QuayEdge", Vector3.new(1.6, 4, len), cf * CFrame.new(0, 1, 0), EDGE, Enum.Material.Concrete)
		part("QuayEdgeStripe", Vector3.new(1.7, 0.5, len), cf * CFrame.new(0, 2.9, 0), STRIPE, Enum.Material.SmoothPlastic)
	end
	local p = part("QuaySafety", Vector3.new(1, 80, len), cf * CFrame.new(0, 39, 0), EDGE, Enum.Material.SmoothPlastic)
	p.Transparency, p.CastShadow, p.CanQuery = 1, false, false
end
local function mouth(z: number): boolean -- a pier starts here
	for _, q in D.piers do
		local t = (QX - q[1]) / (q[4] - q[1])
		if math.abs(z - (q[3] + (q[6] - q[3]) * t)) < 25 then
			return true
		end
	end
	return false
end
local start: number? = nil
for z = 206, 2692, 2 do -- the whole quay
	local stop = mouth(z) or z == 2692 or (start and z - start >= 48)
	if start and stop then
		if z - start >= 2 then
			edge(Vector3.new(QX, height(start), start), Vector3.new(QX, height(z), z), true)
		end
		start = nil
	end
	if not start and not mouth(z) then
		start = z
	end
end
for z = 240, 2680, 48 do
	if not mouth(z) then
		part("Fender", Vector3.new(1.6, 9, 3), CFrame.new(QX + 0.6, 2, z), Color3.fromRGB(28, 28, 30), Enum.Material.SmoothPlastic)
	end
end
for _, q in D.piers do
	local a, b = Vector3.new(q[1], q[2], q[3]), Vector3.new(q[4], q[5], q[6])
	local dir = (b - a).Unit
	local side = dir:Cross(Vector3.yAxis)
	a = a:Lerp(b, (QX + 1 - a.X) / (b.X - a.X))
	for _, s in { -1, 1 } do
		edge(a + side * s * 24.6, b + side * s * 24.6, false)
	end
	edge(b + side * 24.6 - dir * 1.2, b - side * 24.6 - dir * 1.2, true)
end

-- Containers, ship and lamps
local COLOURS = { "Red", "Blue", "Yellow", "Green" }
for _, c in D.containers do
	local cf = CFrame.new(c[1], TOP + c[2] * 9.25, c[3]) * CFrame.Angles(0, math.pi * c[4], 0)
	if place("Cargo_Container_" .. COLOURS[c[5]], cf) then
		made.containers += 1
	end
end
place("Cargo_Ship", CFrame.new(D.ship[1], D.ship[2], D.ship[3])) -- bow to the north
for _, w in D.warehouses do -- x, z, where the front looks, model
	local p = Vector3.new(w[1], TOP, w[2])
	if place(w[5], CFrame.lookAt(p, p + Vector3.new(w[3], 0, w[4]))) then
		made.warehouses += 1
	end
end
for _, z in D.cranes do -- front, the long arm, towards the water
	local p = Vector3.new(D.crane_x, TOP, z)
	if place("Quay_Crane", CFrame.lookAt(p, p + Vector3.xAxis)) then
		made.cranes += 1
	end
end
-- The same at both ends, on the slope. "tilt" leans a model with the ground: rise per stud along X and Z.
local function tilt(x: number, y: number, z: number, sx: number, sz: number): CFrame
	local right, back = Vector3.new(1, sx, 0).Unit, Vector3.new(0, sz, 1).Unit
	local up = back:Cross(right).Unit
	return CFrame.fromMatrix(Vector3.new(x, y, z), right, up, right:Cross(up))
end
for _, c in MORE.containers do -- x, ground, z, level, turned, colour, slope X, slope Z
	local cf = tilt(c[1], c[2], c[3], c[7], c[8]) * CFrame.new(0, c[4] * 9.25, 0) * CFrame.Angles(0, math.pi * c[5], 0)
	if place("Cargo_Container_" .. COLOURS[c[6]], cf) then
		made.containers += 1
	end
end
for _, b in MORE.bases do -- x, top, z, look x, look z, width, depth, height: level concrete under a warehouse, like a loading dock
	local p = Vector3.new(b[1], b[2], b[3])
	local cf = CFrame.lookAt(p, p + Vector3.new(b[4], 0, b[5]))
	part("WarehouseBase", Vector3.new(b[6], b[8], b[7]), cf * CFrame.new(0, -b[8] / 2 - 0.02, 0), EDGE, Enum.Material.Concrete)
	part("WarehouseBaseStripe", Vector3.new(b[6] + 0.1, 0.5, 0.2), cf * CFrame.new(0, -0.5, -b[7] / 2), STRIPE, Enum.Material.SmoothPlastic)
end
for _, f in MORE.forecourts do -- x, top, z, slope X, slope Z, size X, size Z: clean ground under a petrol station, one smooth slab with a white line round it
	local cf = tilt(f[1], f[2], f[3], f[4], f[5])
	part("Forecourt", Vector3.new(f[6], 1, f[7]), cf * CFrame.new(0, -0.5, 0), Color3.fromRGB(96, 100, 106), Enum.Material.SmoothPlastic)
	for _, s in { -1, 1 } do
		local a = part("ForecourtLine", Vector3.new(f[6] - 4, 0.1, 0.6), cf * CFrame.new(0, -0.02, s * (f[7] / 2 - 2.3)), Color3.fromRGB(236, 238, 240), Enum.Material.SmoothPlastic)
		local b = part("ForecourtLine", Vector3.new(0.6, 0.1, f[7] - 5.2), cf * CFrame.new(s * (f[6] / 2 - 2.3), -0.02, 0), Color3.fromRGB(236, 238, 240), Enum.Material.SmoothPlastic)
		a.CanCollide, b.CanCollide = false, false
	end
end
for _, w in MORE.items do -- model, x, y, z, look x, look z, (slope X, slope Z)
	local p = Vector3.new(w[2], w[3], w[4])
	local look = Vector3.new(w[5], 0, w[6])
	local cf = CFrame.lookAt(p, p + look)
	if w[7] then
		cf = tilt(p.X, p.Y, p.Z, w[7], w[8]) * CFrame.lookAt(Vector3.zero, look)
	end
	if place(w[1], cf) and w[1] ~= "Petrol_Station" then
		made.warehouses += 1
	end
end
for _, q in MORE.cranes do
	local p = Vector3.new(q[1], q[2], q[3])
	if place("Quay_Crane", CFrame.lookAt(p, p + Vector3.xAxis)) then
		made.cranes += 1
	end
end
for _, q in MORE.ships do
	place("Cargo_Ship", CFrame.new(q[1], q[2], q[3]))
end
for _, l in MORE.lamps do -- x, ground, z, where the arm points along X
	local p = Vector3.new(l[1], l[2], l[3])
	if place("Streetlight_Single", CFrame.lookAt(p, p + Vector3.new(l[4], 0, 0))) then
		made.lamps += 1
	end
end
local lamps = table.clone(D.lamps)
table.move(D.west_lamps, 1, #D.west_lamps, #lamps + 1, lamps)
for _, l in lamps do -- x, z, where the arm points along X
	local p = Vector3.new(l[1], TOP, l[2])
	if place("Streetlight_Single", CFrame.lookAt(p, p + Vector3.new(l[3], 0, 0))) then
		made.lamps += 1
	end
end

-- The car spawn that stood in a lane between two rows
local s = D.car_spawn
for _, m in CS:GetTagged("CarSpawnPoint") do
	if (m.Position - Vector3.new(s.old[1], m.Position.Y, s.old[2])).Magnitude < 6 then
		local p = Vector3.new(s.new[1], m.Position.Y, s.new[2])
		m.CFrame = CFrame.lookAt(p, p + Vector3.new(s.look[1], s.look[2], s.look[3]))
	end
end
local waiting = {}
for name, n in missing do
	table.insert(waiting, name .. " x" .. n)
end
return ("BuildDocks: %d containers, %d warehouses, %d cranes, %d lamps, %d old rails and walls removed, %d trimmed, %d parts, missing: %s"):format(made.containers, made.warehouses, made.cranes, made.lamps, made.rails, made.trimmed,
	made.parts, if #waiting > 0 then table.concat(waiting, ", ") else "nothing")

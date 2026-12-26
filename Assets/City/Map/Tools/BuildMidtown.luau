--!nocheck
-- Midtown M1, the city centre: main square with fountains, boulevard, sky tower, twin towers and the towers around them. Run in EDIT mode in CarGame_MapV2.
-- Reads ServerStorage.MapV2Data.Midtown (Data/midtown.json as text); towers and tree come from ServerStorage.MidKit, lamps from MapKit, benches from CityKit.
-- Streets, pavements and terrain are not changed. A rerun replaces everything it made.
assert(game.PlaceId == 101347881120570, "BuildMidtown: wrong place, only CarGame_MapV2 (101347881120570)")
local CS, HS, store = game:GetService("CollectionService"), game:GetService("HttpService"), game:GetService("ServerStorage")
local D = HS:JSONDecode(store:WaitForChild("MapV2Data"):WaitForChild("Midtown").Value)
local kits = { assert(store:FindFirstChild("MidKit"), "BuildMidtown: no MidKit"), store:FindFirstChild("MapKit"), store:FindFirstChild("CityKit") }
local TAG, M = "MapV2Midtown", Enum.Material
for _, old in CS:GetTagged(TAG) do
	old:Destroy()
end
local root = Instance.new("Folder")
root.Name = "Midtown"
CS:AddTag(root, TAG)
root.Parent = workspace.City
local rgb = Color3.fromRGB
local PALE, PALE2, DARK = rgb(160, 155, 146), rgb(142, 139, 133), rgb(70, 70, 76)
local EDGE, STEEL, GLASS, SILVER, BLUE, WARM = rgb(202, 197, 188), rgb(95, 98, 104), rgb(170, 190, 205), rgb(190, 195, 202), rgb(120, 165, 200), rgb(200, 120, 70)
local made, missing, blocked = { buildings = 0, trees = 0, lamps = 0, parts = 0 }, {}, {}
local up = Vector3.yAxis

local terrain, solid, others = RaycastParams.new(), RaycastParams.new(), OverlapParams.new()
terrain.FilterType, terrain.FilterDescendantsInstances, terrain.IgnoreWater = Enum.RaycastFilterType.Include, { workspace.Terrain }, true
solid.FilterType, solid.FilterDescendantsInstances = Enum.RaycastFilterType.Exclude, { workspace.Terrain, root }
others.FilterType, others.FilterDescendantsInstances = Enum.RaycastFilterType.Exclude, { workspace.Terrain, root }
local function ground(x, z) -- terrain, or a road or pavement slab up to 3 above it
	local t = workspace:Raycast(Vector3.new(x, 70, z), Vector3.new(0, -140, 0), terrain)
	local y = if t then t.Position.Y else 18
	local s = workspace:Raycast(Vector3.new(x, y + 3, z), Vector3.new(0, -6, 0), solid)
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
local function light(parent, range, bright, angle)
	local l = Instance.new(if angle then "SpotLight" else "PointLight")
	l.Range, l.Brightness, l.Color, l.Shadows = range, bright, rgb(255, 214, 160), false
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
		if p:IsA("BasePart") and p.Material == M.Neon and not p:GetAttribute("NeonColor") then
			p:SetAttribute("NeonColor", p.Color)
			CS:AddTag(p, "StreetLight")
		end
	end
	m.Parent = root
	return m
end
local function taken(name, cf, size)
	local hit = workspace:GetPartBoundsInBox(cf * CFrame.new(0, size.Y / 2 + 1.5, 0), size * 0.96, others)
	if #hit > 0 then
		table.insert(blocked, ("%s at (%d, %d): %s"):format(name, cf.X, cf.Z, hit[1]:GetFullName()))
	end
	return #hit > 0
end
-- Old raised earth, 2.3 high, lies under the north-west corner: a stone terrace covers it, so the square stays level with the streets
local TERRACE = { x0 = -277, z0 = 1221, x1 = -201, z1 = 1302 }
local function onTerrace(x, z)
	return x >= TERRACE.x0 and x <= TERRACE.x1 and z >= TERRACE.z0 and z <= TERRACE.z1
end
local function highest(x0, z0, x1, z1, skip)
	local y = -math.huge
	for i = 0, 12 do
		for k = 0, 12 do
			local x, z = x0 + (x1 - x0) * i / 12, z0 + (z1 - z0) * k / 12
			if not (skip and onTerrace(x, z)) then
				y = math.max(y, ground(x, z))
			end
		end
	end
	return y
end
local function slab(name, x0, z0, x1, z1, y --[[top]], h, color, mat, more)
	return part(name, Vector3.new(x1 - x0, h, z1 - z0), CFrame.new((x0 + x1) / 2, y - h / 2, (z0 + z1) / 2), color, mat, more)
end

-- 1. Pale stone: the square and the court between the twin towers
local P, Q = D.plaza, D.court
local PY, QY = highest(P.x0, P.z0, P.x1, P.z1, true) + 0.1, highest(Q.x0, Q.z0, Q.x1, Q.z1) + 0.1
local HOLE = { x = 7, z0 = -17, z1 = 10, deep = 12 } -- stairwells of the metro entrances, measured from the pavilion's middle
do -- the square's stone, open over the two stairwells
	local mz = D.metro[1][2]
	local a, b = mz + HOLE.z0, mz + HOLE.z1
	slab("Plaza", P.x0, P.z0, P.x1, a, PY, 3, PALE, M.Limestone)
	slab("Plaza", P.x0, b, P.x1, P.z1, PY, 3, PALE, M.Limestone)
	local xs = { D.metro[1][1], D.metro[2][1] }
	table.sort(xs)
	slab("Plaza", P.x0, a, xs[1] - HOLE.x, b, PY, 3, PALE, M.Limestone)
	slab("Plaza", xs[1] + HOLE.x, a, xs[2] - HOLE.x, b, PY, 3, PALE, M.Limestone)
	slab("Plaza", xs[2] + HOLE.x, a, P.x1, b, PY, 3, PALE, M.Limestone)
end
local TY = highest(TERRACE.x0, TERRACE.z0, TERRACE.x1, TERRACE.z1) + 0.1
slab("Terrace", TERRACE.x0, TERRACE.z0, TERRACE.x1, TERRACE.z1, TY, 4, PALE, M.Limestone)
do -- steps down to the boulevard, over the whole front
	local n = math.ceil((TY - PY) / 0.5)
	for i = 1, n - 1 do
		slab("TerraceStep", TERRACE.x0, TERRACE.z1, TERRACE.x1, TERRACE.z1 + (n - i) * 1.2, PY + (TY - PY) * i / n, (TY - PY) / n, if i % 2 == 0 then PALE else EDGE, M.Limestone)
	end
end
slab("Court", Q.x0, Q.z0, Q.x1, Q.z1, QY, 3, PALE, M.Limestone)
local WHITE = rgb(228, 228, 224)
local B = D.boulevard
local function line(x0, z0, x1, z1, y)
	slab("RoadLine", x0, z0, x1, z1, y + 0.03, 0.05, WHITE, M.SmoothPlastic, GHOST)
end
for i, q in B.parts do -- four lanes, level with the stone
	local y = (if i == 1 then PY else QY) + 0.06
	local road = slab("Boulevard", q[1], B.z[1], q[2], B.z[2], y, 1, DARK, M.Asphalt)
	road:SetAttribute("Drive", true)
	road:SetAttribute("RoadId", "mid_boulevard")
	local mid = (B.z[1] + B.z[2]) / 2
	for _, u in { -0.7, 0.7 } do
		line(q[1] + 16, mid + u - 0.2, q[2] - 16, mid + u + 0.2, y)
	end
	for x = q[1] + 18, q[2] - 24, 14 do
		for _, u in { -11, 11 } do
			line(x, mid + u - 0.2, x + 6, mid + u + 0.2, y)
		end
	end
	for _, u in { B.z[1] + 0.4, B.z[2] - 0.4 } do
		slab("KerbLine", q[1], u - 0.4, q[2], u + 0.4, y + 0.02, 0.1, EDGE, M.Limestone, GHOST)
	end
	for _, x in B.zebra do
		if x > q[1] and x < q[2] then
			for z = B.z[1] + 2, B.z[2] - 4, 5 do
				line(x - 5, z, x + 5, z + 2.6, y)
			end
		end
	end
end
local function base(x, z)
	if onTerrace(x, z) then
		return TY
	elseif x > P.x0 and x < P.x1 and z > P.z0 and z < P.z1 then
		return PY
	elseif x > Q.x0 and x < Q.x1 and z > Q.z0 and z < Q.z1 then
		return QY
	end
	return ground(x, z)
end
-- Aprons: from the stone down to the street, 11 % at most
local aprons, kerbs = {}, {}
local removed = store:FindFirstChild("Midtown_Removed") or Instance.new("Folder")
removed.Name, removed.Parent = "Midtown_Removed", store
local KERB = { StreetKerb = true, KerbBevel = true, GuardRail = true }
local function openKerb(mid, dir, side, w) -- cuts kerbs and rails out of a mouth; the originals go to Midtown_Removed
	for _, p in workspace:GetPartBoundsInBox(CFrame.lookAt(mid, mid + dir), Vector3.new(w - 0.5, 12, 26), others) do
		if KERB[p.Name] then
			local alongX = p.Size.X > p.Size.Z
			local axis, len = if alongX then p.CFrame.RightVector else p.CFrame.LookVector, math.max(p.Size.X, p.Size.Z)
			if math.abs(axis:Dot(side)) < 0.9 then
				continue
			end
			axis *= math.sign(axis:Dot(side))
			local c = (p.Position - mid):Dot(side)
			for _, q in { { c - len / 2, -w / 2 }, { w / 2, c + len / 2 } } do
				if q[2] - q[1] > 0.2 then
					local k = p:Clone()
					k.Size = if alongX then Vector3.new(q[2] - q[1], p.Size.Y, p.Size.Z) else Vector3.new(p.Size.X, p.Size.Y, q[2] - q[1])
					k.CFrame = p.CFrame + axis * ((q[1] + q[2]) / 2 - c)
					k.Parent = p.Parent
				end
			end
			table.insert(kerbs, ("%s (%.1f, %.1f) length %.0f"):format(p.Name, p.Position.X, p.Position.Z, len))
			p.Parent = removed
		end
	end
end
local function toRoad(from, dir, side, w) -- how far it is to the road, over the whole width
	local far = 0
	for _, u in { -0.49, -0.25, 0, 0.25, 0.49 } do
		for d = 0, 10, 0.25 do
			local q = from + dir * d + side * (u * w)
			local s = workspace:Raycast(Vector3.new(q.X, 22, q.Z), up * -8, solid)
			if s and s.Instance:GetAttribute("RoadId") and s.Instance.Parent.Name ~= "JunctionProps" then
				far = math.max(far, d)
				break
			end
		end
	end
	return far
end
for _, a in D.aprons do
	local p0, p1, w = Vector3.new(a[1], 0, a[2]), Vector3.new(a[3], 0, a[4]), a[5]
	local dir = (p1 - p0).Unit
	local side = dir:Cross(up)
	openKerb(Vector3.new(a[3], PY, a[4]), dir, side, w)
	p1 += dir * (toRoad(p1, dir, side, w) + 0.8)
	local n = math.ceil((p1 - p0).Magnitude / 3)
	local step, y = (p1 - p0).Magnitude / n, {}
	for k = 0, n do
		y[k] = -math.huge
		for _, u in { -0.48, -0.25, 0, 0.25, 0.48 } do
			local q = p0 + dir * (k * step) + side * (u * w)
			y[k] = math.max(y[k], ground(q.X, q.Z) + 0.06)
		end
	end
	y[0] = base(a[1] - dir.X * 2, a[2] - dir.Z * 2) + 0.06
	for k = 1, n - 1 do -- straight from the stone to the road, no dip in the ditch between them
		y[k] = math.max(y[k], y[0] + (y[n] - y[0]) * k / n)
	end
	for k = 1, n do
		y[k] = math.max(y[k], y[k - 1] - 0.11 * step)
	end
	for k = n - 1, 1, -1 do
		y[k] = math.max(y[k], y[k + 1] - 0.11 * step)
	end
	for k = 1, n do
		local s, e = p0 + dir * ((k - 1) * step) + up * y[k - 1], p0 + dir * (k * step) + up * y[k]
		part("Apron", Vector3.new(w, 2, (e - s).Magnitude + 0.1), CFrame.lookAt((s + e) / 2, e) * CFrame.new(0, -1, 0), DARK, M.Asphalt):SetAttribute("Drive", true)
	end
	table.insert(aprons, ("%.2f"):format(y[n] - ground(p1.X, p1.Z)))
	local mid = (p0 + p1) / 2
	for _, q in workspace:GetPartBoundsInBox(CFrame.lookAt(mid + up * (y[0] + 5), mid + up * (y[0] + 5) + dir), Vector3.new(w, 8, (p1 - p0).Magnitude + 4), others) do
		table.insert(blocked, ("apron at (%d, %d): %s"):format(mid.X, mid.Z, q:GetFullName()))
	end
end

-- 2. Towers
local SIZE = { Mid_SkyTower = { 86, 86, 360 }, Mid_Twin = { 190, 60, 230 }, Mid_Slab = { 76, 46, 210 }, Mid_Step = { 60, 60, 250 }, Mid_Round = { 56, 56, 180 }, Mid_Office = { 60, 46, 110 },
	Mid_Gate = { 120, 60, 150 }, Mid_Exchange = { 120, 84, 70 } }
local LOBBY = { Mid_Round = true, Mid_Slab = true, Mid_Step = true, Mid_Office = true }
local function lobby(m, name, cf, s) -- GinRooms.client.luau hides the furnished lobby far away and shows this plain warm block instead
	local rooms = m:FindFirstChild("Rooms")
	if rooms and LOBBY[name] then
		CS:AddTag(rooms, "GinRooms")
		part("RoomsFar", Vector3.new(s[1] - 8, 18, s[2] - 12), cf * CFrame.new(0, 10, 0), rgb(125, 110, 95), M.Neon, { Transparency = 1, CanCollide = false, CanQuery = false }, m)
	end
end
local steps = {}
for _, b in D.buildings do
	local name, x, z, look, s = b[1], b[2], b[3], Vector3.new(b[4], 0, b[5]), SIZE[b[1]]
	local side = Vector3.new(-look.Z, 0, look.X)
	local top, low = -math.huge, math.huge
	for u = -0.5, 0.5, 0.125 do
		for v = -0.5, 0.5, 0.125 do
			local q = Vector3.new(x, 0, z) + side * (u * s[1]) + look * (v * s[2])
			local g = base(q.X, q.Z)
			top, low = math.max(top, g), math.min(low, g)
		end
	end
	local at = Vector3.new(x, top + 0.05, z)
	local cf = CFrame.lookAt(at, at + look)
	taken(name, cf, Vector3.new(s[1], 30, s[2]))
	local model = place(name, cf)
	if model then
		made.buildings += 1
		lobby(model, name, cf, s)
		if name == "Mid_SkyTower" then
			cylinder("Foundation", 70, top - low + 2, at - up * (top - low + 2.01), PALE2, M.Limestone)
		elseif name == "Mid_Twin" then
			for _, u in { -65, 65 } do
				part("Foundation", Vector3.new(58, top - low + 2, 58), cf * CFrame.new(u, -(top - low + 2) / 2 - 0.01, 0), PALE2, M.Limestone)
			end
		else
			part("Foundation", Vector3.new(s[1] - 1.5, top - low + 2, s[2] - 1.5), cf * CFrame.new(0, -(top - low + 2) / 2 - 0.01, 0), PALE2, M.Limestone)
		end
		local f = Vector3.new(x, 0, z) + look * (s[2] / 2 + 4)
		if at.Y - base(f.X, f.Z) > 0.8 then
			table.insert(steps, ("%s (%d, %d) %.1f"):format(name, x, z, at.Y - base(f.X, f.Z)))
		end
	end
end

-- 3. Fountain pool in line with the sky tower
local W = D.pool
do
	local x0, z0, x1, z1 = W[1], W[2], W[3], W[4]
	for _, q in { { x0 - 2, z0 - 2, x1 + 2, z0 }, { x0 - 2, z1, x1 + 2, z1 + 2 }, { x0 - 2, z0, x0, z1 }, { x1, z0, x1 + 2, z1 } } do
		slab("PoolRim", q[1], q[2], q[3], q[4], PY + 1.3, 1.4, EDGE, M.Marble)
	end
	slab("PoolFloor", x0, z0, x1, z1, PY + 0.2, 0.3, rgb(34, 66, 96), M.SmoothPlastic)
	slab("PoolWater", x0, z0, x1, z1, PY + 0.9, 0.2, rgb(90, 140, 175), M.Glass, { Transparency = 0.35, Reflectance = 0.15, CanCollide = false, CanQuery = false })
	for _, q in { { x0, z0, x0 + 0.3, z1 }, { x1 - 0.3, z0, x1, z1 } } do
		slab("PoolGlow", q[1], q[2], q[3], q[4], PY + 0.75, 0.3, BLUE, M.Neon, GHOST)
	end
	for k = 0, 8 do -- two rows of jets, highest in the middle
		local high = 9 + 11 * math.sin(math.pi * (k + 0.5) / 9)
		for _, u in { -6, 6 } do
			local at = Vector3.new((x0 + x1) / 2 + u, PY + 0.95, z0 + 9 + k * (z1 - z0 - 18) / 8)
			cylinder("JetGlow", 2.6, 0.2, at, BLUE, M.Neon, GHOST)
			local nozzle = part("Jet", Vector3.new(0.6, 0.4, 0.6), CFrame.new(at + up * 0.3), STEEL, M.Metal, GHOST)
			local speed = math.sqrt(2 * 45 * high)
			local e = Instance.new("ParticleEmitter")
			e.Texture = "rbxasset://textures/particles/smoke_main.dds"
			e.Color = ColorSequence.new(rgb(214, 234, 248))
			e.LightEmission, e.LightInfluence, e.Rate = 0.25, 0.6, 28
			e.Speed, e.Lifetime = NumberRange.new(speed * 0.96, speed), NumberRange.new(2 * speed / 45 * 0.92)
			e.Acceleration, e.SpreadAngle = Vector3.new(0, -45, 0), Vector2.new(2.5, 2.5)
			e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.6), NumberSequenceKeypoint.new(0.5, 0.95), NumberSequenceKeypoint.new(1, 1.1) })
			e.Squash = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1.8), NumberSequenceKeypoint.new(0.5, 1.1), NumberSequenceKeypoint.new(1, 1.8) }) -- long drops, not puffs of smoke
			e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.05), NumberSequenceKeypoint.new(0.5, 0.3), NumberSequenceKeypoint.new(0.9, 0.55), NumberSequenceKeypoint.new(1, 1) })
			e.EmissionDirection = Enum.NormalId.Top
			e.Parent = nozzle
		end
	end
	for _, z in { z0 + 18, (z0 + z1) / 2, z1 - 18 } do
		light(part("PoolLight", Vector3.one * 0.4, CFrame.new((x0 + x1) / 2, PY + 5, z), WARM, M.SmoothPlastic, { Transparency = 1, CanCollide = false, CanQuery = false }), 40, 0.9)
	end
end

-- 4. Lawns, show parking, benches
local function treeAt(x, y, z)
	if place("Zelkova_Tree_V3", CFrame.new(x, y, z) * CFrame.Angles(0, x * 1.7 + z, 0), 0.6) then
		made.trees += 1
	end
end
for _, q in D.lawns do
	slab("LawnEdge", q[1], q[2], q[3], q[4], PY + 1, 1.2, EDGE, M.Marble)
	slab("Lawn", q[1] + 1.2, q[2] + 1.2, q[3] - 1.2, q[4] - 1.2, PY + 1.15, 0.4, rgb(74, 108, 60), M.Grass)
	slab("LawnGlow", q[1] - 0.15, q[2] - 0.15, q[3] + 0.15, q[4] + 0.15, PY + 0.25, 0.2, BLUE, M.Neon, GHOST)
end
for _, t in D.lawn_trees do
	treeAt(t[1], PY + 1.1, t[2])
end
for _, q in D.bays do -- x, z from, z to, side of the aisle
	slab("ShowFloor", q[1] - 12, q[2], q[1] + 12, q[3], PY + 0.05, 0.3, PALE2, M.Limestone, { CanCollide = false })
	for z = q[2], q[3], 12 do
		slab("BayLine", q[1] - 12, z - 0.2, q[1] + 12, z + 0.2, PY + 0.09, 0.1, WHITE, M.SmoothPlastic, GHOST)
	end
	local x = q[1] - q[4] * 11.6 -- light line at the back of the bays
	slab("BayGlow", x - 0.25, q[2], x + 0.25, q[3], PY + 0.12, 0.1, BLUE, M.Neon, GHOST)
	for _, z in { q[2] + 15, q[3] - 15 } do
		light(part("BayLight", Vector3.one * 0.4, CFrame.new(q[1], PY + 11, z), WARM, M.SmoothPlastic, { Transparency = 1, CanCollide = false, CanQuery = false }), 30, 0.8)
	end
end
for _, q in D.benches do
	local at = Vector3.new(q[1], PY, q[2])
	place("Street_Bench_Wood", CFrame.lookAt(at, at + Vector3.new(q[3], 0, 0)))
end

-- 5. Glass pavilions: cafes with counter and tables, metro entrances (for the look only, nothing below)
local WOOD, BRONZE = rgb(134, 92, 58), rgb(120, 92, 62)
local CLEAR = { Transparency = 0.7, CastShadow = false }
for _, q in D.cafes do
	local c = CFrame.new(q[1], PY, q[2]) -- 40 x 24, door in the south (+Z)
	part("CafeFloor", Vector3.new(42, 0.3, 26), c * CFrame.new(0, 0.1, 0), rgb(150, 118, 84), M.WoodPlanks)
	part("CafeRoof", Vector3.new(46, 1.1, 30), c * CFrame.new(0, 13.2, 0), EDGE, M.SmoothPlastic)
	part("CafeCeiling", Vector3.new(39, 0.3, 23), c * CFrame.new(0, 12.5, 0), WOOD, M.Wood, GHOST)
	part("CafeGlow", Vector3.new(46.2, 0.25, 30.2), c * CFrame.new(0, 12.7, 0), WARM, M.Neon, GHOST)
	for _, x in { -20, -10, 0, 10, 20 } do
		for _, z in { -12, 12 } do
			if x ~= 0 or z < 0 then -- none in the middle of the door
				part("CafePost", Vector3.new(0.6, 12.6, 0.6), c * CFrame.new(x, 6.4, z), STEEL, M.Metal)
			end
		end
	end
	part("CafeGlass", Vector3.new(40, 12.4, 0.3), c * CFrame.new(0, 6.4, -12), GLASS, M.Glass, CLEAR)
	for _, x in { -13, 13 } do -- the door between them stays open
		part("CafeGlass", Vector3.new(14, 12.4, 0.3), c * CFrame.new(x, 6.4, 12), GLASS, M.Glass, CLEAR)
	end
	for _, x in { -20, 20 } do
		part("CafeGlass", Vector3.new(0.3, 12.4, 24), c * CFrame.new(x, 6.4, 0), GLASS, M.Glass, CLEAR)
	end
	part("Counter", Vector3.new(20, 3.4, 2.6), c * CFrame.new(0, 1.9, -7), WOOD, M.Wood)
	part("CounterTop", Vector3.new(20.6, 0.3, 3.2), c * CFrame.new(0, 3.75, -7), EDGE, M.Marble)
	part("CounterGlow", Vector3.new(19, 0.2, 0.2), c * CFrame.new(0, 0.6, -5.6), WARM, M.Neon, GHOST)
	part("CakeCase", Vector3.new(5, 1.6, 2), c * CFrame.new(-6, 4.7, -7), WARM, M.Neon, GHOST)
	part("CoffeeMachine", Vector3.new(3, 2, 1.8), c * CFrame.new(5, 4.9, -7), SILVER, M.Metal)
	for _, x in { -14, -6, 6, 14 } do
		local t = c * CFrame.new(x, 0.25, if math.abs(x) > 10 then 3 else 1)
		cylinder("Table", 3.4, 0.25, (t * CFrame.new(0, 2.5, 0)).Position, EDGE, M.Marble)
		cylinder("TableLeg", 0.4, 2.5, t.Position, STEEL, M.Metal, GHOST)
		for _, u in { -2.8, 2.8 } do
			cylinder("Stool", 1.7, 1.7, (t * CFrame.new(u, 0, 0)).Position, BRONZE, M.Leather)
		end
		part("Pendant", Vector3.new(0.9, 0.9, 0.9), t * CFrame.new(0, 8.4, 0), WARM, M.Neon, { CanCollide = false, CanQuery = false, Shape = Enum.PartType.Ball })
		part("PendantRod", Vector3.new(0.12, 3.6, 0.12), t * CFrame.new(0, 10.5, 0), STEEL, M.Metal, GHOST)
	end
	light(part("CafeLight", Vector3.one * 0.4, c * CFrame.new(0, 10, 0), WARM, M.SmoothPlastic, { Transparency = 1, CanCollide = false, CanQuery = false }), 34, 1.3)
end
for _, q in D.metro do
	local c = CFrame.new(q[1], PY, q[2]) -- 18 x 38, open in the south (+Z)
	part("MetroRoof", Vector3.new(20, 0.9, 40), c * CFrame.new(0, 12, 0), EDGE, M.SmoothPlastic)
	part("MetroGlow", Vector3.new(20.2, 0.25, 40.2), c * CFrame.new(0, 11.5, 0), BLUE, M.Neon, GHOST)
	part("MetroCeiling", Vector3.new(19, 0.3, 39), c * CFrame.new(0, 11.3, 0), PALE2, M.SmoothPlastic, GHOST) -- only the edge glows
	for _, x in { -9, 9 } do
		part("MetroGlass", Vector3.new(0.3, 11.4, 38), c * CFrame.new(x, 5.8, 0), GLASS, M.Glass, CLEAR)
		part("MetroRim", Vector3.new(1, 1.2, 38), c * CFrame.new(x, 0.5, 0), EDGE, M.Marble)
		for _, z in { -19, -6.3, 6.3, 19 } do
			part("MetroPost", Vector3.new(0.6, 11.6, 0.6), c * CFrame.new(x, 5.8, z), STEEL, M.Metal)
		end
	end
	part("MetroGlass", Vector3.new(18, 11.4, 0.3), c * CFrame.new(0, 5.8, -19), GLASS, M.Glass, CLEAR)
	-- a real stairwell: 16 steps down to a landing with a closed shutter
	local deep, mid = HOLE.deep, (HOLE.z0 + HOLE.z1) / 2
	-- 4 wider than the walls: terrain cells are 4 studs, a tighter cut bulges through them. The square's stone covers the gap
	workspace.Terrain:FillBlock(c * CFrame.new(0, -deep / 2 - 1, mid), Vector3.new(HOLE.x * 2 + 10, deep + 4, HOLE.z1 - HOLE.z0 + 10), M.Air)
	for _, x in { -1, 1 } do
		part("MetroWall", Vector3.new(1, deep + 0.8, HOLE.z1 - HOLE.z0 + 1), c * CFrame.new(x * (HOLE.x + 0.5), -(deep + 0.8) / 2 - 0.05, mid), PALE2, M.Limestone)
		part("MetroRail", Vector3.new(0.3, 3.4, HOLE.z1 - HOLE.z0 - 3), c * CFrame.new(x * (HOLE.x + 0.4), 1.7, mid - 1.5), GLASS, M.Glass, { Transparency = 0.5 })
		part("MetroHandrail", Vector3.new(0.4, 0.3, HOLE.z1 - HOLE.z0 - 3), c * CFrame.new(x * (HOLE.x + 0.4), 3.5, mid - 1.5), STEEL, M.Metal)
		part("MetroLine", Vector3.new(0.15, 0.3, HOLE.z1 - HOLE.z0 - 5), c * CFrame.new(x * (HOLE.x - 0.05), -deep + 9, mid - 2), WARM, M.Neon, GHOST)
		cylinder("Bollard", 0.9, 3, (c * CFrame.new(x * 2.4, 0, HOLE.z1 + 3)).Position, STEEL, M.Metal) -- no cars
	end
	part("MetroRail", Vector3.new(HOLE.x * 2, 3.4, 0.3), c * CFrame.new(0, 1.7, HOLE.z0 - 0.3), GLASS, M.Glass, { Transparency = 0.5 })
	part("MetroWall", Vector3.new(HOLE.x * 2 + 2, deep + 0.8, 1), c * CFrame.new(0, -(deep + 0.8) / 2 - 0.05, HOLE.z0 - 0.5), PALE2, M.Limestone)
	part("MetroWall", Vector3.new(HOLE.x * 2 + 2, deep + 0.8, 1), c * CFrame.new(0, -(deep + 0.8) / 2 - 0.05, HOLE.z1 + 0.5), PALE2, M.Limestone)
	part("MetroFloor", Vector3.new(HOLE.x * 2, 1, HOLE.z1 - HOLE.z0), c * CFrame.new(0, -deep - 0.5, mid), PALE2, M.Limestone)
	for i = 1, 15 do
		local y = -deep * i / 16
		part("Stair", Vector3.new(HOLE.x * 2, deep + y + 0.01, 1.35), c * CFrame.new(0, (y - deep) / 2, HOLE.z1 - (i - 0.5) * 1.35), if i % 2 == 0 then PALE else PALE2, M.Limestone)
	end
	part("Shutter", Vector3.new(10, 8.6, 0.3), c * CFrame.new(0, -deep + 4.3, HOLE.z0 + 0.2), STEEL, M.DiamondPlate)
	part("ShutterLine", Vector3.new(10.6, 0.3, 0.4), c * CFrame.new(0, -deep + 8.9, HOLE.z0 + 0.3), BLUE, M.Neon, GHOST)
	light(part("StairLight", Vector3.one * 0.4, c * CFrame.new(0, -3.5, HOLE.z0 + 7), WARM, M.SmoothPlastic, { Transparency = 1, CanCollide = false, CanQuery = false }), 26, 1.2)
	light(part("MetroLight", Vector3.one * 0.4, c * CFrame.new(0, 9.5, 0), WARM, M.SmoothPlastic, { Transparency = 1, CanCollide = false, CanQuery = false }), 30, 1.1)
end

-- 6. Closed glass footbridge over the avenue, from tower to tower
do
	local q = D.bridge
	local y, len, mid = PY + q.up, q.x1 - q.x0, (q.x0 + q.x1) / 2
	part("BridgeFloor", Vector3.new(len, 1.4, 12), CFrame.new(mid, y - 0.7, q.z), EDGE, M.SmoothPlastic)
	part("BridgeRoof", Vector3.new(len, 0.9, 13), CFrame.new(mid, y + 11.4, q.z), EDGE, M.SmoothPlastic)
	part("BridgeCeiling", Vector3.new(len, 0.2, 1.2), CFrame.new(mid, y + 10.8, q.z), WARM, M.Neon, GHOST)
	for _, s in { -1, 1 } do
		part("BridgeGlass", Vector3.new(len, 11, 0.3), CFrame.new(mid, y + 5.5, q.z + s * 6), GLASS, M.Glass, { Transparency = 0.6 })
		part("BridgeGlow", Vector3.new(len, 0.25, 0.5), CFrame.new(mid, y - 1.5, q.z + s * 5.2), BLUE, M.Neon, GHOST)
		for i = 0, 8 do
			part("BridgePost", Vector3.new(0.6, 11, 0.6), CFrame.new(q.x0 + 0.5 + (len - 1) * i / 8, y + 5.5, q.z + s * 6), STEEL, M.Metal, GHOST)
		end
	end
	for _, x in q.posts do
		local g = base(x, q.z)
		local hit = workspace:Raycast(Vector3.new(x, y - 4, q.z), up * -40, solid)
		if hit and hit.Instance:GetAttribute("Drive") then
			table.insert(blocked, ("bridge post at (%d, %d): on the road, left out"):format(x, q.z))
		else
			cylinder("BridgeColumn", 3.6, y - 1.4 - g, Vector3.new(x, g, q.z), EDGE, M.SmoothPlastic)
		end
	end
end

-- 7. Trees in pale planters, lamps on the avenues
for _, t in D.planters do
	local at = Vector3.new(t[1], base(t[1], t[2]), t[2])
	if not taken("tree", CFrame.new(at), Vector3.new(9, 3, 9)) then
		cylinder("Planter", 9, 2.2, at, EDGE, M.Marble)
		if onTerrace(t[1], t[2]) then -- hangs over the steps
			cylinder("PlanterFoot", 9, TY - PY, at - up * (TY - PY), EDGE, M.Marble)
		end
		cylinder("PlanterGlow", 9.5, 0.25, at, BLUE, M.Neon, GHOST)
		cylinder("Soil", 8, 0.2, at + up * 2.1, rgb(66, 92, 54), M.Grass, GHOST)
		treeAt(at.X, at.Y + 2, at.Z)
	end
end
for _, l in D.lamps do
	local at = Vector3.new(l[1], base(l[1], l[2]), l[2])
	local cf = CFrame.lookAt(at, at + Vector3.new(l[3], 0, l[4]))
	if not taken("lamp", cf, Vector3.new(1.4, 14, 1.4)) and place("Streetlight_Single", cf) then
		made.lamps += 1
	end
end
local gone = {}
for n, c in missing do
	table.insert(gone, n .. " x" .. c)
end
local msg = ("BuildMidtown: kerb cut: " .. (if #kerbs > 0 then table.concat(kerbs, "; ") else "none") .. "\n%d of %d towers, %d trees, %d lamps, %d parts; missing: %s\nsquare at %.2f, court at %.2f; aprons end above the street by: %s\nfloor more than 0.8 above the ground in front: %s\nblocked %d:\n%s"):format(
	made.buildings, #D.buildings, made.trees, made.lamps, made.parts, if #gone > 0 then table.concat(gone, ", ") else "nothing", PY, QY, table.concat(aprons, ", "),
	if #steps > 0 then table.concat(steps, "; ") else "none", #blocked, table.concat(blocked, "\n"))
print(msg)
return msg

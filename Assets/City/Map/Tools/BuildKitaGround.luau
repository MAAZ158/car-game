--!nocheck
-- Kita, step 1: the hill, streets, stairs, the tunnel, yards, ponds. Run in EDIT mode in CarGame_MapV2. Reads two texts in ServerStorage.MapV2Data:
-- KitaGround (Data/kita_ground.json) and KitaHeights (Data/kita_heights.txt). Everything lies on ONE height surface worked out beforehand
-- (Tools/kita/ground.py). The terrain itself is raised here with WriteVoxels, only inside the blocks: streets that exist, their pavements and the dealership plot
-- stay as they are, and the last 16 studs beside them blend from the measured ground. Ends at existing streets are measured, the last 60 studs follow.
-- A rerun replaces City.Kita.Ground; the untouched terrain is kept in ServerStorage.Kita_Terrain_before and pasted back first. BuildKita has to run again afterwards.
assert(game.PlaceId == 101347881120570, "BuildKitaGround: wrong place, only CarGame_MapV2 (101347881120570)")
local CS, HS, store = game:GetService("CollectionService"), game:GetService("HttpService"), game:GetService("ServerStorage")
local D = HS:JSONDecode(store:WaitForChild("MapV2Data"):WaitForChild("KitaGround").Value)
local kits = {}
for _, k in { "KitaKit", "MidKit", "MapKit", "CityKit", "KiriKit", "TekkoKit" } do
	table.insert(kits, store:FindFirstChild(k))
end
local TAG, M = "MapV2Kita", Enum.Material
local district = workspace.City:FindFirstChild("Kita")
if not district then
	district = Instance.new("Folder")
	district.Name = "Kita"
	CS:AddTag(district, TAG)
	district.Parent = workspace.City
end
local houses = district:FindFirstChild("Buildings") -- they would count as ground here, and the terrain under them is pasted back: run BuildKita afterwards
if houses then
	houses:Destroy()
end
local old = district:FindFirstChild("Ground")
if old then
	old:Destroy()
end
local root = Instance.new("Folder")
root.Name = "Ground"
root.Parent = district
local rgb = Color3.fromRGB
local CONCRETE, ASPHALT, LANE, EDGE, BANK, COBBLE = rgb(100, 94, 87), rgb(62, 62, 66), rgb(88, 83, 78), rgb(132, 127, 118), rgb(94, 114, 66), rgb(118, 110, 100)
local STONE, STEP, GRAVEL, PATH, WOOD, WATER, LINE = rgb(112, 107, 99), rgb(146, 138, 125), rgb(158, 148, 130), rgb(150, 132, 102), rgb(92, 58, 42), rgb(44, 84, 92), rgb(206, 204, 196)
local BRICK, WARM = rgb(120, 72, 56), rgb(255, 176, 96)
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

-- Untouched ground
local befores = store:FindFirstChild("Kita_Terrain_before")
if not befores then
	befores = Instance.new("Folder")
	befores.Name, befores.Parent = "Kita_Terrain_before", store
end
for i, b in D.regions do
	local lo, hi = Vector3int16.new(b[1] / 4, -4, b[2] / 4), Vector3int16.new(b[3] / 4 - 1, 27, b[4] / 4 - 1)
	local r = befores:FindFirstChild("Region" .. i)
	if r then
		workspace.Terrain:PasteRegion(r, lo, true)
	else
		r = workspace.Terrain:CopyRegion(Region3int16.new(lo, hi))
		r.Name, r.Parent = "Region" .. i, befores
	end
	task.wait()
end
task.wait(0.5) -- raycasts see changed terrain only some frames later
local kerbs = {}
local removed = store:FindFirstChild("Kita_Removed") or Instance.new("Folder")
removed.Name, removed.Parent = "Kita_Removed", store
local function air(cf, size)
	workspace.Terrain:FillBlock(cf, size, M.Air)
end
local NOROAD = { StreetKerb = true, KerbBevel = true, GuardRail = true }
local function isRoad(hit) -- own streets carry Drive, the city's roads only RoadId
	return hit ~= nil and not NOROAD[hit.Instance.Name] and (hit.Instance:GetAttribute("Drive") == true or hit.Instance:GetAttribute("RoadId") ~= nil)
end
local KERB = { StreetKerb = true, KerbBevel = true, GuardRail = true }
local function openKerb(mid, dir, side, w) -- cuts kerbs and rails out of a mouth; the originals go to Kita_Removed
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
		for d = 0, 16, 0.25 do -- a slanted mouth needs 11
			local q = from + dir * d + side * (u * w)
			local s = workspace:Raycast(Vector3.new(q.X, ground(q.X, q.Z) + 4, q.Z), up * -8, solid)
			if s and s.Instance:GetAttribute("RoadId") and s.Instance.Parent.Name ~= "JunctionProps" then
				far = math.max(far, d)
				break
			end
		end
	end
	return far
end


-- 1. Streets: points { x, z, height, slope to the right }, flags per piece (1 / 2 right / left edge free, 16 line, 32 / 64 low wall at the right / left edge)
local fixes, ends, inway = {}, {}, {} -- fixes = { x, z, difference } at the ends that join a street that exists
for _, s in D.streets do
	local P = s.p
	for k = 1, 2 do
		if s.e[k] == 1 then
			local i, j = if k == 1 then 1 else #P, if k == 1 then 2 else #P - 1
			local a, b = V3(P[i][1], P[i][3], P[i][2]), V3(P[j][1], P[i][3], P[j][2])
			local dir = (a - b).Unit
			local side = dir:Cross(up)
			openKerb(a, dir, side, s.w)
			local reach = toRoad(a, dir, side, s.w) + 0.8
			local q = a + dir * reach
			local fwd = if k == 1 then -dir else dir -- along the street's own direction
			local right = fwd:Cross(up) * (s.w * 0.4)
			local function top(p)
				local g = ground(p.X, p.Z)
				local hit = workspace:Raycast(V3(p.X, g + 6, p.Z), up * -8, solid)
				return if isRoad(hit) then hit.Position.Y else g
			end
			local l, r = top(q - right), top(q + right)
			local y = (l + r) / 2 + 0.08
			table.insert(fixes, { q.X, q.Z, y - P[i][3] })
			table.insert(ends, ("%s %.2f"):format(s.id, y - P[i][3]))
			P[i][1], P[i][2] = q.X, q.Z
			s["roll" .. k] = (r - l) / (s.w * 0.8)
		end
	end
end
local function fix(x, z)
	local d, best = 0, 0
	for _, f in fixes do
		local w = math.max(0, 1 - math.sqrt((x - f[1]) ^ 2 + (z - f[2]) ^ 2) / 60)
		if w > best then
			d, best = f[3] * w, w
		end
	end
	return d
end

-- Ends that are not at an old street: at the lookout the road runs on into the yard, flush with it; at another street of Kita the lane lies in the
-- surface of that street until its whole width has left it, and goes back to its own height over 60
local function near(m, x, z) -- street m at the piece nearest to x, z: distance from its middle, height of its surface there (goes on beyond the edge)
	local best, h = math.huge, 0
	for i = 2, #m.p do
		local a, b = m.p[i - 1], m.p[i]
		local dx, dz = b[1] - a[1], b[2] - a[2]
		local len = math.sqrt(dx * dx + dz * dz)
		local t = math.clamp(((x - a[1]) * dx + (z - a[2]) * dz) / (len * len), 0, 1)
		local ox, oz = x - a[1] - dx * t, z - a[2] - dz * t
		local d = math.sqrt(ox * ox + oz * oz)
		if d < best then
			local ya, yb = a[3] + fix(a[1], a[2]), b[3] + fix(b[1], b[2])
			best, h = d, ya + (yb - ya) * t + ((a[4] + b[4]) / 2) * ((oz * dx - ox * dz) / len)
		end
	end
	return best, h
end
local function flip(s) -- the same street from its other end
	local P, F = {}, {}
	for i = #s.p, 1, -1 do
		local q = s.p[i]
		table.insert(P, { q[1], q[2], q[3], -q[4] })
	end
	for i = #s.p - 1, 1, -1 do
		table.insert(F, s.f[i])
	end
	s.p, s.f = P, F
end
local function lift(P, from, delta, roll) -- moves the points after `from` by delta, less and less over 60
	local run = 0
	for i = from + 1, #P do
		run += math.sqrt((P[i][1] - P[i - 1][1]) ^ 2 + (P[i][2] - P[i - 1][2]) ^ 2)
		local t = math.max(0, 1 - run / 60)
		t = t * t * (3 - 2 * t) -- soft at both ends
		P[i][3] += delta * t
		P[i][4] = P[i][4] * (1 - t) + roll * t
	end
end
local joined = {}
local function start(s)
	local P = s.p
	local a, b = P[1], P[2]
	for _, y in D.yards do
		if y[6] == 3 and a[1] > y[1] - 3 and a[1] < y[3] + 3 and a[2] > y[2] - 3 and a[2] < y[4] + 3 then
			local d = V3(a[1] - b[1], 0, a[2] - b[2]).Unit * 14
			local top = y[5] - 0.04
			local delta = top - a[3] - fix(a[1], a[2])
			a[3], a[4] = a[3] + delta, 0
			lift(P, 1, delta, 0)
			table.insert(P, 1, { a[1] + d.X, a[2] + d.Z, top - fix(a[1] + d.X, a[2] + d.Z), 0 })
			table.insert(s.f, 1, 0)
			table.insert(joined, ("%s at the lookout %.2f"):format(s.id, delta))
			return
		end
	end
	local main, least
	for _, m in D.streets do
		if m ~= s and not m.t then
			local d = near(m, a[1], a[2])
			if d < m.w / 2 + 8 and (not least or d < least) then
				main, least = m, d
			end
		end
	end
	if not main then
		return
	end
	local back = V3(a[1] - b[1], 0, a[2] - b[2]).Unit
	for d = 8, 2, -2 do -- begin further inside the main street: no gap where they meet at a slant
		local qx, qz = a[1] + back.X * d, a[2] + back.Z * d
		if near(main, qx, qz) < main.w / 2 - 2 then
			table.insert(P, 1, { qx, qz, a[3], a[4] })
			table.insert(s.f, 1, 0)
			break
		end
	end
	local new, i, along, len, out = {}, 1, 0, 0, false
	local x, z, y, rx, rz
	repeat
		local p, q = P[i], P[i + 1]
		len = math.sqrt((q[1] - p[1]) ^ 2 + (q[2] - p[2]) ^ 2)
		local t = along / len
		x, z, y = p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t, p[3] + (q[3] - p[3]) * t
		rx, rz = -(q[2] - p[2]) / len, (q[1] - p[1]) / len
		local h = s.w / 2
		out = near(main, x + rx * h, z + rz * h) > main.w / 2 + 0.3 and near(main, x - rx * h, z - rz * h) > main.w / 2 + 0.3
		local _, m = near(main, x, z)
		local _, r = near(main, x + rx * 5, z + rz * 5)
		local _, l = near(main, x - rx * 5, z - rz * 5)
		table.insert(new, { x, z, m - 0.05 - fix(x, z), (r - l) / 10 })
		if out then
			break
		end
		along += 4
		while along >= len and i < #P - 1 do
			along -= len
			i += 1
			len = math.sqrt((P[i + 1][1] - P[i][1]) ^ 2 + (P[i + 1][2] - P[i][2]) ^ 2)
		end
	until #new > 14
	local last = #new
	local delta = new[last][3] - y
	local F = table.create(last - 1, 0)
	for j = i + 1, #P do
		if j > i + 1 or math.sqrt((P[j][1] - x) ^ 2 + (P[j][2] - z) ^ 2) > 1 then
			table.insert(new, P[j])
			table.insert(F, s.f[j - 1])
		end
	end
	lift(new, last, delta, new[last][4])
	s.p, s.f = new, F
	table.insert(joined, ("%s at %s %.2f"):format(s.id, main.id, delta))
end
for _, s in D.streets do -- a hump of more than 8 % between two pieces gets flatter
	for _ = 1, if s.t then 0 else 2 do
		for i = 2, #s.p - 1 do
			local a, q, b = s.p[i - 1], s.p[i], s.p[i + 1]
			local l1, l2 = math.sqrt((q[1] - a[1]) ^ 2 + (q[2] - a[2]) ^ 2), math.sqrt((q[1] - b[1]) ^ 2 + (q[2] - b[2]) ^ 2)
			local ya, y, yb = a[3] + fix(a[1], a[2]), q[3] + fix(q[1], q[2]), b[3] + fix(b[1], b[2])
			if math.abs((yb - y) / l2 - (y - ya) / l1) > 0.08 then
				local d = (ya + (yb - ya) * l1 / (l1 + l2) - y) / 2
				q[3] += d
				table.insert(joined, ("hump %s (%.0f, %.0f) %.2f"):format(s.id, q[1], q[2], d))
			end
		end
	end
end
for _, s in D.streets do
	if s.e[1] == 0 then
		start(s)
	end
	if s.e[2] == 0 then
		flip(s)
		start(s)
		flip(s)
	end
end
local function onStreet(x, z, margin) -- height of the street here, nil beside the streets
	for _, m in D.streets do
		if not m.t then
			local d, h = near(m, x, z)
			if d < m.w / 2 + margin then
				return h
			end
		end
	end
	return nil
end
local function free(a, b, margin) -- the parts of a wall from a to b that stand on no street
	local list, from = {}, nil
	local n = math.max(1, math.ceil((b - a).Magnitude / 0.5))
	for i = 0, n do
		local q = a:Lerp(b, i / n)
		if onStreet(q.X, q.Z, margin) then
			if from and i - 1 - from > 2 then
				table.insert(list, { a:Lerp(b, from / n), a:Lerp(b, (i - 1) / n) })
			end
			from = nil
		else
			from = from or i
		end
	end
	if from and n - from > (if from == 0 then 0 else 2) then
		table.insert(list, { a:Lerp(b, from / n), b })
	end
	return list
end

-- 2. The surface. Heights on a grid of 8 (two letters each), D.ok = runs of columns that may change
local text = store.MapV2Data:WaitForChild("KitaHeights").Value
local X0, Z0, GN, GM, LOW, SPAN = table.unpack(D.grid)
assert(#text == GN * GM * 2, ("KitaHeights: %d letters, expected %d"):format(#text, GN * GM * 2))
local code = {}
for i = 1, 64 do
	code[("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"):byte(i)] = i - 1
end
local function node(i, j)
	local k = (math.clamp(j, 0, GM - 1) * GN + math.clamp(i, 0, GN - 1)) * 2 + 1
	return LOW + (code[text:byte(k)] * 64 + code[text:byte(k + 1)]) / 4095 * SPAN
end
local function planned(x, z)
	local u, v = (x - X0) / 8, (z - Z0) / 8
	local i, j = math.floor(u), math.floor(v)
	local a, b = u - i, v - j
	return (node(i, j) * (1 - a) + node(i + 1, j) * a) * (1 - b) + (node(i, j + 1) * (1 - a) + node(i + 1, j + 1) * a) * b
end
local NC, NR = 276, #D.ok -- columns of 4
local inside, cap = {}, {} -- per column: distance to the edge in columns (4 = free), highest ground allowed
for r, runs in D.ok do
	for k = 1, #runs, 2 do
		for i = runs[k], runs[k + 1] do
			inside[(r - 1) * NC + i] = 4
		end
	end
end
for _, way in { { 0, NR - 1, 1, 0, NC - 1, 1 }, { NR - 1, 0, -1, NC - 1, 0, -1 } } do
	for j = way[1], way[2], way[3] do
		for i = way[4], way[5], way[6] do
			local k = j * NC + i
			if inside[k] then
				local side = if i - way[6] < 0 or i - way[6] >= NC then 0 else inside[k - way[6]] or 0
				inside[k] = math.min(inside[k], side + 1, (inside[k - way[3] * NC] or 0) + 1)
			end
		end
	end
end
local function columns(x0, z0, x1, z1, fn)
	for j = math.max(0, math.floor((z0 - Z0) / 4)), math.min(NR - 1, math.floor((z1 - Z0) / 4)) do
		for i = math.max(0, math.floor((x0 - X0) / 4)), math.min(NC - 1, math.floor((x1 - X0) / 4)) do
			fn(j * NC + i, X0 + i * 4 + 2, Z0 + j * 4 + 2)
		end
	end
end
local function under(a, b, half, drop, deep, fn) -- ground under a strip from a to b lies drop below it
	local dir = V3(b.X - a.X, 0, b.Z - a.Z)
	local len = dir.Magnitude
	dir /= len
	columns(math.min(a.X, b.X) - half - 4, math.min(a.Z, b.Z) - half - 4, math.max(a.X, b.X) + half + 4, math.max(a.Z, b.Z) + half + 4, function(k, x, z)
		local v = V3(x - a.X, 0, z - a.Z)
		local s = v:Dot(dir)
		local off = (v - dir * s).Magnitude
		if s > -2.5 and s < len + 2.5 and off < half + 3 then
			local y = a.Y + (b.Y - a.Y) * math.clamp(s / len, 0, 1)
			if fn then
				fn(k, y, off)
			else
				cap[k] = math.min(cap[k] or 999, y - (if off < half then drop else deep))
			end
		end
	end)
end
for _, s in D.streets do
	if not s.t then
		for i = 2, #s.p do
			local p, q = s.p[i - 1], s.p[i]
			under(V3(p[1], p[3] + fix(p[1], p[2]), p[2]), V3(q[1], q[3] + fix(q[1], q[2]), q[2]), s.w / 2, 1, 0.25)
		end
	end
end
for _, t in D.steps do
	local h = V3(t[5], 0, t[6]) * (t[4] / 2 + 1)
	local at = V3(t[1], t[3], t[2])
	under(at - h, at + h, t[7] / 2 + 1, 2.2, 0.8)
end
for _, y in D.yards do
	columns(y[1], y[2], y[3] - 0.1, y[4] - 0.1, function(k)
		cap[k] = math.min(cap[k] or 999, y[5] - 1)
	end)
end
local bore, dug = {}, {} -- covered part of the tunnel: { lowest air, highest air }; open part: height of the ground
for _, t in D.tunnel do
	local a, b = V3(t[1], t[3], t[2]), V3(t[4], t[6], t[5])
	under(a, b, 14.6, 0, 0, function(k, y)
		if t[7] == 1 then
			bore[k] = { y - 2.2, y + 20 }
		else
			dug[k] = math.min(dug[k] or 999, y - 2.2)
		end
	end)
end
for k in bore do -- a column at the mouth belongs to one of the two
	local x = X0 + k % NC * 4 + 2
	if x > D.gates[1][1] + 3 and x < D.gates[2][1] - 3 then
		dug[k] = nil
	else
		dug[k], bore[k] = math.min(dug[k] or 999, bore[k][1]), nil
	end
end
for k, y in dug do
	cap[k] = math.min(cap[k] or 999, y)
end
local deepest, highest, changed = 0, 0, 0
for _, r in D.regions do
	local x1, z1 = math.min(r[3], X0 + NC * 4), math.min(r[4], Z0 + NR * 4)
	if r[1] < x1 and r[2] < z1 then
		local region = Region3.new(V3(r[1], -16, r[2]), V3(x1, 112, z1))
		local mats, occ = workspace.Terrain:ReadVoxels(region, 4)
		for ix = 1, (x1 - r[1]) / 4 do
			for iz = 1, (z1 - r[2]) / 4 do
				local x, z = r[1] + ix * 4 - 2, r[2] + iz * 4 - 2
				local k = (z - 2 - Z0) / 4 * NC + (x - 2 - X0) / 4
				local w = inside[k]
				if not w and not (cap[k] or bore[k]) then
					continue
				end
				local old = -16
				for iy = 32, 1, -1 do
					local m = mats[ix][iy][iz]
					if m ~= M.Air and m ~= M.Water and occ[ix][iy][iz] > 0.02 then
						old = -16 + (iy - 1) * 4 + occ[ix][iy][iz] * 4
						break
					end
				end
				local want = if w then old + (planned(x, z) - old) * w / 4 else old
				local steepness = math.max(math.abs(planned(x + 6, z) - planned(x - 6, z)), math.abs(planned(x, z + 6) - planned(x, z - 6))) / 12
				if cap[k] then
					want = math.min(want, cap[k])
				end
				deepest, highest, changed = math.min(deepest, want - old), math.max(highest, want - old), changed + 1
				local top = if steepness > 0.75 then M.Slate else M.LeafyGrass
				local tube = bore[k]
				for iy = 1, 32 do
					local base = -16 + (iy - 1) * 4
					if base + 4 < math.min(old, want) - 8 and not (tube and base + 4 > tube[1]) then
						continue
					end
					local full = math.clamp((want - base) / 4, 0, 1)
					if tube and base + 4 > tube[1] and base + 2 < tube[2] then
						full = math.clamp((tube[1] - base) / 4, 0, 1)
					end
					if full <= 0.02 then
						mats[ix][iy][iz], occ[ix][iy][iz] = M.Air, 0
					else
						mats[ix][iy][iz], occ[ix][iy][iz] = (if base > want - 9 then top else M.Ground), full
					end
				end
			end
		end
		workspace.Terrain:WriteVoxels(region, 4, mats, occ)
		task.wait()
	end
end
task.wait(1)
local buried = {} -- things that stood in the blocks before: only reported
for _, r in D.regions do
	for _, p in workspace:GetPartBoundsInBox(CFrame.new((r[1] + r[3]) / 2, 40, (r[2] + r[4]) / 2), V3(r[3] - r[1], 90, r[4] - r[2]), others) do
		local q = p.Position
		local k = math.floor((q.Z - Z0) / 4) * NC + math.floor((q.X - X0) / 4)
		if inside[k] and q.X < X0 + NC * 4 and p.Transparency < 1 then
			local top = p
			while top.Parent and top.Parent ~= workspace and top.Parent.Parent ~= workspace and top.Parent.Parent ~= workspace:FindFirstChild("City") do
				top = top.Parent
			end
			local n = (if top.Parent then top.Parent.Name .. "." else "") .. top.Name
			buried[n] = (buried[n] or 0) + 1
		end
	end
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
			task.wait()
		end
	end
end
local function shoulder(edge, u, len) -- where the ground beside an edge is lower, a slope of 8 leads down to it
	local low, drive = math.huge, false
	for _, v in { -0.45, 0, 0.45 } do
		for _, out in { 1.5, 8 } do
			local q = edge * V3(u * out, 0, v * len)
			drive = drive or isRoad(workspace:Raycast(q + up * 4, up * -12, solid))
			low = math.min(low, ground(q.X, q.Z))
		end
	end
	local drop = edge.Y - low
	if drop > 1.2 and drop < 6 and not drive then
		local a, b = edge.Position - up * 0.05, (edge * CFrame.new(u * 8, 0, 0)).Position - up * (drop + 0.1)
		local cf = CFrame.lookAt((a + b) / 2, b)
		part("LaneShoulder", V3(len + 0.1, 1, (b - a).Magnitude), cf * CFrame.new(0, -0.5, 0), BANK, M.LeafyGrass)
	end
end
local steep = 0
for _, s in D.streets do
	local P, w = s.p, s.w
	local S, run = {}, 0
	for i, q in P do
		S[i] = { p = V3(q[1], q[3] + fix(q[1], q[2]), q[2]), roll = q[4] }
		if i > 1 then
			run += (S[i].p - S[i - 1].p).Magnitude
		end
		S[i].s = run
	end
	for _, q in S do -- at a mouth the lane tilts with the street it joins
		for k = 1, 2 do
			if s["roll" .. k] then
				local t = math.max(0, 1 - (if k == 1 then q.s else run - q.s) / 60)
				q.roll = q.roll * (1 - t) + s["roll" .. k] * t
			end
		end
	end
	local color, mat = if s.c == 0 then ASPHALT elseif s.c == 1 then LANE else COBBLE, if s.c == 3 then M.Cobblestone else M.Asphalt
	for i = 2, #S do
		local a, b = S[i - 1].p, S[i].p
		local len = (b - a).Magnitude
		steep = math.max(steep, math.abs(a.Y - b.Y) / len)
		local function turn(j)
			if not S[j - 1] or not S[j + 1] then
				return 0
			end
			local d1, d2 = (S[j].p - S[j - 1].p).Unit, (S[j + 1].p - S[j].p).Unit
			return math.acos(math.clamp(d1:Dot(d2), -1, 1))
		end
		local over = w * math.tan(math.max(turn(i - 1), turn(i)) / 2)
		local roll = math.atan((S[i - 1].roll + S[i].roll) / 2)
		local cf = CFrame.lookAt((a + b) / 2, b) * CFrame.Angles(0, 0, roll)
		local mid = (a.X + b.X) / 2
		local covered = s.t and mid > D.gates[1][1] - 8 and mid < D.gates[2][1] + 8
		clear(cf, if s.t then w + 4 else w, len, if covered then 6 else nil) -- tunnel road: into the walls, no earth through the bricks; the hill above stays
		for _, p in workspace:GetPartBoundsInBox(cf * CFrame.new(0, 4, 0), V3(w - 1, 5, len), others) do
			local lamp = p:FindFirstAncestor("Streetlight_Single")
			if lamp and not lamp:IsDescendantOf(removed) then
				table.insert(kerbs, ("%s (%.1f, %.1f)"):format(lamp.Name, p.Position.X, p.Position.Z))
				lamp.Parent = removed
			elseif not lamp and not isRoad({ Instance = p }) and p.Transparency < 1 then
				inway[p.Name .. " (" .. s.id .. ")"] = (inway[p.Name .. " (" .. s.id .. ")"] or 0) + 1
			end
		end
		local d = part("Street", V3(w, 2, len + 0.1 + over), cf * CFrame.new(0, -1, 0), color, mat)
		d:SetAttribute("Drive", true)
		d:SetAttribute("RoadId", s.id)
		local f = s.f[i - 1]
		for k, u in { 1, -1 } do
			if bit32.btest(f, k) then
				part("StreetEdge", V3(0.6, 0.1, len + 0.1), cf * CFrame.new(u * (w / 2 - 0.4), 0.03, 0), EDGE, M.Concrete, GHOST)
				if not s.t then
					shoulder(cf * CFrame.new(u * w / 2, 0, 0), u, len)
				end
			end
		end
		for k, u in { 1, -1 } do -- low stone wall where the ground falls away
			if bit32.btest(f, k * 32) then
				part("RoadWall", V3(1.4, 4.4, len + 0.1 + over * 0.5), cf * CFrame.new(u * (w / 2 + 0.7), 0.4, 0), STONE, M.Slate)
			end
		end
		if bit32.btest(f, 16) then
			if s.c == 0 and i % 2 == 0 then
				part("RoadLine", V3(0.4, 0.05, len * 0.6), cf * CFrame.new(0, 0.03, 0), LINE, M.SmoothPlastic, GHOST)
			end
		end
	end
	task.wait()
end
for _, p in root:GetChildren() do -- a slope beside one street must not lie on the next
	if p.Name == "LaneShoulder" then
		for _, u in { -0.45, -0.15, 0.15, 0.45 } do
			for _, v in { -0.45, 0, 0.45 } do
				local q = p.CFrame * V3(u * p.Size.X, 0.5, v * p.Size.Z)
				local h = p.Parent and onStreet(q.X, q.Z, -0.5)
				if h and q.Y > h then
					p:Destroy()
				end
			end
		end
	end
end

-- 4. Stairs
for _, t in D.steps do
	local at = V3(t[1], t[3], t[2])
	local cf = CFrame.lookAt(at, at + V3(t[5], 0, t[6]))
	clear(cf, t[7] + 1, t[4], 6)
	part("Step", V3(t[7], 2.4, t[4] + 0.5), cf * CFrame.new(0, -1.2, 0), STEP, M.Slate)
end
task.wait(1) -- the ground dug for the stairs
local mine = RaycastParams.new()
mine.FilterType, mine.FilterDescendantsInstances = Enum.RaycastFilterType.Include, { root, workspace.Terrain }
for _, t in D.steps do -- where one flight meets another the rise can be too high to walk: half a step more
	for _, u in { -1, 1 } do
		local dir = V3(t[5], 0, t[6]) * u
		local edge = V3(t[1], t[3], t[2]) + dir * (t[4] / 2)
		local q = edge + dir
		local hit = workspace:Raycast(q + up * 6, up * -9.5, mine)
		local rise = if hit and hit.Instance.Name == "Step" then hit.Position.Y - t[3] else 0
		if rise > 1.35 and rise < 3 then
			local at = edge - dir + up * (rise / 2 - 1.2)
			part("Step", V3(t[7], 2.4, 2), CFrame.lookAt(at, at + dir), STEP, M.Slate)
			table.insert(joined, ("half step (%.0f, %.0f)"):format(at.X, at.Z))
		elseif hit and hit.Instance == workspace.Terrain and t[3] - hit.Position.Y > 1.35 and t[3] - hit.Position.Y < 3 then -- the same down to the pavement
			local at = V3(q.X, (t[3] + hit.Position.Y) / 2 - 1.2, q.Z)
			part("Step", V3(t[7], 2.4, 2), CFrame.lookAt(at, at + dir), STEP, M.Slate)
			table.insert(joined, ("half step (%.0f, %.0f)"):format(at.X, at.Z))
		end
	end
end
for _, q in D.walls do
	for _, k in free(V3(q[1], q[3] + 1.5, q[2]), V3(q[4], q[6] + 1.5, q[5]), 0.8) do
		local a, b = k[1], k[2]
		part("StairWall", V3(1.2, 4.6, (b - a).Magnitude + 0.3), CFrame.lookAt((a + b) / 2, b) * CFrame.new(0, -2.3, 0), STONE, M.Slate)
	end
end
for _, q in D.bollards do
	cylinder("Bollard", 1.2, 3.2, V3(q[1], ground(q[1], q[2]) - 0.2, q[2]), STONE, M.Slate)
end

-- 5. Tunnel: box under the hill, open cuttings before it
for i, t in D.tunnel do
	local a, b = V3(t[1], t[3], t[2]), V3(t[4], t[6], t[5])
	local cf, len = CFrame.lookAt((a + b) / 2, b), (b - a).Magnitude
	if t[7] == 1 then
		for _, u in { -16, 16 } do
			part("TunnelWall", V3(4, 24, len + 0.1), cf * CFrame.new(u, 9.5, 0), BRICK, M.Brick)
			part("TunnelFoot", V3(0.5, 2.6, len + 0.1), cf * CFrame.new(u - math.sign(u) * 2.1, 1.2, 0), STONE, M.Slate, GHOST)
		end
		local first, last = D.tunnel[i - 1][7] ~= 1, D.tunnel[i + 1][7] ~= 1 -- there it goes on into the gate
		local more = if first or last then 4 else 0
		part("TunnelRoof", V3(36, 4.5, len + 0.1 + more), cf * CFrame.new(0, 19.75, if first then 2 elseif last then -2 else 0), BRICK, M.Brick) -- no earth through the ceiling
		for _, u in { -1, 1 } do -- slanted corners: it looks vaulted
			part("TunnelRoof", V3(8, 1, len + 0.1), cf * CFrame.new(u * 11.6, 16.8, 0) * CFrame.Angles(0, 0, math.rad(-45 * u)), BRICK, M.Brick)
		end
		if i % 2 == 0 then
			for _, u in { -13.6, 13.6 } do
				local l = part("TunnelLamp", V3(0.8, 1.6, 1.6), cf * CFrame.new(u, 9.5, 0), WARM, M.Neon, GHOST)
				light(l, 26, 0.8, nil, rgb(255, 190, 120))
			end
		end
	elseif t[7] == 0 then
		for k, u in { -1, 1 } do -- k 1: left of the way east = north
			local top = t[7 + k] + 1.6
			local low = math.min(a.Y, b.Y) - 2.5
			local m = cf * CFrame.new(u * 16, 0, 0)
			local flatcf = CFrame.lookAt(V3(m.X, (top + low) / 2, m.Z), V3(m.X, (top + low) / 2, m.Z) + V3(b.X - a.X, 0, b.Z - a.Z))
			part("CuttingWall", V3(4, top - low, len + 0.1), flatcf, BRICK, M.Brick)
			part("CuttingTop", V3(4.6, 0.8, len + 0.1), flatcf * CFrame.new(0, (top - low) / 2 + 0.4, 0), STONE, M.Slate)
		end
	end
end
for _, g in D.gates do
	local at = V3(g[1], g[3], g[2])
	place("Kita_TunnelGate", CFrame.lookAt(at, at + V3(g[4], 0, 0)))
end

-- 6. Yards { x0, z0, x1, z1, height, kind }: 1 stone, 2 gravel, 3 car park on the hill; rail, bays
local YARD = { { rgb(128, 121, 110), M.Pavement }, { GRAVEL, M.Pebble }, { rgb(74, 73, 76), M.Asphalt } }
for _, y in D.yards do
	local w, d = y[3] - y[1], y[4] - y[2]
	local cf = CFrame.new((y[1] + y[3]) / 2, y[5], (y[2] + y[4]) / 2)
	clear(cf, w, d)
	local p = part("Yard", V3(w, 5, d), cf * CFrame.new(0, -2.5, 0), YARD[y[6]][1], YARD[y[6]][2])
	if y[6] == 3 then
		p:SetAttribute("Drive", true)
	end
end
for _, q in D.rail do
	for _, k in free(V3(q[1], q[5], q[2]), V3(q[3], q[5], q[4]), 1) do -- open where the hill road comes in
		local a, b = k[1], k[2]
		local cf, len = CFrame.lookAt((a + b) / 2, b), (b - a).Magnitude
		part("LookoutWall", V3(1.6, 4.2, len + 0.8), cf * CFrame.new(0, 0.6, 0), STONE, M.Slate)
		part("LookoutRail", V3(0.5, 0.5, len), cf * CFrame.new(0, 4.2, 0), WOOD, M.Wood)
		for _, v in { -0.5, 0, 0.5 } do
			part("LookoutPost", V3(0.6, 1.6, 0.6), cf * CFrame.new(0, 3.3, v * (len - 0.6)), WOOD, M.Wood)
		end
	end
end
for _, q in D.bays do
	part("RoadLine", V3(0.5, 0.06, q[3] - q[2]), CFrame.new(q[1], D.yards[1][5] + 0.03, (q[2] + q[3]) / 2), LINE, M.SmoothPlastic, GHOST)
end

-- 7. Ponds, paths, benches
local rng = Random.new(5)
for _, pond in D.ponds do
	for i, s in pond.strips do -- deeper and wider than the bed: a cell that is only partly dug keeps ground above the water
		local z = s[3] + (if i == 1 then 2 elseif i == #pond.strips then -2 else 0)
		air(CFrame.new((s[1] + s[2]) / 2, pond.y + 1, z), V3(s[2] - s[1], 14, 8))
	end
	task.wait(0.5)
	for _, s in pond.strips do
		local cf, w = CFrame.new((s[1] + s[2]) / 2, pond.y, s[3]), s[2] - s[1]
		part("PondBed", V3(w + 3, 2, 4.05), cf * CFrame.new(0, -2.4, 0), rgb(84, 80, 66), M.Slate)
		part("PondWater", V3(w + 1.5, 0.2, 4.05), cf * CFrame.new(0, -0.1, 0), WATER, M.Glass, { CanCollide = false, CanQuery = false, Reflectance = 0.12 })
	end
	for _, s in pond.stones do
		local k = rng:NextNumber(90, 122)
		part("Stone", V3(s[3], s[3] * 0.6, s[3] * 0.8), CFrame.new(s[1], pond.y + 0.6, s[2]) * CFrame.Angles(rng:NextNumber(-0.3, 0.3), rng:NextNumber(0, 6), rng:NextNumber(-0.3, 0.3)), rgb(k, k - 3, k - 9), M.Slate)
	end
end
for _, P in D.paths do
	local Y = {}
	for i, p in P do
		Y[i] = math.max(ground(p[1], p[2]), ground(p[1] + 2.5, p[2]), ground(p[1], p[2] + 2.5), ground(p[1] - 2.5, p[2]), ground(p[1], p[2] - 2.5)) + 0.15
	end
	for _ = 1, 6 do
		for i = 2, #P - 1 do
			Y[i] = Y[i] * 0.5 + (Y[i - 1] + Y[i + 1]) * 0.25
		end
	end
	for i = 2, #P do
		local a, b = V3(P[i - 1][1], Y[i - 1], P[i - 1][2]), V3(P[i][1], Y[i], P[i][2])
		local cf, len = CFrame.lookAt((a + b) / 2, b), (b - a).Magnitude
		clear(cf, 7, len, 6)
		part("Path", V3(7, 1.4, len + 1.4), cf * CFrame.new(0, -0.7, 0), PATH, M.Concrete)
	end
end
for _, b in D.bench do
	local at = V3(b[1], land(b[1], b[2]), b[2])
	place("Street_Bench_Wood", CFrame.lookAt(at, at + V3(b[3], 0, b[4])))
end

-- 8. Light: old double lamps along the lanes, lantern posts on the walls of the stairs and in the alley
local lamps, posts = 0, 0
for _, l in D.lamps do
	local yard = l[1] > D.yards[1][1] - 1 and l[1] < D.yards[4][3] + 1 and l[2] > D.yards[1][2] - 1 and l[2] < D.yards[4][4] + 1
	local x, z = l[1], l[2]
	local r = 0
	while onStreet(x, z, if r == 0 then 1.5 else 5) and r < 30 do -- a lamp in a mouth moves to the nearest free place
		r += 1
		for k = 0, 15 do
			local px, pz = l[1] + math.cos(k * math.pi / 8) * r, l[2] + math.sin(k * math.pi / 8) * r
			if not onStreet(px, pz, 5) and (not yard or px > D.yards[1][1] + 2 and pz > D.yards[1][2] + 2) then
				x, z = px, pz
				break
			end
		end
	end
	if r > 0 then
		table.insert(joined, ("lamp (%.0f, %.0f) to (%.0f, %.0f)"):format(l[1], l[2], x, z))
	end
	if place("Kiri_Lamp_DoubleArm", CFrame.new(x, if yard then D.yards[1][5] else land(x, z) - 0.1, z) * CFrame.Angles(0, math.rad(l[3]), 0)) then
		lamps += 1
	end
end
for i, q in D.posts do
	local m = place("Kita_LanternPost", CFrame.new(q[1], q[3], q[2]) * CFrame.Angles(0, math.rad(q[4]), 0))
	if m then
		posts += 1
		local gap = q[3] - land(q[1], q[2])
		if gap > 0.4 and gap < 8 then -- half beside the slab: a stone foot down to the ground
			part("PostFoot", V3(2.4, gap + 0.5, 2.4), CFrame.new(q[1], q[3] - (gap + 0.5) / 2 - 0.02, q[2]) * CFrame.Angles(0, math.rad(q[4]), 0), STONE, M.Slate)
		end
		if i % 3 == 0 then -- not every one: phones
			local p = part("PostLight", V3(0.4, 0.4, 0.4), CFrame.new(q[1], q[3] + 7, q[2]), WARM, M.Neon, { CanCollide = false, CanQuery = false, Transparency = 1 }, m)
			light(p, 22, 0.8, nil, rgb(255, 186, 112))
		end
	end
end

local function join(t)
	local list = {}
	for k, n in t do
		table.insert(list, if type(k) == "number" then n else ("%s x%d"):format(k, n))
	end
	table.sort(list)
	return if #list > 0 then table.concat(list, "; ") else "none"
end
local msg = ("BuildKitaGround: %d streets, steepest %.1f %%, %d ground columns, lowered by %.1f at most, raised by %.1f; %d steps, %d tunnel pieces, %d lamps, %d lantern posts, %d plain parts; missing: %s\nends, measured minus planned height: %s\njoined, moved by: %s\nkerbs opened: %s\nin the way of the streets: %s\nstood in the blocks before (look at these, maybe they are under the hill now): %s"):format(
	#D.streets, steep * 100, changed, -deepest, highest, #D.steps, #D.tunnel, lamps, posts, made.parts, join(missing), join(ends), join(joined), join(kerbs), join(inway), join(buried))
print(msg)
return msg

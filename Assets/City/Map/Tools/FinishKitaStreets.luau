--!nocheck
-- Kita, step 3: pavements, road lines, crossings and lamps for the streets that were there before Kita (kita_1, kita_2, kita_3, kita_r1; pavement and lamps
-- also on Kita's side of the three big streets round it). Run in EDIT mode in CarGame_MapV2 after BuildKita. Reads ServerStorage.MapV2Data.KitaStreets
-- (Data/kita_streets.json as text; made by Tools/kita/streets.py). A rerun replaces City.Kita.Streets.
assert(game.PlaceId == 101347881120570, "FinishKitaStreets: wrong place, only CarGame_MapV2 (101347881120570)")
local CS, HS, store = game:GetService("CollectionService"), game:GetService("HttpService"), game:GetService("ServerStorage")
local D = HS:JSONDecode(store:WaitForChild("MapV2Data"):WaitForChild("KitaStreets").Value)
local kits = {}
for _, k in { "KitaKit", "MidKit", "MapKit", "CityKit", "KiriKit", "NishiKit" } do
	table.insert(kits, store:FindFirstChild(k))
end
local TAG, M = "MapV2Kita", Enum.Material
local district = assert(workspace.City:FindFirstChild("Kita"), "FinishKitaStreets: run BuildKitaGround first")
local base = assert(district:FindFirstChild("Ground"), "FinishKitaStreets: run BuildKitaGround first")
local old = district:FindFirstChild("Streets")
if old then
	old:Destroy()
end
local root = Instance.new("Folder")
root.Name = "Streets"
root.Parent = district
local rgb = Color3.fromRGB
local SLAB, KERB, LINE = rgb(134, 128, 118), rgb(158, 152, 142), rgb(214, 212, 204)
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


local city = RaycastParams.new() -- everything but terrain and Kita itself
city.FilterType, city.FilterDescendantsInstances = Enum.RaycastFilterType.Exclude, { workspace.Terrain, district }
local NOROAD = { StreetKerb = true, KerbBevel = true, GuardRail = true }
local lost, kerbs = 0, 0
local function road(x, z) -- height of the old street here
	local y = land(x, z) + 10
	for _ = 1, 5 do -- past what hangs above it
		local hit = workspace:Raycast(V3(x, y, z), up * -24, city)
		if not hit then
			return nil
		elseif NOROAD[hit.Instance.Name] then
			kerbs += 1
		elseif hit.Instance:GetAttribute("RoadId") ~= nil and hit.Normal.Y > 0.8 then
			return hit.Position.Y
		end
		y = hit.Position.Y - 0.05
	end
	return nil
end
local LIFT, WIDE = 0.35, 12 -- a low kerb: cars may touch it
local function beside(x, z, rx, rz) -- a corner of the pavement: as high as the asphalt at rx, rz
	local y = road(rx, rz) or road(rx * 2 - x, rz * 2 - z)
	for r = 2, 12, 2 do -- the nearest asphalt round it
		for a = 0, 330, 30 do
			y = y or road(rx + r * math.cos(math.rad(a)), rz + r * math.sin(math.rad(a)))
		end
	end
	if not y then
		lost += 1
		y = land(x, z)
	end
	return V3(x, y + LIFT, z)
end

local function key(a, b) -- Vector3 is compared by value as a table key, Vector2 is not
	return Vector3.new(a, 0, b)
end
local pieces = {} -- the pavement as flat pieces, corners in order
local cap = {} -- ground column of 4 (its middle) = highest ground allowed: just below the pavement, no ditch beside it
local function lower(corners) -- a flat convex piece, corners in order
	local x0, z0, x1, z1 = math.huge, math.huge, -math.huge, -math.huge
	for _, c in corners do
		x0, z0, x1, z1 = math.min(x0, c.X), math.min(z0, c.Z), math.max(x1, c.X), math.max(z1, c.Z)
	end
	local n = (corners[2] - corners[1]):Cross(corners[3] - corners[1])
	if math.abs(n.Y) < 0.01 then
		return
	end
	table.insert(pieces, { corners, n, x0, z0, x1, z1 })
	for x = math.floor((x0 - 2) / 4) * 4 + 2, x1 + 2, 4 do
		for z = math.floor((z0 - 2) / 4) * 4 + 2, z1 + 2, 4 do
			local within = true
			for i, c in corners do -- up to 1 outside counts
				local d = corners[i % #corners + 1] - c
				local side = (d.Z * (x - c.X) - d.X * (z - c.Z)) * math.sign(n.Y) / math.max(V3(d.X, 0, d.Z).Magnitude, 0.01)
				within = within and side > -1
			end
			if within then
				local y = corners[1].Y - (n.X * (x - corners[1].X) + n.Z * (z - corners[1].Z)) / n.Y - 0.7
				local k = key(x, z)
				cap[k] = math.min(cap[k] or 999, y)
			end
		end
	end
end

-- 1. Pavement: straight pieces { from, to along the edge, side }, the rest as triangles { x, z, x and z of the asphalt beside it } x 3
local corner = {} -- of the straight pieces: a triangle that starts there takes the same height
for i, q in D.slabs do
	local dir = V3(q[3] - q[1], 0, q[4] - q[2]).Unit
	local out = V3(-dir.Z, 0, dir.X) * q[5]
	local a = beside(q[1], q[2], q[1] - out.X * 2, q[2] - out.Z * 2)
	local b = beside(q[3], q[4], q[3] - out.X * 2, q[4] - out.Z * 2)
	local cf, len = CFrame.lookAt((a + b) / 2, b), (b - a).Magnitude
	for _, c in { a, b, b + out * WIDE, a + out * WIDE } do
		table.insert(corner, c)
	end
	lower({ a, b, b + out * WIDE, a + out * WIDE })
	part("Pavement", V3(WIDE, 2.4, len + 0.15), cf * CFrame.new(q[5] * WIDE / 2, -1.2, 0), SLAB, M.Pavement)
	part("PavementKerb", V3(0.9, 1.6, len + 0.15), cf * CFrame.new(q[5] * 0.45, -0.75, 0), KERB, M.Concrete)
	if i % 40 == 0 then
		task.wait()
	end
end
local function triangle(a, b, c) -- two wedges, top through the three corners
	if (b - c).Magnitude > (a - b).Magnitude and (b - c).Magnitude >= (a - c).Magnitude then
		a, b, c = b, c, a
	elseif (a - c).Magnitude > (a - b).Magnitude then
		a, b, c = a, c, b
	end
	local foot = a + (b - a) * ((c - a):Dot(b - a) / (b - a):Dot(b - a))
	for _, corner in { a, b } do
		if (corner - foot).Magnitude > 0.05 and (foot - c).Magnitude > 0.05 then
			local y, z = (corner - foot).Unit, (foot - c).Unit
			local x = y:Cross(z)
			local top = if x.Y > 0 then x else -x
			local w = Instance.new("WedgePart")
			w.Name, w.Anchored, w.CanTouch, w.CastShadow, w.Color, w.Material = "Pavement", true, false, false, SLAB, M.Pavement
			w.Size = V3(2, (corner - foot).Magnitude, (foot - c).Magnitude)
			w.CFrame = CFrame.fromMatrix((corner + c) / 2 - top * 1.01, x, y, z)
			w.TopSurface, w.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
			w.Parent = root
			made.parts += 1
		end
	end
end
local function meet(x, z, rx, rz)
	local v = beside(x, z, rx, rz)
	local best, near = nil, 0.8
	for _, c in corner do
		local d = V3(c.X - x, 0, c.Z - z).Magnitude
		if d < near then
			best, near = c, d
		end
	end
	return if best then V3(x, best.Y, z) else v
end
for i, t in D.tris do
	local a, b, c = meet(t[1], t[2], t[3], t[4]), meet(t[5], t[6], t[7], t[8]), meet(t[9], t[10], t[11], t[12])
	lower({ a, b, c })
	triangle(a, b, c)
	if i % 40 == 0 then
		task.wait()
	end
end

local lowered, filled = 0, 0
local function shape(columns, fill) -- column of 4 = height: takes the ground down to it, or fills it up to it; in tiles of 128
	local tiles = {}
	for k, y in columns do
		local t = key(math.floor(k.X / 128), math.floor(k.Z / 128))
		tiles[t] = tiles[t] or {}
		table.insert(tiles[t], { k.X, k.Z, y })
	end
	for t, list in tiles do
		local region = Region3.new(V3(t.X * 128, -16, t.Z * 128), V3(t.X * 128 + 128, 112, t.Z * 128 + 128))
		local mats, occ = workspace.Terrain:ReadVoxels(region, 4)
		local any = false
		for _, q in list do
			local ix, iz = (q[1] - 2 - t.X * 128) / 4 + 1, (q[2] - 2 - t.Z * 128) / 4 + 1
			local ground = M.Grass
			for iy = if fill then 1 else 32, if fill then 32 else 1, if fill then 1 else -1 do
				local full = math.clamp((q[3] + 16 - (iy - 1) * 4) / 4, 0, 1)
				local is = mats[ix][iy][iz]
				if fill then
					if is ~= M.Air and is ~= M.Water then
						ground = is
					end
					if full > 0.02 and (occ[ix][iy][iz] < full or is == M.Air or is == M.Water) then
						mats[ix][iy][iz], occ[ix][iy][iz] = ground, full
						any, filled = true, filled + 1
					end
				elseif full >= 1 then
					break
				elseif occ[ix][iy][iz] > full and is ~= M.Air then
					occ[ix][iy][iz] = full
					if full <= 0.02 then
						mats[ix][iy][iz], occ[ix][iy][iz] = M.Air, 0
					end
					any, lowered = true, lowered + 1
				end
			end
		end
		if any then
			workspace.Terrain:WriteVoxels(region, 4, mats, occ)
		end
		task.wait()
	end
	task.wait(0.3) -- raycasts see changed ground only some frames later
end
shape(cap)

local hollow = {} -- ditches beside the pavement: ground more than 0.9 below it, with nothing built there
for _, q in D.slabs do
	local a, b = V3(q[1], 0, q[2]), V3(q[3], 0, q[4])
	local dir = (b - a).Unit
	local out = V3(-dir.Z, 0, dir.X) * q[5]
	for t = 1, (b - a).Magnitude, 2 do
		for _, w in { WIDE + 1.5, WIDE + 4 } do
			local p = a + dir * t
			local y = road(p.X - out.X * 2, p.Z - out.Z * 2)
			local c = p + out * w
			local k = key(math.floor(c.X / 4) * 4 + 2, math.floor(c.Z / 4) * 4 + 2)
			if y and not cap[k] and land(k.X, k.Z) < y + LIFT - 0.9 and #workspace:GetPartBoundsInBox(CFrame.new(k.X, y - 1, k.Z), V3(4, 6, 4), others) == 0 then
				hollow[k] = math.min(hollow[k] or 999, y + LIFT - 0.6)
			end
		end
	end
end
shape(hollow, true)

local grass = 0
for pass = 1, 9 do -- the ground is smooth: where it still comes through, the columns round that point go down further
	local deeper = {}
	grass = 0
	for i, q in pieces do
		local corners, n = q[1], q[2]
		for x = math.ceil(q[3]), q[5], 1.5 do
			for z = math.ceil(q[4]), q[6], 1.5 do
				local within = true
				for j, c in corners do
					local d = corners[j % #corners + 1] - c
					within = within and (d.Z * (x - c.X) - d.X * (z - c.Z)) * n.Y >= 0
				end
				if within then
					local y = corners[1].Y - (n.X * (x - corners[1].X) + n.Z * (z - corners[1].Z)) / n.Y
					local high = land(x, z) - y + 0.1
					if high > 0 then
						grass += 1
						for _, u in { -2, 2 } do
							for _, v in { -2, 2 } do
								local k = key(math.floor((x + u) / 4) * 4 + 2, math.floor((z + v) / 4) * 4 + 2)
								deeper[k] = math.min(deeper[k] or 999, (cap[k] or y - 0.7) - math.max(high, 0.3))
							end
						end
					end
				end
			end
		end
		if i % 60 == 0 then
			task.wait()
		end
	end
	if grass == 0 or pass == 9 then
		break
	end
	for k, y in deeper do
		cap[k] = y
	end
	shape(deeper)
end

local strips = 0 -- slots too narrow for terrain between the pavement and what is built beside it (stone feet, yards): paved up to it
for i, q in D.slabs do
	local a, b = V3(q[1], 0, q[2]), V3(q[3], 0, q[4])
	local dir, long = (b - a).Unit, (b - a).Magnitude
	local out = V3(-dir.Z, 0, dir.X) * q[5]
	local ya, yb = beside(q[1], q[2], q[1] - out.X * 2, q[2] - out.Z * 2).Y, beside(q[3], q[4], q[3] - out.X * 2, q[4] - out.Z * 2).Y
	local function slot(t) -- its width at t, nil = none
		local y = ya + (yb - ya) * t / long
		for u = 0.5, 5, 0.5 do
			local p = a + dir * t + out * (WIDE + u)
			local hit = workspace:Raycast(V3(p.X, y + 5, p.Z), up * -6.5, solid)
			if hit and hit.Instance.CanCollide then
				return if u > 0.5 and land(p.X - out.X * u / 2, p.Z - out.Z * u / 2) < y - 0.8 then u else nil
			end
		end
		return nil
	end
	local from, wide
	for t = 0, long + 0.99, 1 do
		local w = if t <= long then slot(math.min(t, long)) else nil
		if w and not from then
			from, wide = t, w
		elseif w and math.abs(w - wide) <= 1 then
			wide = math.max(wide, w)
		end
		if from and (not w or math.abs(w - wide) > 1 or t + 1 > long) then
			local e = math.min(if w then t + 0.5 else t, long)
			local c, d = a + dir * from + out * (WIDE + wide / 2) + up * (ya + (yb - ya) * from / long - 0.03), a + dir * e + out * (WIDE + wide / 2) + up * (ya + (yb - ya) * e / long - 0.03)
			if e - from >= 1 then
				part("Pavement", V3(wide + 0.3, 1.6, (d - c).Magnitude + 1), CFrame.lookAt((c + d) / 2, d) * CFrame.new(0, -0.8, 0), SLAB, M.Pavement)
				strips += 1
			end
			from, wide = if w and t + 1 <= long then t else nil, w
		end
	end
	if i % 40 == 0 then
		task.wait()
	end
end

-- 2. Lines and zebra stripes { x, z, x, z, width }, lie on the asphalt; only seen
local lines = 0
for _, list in { D.lines, D.zebra } do
	for _, q in list do
		local ya, yb = road(q[1], q[2]), road(q[3], q[4])
		if ya and yb and math.abs(ya - yb) < 3 then
			local a, b = V3(q[1], ya + 0.03, q[2]), V3(q[3], yb + 0.03, q[4])
			part("RoadLine", V3(q[5], 0.06, (b - a).Magnitude), CFrame.lookAt((a + b) / 2, b), LINE, M.SmoothPlastic, GHOST)
			lines += 1
		end
	end
	task.wait()
end

-- 3. Lamps on the pavement { x, z, angle }, the same as in the lanes
local lamps, taken = 0, 0
for _, l in D.lamps do
	local cf = CFrame.new(l[1], 0, l[2]) * CFrame.Angles(0, math.rad(l[3]), 0)
	local q = cf * V3(0, 0, -5) -- on the asphalt
	local y = road(q.X, q.Z) or land(l[1], l[2])
	local busy
	for _, back in { 0, 1.5, 3, 4.5 } do -- behind a guard rail, if one stands there
		cf = CFrame.new(l[1], 0, l[2]) * CFrame.Angles(0, math.rad(l[3]), 0) * CFrame.new(0, 0, back)
		busy = false
		for _, p in workspace:GetPartBoundsInBox(cf + up * (y + 6), V3(2.4, 8, 2.4), others) do
			busy = busy or p.Transparency < 1
		end
		if not busy then
			break
		end
	end
	if busy then
		taken += 1
	elseif place("Kiri_Lamp_DoubleArm", cf + up * (y + LIFT - 0.05)) then
		lamps += 1
	end
end

local miss = {}
for n, k in missing do
	table.insert(miss, n .. " x" .. k)
end
local msg = ("FinishKitaStreets: %d plain parts, %d ground cells lowered, %d filled, %d strips up to the houses, ground still through the pavement at %d points, %d of %d lines, %d of %d lamps (%d places taken); old kerbs met %d times; corners without asphalt beside them: %d; missing: %s"):format(
	made.parts, lowered, filled, strips, grass, lines, #D.lines + #D.zebra, lamps, #D.lamps, taken, kerbs, lost, if #miss > 0 then table.concat(miss, ", ") else "none")
print(msg)
return msg

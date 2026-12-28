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
	if not y then
		lost += 1
		y = land(x, z)
	end
	return V3(x, y + LIFT, z)
end

local function key(a, b) -- Vector3 is compared by value as a table key, Vector2 is not
	return Vector3.new(a, 0, b)
end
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
for i, q in D.slabs do
	local dir = V3(q[3] - q[1], 0, q[4] - q[2]).Unit
	local out = V3(-dir.Z, 0, dir.X) * q[5]
	local a = beside(q[1], q[2], q[1] - out.X * 2, q[2] - out.Z * 2)
	local b = beside(q[3], q[4], q[3] - out.X * 2, q[4] - out.Z * 2)
	local cf, len = CFrame.lookAt((a + b) / 2, b), (b - a).Magnitude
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
for i, t in D.tris do
	local a, b, c = beside(t[1], t[2], t[3], t[4]), beside(t[5], t[6], t[7], t[8]), beside(t[9], t[10], t[11], t[12])
	lower({ a, b, c })
	triangle(a, b, c)
	if i % 40 == 0 then
		task.wait()
	end
end

local tiles, lowered = {}, 0 -- the ground, in tiles of 128
for k, y in cap do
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
		for iy = 32, 1, -1 do
			local full = math.clamp((q[3] + 16 - (iy - 1) * 4) / 4, 0, 1)
			if full >= 1 then
				break
			elseif occ[ix][iy][iz] > full and mats[ix][iy][iz] ~= M.Air then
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
	local busy = false
	for _, p in workspace:GetPartBoundsInBox(cf + up * (y + 6), V3(2.4, 8, 2.4), others) do
		busy = busy or p.Transparency < 1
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
local msg = ("FinishKitaStreets: %d plain parts, %d ground cells lowered, %d of %d lines, %d of %d lamps (%d places taken); old kerbs met %d times; corners without asphalt beside them: %d; missing: %s"):format(
	made.parts, lowered, lines, #D.lines + #D.zebra, lamps, #D.lamps, taken, kerbs, lost, if #miss > 0 then table.concat(miss, ", ") else "none")
print(msg)
return msg

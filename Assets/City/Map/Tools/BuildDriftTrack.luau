--!nocheck
-- Drift track between Kita and Nishi: one lap on ONE tilted plane (the ground there is a plane within half a stud), so there is no step anywhere; kerbs, gravel, tyre walls,
-- skid marks, start gantry, start area at the end of drift_access, second way to drift_lane, floodlights, grown trees on the land around.
-- Run in EDIT mode in CarGame_MapV2 after ImportDriftKit. Reads ServerStorage.MapV2Data.DriftTrack (Data/drift_track.json as text). A rerun replaces City.DriftTrack.
-- Ground before: ServerStorage.Drift_Terrain_before. Rails and the old turning pad at the end of drift_access: ServerStorage.Drift_Removed; a rerun puts them back first.
assert(game.PlaceId == 101347881120570, "BuildDriftTrack: wrong place, only CarGame_MapV2 (101347881120570)")
local GRAVEL = Enum.Material.Limestone -- not Pebble: that is no terrain material, Roblox silently makes Grass of it
local TURN = 0 -- set to 90 if the skid marks run across the track instead of along it
local CS, HS, store = game:GetService("CollectionService"), game:GetService("HttpService"), game:GetService("ServerStorage")
local M, V3, terrain, city = Enum.Material, Vector3.new, workspace.Terrain, workspace.City
local D = HS:JSONDecode(store:WaitForChild("MapV2Data"):WaitForChild("DriftTrack").Value)
local rgb = Color3.fromRGB
local TAR, WHITE, RED, STEEL, CONCRETE = rgb(58, 58, 62), rgb(232, 230, 224), rgb(196, 44, 38), rgb(96, 98, 104), rgb(146, 144, 140)
local kits = {}
local forestKit = assert(store:FindFirstChild("ForestKit"), "BuildDriftTrack: no ForestKit")
local BEND, STRAIGHT = forestKit:GetAttribute("SkidBend"), forestKit:GetAttribute("SkidStraight")
assert(BEND and STRAIGHT, "BuildDriftTrack: run ImportDriftKit first")
for _, n in { "ForestKit", "NishiKit", "CityKit", "KiriKit", "KitaKit" } do
	table.insert(kits, store:FindFirstChild(n))
end

-- 0. As before the last run
local removed = store:FindFirstChild("Drift_Removed") or Instance.new("Folder")
removed.Name, removed.Parent = "Drift_Removed", store
for _, p in CS:GetTagged("DriftCut") do
	p:Destroy()
end
for _, p in removed:GetChildren() do
	local home = p:FindFirstChild("Home")
	local back = home and home.Value
	if home then
		home:Destroy()
	end
	if back then
		p.Parent = back
	end
end
local old = city:FindFirstChild("DriftTrack")
if old then
	old:Destroy()
end
local root = Instance.new("Folder")
root.Name, root.Parent = "DriftTrack", city
local function away(p)
	local home = Instance.new("ObjectValue")
	home.Name, home.Value = "Home", p.Parent
	home.Parent = p
	p.Parent = removed
end
local made, missing = {}, {}
local function sub(name)
	local f = Instance.new("Folder")
	f.Name, f.Parent = name, root
	return f
end
local function part(name, size, cf, color, mat, more, parent)
	local p = Instance.new("Part")
	p.Name, p.Anchored, p.CanTouch, p.Size, p.CFrame, p.Color, p.Material, p.CastShadow = name, true, false, size, cf, color, mat, false
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	for k, v in more or {} do
		p[k] = v
	end
	p.Parent = parent
	made[name] = (made[name] or 0) + 1
	return p
end
local function far(p, limit)
	p:SetAttribute("FarAt", limit)
	CS:AddTag(p, "FarHide")
end
local GHOST = { CanCollide = false, CanQuery = false }

local ground, roads = RaycastParams.new(), RaycastParams.new()
ground.FilterType, ground.FilterDescendantsInstances = Enum.RaycastFilterType.Include, { terrain }
do
	local list = {}
	for _, p in CS:GetTagged("MapV2Road") do -- by name of the road, without the old turning pad
		local id = p:GetAttribute("RoadId")
		if (id == "drift_access" or id == "drift_lane") and p.Name ~= "GuardRail" and p.Name ~= "WallRail" and p.Name ~= "TurnaroundPad" and p:IsDescendantOf(workspace) then
			table.insert(list, p)
		end
	end
	assert(#list > 0, "BuildDriftTrack: drift_access and drift_lane were not found")
	roads.FilterType, roads.FilterDescendantsInstances = Enum.RaycastFilterType.Include, list
end
local function land(x, z)
	local hit = workspace:Raycast(V3(x, 150, z), V3(0, -300, 0), ground)
	return hit and hit.Position.Y
end
local function road(x, z)
	local hit = workspace:Raycast(V3(x, 150, z), V3(0, -300, 0), roads)
	return hit and hit.Normal.Y > 0.9 and hit.Position.Y or nil
end

-- 1. The plane: its tilt from the data, its height so that it lies just over the end of drift_access
local A, S = D.plane, D.start
local lift = -math.huge
local function base(x, z)
	return A[1] * (x - A[4]) + A[2] * (z - A[5]) + A[3]
end
for x = S[1], S[3], 4 do
	for z = S[4] - 40, S[4], 4 do
		local y = road(x, z)
		if y then
			lift = math.max(lift, y - base(x, z))
		end
	end
end
assert(lift > -math.huge, "BuildDriftTrack: drift_access does not reach the start area")
assert(math.abs(lift) < 1.5, ("BuildDriftTrack: the end of drift_access lies %.1f off the planned height"):format(lift))
lift += 0.12
local N = V3(-A[1], 1, -A[2]).Unit
local function on(x, z, h) -- a point on the plane, h above it
	return V3(x, base(x, z) + lift + (h or 0), z)
end
local function frame(x, z, dx, dz, h) -- looks along dx, dz, lies in the plane
	local look = V3(dx, A[1] * dx + A[2] * dz, dz).Unit
	return CFrame.fromMatrix(on(x, z, h), look:Cross(N), N)
end

-- 2. Old turning pad and its rails; the opening in the rail of drift_lane
local pad, cuts = 0, 0
local LANE = D.lane -- { x, z at its edge, half width }
for _, p in CS:GetTagged("MapV2Road") do
	if p:IsDescendantOf(workspace) and p:GetAttribute("RoadId") == "drift_access" then
		local q = p.Position
		local near = (V3(q.X - D.access[1], 0, q.Z - D.access[2])).Magnitude
		if p.Name == "TurnaroundPad" and near < 90 or (p.Name == "GuardRail" or p.Name == "WallRail") and q.X > S[1] - 3 and q.X < S[3] + 3 and q.Z > S[2] - 3 and q.Z < S[4] + 26 then
			away(p)
			pad += 1
		end
	end
end
for _, p in CS:GetTagged("MapV2Road") do
	if (p.Name == "GuardRail" or p.Name == "WallRail") and p:IsDescendantOf(workspace) and (V3(p.Position.X - LANE[1], 0, p.Position.Z - LANE[2])).Magnitude < math.max(p.Size.X, p.Size.Z) / 2 + LANE[3] + 4 then
		local wide = p.Size.X > p.Size.Z
		local len = if wide then p.Size.X else p.Size.Z
		local function at(s)
			return p.CFrame * (if wide then CFrame.new(s, 0, 0) else CFrame.new(0, 0, s))
		end
		local runs, from = {}, nil
		for k = 0, math.ceil(len / 0.5) do
			local s = math.min(-len / 2 + k * 0.5, len / 2)
			local q = at(s).Position
			local out = math.abs(q.X - LANE[1]) > LANE[3] + 0.5 or math.abs(q.Z - LANE[2]) > 12
			if out and not from then
				from = s
			elseif not out and from then
				table.insert(runs, { from, s - 0.5 })
				from = nil
			end
		end
		if from then
			table.insert(runs, { from, len / 2 })
		end
		if #runs ~= 1 or runs[1][2] - runs[1][1] < len - 0.4 then
			for _, q in runs do
				if q[2] - q[1] > 0.5 then
					local c = p:Clone()
					c.Size = if wide then V3(q[2] - q[1], p.Size.Y, p.Size.Z) else V3(p.Size.X, p.Size.Y, q[2] - q[1])
					c.CFrame = at((q[1] + q[2]) / 2)
					CS:AddTag(c, "DriftCut")
					c.Parent = p.Parent
				end
			end
			away(p)
			cuts += 1
		end
	end
end

-- 3. The ground: just under the tar, level with the kerbs beside it, back to what was there over 30 studs. Only by voxel channels
local ROWS, n = D.rows, #D.rows -- { left x, z, right x, z, left side, right side }: 0 white line, 1 kerb, 2 open
local mid, bend = {}, {}
for i, r in ROWS do
	mid[i] = V3((r[1] + r[3]) / 2, 0, (r[2] + r[4]) / 2)
	bend[i] = r[5] == 1 or r[6] == 1
end
local function box(x, z, x0, z0, x1, z1) -- distance to a rectangle, negative inside
	local dx, dz = math.max(x0 - x, x - x1), math.max(z0 - z, z - z1)
	return if dx > 0 and dz > 0 then math.sqrt(dx * dx + dz * dz) else math.max(dx, dz)
end
local function off(x, z) -- distance to the edge of everything paved, negative inside; and whether a bend is near
	local q, best, k = V3(x, 0, z), math.huge, 1
	for i, a in mid do
		if math.abs(a.X - x) < 100 and math.abs(a.Z - z) < 100 then
			local b = mid[i % n + 1]
			local ab = b - a
			local d = (q - a - ab * math.clamp((q - a):Dot(ab) / ab:Dot(ab), 0, 1)).Magnitude
			if d < best then
				best, k = d, i
			end
		end
	end
	return math.min(best - D.wide / 2, box(x, z, S[1], S[2], S[3], S[4]), box(x, z, LANE[1] - LANE[3], LANE[2], LANE[1] + LANE[3], LANE[2] + 60)), bend[k]
end
local lo, hi = V3(S[1], 0, S[2]), V3(S[3], 0, S[4])
for _, q in mid do
	lo, hi = lo:Min(q), hi:Max(q)
end
local x0, z0 = math.floor((lo.X - 60) / 4) * 4, math.floor((lo.Z - 60) / 4) * 4
local nx, nz = math.ceil((hi.X + 60 - x0) / 4), math.ceil((hi.Z + 60 - z0) / 4)
local low = 0 -- the ground here lies between 25 and 34
local region = Region3.new(V3(x0, low, z0), V3(x0 + nx * 4, low + 64, z0 + nz * 4))
local before = store:FindFirstChild("Drift_Terrain_before")
if before then -- a rerun starts from the old ground, else the 30 studs beside the track creep a little each time
	local c = before:GetAttribute("Corner")
	terrain:PasteRegion(before, Vector3int16.new(c.X, c.Y, c.Z), true)
	task.wait(0.5)
else
	local keep = terrain:CopyRegion(Region3int16.new(Vector3int16.new(x0 / 4, low / 4, z0 / 4), Vector3int16.new(x0 / 4 + nx - 1, low / 4 + 15, z0 / 4 + nz - 1)))
	keep.Name = ("Drift_Terrain_before") -- its corner, in cells, is noted in the attribute
	keep:SetAttribute("Corner", V3(x0 / 4, low / 4, z0 / 4))
	keep.Parent = store
end
local cols = {}
for ix = 1, nx do
	for iz = 1, nz do
		local x, z = x0 + ix * 4 - 2, z0 + iz * 4 - 2
		local d, b = off(x, z)
		if d < 30 and not (d > -1 and road(x, z)) then
			local now = land(x, z)
			if now then
				local top = on(x, z).Y
				local want = if d < -3 then top - 1.3 elseif d < -0.5 then top - 0.6 elseif d < 1.5 then top - 0.35 else top - 0.12
				if d > 10 then
					local k = (d - 10) / 20
					k = k * k * (3 - 2 * k)
					want = want * (1 - k) + now * k
				end
				table.insert(cols, { ix, iz, x, z, want, want, d, b })
			end
		end
	end
	if ix % 12 == 0 then
		task.wait()
	end
end
local function gravel(x, z)
	for _, line in D.gravel do
		for i = 2, #line do
			local a, b = V3(line[i - 1][1], 0, line[i - 1][2]), V3(line[i][1], 0, line[i][2])
			if math.abs(a.X - x) < 16 and math.abs(a.Z - z) < 16 then
				local ab, q = b - a, V3(x, 0, z)
				if (q - a - ab * math.clamp((q - a):Dot(ab) / ab:Dot(ab), 0, 1)).Magnitude < 6.5 + 2.5 * math.noise(x / 13, z / 13, 2) then
					return true
				end
			end
		end
	end
	return false
end
for _, c in cols do -- what lies on top
	c[9] = if c[7] > -1 and gravel(c[3], c[4]) then GRAVEL elseif c[7] < 1 or c[8] and c[7] < 9 and math.noise(c[3] / 11, c[4] / 11, 8) > 0.12 + c[7] * 0.03 then M.Ground else nil
end
local function pokes(x, z) -- earth higher than the edge of the tar within 3 studs
	for dx = -3, 3, 1 do
		for dz = -3, 3, 1 do
			local y = land(x + dx, z + dz)
			if y and y > on(x + dx, z + dz, -0.05).Y and off(x + dx, z + dz) < 0.2 then
				return true
			end
		end
	end
	return false
end
local worst, spot
for pass = 1, 4 do
	local vox = terrain:ReadVoxelChannels(region, 4, { "SolidMaterial", "SolidOccupancy", "LiquidOccupancy" })
	local mats, occ, liquid = vox.SolidMaterial, vox.SolidOccupancy, vox.LiquidOccupancy
	for _, c in cols do
		for iy = 1, 16 do
			local o = math.clamp((c[6] - 2 - low - (iy - 1) * 4) / 4, 0, 1) -- measured: the surface lies 2 above the filled height
			local m = mats[c[1]][iy][c[2]]
			occ[c[1]][iy][c[2]] = o
			if o == 0 then
				m = M.Air
			elseif c[6] - 2 - (iy * 4 + low) < 4 then -- the two top cells
				m = c[9] or if m == M.Air or m == M.Grass and c[7] < 14 then M.LeafyGrass else m -- Grass grows blades through the tar
			elseif m == M.Air then
				m = M.Ground
			end
			mats[c[1]][iy][c[2]] = m
		end
	end
	terrain:WriteVoxelChannels(region, 4, { SolidMaterial = mats, SolidOccupancy = occ, LiquidOccupancy = liquid })
	task.wait(0.5) -- raycasts see changed ground only some frames later
	worst = 0
	for _, c in cols do
		local y = land(c[3], c[4])
		local e = if y then c[5] - y else 0
		if math.abs(e) > math.abs(worst) then
			worst, spot = e, V3(c[3], y, c[4])
		end
		if pass < 4 and math.abs(c[7]) < 6 and pokes(c[3], c[4]) then
			c[6] -= 0.25
		end
	end
end

-- 4. The tar: triangles that meet exactly, all in the plane
local track = sub("Track")
local THICK = 2
local function wedge(size, cf)
	local w = Instance.new("WedgePart")
	w.Name, w.Anchored, w.CanTouch, w.CastShadow, w.Color, w.Material = "TrackTar", true, false, false, TAR, M.Asphalt
	w.TopSurface, w.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	w.Size, w.CFrame = size, cf
	w:SetAttribute("Drive", true)
	w.Parent = track
	made.TrackTar = (made.TrackTar or 0) + 1
end
local function triangle(a, b, c) -- two wedges lying on their sides; the longest edge is b-c
	local ab, ac, bc = (b - a).Magnitude, (c - a).Magnitude, (c - b).Magnitude
	if ab >= ac and ab >= bc then
		a, c = c, a
	elseif ac >= bc and ac >= ab then
		a, b = b, a
	end
	local along = (c - b).Unit
	local foot = b + along * (a - b):Dot(along)
	local tall = (a - foot).Magnitude
	if tall < 0.05 then
		return
	end
	local rise = (a - foot).Unit
	local down = N * -THICK / 2
	for _, q in { { b, 1 }, { c, -1 } } do
		local len = (foot - q[1]).Magnitude
		if len > 0.05 then
			-- a wedge rises towards its own +Z: from the corner to the foot of the height
			local back = along * q[2]
			wedge(V3(THICK, tall, len), CFrame.fromMatrix((q[1] + a) / 2 + down, rise:Cross(back), rise, back))
		end
	end
end
for i, r in ROWS do
	local s = ROWS[i % n + 1]
	local a, b, c, d = on(r[1], r[2]), on(r[3], r[4]), on(s[1], s[2]), on(s[3], s[4])
	triangle(a, b, c)
	triangle(b, d, c)
end
local edges = sub("Edges")
local flip = 0
for side = 0, 1 do
	for i, r in ROWS do
		local s = ROWS[i % n + 1]
		local kind = r[5 + side]
		if kind ~= 2 and s[5 + side] ~= 2 then
			local a, b = V3(r[1 + 2 * side], 0, r[2 + 2 * side]), V3(s[1 + 2 * side], 0, s[2 + 2 * side])
			local dir = (b - a).Unit
			local out = V3(-dir.Z, 0, dir.X)
			if out:Dot(a - mid[i]) < 0 then
				out = -out
			end
			local len = (b - a).Magnitude
			local k = if kind == 1 then math.max(1, math.round(len / 6.5)) else 1
			for j = 1, k do
				local c = a:Lerp(b, (j - 0.5) / k) + out * (if kind == 1 then 1.25 else -0.9)
				if kind == 1 then
					flip = 1 - flip
					far(part("Kerb", V3(2.6, 1.2, len / k + 0.12), frame(c.X, c.Z, dir.X, dir.Z, 0.1 - 0.6), if flip == 1 then RED else WHITE, M.Concrete, nil, edges), 1100)
				else
					far(part("EdgeLine", V3(0.8, 0.1, len + 0.1), frame(c.X, c.Z, dir.X, dir.Z, 0.02 - 0.05), WHITE, M.SmoothPlastic, GHOST, edges), 700)
				end
			end
		end
	end
end
-- start area a hair lower, under the lap; strips lead from the plane to the two roads
part("StartTar", V3(S[3] - S[1], THICK, S[4] - S[2]), frame((S[1] + S[3]) / 2, (S[2] + S[4]) / 2, 0, -1, -0.04 - THICK / 2), TAR, M.Asphalt, nil, track):SetAttribute("Drive", true)
local gaps = {}
local function strips(name, x, half, from, dir, reach) -- from z towards dir, up to the road
	local k = 8
	for j = 1, k do
		local sx = x - half + (j - 0.5) * 2 * half / k
		local z, y = from, nil
		if reach then
			z = from + dir * reach
			y = road(sx, z)
		else
			while not y and math.abs(z - from) < 90 do
				z += dir * 0.5
				y = road(sx, z)
			end
			if y then
				z += dir * 1.5
				y = road(sx, z) or y
			end
		end
		if y then
			local a, b = on(sx, from, -0.03), V3(sx, y + 0.02, z)
			local p = part(name, V3(2 * half / k + 0.06, 1.2, (b - a).Magnitude), CFrame.lookAt((a + b) / 2, b) * CFrame.new(0, -0.6, 0), TAR, M.Asphalt, nil, track)
			p:SetAttribute("Drive", true)
		else
			table.insert(gaps, ("%s at x %d"):format(name, sx))
		end
	end
end
strips("WayIn", D.access[1] - 12, 21, S[4] - 1, 1, 26)
strips("SecondWay", LANE[1], LANE[3], LANE[2] + 56, -1, nil)

-- 5. Skid marks: a picture on see-through plates
for i, m in D.marks do
	local p = part("SkidMarks", V3(50, 0.05, 56), frame(m[1], m[2], m[3], m[4], 0.035 + i % 2 * 0.01 - 0.025) * CFrame.Angles(0, math.rad(TURN) + (if m[5] < 0 or m[5] == 0 and i % 4 < 2 then math.pi else 0), 0), WHITE, M.SmoothPlastic, { CanCollide = false, CanQuery = false, Transparency = 1 }, track)
	local d = Instance.new("Decal")
	d.Face, d.Texture, d.Parent = Enum.NormalId.Top, if m[5] == 0 then STRAIGHT else BEND, p
end

-- 6. Tyre walls, start line with gantry and lights, grid, parking
local things = sub("Things")
local function place(name, cf, limit, parent, size)
	local src
	for _, k in kits do
		src = src or k:FindFirstChild(name)
	end
	if not src then
		missing[name] = (missing[name] or 0) + 1
		return nil
	end
	local m = src:Clone()
	if size then
		m:ScaleTo(src:GetScale() * size)
	end
	m:PivotTo(cf)
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") then
			p.Anchored, p.CanTouch = true, false
			if p.Material == M.Neon and not CS:HasTag(p, "NeonSign") and not CS:HasTag(p, "StreetLight") then
				p:SetAttribute("NeonColor", p.Color)
				CS:AddTag(p, "NeonSign")
			end
			if limit then
				far(p, limit)
			end
		end
	end
	m.Parent = parent
	made[name] = (made[name] or 0) + 1
	return m
end
for _, w in D.walls do
	local cf = frame(w[1], w[2], w[3], w[4], -0.25)
	place("Race_TyreWall", cf, 800, things)
	part("WallCore", V3(9.4, 14, 1.8), cf * CFrame.new(0, 7, 0), CONCRETE, M.SmoothPlastic, { Transparency = 1, CanQuery = false }, things) -- a car at 90 rose 8.5 at the tyres alone
end
do
	local L = D.line
	local cf = frame(L[1], L[2], L[3], L[4], 0) -- looks the way the cars drive
	local half = D.wide / 2
	for i = 0, 11 do -- chequered line
		for j = 0, 1 do
			part("StartLine", V3(half / 6, 0.1, 3), cf * CFrame.new(-half + (i + 0.5) * half / 6, -0.02, 1.5 - j * 3), if (i + j) % 2 == 0 then WHITE else rgb(20, 20, 22), M.SmoothPlastic, GHOST, things)
		end
	end
	for i = 0, 5 do -- places on the grid
		local g = cf * CFrame.new(if i % 2 == 0 then -9 else 9, -0.02, 14 + i * 11)
		part("GridLine", V3(9, 0.1, 0.6), g, WHITE, M.SmoothPlastic, GHOST, things)
		for _, s in { -4.2, 4.2 } do
			part("GridLine", V3(0.6, 0.1, 4), g * CFrame.new(s, 0, 2), WHITE, M.SmoothPlastic, GHOST, things)
		end
	end
	local x = half + 5
	for _, s in { -1, 1 } do
		part("GantryFoot", V3(4, 2.4, 4), cf * CFrame.new(s * x, 0.6, 0), CONCRETE, M.Concrete, { CastShadow = true }, things)
		part("GantryPost", V3(1.6, 24, 1.6), cf * CFrame.new(s * x, 12, 0), STEEL, M.Metal, { CastShadow = true }, things)
		place("Nishi_StartLights", cf * CFrame.new(s * (half + 4.6), 0, 7) * CFrame.Angles(0, math.pi, 0), 900, things)
	end
	part("GantryBeam", V3(2 * x + 1.6, 1.4, 1.6), cf * CFrame.new(0, 24.4, 0), STEEL, M.Metal, { CastShadow = true }, things)
	part("GantryBeam", V3(2 * x, 0.8, 1.2), cf * CFrame.new(0, 18.4, 0), STEEL, M.Metal, nil, things)
	local sign = part("GantrySign", V3(40, 5, 0.8), cf * CFrame.new(0, 21.4, 0), rgb(18, 18, 22), M.SmoothPlastic, nil, things)
	for _, face in { Enum.NormalId.Front, Enum.NormalId.Back } do
		local g = Instance.new("SurfaceGui")
		g.Face, g.SizingMode, g.PixelsPerStud, g.LightInfluence = face, Enum.SurfaceGuiSizingMode.PixelsPerStud, 20, 1
		local t = Instance.new("TextLabel")
		t.Size, t.BackgroundTransparency, t.Text, t.TextScaled, t.Font, t.TextColor3 = UDim2.fromScale(1, 1), 1, "ドリフト  DRIFT TRACK", true, Enum.Font.GothamBlack, rgb(255, 120, 60)
		local still = Instance.new("Frame") -- LightingController darkens labels directly in the gui by day: this one could not be read
		still.Size, still.BackgroundTransparency, still.Parent = UDim2.fromScale(1, 1), 1, g
		t.Parent = still
		g.Parent = sign
	end
	sign:SetAttribute("TextColor", rgb(255, 120, 60))
	CS:AddTag(sign, "NeonSign")
	for _, h in { 18.9, 23.8 } do
		local p = part("GantryGlow", V3(40, 0.3, 1.1), cf * CFrame.new(0, h, 0), rgb(255, 70, 50), M.Neon, GHOST, things)
		p:SetAttribute("NeonColor", p.Color)
		CS:AddTag(p, "NeonSign")
	end
end
for i = 0, 8 do
	far(part("BayLine", V3(0.5, 0.1, 19), frame(S[1] + 26 + i * 12, S[2] + 12, 0, -1, -0.05), WHITE, M.SmoothPlastic, GHOST, things), 400)
end
local function barrier(x, z, dx, dz)
	local cf = frame(x, z, dx, dz, 0)
	part("Barrier", V3(1.2, 2.8, 9.4), cf * CFrame.new(0, 1.2, 0), CONCRETE, M.Concrete, { CastShadow = true }, things)
	part("Barrier", V3(2.2, 0.9, 9.4), cf * CFrame.new(0, 0.3, 0), CONCRETE, M.Concrete, nil, things)
	far(part("BarrierStripe", V3(1.24, 0.6, 9.4), cf * CFrame.new(0, 2.1, 0), RED, M.SmoothPlastic, GHOST, things), 600)
end
for x = S[1] + 20, S[3] - 5, 10 do
	barrier(x, S[2] - 0.8, 1, 0)
end
for z = S[2] + 6, S[4] - 6, 10 do
	if z < S[2] + 76 or z > S[2] + 106 then -- a gap towards the wood, for chases
		barrier(S[3] + 0.8, z, 0, 1)
	end
end

-- 7. Floodlights { x, z, looks towards the track } with a faint shaft of light (LightShafts.client.luau shows it at night)
local WARM = rgb(255, 214, 160)
for _, m in D.masts do
	local y = land(m[1], m[2]) or on(m[1], m[2]).Y
	local at = V3(m[1], y, m[2])
	local cf = CFrame.lookAt(at, at + V3(m[3], 0, m[4]))
	part("MastFoot", V3(4, 2.4, 4), cf * CFrame.new(0, 0.6, 0), CONCRETE, M.Concrete, { CastShadow = true }, things)
	part("Mast", V3(1.4, 52, 1.4), cf * CFrame.new(0, 26, 0), STEEL, M.Metal, nil, things)
	part("MastBar", V3(13, 1, 1), cf * CFrame.new(0, 52, 0), STEEL, M.Metal, GHOST, things)
	for _, u in { -4.6, 0, 4.6 } do
		local l = part("Floodlight", V3(3.6, 2.4, 1.4), cf * CFrame.new(u, 53, -0.8) * CFrame.Angles(math.rad(-50), 0, 0), WARM, M.Neon, GHOST, things)
		l:SetAttribute("NeonColor", WARM)
		CS:AddTag(l, "StreetLight")
		if u == 0 then
			local s = Instance.new("SpotLight")
			s.Face, s.Angle, s.Range, s.Brightness, s.Color, s.Shadows, s.Parent = Enum.NormalId.Front, 120, 110, 2, WARM, false, l
			local a, b = Instance.new("Attachment"), Instance.new("Attachment")
			a.Name, a.Parent, a.WorldPosition = "ShaftTop", l, cf * V3(0, 52.5, -1.8)
			b.Name, b.Parent, b.WorldPosition = "ShaftEnd", l, cf * V3(0, 6, -36)
			local w = Instance.new("Beam")
			w.Attachment0, w.Attachment1, w.Width0, w.Width1, w.FaceCamera, w.Segments, w.LightEmission, w.LightInfluence = a, b, 5, 40, true, 1, 1, 0
			w.Color, w.Transparency, w.Enabled = ColorSequence.new(WARM), NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.86), NumberSequenceKeypoint.new(1, 1) }), false
			w.Parent = l
			CS:AddTag(w, "LightShaft")
		end
	end
end

-- 8. Trees { x, z, kind, size, turn } and bushes, where nothing stands
local wood = sub("Trees")
local others = OverlapParams.new()
others.FilterType, others.FilterDescendantsInstances = Enum.RaycastFilterType.Exclude, { terrain, wood }
local KIND = { "Zelkova_Tree_V1_LOD", "Pine_Tree_V1_LOD", "Maple_Tree_V1_LOD", "Cedar_Tree_V2_LOD" }
local trees, taken = 0, 0
for i, t in D.trees do
	local y = land(t[1], t[2])
	if y and #workspace:GetPartBoundsInBox(CFrame.new(t[1], y + 5, t[2]), V3(5, 12, 5), others) == 0 then
		local m = place(KIND[t[3]], CFrame.new(t[1], y - 0.5 * t[4], t[2]) * CFrame.Angles(0, math.rad(t[5]), 0), if t[4] > 0.7 then 1100 else 550, wood, t[4])
		for _, p in if m then m:GetDescendants() else {} do
			if p:IsA("BasePart") then
				p.CastShadow = t[4] > 0.7 and p.Name ~= "Branches"
				p.CanCollide = p.CanCollide and t[4] > 0.5 -- a car drives over a sapling
			end
		end
		trees += 1
	else
		taken += 1
	end
	if i % 60 == 0 then
		task.wait()
	end
end
for _, b in D.bush do
	local y = land(b[1], b[2])
	if y and #workspace:GetPartBoundsInBox(CFrame.new(b[1], y + 3, b[2]), V3(3, 5, 3), others) == 0 then
		place("Bush_Round", CFrame.new(b[1], y - 0.25, b[2]) * CFrame.Angles(0, math.rad(b[3]), 0), 450, wood, b[4])
	end
end

-- 9. What else stands on the tar
local alien, seen = {}, {}
others.FilterDescendantsInstances = { terrain, root }
for i, r in ROWS do
	local s = ROWS[i % n + 1]
	local a = (mid[i] + mid[i % n + 1]) / 2
	local dir = (mid[i % n + 1] - mid[i])
	for _, p in workspace:GetPartBoundsInBox(frame(a.X, a.Z, dir.X, dir.Z, 7), V3(D.wide, 12, dir.Magnitude), others) do
		if not seen[p] then
			seen[p] = true
			table.insert(alien, ("%s (%d, %d)"):format(p:GetFullName(), p.Position.X, p.Position.Z))
		end
	end
end
local function list(t)
	local l = {}
	for k, v in t do
		table.insert(l, k .. " " .. v)
	end
	table.sort(l)
	return if #l > 0 then table.concat(l, ", ") else "none"
end
local msg = ("BuildDriftTrack: plane %.2f over the plan; ground at most %.1f off (at %d, %d); %d pieces of the old turning pad away, %d rails cut at drift_lane; %d trees, %d left out (something stands there)\nmade: %s\nmissing: %s\nnot reached: %s\nstands on the track: %s"):format(
	lift, worst, spot and spot.X or 0, spot and spot.Z or 0, pad, cuts, trees, taken, list(made), list(missing), if #gaps > 0 then table.concat(gaps, ", ") else "none", if #alien > 0 then table.concat(alien, "; ", 1, math.min(#alien, 20)) else "nothing")
print(msg)
return msg

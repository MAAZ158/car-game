--!nocheck
-- Tekko Yard, the industrial district in the south-west corner. Run in EDIT mode in CarGame_MapV2.
-- Reads ServerStorage.MapV2Data.Tekko (Data/tekko.json as text, in pieces Tekko1, Tekko2 ... if it is too long for one StringValue).
-- Models: ServerStorage.TekkoKit, trees MidKit, street lamps MapKit.
-- PARTS = what this run builds: 1 steelworks, steel yard and main street; 2 refinery, oil tanks, trucks; 3 scrapyard, power station, west and coast; 4 north,
-- gas works, drift pad, east. A run replaces only its own parts. The untouched ground of every part is kept in
-- ServerStorage.Tekko_Terrain_before and pasted back first, so a rerun starts from the same heights.
local PARTS = { 3, 4 }
assert(game.PlaceId == 101347881120570, "BuildTekko: wrong place, only CarGame_MapV2 (101347881120570)")
local CS, HS, store = game:GetService("CollectionService"), game:GetService("HttpService"), game:GetService("ServerStorage")
local mapData = store:WaitForChild("MapV2Data")
local text = ""
if mapData:FindFirstChild("Tekko") then
	text = mapData.Tekko.Value
else
	local i = 1
	while mapData:FindFirstChild("Tekko" .. i) do
		text ..= mapData["Tekko" .. i].Value
		i += 1
	end
end
local D = HS:JSONDecode(text)
local kits = { assert(store:FindFirstChild("TekkoKit"), "BuildTekko: no TekkoKit"), store:FindFirstChild("MidKit"), store:FindFirstChild("MapKit"), store:FindFirstChild("CityKit") }
local TAG, M = "MapV2Tekko", Enum.Material
local wanted = {}
for _, p in PARTS do
	wanted[p] = true
end
local district = workspace.City:FindFirstChild("Tekko")
if not district then
	district = Instance.new("Folder")
	district.Name = "Tekko"
	CS:AddTag(district, TAG)
	district.Parent = workspace.City
end
for p in wanted do
	local old = district:FindFirstChild("Part" .. p)
	if old then
		old:Destroy()
	end
end
local root = Instance.new("Folder") -- everything of this run; sorted into Part1, Part2 ... at the end
root.Name = "Building"
root.Parent = district
local rgb = Color3.fromRGB
local CONCRETE, DARK, EDGE, PALE2 = rgb(100, 94, 87), rgb(62, 62, 66), rgb(132, 127, 118), rgb(96, 90, 83)
local STEEL, YELLOW, BLACK, RED, WHITE, RUST = rgb(104, 108, 114), rgb(196, 152, 48), rgb(34, 34, 38), rgb(168, 52, 42), rgb(206, 203, 196), rgb(122, 78, 56)
local WARM, HOT, BEACON = rgb(200, 120, 70), rgb(255, 120, 40), rgb(255, 60, 45)
local made, missing, blocked = { buildings = 0, trees = 0, lamps = 0, parts = 0 }, {}, {}
local up = Vector3.yAxis

local terrain, solid, others = RaycastParams.new(), RaycastParams.new(), OverlapParams.new()
terrain.FilterType, terrain.FilterDescendantsInstances, terrain.IgnoreWater = Enum.RaycastFilterType.Include, { workspace.Terrain }, true
solid.FilterType, solid.FilterDescendantsInstances = Enum.RaycastFilterType.Exclude, { workspace.Terrain, root }
others.FilterType, others.FilterDescendantsInstances = Enum.RaycastFilterType.Exclude, { workspace.Terrain, root }
local FLOORS = {} -- big smooth floors of this district: everything on them stands on their height
local function ground(x, z) -- terrain, or a road or pavement slab up to 3 above it
	for _, f in FLOORS do
		if x >= f.x0 and x <= f.x1 and z >= f.z0 and z <= f.z1 then
			return f.a * x + f.b * z + f.c
		end
	end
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
local function taken(name, cf, size)
	local hit = workspace:GetPartBoundsInBox(cf * CFrame.new(0, size.Y / 2 + 1.5, 0), size * 0.96, others)
	if #hit > 0 then
		table.insert(blocked, ("%s at (%d, %d): %s"):format(name, cf.X, cf.Z, hit[1]:GetFullName()))
	end
	return #hit > 0
end


-- Untouched ground
local befores = store:FindFirstChild("Tekko_Terrain_before")
if not befores then
	befores = Instance.new("Folder")
	befores.Name, befores.Parent = "Tekko_Terrain_before", store
end
for p in wanted do
	for i, b in D.parts[tostring(p)] do
		local lo, hi = Vector3int16.new(b[1] / 4, -4, b[2] / 4), Vector3int16.new(b[3] / 4 - 1, 16, b[4] / 4 - 1)
		local name = ("Part%d_%d"):format(p, i)
		local r = befores:FindFirstChild(name)
		if r then
			workspace.Terrain:PasteRegion(r, lo, true)
		else
			r = workspace.Terrain:CopyRegion(Region3int16.new(lo, hi))
			r.Name, r.Parent = name, befores
		end
		task.wait()
	end
end
task.wait(0.5) -- raycasts see changed terrain only some frames later
local kerbs = {}
local removed = store:FindFirstChild("Tekko_Removed") or Instance.new("Folder")
removed.Name, removed.Parent = "Tekko_Removed", store
local function air(cf, size)
	workspace.Terrain:FillBlock(cf, size, M.Air)
end
local NOROAD = { StreetKerb = true, KerbBevel = true, GuardRail = true }
local function isRoad(hit) -- own streets carry Drive, the city's roads only RoadId
	return hit ~= nil and not NOROAD[hit.Instance.Name] and (hit.Instance:GetAttribute("Drive") == true or hit.Instance:GetAttribute("RoadId") ~= nil)
end
local function onRoad(name, cf, w, d) -- nothing may stand on a road cars drive on
	for u = -0.5, 0.5, 0.125 do
		for v = -0.5, 0.5, 0.125 do
			local hit = workspace:Raycast(cf * Vector3.new(u * w, 8, v * d), Vector3.new(0, -16, 0), solid)
			if isRoad(hit) then
				table.insert(blocked, ("%s at (%d, %d): on the road, left out"):format(name, cf.X, cf.Z))
				return true
			end
		end
	end
	return false
end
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
			local s = workspace:Raycast(Vector3.new(q.X, ground(q.X, q.Z) + 4, q.Z), up * -8, solid)
			if s and s.Instance:GetAttribute("RoadId") and s.Instance.Parent.Name ~= "JunctionProps" then
				far = math.max(far, d)
				break
			end
		end
	end
	return far
end


-- 1. Floors: worn concrete round the works, grass between them. Only the material changes, not the height
-- In the terrain Concrete is used nowhere else but in 3 cells beside the mountain road at (3714, -2400), so its colour is free: worn, oily, warm grey
workspace.Terrain:SetMaterialColor(M.Concrete, rgb(92, 86, 79))
local painted = 0
for _, job in { { D.yard, M.Concrete }, { D.grass, M.Grass } } do
	for p in wanted do
		for i, r in job[1][tostring(p)] do
			local region = Region3.new(Vector3.new(r[2], -12, r[1]), Vector3.new(r[3], 60, r[1] + 4))
			for _, from in { M.Grass, M.LeafyGrass, M.Pavement, M.Concrete, M.Ground, M.Sand } do
				if from ~= job[2] and not (from == M.Sand and job[2] == M.Grass) then
					workspace.Terrain:ReplaceMaterial(region, 4, from, job[2])
				end
			end
			painted += 1
			if i % 60 == 0 then
				task.wait()
			end
		end
	end
end

do -- no grass under the track: its blades would stand up through the rails
	local x0, x1, z = D.track[1] - 6, D.track[2] + 6, D.track[3]
	local a, b = if wanted[1] then x0 else -3724, if wanted[2] then x1 else -3724
	if a < b then
		local region = Region3.new(Vector3.new(a, -12, z - 8), Vector3.new(b, 60, z + 8)):ExpandToGrid(4)
		for _, from in { M.Grass, M.LeafyGrass } do
			workspace.Terrain:ReplaceMaterial(region, 4, from, M.Concrete)
		end
	end
end

-- 1a. The strips beside the old streets are pale Pavement and look like snow at night: worn concrete in the whole district, not at the dealerships
for _, rects in D.parts do
	for _, r in rects do
		for x = math.floor(r[1] / 64) * 64, r[3], 64 do
			for z = math.floor(r[2] / 64) * 64, r[4], 64 do
				local cx, cz = x + 32, z + 32
				if (math.abs(cx + 4192) > 180 or math.abs(cz - 3103) > 180) and (math.abs(cx + 2940) > 180 or math.abs(cz - 3250) > 180) then
					local a, b = Vector3.new(math.max(x, r[1]), -12, math.max(z, r[2])), Vector3.new(math.min(x + 64, r[3]), 60, math.min(z + 64, r[4]))
					if b.X - a.X >= 4 and b.Z - a.Z >= 4 then
						workspace.Terrain:ReplaceMaterial(Region3.new(a, b):ExpandToGrid(4), 4, M.Pavement, M.Concrete)
					end
				end
			end
		end
	end
end

-- 1b. Smooth floors: flat terrain only comes in steps of 2, which jolt. A yard made for chases gets one sloping slab with ramps all round
local floors = {}
for _, q in D.floors or {} do
	if wanted[q[1]] then
		local x0, z0, x1, z1 = q[3], q[4], q[5], q[6]
		local mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
		local n, sy, sx, sz, sxx, szz = 0, 0, 0, 0, 0, 0 -- plane through the ground (the grid is even, so x and z don't mix)
		for i = 0, 24 do
			for k = 0, 12 do
				local x, z = x0 + (x1 - x0) * i / 24, z0 + (z1 - z0) * k / 12
				local y = ground(x, z)
				n, sy = n + 1, sy + y
				sx, sxx = sx + (x - mx) * y, sxx + (x - mx) ^ 2
				sz, szz = sz + (z - mz) * y, szz + (z - mz) ^ 2
			end
		end
		local a, b = math.clamp(sx / sxx, -0.03, 0.03), math.clamp(sz / szz, -0.03, 0.03)
		local f = { x0 = x0, z0 = z0, x1 = x1, z1 = z1, a = a, b = b, c = sy / n + 0.2 - a * mx - b * mz }
		local function h(x, z)
			return f.a * x + f.b * z + f.c
		end
		local px, pz = Vector3.new(1, a, 0).Unit, Vector3.new(0, b, 1).Unit
		local ny = pz:Cross(px).Unit
		local cf = CFrame.fromMatrix(Vector3.new(mx, h(mx, mz), mz), px, ny, px:Cross(ny))
		-- the ground above it goes, 3.6 deeper than the floor's top (4 thick): with 1.6 the steps of 2 still came up to 1 through it
		for _, from in { M.Grass, M.LeafyGrass } do -- blades would stand up through the floor and the ramps
			workspace.Terrain:ReplaceMaterial(Region3.new(Vector3.new(x0 - 10, -12, z0 - 10), Vector3.new(x1 + 10, 60, z1 + 10)):ExpandToGrid(4), 4, from, M.Concrete)
		end
		air(cf * CFrame.new(0, 5 - 3.6, 0), Vector3.new(x1 - x0 - 3, 10, z1 - z0 - 3))
		task.wait(0.5)
		part("YardFloor", Vector3.new((x1 - x0) / px.X, 4, (z1 - z0) / pz.Z), cf * CFrame.new(0, -2, 0), rgb(92, 86, 79), M.Concrete):SetAttribute("Drive", true)
		local worst = 0
		local function ramp(p, q2, out, build) -- from the edge p..q2 down or up to the ground 14 further out; longer where that is more than 1.4 up or down
			local m = p:Lerp(q2, 0.5)
			local top = m + up * h(m.X, m.Z)
			local reach, low = 14, nil
			for _ = 1, 2 do
				local y = 0
				for _, t in { 0.1, 0.5, 0.9 } do
					local at = p:Lerp(q2, t) + out * (reach + 1)
					y += ground(at.X, at.Z) / 3
				end
				low = Vector3.new(m.X, y + 0.05, m.Z) + out * reach
				reach = math.clamp(math.abs(top.Y - y) * 10, 14, 24)
			end
			reach = ((low - top) * Vector3.new(1, 0, 1)).Magnitude
			local along = ((q2 + up * h(q2.X, q2.Z)) - (p + up * h(p.X, p.Z)))
			local cfr, len = CFrame.lookAt((top + low) / 2, low), (low - top).Magnitude
			local shows = false -- first round (build = false): only cut. The cut also pulls down the ground at the foot, so the ramps are laid on what is left
			for u = -0.45, 0.45, 0.15 do
				for v = -0.5, 0.35, 0.05 do
					local at = cfr * Vector3.new(u * along.Magnitude, 0, -v * len)
					local t = workspace:Raycast(at + up * 8, up * -16, terrain)
					shows = shows or (t ~= nil and t.Position.Y > at.Y - 0.02)
				end
			end
			if shows then -- ground over the ramp goes, 2 deep; not in the last 5, so that the ground it runs out on stays whole
				air(cfr * CFrame.new(0, 2, 2.5), Vector3.new(along.Magnitude, 8, len - 5))
			end
			if not build then
				return
			end
			worst = math.max(worst, math.abs(top.Y - low.Y) / reach * 100)
			local more = if low.Y < top.Y then 4 else 0 -- a ramp that goes down runs on into the ground, over any dip at its foot
			part("YardRamp", Vector3.new(along.Magnitude + 0.3, 3, len + 0.2 + more), cfr * CFrame.new(0, -1.5, -more / 2), PALE2, M.Concrete)
		end
		local nx, nz = math.round((x1 - x0) / 10), math.round((z1 - z0) / 10) -- 10 wide: the ground outside steps by 2
		for _, build in { false, true } do
			for i = 1, nx do
				local u, v = x0 + (x1 - x0) * (i - 1) / nx, x0 + (x1 - x0) * i / nx
				ramp(Vector3.new(u, 0, z0), Vector3.new(v, 0, z0), Vector3.new(0, 0, -1), build)
				ramp(Vector3.new(u, 0, z1), Vector3.new(v, 0, z1), Vector3.new(0, 0, 1), build)
			end
			for i = 1, nz do
				local u, v = z0 + (z1 - z0) * (i - 1) / nz, z0 + (z1 - z0) * i / nz
				ramp(Vector3.new(x0, 0, u), Vector3.new(x0, 0, v), Vector3.new(-1, 0, 0), build)
				ramp(Vector3.new(x1, 0, u), Vector3.new(x1, 0, v), Vector3.new(1, 0, 0), build)
			end
			task.wait(0.5)
		end
		table.insert(FLOORS, f)
		table.insert(floors, ("%s, slope %.1f %% by %.1f %%, steepest ramp %.0f %%"):format(q[2], a * 100, b * 100, worst))
	end
end
task.wait(0.5)

-- 2. Streets and the lane through the steelworks: asphalt that follows the ground, 10 % at most. fixed = { from, to, height }: level inside a hall
local lanes = {}
local mine = RaycastParams.new()
mine.FilterType, mine.FilterDescendantsInstances = Enum.RaycastFilterType.Include, { root }
local function street(name, P, w, fixed)
	local V = {}
	for i, p in P do
		V[i] = Vector3.new(p[1], 0, p[2])
	end
	local function mouth(i, j)
		local dir = (V[i] - V[j]).Unit
		local side = dir:Cross(up)
		openKerb(V[i] + up * ground(V[i].X, V[i].Z), dir, side, w)
		return V[i] + dir * (toRoad(V[i], dir, side, w) + 0.8)
	end
	V[1], V[#V] = mouth(1, 2), mouth(#V, #V - 1)
	-- a street may slope across the mouth: there the lane tilts with it (roll > 0: the right side is higher) and gets level again further in
	local function meet(i, j, forward)
		local p, side = V[i] + (V[i] - V[j]).Unit * 0.7, forward:Cross(up) * (w * 0.4)
		local function top(q) -- the street itself, also where it lies more than 3 above the terrain
			local g = ground(q.X, q.Z)
			local from = Vector3.new(q.X, g + 6, q.Z)
			local hit = workspace:Raycast(from, up * -8, mine) or workspace:Raycast(from, up * -8, solid) -- mine: a street of this run
			return if isRoad(hit) then hit.Position.Y else g
		end
		local a, b = top(p - side), top(p + side)
		return (a + b) / 2 + 0.08, math.atan((b - a) / (w * 0.8))
	end
	local y1, roll1 = meet(1, 2, (V[2] - V[1]).Unit)
	local y2, roll2 = meet(#V, #V - 1, (V[#V] - V[#V - 1]).Unit)
	local S, run = {}, 0
	for i = 1, #V - 1 do
		local d = V[i + 1] - V[i]
		local n = math.max(1, math.round(d.Magnitude / 8))
		for k = 0, if i == #V - 1 then n else n - 1 do
			table.insert(S, { p = V[i]:Lerp(V[i + 1], k / n), dir = d.Unit, s = run + d.Magnitude * k / n })
		end
		run += d.Magnitude
	end
	for i, q in S do
		q.y = -math.huge
		local side = q.dir:Cross(up)
		for _, u in { -0.47, -0.25, 0, 0.25, 0.47 } do
			q.y = math.max(q.y, ground(q.p.X + side.X * u * w, q.p.Z + side.Z * u * w) + 0.08)
		end
		q.fix = i == 1 or i == #S
		q.y = if i == 1 then y1 elseif i == #S then y2 else q.y
		local r1, r2 = 96, 96
		if fixed then -- level inside the hall
			r1, r2 = math.min(96, fixed[1] - 6 - S[1].p.X), math.min(96, S[#S].p.X - fixed[2] - 6)
		end
		q.roll = roll1 * math.max(0, 1 - q.s / r1) + roll2 * math.max(0, 1 - (run - q.s) / r2)
		if fixed and q.p.X > fixed[1] - 6 and q.p.X < fixed[2] + 6 then
			q.y, q.fix = fixed[3], true
		end
	end
	for _ = 1, 30 do -- no single dips; then never steeper than 10 % away from the fixed heights
		for i = 2, #S - 1 do
			if not S[i].fix then
				S[i].y = S[i].y * 0.5 + (S[i - 1].y + S[i + 1].y) * 0.25
			end
		end
	end
	for _ = 1, 3 do
		for i = 2, #S do
			if not S[i].fix then
				S[i].y = math.clamp(S[i].y, S[i - 1].y - 0.1 * (S[i].s - S[i - 1].s), S[i - 1].y + 0.1 * (S[i].s - S[i - 1].s))
			end
		end
		for i = #S - 1, 1, -1 do
			if not S[i].fix then
				S[i].y = math.clamp(S[i].y, S[i + 1].y - 0.1 * (S[i + 1].s - S[i].s), S[i + 1].y + 0.1 * (S[i + 1].s - S[i].s))
			end
		end
	end
	for _, deeper in { 0, 2 } do -- ground that would come up through the asphalt goes; a cell that is only just touched stays, so a second, deeper cut there
		for i = 2, #S do
			local a, b = S[i - 1].p + up * S[i - 1].y, S[i].p + up * S[i].y
			local roll = (S[i - 1].roll + S[i].roll) / 2
			local side, high = S[i].dir:Cross(up) + up * math.tan(roll), false
			for _, u in { -0.48, -0.24, 0, 0.24, 0.48 } do
				for k = 0, 4 do
					local q = a:Lerp(b, k / 4) + side * (u * w)
					local t = workspace:Raycast(q + up * 8, up * -10, terrain)
					high = high or (t ~= nil and t.Position.Y > q.Y - 0.05)
				end
			end
			if high then
				air(CFrame.lookAt((a + b) / 2, b) * CFrame.Angles(0, 0, roll) * CFrame.new(0, 2.5 - deeper / 2, 0), Vector3.new(w - 1, 9 + deeper, (b - a).Magnitude))
			end
		end
		task.wait(0.5)
	end
	local function shoulder(edge, u, len) -- where the ground beside the lane is lower, a stone slope of 8 leads down to it
		local low, drive = math.huge, false
		for _, v in { -0.5, 0, 0.5 } do
			for _, out in { 1.5, 8 } do
				local q = edge * Vector3.new(u * out, 0, v * len)
				local hit = workspace:Raycast(q + up * 4, up * -12, solid)
				drive = drive or isRoad(hit)
				low = math.min(low, ground(q.X, q.Z))
			end
		end
		local drop = edge.Y - low
		if drop > 0.8 and drop < 6 and not drive then
			local a, b = edge.Position - up * 0.05, (edge * CFrame.new(u * 8, 0, 0)).Position - up * (drop + 0.1)
			local cf = CFrame.lookAt((a + b) / 2, b)
			part("LaneShoulder", Vector3.new(len + 0.1, 1, (b - a).Magnitude), cf * CFrame.new(0, -0.5, 0), PALE2, M.Limestone)
		end
	end
	local steep = 0
	for i = 2, #S do
		local a, b = S[i - 1].p + up * S[i - 1].y, S[i].p + up * S[i].y
		steep = math.max(steep, math.abs(a.Y - b.Y) / (S[i].s - S[i - 1].s))
		local cf, len = CFrame.lookAt((a + b) / 2, b) * CFrame.Angles(0, 0, (S[i - 1].roll + S[i].roll) / 2), (b - a).Magnitude
		local turn = math.max(math.acos(math.clamp(S[i].dir:Dot(S[i - 1].dir), -1, 1)), if S[i + 1] then math.acos(math.clamp(S[i].dir:Dot(S[i + 1].dir), -1, 1)) else 0)
		local d = part("Street", Vector3.new(w, 2, len + 0.1 + w * math.tan(turn / 2)), cf * CFrame.new(0, -1, 0), DARK, M.Asphalt)
		d:SetAttribute("Drive", true)
		d:SetAttribute("RoadId", name)
		local inside = fixed and (a.X + b.X) / 2 > fixed[1] and (a.X + b.X) / 2 < fixed[2]
		if not inside then
			for _, u in { -1, 1 } do
				part("StreetEdge", Vector3.new(0.6, 0.1, len + 0.1), cf * CFrame.new(u * (w / 2 - 0.4), 0.03, 0), EDGE, M.Concrete, GHOST)
				shoulder(cf * CFrame.new(u * w / 2, 0, 0), u, len)
			end
			if i % 2 == 0 then
				part("RoadLine", Vector3.new(0.4, 0.05, len), cf * CFrame.new(0, 0.03, 0), rgb(214, 212, 204), M.SmoothPlastic, GHOST)
			end
		end
	end
	table.insert(lanes, ("%s %.1f %%, ends %.2f and %.2f above the street"):format(name, steep * 100, S[1].y - ground(S[1].p.X, S[1].p.Z), S[#S].y - ground(S[#S].p.X, S[#S].p.Z)))
end

-- 3. The works
local SIZE = { Hall = { 120, 260 }, Furnace = { 70, 70 }, Chimney = { 22, 22 }, Silos = { 72, 22 }, Tank = { 54, 54 }, Columns = { 80, 40 }, Sphere = { 42, 42 }, Cooling = { 104, 104 }, Turbine = { 190, 76 },
	Workshop = { 150, 52 }, ScrapCrane = { 105, 60 }, Crusher = { 34, 22 }, Diner = { 70, 30 }, Pylon = { 68, 24 }, YardCrane = { 186, 48 }, Water = { 34, 34 }, Fuel = { 84, 48 }, Drift = { 170, 134 } }
local ROUND = { Furnace = true, Chimney = true, Tank = true, Sphere = true, Cooling = true, Water = true }
local MODEL = { Hall = "Tekko_Hall", Furnace = "Tekko_Furnace", Chimney = "Tekko_Chimney", Silos = "Tekko_Silos", Tank = "Tekko_Tank", Columns = "Tekko_Columns", Sphere = "Tekko_Sphere", Cooling = "Tekko_CoolingTower",
	ScrapCrane = "Tekko_ScrapCrane", Crusher = "Tekko_Crusher", Diner = "Tekko_Diner", Pylon = "Tekko_Pylon" }
local rng = Random.new(7)
local function smoke(at, size, rate, life, rise, color, clear) -- few, big, soft clouds
	local p = part("Smoke", Vector3.new(4, 0.4, 4), CFrame.new(at), STEEL, M.Metal, { Transparency = 1, CanCollide = false, CanQuery = false })
	local e = Instance.new("ParticleEmitter")
	e.Texture = "rbxasset://textures/particles/smoke_main.dds"
	e.Color, e.LightEmission, e.LightInfluence = ColorSequence.new(color), 0.05, 0.9
	e.Rate, e.Lifetime, e.Speed = rate, NumberRange.new(life * 0.85, life), NumberRange.new(rise * 0.85, rise)
	e.Acceleration, e.SpreadAngle = Vector3.new(1.6, 0, 0.5), Vector2.new(6, 6) -- the wind blows from the west
	e.Rotation, e.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-8, 8)
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, size), NumberSequenceKeypoint.new(1, size * 3.4) })
	e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.08, clear), NumberSequenceKeypoint.new(0.6, (1 + clear) / 2), NumberSequenceKeypoint.new(1, 1) })
	e.EmissionDirection = Enum.NormalId.Top
	e.Parent = p
end
local function bulb(cf, size) -- a small warm lamp without its own light
	return part("Bulb", Vector3.one * (size or 1.2), cf, WARM, M.Neon, GHOST)
end
local function tiltAt(x, z, a, len) -- lies on the slope along local X
	local d = CFrame.Angles(0, math.rad(a), 0).RightVector
	local p, q = Vector3.new(x, 0, z) - d * len / 2, Vector3.new(x, 0, z) + d * len / 2
	p, q = p + up * ground(p.X, p.Z), q + up * ground(q.X, q.Z)
	return CFrame.lookAt((p + q) / 2, q) * CFrame.Angles(0, math.pi / 2, 0) -- local X along p -> q
end
local colours = { "", "_Red", "_Green" }
local count, hallY = {}, nil
local function pad(kind, x, z, a) -- the concrete foot; its top is the middle height of the ground. Returns the frame of the foot
	local s = SIZE[kind]
	local w, d = s[1], s[2]
	local flat = CFrame.new(x, 0, z) * CFrame.Angles(0, math.rad(a), 0)
	local list, low, high = {}, math.huge, -math.huge
	for u = -0.5, 0.5, 0.125 do
		for v = -0.5, 0.5, 0.125 do
			if not ROUND[kind] or u * u + v * v < 0.27 then
				local q = flat * Vector3.new(u * (w + 4), 0, v * (d + 4))
				local g = ground(q.X, q.Z)
				table.insert(list, g)
				low, high = math.min(low, g), math.max(high, g)
			end
		end
	end
	table.sort(list)
	local top = list[math.ceil(#list / 2)] + 0.15
	return flat + up * top, low, high
end
local function foot(kind, cf, low, high)
	local s = SIZE[kind]
	local h = cf.Y - low + 2
	if high > cf.Y - 0.05 then
		air(cf * CFrame.new(0, (high - cf.Y) / 2 + 1.5, 0), Vector3.new(s[1] - 2, high - cf.Y + 3, s[2] - 2))
	end
	if ROUND[kind] then
		cylinder("Foot", s[1] + (if kind == "Tank" then 1 else 5), h, -- slim under the oil tanks: cars weave between them
			 cf.Position - up * h, CONCRETE, M.Concrete)
	else
		part("Foot", Vector3.new(s[1] + 5, h, s[2] + 5), cf * CFrame.new(0, -h / 2, 0), CONCRETE, M.Concrete)
	end
end
local function yardCrane(cf)
	for _, x in { -90, 90 } do
		for _, z in { -21, 21 } do
			part("CraneLeg", Vector3.new(4, 44, 4), cf * CFrame.new(x, 22, z), YELLOW, M.Metal)
			part("CraneShoe", Vector3.new(7, 2, 7), cf * CFrame.new(x, 1, z), BLACK, M.Metal)
		end
		part("CraneBeam", Vector3.new(4, 5, 48), cf * CFrame.new(x, 46.5, 0), YELLOW, M.Metal)
	end
	for _, z in { -21, 21 } do
		part("CraneRail", Vector3.new(186, 4, 3), cf * CFrame.new(0, 47, z), YELLOW, M.Metal)
		for x = -80, 80, 40 do
			bulb(cf * CFrame.new(x, 44.4, z))
		end
	end
	part("Trolley", Vector3.new(10, 5, 46), cf * CFrame.new(24, 51.5, 0), rgb(176, 134, 42), M.Metal)
	part("CraneCabin", Vector3.new(8, 8, 8), cf * CFrame.new(24, 45, -14), STEEL, M.Metal)
	part("CraneCabinLight", Vector3.new(7, 4, 0.3), cf * CFrame.new(24, 45.5, -18.1), WARM, M.Neon, GHOST)
	for _, x in { -2, 2 } do
		part("Cable", Vector3.new(0.3, 27, 0.3), cf * CFrame.new(24 + x, 35.5, 0), BLACK, M.Metal, GHOST)
	end
	part("Hook", Vector3.new(9, 2, 4), cf * CFrame.new(24, 21, 0), YELLOW, M.Metal, GHOST)
end
local function coil(cf, r, len) -- a steel coil lying on its side
	local p = part("Coil", Vector3.new(len, r * 2, r * 2), cf, if rng:NextNumber() < 0.7 then rgb(98, 102, 110) else RUST, M.DiamondPlate)
	p.Shape = Enum.PartType.Cylinder
	local q = part("CoilHole", Vector3.new(len + 0.1, r * 0.8, r * 0.8), cf, BLACK, M.Metal, GHOST)
	q.Shape = Enum.PartType.Cylinder
end
local function drum(cf)
	local c = { rgb(52, 88, 132), rgb(150, 62, 48), rgb(176, 136, 52), rgb(92, 100, 96) }
	cylinder("Drum", 3.2, 4.4, cf.Position, c[rng:NextInteger(1, 4)], M.Metal)
end
local BUILD = {}
function BUILD.Coils(x, z, a)
	local cf = tiltAt(x, z, a, 50)
	for i = -2, 2 do
		for _, v in { -5.5, 5.5 } do
			coil(cf * CFrame.new(i * 10.6, 4.6, v) * CFrame.Angles(0, math.pi / 2, 0), 4.6, 8.6)
		end
	end
	for i = -1, 1 do
		coil(cf * CFrame.new(i * 10.6 + 5.3, 12.2, -5.5) * CFrame.Angles(0, math.pi / 2, 0), 4.6, 8.6)
	end
end
function BUILD.Coal(x, z)
	local y = ground(x, z)
	workspace.Terrain:FillBall(Vector3.new(x, y - 17, z), 30, M.Basalt)
	workspace.Terrain:FillBall(Vector3.new(x + 9, y - 11, z - 6), 20, M.Basalt)
end
function BUILD.Pallets(x, z, a)
	local cf = tiltAt(x, z, a, 24)
	for i = -1, 1 do
		for _, v in { -4.5, 4.5 } do
			if rng:NextNumber() < 0.75 then
				local h = rng:NextInteger(3, 7)
				part("Pallet", Vector3.new(7.6, 0.9, 7), cf * CFrame.new(i * 9, 0.45, v), rgb(134, 100, 64), M.Wood)
				local c = { rgb(150, 122, 86), rgb(112, 120, 128), rgb(158, 150, 130) }
				part("Load", Vector3.new(7, h, 6.4), cf * CFrame.new(i * 9, 0.9 + h / 2, v), c[rng:NextInteger(1, 3)], if rng:NextNumber() < 0.5 then M.Wood else M.Fabric)
			else
				for _, u in { -2, 2 } do
					drum(cf * CFrame.new(i * 9 + u, 0, v))
				end
			end
		end
	end
end
function BUILD.Tyres(x, z)
	local y = ground(x, z)
	for i = 0, rng:NextInteger(2, 5) do
		cylinder("Tyre", 7.6, 2, Vector3.new(x + rng:NextNumber(-0.5, 0.5), y + i * 2.05, z + rng:NextNumber(-0.5, 0.5)), rgb(28, 28, 31), M.Slate)
	end
end
function BUILD.Tree(x, z, a)
	if place("Zelkova_Tree_V3", CFrame.new(x, ground(x, z) - 0.3, z) * CFrame.Angles(0, math.rad(a) + x, 0), rng:NextNumber(0.6, 0.85)) then
		made.trees += 1
	end
end
function BUILD.Mast(x, z, a)
	local cf = CFrame.new(x, ground(x, z), z) * CFrame.Angles(0, math.rad(a), 0)
	cylinder("MastFoot", 4, 1.6, cf.Position, CONCRETE, M.Concrete)
	part("Mast", Vector3.new(1.4, 52, 1.4), cf * CFrame.new(0, 26, 0), STEEL, M.Metal)
	part("MastBar", Vector3.new(13, 1, 1), cf * CFrame.new(0, 52, 0), STEEL, M.Metal, GHOST)
	for _, u in { -4.6, 0, 4.6 } do
		local l = part("Floodlight", Vector3.new(3.6, 2.4, 1.4), cf * CFrame.new(u, 53, -0.8) * CFrame.Angles(math.rad(-50), 0, 0), WARM, M.Neon, GHOST)
		if u == 0 then
			local s = Instance.new("SpotLight")
			s.Face, s.Angle, s.Range, s.Brightness, s.Color, s.Shadows = Enum.NormalId.Front, 120, 60, 2, rgb(255, 214, 160), false
			s.Parent = l
		end
	end
end
local function lying(kind, names, len)
	BUILD[kind] = function(x, z, a)
		place(names[rng:NextInteger(1, #names)], tiltAt(x, z, a, len) * CFrame.new(0, -0.6, 0)) -- the narrow underbody goes into the floor, so that the lowest car lies on it
	end
end
lying("Stack", { "Tekko_CarStack_V1", "Tekko_CarStack_V2", "Tekko_CarStack_V2", "Tekko_CarStack_V3" }, 14)
function BUILD.Truck(x, z, a) -- stands on its axles: the front one at -15.7 along local X, the middle of the two at the back at 9.9
	local best, off = nil, math.huge
	for _, shift in { 0, -2, 2, -4, 4 } do -- up to 4 along its own length, to where all wheels stand best
		local flat = CFrame.new(x, 0, z) * CFrame.Angles(0, math.rad(a), 0) * CFrame.new(shift, 0, 0)
		local function axle(u)
			local l, r = flat * Vector3.new(u, 0, -3.5), flat * Vector3.new(u, 0, 3.5)
			return flat * Vector3.new(u, 0, 0) + up * (ground(l.X, l.Z) + ground(r.X, r.Z)) / 2
		end
		local p, q = axle(-15.7), axle(9.9)
		local cf = CFrame.lookAt(p, q) * CFrame.new(0, 0, -15.7) * CFrame.Angles(0, math.pi / 2, 0)
		local worst = 0
		for _, u in { -15.7, 7.8, 12 } do
			for _, v in { -3.5, 3.5 } do
				local w = cf * Vector3.new(u, 0, v)
				worst = math.max(worst, math.abs(w.Y - ground(w.X, w.Z)))
			end
		end
		if worst < off - 0.1 then
			best, off = cf, worst
		end
	end
	place("Tekko_Truck_V" .. rng:NextInteger(1, 3), best)
end
function BUILD.Cube(x, z, a)
	local cf = tiltAt(x, z, a, 24)
	for i = -1, 1 do
		for l = 0, rng:NextInteger(0, 2) do
			place("Tekko_CarStack_V4", cf * CFrame.new(i * 9.6, l * 6.8, rng:NextNumber(-1, 1)) * CFrame.Angles(0, rng:NextInteger(0, 3) * math.pi / 2, 0))
		end
	end
end
function BUILD.Big(kind, x, z, a)
	local cf, low, high = pad(kind, x, z, a)
	if kind == "Hall" then
		cf = cf.Rotation + Vector3.new(x, hallY, z)
	end
	local w, d = SIZE[kind][1], SIZE[kind][2]
	if kind ~= "Hall" then
		for _, q in workspace:GetPartBoundsInBox(cf * CFrame.new(0, 12, 0), Vector3.new(w, 20, d), others) do
			table.insert(blocked, ("%s at (%d, %d): %s"):format(kind, x, z, q:GetFullName()))
			break
		end
	end
	if kind == "YardCrane" then
		yardCrane(cf - up * 0.1)
	elseif kind == "Water" then
		foot(kind, cf, low, high)
		for i = 0, 3 do
			local t = math.pi / 4 + i * math.pi / 2
			local p, q = cf * Vector3.new(math.cos(t) * 13, 0, math.sin(t) * 13), cf * Vector3.new(math.cos(t) * 8, 80, math.sin(t) * 8)
			part("TowerLeg", Vector3.new(1.8, 1.8, (q - p).Magnitude), CFrame.lookAt((p + q) / 2, q), STEEL, M.Metal)
		end
		cylinder("WaterTank", 30, 24, cf.Position + up * 80, RUST, M.CorrodedMetal)
		cylinder("WaterRing", 34, 1, cf.Position + up * 80, STEEL, M.DiamondPlate)
		cylinder("WaterRoof", 20, 5, cf.Position + up * 104, rgb(104, 70, 52), M.CorrodedMetal)
		cylinder("WaterPipe", 3, 80, cf.Position, STEEL, M.Metal)
		for i = 0, 5 do
			bulb(cf * CFrame.new(math.cos(i * math.pi / 3) * 16.4, 83, math.sin(i * math.pi / 3) * 16.4))
		end
		part("TowerBeacon", Vector3.one * 2, cf * CFrame.new(0, 110, 0), BEACON, M.Neon, GHOST)
	elseif kind == "Fuel" then
		foot(kind, cf, low, high)
		for _, v in { -1, 1 } do -- the ground beside it is a step higher or lower: a ramp over the whole length
			local out = cf * Vector3.new(0, 0, v * (d / 2 + 6.5))
			local rise = ground(out.X, out.Z) - cf.Y
			if rise > 0.8 and rise < 4 then
				local a, b = cf * Vector3.new(0, 0, v * (d / 2 - 7.5)), out + up * (rise + 0.05)
				local r = CFrame.lookAt((a + b) / 2, b)
				part("FuelRamp", Vector3.new(w + 5, 1, (b - a).Magnitude), r * CFrame.new(0, -0.5, 0), CONCRETE, M.Concrete)
			end
		end
		part("FuelRoof", Vector3.new(80, 2.6, 44), cf * CFrame.new(0, 21.3, 0), rgb(112, 106, 98), M.Metal)
		part("FuelBand", Vector3.new(80.4, 0.7, 44.4), cf * CFrame.new(0, 21.3, 0), RED, M.Metal, GHOST)
		for _, u in { -26, 0, 26 } do
			light(part("FuelLight", Vector3.new(10, 0.3, 4), cf * CFrame.new(u, 19.9, 0), WARM, M.Neon, GHOST), 40, 1.3, 140)
		end
		for _, u in { -28, 28 } do
			for _, v in { -13, 13 } do
				part("FuelPost", Vector3.new(2, 20, 2), cf * CFrame.new(u, 10, v), STEEL, M.Metal)
			end
			part("PumpIsland", Vector3.new(7, 0.8, 20), cf * CFrame.new(u, 0.4, 0), EDGE, M.Concrete)
			for _, v in { -5, 5 } do
				part("Pump", Vector3.new(3, 6.4, 3.4), cf * CFrame.new(u, 4, v), RED, M.Metal)
				part("PumpScreen", Vector3.new(3.1, 1.6, 2.4), cf * CFrame.new(u, 5.6, v), WARM, M.Neon, GHOST)
			end
		end
	elseif kind == "Drift" then
		local at, onFloor = cf.Position, false
		for _, f in FLOORS do
			if at.X >= f.x0 and at.X <= f.x1 and at.Z >= f.z0 and at.Z <= f.z1 then -- lies flat on the sloping floor
				onFloor = true
				local px, pz = Vector3.new(1, f.a, 0).Unit, Vector3.new(0, f.b, 1).Unit
				local ny = pz:Cross(px).Unit
				cf = CFrame.fromMatrix(Vector3.new(at.X, ground(at.X, at.Z), at.Z), px, ny, px:Cross(ny))
			end
		end
		if not onFloor then
			foot(kind, cf, low, high)
		end
		part("DriftPad", Vector3.new(w + 4, 1, d + 4), cf * CFrame.new(0, -0.4, 0), DARK, M.Asphalt):SetAttribute("Drive", true)
		for i = 0, 47 do
			local t = i * math.pi / 24
			if not (i % 24 < 4) then -- two openings
				local p = cf * Vector3.new(math.cos(t) * 80, 0.1, math.sin(t) * 62)
				for l = 0, 1 do
					cylinder("TyreWall", 7.4, 2.1, p + up * l * 2.1, if i % 4 < 2 then RED else WHITE, M.Slate)
				end
			end
		end
	else
		foot(kind, cf, low, high)
		local name = MODEL[kind] or ("Tekko_" .. kind .. colours[rng:NextInteger(1, 3)])
		local m = place(name, cf)
		if m and kind == "Hall" then -- the openings look along local Z
			for _, v in { -90, -30, 30, 90 } do
				for _, u in { -36, 36 } do
					local g = part("Glow", Vector3.one * 0.4, cf * CFrame.new(u, 12, v), HOT, M.SmoothPlastic, { Transparency = 1, CanCollide = false, CanQuery = false })
					local l = Instance.new("PointLight")
					l.Color, l.Range, l.Brightness, l.Shadows, l.Parent = rgb(255, 140, 60), 44, 0.8, false, g
				end
			end
		elseif m and kind == "Furnace" then
			local g = part("Glow", Vector3.one * 0.4, cf * CFrame.new(0, 14, -42), HOT, M.SmoothPlastic, { Transparency = 1, CanCollide = false, CanQuery = false })
			local l = Instance.new("PointLight")
			l.Color, l.Range, l.Brightness, l.Shadows, l.Parent = rgb(255, 140, 60), 44, 0.8, false, g
			smoke(cf.Position + up * 158, 13, 2, 15, 13, rgb(150, 122, 106), 0.45)
		elseif m and kind == "Chimney" then
			smoke(cf.Position + up * 209, 13, 3, 15, 14, rgb(150, 150, 158), 0.4)
		elseif m and kind == "Cooling" then
			smoke(cf.Position + up * 148, 34, 2.5, 12, 15, rgb(206, 208, 214), 0.6)
		elseif m and kind == "Diner" then -- the same as in AddTekkoLast.luau
			local rooms = m:FindFirstChild("Rooms")
			if rooms then
				CS:AddTag(rooms, "GinRooms")
				part("RoomsFar", rooms.Size * Vector3.new(0.94, 0.7, 0.86), rooms.CFrame, rgb(150, 122, 88), M.Neon, { Transparency = 1, CanCollide = false, CanQuery = false }, m)
				for _, u in { -0.28, 0.28 } do
					light(part("DinerLight", Vector3.one * 0.4, rooms.CFrame * CFrame.new(rooms.Size.X * u, rooms.Size.Y * 0.3, 0), WARM, M.SmoothPlastic, { Transparency = 1, CanCollide = false, CanQuery = false }), 30, 0.35, nil, rgb(255, 180, 60)) -- weak and warm: the walls are nearly white and burn out
				end
			end
		elseif m and kind == "Workshop" then
			local rooms = m:FindFirstChild("Rooms")
			if rooms then
				CS:AddTag(rooms, "GinRooms")
				part("RoomsFar", Vector3.new(w - 14, 16, d - 22), cf * CFrame.new(0, 10, 4), rgb(125, 104, 82), M.Neon, { Transparency = 1, CanCollide = false, CanQuery = false }, m)
			end
			for _, u in { -46, 0, 46 } do
				light(part("WorkshopLight", Vector3.one * 0.4, cf * CFrame.new(u, 20, -6), WARM, M.SmoothPlastic, { Transparency = 1, CanCollide = false, CanQuery = false }), 34, 1)
			end
		end
	end
	made.buildings += 1
end
-- the hall's floor: as high as the ground in the middle allows with ramps of 9 % to the street in the west
local H = D.hall
if wanted[H.part] then
	local list = {}
	for x = H.x0, H.x1, 20 do
		for _, v in { -50, -25, 0, 25, 50 } do
			table.insert(list, ground(x, H.z + v))
		end
	end
	table.sort(list)
	local west, reach = ground(H.lane[1][1] - 4, H.z), H.x0 - 6 - H.lane[1][1]
	hallY = math.clamp(list[math.ceil(#list / 2)] + 0.15, west - 0.09 * reach, west + 0.09 * reach)
end
for _, q in D.items do
	if wanted[q[1]] and SIZE[q[2]] then
		BUILD.Big(q[2], q[3], q[4], q[5])
		count[q[2]] = (count[q[2]] or 0) + 1
		if made.buildings % 10 == 0 then
			task.wait()
		end
	end
end
task.wait(0.5)
if hallY then
	street("tekko_hall_lane", H.lane, 30, { H.x0, H.x1, hallY + 0.08 })
end
-- Flat terrain only comes in steps of 2, and the yards lie on several of them: through the two yards made for driving goes a lane, flush with the streets
local YARD_LANES = {
	{ 2, "tekko_lorry_lane", 15, { { -2746, 2893 }, { -2746, 3113 } } },
	{ 2, "tekko_tank_lane", 10, { { -3466, 2979 }, { -3464, 3022 }, { -3471, 3050 }, { -3460, 3078 }, { -3458, 3102 }, { -3459, 3167 } } },
	-- the scrapyard's openings: from the floor to the street, through its guard rail
	{ 3, "tekko_scrap_n1", 24, { { -4229, 3246 }, { -4230, 3217 } } },
	{ 3, "tekko_scrap_n2", 24, { { -3999, 3246 }, { -3998, 3217 } } },
	{ 3, "tekko_scrap_s1", 24, { { -4060, 3568 }, { -4054, 3597 } } },
	{ 3, "tekko_scrap_s2", 24, { { -3921, 3568 }, { -3918, 3597 } } },
	{ 3, "tekko_scrap_w", 24, { { -4360, 3392 }, { -4392, 3392 } } },
	{ 3, "tekko_scrap_e", 24, { { -3774, 3365 }, { -3738.6, 3363 } } },
	{ 3, "tekko_tower_lane", 14, { { -3700.5, 3352 }, { -3686, 3343 }, { -3677, 3330 }, { -3674.7, 3312.7 }, { -3668, 3296.5 }, { -3657.4, 3282.6 }, { -3643.5, 3272 }, { -3627.3, 3265.3 }, { -3610, 3263 }, { -3592.7, 3265.3 }, { -3576.5, 3272 }, { -3562.6, 3282.6 }, { -3552, 3296.5 }, { -3545.3, 3312.7 }, { -3543, 3330 }, { -3543, 3352 } } }, -- from the new street round the first cooling tower
	-- the drift pad's openings: two to the new street, one north to the loop, one south to the coast highway
	{ 4, "tekko_drift_w1", 24, { { -2748, 3396 }, { -2796, 3398 } } },
	{ 4, "tekko_drift_w2", 24, { { -2748, 3530 }, { -2780.5, 3531 } } },
	{ 4, "tekko_drift_n", 24, { { -2600, 3288 }, { -2601, 3240 }, { -2600, 3188 } } },
	{ 4, "tekko_drift_s", 24, { { -2600, 3544 }, { -2600, 3600 } } },
	{ 4, "tekko_gas_lane", 12, { { -2849.6, 3352 }, { -2925, 3354 }, { -2995, 3362 }, { -3040, 3376 }, { -3069, 3384 }, { -3096, 3394 }, { -3120, 3408 }, { -3163, 3410 } } }, -- through the gas works, between the spheres
	{ 4, "tekko_east_lane", 14, { { -2380, 2879 }, { -2322, 2879 }, { -2304, 2886 }, { -2297, 2906 }, { -2297, 2940 }, { -2297, 3062 } } }, -- between the two eastern halls, over the step of 2
}
for _, list in { D.streets, YARD_LANES } do
	for _, s in list do
		if wanted[s[1]] then
			street(s[2], s[4], s[3])
		end
	end
end
do -- no ramp under these lanes: it could come up through the asphalt
	local ramps, on = {}, OverlapParams.new()
	for _, p in root:GetChildren() do
		if p.Name == "YardRamp" then
			table.insert(ramps, p)
		end
	end
	on.FilterType, on.FilterDescendantsInstances = Enum.RaycastFilterType.Include, ramps
	for _, p in root:GetChildren() do
		if p.Name == "Street" and (p:GetAttribute("RoadId") :: string):find("^tekko_[sd]%a+_") then
			for _, q in workspace:GetPartBoundsInBox(p.CFrame, p.Size + up * 8, on) do
				q:Destroy()
			end
		end
	end
end
local own = RaycastParams.new()
own.FilterType, own.FilterDescendantsInstances = Enum.RaycastFilterType.Include, { root }
local function onLane(a, b) -- does the line from a to b cross one of our own streets?
	for t = 0, 1, 0.1 do
		local hit = workspace:Raycast(a:Lerp(b, t) + up * 6, up * -12, own)
		if isRoad(hit) and hit.Instance.Name ~= "YardFloor" then -- the scrapyard's own fences stand on its floor
			return true
		end
	end
	return false
end
for _, q in D.items do
	local at = Vector3.new(q[3], ground(q[3], q[4]), q[4])
	if wanted[q[1]] and BUILD[q[2]] and not (q[2] == "Tree" and (onLane(at - Vector3.xAxis * 3, at + Vector3.xAxis * 3) or onLane(at - Vector3.zAxis * 3, at + Vector3.zAxis * 3))) then
		BUILD[q[2]](q[3], q[4], q[5])
		count[q[2]] = (count[q[2]] or 0) + 1
	end
end
task.wait(0.5)

-- 4. Pipelines: all pieces that touch, round corners too, share one height, so the pipes meet
do
	local groups, corners = {}, {}
	for _, q in D.pipes do
		local mine = { q }
		for i = #groups, 1, -1 do
			for _, t in groups[i] do
				if (Vector3.new(t[3], 0, t[4]) - Vector3.new(q[3], 0, q[4])).Magnitude < 73 then
					table.move(groups[i], 1, #groups[i], #mine + 1, mine)
					table.remove(groups, i)
					break
				end
			end
		end
		table.insert(groups, mine)
	end
	for _, g in groups do
		local y = -math.huge
		for _, q in g do
			local d = CFrame.Angles(0, math.rad(q[5]), 0).RightVector * (if q[2] == "Pipe_V2" then 34 else 0)
			y = math.max(y, ground(q[3] + d.X, q[4] + d.Z), ground(q[3] - d.X, q[4] - d.Z))
		end
		for i, q in g do -- a box where two lines meet at a corner
			for k = i + 1, #g do
				local t = g[k]
				if math.abs(math.sin(math.rad(q[5] - t[5]))) > 0.9 and (Vector3.new(t[3], 0, t[4]) - Vector3.new(q[3], 0, q[4])).Magnitude < 73 then
					local alongX, alongZ = if math.abs(math.cos(math.rad(q[5]))) > 0.9 then q else t, if math.abs(math.cos(math.rad(q[5]))) > 0.9 then t else q
					if wanted[q[1]] and not corners[alongX[4] .. "," .. alongZ[3]] then
						corners[alongX[4] .. "," .. alongZ[3]] = true
						local at = CFrame.new(alongZ[3], y + 39.5, alongX[4])
						part("PipeCorner", Vector3.new(26, 9, 26), at, rgb(150, 92, 62), M.CorrodedMetal)
						part("PipeCornerRoof", Vector3.new(28, 0.8, 28), at * CFrame.new(0, 4.9, 0), EDGE, M.CorrodedMetal)
					end
				end
			end
		end
		for _, q in g do
			if wanted[q[1]] then
				local v2 = q[2] == "Pipe_V2"
				local y = if v2 then y else y + 5 -- V1 is 40 high, V2 45
				local cf = CFrame.new(q[3], y, q[4]) * CFrame.Angles(0, math.rad(q[5]), 0)
				place(if v2 then "Tekko_PipeRack_V2" else "Tekko_PipeRack_V1", cf)
				for _, u in if v2 then { -34, 34 } else { 0 } do -- feet down to the ground
					for _, v in { -7, 7 } do
						local p = cf * Vector3.new(u, 0, v)
						local g0 = ground(p.X, p.Z)
						part("PipeFoot", Vector3.new(4, y - g0 + 2, 4), CFrame.new(p.X, (y + g0) / 2 - 0.95, p.Z), CONCRETE, M.Concrete)
						local hit = workspace:Raycast(Vector3.new(p.X, y + 6, p.Z), up * -16, solid)
						if isRoad(hit) then
							table.insert(blocked, ("leg of a pipeline on the road at (%d, %d)"):format(p.X, p.Z))
						end
					end
				end
			end
		end
	end
end

-- 5. Freight line and train
local trackY = {}
do
	local x0, x1, z = D.track[1], D.track[2], D.track[3]
	local n = math.round((x1 - x0) / 11)
	local pin = {} -- level crossings: there the rails lie flush in the street
	for i = 0, n do
		local x = x0 + i * 11
		trackY[i] = ground(x, z) + 0.25
		local hit = workspace:Raycast(Vector3.new(x, trackY[i] + 4, z), up * -8, solid)
		if isRoad(hit) then
			trackY[i], pin[i] = hit.Position.Y - 0.92, true
		end
	end
	for _ = 1, 40 do -- a railway has no bumps
		for i = 1, n - 1 do
			if not pin[i] then
				trackY[i] = trackY[i] * 0.5 + (trackY[i - 1] + trackY[i + 1]) * 0.25
			end
		end
	end
	for i = 1, n do -- and climbs away from a crossing with 3 % at most
		trackY[i] = if pin[i] then trackY[i] else math.min(trackY[i], trackY[i - 1] + 0.33)
	end
	for i = n - 1, 0, -1 do
		trackY[i] = if pin[i] then trackY[i] else math.min(trackY[i], trackY[i + 1] + 0.33)
	end
	for _, deeper in { 0, 2 } do -- higher ground beside a crossing is cut down to the track
		for i = 1, n do
			local a, b = Vector3.new(x0 + (i - 1) * 11, trackY[i - 1] + 0.3, z), Vector3.new(x0 + i * 11, trackY[i] + 0.3, z)
			local mid, high = (a + b) / 2, false
			if (wanted[1] and mid.X < -3724) or (wanted[2] and mid.X >= -3724) then
				for _, v in { -6, 0, 6 } do
					for k = 0, 2 do
						local q = a:Lerp(b, k / 2) + Vector3.new(0, 0, v)
						local t = workspace:Raycast(q + up * 8, up * -10, terrain)
						high = high or (t ~= nil and t.Position.Y > q.Y)
					end
				end
				if high then
					air(CFrame.lookAt(mid, b) * CFrame.new(0, 3.5 - deeper / 2, 0), Vector3.new(14, 8 + deeper, (b - a).Magnitude))
				end
			end
		end
		task.wait(0.5)
	end
	for i = 1, n do
		local a, b = Vector3.new(x0 + (i - 1) * 11, trackY[i - 1], z), Vector3.new(x0 + i * 11, trackY[i], z)
		local mid = (a + b) / 2
		if (wanted[1] and mid.X < -3724) or (wanted[2] and mid.X >= -3724) then
			local cf, len = CFrame.lookAt(mid, b), (b - a).Magnitude + 0.05
			local hit = workspace:Raycast(mid + up * 6, up * -12, solid)
			local crossing = isRoad(hit)
			local y = if crossing then hit.Position.Y - mid.Y - 0.42 else 0
			if not crossing then
				part("Ballast", Vector3.new(14, 2.4, len), cf * CFrame.new(0, -0.9, 0), rgb(94, 88, 82), M.Pebble)
				for _, v in { -2.75, 2.75 } do
					part("Sleeper", Vector3.new(11, 0.5, 2.2), cf * CFrame.new(0, 0.45, v), rgb(74, 58, 46), M.Wood, { CanCollide = false })
				end
			end
			for _, u in { -2.6, 2.6 } do
				part("Rail", Vector3.new(0.6, 0.5, len), cf * CFrame.new(u, 0.75 + y - (if crossing then 0.5 else 0), 0), rgb(150, 150, 154), M.Metal, { CanCollide = not crossing })
			end
		end
	end
	if wanted[1] then -- engine in the east, six wagons behind it
		local x = D.train[1]
		for i = 0, 6 do
			local len = if i == 0 then 40 else 37
			local function at(px)
				local t = math.clamp((px - x0) / 11, 0, n - 0.01)
				local k = math.floor(t)
				return Vector3.new(px, trackY[k] + (trackY[k + 1] - trackY[k]) * (t - k) + 1, z)
			end
			local a, b = at(x - len / 2), at(x + len / 2)
			place(if i == 0 then "Tekko_Train_V1" else "Tekko_Train_V2", CFrame.lookAt((a + b) / 2, b) * CFrame.Angles(0, math.pi / 2, 0))
			x -= len / 2 + 37 / 2 + 2.4
		end
	end
end

-- 6. Conveyor from the coal to the furnace, guard's hut with an open barrier at the way out of the hall
if wanted[1] then
	local coal, furnace
	for _, q in D.items do
		if q[1] == 1 and q[2] == "Coal" and (not coal or q[3] > coal[3]) then
			coal = q
		elseif q[1] == 1 and q[2] == "Furnace" then
			furnace = q
		end
	end
	if coal and furnace then
		local a = Vector3.new(coal[3], ground(coal[3], coal[4]) + 16, coal[4])
		local b = Vector3.new(furnace[3], ground(furnace[3], furnace[4]) + 78, furnace[4])
		b = b + (a - b) * Vector3.new(1, 0, 1) * (20 / ((a - b) * Vector3.new(1, 0, 1)).Magnitude)
		local cf, len = CFrame.lookAt((a + b) / 2, b), (b - a).Magnitude
		part("Conveyor", Vector3.new(7, 6, len), cf, RUST, M.CorrodedMetal)
		part("ConveyorRoof", Vector3.new(8, 0.6, len), cf * CFrame.new(0, 3.3, 0), STEEL, M.Metal)
		part("ConveyorHead", Vector3.new(11, 12, 11), CFrame.new(a), STEEL, M.Metal)
		for i = 1, 5 do
			local p = a:Lerp(b, i / 6)
			for _, u in { -1, 1 } do
				bulb(CFrame.new(p) * cf.Rotation * CFrame.new(u * 3.8, 0, 0))
			end
			if i % 2 == 0 then
				local g = ground(p.X, p.Z)
				for _, u in { -2.6, 2.6 } do
					local q = (CFrame.new(p) * cf.Rotation * CFrame.new(u, 0, 0)).Position
					part("ConveyorLeg", Vector3.new(1.4, p.Y - g, 1.4), CFrame.new(q.X, (p.Y + g) / 2 - 2, q.Z), STEEL, M.Metal)
				end
			end
		end
	end
	local x, z = H.lane[2][1] - 30, H.z - 26
	local at = CFrame.new(x, ground(x, z), z)
	part("HutFoot", Vector3.new(15, 2, 13), at * CFrame.new(0, -0.7, 0), CONCRETE, M.Concrete)
	part("Hut", Vector3.new(12, 10, 10), at * CFrame.new(0, 5.2, 0), rgb(186, 180, 166), M.Concrete)
	part("HutWindow", Vector3.new(9, 4, 0.3), at * CFrame.new(0, 6.4, 5.05), WARM, M.Neon, GHOST)
	part("HutWindow", Vector3.new(0.3, 4, 7), at * CFrame.new(6.05, 6.4, 0), WARM, M.Neon, GHOST)
	part("HutRoof", Vector3.new(14.6, 0.9, 12.6), at * CFrame.new(0, 10.6, 0), STEEL, M.Metal)
	part("BarrierPost", Vector3.new(1.8, 4.6, 1.8), at * CFrame.new(11, 2.3, 7), YELLOW, M.Metal)
	for i = 0, 6 do -- open: the pole points up
		part("BarrierPole", Vector3.new(0.7, 4, 0.7), at * CFrame.new(11, 5.6 + i * 4, 7), if i % 2 == 0 then RED else WHITE, M.Metal, GHOST)
	end
end

-- 7. Fences, wires between the pylons, street lamps
local fences, lampsOut = 0, 0
for _, f in D.fences do
	if wanted[f[1]] then
		local a, b = Vector3.new(f[2], ground(f[2], f[3]), f[3]), Vector3.new(f[4], ground(f[4], f[5]), f[5])
		local cf, len = CFrame.lookAt((a + b) / 2, b), (b - a).Magnitude
		if not onLane(a, b) and not taken("fence", cf, Vector3.new(0.6, 6, len - 2)) then
			part("FenceMesh", Vector3.new(0.2, 7.4, len), cf * CFrame.new(0, 4.2, 0), rgb(138, 144, 152), M.DiamondPlate, { Transparency = 0.55 })
			part("FenceRail", Vector3.new(0.35, 0.35, len), cf * CFrame.new(0, 8.1, 0), STEEL, M.Metal, GHOST)
			for _, v in { -0.5, 0 } do
				part("FencePost", Vector3.new(0.6, 9, 0.6), cf * CFrame.new(0, 4.2, v * len), STEEL, M.Metal, GHOST)
			end
			fences += 1
		end
	end
end
do
	local P = {}
	for _, m in root:GetChildren() do
		if m.Name == "Tekko_Pylon" then
			table.insert(P, m:GetPivot())
		end
	end
	table.sort(P, function(a, b)
		return a.X < b.X
	end)
	for i = 2, #P do
		if (P[i].Position - P[i - 1].Position).Magnitude < 700 then
			for _, u in { -30, 0, 30 } do
				local ends = {}
				for k, c in { P[i - 1], P[i] } do
					local e = part("WireEnd", Vector3.one * 0.6, c * CFrame.new(u, if u == 0 then 126 else 92, 0), STEEL, M.Metal, GHOST)
					ends[k] = Instance.new("Attachment")
					ends[k].Parent = e
				end
				local r = Instance.new("RopeConstraint")
				r.Attachment0, r.Attachment1, r.Visible, r.Thickness, r.Color = ends[1], ends[2], true, 0.35, BrickColor.new("Black")
				r.Length = (ends[1].WorldPosition - ends[2].WorldPosition).Magnitude * 1.012
				r.Parent = ends[1].Parent
			end
		end
	end
end
for _, l in D.lamps do
	if wanted[l[1]] then
		local at = Vector3.new(l[2], ground(l[2], l[3]), l[3])
		local cf = CFrame.lookAt(at, at + Vector3.new(l[4], 0, l[5]))
		local onTrack = math.abs(l[3] - D.track[3]) < 9 and l[2] > D.track[1] and l[2] < D.track[2]
		if onTrack or onLane(at, at) or onRoad("lamp", cf, 1.4, 1.4) or taken("lamp", cf, Vector3.new(1.4, 14, 1.4)) then
			lampsOut += 1
		elseif place("Streetlight_Single", cf) then
			made.lamps += 1
		end
	end
end

-- 8. Into the folders of the parts
local function partOf(p)
	for k, list in D.parts do
		for _, b in list do
			if p.X >= b[1] and p.X < b[3] and p.Z >= b[2] and p.Z < b[4] then
				return tonumber(k)
			end
		end
	end
	return nil
end
local folders = {}
for p in wanted do
	folders[p] = Instance.new("Folder")
	folders[p].Name = "Part" .. p
	folders[p].Parent = district
end
for _, c in root:GetChildren() do
	local p = partOf(if c:IsA("Model") then c:GetPivot().Position else c.Position)
	c.Parent = folders[p] or folders[PARTS[1]]
end
root:Destroy()
local gone, list = {}, {}
for n, c in missing do
	table.insert(gone, n .. " x" .. c)
end
for n, c in count do
	table.insert(list, n .. " " .. c)
end
table.sort(list)
local msg = ("BuildTekko, parts %s: %s\n%d big pieces, %d trees, %d lamps (%d left out), %d fence pieces, %d plain parts, %d strips of ground painted; missing: %s\nhall floor %s; streets: %s\nfloors: %s\nkerbs opened: %s\nblocked %d:\n%s"):format(
	table.concat(PARTS, ", "), table.concat(list, ", "), made.buildings, made.trees, made.lamps, lampsOut, fences, made.parts, painted, if #gone > 0 then table.concat(gone, ", ") else "nothing",
	if hallY then ("%.2f"):format(hallY) else "not in this run", table.concat(lanes, "; "), if #floors > 0 then table.concat(floors, "; ") else "none", if #kerbs > 0 then table.concat(kerbs, "; ") else "none", #blocked, table.concat(blocked, "\n"))
print(msg)
return msg

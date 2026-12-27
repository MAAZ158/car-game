--!nocheck
-- Nishi, step 1: streets, lots, river, park. Run in EDIT mode in CarGame_MapV2. Reads ServerStorage.MapV2Data.NishiGround (Data/nishi_ground.json as text).
-- Everything lies on ONE smooth height surface worked out beforehand (Tools/nishi/ground.py), so streets, lots and bridges meet without steps.
-- The ends at streets that exist are measured here and the last 60 studs follow the measured height. A rerun replaces City.Nishi.Ground; the untouched
-- terrain is kept in ServerStorage.Nishi_Terrain_before and pasted back first. Run it again after a new run of BuildTekko part 4: the areas touch.
assert(game.PlaceId == 101347881120570, "BuildNishiGround: wrong place, only CarGame_MapV2 (101347881120570)")
local CS, HS, store = game:GetService("CollectionService"), game:GetService("HttpService"), game:GetService("ServerStorage")
local D = HS:JSONDecode(store:WaitForChild("MapV2Data"):WaitForChild("NishiGround").Value)
local kits = {}
for _, k in { "NishiKit", "MidKit", "MapKit", "CityKit", "KiriKit", "TekkoKit" } do
	table.insert(kits, store:FindFirstChild(k))
end
local TAG, M = "MapV2Nishi", Enum.Material
local district = workspace.City:FindFirstChild("Nishi")
if not district then
	district = Instance.new("Folder")
	district.Name = "Nishi"
	CS:AddTag(district, TAG)
	district.Parent = workspace.City
end
local houses = district:FindFirstChild("Buildings") -- they would count as ground here, and the terrain under them is pasted back: run BuildNishi afterwards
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

-- Untouched ground
local befores = store:FindFirstChild("Nishi_Terrain_before")
if not befores then
	befores = Instance.new("Folder")
	befores.Name, befores.Parent = "Nishi_Terrain_before", store
end
for i, b in D.regions do
	local lo, hi = Vector3int16.new(b[1] / 4, -4, b[2] / 4), Vector3int16.new(b[3] / 4 - 1, 16, b[4] / 4 - 1)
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
local removed = store:FindFirstChild("Nishi_Removed") or Instance.new("Folder")
removed.Name, removed.Parent = "Nishi_Removed", store
local function air(cf, size)
	workspace.Terrain:FillBlock(cf, size, M.Air)
end
local NOROAD = { StreetKerb = true, KerbBevel = true, GuardRail = true }
local function isRoad(hit) -- own streets carry Drive, the city's roads only RoadId
	return hit ~= nil and not NOROAD[hit.Instance.Name] and (hit.Instance:GetAttribute("Drive") == true or hit.Instance:GetAttribute("RoadId") ~= nil)
end
local KERB = { StreetKerb = true, KerbBevel = true, GuardRail = true }
local function openKerb(mid, dir, side, w) -- cuts kerbs and rails out of a mouth; the originals go to Nishi_Removed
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


-- 1. The whole district lay under pale Pavement, which looks like snow: green, as in the plan. LeafyGrass has no blades that could stand up through a lane
for i, r in D.regions do
	for x = r[1], r[3] - 4, 64 do
		for z = r[2], r[4] - 4, 64 do
			local box = Region3.new(V3(x, -12, z), V3(math.min(x + 64, r[3]), 60, math.min(z + 64, r[4]))):ExpandToGrid(4)
			workspace.Terrain:ReplaceMaterial(box, 4, M.Pavement, M.LeafyGrass)
			if i > 2 then -- regions 1 and 2 are the farmland side: only around the drag strip, below
				workspace.Terrain:ReplaceMaterial(box, 4, M.Grass, M.LeafyGrass)
			end
		end
	end
	task.wait()
end
workspace.Terrain:ReplaceMaterial(Region3.new(V3(-2340, -12, 1792), V3(-2152, 60, 2592)), 4, M.Grass, M.LeafyGrass)

-- 2. Streets: points { x, z, height, slope to the right }, flags per piece (1 / 2 right / left edge free, 4 / 8 room for a pavement there, 16 line)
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
openKerb(V3(-1847, 28, 1219), V3(0, 0, -1), V3(1, 0, 0), 26) -- the car wash's way in from the north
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
	if drop > 0.5 and drop < 6 and not drive then
		local a, b = edge.Position - up * 0.05, (edge * CFrame.new(u * 8, 0, 0)).Position - up * (drop + 0.1)
		local cf = CFrame.lookAt((a + b) / 2, b)
		part("LaneShoulder", V3(len + 0.1, 1, (b - a).Magnitude), cf * CFrame.new(0, -0.5, 0), BANK, M.Ground)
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
	local color, mat = if s.c == 1 then LANE else ASPHALT, M.Asphalt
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
		clear(cf, w, len)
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
				local out = w / 2
				if s.c == 0 and bit32.btest(f, k * 4) then
					clear(cf * CFrame.new(u * (w / 2 + 3.5), 0, 0), 7, len)
					part("Walk", V3(7, 2, len + 0.1 + over * 0.6), cf * CFrame.new(u * (w / 2 + 3.4), -0.96, 0), PAVE, M.Pavement):SetAttribute("Trim", if s.id:find("river") then true else nil)
					out += 6.9
				end
				shoulder(cf * CFrame.new(u * out, 0, 0), u, len)
			end
		end
		if bit32.btest(f, 16) then
			if s.c == 2 then
				part("RoadLine", V3(0.8, 0.05, len + 0.1), cf * CFrame.new(0, 0.03, 0), LINE, M.SmoothPlastic, GHOST)
			elseif s.c == 0 and i % 2 == 0 then
				part("RoadLine", V3(0.4, 0.05, len * 0.6), cf * CFrame.new(0, 0.03, 0), LINE, M.SmoothPlastic, GHOST)
			end
		end
	end
	task.wait()
end

-- 3. Lots: tiles { x0, z0, x1, z1, middle height, slope x, slope z, kind, free edges }; kinds 1 meet car park, 2 yard, 3 football pitch, 4 sand
local LOT = { { rgb(70, 70, 74), M.Asphalt }, { rgb(104, 98, 91), M.Concrete }, { rgb(86, 112, 62), M.Grass }, { SAND, M.Sand } }
for _, t in D.tiles do
	local x0, z0, x1, z1, y, a, b = table.unpack(t)
	local px, pz = V3(1, a, 0).Unit, V3(0, b, 1).Unit
	local ny = pz:Cross(px).Unit
	local cf = CFrame.fromMatrix(V3((x0 + x1) / 2, y, (z0 + z1) / 2), px, ny, px:Cross(ny))
	local w, d = (x1 - x0) / px.X, (z1 - z0) / pz.Z
	clear(cf, w, d)
	local p = part("Lot", V3(w + 0.05, 2, d + 0.05), cf * CFrame.new(0, -1, 0), LOT[t[8]][1], LOT[t[8]][2])
	if t[8] <= 2 then
		p:SetAttribute("Drive", true)
	end
	for bit, e in { [1] = { cf * CFrame.new(w / 2, 0, 0), 1, d }, [2] = { cf * CFrame.new(-w / 2, 0, 0), -1, d }, [4] = { cf * CFrame.new(0, 0, d / 2) * CFrame.Angles(0, -math.pi / 2, 0), 1, w }, [8] = { cf * CFrame.new(0, 0, -d / 2) * CFrame.Angles(0, -math.pi / 2, 0), -1, w } } do
		if bit32.btest(t[9], bit) then
			shoulder(e[1], e[2], e[3])
		end
	end
end
local function mark(a, b, w)
	part("RoadLine", V3(w, 0.06, (b - a).Magnitude), CFrame.lookAt((a + b) / 2, b), LINE, M.SmoothPlastic, GHOST)
end
for _, q in D.bays do
	mark(V3(q[1], q[3], q[2] - 10), V3(q[1], q[4], q[2] + 10), 0.5)
end
for _, q in D.lines do
	mark(V3(q[1], q[3], q[2]), V3(q[4], q[6], q[5]), q[7])
end
for _, q in D.goals do
	local at = V3(q[1], q[3], q[2])
	for _, u in { -10, 10 } do
		part("Goal", V3(0.6, 8, 0.6), CFrame.new(at + V3(u, 4, 0)), LINE, M.Metal)
	end
	part("Goal", V3(20.6, 0.6, 0.6), CFrame.new(at + V3(0, 8, 0)), LINE, M.Metal)
	part("GoalNet", V3(20, 8, 0.2), CFrame.new(at + V3(0, 3.8, -q[4] * 3)) * CFrame.Angles(math.rad(-q[4] * 14), 0, 0), rgb(190, 190, 186), M.Fabric, { Transparency = 0.6 })
end
local mine = RaycastParams.new()
mine.FilterType, mine.FilterDescendantsInstances = Enum.RaycastFilterType.Include, { root }
local EARLY = 60 -- both lines lie this much further north than planned: from 105 a car needs 125 to stop, and the street came 100 after the finish
for _, q in D.check do -- start and finish line on the drag strip
	local z = q[2] + 2.5 - EARLY
	local hit = workspace:Raycast(V3(q[1], 60, z), up * -60, mine)
	if hit then
		part("StripMark", V3(5.4, 0.06, 5), CFrame.new(V3(q[1], hit.Position.Y + 0.05, z)), if q[3] == 1 then LINE else rgb(30, 30, 32), M.SmoothPlastic, GHOST)
	end
end

-- 4. River: a shallow concrete channel cars can drive in. Sections { a, bed, b, bed, tops right, tops left, flags (not used here), turn }
local holes = {} -- { x, z, half width, kind }
for _, r in D.ramps do
	table.insert(holes, { r[1], r[2], 9.5, "ramp" })
end
local B = D.bridge
table.insert(holes, { (B[1] + B[4]) / 2, (B[2] + B[5]) / 2, 26, "bridge" })
for _, f in D.foot do
	table.insert(holes, { (f[1] + f[4]) / 2, (f[2] + f[5]) / 2, 4.6, "foot" })
end
local function spans(a, dir, len, kinds, right) -- what is left of a section beside the openings
	local list = { { 0, len } }
	for _, h in holes do
		if kinds[h[4]] and (h[4] ~= "ramp" or right) then
			local v = V3(h[1], 0, h[2]) - V3(a.X, 0, a.Z)
			if (v - dir * v:Dot(dir)).Magnitude < 24 then
				local c, new = v:Dot(dir), {}
				for _, s in list do
					for _, q in { { s[1], math.min(s[2], c - h[3]) }, { math.max(s[1], c + h[3]), s[2] } } do
						if q[2] - q[1] > 0.4 then
							table.insert(new, q)
						end
					end
				end
				list = new
			end
		end
	end
	return list
end
local flat = V3(1, 0, 1)
for _, r in D.river do -- first the cut, over the whole length
	local a, b = V3(r[1], r[3], r[2]), V3(r[4], r[6], r[5])
	local top = math.max(r[7], r[8], r[9], r[10]) + 6
	local mid = (a + b) / 2
	local cf = CFrame.lookAt(mid * flat, b * flat)
	air(cf * CFrame.new(0, (top + mid.Y - 3) / 2, 0), V3(42.6, top - mid.Y + 3, ((b - a) * flat).Magnitude + 8))
end
for _, r in D.ramps do
	local a, b = V3(r[1], r[3], r[2]), V3(r[4], r[6], r[5])
	air(CFrame.lookAt((a + b) / 2, b) * CFrame.new(0, 4.5, 1), V3(23.4, 17, (b - a).Magnitude - 1)) -- deeper than the slab: a cell that is only partly dug keeps ground on top
end
task.wait(0.5)
for i, r in D.river do
	local a, b = V3(r[1], r[3], r[2]), V3(r[4], r[6], r[5])
	local over = math.tan(math.rad(r[12]) / 2)
	local cf, len = CFrame.lookAt((a + b) / 2, b), (b - a).Magnitude
	local bed = part("RiverBed", V3(38, 3, len + 0.1 + 38 * over), cf * CFrame.new(0, -1.5, 0), rgb(92, 90, 84), M.Concrete)
	bed:SetAttribute("Drive", true)
	for _, p in root:GetChildren() do -- the river was dug after the streets: their slopes would hang over it
		if p.Name == "LaneShoulder" then
			local q = cf:PointToObjectSpace(p.Position)
			if math.abs(q.X) < 22 and math.abs(q.Z) < len / 2 + 16 then
				p:Destroy()
			end
		elseif p:GetAttribute("Trim") then -- the walk of the river road ends at the channel wall, 17 from the middle, not 2 above the water
			local q = cf:PointToObjectSpace(p.Position)
			if math.abs(q.X) < 20 and math.abs(q.Z) < len / 2 + 2 then
				p.Size -= V3(2, 0, 0)
				p.CFrame *= CFrame.new(math.sign(q.X * cf.RightVector:Dot(p.CFrame.RightVector)), 0, 0)
				p:SetAttribute("Trim", nil)
			end
		end
	end
	part("RiverWater", V3(34.4, 0.2, len + 0.1 + 34 * over), cf * CFrame.new(0, 1, 0), WATER, M.Glass, { CanCollide = false, CanQuery = false, Reflectance = 0.12 })
	local A, dir = a * flat, ((b - a) * flat).Unit
	local L = ((b - a) * flat).Magnitude
	local side = dir:Cross(up)
	for k, u in { 1, -1 } do
		local ta, tb = r[5 + 2 * k], r[6 + 2 * k]
		local function beam(name, s, off, w, h, lift, color, mat, more) -- a piece along the bank; its top lies lift above the bank
			local e = 0.1 + 2 * off * over * 0.5
			local p = A + dir * s[1] + side * (u * off) + up * (ta + (tb - ta) * s[1] / L + lift)
			local q = A + dir * s[2] + side * (u * off) + up * (ta + (tb - ta) * s[2] / L + lift)
			local c = CFrame.lookAt((p + q) / 2, q)
			local full = s[1] < 0.1 and s[2] > L - 0.1
			return part(name, V3(w, h, (q - p).Magnitude + (if full then e else 0)), c * CFrame.new(0, -h / 2, 0), color, mat, more)
		end
		local deep = math.max(ta, tb) - math.min(r[3], r[6]) + 1.5
		for _, s in spans(a, dir, L, { ramp = true }, k == 1) do -- the wall stands lower by 2.3 all along: the street bridge lies on it
			beam("RiverWall", s, 19.2, 4.4, deep - 2.3, -2.3, CONCRETE, M.Concrete)
		end
		for _, s in spans(a, dir, L, { ramp = true, bridge = true }, k == 1) do
			beam("RiverCoping", s, 19.2, 4.4, 2.5, 0.2, EDGE, M.Concrete)
			if k == 1 then
				local walk = beam("RiverWalk", s, 25.7, 9, 2, 0.12, PAVE, M.Pavement)
				clear(walk.CFrame * CFrame.new(0, 1, 0), 9, walk.Size.Z)
			end
		end
		for _, s in spans(a, dir, L, { ramp = true, bridge = true, foot = true }, k == 1) do
			beam("RiverRail", s, 19, 0.4, 0.4, 3.6, STEEL, M.Metal)
			beam("RiverRail", s, 19, 0.3, 0.3, 2, STEEL, M.Metal)
			local p = A + dir * s[1] + side * (u * 19) + up * (ta + (tb - ta) * s[1] / L)
			part("RiverPost", V3(0.5, 3.6, 0.5), CFrame.new(p + up * 1.8), STEEL, M.Metal)
		end
	end
	if i == 1 or i == #D.river then -- the river comes out of a dark culvert and goes into one
		local at, out = if i == 1 then a else b, if i == 1 then -dir else dir
		local h = math.max(r[7], r[8], r[9], r[10]) + 0.2 - at.Y
		local c = CFrame.lookAt(at + out * 2 + up * (h / 2), at + out * 4 + up * (h / 2))
		part("Culvert", V3(43, h + 2, 4), c * CFrame.new(0, -1, 0), CONCRETE, M.Concrete)
		part("CulvertHole", V3(24, 8, 0.4), c * CFrame.new(0, 4 - h / 2, 2.05), rgb(16, 17, 19), M.SmoothPlastic, GHOST)
		for _, y in { 1.6, 3.2 } do
			part("RiverRail", V3(38, 0.4, 0.4), c * CFrame.new(0, h / 2 + y, 0), STEEL, M.Metal)
		end
	end
end
for _, r in D.ramps do -- out of the river into the green
	local a, b = V3(r[1], r[3], r[2]), V3(r[4], r[6], r[5])
	local cf, len = CFrame.lookAt((a + b) / 2, b), (b - a).Magnitude
	part("RiverRamp", V3(18, 3, len + 1), cf * CFrame.new(0, -1.5, 0), rgb(98, 94, 87), M.Concrete):SetAttribute("Drive", true)
	local dir = ((b - a) * flat).Unit
	local far, y = b + dir * 10, -99 -- a landing leads from the ramp's edge down to the ground or the lane behind it
	for _, u in { -8, 0, 8 } do
		local q = far + dir:Cross(up) * u
		local hit = workspace:Raycast(V3(q.X, b.Y + 6, q.Z), up * -12, mine)
		y = math.max(y, land(q.X, q.Z), if hit then hit.Position.Y else -99)
	end
	far = V3(far.X, y + 0.05, far.Z)
	local rest = CFrame.lookAt((b + far) / 2, far)
	clear(rest, 18, 10)
	part("RampLanding", V3(18, 2, 10.4), rest * CFrame.new(0, -1, 0), rgb(98, 94, 87), M.Concrete):SetAttribute("Drive", true)
	for n = 0, 4 do
		local p, q = a:Lerp(b, n / 5), a:Lerp(b, (n + 1) / 5)
		local h = b.Y - p.Y
		if h > 1.2 then
			for _, u in { -10.3, 10.3 } do
				local m = (p + q) / 2
				local c = CFrame.lookAt(V3(m.X, 0, m.Z), V3(q.X, 0, q.Z)) * CFrame.new(u, 0, 0)
				if n == 0 then
					c *= CFrame.new(0, 0, -1.5) -- not into the channel
				end
				part("RampWall", V3(3, h + 2.4, len / 5 + 0.1), c + up * (b.Y + 0.4 - (h + 2.4) / 2), CONCRETE, M.Concrete)
				part("RiverRail", V3(0.4, 0.4, len / 5), c + up * (b.Y + 3.4), STEEL, M.Metal)
				part("RiverPost", V3(0.5, 3, 0.5), c + up * (b.Y + 1.8), STEEL, M.Metal)
			end
		end
	end
end
do -- street bridge: beam under the deck, stone parapets at its sides
	local a, b = V3(B[1], B[3], B[2]), V3(B[4], B[6], B[5])
	local cf, len = CFrame.lookAt((a + b) / 2, b), (b - a).Magnitude
	part("BridgeBeam", V3(50, 1.6, len - 4), cf * CFrame.new(0, -2.8, 0), CONCRETE, M.Concrete)
	for _, u in { -25.6, 25.6 } do
		part("BridgeWall", V3(1.4, 6.6, len), cf * CFrame.new(u, 0, 0), EDGE, M.Concrete)
	end
end
for _, f in D.foot do -- footbridges
	local a, b = V3(f[1], f[3], f[2]), V3(f[4], f[6], f[5])
	local cf, len = CFrame.lookAt((a + b) / 2, b), (b - a).Magnitude
	part("FootBridge", V3(8, 1, len), cf * CFrame.new(0, -0.3, 0), WOOD, M.WoodPlanks)
	for _, u in { -3.8, 3.8 } do
		for _, y in { 2, 3.8 } do
			part("RiverRail", V3(0.4, 0.4, len), cf * CFrame.new(u, y, 0), WOOD, M.Wood)
		end
		for v = -0.5, 0.5, 0.25 do
			part("RiverPost", V3(0.6, 4, 0.6), cf * CFrame.new(u, 2, v * (len - 0.6)), WOOD, M.Wood)
		end
	end
end

-- 5. Park: pond, paths, trees, lamps, benches
local pond = D.pond
for i, s in pond.strips do -- twice as wide as a strip and deeper than the bed: a cell that is only partly dug keeps ground above the water
	local z = s[3] + (if i == 1 then 2 elseif i == #pond.strips then -2 else 0)
	air(CFrame.new((s[1] + s[2]) / 2, pond.y + 1, z), V3(s[2] - s[1], 14, 8))
end
task.wait(0.5)
for _, s in pond.strips do
	local cf, w = CFrame.new((s[1] + s[2]) / 2, pond.y, s[3]), s[2] - s[1]
	part("PondBed", V3(w + 3, 2, 4.05), cf * CFrame.new(0, -2.4, 0), rgb(84, 80, 66), M.Slate)
	part("PondWater", V3(w + 1.5, 0.2, 4.05), cf * CFrame.new(0, -0.1, 0), WATER, M.Glass, { CanCollide = false, CanQuery = false, Reflectance = 0.12 })
end
local rng = Random.new(5)
for _, s in pond.stones do
	local k = rng:NextNumber(90, 122)
	part("Stone", V3(s[3], s[3] * 0.6, s[3] * 0.8), CFrame.new(s[1], pond.y + 0.6, s[2]) * CFrame.Angles(rng:NextNumber(-0.3, 0.3), rng:NextNumber(0, 6), rng:NextNumber(-0.3, 0.3)), rgb(k, k - 3, k - 9), M.Slate)
end
workspace.Terrain:FillBall(V3(pond.isle[1], pond.y - 5, pond.isle[2]), 10, M.Grass)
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
local TREES = { "Zelkova_Tree_V3", "Maple_Tree", "Zelkova_Tree_V3", "Pine_Tree" }
local trees, lamps = 0, 0
for i, t in D.trees do
	if place(TREES[t[3]], CFrame.new(t[1], land(t[1], t[2]) - 0.3, t[2]) * CFrame.Angles(0, i * 2.4, 0), t[4]) then
		trees += 1
	end
end
local crowded = {}
local function free(name, x, y, z)
	local hit = workspace:GetPartBoundsInBox(CFrame.new(x, y + 9, z), V3(1.6, 14, 1.6), others)
	if #hit > 0 then
		table.insert(crowded, ("%s at (%d, %d): %s"):format(name, x, z, hit[1]:GetFullName()))
	end
	return #hit == 0
end
local function onto(x, z) -- the top of what this script built, or the ground
	local hit = workspace:Raycast(V3(x, 60, z), up * -60, mine)
	return math.max(land(x, z), if hit and hit.Instance.CanCollide and hit.Position.Y < 34 then hit.Position.Y else -99)
end
for _, l in D.lamps do
	local y = onto(l[1], l[2])
	local at = V3(l[1], y, l[2])
	if free("lamp", l[1], y, l[2]) and place("Streetlight_Single", CFrame.lookAt(at, at + V3(l[3], 0, l[4]))) then
		lamps += 1
	end
end
for i, l in D.plamps do
	if place("Kiri_Lamp_DoubleArm", CFrame.new(l[1], land(l[1], l[2]), l[2]) * CFrame.Angles(0, i, 0)) then
		lamps += 1
	end
end
for _, b in D.bench do
	if (V3(b[1], 0, b[2]) - V3(D.ramps[1][4], 0, D.ramps[1][5])).Magnitude < 30 then
		continue -- right where cars come up out of the river
	end
	local at = V3(b[1], land(b[1], b[2]), b[2])
	place("Street_Bench_Wood", CFrame.lookAt(at, at + V3(b[3], 0, b[4])))
end
local function mast(x, z, a)
	local cf = CFrame.new(x, onto(x, z), z) * CFrame.Angles(0, math.rad(a), 0)
	cylinder("MastFoot", 4, 1.6, cf.Position, CONCRETE, M.Concrete)
	part("Mast", Vector3.new(1.4, 52, 1.4), cf * CFrame.new(0, 26, 0), STEEL, M.Metal)
	part("MastBar", Vector3.new(13, 1, 1), cf * CFrame.new(0, 52, 0), STEEL, M.Metal, GHOST)
	for _, u in { -4.6, 0, 4.6 } do
		local l = part("Floodlight", Vector3.new(3.6, 2.4, 1.4), cf * CFrame.new(u, 53, -0.8) * CFrame.Angles(math.rad(-50), 0, 0), WARM, M.Neon, GHOST)
		if u == 0 then
			local s = Instance.new("SpotLight")
			s.Face, s.Angle, s.Range, s.Brightness, s.Color, s.Shadows = Enum.NormalId.Front, 120, 110, 2.5, rgb(255, 214, 160), false -- hangs 53 high: 60 hardly reached the ground
			s.Parent = l
		end
	end
end
for _, q in D.masts do
	mast(q[1], q[2], q[3])
end

local function join(t)
	local list = {}
	for k, n in t do
		table.insert(list, if type(k) == "number" then n else ("%s x%d"):format(k, n))
	end
	table.sort(list)
	return if #list > 0 then table.concat(list, "; ") else "none"
end
local msg = ("BuildNishiGround: %d streets, steepest %.1f %%, %d lots tiles, %d river sections, %d trees, %d lamps, %d plain parts; missing: %s\nends, measured minus planned height: %s\nkerbs opened: %s\nin the way of the streets: %s\nlamps left out: %s"):format(
	#D.streets, steep * 100, #D.tiles, #D.river, trees, lamps, made.parts, join(missing), join(ends), join(kerbs), join(inway), join(crowded))
print(msg)
return msg

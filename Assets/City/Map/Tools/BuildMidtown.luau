--!nocheck
-- Midtown M1: the plaza with the glass ring, the sky tower, the twin towers and the towers around them. Run in EDIT mode in CarGame_MapV2.
-- Reads ServerStorage.MapV2Data.Midtown (Data/midtown.json as text); towers and tree come from ServerStorage.MidKit, lamps from MapKit.
-- Streets, pavements and terrain are not changed. A rerun replaces everything it made.
assert(game.PlaceId == 101347881120570, "BuildMidtown: wrong place, only CarGame_MapV2 (101347881120570)")
local CS, HS, store = game:GetService("CollectionService"), game:GetService("HttpService"), game:GetService("ServerStorage")
local D = HS:JSONDecode(store:WaitForChild("MapV2Data"):WaitForChild("Midtown").Value)
local kits = { assert(store:FindFirstChild("MidKit"), "BuildMidtown: no MidKit"), store:FindFirstChild("MapKit") }
local TAG, M = "MapV2Midtown", Enum.Material
for _, old in CS:GetTagged(TAG) do
	old:Destroy()
end
local root = Instance.new("Folder")
root.Name = "Midtown"
CS:AddTag(root, TAG)
root.Parent = workspace.City
local rgb = Color3.fromRGB
local PALE, PALE2, DARK = rgb(196, 194, 188), rgb(170, 170, 168), rgb(70, 70, 76)
local EDGE, STEEL, GLASS, SILVER, BLUE, WARM = rgb(222, 219, 212), rgb(95, 98, 104), rgb(170, 190, 205), rgb(190, 195, 202), rgb(120, 165, 200), rgb(200, 120, 70)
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
local function highest(x0, z0, x1, z1)
	local y = -math.huge
	for i = 0, 12 do
		for k = 0, 12 do
			y = math.max(y, ground(x0 + (x1 - x0) * i / 12, z0 + (z1 - z0) * k / 12))
		end
	end
	return y
end
local function slab(name, x0, z0, x1, z1, y --[[top]], h, color, mat, more)
	return part(name, Vector3.new(x1 - x0, h, z1 - z0), CFrame.new((x0 + x1) / 2, y - h / 2, (z0 + z1) / 2), color, mat, more)
end

-- 1. Pale stone: the plaza and the court between the twin towers
local P, Q = D.plaza, D.court
local PY, QY = highest(P.x0, P.z0, P.x1, P.z1) + 0.1, highest(Q.x0, Q.z0, Q.x1, Q.z1) + 0.1
slab("Plaza", P.x0, P.z0, P.x1, P.z1, PY, 3, PALE, M.Limestone)
slab("Court", Q.x0, Q.z0, Q.x1, Q.z1, QY, 3, PALE, M.Limestone)
slab("CourtLane", Q.x0, Q.lane[1], Q.x1, Q.lane[2], QY + 0.06, 1, DARK, M.Asphalt):SetAttribute("Drive", true)
local function base(x, z)
	if x > P.x0 and x < P.x1 and z > P.z0 and z < P.z1 then
		return PY
	elseif x > Q.x0 and x < Q.x1 and z > Q.z0 and z < Q.z1 then
		return QY
	end
	return ground(x, z)
end
-- Aprons: from the stone down to the street, 11 % at most
local aprons = {}
for _, a in D.aprons do
	local p0, p1, w = Vector3.new(a[1], 0, a[2]), Vector3.new(a[3], 0, a[4]), a[5]
	local dir = (p1 - p0).Unit
	local side = dir:Cross(up)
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
	if place(name, cf) then
		made.buildings += 1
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

-- 3. The glass ring over the plaza
local G = D.ring
local C, TOP = Vector3.new(G.c[1], 0, G.c[2]), PY + G.up
local RIN, ROUT, LANE = G.inner, G.outer, G.lane
local R, W = 32, 24 -- spirals: radius of the middle line, width
local FLAT, RUN = math.rad(78) * R, (G.up / 0.15) / 0.93
local NO_BOUNCE = PhysicalProperties.new(0.7, 0.3, 0, 1, 100)
local ring = Instance.new("Folder")
ring.Name, ring.Parent = "GlassRing", root
local function flatDist(p)
	return ((p - C) * Vector3.new(1, 0, 1)).Magnitude
end
local walkStart = Vector3.new(D.walk[1][1], 0, D.walk[1][2])
local spirals = {}
for _, q in D.spirals do
	local t = math.rad(q.th)
	table.insert(spirals, { q = q, t = t, H = C + Vector3.new(math.cos(t), 0, math.sin(t)) * (G.merge + R) })
end
local function open(p) -- the mouths of both spirals
	for _, q in spirals do
		local d = (p - q.H) * Vector3.new(1, 0, 1)
		local a = q.q.s * (math.atan2(d.Z, d.X) - q.t - math.pi)
		a = (a + math.pi) % (2 * math.pi) - math.pi
		if a > 0 and a < math.rad(75) and d.Magnitude > R - W / 2 and d.Magnitude < R + W / 2 - 0.4 then
			return true
		end
	end
	return false
end
-- One piece of a railing along a line: pale edge, clear glass, steel rail, invisible wall. cf: on the deck's edge, Z along it; out: +1 if local X points away from the deck
local function railing(cf, len, out, tall, F)
	part("Band", Vector3.new(0.9, 3.4, len), cf * CFrame.new(0, -0.6, 0), EDGE, M.SmoothPlastic, nil, F)
	part("RailGlass", Vector3.new(0.3, 4, len), cf * CFrame.new(0, 3.1, 0), GLASS, M.Glass, { Transparency = 0.5 }, F)
	part("RailTop", Vector3.new(0.5, 0.35, len), cf * CFrame.new(0, 5.25, 0), STEEL, M.Metal, nil, F)
	part("CrashWall", Vector3.new(2, tall, len + 0.4), cf * CFrame.new(out * 1.45, tall / 2 - 1, 0), EDGE, M.SmoothPlastic, { Transparency = 1, CustomPhysicalProperties = NO_BOUNCE }, F)
end
local function frame(a, r, y) -- X outwards, Z along the way of the cars (clockwise from above)
	local out = Vector3.new(math.cos(a), 0, math.sin(a))
	return CFrame.fromMatrix(C + out * r + up * y, out, up, out:Cross(up))
end
for k = 0, 35 do
	local a, half = math.rad(k * 10), math.tan(math.rad(5))
	local d = part("Deck", Vector3.new(ROUT - RIN, 2, 2 * ROUT * half + 0.2), frame(a, (RIN + ROUT) / 2, TOP - 1), DARK, M.Concrete, nil, ring)
	d:SetAttribute("Drive", true)
	d:SetAttribute("RoadId", "mid_ring")
	for _, u in { { RIN + 1.8, BLUE }, { ROUT - 1.8, BLUE } } do
		part("UnderLight", Vector3.new(0.5, 0.2, 2 * u[1] * half + 0.1), frame(a, u[1], TOP - 2.1), u[2], M.Neon, GHOST, ring)
	end
	part("LaneEdge", Vector3.new(0.5, 0.05, 2 * LANE * half + 0.1), frame(a, LANE, TOP + 0.03), rgb(235, 235, 235), M.SmoothPlastic, GHOST, ring)
end
local openings = 0
for k = 0, 71 do -- inner edge
	local a, half = math.rad(k * 5 + 2.5), math.tan(math.rad(2.5))
	railing(frame(a, RIN, TOP), 2 * RIN * half + 0.1, -1, 40, ring)
end
local function shut(deg, size) -- outer edge from deg on
	local a, len = math.rad(deg + size / 2), 2 * ROUT * math.tan(math.rad(size / 2))
	for _, dr in { 0, 2.6 } do
		for _, dz in { -0.5, 0.5 } do
			if open(frame(a, ROUT + dr, 0) * Vector3.new(0, 0, dz * len)) then
				return false
			end
		end
	end
	return (frame(a, ROUT, 0).Position - walkStart).Magnitude > 5.2
end
for k = 0, 71 do -- outer edge: 5 degrees each, beside an opening 1 degree, so that the mouths end cleanly
	local all = true
	for i = 0, 4 do
		all = all and shut(k * 5 + i, 1)
	end
	for i = 0, if all then 0 else 4 do
		local size = if all then 5 else 1
		if shut(k * 5 + i, size) then
			railing(frame(math.rad(k * 5 + i + size / 2), ROUT, TOP), 2 * ROUT * math.tan(math.rad(size / 2)) + 0.1, 1, 40, ring)
		else
			openings += 1
		end
	end
end
for k = 0, 27 do -- parking bays at the inner glass
	part("BayLine", Vector3.new(LANE - RIN - 3, 0.05, 0.4), frame(math.rad(k * 360 / 28), (LANE + RIN) / 2 + 1, TOP + 0.03), rgb(235, 235, 235), M.SmoothPlastic, GHOST, ring)
end
for k = 0, 7 do
	local a = math.rad(22.5 + 45 * k)
	local out = Vector3.new(math.cos(a), 0, math.sin(a))
	local foot = C + out * G.columns + up * PY
	cylinder("Column", 6, G.up - 4, foot, EDGE, M.SmoothPlastic, nil, ring)
	cylinder("ColumnGlow", 7, 0.25, foot, BLUE, M.Neon, GHOST, ring)
	part("ColumnArm", Vector3.new(30, 2, 5), frame(a, 63, TOP - 3), EDGE, M.SmoothPlastic, nil, ring)
	light(part("PlazaLight", Vector3.new(1.6, 0.3, 1.6), frame(a, 72, TOP - 4.2), WARM, M.Neon, GHOST, ring), 44, 1.4, 140)
	for _, sx in { -1, 1 } do -- arrows; +Z is the way of the cars
		part("Arrow", Vector3.new(0.7, 0.05, 5), frame(a, (LANE + ROUT) / 2, TOP + 0.03) * CFrame.new(sx * 1.5, 0, 0) * CFrame.Angles(0, sx * math.rad(-40), 0), rgb(235, 235, 235), M.SmoothPlastic, GHOST, ring)
	end
	light(part("DeckLight", Vector3.one * 0.4, frame(a, RIN + 2, TOP + 6), WARM, M.SmoothPlastic, { Transparency = 1, CanCollide = false, CanQuery = false }, ring), 34, 0.7)
end

-- 4. The two small spirals
local report = {}
for _, sp in spirals do
	local q, H = sp.q, sp.H
	local F = Instance.new("Folder")
	F.Name, F.Parent = "Spiral" .. q.name, root
	local arc = math.rad(q.ang) * R
	local L = arc + q.e
	local function flat(d) -- point, direction down, outwards
		local a = sp.t + math.pi + q.s * math.min(d, arc) / R
		local out = Vector3.new(math.cos(a), 0, math.sin(a))
		local dir = Vector3.new(-math.sin(a), 0, math.cos(a)) * q.s
		return H + out * R + dir * math.max(0, d - arc), dir, out
	end
	local top, foot = TOP - 0.04, PY + 0.06
	local function h(d)
		local t, e = math.clamp((d - FLAT) / RUN, 0, 1), 0.07
		local f = if t < e then t * t / (2 * e) elseif t < 1 - e then t - e / 2 else 1 - e - (1 - t) ^ 2 / (2 * e)
		return top + (foot - top) * f / (1 - e)
	end
	local function piece(d0, d1, off)
		local p0, _, o0 = flat(d0)
		local p1, _, o1 = flat(d1)
		local a, b = p0 + o0 * off + up * h(d0), p1 + o1 * off + up * h(d1)
		return CFrame.lookAt((a + b) / 2, b), (b - a).Magnitude
	end
	local ds = math.rad(5) * R
	local n = math.ceil(L / ds)
	local cf0 = piece(0, ds, 0)
	local _, _, o = flat(ds / 2)
	local ox = if cf0.RightVector:Dot(o) > 0 then 1 else -1
	local steep = 0
	for k = 0, n - 1 do
		local d0, d1 = k * ds, math.min((k + 1) * ds, L)
		local cf, len = piece(d0, d1, 0)
		steep = math.max(steep, (h(d0) - h(d1)) / (d1 - d0))
		local p = part("Deck", Vector3.new(W - 0.4, 1.6, if d1 <= arc + 0.1 then len * (R + W / 2) / R + 0.15 else len + 0.15), cf * CFrame.new(0, -0.8, 0), DARK, M.Concrete, nil, F)
		p:SetAttribute("Drive", true)
		p:SetAttribute("RoadId", "mid_spiral_" .. string.lower(q.name))
	end
	for k = 0, n - 1, 2 do
		local d0, d1 = k * ds, math.min((k + 2) * ds, L)
		if d1 - d0 < 1 then
			continue
		end
		local y = h((d0 + d1) / 2)
		for _, side in { 1, -1 } do
			local cf, len = piece(d0, d1, side * W / 2)
			if (y > TOP - 3 and flatDist(cf.Position) < ROUT + 0.5) or y - foot < 1.6 then
				continue
			end
			-- where the ring or the first turn lies above, the wall ends inside that deck
			local tall = if d1 / R < math.rad(290) then 40 else math.max(2, TOP - 1 - y)
			railing(cf, len + 0.15, ox * side, tall, F)
		end
		if y - foot > 12 then
			local cf, len = piece(d0, d1, W / 2 - 1.6)
			part("UnderLight", Vector3.new(0.5, 0.2, len + 0.1), cf * CFrame.new(0, -1.7, 0), BLUE, M.Neon, GHOST, F)
		end
		if k % 12 == 6 then
			local cf = piece(d0, d1, 0)
			if q.s == 1 then
				cf *= CFrame.Angles(0, math.pi, 0)
			end
			for _, sx in { 1, -1 } do
				part("Arrow", Vector3.new(0.7, 0.06, 5), cf * CFrame.new(sx * 1.5, 0.05, 0) * CFrame.Angles(0, sx * math.rad(40), 0), rgb(240, 240, 240), M.SmoothPlastic, GHOST, F)
			end
		end
	end
	cylinder("Column", 7, G.up - 3, H + up * PY, EDGE, M.SmoothPlastic, nil, F)
	for d = math.rad(20) * R, math.rad(300) * R, math.rad(60) * R do
		local y = h(d) - 2.3
		if y - foot > 3 then
			local _, _, out = flat(d)
			local mid = H + out * ((R + 5) / 2) + up * y
			part("Arm", Vector3.new(2, 1.4, R + 5), CFrame.lookAt(mid, mid + out), EDGE, M.SmoothPlastic, nil, F)
		end
	end
	table.insert(report, ("%s: column (%.1f, %.1f), steepest %.1f %%"):format(q.name, H.X, H.Z, steep * 100))
end

-- 5. Sculpture in the middle: three twisted silver strands, one of them glows
cylinder("SculptureBase", 26, 1.4, C + up * PY, EDGE, M.Marble)
cylinder("SculptureGlow", 27, 0.3, C + up * PY, BLUE, M.Neon, GHOST)
cylinder("SculptureStep", 18, 2.4, C + up * PY, EDGE, M.Marble)
for s = 0, 2 do
	local function at(t)
		local a, r = s * 2 * math.pi / 3 + t * 1.5 * math.pi, 7.5 - 5 * math.sin(t * math.pi) + 2 * t
		return C + Vector3.new(math.cos(a) * r, PY + 2.2 + t * 44, math.sin(a) * r)
	end
	for i = 0, 27 do
		local a, b = at(i / 28), at((i + 1) / 28)
		local cf, len = CFrame.lookAt((a + b) / 2, b), (b - a).Magnitude + 0.5
		part("Strand", Vector3.new(1.5, 1.5, len), cf, SILVER, M.Metal, { CanQuery = false })
		if s == 0 then
			part("StrandGlow", Vector3.new(0.5, 1.7, len), cf, BLUE, M.Neon, GHOST)
		end
	end
end
light(part("SculptureLight", Vector3.one * 0.4, CFrame.new(C + up * (PY + 14)), WARM, M.SmoothPlastic, { Transparency = 1, CanCollide = false, CanQuery = false }), 50, 1.2)

-- 6. Curved glass walkway to the twin tower, on foot
do
	local w = D.walk
	local a, b, c = Vector3.new(w[1][1], TOP, w[1][2]), Vector3.new(w[2][1], TOP, w[2][2]), Vector3.new(w[3][1], TOP, w[3][2])
	local function at(t)
		return a:Lerp(b, t):Lerp(b:Lerp(c, t), t)
	end
	for i = 0, 15 do
		local p, q = at(i / 16), at((i + 1) / 16)
		local cf, len = CFrame.lookAt((p + q) / 2, q), (q - p).Magnitude
		part("WalkDeck", Vector3.new(9.6, 1.2, len + 0.4), cf * CFrame.new(0, -0.65, 0), PALE, M.Limestone)
		part("UnderLight", Vector3.new(0.5, 0.2, len + 0.1), cf * CFrame.new(0, -1.3, 0), BLUE, M.Neon, GHOST)
		for _, s in { -1, 1 } do
			local cutoff = if i == 0 then 1.6 else 0 -- the first piece starts on the ring's deck: its railing begins at the ring's edge
			railing(cf * CFrame.new(s * 5, 0, -cutoff / 2), len + 0.3 - cutoff, s, 12, root)
		end
	end
	for _, s in { -1.7, 1.7 } do -- no cars
		cylinder("Bollard", 0.8, 3, at(0.03) + (at(0.04) - at(0.03)).Unit:Cross(up) * s, STEEL, M.Metal)
	end
	for _, t in { 0.24, 0.84 } do
		local p = at(t)
		local g = base(p.X, p.Z)
		if workspace:Raycast(p - up * 4, up * -40, solid) then
			local hit = workspace:Raycast(p - up * 4, up * -40, solid)
			if hit.Instance:GetAttribute("Drive") then
				table.insert(blocked, ("walkway column at (%d, %d): on the road, left out"):format(p.X, p.Z))
				continue
			end
		end
		cylinder("Column", 4, p.Y - 1.2 - g, Vector3.new(p.X, g, p.Z), EDGE, M.SmoothPlastic)
	end
	local door = CFrame.lookAt(c, c - Vector3.xAxis) * CFrame.new(0, 0, 0.5)
	part("DoorFrame", Vector3.new(11, 11, 4), door * CFrame.new(0, 5.5, 1.5), STEEL, M.Metal)
	part("Door", Vector3.new(9, 9.5, 4), door * CFrame.new(0, 4.75, 1.3), WARM, M.Neon, GHOST)
end

-- 7. Trees in pale planters, lamps on the avenues
for _, t in D.trees do
	local at = Vector3.new(t[1], base(t[1], t[2]), t[2])
	if not taken("tree", CFrame.new(at), Vector3.new(9, 3, 9)) then
		cylinder("Planter", 9, 2.2, at, EDGE, M.Marble)
		cylinder("PlanterGlow", 9.5, 0.25, at, BLUE, M.Neon, GHOST)
		cylinder("Soil", 8, 0.2, at + up * 2.1, rgb(66, 92, 54), M.Grass, GHOST)
		if place("Zelkova_Tree_V3", CFrame.new(at + up * 2) * CFrame.Angles(0, t[1] * 1.7 + t[2], 0), 0.6) then
			made.trees += 1
		end
	end
end
for _, l in D.lamps do
	local at = Vector3.new(l[1], ground(l[1], l[2]), l[2])
	local cf = CFrame.lookAt(at, at + Vector3.new(l[3], 0, l[4]))
	if not taken("lamp", cf, Vector3.new(1.4, 14, 1.4)) and place("Streetlight_Single", cf) then
		made.lamps += 1
	end
end
local gone = {}
for n, c in missing do
	table.insert(gone, n .. " x" .. c)
end
local msg = ("BuildMidtown: %d of %d towers, %d trees, %d lamps, %d parts; missing: %s\nplaza at %.2f, court at %.2f, ring deck at %.2f, %d of 360 edge pieces open; aprons end above the street by: %s\n%s\nfloor more than 0.8 above the ground in front: %s\nblocked %d:\n%s"):format(
	made.buildings, #D.buildings, made.trees, made.lamps, made.parts, if #gone > 0 then table.concat(gone, ", ") else "nothing", PY, QY, TOP, openings, table.concat(aprons, ", "), table.concat(report, "\n"),
	if #steps > 0 then table.concat(steps, "; ") else "none", #blocked, table.concat(blocked, "\n"))
print(msg)
return msg

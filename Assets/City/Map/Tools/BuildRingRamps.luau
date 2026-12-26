--!nocheck
-- Two small spiral ramps beside the Scramble Ring (owner, 26 Dec 2026): one up, one down, glass on both sides, round a pale column.
-- Run in EDIT mode in CarGame_MapV2 after BuildScrambleRing. A rerun replaces the ramps. Everything taken out (a small shop and the
-- pieces of the ring's railing in the two openings) is kept in ServerStorage.RingRamps_Removed.
assert(game.PlaceId == 101347881120570, "BuildRingRamps: wrong place, only CarGame_MapV2 (101347881120570)")
local CS, store = game:GetService("CollectionService"), game:GetService("ServerStorage")
local X = workspace.City.Expressway
local ring = assert(X:FindFirstChild("ScrambleRing"), "BuildRingRamps: no ScrambleRing")

local CX, CZ, TOP, R_OUT = 1979.2, 1108.3, 75, 239
local R, W, FLAT = 34, 26, math.rad(78) * 34 -- radius of the middle line, width, level part beside the ring
local MERGE = 225 -- the ramp's middle line touches this circle of the ring
-- th: where on the ring (degrees, 0 = east, growing clockwise from above); s: 1 = up ramp, -1 = down ramp; ang: turns in degrees; e: straight end
local RAMPS = {
	{ name = "Up", s = 1, th = 144, ang = 852, e = 8 },
	{ name = "Down", s = -1, th = 212, ang = 852, e = 32 },
}
local GONE = { { "Shin_SlimShops", 1766, 932 } }
local DECK, STONE, STEEL, GLASS, WARM = Color3.fromRGB(70, 70, 76), Color3.fromRGB(222, 219, 212), Color3.fromRGB(95, 98, 104), Color3.fromRGB(170, 190, 205), Color3.fromRGB(200, 120, 70)
local M = Enum.Material
local STEP = math.rad(5)

local old = X:FindFirstChild("RingRamps")
if old then
	old:Destroy()
end
local removed = store:FindFirstChild("RingRamps_Removed")
if not removed then
	removed = Instance.new("Folder")
	removed.Name = "RingRamps_Removed"
	removed.Parent = store
end
local root = Instance.new("Folder")
root.Name = "RingRamps"
root.Parent = X
local count = 0
local function make(parent, name, size, cf, color, mat)
	local p = Instance.new("Part")
	p.Name, p.Anchored, p.Size, p.CFrame, p.Color, p.Material = name, true, size, cf, color, mat
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Parent = parent
	count += 1
	return p
end
local function rOf(p)
	return math.sqrt((p.X - CX) ^ 2 + (p.Z - CZ) ^ 2)
end

-- 1. The shop
local gone = 0
for _, g in GONE do
	for _, m in CS:GetTagged("ShinBuilding") do
		if m:IsDescendantOf(workspace) and m.Name == g[1] then
			local p = m:GetPivot().Position
			if math.abs(p.X - g[2]) < 1.5 and math.abs(p.Z - g[3]) < 1.5 then
				m.Parent = removed
				gone += 1
			end
		end
	end
end

-- 2. The openings in the ring's outer railing and crash wall
local function inOpening(p, asIs) -- asIs: the point itself, else its place on the ring's edge
	local r = rOf(p)
	local at = if asIs then r else R_OUT
	local ex, ez = CX + (p.X - CX) / r * at, CZ + (p.Z - CZ) / r * at
	for _, q in RAMPS do
		local t = math.rad(q.th)
		local hx, hz = CX + math.cos(t) * (MERGE + R), CZ + math.sin(t) * (MERGE + R)
		local d = math.sqrt((ex - hx) ^ 2 + (ez - hz) ^ 2)
		local a = q.s * (math.atan2(ez - hz, ex - hx) - t - math.pi)
		a = (a + math.pi) % (2 * math.pi) - math.pi
		if a > 0 and a < math.rad(75) and d > R - W / 2 and d < R + W / 2 - 0.5 then
			return true
		end
	end
	return false
end
local EDGE = { RailKerb = true, RailGlass = true, RailTop = true, RailPost = true, CrashWall = true, CrashLid = false, LampPost = true, LampArm = true, Lamp = true }
local cut = 0
for _, p in ring:GetChildren() do
	if EDGE[p.Name] and rOf(p.Position) > 228 then
		local len = p.Size.Z
		local n = if len > 1.5 and not string.find(p.Name, "Lamp") then math.max(1, math.ceil(len / 1.5)) else 1
		local keep, hit = {}, false
		for i = 1, n do
			local z = -len / 2 + (i - 0.5) * len / n
			local open = inOpening((p.CFrame * CFrame.new(0, 0, z)).Position)
			if p.Name == "CrashWall" then -- thick: its corners must not stand in the opening either
				for _, sx in { 0.5, -0.5 } do
					open = open or inOpening((p.CFrame * CFrame.new(sx * p.Size.X, 0, z)).Position, true)
				end
			end
			if open then
				hit = true
			else
				table.insert(keep, i)
			end
		end
		if hit then
			-- the pieces beside the opening stay: each run of kept steps becomes one shorter part
			local i = 1
			while i <= #keep do
				local j = i
				while j < #keep and keep[j + 1] == keep[j] + 1 do
					j += 1
				end
				local a, b = -len / 2 + (keep[i] - 1) * len / n, -len / 2 + keep[j] * len / n
				local q = p:Clone()
				q.Size = Vector3.new(p.Size.X, p.Size.Y, b - a)
				q.CFrame = p.CFrame * CFrame.new(0, 0, (a + b) / 2)
				q.Parent = ring
				i = j + 1
			end
			p.Parent = removed
			cut += 1
		end
	end
end

-- 3. The ramps
local report = {}
local NO_BOUNCE = PhysicalProperties.new(0.7, 0.3, 0, 1, 100)
for _, q in RAMPS do
	local F = Instance.new("Folder")
	F.Name = q.name
	F.Parent = root
	local th = math.rad(q.th)
	local H = Vector3.new(CX + math.cos(th) * (MERGE + R), 0, CZ + math.sin(th) * (MERGE + R))
	local arc = math.rad(q.ang) * R
	local L = arc + q.e
	-- point and direction on the way down; side: outwards from the column
	local function flat(d)
		local a = th + math.pi + q.s * math.min(d, arc) / R
		local out = Vector3.new(math.cos(a), 0, math.sin(a))
		local dir = Vector3.new(-math.sin(a), 0, math.cos(a)) * q.s
		return H + out * R + dir * math.max(0, d - arc), dir, out
	end
	local pe = flat(L)
	local ray = RaycastParams.new()
	ray.FilterType = Enum.RaycastFilterType.Exclude
	ray.FilterDescendantsInstances = { root, removed }
	local hit = workspace:Raycast(Vector3.new(pe.X, 34, pe.Z), Vector3.new(0, -40, 0), ray)
	local y0 = if hit then hit.Position.Y else 15.6
	assert(y0 > 13 and y0 < 18, ("BuildRingRamps: ramp %s ends on %s at height %.1f, expected the street at 15.6"):format(q.name, hit and hit.Instance:GetFullName() or "nothing", y0))
	local top, run = TOP - 0.04, L - FLAT - 4
	local function h(d)
		local t = math.clamp((d - FLAT) / run, 0, 1)
		local e = 0.07
		local f = if t < e then t * t / (2 * e) elseif t < 1 - e then t - e / 2 else 1 - e - (1 - t) ^ 2 / (2 * e)
		return top + (y0 + 0.05 - top) * f / (1 - e)
	end
	local function frame(d0, d1, off) -- the middle of a piece: -Z along the way down, off = outwards from the middle line
		local p0, _, o0 = flat(d0)
		local p1, _, o1 = flat(d1)
		local a = p0 + o0 * off + Vector3.new(0, h(d0), 0)
		local b = p1 + o1 * off + Vector3.new(0, h(d1), 0)
		return CFrame.lookAt((a + b) / 2, b), (b - a).Magnitude
	end
	local ds = STEP * R
	local n = math.ceil(L / ds)
	local ox = -q.s -- local X of a frame points outwards (+1) or to the column (-1)
	do
		local cf = frame(0, ds, 0)
		local _, _, out = flat(ds / 2)
		ox = if cf.RightVector:Dot(out) > 0 then 1 else -1
	end
	local maxGrade = 0
	for k = 0, n - 1 do
		local d0, d1 = k * ds, math.min((k + 1) * ds, L)
		local cf, len = frame(d0, d1, 0)
		maxGrade = math.max(maxGrade, (h(d0) - h(d1)) / (d1 - d0))
		local onArc = d1 <= arc + 0.1
		local p = make(F, "Deck", Vector3.new(W - 0.4, 1.6, if onArc then len * (R + W / 2) / R + 0.15 else len + 0.15), cf * CFrame.new(0, -0.8, 0), DECK, M.Concrete)
		p:SetAttribute("Drive", true)
		p:SetAttribute("RoadId", "ring_ramp_" .. string.lower(q.name))
	end
	-- Edges, two steps long: pale band, clear glass, steel rail, invisible wall
	for k = 0, n - 1, 2 do
		local d0, d1 = k * ds, math.min((k + 2) * ds, L)
		if d1 - d0 < 1 then
			continue
		end
		local y = h((d0 + d1) / 2)
		for _, side in { 1, -1 } do
			local cf, len = frame(d0, d1, side * W / 2)
			if (y > TOP - 3 and rOf(cf.Position) < R_OUT + 0.5) or y - y0 < 1.6 then
				continue
			end
			len += 0.15
			make(F, "Band", Vector3.new(0.9, 3.2, len), cf * CFrame.new(0, -0.5, 0), STONE, M.SmoothPlastic)
			local g = make(F, "RailGlass", Vector3.new(0.3, 4, len), cf * CFrame.new(0, 3.1, 0), GLASS, M.Glass)
			g.Transparency = 0.5
			g.CastShadow = false
			make(F, "RailTop", Vector3.new(0.5, 0.35, len), cf * CFrame.new(0, 5.25, 0), STEEL, M.Metal)
			local tall = if d1 < 2 * math.pi * R - 6 then 100 else 16 -- further down the next turn is above
			if y < TOP - 10 and rOf(cf.Position) < R_OUT + 6 then
				tall = math.min(tall, TOP - 3 - y) -- ends inside the ring's deck: a taller one stands invisible on the ring's road
			end
			local w = make(F, "CrashWall", Vector3.new(2, tall, len + 0.5), cf * CFrame.new(ox * side * 1.45, tall / 2 - 1, 0), STONE, M.SmoothPlastic)
			w.Transparency, w.CastShadow, w.CustomPhysicalProperties = 1, false, NO_BOUNCE
		end
		-- warm light line under the outer edge
		if y - y0 > 12 then
			local cf, len = frame(d0, d1, W / 2 - 1.6)
			local l = make(F, "UnderLight", Vector3.new(0.5, 0.2, len + 0.1), cf * CFrame.new(0, -1.7, 0), WARM, M.Neon)
			l.CanCollide, l.CanQuery, l.CanTouch, l.CastShadow = false, false, false, false
			l:SetAttribute("NeonColor", WARM)
			CS:AddTag(l, "NeonSign")
			if k % 18 == 0 then
				local s = Instance.new("SpotLight")
				s.Face, s.Angle, s.Range, s.Brightness, s.Color, s.Shadows = Enum.NormalId.Bottom, 140, 30, 1.5, Color3.fromRGB(255, 225, 180), false
				s.Parent = l
			end
		end
		-- arrows the way the cars go
		if k % 12 == 6 then
			local cf = frame(d0, d1, 0)
			if q.s == 1 then
				cf *= CFrame.Angles(0, math.pi, 0)
			end
			for _, sx in { 1, -1 } do
				local a = make(F, "Arrow", Vector3.new(0.7, 0.06, 5), cf * CFrame.new(sx * 1.5, 0.05, 0) * CFrame.Angles(0, sx * math.rad(40), 0), Color3.fromRGB(240, 240, 240), M.SmoothPlastic)
				a.CanCollide, a.CanQuery, a.CanTouch, a.CastShadow = false, false, false, false
			end
		end
	end
	-- Column and arms
	local colTop = TOP - 3
	local c = make(F, "Column", Vector3.new(colTop - y0 + 3, 8, 8), CFrame.new(H.X, (colTop + y0 - 3) / 2, H.Z) * CFrame.Angles(0, 0, math.pi / 2), STONE, M.SmoothPlastic)
	c.Shape = Enum.PartType.Cylinder
	for d = math.rad(30) * R, arc, math.rad(60) * R do
		local y = h(d) - 2.3
		if y - y0 > 3 then
			local p, dir, out = flat(d)
			local mid = H + out * ((R + 6) / 2) + Vector3.new(0, y, 0)
			make(F, "Arm", Vector3.new(2, 1.4, R + 6), CFrame.lookAt(mid, mid + out), STONE, M.SmoothPlastic)
		end
	end
	-- What still stands on the way of the cars
	local over = OverlapParams.new()
	over.FilterType = Enum.RaycastFilterType.Exclude
	over.FilterDescendantsInstances = { root, workspace.Terrain }
	local seen, list = {}, {}
	for k = 0, n - 1 do
		local cf = frame(k * ds, math.min((k + 1) * ds, L), 0)
		for _, p in workspace:GetPartBoundsInBox(cf * CFrame.new(0, 5.2, 0), Vector3.new(W + 1, 9.4, ds), over) do
			local owner = p:FindFirstAncestorWhichIsA("Model") or p
			if not seen[owner] and p.Name ~= "CrashLid" then
				seen[owner] = true
				table.insert(list, ("%s (%.0f, %.1f, %.0f)"):format(owner:GetFullName(), p.Position.X, p.Position.Y, p.Position.Z))
			end
		end
	end
	table.insert(report, ("%s: column (%.1f, %.1f), street end (%.1f, %.1f, %.1f), length %.0f, steepest %.1f %%, in the way: %s"):format(q.name, H.X, H.Z, pe.X, y0, pe.Z, L, maxGrade * 100, if #list > 0 then table.concat(list, "; ") else "nothing"))
end
local msg = ("Ring ramps: %d parts, %d of %d shops out, %d pieces of the ring's edge opened\n%s"):format(count, gone, #GONE, cut, table.concat(report, "\n"))
print(msg)
return msg

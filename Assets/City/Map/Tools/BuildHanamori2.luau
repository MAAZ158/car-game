--!nocheck
-- Hanamori II: the sakura hillside east of Kirigaoka. New hairpin road "hanazaka" from h2_1 down the slope and back to it, lookout as a meeting place, stepped stream,
-- stone stairs, picnic glade, grown forest nearly white above and deeper pink below, clean road look on h2_1, h2_2, hanamori_rd and the new road.
-- Run in EDIT mode in CarGame_MapV2. Reads ServerStorage.MapV2Data.Hanamori2 (Data/hanamori_2.json as text). A rerun replaces City.Hanamori2.
-- Built from BuildHanamoriStreets.luau with its corrections. Before: ServerStorage.Hanamori2_Terrain_before; a rerun starts from it.
-- Moved originals (rails of h2_1 at the two mouths): ServerStorage.Hanamori2_Removed.
assert(game.PlaceId == 101347881120570, "BuildHanamori2: wrong place, only CarGame_MapV2 (101347881120570)")
local SHADOW = 132206322789445 -- Contact_Shadow/Export/Contact_Shadow.png
local WATERFALL = 76800523911612 -- Lake_Light/Export/Waterfall.png
assert(WATERFALL > 0, "BuildHanamori2: fill in the id of the waterfall picture")
assert(SHADOW > 0, "BuildHanamori2: fill in the id of the shadow picture")
local CS, HS, store = game:GetService("CollectionService"), game:GetService("HttpService"), game:GetService("ServerStorage")
local M, V3, terrain = Enum.Material, Vector3.new, workspace.Terrain
local D = HS:JSONDecode(store:WaitForChild("MapV2Data"):WaitForChild("Hanamori2").Value)
local kit: any = assert(store:FindFirstChild("ForestKit"), "BuildHanamori2: run ImportForestKit first")
local city = workspace.City
local LEVEL, TOP = D.level, 400 -- LEVEL: measured again once the pond is there; -- rays start at TOP
assert(store:FindFirstChild("ForestKit_Old"), "BuildHanamori2: the new crowns are not in yet (ImportCrowns, SwapCrowns)")
kit = kit:Clone() -- crowns of the older trees wider than in the files, as in BuildForest
local function widen(m, k) -- k times as wide, as high as before, round the foot
	local foot = m:GetPivot()
	for _, p in m:GetChildren() do
		if p:IsA("BasePart") then
			local at = foot:ToObjectSpace(p.CFrame)
			local function by(axis) -- how much a part's own axis is stretched
				local a = at:VectorToWorldSpace(axis)
				return if math.abs(a.Y) > 0.7 then 1 else k
			end
			p.Size = V3(p.Size.X * by(V3(1, 0, 0)), p.Size.Y * by(V3(0, 1, 0)), p.Size.Z * by(V3(0, 0, 1)))
			p.CFrame = foot * (CFrame.new(at.X * k, at.Y, at.Z * k) * at.Rotation)
		end
	end
end
for _, m in kit:GetChildren() do
	if m.Name:find("^Sakura_Tree") then
		widen(m, if m.Name:find("_V3") then 1.2 else 1.32)
	elseif m.Name:find("^Zelkova") then
		widen(m, 1.2)
	end
end
kit:SetAttribute("ShadowPicture", "rbxassetid://" .. SHADOW)
local PETALS = M.Salt -- its colour is set by BuildForest
local old = city:FindFirstChild("Hanamori2")
if old then
	old:Destroy()
end
local root = Instance.new("Folder")
root.Name = "Hanamori2"
local lo, hi = V3(math.floor(D.box[1] / 256) * 256, 0, math.floor(D.box[2] / 256) * 256), V3(math.ceil(D.box[3] / 256) * 256, 0, math.ceil(D.box[4] / 256) * 256)

local ray = RaycastParams.new()
ray.FilterType, ray.FilterDescendantsInstances = Enum.RaycastFilterType.Include, { terrain }
local dry = RaycastParams.new()
dry.FilterType, dry.FilterDescendantsInstances, dry.IgnoreWater = Enum.RaycastFilterType.Include, { terrain }, true
local function land(x, z)
	local hit = workspace:Raycast(V3(x, TOP, z), V3(0, -TOP - 60, 0), ray)
	return hit and hit.Material ~= M.Water and hit.Position.Y or nil, hit and hit.Normal
end
local function bed(x, z) -- the ground, also under water
	local hit = workspace:Raycast(V3(x, TOP, z), V3(0, -TOP - 60, 0), dry)
	return hit and hit.Position.Y
end

-- As before the last run: the ground, and the rails that were cut for the car meet
local removed = store:FindFirstChild("Hanamori2_Removed") or Instance.new("Folder")
removed.Name, removed.Parent = "Hanamori2_Removed", store
for _, p in CS:GetTagged("Hanamori2Cut") do
	p:Destroy()
end
for _, p in removed:GetChildren() do
	local home = p:FindFirstChild("Home")
	if home then
		p.Parent = home.Value
		home:Destroy()
	end
end
local before = store:FindFirstChild("Hanamori2_Terrain_before")
if before then
	for _, q in before:GetChildren() do
		local c = q.Name:split(" ")
		terrain:PasteRegion(q, Vector3int16.new(tonumber(c[1]), tonumber(c[2]), tonumber(c[3])), true)
	end
	task.wait(0.6)
end

-- Heights of every tile of 256, and the ground before, once
local tall = {}
for x = lo.X, hi.X - 1, 256 do
	for z = lo.Z, hi.Z - 1, 256 do
		local a, c = math.huge, -math.huge
		for i = 0, 256, 16 do
			for j = 0, 256, 16 do
				local y = bed(x + i, z + j)
				if y then
					a, c = math.min(a, y), math.max(c, y)
				end
			end
		end
		if a < math.huge then
			tall[V3(x / 256, 0, z / 256)] = { math.floor((a - 28) / 4) * 4, math.ceil((c + 28) / 4) * 4 }
		end
	end
	task.wait()
end
if not before then
	local keep = Instance.new("Folder")
	for t, h in tall do
		local r = terrain:CopyRegion(Region3int16.new(Vector3int16.new(t.X * 64, h[1] / 4, t.Z * 64), Vector3int16.new(t.X * 64 + 63, h[2] / 4, t.Z * 64 + 63)))
		r.Name = ("%d %d %d"):format(t.X * 64, h[1] / 4, t.Z * 64) -- its corner, in cells
		r.Parent = keep
	end
	keep.Name = "Hanamori2_Terrain_before"
	keep.Parent = store
end

local others = OverlapParams.new()
others.FilterType, others.FilterDescendantsInstances = Enum.RaycastFilterType.Exclude, { terrain, root }
local function free(x, y, z, r) -- no road, rail, house or sign at the trunk
	return #workspace:GetPartBoundsInBox(CFrame.new(x, y + 5, z), V3(r, 12, r), others) == 0
end

local rgb, up = Color3.fromRGB, Vector3.yAxis
local function part(name, size, cf, color, mat, more, parent)
	local p = Instance.new("Part")
	p.Name, p.Anchored, p.CanTouch, p.Size, p.CFrame, p.Color, p.Material, p.CastShadow = name, true, false, size, cf, color, mat, false
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	for k, v in more or {} do
		p[k] = v
	end
	p.Parent = parent
	return p
end
local function far(p, limit)
	p:SetAttribute("FarAt", limit)
	CS:AddTag(p, "FarHide")
end
local function sub(name)
	local f = Instance.new("Folder")
	f.Name, f.Parent = name, root
	return f
end
local GHOST = { CanCollide = false, CanQuery = false }

local flat = V3(1, 0, 1)
local STEEL = rgb(120, 120, 124)
local WARM = rgb(205, 160, 112) -- as in the Hanamori forest
local LAY = CFrame.Angles(0, 0, math.pi / 2) -- a cylinder's axis is its X
local OURS = {}
for _, id in D.roads do
	OURS[id] = true
end
local function inBox(q)
	return q.X > D.box[1] and q.X < D.box[3] and q.Z > D.box[2] and q.Z < D.box[4]
end

-- 0. The hairpin road. D.road: middle line { x, z, height } every 4 studs, from the edge of h2_1 back to it
local LINE, WIDE = D.road, D.wide / 2
local NEW = Instance.new("Folder") -- under root: gone with a rerun
NEW.Name, NEW.Parent = "Hanazaka", root
root.Parent = city
for _, p in CS:GetTagged("Hanamori2Map") do -- the strips for the mini map lie in City.Roads
	p:Destroy()
end
local onH21 = RaycastParams.new()
do
	local list = {}
	for _, p in CS:GetTagged("MapV2Road") do
		if p:GetAttribute("RoadId") == "h2_1" and p.Material == M.Asphalt and p:IsDescendantOf(workspace) then
			table.insert(list, p)
		end
	end
	assert(#list > 0, "BuildHanamori2: h2_1 was not found")
	onH21.FilterType, onH21.FilterDescendantsInstances = Enum.RaycastFilterType.Include, list
end
local function h21(x, z)
	local hit = workspace:Raycast(V3(x, TOP, z), V3(0, -TOP - 60, 0), onH21)
	return hit and hit.Normal.Y > 0.9 and hit.Position.Y or nil
end
local n = #LINE
local P, SIDE = {}, {} -- points of the middle line; unit vector to the left edge
for i, q in LINE do
	P[i] = V3(q[1], q[3], q[2])
end
for i = 1, n do
	local d = ((P[math.min(n, i + 1)] - P[math.max(1, i - 1)]) * flat).Unit
	SIDE[i] = V3(-d.Z, 0, d.X)
end
-- Each mouth: the road's end takes the height and the slope of h2_1's edge and turns level over 60 studs
local mouths, ROLL = {}, {}
for i = 1, n do
	ROLL[i] = 0
end
for _, first in { true, false } do
	local i0 = if first then 1 else n
	local out = (P[i0] - P[if first then 6 else n - 5]) * flat -- towards h2_1
	out = out.Unit
	local s = SIDE[i0]
	local function reach(w) -- where h2_1 begins at w beside the middle line, 1 inside its edge
		for k = -6, 30, 0.5 do
			local q = P[i0] * flat + s * w + out * k
			local y = h21(q.X, q.Z)
			if y then
				local e = q + out
				return V3(e.X, (h21(e.X, e.Z) or y) + 0.02, e.Z)
			end
		end
		return nil
	end
	local a, b, fa, fb = reach(WIDE), reach(-WIDE), reach(WIDE + 9), reach(-WIDE - 9)
	assert(a and b and fa and fb, "BuildHanamori2: h2_1 is not beside the end of the new road at " .. tostring(P[i0]))
	local mid = (a.Y + b.Y) / 2
	assert(math.abs(mid - P[i0].Y) < 6, ("BuildHanamori2: h2_1 lies %.1f off the planned height"):format(mid - P[i0].Y))
	local shift, roll = mid - P[i0].Y, (a.Y - b.Y) / 2
	for k = 0, 20 do
		local i = if first then 1 + k else n - k
		local t = math.clamp(1 - k / 15, 0, 1)
		t = t * t * (3 - 2 * t)
		P[i] += up * shift * t
		ROLL[i] = roll * t
	end
	local seam = { a } -- h2_1 is not straight between a and b: up to 0.24 higher in the middle, a jolt of 2.0 with one straight edge
	for k = 1, 10 do
		seam[k + 1] = if k == 10 then b else assert(reach(WIDE - k * D.wide / 10), "BuildHanamori2: h2_1 has a hole beside the end of the new road")
	end
	table.insert(mouths, { a = a, b = b, seam = seam, fa = fa, fb = fb, mid = (a + b) / 2, i = if first then 5 else n - 4 })
end
local function edgeOf(i, w) -- a point of the surface, w beside the middle line
	return P[i] + SIDE[i] * w + up * ROLL[i] * w / WIDE
end
-- The surface: triangles that meet exactly. Rows: short in bends, longer on the straight
local THICK = 2
local function wedge(size, cf)
	local w = Instance.new("WedgePart")
	w.Name, w.Anchored, w.CanTouch, w.CastShadow, w.Color, w.Material = "RoadTar", true, false, false, WARM, M.Asphalt
	w.TopSurface, w.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	w.Size, w.CFrame = size, cf
	w:SetAttribute("RoadId", "hanazaka")
	CS:AddTag(w, "MapV2Road")
	w.Parent = NEW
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
	local tall_ = (a - foot).Magnitude
	if tall_ < 0.05 then
		return
	end
	local rise = (a - foot).Unit
	local N = rise:Cross(along).Unit
	if N.Y < 0 then
		N = -N
	end
	local down = N * -THICK / 2
	for _, q in { { b, 1 }, { c, -1 } } do
		local len = (foot - q[1]).Magnitude
		if len > 0.05 then
			local back = along * q[2]
			wedge(V3(THICK, tall_, len), CFrame.fromMatrix((q[1] + a) / 2 + down, rise:Cross(back), rise, back))
		end
	end
end
local rows = { 1 }
while rows[#rows] < n do
	local i = rows[#rows]
	local j = math.min(n, i + 4)
	while j > i + 2 and SIDE[i]:Dot(SIDE[j]) < math.cos(0.13) do
		j -= 1
	end
	if n - j < 2 then
		j = n
	end
	table.insert(rows, j)
end
for k = 2, #rows do
	local i, j = rows[k - 1], rows[k]
	local a, b, c, d = edgeOf(i, WIDE), edgeOf(i, -WIDE), edgeOf(j, WIDE), edgeOf(j, -WIDE)
	triangle(a, b, c)
	triangle(b, d, c)
end
for m, q in mouths do -- from the last row to h2_1, with a wider mouth
	local i0 = if m == 1 then 1 else n
	local a, b = edgeOf(i0, WIDE), edgeOf(i0, -WIDE)
	for k = 1, 10 do
		local c, d = edgeOf(i0, WIDE - (k - 1) * D.wide / 10), edgeOf(i0, WIDE - k * D.wide / 10)
		triangle(c, d, q.seam[k])
		triangle(d, q.seam[k + 1], q.seam[k])
	end
	triangle(edgeOf(q.i, WIDE), a, q.fa)
	triangle(a, q.a, q.fa)
	triangle(edgeOf(q.i, -WIDE), b, q.fb)
	triangle(b, q.b, q.fb)
end
for k = 2, #rows do -- what the mini map reads (MapService): one strip for each row, not to be seen or hit
	local a, b = P[rows[k - 1]], P[rows[k]]
	local p = part("local", V3(D.wide, 0.2, (b - a).Magnitude + 3), CFrame.lookAt((a + b) / 2 - up * 1.2, b - up * 1.2), WARM, M.SmoothPlastic, { Transparency = 1, CanCollide = false, CanQuery = false }, city.Roads)
	p:SetAttribute("RoadId", "hanazaka")
	CS:AddTag(p, "Hanamori2Map")
end

-- Openings: at the stairs { x, z } 10 wide, before the lookout 40 wide. Rails keep away from them
local LOT, MOUTH = D.lot, 20
local TAR = {}
for _, p in NEW:GetChildren() do
	table.insert(TAR, p)
end
local onNew = RaycastParams.new()
onNew.FilterType, onNew.FilterDescendantsInstances = Enum.RaycastFilterType.Include, TAR
local function hm1(x, z) -- the new road's height
	local hit = workspace:Raycast(V3(x, TOP, z), V3(0, -TOP - 60, 0), onNew)
	return hit and hit.Position.Y
end
local EDGE, LOTY -- the road's edge before the lookout; the slab's height
for z = LOT[2] - LOT[4] / 2, LOT[2] - 60, -0.5 do
	if hm1(LOT[1], z) then
		EDGE, LOTY = z, hm1(LOT[1], z)
		break
	end
end
assert(EDGE and EDGE > LOT[2] - 48, "BuildHanamori2: the new road does not pass the lookout")
local function shut(q) -- a rail stands here?
	if math.abs(q.X - LOT[1]) < MOUTH + 0.5 and math.abs(q.Z - EDGE) < 10 then
		return false
	end
	for _, o in D.openings do
		if (V3(o[1] - q.X, 0, o[2] - q.Z)).Magnitude < 5.2 then
			return false
		end
	end
	return true
end
local function rail(a, b) -- invisible wall as on the other roads; the clean look finds it by its tag
	local len, from = (b - a).Magnitude, nil
	local function make(u, v)
		if v - u > 0.6 then
			local p, q = a:Lerp(b, u / len), a:Lerp(b, v / len)
			local g = part("GuardRail", V3(0.8, 3, v - u), CFrame.lookAt((p + q) / 2, q) * CFrame.new(0, 1.5, 0), STEEL, M.Metal, { Transparency = 1 }, NEW)
			g:SetAttribute("RoadId", "hanazaka")
			CS:AddTag(g, "MapV2Road")
		end
	end
	for k = 0, math.ceil(len / 0.5) do
		local s = math.min(k * 0.5, len)
		local ok = shut(a:Lerp(b, s / len))
		if ok and not from then
			from = s
		elseif not ok and from then
			make(from, s - 0.5)
			from = nil
		end
	end
	if from then
		make(from, len)
	end
end
for _, w in { WIDE + 0.6, -WIDE - 0.6 } do
	local last
	for _, i in rows do
		if i >= mouths[1].i and i <= mouths[2].i then
			local q = edgeOf(i, w)
			if last then
				rail(last, q)
			else
				rail(if w > 0 then mouths[1].fa else mouths[1].fb, q)
			end
			last = q
		end
	end
	rail(last, if w > 0 then mouths[2].fa else mouths[2].fb)
end
-- h2_1's own rails open at the two mouths
for _, m in mouths do
	local wide_ = ((m.fa - m.fb) * flat).Magnitude / 2 + 0.3
	for _, p in CS:GetTagged("MapV2Road") do
		if (p.Name == "GuardRail" or p.Name == "WallRail") and p:GetAttribute("RoadId") ~= "hanazaka" and p:IsDescendantOf(workspace) and ((p.Position - m.mid) * flat).Magnitude < math.max(p.Size.X, p.Size.Z) / 2 + wide_ + 3 then
			local wide = p.Size.X > p.Size.Z
			local len = if wide then p.Size.X else p.Size.Z
			local function at(s)
				return p.CFrame * (if wide then CFrame.new(s, 0, 0) else CFrame.new(0, 0, s))
			end
			local along = ((m.fa - m.fb) * flat).Unit
			local runs, from = {}, nil
			for k = 0, math.ceil(len / 0.5) do
				local s = math.min(-len / 2 + k * 0.5, len / 2)
				local q = (at(s).Position - m.mid) * flat
				local u = q:Dot(along)
				local out = math.abs(u) > wide_ or (q - along * u).Magnitude > 7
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
						CS:AddTag(c, "Hanamori2Cut")
						c.Parent = p.Parent
					end
				end
				local home = Instance.new("ObjectValue")
				home.Name, home.Value = "Home", p.Parent
				home.Parent = p
				p.Parent = removed
			end
		end
	end
end

-- 0. The ground: under and beside the new road, soft mounds by noise, the basins of the stream, level ground under the lookout.
-- Measured at the drift track: the surface lies 2 above the filled height, so it is filled 2 lower. Water is filled to its level
local MO = D.mounds
local weight, blocked = {}, 0
for j, row in MO.rows do
	weight[j] = {}
	for i = 1, #row do
		-- fades out over 32 towards the edge of the area: else the mounds end there in a step of up to 3
		local x, z = D.box[1] + (i - 0.5) * MO.cell, D.box[2] + (j - 0.5) * MO.cell
		local edge = math.min(x - D.box[1], D.box[3] - x, z - D.box[2], D.box[4] - z)
		weight[j][i] = tonumber(row:sub(i, i)) / 9 * math.clamp((edge - 4) / 32, 0, 1)
	end
end
do -- something built that the data does not know: no mound there, and less and less towards it
	local solid = {}
	for j, row in weight do
		for i, w in row do
			if w > 0 then
				local x, z = D.box[1] + (i - 0.5) * MO.cell, D.box[2] + (j - 0.5) * MO.cell
				if #workspace:GetPartBoundsInBox(CFrame.new(x, (bed(x, z) or 0) + 8, z), V3(MO.cell, 40, MO.cell), others) > 0 then
					table.insert(solid, { i, j })
				end
			end
		end
		if j % 12 == 0 then
			task.wait()
		end
	end
	blocked = #solid
	for _, q in solid do
		for dj = -5, 5 do
			for di = -5, 5 do
				local row = weight[q[2] + dj]
				if row and row[q[1] + di] then
					row[q[1] + di] = math.min(row[q[1] + di], math.max(0, math.sqrt(di * di + dj * dj) - 1) / 5)
				end
			end
		end
	end
end
local function mound(x, z)
	local u, v = (x - D.box[1]) / MO.cell - 0.5, (z - D.box[2]) / MO.cell - 0.5
	local i, j = math.floor(u), math.floor(v)
	local function g(a, b)
		return weight[b + 1] and weight[b + 1][a + 1] or 0
	end
	local fx, fz = u - i, v - j
	local w = (g(i, j) * (1 - fx) + g(i + 1, j) * fx) * (1 - fz) + (g(i, j + 1) * (1 - fx) + g(i + 1, j + 1) * fx) * fz
	return if w <= 0 then 0 else MO.height * w * math.clamp(0.5 + 0.95 * math.noise(x / 47, z / 47, 3) + 0.4 * math.noise(x / 18, z / 18, 8), 0, 1)
end
local near = {} -- the road's points, by squares of 64
for i = 1, n - 1, 2 do
	local q = P[i]
	for dx = -1, 1 do
		for dz = -1, 1 do
			local k = (q.X // 64 + dx) * 1000 + q.Z // 64 + dz
			near[k] = near[k] or {}
			table.insert(near[k], i)
		end
	end
end
local function beside(x, z) -- distance to the middle line, and the road's height there; between two bends a mean of both
	local best, sum, all = math.huge, 0, 0
	for _, i in near[(x // 64) * 1000 + z // 64] or {} do
		local a, b = P[i], P[math.min(n, i + 2)]
		local ab = (b - a) * flat
		local t = math.clamp(((V3(x, 0, z) - a * flat):Dot(ab)) / ab:Dot(ab), 0, 1)
		local d = (V3(x, 0, z) - a * flat - ab * t).Magnitude
		local w = 1 / math.max(d, 1) ^ 6
		local s = SIDE[i]
		local side = math.clamp((V3(x, 0, z) - a * flat):Dot(s) / WIDE, -1, 1)
		best, sum, all = math.min(best, d), sum + w * (a.Y + (b.Y - a.Y) * t + ROLL[i] * side), all + w
	end
	return best, if all > 0 then sum / all else 0
end
local function basin(x, z) -- distance to the shore of the nearest basin (positive on land) and its water level
	local best, level = math.huge, 0
	for _, q in D.basins do
		local dx, dz = (x - q[1]) / q[3], (z - q[2]) / q[4]
		local r = math.sqrt(dx * dx + dz * dz)
		local s = (r - 1) * (if r > 0.01 then math.sqrt((x - q[1]) ^ 2 + (z - q[2]) ^ 2) / r else q[4]) + 1.1 * math.noise(x / 7, z / 7, 12)
		if s < best then
			best, level = s, q[5]
		end
	end
	return best, level
end
local onOther = RaycastParams.new() -- the ground under all other roads stays as it is
do
	local list = {}
	for _, p in CS:GetTagged("MapV2Road") do
		if p:GetAttribute("RoadId") ~= "hanazaka" and p:IsDescendantOf(workspace) then
			table.insert(list, p)
		end
	end
	onOther.FilterType, onOther.FilterDescendantsInstances = Enum.RaycastFilterType.Include, list
end
local shaped, steps = 0, 0
do
	for t, h in tall do
		local region = Region3.new(V3(t.X * 256, h[1], t.Z * 256), V3(t.X * 256 + 256, h[2], t.Z * 256 + 256))
		local set = {}
		for ix = 1, 64 do
			for iz = 1, 64 do
				local x, z = t.X * 256 + ix * 4 - 2, t.Z * 256 + iz * 4 - 2
				local now = inBox(V3(x, 0, z)) and not workspace:Raycast(V3(x, TOP, z), V3(0, -TOP - 60, 0), onOther) and bed(x, z)
				if now then
					local y = now + mound(x, z)
					local s, level = basin(x, z)
					if s < 16 then
						y = if s < 0 then level - 0.5 - 2.4 * (1 - math.exp(s / 4)) elseif s < 4 then level + 0.6 + s * 0.12 else y + (level + 1.1 - y) * (1 - math.clamp((s - 4) / 12, 0, 1))
					end
					local d = V3(math.max(math.abs(x - LOT[1]) - LOT[3] / 2, 0), 0, math.max(math.abs(z - LOT[2]) - LOT[4] / 2, 0)).Magnitude
					if d < 18 then
						local k = math.clamp((d - 3) / 15, 0, 1)
						y = if d < 1 then LOTY - 1 else (LOTY - 0.25) * (1 - k) + y * k
					end
					local e, ry = beside(x, z)
					if e < 80 then
						local reach = math.clamp(math.abs(ry - y) * 2.4, 14, 46) -- cuts and banks about 1 to 2.4
						if e < WIDE - 1 then
							y = ry - 1.3
						elseif e < WIDE + 6 then
							y = ry - 0.35
						elseif e < WIDE + 6 + reach then
							local k = (e - WIDE - 6) / reach
							k = k * k * (3 - 2 * k)
							y = (ry - 0.35) * (1 - k) + y * k
						end
					end
					if s >= 0 and s < 6 and e > WIDE + 2 then -- no bank cuts through a basin's rim
						y = math.max(y, level + 0.7)
					end
					local tar = e < 60 and hm1(x, z)
					if tar then
						y = math.min(y, tar - 1.3) -- also under the wide mouths
					end
					local water = s < 2.5 and y < level + 0.75
					if math.abs(y - now) > 0.15 or water then
						table.insert(set, { ix, iz, y, water, level })
					end
				end
			end
		end
		if #set > 0 then
			local vox = terrain:ReadVoxelChannels(region, 4, { "SolidMaterial", "SolidOccupancy", "LiquidOccupancy" })
			local mats, occ, liquid = vox.SolidMaterial, vox.SolidOccupancy, vox.LiquidOccupancy
			for _, c in set do
				local fill = c[3] - 2
				for iy = 1, (h[2] - h[1]) // 4 do
					local y0 = h[1] + (iy - 1) * 4
					local o = math.clamp((fill - y0) / 4, 0, 1)
					local m = mats[c[1]][iy][c[2]]
					occ[c[1]][iy][c[2]] = o
					if o == 0 then
						m = M.Air
					elseif c[4] and fill - y0 < 8 then -- stony bed
						m = if c[3] < c[5] - 0.3 then M.Slate else M.Ground
					elseif m == M.Air or m == M.Grass and fill - y0 < 8 then
						m = M.LeafyGrass
					end
					mats[c[1]][iy][c[2]] = m
					liquid[c[1]][iy][c[2]] = if c[4] and o < 1 then math.clamp((c[5] - y0) / 4, 0, 1) else 0
				end
			end
			terrain:WriteVoxelChannels(region, 4, { SolidMaterial = mats, SolidOccupancy = occ, LiquidOccupancy = liquid })
			shaped += #set
		end
		task.wait()
	end
	task.wait(0.6) -- raycasts see changed ground only some frames later
end
local pools = {}
for _, q in D.basins do -- the water as it really lies
	local hit = workspace:Raycast(V3(q[1], TOP, q[2]), V3(0, -TOP - 60, 0), ray)
	q[6] = if hit and hit.Material == M.Water then hit.Position.Y else q[5]
	table.insert(pools, if hit and hit.Material == M.Water then ("%.1f"):format(q[6]) else "DRY")
end

-- 0b. Posts and chains. A line of posts from a to b (feet); neighbours share a post
local chains, posts = sub("Chains"), {}
local BLACK, IRON, STONE = rgb(26, 26, 30), rgb(92, 92, 98), rgb(150, 146, 140)
local function post(at)
	local key = V3(math.floor(at.X / 3 + 0.5), 0, math.floor(at.Z / 3 + 0.5))
	for dx = -1, 1 do
		for dz = -1, 1 do
			local q = posts[key + V3(dx, 0, dz)]
			if q and (q - at).Magnitude < 3 then
				return
			end
		end
	end
	posts[key] = at
	far(part("Post", V3(3.5, 0.85, 0.85), CFrame.new(at + up * 1.75) * LAY, BLACK, M.SmoothPlastic, { Shape = Enum.PartType.Cylinder, CanCollide = false }, chains), 420)
	far(part("PostCap", V3(1.15, 1.15, 1.15), CFrame.new(at + up * 3.7), BLACK, M.SmoothPlastic, { Shape = Enum.PartType.Ball, CanCollide = false, CanQuery = false }, chains), 420)
end
local function fence(a, b)
	local k = math.max(1, math.floor((b - a).Magnitude / 11.5 + 0.5))
	for i = 0, k do
		local p = a:Lerp(b, i / k)
		post(p)
		if i > 0 then
			local o, last = a:Lerp(b, (i - 1) / k), nil
			for _, c in { { 0, 0 }, { 0.28, 0.85 }, { 0.72, 0.85 }, { 1, 0 } } do
				local q = o:Lerp(p, c[1]) + up * (3 - c[2])
				if last then
					far(part("Chain", V3(0.2, 0.2, (q - last).Magnitude + 0.06), CFrame.lookAt((last + q) / 2, q), IRON, M.Metal, GHOST, chains), 300)
				end
				last = q
			end
		end
	end
end
local function litter(picture, size, cf, parent, tile) -- petals on something flat: a see-through part with a picture on top
	local id = kit:GetAttribute(picture)
	if id then
		local p = part("PetalLitter", size, cf, rgb(255, 255, 255), M.SmoothPlastic, { CanCollide = false, CanQuery = false, Transparency = 1 }, parent)
		local t = Instance.new(if tile then "Texture" else "Decal")
		t.Face, t.Texture = Enum.NormalId.Top, id
		if tile then
			t.StudsPerTileU, t.StudsPerTileV = tile, tile
		end
		t.Parent = p
		return p
	end
	return nil
end
local BANDS = { { "ScatterPicture", 1.5, 4.5, 18 }, { "FewPicture", 4.5, 11, 22 }, { "RarePicture", 11, 21, 26 } } -- from, to: studs from the chain; no hard line
local function petalsOn(len, foot, inward, parent, lift)
	for _, b in BANDS do
		litter(b[1], V3(b[3] - b[2], 0.1, len), foot * CFrame.new(inward * (b[2] + b[3]) / 2, 0.06 + lift, 0), parent, b[4])
	end
end

-- 0a. A turning circle at the abrupt end of a street. C: middle, outer edge, island, direction back along the road
local pads, grades = {}, {}
local function circle(C)
	local ring = sub("Circle_" .. C.road)
	local CX, CZ, CR, CI = C.x, C.z, C.outer, C.island
	local MID = V3(CX, 0, CZ)
	local endParts, ends = {}, {}
	for _, p in CS:GetTagged("MapV2Road") do
		if p:GetAttribute("RoadId") == C.road and (p.Position * flat - MID).Magnitude < 230 then
			if p.Name == "TurnaroundPad" then
				p.Parent = removed -- the old, flat and smaller one
			elseif p.Name == "GuardRail" then
				table.insert(ends, p)
			else
				table.insert(endParts, p)
			end
		end
	end
	assert(#endParts > 0, "BuildHanamori2: no parts of " .. C.road .. " near its end")
	local onRoad = RaycastParams.new()
	onRoad.FilterType, onRoad.FilterDescendantsInstances = Enum.RaycastFilterType.Include, endParts
	local BACK = V3(C.back[1], 0, C.back[2]) -- from its end back along the road
	local samples = {}
	for d = 2, 78, 4 do
		for _, o in { -14, 0, 14 } do
			local q = MID + BACK * d + V3(-BACK.Z, 0, BACK.X) * o
			local hit = workspace:Raycast(V3(q.X, TOP, q.Z), V3(0, -TOP - 60, 0), onRoad)
			if hit then
				table.insert(samples, { d, hit.Position.Y })
			end
		end
	end
	assert(#samples > 20, "BuildHanamori2: the end of " .. C.road .. " lies elsewhere")
	local n, sd, sy, sdd, sdy = #samples, 0, 0, 0, 0
	for _, q in samples do
		sd, sy, sdd, sdy = sd + q[1], sy + q[2], sdd + q[1] ^ 2, sdy + q[1] * q[2]
	end
	local grade = (n * sdy - sd * sy) / (n * sdd - sd * sd)
	local height = (sy - grade * sd) / n
	local over = 0 -- the disc covers the road's last piece
	for _, q in samples do
		over = math.max(over, q[2] - (height + grade * q[1]))
	end
	height += over + 0.03
	local function disc(x, z) -- height of the circle's surface
		return height + grade * (V3(x, 0, z) - MID):Dot(BACK)
	end
	local rise = (BACK + up * grade).Unit
	local normal = rise:Cross(up):Cross(rise).Unit
	local PLANE = CFrame.fromMatrix(V3(CX, height, CZ), rise, normal) -- its Y is the surface's normal
	part("CirclePad", V3(2, 2 * CR, 2 * CR), PLANE * CFrame.new(0, -1, 0) * LAY, WARM, M.Asphalt, { Shape = Enum.PartType.Cylinder }, ring)

	-- its ground: 1.2 under the disc, level with it just outside, then back to what was there
	do
		local x0, z0 = math.floor((CX - 120) / 4) * 4, math.floor((CZ - 120) / 4) * 4
		local low = math.floor((height - 32) / 4) * 4
		local region = Region3.new(V3(x0, low, z0), V3(x0 + 240, low + 64, z0 + 240))
		local want = {} -- column = height of the ground; set = what goes into the terrain, corrected until the ground really lies there
		for ix = 1, 60 do
			for iz = 1, 60 do
				local x, z = x0 + ix * 4 - 2, z0 + iz * 4 - 2
				local d = (V3(x, 0, z) - MID).Magnitude
				local way = MID + BACK * math.clamp((V3(x, 0, z) - MID):Dot(BACK), 0, 200)
				local road = (V3(x, 0, z) - way).Magnitude < 36 and d > CR - 6 -- where the road comes in the ground is right already
				if d < CR + 32 and not road then
					local k = math.clamp((d - CR - 5) / 24, 0, 1)
					local y = if d < CR then disc(x, z) - 1.2 else (disc(x, z) - 0.1) * (1 - k) + (land(x, z) or disc(x, z)) * k
					want[V3(ix, 0, iz)] = { x, z, y, y }
				end
			end
		end
		for pass = 1, 5 do
			local mats, occ = terrain:ReadVoxels(region, 4)
			for c, q in want do
				for iy = 1, 16 do
					local o = math.clamp((q[4] - low - (iy - 1) * 4) / 4, 0, 1)
					occ[c.X][iy][c.Z] = o
					if o == 0 then
						mats[c.X][iy][c.Z] = M.Air
					elseif mats[c.X][iy][c.Z] == M.Air or mats[c.X][iy][c.Z] == M.Grass then -- Grass grows blades, which stood through the edge
						mats[c.X][iy][c.Z] = M.LeafyGrass
					end
				end
			end
			terrain:WriteVoxels(region, 4, mats, occ)
			task.wait(0.4) -- raycasts see changed ground only some frames later
			for _, q in want do
				local y = land(q[1], q[2])
				q[4] += if y then math.clamp((q[3] - y) * 0.8, -2, 2) else 0
			end
		end
	end
	for _, p in ends do -- the road's rails end at the circle
		local cf = p:GetAttribute("ForestCF") or p.CFrame
		local size = p:GetAttribute("ForestSize") or p.Size
		p:SetAttribute("ForestCF", cf)
		p:SetAttribute("ForestSize", size)
		local from, to
		for z = -size.Z / 2, size.Z / 2, 0.5 do
			if ((cf * CFrame.new(0, 0, z)).Position * flat - MID).Magnitude > CR + 1.5 then
				from, to = from or z, z
			end
		end
		if not from or to - from < 2 then
			p.Parent = removed
		elseif to - from < size.Z - 1 then
			p.Size, p.CFrame = V3(size.X, size.Y, to - from), cf * CFrame.new(0, 0, (from + to) / 2)
		end
	end
	local function round(r, a, h) -- a point over the disc
		local x, z = CX + r * math.cos(a), CZ + r * math.sin(a)
		return V3(x, disc(x, z) + h, z)
	end
	local mouth = math.atan2(BACK.Z, BACK.X)
	local free0, N = math.asin(29 / (CR + 1)), 34 -- the road's mouth stays open
	for i = 0, N - 1 do
		local a = mouth + free0 + (2 * math.pi - 2 * free0) * i / N
		local b = mouth + free0 + (2 * math.pi - 2 * free0) * (i + 1) / N
		local p, q = round(CR + 0.8, a, 0), round(CR + 0.8, b, 0)
		fence(p, q)
		local cf = CFrame.lookAt((p + q) / 2, q)
		part("StoneEdge", V3(3, 0.7, (q - p).Magnitude + 0.25), cf * CFrame.new(0, -0.23, 0), STONE, M.Concrete, nil, ring)
		part("CircleWall", V3(0.8, 9, (q - p).Magnitude + 0.2), cf * CFrame.new(0, 4.5, 0), STONE, M.SmoothPlastic, { Transparency = 1 }, ring)
		local inward = if cf.RightVector:Dot(MID - cf.Position * flat) > 0 then 1 else -1
		petalsOn((q - p).Magnitude * 0.9, cf, inward, ring, i % 2 * 0.02)
	end
	for i = 0, 39 do -- the island's stone rim, low enough to sit on
		local a, b = i / 40 * 2 * math.pi, (i + 1) / 40 * 2 * math.pi
		local p, q = round(CI - 1.1, a, 0), round(CI - 1.1, b, 0)
		local k = 142 + i * 7 % 16
		part("IslandRim", V3(2.2, 2.6, (q - p).Magnitude + 0.3), CFrame.lookAt((p + q) / 2, q) * CFrame.new(0, 0.7 + i % 2 * 0.02, 0), rgb(k, k - 4, k - 11), M.Slate, { CastShadow = true }, ring)
	end
	part("IslandGrass", V3(2.4, 2 * CI - 3, 2 * CI - 3), PLANE * CFrame.new(0, 0.5, 0) * LAY, rgb(104, 128, 66), M.Grass, { Shape = Enum.PartType.Cylinder }, ring)
	litter("PatchPicture", V3(1.7 * CI, 0.1, 1.7 * CI), PLANE * CFrame.new(0, 1.74, 0), ring)
	table.insert(pads, ring.CirclePad)
	table.insert(grades, ("%s %.4f, %.2f over the road"):format(C.road, grade, over + 0.03))
	-- what stands in the middle
	local stone = Random.new(CX)
	for i = 1, 8 do
		local src = kit:FindFirstChild("Shore_Rocks_V" .. (i % 3 + 1))
		if src then
			local m = src:Clone()
			m:ScaleTo(src:GetScale() * stone:NextNumber(0.35, 0.7))
			m:PivotTo(CFrame.new(round(stone:NextNumber(9, CI - 6), i * 0.79 + stone:NextNumber(-0.2, 0.2), 1.3)) * CFrame.Angles(0, i * 2.4, 0))
			m.Parent = ring
		end
	end
	local kiri = store:FindFirstChild("KiriKit")
	if C.kind == "pine" then
		local src = kiri and kiri:FindFirstChild("Pine_Tree") or kit:FindFirstChild("Pine_Tree_V1_LOD")
		local m = src:Clone()
		m:ScaleTo(src:GetScale() * 1.7)
		m:PivotTo(CFrame.new(round(0, 0, 0.9)) * CFrame.Angles(0.05, 0.7, 0))
		m.Parent = ring
	else -- an old stone lantern, from below: foot, post, table, light, roof, ball
		local k, mid = 1.5, CFrame.new(round(0, 0, 1.6)) * CFrame.Angles(0, 0.35, 0)
		local grey = rgb(136, 134, 126)
		for _, q in { { 7, 1.6, 7, 0.8 }, { 5.4, 1, 5.4, 2.1 }, { 2.4, 7, 2.4, 6.1 }, { 5.6, 1.2, 5.6, 10.2 }, { 7.6, 0.9, 7.6, 14.9 }, { 5.6, 0.9, 5.6, 15.8 }, { 3.2, 0.9, 3.2, 16.7 } } do
			part("Lantern", V3(q[1], q[2], q[3]) * k, mid * CFrame.new(0, q[4] * k, 0), grey, M.Slate, { CastShadow = true }, ring)
		end
		part("LanternTop", V3(1.8, 1.8, 1.8) * k, mid * CFrame.new(0, 17.9 * k, 0), grey, M.Slate, { Shape = Enum.PartType.Ball }, ring)
		for _, s in { { 1, 1 }, { 1, -1 }, { -1, 1 }, { -1, -1 } } do
			part("Lantern", V3(0.8, 3.7, 0.8) * k, mid * CFrame.new(s[1] * 1.8 * k, 12.6 * k, s[2] * 1.8 * k), grey, M.Slate, nil, ring)
		end
		local p = part("LanternLight", V3(3, 3.2, 3) * k, mid * CFrame.new(0, 12.6 * k, 0), rgb(255, 204, 136), M.Neon, GHOST, ring)
		p:SetAttribute("NeonColor", p.Color)
		local l = Instance.new("PointLight")
		l.Range, l.Brightness, l.Color, l.Shadows, l.Parent = 40, 0.7, rgb(255, 190, 118), false, p
		CS:AddTag(p, "StreetLight")
	end
end
for _, C in D.circles do
	circle(C)
end

-- 0c. The clean look (owner, 29 Dec): warm road, stone edge, posts and chains, petals, a thin middle line, on the streets of the region.
-- Rails: those of our roads, and any other rail that stands at the edge of our asphalt (corners at the mouths)
local edge, rails, painted_ = sub("RoadSides"), 0, 0
local asphalt, sides, maybe = {}, {}, {}
for _, p in CS:GetTagged("MapV2Road") do
	if p:IsDescendantOf(workspace) and inBox(p.Position) then
		local ours = OURS[p:GetAttribute("RoadId") or ""]
		if p.Name == "GuardRail" or p.Name == "WallRail" then
			if ours then
				table.insert(sides, p)
			elseif p:GetAttribute("ForestRail") == nil or p:GetAttribute("ForestBy") == "Hanamori2" then -- the highway's rails have their chains already
				table.insert(maybe, p)
			end
		elseif ours and p.Material == M.Asphalt then
			p:SetAttribute("ForestColor", p:GetAttribute("ForestColor") or p.Color)
			p.Color = WARM
			painted_ += 1
			table.insert(asphalt, p)
		end
	end
end
assert(#sides > 0 and painted_ > 0, "BuildHanamori2: the rails or slabs of the Hanamori streets were not found")
local onAsphalt = RaycastParams.new()
onAsphalt.FilterType, onAsphalt.FilterDescendantsInstances = Enum.RaycastFilterType.Include, asphalt
local function paved(at) -- asphalt of ours here, about as high as at?
	local hit = workspace:Raycast(at + up * 4, V3(0, -8, 0), onAsphalt)
	return hit ~= nil and math.abs(hit.Position.Y - at.Y) < 1
end
for _, p in maybe do
	local foot = p.CFrame * CFrame.new(0, -p.Size.Y / 2, 0)
	local wide = p.Size.X > p.Size.Z
	for _, s in { 4, -4 } do
		if paved((foot * (if wide then CFrame.new(0, 0, s) else CFrame.new(s, 0, 0))).Position) then
			table.insert(sides, p)
			break
		end
	end
end
for _, p in sides do
	p:SetAttribute("ForestRail", p:GetAttribute("ForestRail") or p.Transparency)
	p:SetAttribute("ForestBy", "Hanamori2")
	p.Transparency, p.CastShadow = 1, false
	local cf, len = p.CFrame, p.Size.Z
	if p.Size.X > p.Size.Z then -- rails round a turning pad lie the other way
		cf, len = cf * CFrame.Angles(0, math.pi / 2, 0), p.Size.X
	end
	local foot = cf * CFrame.new(0, -p.Size.Y / 2, 0)
	fence((foot * CFrame.new(0, 0, len / 2)).Position, (foot * CFrame.new(0, 0, -len / 2)).Position)
	local inward = if paved((foot * CFrame.new(5, 0, 0)).Position) then 1 elseif paved((foot * CFrame.new(-5, 0, 0)).Position) then -1 else 0
	part("ChainWall", V3(0.8, 9, len + 0.05), foot * CFrame.new(0, 4.5, 0), STONE, M.SmoothPlastic, { Transparency = 1, CanQuery = false }, edge) -- a car climbs over the rail alone (3 high)
	if inward ~= 0 then -- not on top of a wall
		part("StoneEdge", V3(3, 0.7, len + 0.05), foot * CFrame.new(0, -0.23, 0), STONE, M.Concrete, nil, edge)
		petalsOn(len, foot, inward, edge, 0)
	end
	rails += 1
end
for _, l in D.lines do -- { x, z, x, z }: a thin, worn middle line
	local a = workspace:Raycast(V3(l[1], TOP, l[2]), V3(0, -TOP - 60, 0), onAsphalt)
	local b = workspace:Raycast(V3(l[3], TOP, l[4]), V3(0, -TOP - 60, 0), onAsphalt)
	if a and b and math.abs(a.Position.Y - b.Position.Y) < 1.5 then
		far(part("RoadLine", V3(0.6, 0.1, 10), CFrame.lookAt((a.Position + b.Position) / 2, b.Position) * CFrame.new(0, 0.01, 0), rgb(214, 206, 198), M.SmoothPlastic, GHOST, edge), 600)
	end
end

-- 1. Trees { x, z, kind, size, turn, lean, lean towards, tint, near a road, first rows }
local KIND = { "Sakura_Tree_B_V1", "Sakura_Tree_B_V2", "Sakura_Tree_B_V3", "Cedar_Tree_V2", "Zelkova_Tree_V1", "Sakura_Fractal_V1", "Sakura_Fractal_V2", "Sakura_Fractal_V3", "Pine_Tree_V1" }
local function cherry(kind)
	return kind <= 3 or kind >= 6 and kind <= 8
end
local count, skipped, swaps, missing, taken = 0, 0, 0, {}, {}
local folders = {}
local function folder(x, z) -- small folders: easier to look through, and Studio stays quick
	local n = ("%d_%d"):format(math.floor(x / 512), math.floor(z / 256))
	if not folders[n] then
		local f = Instance.new("Folder")
		f.Name, f.Parent = n, root
		folders[n] = f
	end
	return folders[n]
end
-- One model of a tree. A tree beside a road is there twice: "Near" in full detail, "Far" the light one; TreeSwap.client.luau shows one of them
local function stand(name, cf, size, limit, shade, parent)
	local src = kit:FindFirstChild(name)
	if not src then
		missing[name] = (missing[name] or 0) + 1
		return nil
	end
	local m = src:Clone()
	m:ScaleTo(src:GetScale() * size)
	m:PivotTo(cf)
	for _, p in m:GetChildren() do
		if p:IsA("BasePart") then
			if limit then
				far(p, if p.Name == "Trunk" or p.Name == "Branches" then limit * 0.8 else limit)
			end
			p.CastShadow = p.Name ~= "Branches" and shade
			if p.Name == "Trunk" then
				p.CanCollide = size > 0.5 -- a car drives over a sapling
			end
		end
	end
	m.Parent = parent
	return m
end
local function pair(name, tint, cf, size, limit, parent)
	local m = Instance.new("Model")
	m.Name = "Tree"
	local near, light = stand(name .. tint, cf, size, nil, true, m), stand(name .. "_LOD" .. tint, cf, size, nil, false, m)
	if near and light then
		near.Name, light.Name = "Near", "Far"
		for _, p in light:GetChildren() do
			if p:IsA("BasePart") then
				p.CanCollide, p.CanQuery = false, false -- the near one has the trunk to hit
			end
		end
		m.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
		m:SetAttribute("Foot", cf.Position)
		m:SetAttribute("SwapAt", 210 + 45 * size)
		m:SetAttribute("FarAt", limit)
		CS:AddTag(m, "TreeSwap")
		swaps += 1
	end
	m.Parent = parent
	return m
end
local patchRng = Random.new(11)
local shades = 0
local function shade(parent, x, z, r) -- darker ground where a trunk or a rock stands on it (point 4)
	local function g(dx, dz)
		return V3(x + dx, bed(x + dx, z + dz) or 0, z + dz)
	end
	local k = r * 0.45
	local ax, az = (g(k, 0) - g(-k, 0)).Unit, (g(0, k) - g(0, -k)).Unit
	local n = az:Cross(ax).Unit
	local mid = (g(k, 0) + g(-k, 0) + g(0, k) + g(0, -k)) / 4
	if n.Y > 0.9 and mid.Y > LEVEL + 0.3 and not workspace:Raycast(mid + up * 8, V3(0, -16, 0), onAsphalt) then
		local p = litter("ShadowPicture", V3(2 * r, 0.1, 2 * r), CFrame.fromMatrix(mid + n * 0.4, ax, n) * CFrame.Angles(0, patchRng:NextNumber(0, 6.28), 0), parent)
		if p then
			p.Name = "ContactShadow"
			shades += 1
			return p
		end
	end
	return nil
end
local function patch(m, x, y, z, size) -- fallen petals under a roadside tree, on the grass only
	local near = m:FindFirstChild("Near")
	local r = 17 * math.min(size, 1.5)
	while near and r > 5 do
		local clear = true
		for a = 0, 7 do
			local q = V3(x + r * math.cos(a * math.pi / 4), y + 6, z + r * math.sin(a * math.pi / 4))
			clear = clear and not workspace:Raycast(q, V3(0, -14, 0), onAsphalt)
		end
		if clear then
			break
		end
		r -= 2
	end
	-- lies on four points of the ground
	local function g(dx, dz)
		return V3(x + dx, land(x + dx, z + dz) or y, z + dz)
	end
	while near and r > 5 do
		local k = r * 0.6
		local ax, az = (g(k, 0) - g(-k, 0)).Unit, (g(0, k) - g(0, -k)).Unit
		local n = az:Cross(ax).Unit
		local mid = (g(k, 0) + g(-k, 0) + g(0, k) + g(0, -k)) / 4
		local cf = CFrame.fromMatrix(mid + n * patchRng:NextNumber(0.16, 0.36), ax, n)
		local off, all = 0, 0 -- spots where the ground hides it or lies far below, as on a bank
		for dx = -0.8, 0.8, 0.4 do
			for dz = -0.8, 0.8, 0.4 do
				if dx * dx + dz * dz < 0.75 then
					local q = cf * V3(dx * r, 0.05, dz * r)
					local d = q.Y - (land(q.X, q.Z) or q.Y)
					off, all = off + (if d < 0 or d > 1 then 1 else 0), all + 1
				end
			end
		end
		if n.Y > 0.93 and off <= all * 0.25 then
			litter("PatchPicture", V3(2 * r, 0.1, 2 * r), cf * CFrame.Angles(0, patchRng:NextInteger(0, 3) * math.pi / 2, 0), near)
			break
		end
		r -= 2
	end
end
-- The low points of every crown, seen from its foot at size 1: so that no branch hangs lower than CLEAR over the lanes
local CLEAR, crowns = 14, {}
for _, m in kit:GetChildren() do
	if m:FindFirstChild("Trunk") then
		local cell, list = {}, {}
		for _, p in m:GetChildren() do
			if p:IsA("MeshPart") and p.Name ~= "Trunk" then
				local mesh = game:GetService("AssetService"):CreateEditableMeshAsync(p.MeshContent)
				local a, b, all = V3(1, 1, 1) * 1e9, V3(1, 1, 1) * -1e9, {}
				for _, v in mesh:GetVertices() do
					local q = mesh:GetPosition(v)
					table.insert(all, q)
					a, b = a:Min(q), b:Max(q)
				end
				mesh:Destroy()
				for _, q in all do
					local w = m:GetPivot():PointToObjectSpace(p.CFrame * ((q - (a + b) / 2) / (b - a) * p.Size))
					local k = V3(math.round(w.X / 2.5), 0, math.round(w.Z / 2.5))
					if not cell[k] or w.Y < cell[k].Y then
						cell[k] = w
					end
				end
			end
		end
		for _, w in cell do
			table.insert(list, w)
		end
		crowns[m.Name] = list
	end
end
local onLane = RaycastParams.new()
onLane.FilterType, onLane.FilterDescendantsInstances = Enum.RaycastFilterType.Include, { table.unpack(asphalt) }
for _, p in pads do
	onLane:AddToFilter(p)
end
local steep = 0
local DOWN = V3(0, -24, 0)
local function clearance(name, cf, size) -- lowest point of the crown over a lane (asphalt with 8 more all round), and the spot
	local low, at = 99, nil
	for _, w in crowns[name] or {} do
		local p = cf * (w * size)
		if p.Y - cf.Y < 24 then
			local hit = workspace:Raycast(p + up * 0.2, DOWN, onLane)
			local d = hit and p.Y - hit.Position.Y or 99
			if d < low and d < CLEAR then
				local lane = true
				for a = 0, 7 do
					lane = lane and workspace:Raycast(hit.Position + V3(math.cos(a * math.pi / 4) * 8, 3, math.sin(a * math.pi / 4) * 8), V3(0, -7, 0), onLane) ~= nil
				end
				if lane then
					low, at = d, hit.Position
				end
			end
		end
	end
	return low, at
end
root.Parent = city -- the rays below have to meet the circles
local turned, stepped, stillLow = 0, 0, {}
local function clearOf(name, cf, size) -- turns the tree on its foot, then steps it back from the road, until the lanes are clear
	local low, at = clearance(name, cf, size)
	if low >= CLEAR then
		return cf
	end
	local best, most, spot = cf, low, at
	for step = 0, 23 do -- 0 to 10 back as it leans, then the same with less and less lean
		local back, ease = step % 6 * 2, math.floor(step / 6) * 0.3
		local away = back > 0 and ((cf.Position - at) * flat).Unit * back or V3()
		local y = if back > 0 then land(cf.X + away.X, cf.Z + away.Z) else nil
		if back == 0 or y and free(cf.X + away.X, y, cf.Z + away.Z, 5 * math.min(size, 1.4)) then
			local move = if y then V3(away.X, y - (land(cf.X, cf.Z) or y), away.Z) else V3()
			for turn = 0, 11 do
				local tree = cf + move
				local axis, tilt = tree.UpVector:Cross(up), math.acos(math.clamp(tree.UpVector.Y, -1, 1))
				if ease > 0 and tilt > 0.01 then
					tree = CFrame.new(tree.Position) * CFrame.fromAxisAngle(axis.Unit, tilt * ease) * tree.Rotation
				end
				local try = tree * CFrame.Angles(0, turn * math.pi / 6, 0)
				local c = clearance(name, try, size)
				if c > most then
					best, most = try, c
				end
				if most >= CLEAR then
					break
				end
			end
		end
		if most >= CLEAR then
			break
		end
	end
	if (best.Position - cf.Position).Magnitude > 0.5 then
		stepped += 1
	else
		turned += 1
	end
	if most < CLEAR then
		table.insert(stillLow, ("(%d, %d) %.1f"):format(best.X, best.Z, most))
	end
	return best
end
for i, t in D.trees do
	local x, z, kind, size = t[1], t[2], t[3], t[4]
	local y, normal = land(x, z)
	if y and normal.Y < 0.7 then -- no tree on a rock face
		steep += 1
	elseif not y or not free(x, y, z, 5 * math.min(size, 1.4)) then
		skipped += 1
		taken[#taken + 1] = ("(%d, %d)"):format(x, z)
	else
		local lean, to = math.rad(t[6]), math.rad(t[7])
		local axis = V3(math.sin(to), 0, -math.cos(to)) -- leans towards (cos to, sin to)
		local low = y -- on a bank the foot goes down to the ground on its lower side
		for a = 0, 7 do
			low = math.min(low, bed(x + 2.2 * size * math.cos(a * math.pi / 4), z + 2.2 * size * math.sin(a * math.pi / 4)) or y)
		end
		low = math.max(low + 0.4, y - 2.2 * size)
		local cf = CFrame.new(x, math.min(y, low) - 0.5 * size - 2 * math.sin(lean) * math.max(1, size), z) * CFrame.fromAxisAngle(axis, lean) * CFrame.Angles(0, math.rad(t[5]), 0)
		local tint = if cherry(kind) then "_T" .. t[8] else ""
		-- the inner wood is hidden behind the first rows; the tall ones of the avenue are seen from far
		local limit = if kind == 8 then 1800 elseif size > 1.4 and t[10] == 1 then 1300 elseif t[10] == 1 then 800 elseif size < 0.55 then 300 else 460
		local two = t[9] == 1 and cherry(kind)
		cf = clearOf(KIND[kind] .. (if two then "" else "_LOD") .. tint, cf, size)
		if two then
			local m = pair(KIND[kind], tint, cf, size, limit, folder(x, z))
			patch(m, cf.X, land(cf.X, cf.Z) or y, cf.Z, size)
			shade(m:FindFirstChild("Near") or m, cf.X, cf.Z, 6.5 * math.min(size, 1.6))
		else
			stand(KIND[kind] .. "_LOD" .. tint, cf, size, limit, t[10] == 1, folder(x, z))
		end
		count += 1
	end
	if i % 60 == 0 then
		task.wait()
	end
end

-- 2. Ground: petals under the crowns, thin and mottled; ragged edges where sand or mud met the grass in a hard line. Only materials of the top cells
local rng = Random.new(7)
local tiles, painted = {}, 0
for _, t in D.trees do
	if cherry(t[3]) then
		local reach = 8 + 6 * t[4]
		for dx = -reach, reach, 4 do
			for dz = -reach, reach, 4 do
				local d = math.sqrt(dx * dx + dz * dz) / reach
				if d < 1 and rng:NextNumber() < 0.5 - 0.42 * d then
					local cx, cz = math.floor((t[1] + dx) / 4), math.floor((t[2] + dz) / 4)
					local key = V3(cx // 64, 0, cz // 64)
					tiles[key] = tiles[key] or {}
					tiles[key][cx % 64 * 64 + cz % 64] = true
				end
			end
		end
	end
end
local floor = {} -- cells of bare earth: trails, and under the cedars
local function earth(x, z)
	local cx, cz = math.floor(x / 4), math.floor(z / 4)
	local key = V3(cx // 64, 0, cz // 64)
	floor[key] = floor[key] or {}
	floor[key][cx % 64 * 64 + cz % 64] = true
end
for _, t in D.trees do
	if t[3] == 4 then
		for dx = -12, 12, 4 do
			for dz = -12, 12, 4 do
				if math.sqrt(dx * dx + dz * dz) < 9 * t[4] + 5 * math.noise((t[1] + dx) / 9, (t[2] + dz) / 9, 5) then
					earth(t[1] + dx, t[2] + dz)
				end
			end
		end
	end
end
for _, path in D.paths do
	for i = 2, #path.p do
		local a, b = V3(path.p[i - 1][1], 0, path.p[i - 1][2]), V3(path.p[i][1], 0, path.p[i][2])
		for t = 0, 1, 0.25 do
			local c = a:Lerp(b, t)
			for dx = -6, 6, 2 do
				for dz = -6, 6, 2 do
					local x, z = c.X + dx, c.Z + dz
					if math.sqrt(dx * dx + dz * dz) < path.wide / 2 - 0.6 + 1.6 * math.noise(x / 9, z / 9, 5) then
						earth(x, z)
					end
				end
			end
		end
	end
end
local GREY, greened = { [M.Pavement] = true, [M.Asphalt] = true }, 0 -- left from the old city, as round the drift track
local GRASS = { [M.Grass] = true, [M.LeafyGrass] = true }
local seen = RaycastParams.new()
seen.FilterType, seen.FilterDescendantsInstances = Enum.RaycastFilterType.Exclude, { root }
local KEEP = { city:FindFirstChild("Plots"), city:FindFirstChild("KiriBuildings"), workspace:FindFirstChild("Dealerships") }
local function open(x, z) -- grey ground that can be seen, not beside a plot, a house or a tunnel: the strips along the road edges
	if not inBox(V3(x, 0, z)) then
		return false
	end
	local hit = workspace:Raycast(V3(x, TOP, z), V3(0, -TOP - 60, 0), seen)
	if not hit or hit.Instance ~= terrain then
		return false
	end
	for _, p in workspace:GetPartBoundsInBox(CFrame.new(hit.Position), V3(28, 60, 28), others) do
		if p.Name:find("Tunnel") then
			return false
		end
		for _, k in KEEP do
			if p:IsDescendantOf(k) then
				return false
			end
		end
	end
	return true
end
for t, h in tall do
	local list, bare = tiles[t] or {}, floor[t] or {}
	local region = Region3.new(V3(t.X * 256, h[1], t.Z * 256), V3(t.X * 256 + 256, h[2], t.Z * 256 + 256))
	-- by channels: at the shore ground and water share a cell, and ReadVoxels/WriteVoxels would lose the water there
	local vox = terrain:ReadVoxelChannels(region, 4, { "SolidMaterial", "SolidOccupancy", "LiquidOccupancy" })
	local mats, occ, liquid = vox.SolidMaterial, vox.SolidOccupancy, vox.LiquidOccupancy
	for ix = 1, 64 do
		for iz = 1, 64 do
			local petals, depth = list[(ix - 1) * 64 + iz - 1], 0
			for iy = (h[2] - h[1]) // 4, 1, -1 do
				local m = mats[ix][iy][iz]
				if liquid[ix][iy][iz] > 0 then
					break
				elseif m ~= M.Air and occ[ix][iy][iz] > 0 then
					if GREY[m] then
						local i = math.floor((t.X * 256 + ix * 4 - 2 - D.box[1]) / MO.cell) + 1
						local j = math.floor((t.Z * 256 + iz * 4 - 2 - D.box[2]) / MO.cell) + 1
						if weight[j] and (weight[j][i] or 0) > 0 or open(t.X * 256 + ix * 4 - 2, t.Z * 256 + iz * 4 - 2) then
							m = M.LeafyGrass
							greened += 1
						end
					end
					if GRASS[m] and bare[(ix - 1) * 64 + iz - 1] and not petals then
						m = M.Ground
					elseif GRASS[m] and petals then
						m = PETALS
					elseif (m == M.Sand or m == M.Mud) and h[1] + iy * 4 > LEVEL + 4 then -- grass creeps into it
						local x, z = t.X * 64 + ix, t.Z * 64 + iz
						if math.noise(x / 6, z / 6, 31) + 0.6 * math.noise(x / 2.1, z / 2.1, 33) > (if m == M.Sand then 0.12 else 0.02) then
							m = M.LeafyGrass
						end
					end
					mats[ix][iy][iz] = m
					depth += 1
					if depth == 2 then
						painted += petals and 1 or 0
						break
					end
				end
			end
		end
	end
	terrain:WriteVoxelChannels(region, 4, { SolidMaterial = mats, SolidOccupancy = occ, LiquidOccupancy = liquid })
	task.wait()
end

-- 3. The shore { kind, variant, x, z, size, turn }: 1 rocks half in the ground, 2 reeds in shallow water, 3 lilies on the water
local shore, put = sub("Shore"), { 0, 0, 0 }
local PIECE = { "Shore_Rocks_V%d", "Shore_Reeds_V%d", "Water_Lilies" }
for _, q in D.shore do
	local kind, x, z, size = q[1], q[3], q[4], q[5]
	local name = PIECE[kind]:format(q[2])
	local src, y = kit:FindFirstChild(name), bed(x, z)
	if not src then
		missing[name] = (missing[name] or 0) + 1
	elseif y then
		local level = q[7]
		for _, b in D.basins do
			level = if b[5] == q[7] then b[6] else level
		end
		local depth, at = level - y, nil
		if kind == 1 then
			at = if depth < 4 and free(x, y, z, 3) then y - 0.9 * size else nil
		elseif kind == 2 then
			at = if depth > -1.5 and depth < 4 then y - 0.2 else nil
		else
			at = if depth > 1 then level + 0.08 else nil
		end
		if at then
			local m = src:Clone()
			m:ScaleTo(src:GetScale() * size)
			m:PivotTo(CFrame.new(x, at, z) * CFrame.Angles(0, math.rad(q[6]), 0))
			for _, p in m:GetDescendants() do
				if p:IsA("BasePart") then
					far(p, if kind == 1 then 800 else 450)
				end
			end
			m.Parent = shore
			if kind == 1 and size > 0.6 then
				local p = shade(shore, x, z, 5.5 * size)
				if p then
					far(p, 300)
				end
			elseif kind == 2 then
				m:SetAttribute("Rest", m:GetPivot())
				CS:AddTag(m, "WindReed") -- LakeLife moves it
			end
			put[kind] += 1
		end
	end
end

-- 3b. Bushes { x, z, kind, turn, size } and small lanterns { x, z, turn } behind the chain
local green = sub("Bushes")
local BUSH, bushes = { "Bush_Hedge_V1", "Bush_Round", "Bush_Azalea_V2" }, 0
for _, b in D.bush do
	local y, src = land(b[1], b[2]), kit:FindFirstChild(BUSH[b[3]])
	if not src then
		missing[BUSH[b[3]]] = (missing[BUSH[b[3]]] or 0) + 1
	elseif y and free(b[1], y, b[2], 1.5) then
		local m = src:Clone()
		m:ScaleTo(src:GetScale() * b[5])
		m:PivotTo(CFrame.new(b[1], y - 0.25, b[2]) * CFrame.Angles(0, math.rad(b[4]), 0))
		for _, p in m:GetDescendants() do
			if p:IsA("BasePart") then
				far(p, 450)
			end
		end
		m.Parent = green
		bushes += 1
	end
end
local kita = store:FindFirstChild("KitaKit")
local lantern, lamps = kita and kita:FindFirstChild("Kita_LanternPost"), 0
for _, l in D.lamp do
	local y = land(l[1], l[2])
	if not lantern then
		missing.Kita_LanternPost = (missing.Kita_LanternPost or 0) + 1
	elseif y and free(l[1], y, l[2], 1.5) then
		local m = lantern:Clone()
		m:PivotTo(CFrame.new(l[1], y - 0.1, l[2]) * CFrame.Angles(0, math.rad(l[3]), 0))
		for _, p in m:GetDescendants() do
			if p:IsA("BasePart") then
				if p.Material == M.Neon then
					p:SetAttribute("NeonColor", p.Color)
					CS:AddTag(p, "StreetLight")
				end
				far(p, 700)
			end
		end
		m.Parent = green
		lamps += 1
		if l[4] == 0 then -- phones: on the forest roads only every second one lights the ground
			continue
		end
		local p = part("PostLight", V3(0.4, 0.4, 0.4), CFrame.new(l[1], y + 7, l[2]), rgb(255, 190, 110), M.Neon, { CanCollide = false, CanQuery = false, Transparency = 1 }, m)
		p:SetAttribute("NeonColor", p.Color)
		local g = Instance.new("PointLight")
		g.Range, g.Brightness, g.Color, g.Shadows, g.Parent = 28, 0.45, rgb(255, 186, 112), false, p
		CS:AddTag(p, "StreetLight")
	end
end

-- 3c. Benches { x, z, looks towards }, the car meet, light in the glade
local things, warm = sub("Things"), rgb(255, 196, 122)
local function glow(at, range, bright)
	local p = part("PostLight", V3(0.4, 0.4, 0.4), CFrame.new(at), warm, M.Neon, { CanCollide = false, CanQuery = false, Transparency = 1 }, things)
	p:SetAttribute("NeonColor", p.Color)
	local g = Instance.new("PointLight")
	g.Range, g.Brightness, g.Color, g.Shadows, g.Parent = range, bright, rgb(255, 186, 112), false, p
	CS:AddTag(p, "StreetLight")
end
local cityKit = store:FindFirstChild("CityKit")
local function place(name, cf, limit)
	local src = cityKit and cityKit:FindFirstChild(name)
	if not src then
		missing[name] = (missing[name] or 0) + 1
		return
	end
	local m, lit = src:Clone(), false
	m:PivotTo(cf)
	for _, p in m:GetDescendants() do
		if p:IsA("Light") then
			p.Shadows = false
			if lit then
				p:Destroy()
			end
			lit = true
		elseif p:IsA("BasePart") then
			p.Anchored, p.CanTouch = true, false
			if p.Material == M.Neon and not CS:HasTag(p, "NeonSign") and not CS:HasTag(p, "StreetLight") then
				p:SetAttribute("NeonColor", p.Color)
				CS:AddTag(p, "StreetLight")
			end
			far(p, limit)
		end
	end
	m.Parent = things
end
for _, b in D.bench do
	local at = V3(b[1], (land(b[1], b[2]) or LEVEL) - 0.1, b[2])
	place("Street_Bench_Wood", CFrame.lookAt(at, at + V3(b[3], 0, b[4])), 350)
end
do -- soft light from below at the old tree
	local t = D.trees[1]
	for a = 0, 2 do
		local x, z = t[1] + 9 * math.cos(a * 2.1 + 0.5), t[2] + 9 * math.sin(a * 2.1 + 0.5)
		glow(V3(x, (land(x, z) or LEVEL) + 1.2, z), 30, 0.5)
	end
end
do
	local X, Z, w, d, y = LOT[1], LOT[2], LOT[3], LOT[4], LOTY
	part("LookoutSlab", V3(w, 3, d), CFrame.new(X, y - 1.5, Z), WARM, M.Asphalt, nil, things)
	local north = Z - d / 2
	for k = 1, 8 do -- the way in, in strips: the road's edge is bent and not quite level
		local x, z, ry = X + (k - 4.5) / 4 * MOUTH, north, nil
		while not ry and z > north - 45 do
			z -= 0.5
			ry = hm1(x, z)
		end
		if ry then
			z -= 1.5
			local a, b = V3(x, y, north + 0.5), V3(x, (hm1(x, z) or ry) - 0.02, z)
			part("LookoutEntrance", V3(MOUTH / 4 + 0.1, 2, (b - a).Magnitude + 0.1), CFrame.lookAt((a + b) / 2, b) * CFrame.new(0, -1, 0), WARM, M.Asphalt, nil, things)
		else
			missing["way in at x " .. math.floor(x)] = 1
		end
	end
	for i = 0, 10 do
		far(part("BayLine", V3(0.5, 0.1, 18), CFrame.new(X - w / 2 + 0.6 + i * (w - 1.2) / 10, y + 0.01, Z + d / 2 - 10), rgb(226, 220, 212), M.SmoothPlastic, GHOST, things), 400)
	end
	local x0, x1, z0, z1 = X - w / 2 + 0.6, X + w / 2 - 0.6, north + 0.6, Z + d / 2 - 0.6
	local function side(ax, az, bx, bz)
		local a, b = V3(ax, y, az), V3(bx, y, bz)
		fence(a, b)
		part("ChainWall", V3(0.8, 9, (b - a).Magnitude), CFrame.lookAt((a + b) / 2, b) * CFrame.new(0, 4.5, 0), STONE, M.SmoothPlastic, { Transparency = 1, CanQuery = false }, things)
	end
	side(x0, z0, x0, z1)
	side(x1, z0, x1, z1)
	side(x0, z1, X - 5.5, z1)
	side(X + 5.5, z1, x1, z1)
	side(x0, z0, X - MOUTH - 1, z0)
	side(X + MOUTH + 1, z0, x1, z0)
	part("Bollard", V3(4.4, 1.4, 1.4), CFrame.new(X, y + 1.4, z1) * LAY, STONE, M.Slate, { Shape = Enum.PartType.Cylinder, CastShadow = true }, things) -- people walk through to the trail, cars don't
	part("BollardWall", V3(10, 1.4, 1.4), CFrame.new(X, y + 5, z1) * LAY, STONE, M.SmoothPlastic, { Shape = Enum.PartType.Cylinder, Transparency = 1, CanQuery = false }, things)
	place("Cart_IceCream", CFrame.new(X - w / 2 + 9, y, north + 5) * CFrame.Angles(0, math.pi, 0), 700)
	place("Cart_Oden", CFrame.new(X + w / 2 - 9, y, north + 5) * CFrame.Angles(0, math.pi, 0), 700)
	for _, z in { north + 1.4, Z + d / 2 - 1.4 } do -- strings of paper lanterns along both long sides, open over the way in
		for s = 0, 3 do
			local a, b = X - w / 2 + 1.4 + s * (w - 2.8) / 4, X - w / 2 + 1.4 + (s + 1) * (w - 2.8) / 4
			for _, px in if s == 3 then { a, b } else { a } do
				if not (z < Z and math.abs(px - X) < MOUTH) then
					part("LanternPole", V3(0.6, 17, 0.6), CFrame.new(px, y + 8.5, z), BLACK, M.Wood, nil, things)
				end
			end
			if not (z < Z and (s == 1 or s == 2)) then
				local last
				for i = 0, 8 do
					local u = i / 8
					local q = V3(a + (b - a) * u, y + 16.6 - 3.2 * 4 * u * (1 - u), z)
					if last then
						far(part("LanternString", V3(0.12, 0.12, (q - last).Magnitude), CFrame.lookAt((q + last) / 2, q), BLACK, M.SmoothPlastic, GHOST, things), 300)
					end
					if i > 0 and i < 8 and i % 2 == 0 then
						local l = part("PaperLantern", V3(1.5, 1.9, 1.5), CFrame.new(q - up * 1.1), if i == 4 then rgb(255, 150, 96) else warm, M.Neon, GHOST, things)
						l:SetAttribute("NeonColor", l.Color)
						CS:AddTag(l, "StreetLight")
						far(l, 700)
					end
					last = q
				end
				glow(V3((a + b) / 2, y + 11, z), 30, 0.5)
			end
		end
	end
end

-- 3d. Stone stairs { points }, with an opening and a post at every lane
local stairs = sub("Stairs")
for _, line in D.stairs do
	local pts, dist, nextAt = {}, 0, 0.4
	for i = 2, #line do
		local a, b = V3(line[i - 1][1], 0, line[i - 1][2]), V3(line[i][1], 0, line[i][2])
		local l = (b - a).Magnitude
		while nextAt <= dist + l do
			local q = a:Lerp(b, (nextAt - dist) / l)
			table.insert(pts, { q, (b - a).Unit, math.max(bed(q.X, q.Z) or 0, -50) })
			nextAt += 2.6
		end
		dist += l
	end
	local y = {}
	for i, q in pts do
		y[i] = q[3] + 0.25
	end
	for _, e in { 1, #pts } do -- begins and ends level with a road or the lookout's slab
		local q = pts[e][1] + pts[e][2] * (if e == 1 then -2.5 else 2.5)
		local ry = hm1(q.X, q.Z) or (math.abs(q.X - LOT[1]) < LOT[3] / 2 and math.abs(q.Z - LOT[2]) < LOT[4] / 2 + 3 and LOTY or nil)
		y[e] = if ry then ry - 0.1 else y[e]
	end
	for i = 2, #pts do -- no step higher than 1.8, up or down
		y[i] = math.max(y[i], y[i - 1] - 1.8)
	end
	for i = #pts - 1, 1, -1 do
		y[i] = math.max(y[i], y[i + 1] - 1.8)
	end
	for i, q in pts do
		local depth = math.max(1.2, y[i] - q[3] + 1.6)
		local k = 140 + i * 7 % 18
		local at = q[1] + up * (y[i] - depth / 2)
		far(part("Step", V3(7.4 + i * 5 % 3 * 0.3, depth, 2.75), CFrame.lookAt(at, at + q[2]), rgb(k, k - 3, k - 10), M.Slate, { CastShadow = true }, stairs), 700)
		steps += 1
	end
end
for _, o in D.openings do
	local y = bed(o[1], o[2]) or 0
	for a = 0, 7 do -- the road's height beside it
		y = math.max(y, hm1(o[1] + 3 * math.cos(a * math.pi / 4), o[2] + 3 * math.sin(a * math.pi / 4)) or y)
	end
	part("Bollard", V3(4.4, 1.4, 1.4), CFrame.new(o[1], y + 1.4, o[2]) * LAY, STONE, M.Slate, { Shape = Enum.PartType.Cylinder, CastShadow = true }, stairs)
	part("BollardWall", V3(10, 1.4, 1.4), CFrame.new(o[1], y + 5, o[2]) * LAY, STONE, M.SmoothPlastic, { Shape = Enum.PartType.Cylinder, Transparency = 1, CanQuery = false }, stairs)
end

-- 3e. The stepped stream { x, z upper, z lower, level upper, level lower, road above, road below, its edge, its edge }: it comes out of a stone wall below
-- one lane, falls into the upper basin, over the rocks into the lower one, and goes under the next lane
local stream = sub("Stream")
local function water(from, to, wide, curve) -- a sheet of falling water: a beam whose picture runs down
	local p = part("FallTop", V3(0.4, 0.4, 0.4), CFrame.new(from), STONE, M.Slate, { Transparency = 1, CanCollide = false, CanQuery = false }, stream)
	local a, b = Instance.new("Attachment"), Instance.new("Attachment")
	local d = ((to - from) * flat).Unit
	a.Parent, b.Parent = p, p
	local across = d:Cross(up) -- a beam is as wide as its attachment's Y: along the slope before, so that from the front it was a line
	a.WorldCFrame = CFrame.fromMatrix(from, d, across) -- its X is the way the water leaves
	b.WorldCFrame = CFrame.fromMatrix(to, -up, across)
	for k = 1, 2 do
		local w = Instance.new("Beam")
		w.Attachment0, w.Attachment1, w.Width0, w.Width1, w.FaceCamera, w.Segments = a, b, wide * (if k == 1 then 1 else 0.7), wide * (if k == 1 then 1.15 else 0.9), false, 10
		w.CurveSize0, w.CurveSize1 = curve * (if k == 1 then 1 else 1.25), curve * 0.5
		w.Texture, w.TextureMode, w.TextureLength, w.TextureSpeed = "rbxassetid://" .. WATERFALL, Enum.TextureMode.Static, 7, if k == 1 then 1.1 else 1.5
		w.LightInfluence, w.LightEmission, w.ZOffset, w.Parent = 1, 0.1, k * 0.05, p
	end
end
local function headwall(x, z, base, height, toward) -- stone wall with a dark round mouth; toward: 1 looks south, -1 north
	local cf = CFrame.lookAt(V3(x, base, z), V3(x, base, z + toward))
	part("Headwall", V3(15, height + 4, 2.2), cf * CFrame.new(0, height / 2 - 2, 1.1), rgb(132, 130, 124), M.Slate, { CastShadow = true }, stream)
	part("HeadwallCap", V3(16, 0.8, 3), cf * CFrame.new(0, height + 0.3, 1), rgb(150, 147, 140), M.Slate, { CastShadow = true }, stream)
	return cf
end
for _, f in D.falls do
	local x, zu, zl, up1, lo1 = f[1], f[2], f[3], f[4], f[5]
	for _, b in D.basins do
		up1 = if b[5] == f[4] then b[6] else up1
		lo1 = if b[5] == f[5] then b[6] else lo1
	end
	local top = zu - 12.5
	headwall(x, top, up1, 5, 1)
	part("Culvert", V3(0.3, 4, 4), CFrame.new(x, up1 + 2.4, top + 0.05) * CFrame.Angles(0, math.pi / 2, 0), rgb(16, 18, 20), M.Slate, { Shape = Enum.PartType.Cylinder, CanCollide = false }, stream)
	water(V3(x, up1 + 1.6, top + 0.3), V3(x, up1 - 0.2, top + 3), 3.4, 1.2)
	local rim, foot = zu + 12.6, zl - 11
	part("WeirStone", V3(13, 1.6, 4.5), CFrame.new(x + 1, up1 - 0.95, rim) * CFrame.Angles(0.05, 0.06, 0), rgb(120, 118, 112), M.Slate, { CastShadow = true }, stream)
	water(V3(x + 1, up1 + 0.02, rim + 2), V3(x + 2, lo1 - 0.2, foot + 1.5), 8, 1.8)
	local low = zl + 12.5
	headwall(x + 3, low, lo1, 4, -1)
	part("Culvert", V3(0.3, 3.6, 3.6), CFrame.new(x + 3, lo1 + 0.4, low - 0.05) * CFrame.Angles(0, math.pi / 2, 0), rgb(16, 18, 20), M.Slate, { Shape = Enum.PartType.Cylinder, CanCollide = false }, stream)
	local mist = Instance.new("ParticleEmitter") -- a little spray at the foot
	local m = part("Spray", V3(7, 0.4, 2), CFrame.new(x + 2, lo1 + 0.3, foot + 1.5), STONE, M.Slate, { Transparency = 1, CanCollide = false, CanQuery = false }, stream)
	mist.Texture, mist.Rate, mist.Lifetime, mist.Speed, mist.Size = "rbxasset://textures/particles/smoke_main.dds", 5, NumberRange.new(0.8, 1.5), NumberRange.new(0.6, 1.4), NumberSequence.new(1, 2.4)
	mist.Transparency, mist.SpreadAngle, mist.LightInfluence, mist.Parent = NumberSequence.new(0.86, 1), Vector2.new(25, 25), 1, m
	glow(V3(x - 12, lo1 + 5, zl - 14), 26, 0.35)
end

-- 3f. Blankets in the glade { x, z, turn, colour }
local CLOTH = { rgb(172, 58, 52), rgb(58, 82, 128), rgb(214, 196, 160), rgb(96, 122, 84) }
for _, m in D.mats do
	local y, nr = land(m[1], m[2])
	if y then
		local side = CFrame.Angles(0, math.rad(m[3]), 0).RightVector
		side = (side - nr * side:Dot(nr)).Unit
		local cf = CFrame.fromMatrix(V3(m[1], y, m[2]) + nr * 0.12, side, nr)
		far(part("Blanket", V3(8, 0.16, 6), cf, CLOTH[m[4] + 1], M.Fabric, { CanCollide = false }, things), 380)
		far(part("LunchBox", V3(1.5, 0.75, 1.1), cf * CFrame.new(0.4, 0.45, -0.3) * CFrame.Angles(0, 0.4, 0), rgb(120, 34, 30), M.SmoothPlastic, GHOST, things), 250)
	end
end

-- 4. Petals in the air: invisible boxes in some crowns by the road; ForestPetals.client.luau switches on only the nearest ones
local air = Instance.new("Folder")
air.Name, air.Parent = "FallingPetals", root
local picture = kit:GetAttribute("PetalPicture") or ""
for _, f in if picture ~= "" then D.fall else {} do
	local y = land(f[1], f[2])
	if y then
		local p = Instance.new("Part")
		p.Name, p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow, p.Transparency = "PetalSource", true, false, false, false, false, 1
		p.Size, p.CFrame = V3(f[3], 2, f[3]), CFrame.new(f[1], y + math.max(17, f[3] * 0.8), f[2])
		local e = Instance.new("ParticleEmitter")
		e.Texture, e.Enabled, e.Rate, e.Lifetime = picture, false, 5, NumberRange.new(6, 10)
		e.Size, e.Speed, e.EmissionDirection = NumberSequence.new(0.28), NumberRange.new(0.5, 1.5), Enum.NormalId.Bottom
		e.Acceleration, e.Rotation, e.RotSpeed = V3(0.35, -0.35, 0.2), NumberRange.new(0, 360), NumberRange.new(-120, 120)
		e.SpreadAngle, e.LightInfluence, e.WindAffectsDrag, e.Drag = Vector2.new(40, 40), 1, true, 0.6
		e.Color = ColorSequence.new(Color3.fromRGB(255, 226, 234))
		e.Parent = p
		CS:AddTag(p, "ForestPetals")
		p.Parent = air
	end
end

local miss = {}
for n, k in missing do
	table.insert(miss, n .. " x" .. k)
end
local msg = ("BuildHanamori2: new road %d rows; ground: %d columns shaped, %d cells left flat because something stands there; basins at %s; lookout at %.2f; %d steps; %d contact shadows; %d grey cells now grass; %d of %d trees, %d left out (something stands there: %s), %d on rock faces left out; %d near/far pairs, %d columns with petals, %d petal sources; roads: %d rails turned into chains, %d road pieces coloured; %spond and boulders: %d rocks, %d reeds, %d lilies of %d; %d of %d bushes, %d of %d lanterns; trees over the lanes: %d turned, %d stepped back, still lower than 14: %d %s; missing: %s"):format(
	#rows, shaped, blocked, table.concat(pools, " "), LOTY, steps, shades, greened, count, #D.trees, skipped, table.concat(taken, " ", 1, math.min(#taken, 25)), steep, swaps, painted, #air:GetChildren(), rails, painted_, table.concat(grades, " and "), put[1], put[2], put[3], #D.shore, bushes, #D.bush, lamps, #D.lamp, turned, stepped, #stillLow, table.concat(stillLow, " ", 1, math.min(#stillLow, 25)), if #miss > 0 then table.concat(miss, ", ") else "none")
print(msg)
return msg

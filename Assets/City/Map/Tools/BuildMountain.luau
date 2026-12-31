--!nocheck
-- Mountain forests in three parts (PART "W" west, "M" middle, "E" east): a web of narrow forest lanes, cedars and pines on every slope, and the part's places.
-- Run in EDIT mode in CarGame_MapV2 after ImportMountainKit. Made from BuildBamboo.luau with all corrections of the friend's side.
-- Reads ServerStorage.MapV2Data.MountainW1 / W2 / W3 (Data/mountain_w1.json, _w2, _w3 as text). A rerun replaces City.MountainW.
-- Before: ServerStorage.MountainW_Terrain_before; a rerun starts from it. Moved originals (rails at the mouths): ServerStorage.MountainW_Removed.
local PART = "E"
local ROOT = "Mountain" .. PART
local LANES = "mountain_lanes_" .. PART:lower()
assert(game.PlaceId == 101347881120570, "BuildMountain: wrong place, only CarGame_MapV2 (101347881120570)")
local PLANTS = true -- false: only roads, ground and places (quick, for the driving test)
local CS, HS, store = game:GetService("CollectionService"), game:GetService("HttpService"), game:GetService("ServerStorage")
local M, V3, terrain, city = Enum.Material, Vector3.new, workspace.Terrain, workspace.City
local up, flat, rgb = Vector3.yAxis, Vector3.new(1, 0, 1), Color3.fromRGB
local function read(name)
	return HS:JSONDecode(assert(store.MapV2Data:FindFirstChild(name), "BuildMountain: MapV2Data." .. name .. " is missing").Value)
end
local D, G, B = read(ROOT .. "1"), read(ROOT .. "2"), read(ROOT .. "3")
D.rails = D.rails or read(ROOT .. "4").rails -- the east is too long for three texts
for _, s in B.stairs do
	if s.name == "spring" then -- the planned way climbs 13 over the lane's bank and then drops 47 in 45: steps up to 5.5. This one turns once on the slope below the yard
		s.p = { { 3125.4, -3270.8 }, { 3127.5, -3266 }, { 3133, -3262.5 }, { 3142, -3261 }, { 3147, -3258.5 }, { 3149.5, -3254 }, { 3148, -3249 }, { 3143.5, -3246 }, { 3138, -3243.5 }, { 3135, -3240 }, { 3135, -3235 }, { 3138, -3231 } } -- the turn wide enough that the upper steps don't stand in the way of the lower
	end
end
if PART == "E" then
	D.openings[1] = { 3409.5, -3935.4, 721, 1 } -- the car park's rail stands here, 8 further from the road than planned
end
local kit = assert(store:FindFirstChild("MountainKit"), "BuildMountain: run ImportMountainKit first")
local forestKit = assert(store:FindFirstChild("ForestKit"), "BuildMountain: no ForestKit")
local LITTER = assert(store:FindFirstChild("BambooKit") and store.BambooKit:GetAttribute("LitterPicture"), "BuildMountain: BambooKit has no LitterPicture")
local SHADOW = "rbxassetid://132206322789445" -- Contact_Shadow.png
local TOP = 1000
local SOIL, STONE, MOSS, CANE, BLACK, RED = rgb(142, 126, 104), rgb(138, 138, 132), rgb(94, 102, 82), rgb(104, 80, 56), rgb(34, 30, 28), rgb(168, 52, 36)
local LAY = CFrame.Angles(0, 0, math.pi / 2) -- a cylinder's axis is its X
local GHOST = { CanCollide = false, CanQuery = false }
local missing = {}

if city:FindFirstChild(ROOT) then
	city[ROOT]:Destroy()
end
for _, tag in { ROOT .. "Map", ROOT .. "Cut" } do
	for _, p in CS:GetTagged(tag) do
		p:Destroy()
	end
end
local removed = store:FindFirstChild(ROOT .. "_Removed") or Instance.new("Folder")
removed.Name, removed.Parent = ROOT .. "_Removed", store
for _, p in removed:GetChildren() do
	local home = p:FindFirstChild("Home")
	if home then
		p.Parent = home.Value
		home:Destroy()
	end
end
local root = Instance.new("Folder")
root.Name, root.Parent = ROOT, city
local ray, dry = RaycastParams.new(), RaycastParams.new()
ray.FilterType, ray.FilterDescendantsInstances = Enum.RaycastFilterType.Include, { terrain }
dry.FilterType, dry.FilterDescendantsInstances, dry.IgnoreWater = Enum.RaycastFilterType.Include, { terrain }, true
local function bed(x, z)
	local hit = workspace:Raycast(V3(x, TOP, z), V3(0, -TOP - 60, 0), dry)
	return hit and hit.Position.Y, hit and hit.Normal
end
local function land(x, z)
	local hit = workspace:Raycast(V3(x, TOP, z), V3(0, -TOP - 60, 0), ray)
	return hit and hit.Material ~= M.Water and hit.Position.Y or nil, hit and hit.Normal
end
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
	return p
end
local function far(p, limit)
	p:SetAttribute("FarAt", limit)
	CS:AddTag(p, "FarHide")
	return p
end
local function inBox(q)
	return q.X > D.box[1] and q.X < D.box[3] and q.Z > D.box[2] and q.Z < D.box[4]
end

-- The ground as before the first run
local lo = V3(math.floor(D.box[1] / 256) * 256, 0, math.floor(D.box[2] / 256) * 256)
local hi = V3(math.ceil(D.box[3] / 256) * 256, 0, math.ceil(D.box[4] / 256) * 256)
local before = store:FindFirstChild(ROOT .. "_Terrain_before")
if before then
	for _, q in before:GetChildren() do
		local c = q.Name:split(" ")
		terrain:PasteRegion(q, Vector3int16.new(tonumber(c[1]), tonumber(c[2]), tonumber(c[3])), true)
	end
	task.wait(0.6)
end
local tall = {} -- { corner x, corner z, lowest, highest } of every tile of 256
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
			table.insert(tall, { x, z, math.floor((a - 32) / 4) * 4, math.ceil((c + 32) / 4) * 4 })
		end
	end
	task.wait()
end
if not before then
	local keep = Instance.new("Folder")
	for _, t in tall do
		local r = terrain:CopyRegion(Region3int16.new(Vector3int16.new(t[1] / 4, t[3] / 4, t[2] / 4), Vector3int16.new(t[1] / 4 + 63, t[4] / 4, t[2] / 4 + 63)))
		r.Name = ("%d %d %d"):format(t[1] / 4, t[3] / 4, t[2] / 4)
		r.Parent = keep
	end
	keep.Name, keep.Parent = ROOT .. "_Terrain_before", store
end

-- 1. The lanes: one surface of triangles. D.vert { x, z, height, 1 = on the edge of an old road }, D.tri { three corners }.
-- Corners on an old road take its real height; the difference fades out over 40 studs
local roads = {}
local function nearBox(p) -- only the roads of this part: a ray that has to choose among all 84,000 pieces of the city takes 18 ms, among these 0.3
	local r = p.Size.Magnitude / 2
	return p.Position.X + r > D.box[1] and p.Position.X - r < D.box[3] and p.Position.Z + r > D.box[2] and p.Position.Z - r < D.box[4]
end
for _, p in CS:GetTagged("MapV2Road") do
	if p:IsA("BasePart") and nearBox(p) and p.Name ~= "GuardRail" and p.Name ~= "WallRail" and p.Name ~= "RoadTar" and p.Transparency < 1 and p:IsDescendantOf(workspace) then
		table.insert(roads, p)
	end
end
for _, p in CS:GetTagged("MapV2Kirigaoka") do -- Kirigaoka's own streets don't have the tag MapV2Road
	if p:IsA("BasePart") and nearBox(p) and p:GetAttribute("RoadId") and p.Name ~= "GuardRail" and p.Name ~= "WallRail" and p.Transparency < 1 and p:IsDescendantOf(workspace) then
		table.insert(roads, p)
	end
end
local JUNCTION = { arterial = true, EntryFlare = true, Island = true, IslandKerb = true, Splitter = true, Pavement = true }
for _, p in CS:GetTagged("MapV2Junction") do -- roundabouts and crossings have a tag of their own
	if p:IsA("BasePart") and JUNCTION[p.Name] and nearBox(p) and p.Transparency < 1 and p:IsDescendantOf(workspace) then
		table.insert(roads, p)
	end
end
local onRoad = RaycastParams.new()
onRoad.FilterType, onRoad.FilterDescendantsInstances = Enum.RaycastFilterType.Include, roads
local function roadAt(x, y, z)
	local hit = workspace:Raycast(V3(x, y + 7, z), V3(0, -14, 0), onRoad)
	return hit and hit.Normal.Y > 0.9 and hit.Position.Y or nil
end
local P, seam, noRoad = {}, {}, {}
for i, v in D.vert do
	P[i] = V3(v[1], v[3], v[2])
	if v[4] == 1 then
		local y = roadAt(v[1], v[3], v[2])
		if y then
			table.insert(seam, { v[1], v[2], y + 0.02 - v[3] })
		else
			table.insert(noRoad, ("(%d, %d)"):format(v[1], v[2]))
		end
	end
end
assert(#seam > 25, "BuildMountain: the old roads were not found at the mouths: " .. table.concat(noRoad, " ", 1, math.min(#noRoad, 20)))
local worst = 0
local function delta(x, z) -- how much higher than planned
	local sum, all, near = 0, 0, 40
	for _, s in seam do
		local d = math.sqrt((s[1] - x) ^ 2 + (s[2] - z) ^ 2)
		if d < 40 then
			local w = 1 / (d + 0.05) ^ 2
			sum += w * s[3]
			all += w
			near = math.min(near, d)
		end
	end
	local t = 1 - near / 40
	return if all > 0 then sum / all * t * t * (3 - 2 * t) else 0
end
for i, p in P do
	local d = delta(p.X, p.Z)
	worst = math.max(worst, math.abs(d))
	P[i] = p + up * d
end
assert(worst < 5, ("BuildMountain: an old road lies %.1f off the planned height"):format(worst))
local lanes = sub("Lanes")
local TAR, THICK = {}, 2
local function wedge(size, cf)
	local w = Instance.new("WedgePart")
	w.Name, w.Anchored, w.CanTouch, w.CastShadow, w.Color, w.Material = "RoadTar", true, false, false, SOIL, M.Asphalt
	w.TopSurface, w.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	w.Size, w.CFrame = size, cf
	w:SetAttribute("RoadId", LANES)
	CS:AddTag(w, "MapV2Road")
	w.Parent = lanes
	table.insert(TAR, w)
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
	local high = (a - foot).Magnitude
	if high < 0.05 then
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
			wedge(V3(THICK, high, len), CFrame.fromMatrix((q[1] + a) / 2 + down, rise:Cross(back), rise, back))
		end
	end
end
for i, t in D.tri do
	triangle(P[t[1]], P[t[2]], P[t[3]])
	if i % 400 == 0 then
		task.wait()
	end
end
local onTar = RaycastParams.new()
onTar.FilterType, onTar.FilterDescendantsInstances = Enum.RaycastFilterType.Include, TAR
local function tar(x, z)
	local hit = workspace:Raycast(V3(x, TOP, z), V3(0, -TOP - 60, 0), onTar)
	return hit and hit.Position.Y
end
for k, line in D.mini do -- what the mini map reads (MapService): strips, not to be seen or hit
	for i = 2, #line do
		local a, b = V3(line[i - 1][1], line[i - 1][2], line[i - 1][3]), V3(line[i][1], line[i][2], line[i][3])
		if (b - a).Magnitude > 1 then
			local p = part("local", V3(D.wid[k], 0.2, (b - a).Magnitude + 3), CFrame.lookAt((a + b) / 2 - up * 1.2, b - up * 1.2), SOIL, M.SmoothPlastic, { Transparency = 1, CanCollide = false, CanQuery = false }, city.Roads)
			p:SetAttribute("RoadId", LANES)
			CS:AddTag(p, ROOT .. "Map")
		end
	end
end

-- 1b. The old roads' rails open at the mouths and at the stairs { x, z, height, 1 = at an old road }
local cutRails = 0
local function gone(q) -- no rail here: the new surface lies under it, or people walk through
	local hit = workspace:Raycast(V3(q.X, q.Y + 5, q.Z), V3(0, -10, 0), onTar)
	if hit then
		return true
	end
	for _, o in D.openings do
		if o[4] == 1 and (V3(o[1] - q.X, 0, o[2] - q.Z)).Magnitude < 5.2 then
			return true
		end
	end
	return false
end
local function byStair(p) -- the wall of a road on a ramp or bridge (DeckWall) opens only where a stair begins
	for _, o in D.openings do
		if o[4] == 1 and p.Name == "DeckWall" and ((p.Position - V3(o[1], 0, o[2])) * flat).Magnitude < p.Size.Z / 2 + 6 then
			return true
		end
	end
	return false
end
local oldRails = CS:GetTagged("MapV2Road")
for _, p in CS:GetTagged("MapV2Junction") do
	if p.Name == "GuardRail" then
		table.insert(oldRails, p)
	end
end
for _, p in oldRails do
	if (p.Name == "GuardRail" or p.Name == "WallRail" or byStair(p)) and p:GetAttribute("RoadId") ~= LANES and p:IsDescendantOf(workspace) and inBox(p.Position) then
		local wide = p.Size.X > p.Size.Z
		local len = if wide then p.Size.X else p.Size.Z
		local function at(s)
			return p.CFrame * (if wide then CFrame.new(s, -p.Size.Y / 2, 0) else CFrame.new(0, -p.Size.Y / 2, s))
		end
		local function open(s)
			local q = at(s)
			for _, o in { 0, 1.2, -1.2 } do
				if gone((q * (if wide then CFrame.new(0, 0, o) else CFrame.new(o, 0, 0))).Position) then
					return true
				end
			end
			return false
		end
		local runs, from = {}, nil
		for k = 0, math.ceil(len / 0.5) do
			local s = math.min(-len / 2 + k * 0.5, len / 2)
			local out = not open(s)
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
					c.CFrame = p.CFrame * (if wide then CFrame.new((q[1] + q[2]) / 2, 0, 0) else CFrame.new(0, 0, (q[1] + q[2]) / 2))
					CS:AddTag(c, ROOT .. "Cut")
					c.Parent = p.Parent
				end
			end
			local home = Instance.new("ObjectValue")
			home.Name, home.Value, home.Parent = "Home", p.Parent, p
			p.Parent = removed
			cutRails += 1
		end
	end
end
task.wait()

-- 2. The ground. Grids of 8 from the data: distance to the surface, its height, height of the stone wall behind the edge.
-- The surface of the ground lies 2 above the filled height, so it is filled 2 lower
local CODE = {}
for i, c in ("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_"):split("") do
	CODE[c:byte()] = i - 1
end
local function field(x, z) -- distance, height of the road, wall; far from all lanes only 99
	for _, F in G.fields do
		local u, v = (x - F.box[1]) / F.cell, (z - F.box[2]) / F.cell
		if u >= 0 and v >= 0 and u < #F.d[1] - 1 and v < #F.d - 1 then
			local i, j = math.floor(u), math.floor(v)
			local p, q = u - i, v - j
			local d, y, w = 0, 0, 0
			for a = 0, 1 do
				for b = 0, 1 do
					local k = (if a == 0 then 1 - p else p) * (if b == 0 then 1 - q else q)
					local row, col = j + b + 1, i + a
					d += k * CODE[F.d[row]:byte(col + 1)]
					y += k * (F.base + 0.06 * (CODE[F.y[row]:byte(2 * col + 1)] * 64 + CODE[F.y[row]:byte(2 * col + 2)]))
					w += k * CODE[F.w[row]:byte(col + 1)] / 5
				end
			end
			return d, y, w
		end
	end
	return 99, 0, 0
end
local others = OverlapParams.new()
others.FilterType, others.FilterDescendantsInstances = Enum.RaycastFilterType.Exclude, { terrain, root }
local pads = {} -- the dealership's plot and other flat things: ground beside them stays
for _, p in CS:GetTagged("DealershipPlot") do
	if inBox(p.Position) then
		table.insert(pads, p)
	end
end
local GRASS = { [M.Grass] = true, [M.LeafyGrass] = true, [M.Ground] = true, [M.Pavement] = true, [M.Asphalt] = true, [M.Mud] = true }
local shaped, floored, most = 0, 0, { 0, 0 }
local function wetNear(x, z) -- a brook, pool or lake here or beside: hands off
	for _, o in { { 0, 0 }, { 5, 0 }, { -5, 0 }, { 0, 5 }, { 0, -5 } } do
		local hit = workspace:Raycast(V3(x + o[1], TOP, z + o[2]), V3(0, -TOP - 60, 0), ray)
		if hit and hit.Material == M.Water then
			return true
		end
	end
	return false
end
for _, t in tall do
	local set = {}
	for ix = 1, 64 do
		for iz = 1, 64 do
			local x, z = t[1] + ix * 4 - 2, t[2] + iz * 4 - 2
			local now, lean
			if inBox(V3(x, 0, z)) then
				now, lean = bed(x, z)
			end
			local old = now and workspace:Raycast(V3(x, TOP, z), V3(0, -TOP - 60, 0), onRoad)
			for _, o in if now and not old then { V3(1, 0, 0), V3(0, 0, 1) } else {} do -- a crack between two pieces of a road: road on both sides of it
				local a = workspace:Raycast(V3(x, TOP, z) + o, V3(0, -TOP - 60, 0), onRoad)
				old = old or a and workspace:Raycast(V3(x, TOP, z) - o, V3(0, -TOP - 60, 0), onRoad) and a
			end
			if old and old.Position.Y > now + 8 then -- the deck of the expressway high above: only a road on the ground counts, else the ground stays on the lanes under it
				old = workspace:Raycast(V3(x, now + 8, z), V3(0, -now - 68, 0), onRoad)
			end
			if now and not old then
				local keep = false
				for _, p in pads do
					local q = p.CFrame:PointToObjectSpace(V3(x, p.Position.Y, z))
					keep = keep or math.abs(q.X) < p.Size.X / 2 + 10 and math.abs(q.Z) < p.Size.Z / 2 + 10
				end
				if now and not keep and not wetNear(x, z) then
					local d, ry, w = field(x, z)
					local y = now + 0.9 * math.noise(x / 21, z / 21, 4) * math.clamp((d - 8) / 16, 0, 1) * (if d < 90 then 1 else 0)
					local function level()
						for _, q in D.terraces do -- level ground for shrine, tea house and well
							local e = V3(math.max(math.abs(x - q[1]) - q[3], 0), 0, math.max(math.abs(z - q[2]) - q[4], 0)).Magnitude
							local reach = math.clamp(math.abs(y - q[5]) * 1.8, 10, 30)
							if e < reach then
								local k = e / reach
								k = k * k * (3 - 2 * k)
								y = (q[5] - (if PART == "E" then 0.9 else 0)) * (1 - k) + y * k -- east: a little lower, else tips of rock come through the paving
							end
						end
					end
					if PART ~= "E" then
						level()
					end
					local over = tar(x, z)
					if over then
						y = over - 1.4
					elseif d < 3 then
						y = ry - 0.4
					elseif d < 63 then
						local start = ry - 0.4 + (if w > 1 and d > 5.5 then w else 0)
						local reach = math.clamp(math.abs(y - start) * 2, 9, 48)
						local k = math.clamp((d - 4) / reach, 0, 1)
						k = k * k * (3 - 2 * k)
						y = start * (1 - k) + y * k
					end
					if PART == "E" and not over and d > 4 then -- last, else the lane's bank lies up to 13 deep on the pools' terrace
						level()
					end
					local move = math.abs(y - now) > 0.05
					most[1], most[2] = math.max(most[1], y - now), math.min(most[2], y - now)
					table.insert(set, { ix, iz, y, move, d, x, z, lean.Y, now })
				end
			end
		end
	end
	if #set > 0 then
		local a, c = t[3], t[4]
		for _, q in set do
			a, c = math.min(a, math.floor((math.min(q[3], q[9]) - 12) / 4) * 4), math.max(c, math.ceil((math.max(q[3], q[9]) + 8) / 4) * 4)
		end
		local region = Region3.new(V3(t[1], a, t[2]), V3(t[1] + 256, c, t[2] + 256))
		local vox = terrain:ReadVoxelChannels(region, 4, { "SolidMaterial", "SolidOccupancy", "LiquidOccupancy" })
		local mats, occ, liquid = vox.SolidMaterial, vox.SolidOccupancy, vox.LiquidOccupancy
		for _, q in set do
			local fill = (if q[4] then q[3] else q[9]) - 2
			-- the floor: needles and bare earth, moss and grass in the light, a little mud; bare rock where it is too steep for soil
			local n = math.noise(q[6] / 41, q[7] / 41, 9) + 0.45 * math.noise(q[6] / 9, q[7] / 9, 2)
			local rock = q[8] < 0.70 + 0.05 * n
			local snow = PART == "E" and q[3] + 34 * n > 752 and q[8] > 0.55 -- Mount Hakuren: white above the car park, bare rock where it is steep
			local face = if snow then M.Snow elseif rock then (if n > 0 then M.Rock else M.Slate) elseif n > 0.18 then M.LeafyGrass elseif n < -0.45 then M.Mud else M.Ground
			for iy = 1, (c - a) // 4 do
				local y0 = a + (iy - 1) * 4
				local m = mats[q[1]][iy][q[2]]
				if q[4] then -- a new height, or
					local o = math.clamp((fill - y0) / 4, 0, 1)
					occ[q[1]][iy][q[2]] = o
					liquid[q[1]][iy][q[2]] = 0
					if o == 0 then
						m = M.Air
					elseif m == M.Air or fill - y0 < 8 and GRASS[m] then
						m = face
					end
				elseif m ~= M.Air and (GRASS[m] or snow) and y0 > fill - 10 then -- only another floor
					m = face
				end
				mats[q[1]][iy][q[2]] = m
			end
			shaped += if q[4] then 1 else 0
			floored += 1
		end
		terrain:WriteVoxelChannels(region, 4, { SolidMaterial = mats, SolidOccupancy = occ, LiquidOccupancy = liquid })
	end
	task.wait()
end
task.wait(0.8) -- raycasts see changed ground only some frames later
local function white(x, z) -- on the snow of Mount Hakuren: no trees, grass or boulders (flat ones float there on the slope)
	local hit = PART == "E" and workspace:Raycast(V3(x, TOP, z), V3(0, -TOP - 60, 0), ray)
	return hit and hit.Material == M.Snow
end
local function free(x, y, z, r) -- no road, rail, house or pillar here
	return #workspace:GetPartBoundsInBox(CFrame.new(x, y + 6, z), V3(r, 12, r), others) == 0
end

-- 3. Beside the lanes. D.rails: runs of { x, z, height, wall }: a low fence of round timber, or a mossy stone wall where the lane is cut into the slope.
-- Everywhere an invisible wall 9 high keeps the cars in
local sides = sub("Sides")
local walls, fences = 0, 0
local function shut(q)
	for _, o in D.openings do
		if (V3(o[1] - q.X, 0, o[2] - q.Z)).Magnitude < 5.2 then
			return false
		end
	end
	return true
end
local function side(a, b, h, more, id) -- from a to b (feet), h: height of the stone wall, more: vector away from the lane
	local len, from = (b - a).Magnitude, nil
	local function make(u, v)
		if v - u < 0.7 then
			return
		end
		local p, q = a:Lerp(b, u / len), a:Lerp(b, v / len)
		local cf = CFrame.lookAt((p + q) / 2, q)
		local g = part("GuardRail", V3(0.8, 9, v - u + 0.1), cf * CFrame.new(0, 4.5, 0), STONE, M.Metal, { Transparency = 1 }, sides)
		g:SetAttribute("RoadId", id)
		CS:AddTag(g, "MapV2Road")
		if h > 0 then
			local k = (walls * 7) % 5
			far(part("StoneWall", V3(2.2, h + 1.6, v - u + 0.5), cf * CFrame.new(0, h / 2 - 0.6, 0) + more * 1.4, MOSS:Lerp(STONE, k / 7), M.Cobblestone, { CastShadow = true }, sides), 900)
			far(part("WallCap", V3(2.8, 0.5, v - u + 0.5), cf * CFrame.new(0, h + 0.35, 0) + more * 1.4, STONE, M.Slate, nil, sides), 500)
			walls += 1
			return
		end
		far(part("StoneEdge", V3(1.8, 0.7, v - u + 0.1), cf * CFrame.new(0, -0.15, 0) + more * 0.9, STONE, M.Concrete, nil, sides), 700)
		for _, y in { 1.25, 2.9 } do
			far(part("LogRail", V3(v - u + 0.6, 0.5, 0.5), cf * CFrame.new(0, y, 0) * CFrame.Angles(0, math.pi / 2, 0) + more * 1.2, CANE, M.Wood, { Shape = Enum.PartType.Cylinder, CanCollide = false, CanQuery = false }, sides), 330)
		end
		far(part("LogPost", V3(3.7, 0.75, 0.75), CFrame.new(p + more * 1.2 + up * 1.75) * LAY, CANE:Lerp(BLACK, 0.18), M.Wood, { Shape = Enum.PartType.Cylinder, CanCollide = false, CanQuery = false }, sides), 380)
		fences += 1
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
for r, run in D.rails do
	for i = 2, #run do
		local p, q = run[i - 1], run[i]
		local a, b = V3(p[1], p[3] + delta(p[1], p[2]), p[2]), V3(q[1], q[3] + delta(q[1], q[2]), q[2])
		if ((b - a) * flat).Magnitude > 0.5 then
			local d = ((b - a) * flat).Unit
			local more = V3(d.Z, 0, -d.X)
			local mid = (a + b) / 2
			if tar(mid.X + more.X * 2.5, mid.Z + more.Z * 2.5) then
				more = -more
			end
			local h = if p[4] > 0 and q[4] > 0 then math.floor((p[4] + q[4]) * 2 + 0.5) / 4 else 0
			side(a + more * 0.5, b + more * 0.5, h, more, LANES)
		end
	end
	if r % 4 == 0 then
		task.wait()
	end
end
-- old leaves on the lanes, in thin drifts
local rng = Random.new(5)
local function leaves(at, n, size, parent, name, id, lift)
	local side_ = (Vector3.xAxis - n * n.X).Unit
	local p = part(name, V3(size, 0.1, size), CFrame.fromMatrix(at + n * lift, side_, n) * CFrame.Angles(0, rng:NextNumber(0, 6.28), 0), STONE, M.SmoothPlastic, { CanCollide = false, CanQuery = false, Transparency = 1 }, parent)
	local d = Instance.new("Decal")
	d.Face, d.Texture, d.Color3, d.Parent = Enum.NormalId.Top, id, if id == LITTER then rgb(176, 128, 96) else rgb(255, 255, 255), p -- brown needles
	return p
end
local drifts = 0
for _, run in D.rails do
	for i = 3, #run - 2, 3 do
		if rng:NextNumber() < 0.62 then
			local p, q = run[i], run[i + 1]
			local d = (V3(q[1] - p[1], 0, q[2] - p[2])).Unit
			local s = V3(d.Z, 0, -d.X)
			if not tar(p[1] + s.X * 5, p[2] + s.Z * 5) then
				s = -s
			end
			local size = rng:NextNumber(7, 11)
			local c = V3(p[1], 0, p[2]) + s * (size * 0.6)
			local hit = workspace:Raycast(V3(c.X, TOP, c.Z), V3(0, -TOP - 60, 0), onTar)
			if hit then
				leaves(hit.Position, hit.Normal, size, sides, "LeafDrift", LITTER, 0.05)
				drifts += 1
			end
		end
	end
end

-- 4. Stairs on foot { name, points, height at both ends }; red gates over the way up to the shrine
local stairs, things = sub("Stairs"), sub("Places")
local steps = 0
for _, s in B.stairs do
	local line, pts, dist, nextAt, total = s.p, {}, 0, 0.6, 0
	for i = 2, #line do
		total += (V3(line[i][1] - line[i - 1][1], 0, line[i][2] - line[i - 1][2])).Magnitude
	end
	for i = 2, #line do
		local a, b = V3(line[i - 1][1], 0, line[i - 1][2]), V3(line[i][1], 0, line[i][2])
		local l = (b - a).Magnitude
		while nextAt <= dist + l do
			local q = a:Lerp(b, (nextAt - dist) / l)
			table.insert(pts, { q, (b - a).Unit, bed(q.X, q.Z) or 0, nextAt / total })
			nextAt += 2.6
		end
		dist += l
	end
	local n, y = #pts, {}
	local first, last = s.y[1] + delta(line[1][1], line[1][2]), s.y[2] + delta(line[#line][1], line[#line][2])
	for i, q in pts do -- near the ground, level with the road or terrace at both ends
		local t = q[4]
		local k = math.clamp(math.min(t, 1 - t) * 5, 0, 1)
		y[i] = (first * (1 - t) + last * t) * (1 - k) + (q[3] + 0.3) * k
		if s.name == "dam" then -- beside the lake's wall: evenly up, on a solid base of stone
			y[i] = first * (1 - t) + last * t
		end
	end
	y[1], y[n] = first - 0.1, last + 0.1
	for _ = 1, 3000 do -- no step under the ground, none higher than 1.8 (the way up to the fire tower is steep: 200 rounds left steps of 2.2, too high to walk)
		for i = 2, n - 1 do
			y[i] = math.max(y[i], pts[i][3] + 0.25)
		end
		for i = 2, n do
			local e = y[i] - y[i - 1]
			if math.abs(e) > 1.8 then
				local m = (math.abs(e) - 1.8) * math.sign(e)
				if i == 2 then
					y[i] -= m
				elseif i == n then
					y[i - 1] += m
				else
					y[i] -= m / 2
					y[i - 1] += m / 2
				end
			end
		end
	end
	for i, q in pts do
		local depth = math.max(1.4, y[i] - q[3] + 1.6)
		local k = 126 + i * 7 % 22
		local high = depth > 5 -- a tall stair: slabs on a base of old rubble stone with moss, hand rails of round timber
		local wide, face = 7.4 + i * 5 % 3 * 0.3, CFrame.lookAt(q[1] + up * y[i], q[1] + up * y[i] + q[2])
		local tone = if s.name == "peak" and y[i] > 770 then rgb(k + 62, k + 68, k + 74) else rgb(k, k + 2, k - 12)
		local slab = if high then 1.5 else depth
		far(part("Step", V3(wide, slab, 2.75), face * CFrame.new(0, -slab / 2, 0), tone, M.Slate, { CastShadow = true }, stairs), if s.name == "peak" then 1000 else 600)
		if high then
			local h = depth - 1.4
			local broad = 6.5 + i * 7 % 4 * 0.35
			far(part("StairBase", V3(broad, h, 2.8), face * CFrame.new(0, -1.4 - h / 2, 0), rgb(104 + i * 11 % 24, 100 + i * 11 % 22, 86 + i * 5 % 14), M.Cobblestone, { CastShadow = true }, stairs), 900)
			for _, sx in { -1, 1 } do
				if (i + sx) % 3 == 0 then
					local m = math.min(h * 0.6, 3 + i * 13 % 7)
					far(part("Moss", V3(0.35, m, 2.2 + i % 2), face * CFrame.new(sx * (broad / 2 + 0.05), -1.7 - (i * 17 % 10) / 10 * (h - m) - m / 2, 0), rgb(74 + i * 7 % 18, 96 + i * 5 % 16, 50), M.Grass, GHOST, stairs), 420)
				end
			end
		end
		if (high and i % 4 == 1 or s.name == "peak" and i % 7 == 3) and i < n - 2 and i > 2 then
			local j = math.min(n, i + (if s.name == "peak" and not high then 7 else 4))
			for _, sx in { -1, 1 } do
				local a = (face * CFrame.new(sx * 3.5, 0, 0)).Position
				local b = (CFrame.lookAt(pts[j][1] + up * y[j], pts[j][1] + up * y[j] + pts[j][2]) * CFrame.new(sx * 3.5, 0, 0)).Position
				for _, l in { { a - up * 0.6, a + up * 3.4, 0.6 }, { a + up * 3, b + up * 3, if high then 0.45 else 0.22 } } do
					far(part("StairRail", V3((l[2] - l[1]).Magnitude, l[3], l[3]), CFrame.lookAt((l[1] + l[2]) / 2, l[2], if l[1].X == l[2].X and l[1].Z == l[2].Z then Vector3.xAxis else up) * CFrame.Angles(0, math.pi / 2, 0), CANE, M.Wood, { Shape = Enum.PartType.Cylinder, CanCollide = false, CanQuery = false }, stairs), 420)
				end
			end
		end
		steps += 1
	end
	if s.name == "gates" then
		for i = 3, n - 1, 5 do
			local q = pts[i]
			local cf = CFrame.lookAt(q[1] + up * y[i], q[1] + up * y[i] + q[2])
			for _, sx in { -1, 1 } do
				local c = (cf * CFrame.new(sx * 5, 0, 0)).Position
				local foot = math.min(bed(c.X, c.Z) or y[i], y[i]) - 1
				local h = y[i] + 11.5 - foot
				far(part("Torii", V3(h, 1.05, 1.05), CFrame.new(c.X, foot + h / 2, c.Z) * LAY, RED, M.Wood, { Shape = Enum.PartType.Cylinder, CastShadow = true }, stairs), 700)
				far(part("ToriiFoot", V3(3, 1.4, 1.4), CFrame.new(c.X, foot + 1.6, c.Z) * LAY, BLACK, M.Wood, { Shape = Enum.PartType.Cylinder }, stairs), 500)
			end
			far(part("Torii", V3(12.4, 0.9, 0.9), cf * CFrame.new(0, 9.2, 0), RED, M.Wood, nil, stairs), 700)
			far(part("Torii", V3(14.8, 1.1, 1.2), cf * CFrame.new(0, 11.4, 0), RED, M.Wood, nil, stairs), 700)
			far(part("Torii", V3(15.8, 0.5, 1.7), cf * CFrame.new(0, 12.2, 0), BLACK, M.Wood, { CastShadow = true }, stairs), 700)
		end
	end
end
for _, o in D.openings do -- people walk through, cars don't
	local y = o[3] + delta(o[1], o[2])
	part("Bollard", V3(4.4, 1.4, 1.4), CFrame.new(o[1], y + 1.6, o[2]) * LAY, STONE, M.Slate, { Shape = Enum.PartType.Cylinder, CastShadow = true }, stairs)
	part("BollardWall", V3(10, 1.4, 1.4), CFrame.new(o[1], y + 5, o[2]) * LAY, STONE, M.SmoothPlastic, { Shape = Enum.PartType.Cylinder, Transparency = 1, CanQuery = false }, stairs)
end

-- 5. Lights and places
local warm = rgb(255, 206, 140)
local function glow(at, range, bright)
	local p = part("PostLight", V3(0.4, 0.4, 0.4), CFrame.new(at), warm, M.Neon, { CanCollide = false, CanQuery = false, Transparency = 1 }, things)
	p:SetAttribute("NeonColor", p.Color)
	local g = Instance.new("PointLight")
	g.Range, g.Brightness, g.Color, g.Shadows, g.Parent = range, bright, rgb(255, 186, 112), false, p
	CS:AddTag(p, "StreetLight")
end
local function place(kitName, name, cf, limit, parent, dark) -- dark: without its own lights
	local from = store:FindFirstChild(kitName)
	local src = from and from:FindFirstChild(name)
	if not src then
		missing[name] = (missing[name] or 0) + 1
		return nil
	end
	local m, lit = src:Clone(), false
	m:PivotTo(cf)
	for _, p in m:GetDescendants() do
		if p:IsA("Light") then
			p.Shadows = false
			if lit or dark then
				p:Destroy()
			end
			lit = true
		elseif p:IsA("BasePart") then
			p.Anchored, p.CanTouch = true, false
			if p.Material == M.Neon and not CS:HasTag(p, "NeonSign") and not CS:HasTag(p, "StreetLight") then
				p:SetAttribute("NeonColor", p:GetAttribute("NeonColor") or p.Color)
				CS:AddTag(p, "StreetLight")
			end
			far(p, limit)
		end
	end
	m.Parent = parent or things
	return m
end
local function strings(a, b, n) -- poles and round paper lanterns from a to b
	local last
	for _, q in { a, b } do
		part("LanternPole", V3(0.6, 15, 0.6), CFrame.new(q + up * 7.5), BLACK, M.Wood, nil, things)
	end
	for i = 0, n do
		local u = i / n
		local q = a:Lerp(b, u) + up * (14.6 - 2.6 * 4 * u * (1 - u))
		if last then
			far(part("LanternString", V3(0.12, 0.12, (q - last).Magnitude), CFrame.lookAt((q + last) / 2, q), BLACK, M.SmoothPlastic, GHOST, things), 280)
		end
		if i > 0 and i < n and i % 2 == 0 then
			local l = part("PaperLantern", V3(1.9, 1.7, 1.7), CFrame.new(q - up * 1.1) * LAY, if i % 4 == 0 then rgb(196, 98, 58) else rgb(206, 154, 98), M.Neon, { Shape = Enum.PartType.Cylinder, CanCollide = false, CanQuery = false }, things)
			l:SetAttribute("NeonColor", l.Color)
			CS:AddTag(l, "StreetLight")
			far(l, 600)
		end
		last = q
	end
	glow((a + b) / 2 + up * 10, 30, 0.5)
end
local HOUSE = CFrame.Angles(0, math.pi, 0) -- the kits' models look to -Z
local function level(x, z, y)
	return tar(x, z) or y
end
local function log(a, b, thick, colour, parent, limit)
	return far(part("Log", V3((b - a).Magnitude, thick, thick), CFrame.lookAt((a + b) / 2, b) * CFrame.Angles(0, math.pi / 2, 0), colour, M.Wood, { Shape = Enum.PartType.Cylinder, CastShadow = true }, parent), limit)
end
	local function room(q) -- a level place: middle, half sizes, height
		local x, z = (q[1] + q[3]) / 2, (q[2] + q[4]) / 2
		return x, z, (q[3] - q[1]) / 2, (q[4] - q[2]) / 2, level(x, z, q[5])
	end
	local WOOD, ROOF = rgb(118, 88, 60), rgb(58, 62, 60)
	local function cabin(cf, tone) -- log cabin 18 wide, 13 deep, porch towards -Z; walls of round logs, roof of dark shingles, chimney with smoke
		local wood = WOOD:Lerp(BLACK, tone)
		part("CabinCore", V3(17, 9.4, 12), cf * CFrame.new(0, 5.2, 1), wood:Lerp(BLACK, 0.25), M.WoodPlanks, { CastShadow = true }, things)
		far(part("CabinFloor", V3(20, 1, 20), cf * CFrame.new(0, 0.35, -1.5), wood, M.WoodPlanks, nil, things), 700)
		for k = 0, 7 do
			local y = 1.4 + k * 1.15
			for _, q in { { 0, -5.1, 19, 0 }, { 0, 7.1, 19, 0 }, { -8.6, 1, 14, 1 }, { 8.6, 1, 14, 1 } } do
				if q[2] ~= -5.1 or k > 5 then -- the front stays free for door and window
					far(part("CabinLog", V3(q[3], 1.15, 1.15), cf * CFrame.new(q[1], y + q[4] * 0.55, q[2]) * CFrame.Angles(0, q[4] * math.pi / 2, 0), wood:Lerp(STONE, k * 5 % 3 * 0.07), M.Wood, { Shape = Enum.PartType.Cylinder, CanCollide = false, CanQuery = false }, things), 420)
				end
			end
		end
		for _, sx in { -1, 1 } do -- roof over house and porch
			part("CabinRoof", V3(12.6, 0.8, 21), cf * CFrame.new(sx * 5.1, 12.7, -1.2) * CFrame.Angles(0, 0, -sx * 0.6), ROOF, M.Slate, { CastShadow = true }, things)
			far(part("CabinMoss", V3(4.6, 0.5, 8), cf * CFrame.new(sx * 7.4, 11.75, -5.5) * CFrame.Angles(0, 0, -sx * 0.6), rgb(86, 108, 56), M.Grass, GHOST, things), 420)
			far(part("CabinMoss", V3(3, 0.5, 5.4), cf * CFrame.new(sx * 3, 14.75, 4) * CFrame.Angles(0, 0, -sx * 0.6), rgb(78, 100, 54), M.Grass, GHOST, things), 420)
			log((cf * CFrame.new(sx * 8.6, 0.8, -10.6)).Position, (cf * CFrame.new(sx * 8.6, 10.6, -10.6)).Position, 0.8, wood, things, 500)
		end
		for k = 0, 3 do -- gables
			for _, z in { -5.1, 7.1 } do
				far(part("CabinGable", V3(15.4 - k * 4.2, 1.5, 0.8), cf * CFrame.new(0, 10.5 + k * 1.4, z), wood, M.WoodPlanks, GHOST, things), 700)
			end
		end
		far(part("CabinDoor", V3(4, 7.4, 0.3), cf * CFrame.new(-4, 4.5, -5.2), rgb(86, 48, 34), M.Wood, nil, things), 400)
		for _, q in { { 3.4, -5.2, 0 }, { -9.2, 1, 1 }, { 9.2, 1, 1 } } do
			local w = part("CabinWindow", V3(4.6, 3.4, 0.3), cf * CFrame.new(q[1], 5.6, q[2]) * CFrame.Angles(0, q[3] * math.pi / 2, 0), rgb(214, 158, 92), M.Neon, { CanCollide = false, CanQuery = false }, things)
			w:SetAttribute("NeonColor", w.Color)
			CS:AddTag(w, "StreetLight")
			far(w, 700)
			for _, d in { V3(0.3, 3.6, 0.5), V3(4.8, 0.3, 0.5) } do
				far(part("WindowBar", d, w.CFrame, BLACK, M.Wood, GHOST, things), 260)
			end
		end
		part("Chimney", V3(2.6, 9, 2.6), cf * CFrame.new(5.6, 13.4, 5), rgb(112, 108, 102), M.Cobblestone, { CastShadow = true }, things)
		local pot = part("SmokeSource", V3(1.6, 0.4, 1.6), cf * CFrame.new(5.6, 18, 5), BLACK, M.Slate, GHOST, things)
		local e = Instance.new("ParticleEmitter")
		e.Texture, e.Rate, e.Lifetime, e.Speed = "rbxasset://textures/particles/smoke_main.dds", 2, NumberRange.new(4, 6), NumberRange.new(2, 3)
		e.Size, e.LightInfluence, e.WindAffectsDrag, e.Drag = NumberSequence.new(1.6, 6), 1, true, 0.4
		e.Transparency, e.Color, e.Parent = NumberSequence.new(0.78, 1), ColorSequence.new(rgb(206, 208, 206)), pot
		glow((cf * CFrame.new(0, 7.6, -8)).Position, 26, 0.6)
	end
local function campfire(f) -- stones, logs to sit on, flame and light
	for k = 0, 8 do
		local a = k * math.pi * 2 / 9
		far(part("FireStone", V3(1.3, 1.1, 1), CFrame.new(f + V3(math.cos(a) * 2.6, 0.4, math.sin(a) * 2.6)) * CFrame.Angles(0, -a, 0.2), rgb(96 + k * 9 % 24, 94, 90), M.Slate, nil, things), 350)
	end
	for k = 0, 3 do
		local a = k * math.pi / 2 + 0.4
		local out = V3(math.cos(a), 0, math.sin(a))
		log(f + out * 1.7 + up * 0.3, f - out * 0.2 + up * 2, 0.5, rgb(52, 38, 28), things, 350)
		if k > 0 then
			local side_ = V3(-out.Z, 0, out.X)
			log(f + out * 8.5 - side_ * 4 + up * 0.8, f + out * 8.5 + side_ * 4 + up * 0.8, 1.6, rgb(92, 70, 50), things, 500)
		end
	end
	local flame = part("CampFire", V3(1.6, 1.2, 1.6), CFrame.new(f + up * 0.9), rgb(255, 128, 40), M.Neon, { Transparency = 0.35, CanCollide = false, CanQuery = false }, things)
	local fire = Instance.new("ParticleEmitter")
	fire.Texture, fire.Rate, fire.Lifetime, fire.Speed = "rbxasset://textures/particles/fire_main.dds", 16, NumberRange.new(0.6, 1.1), NumberRange.new(3, 5)
	fire.Size, fire.LightEmission, fire.LightInfluence = NumberSequence.new(2.2, 0.3), 0.8, 0
	fire.Color = ColorSequence.new(rgb(255, 176, 84), rgb(255, 92, 32))
	fire.Transparency, fire.SpreadAngle, fire.EmissionDirection, fire.Parent = NumberSequence.new(0.35, 1), Vector2.new(12, 12), Enum.NormalId.Top, flame
	local light = Instance.new("PointLight")
	light.Range, light.Brightness, light.Color, light.Shadows, light.Parent = 54, 2.4, rgb(255, 150, 70), false, flame
end
local function tent(t, c) -- two slanted cloths over a ridge, open towards -Z
	for _, s in { -1, 1 } do
		far(part("Tent", V3(0.25, 8.6, 11), t * CFrame.new(s * 2.7, 3.35, 0) * CFrame.Angles(0, 0, s * 0.68), c, M.Fabric, { CastShadow = true }, things), 700)
	end
	log((t * CFrame.new(0, 6.6, -6)).Position, (t * CFrame.new(0, 6.6, 6)).Position, 0.35, BLACK, things, 300)
	far(part("TentFloor", V3(9.6, 0.15, 10.6), t * CFrame.new(0, 0.1, 0), c:Lerp(BLACK, 0.5), M.Fabric, GHOST, things), 300)
end
local function telescope(at, turn)
	log(at, at + up * 4.2, 0.6, rgb(70, 76, 78), things, 350)
	far(part("Telescope", V3(2.6, 1.1, 1.1), CFrame.new(at + up * 4.8) * CFrame.Angles(0, turn, 0) * CFrame.Angles(0, 0, 0.12), rgb(92, 104, 104), M.Metal, { Shape = Enum.PartType.Cylinder }, things), 350)
end
local PLACES = {
	W = function()
		do -- shrine in the cedars: hall at the back, paved court, looks south down the long stair of gates
			local x, z, _, _, y = table.unpack(D.terraces[1])
			far(part("Paving", V3(84, 1.4, 58), CFrame.new(x, y - 0.35, z), rgb(118, 120, 108), M.Cobblestone, nil, things), 900)
			place("KiriKit", "Kiri_TempleHall", CFrame.new(x, y + 0.35, z - 7) * HOUSE, 1100)
			for _, s in { -1, 1 } do
				place("KitaKit", "Kita_LanternPost", CFrame.new(x + s * 11, y + 0.35, z + 26) * HOUSE, 600)
				place("KitaKit", "Kita_LanternPost", CFrame.new(x + s * 34, y + 0.35, z + 14) * HOUSE, 600)
			end
			glow(V3(x, y + 9, z + 22), 42, 0.7)
			place("CityKit", "Street_Bench_Wood", CFrame.new(x - 36, y + 0.35, z + 4) * CFrame.Angles(0, -math.pi / 2, 0), 350)
		end
		do -- platform of planks in front of Ryusei Falls
			local x, z, w, d, y = table.unpack(D.terraces[2])
			y += 0.9 -- the bank beside the water stays as it was (wetNear) and is up to 0.5 higher than the terrace; its grass would grow through the planks
			terrain:ReplaceMaterial(Region3.new(V3(x - w, y - 12, z - d), V3(x + w, y + 4, z + d)):ExpandToGrid(4), 4, M.Grass, M.Ground)
			for k = 0, 12 do
				far(part("Plank", V3(w * 2 - 2, 0.6, 1.9), CFrame.new(x, y + 0.35, z - d + 1 + k * 2), rgb(112 + k * 7 % 18, 88 + k * 5 % 14, 62), M.WoodPlanks, nil, things), 700)
			end
			for _, s in { { -w + 1, -d + 0.6, w - 1, -d + 0.6 }, { -w + 1, -d + 0.6, -w + 1, d - 1 }, { w - 1, -d + 0.6, w - 1, d - 1 } } do
				local a, b = V3(x + s[1], y + 0.6, z + s[2]), V3(x + s[3], y + 0.6, z + s[4])
				log(a + up * 3.4, b + up * 3.4, 0.5, CANE, things, 420)
				log(a + up * 1.8, b + up * 1.8, 0.4, CANE, things, 420)
				local n = math.ceil((b - a).Magnitude / 9)
				for k = 0, n do
					local q = a:Lerp(b, k / n)
					log(q - up * 2, q + up * 3.8, 0.7, CANE, things, 420)
				end
			end
			place("CityKit", "Street_Bench_Wood", CFrame.new(x - 10, y + 0.65, z + 4), 350)
			place("CityKit", "Street_Bench_Wood", CFrame.new(x + 10, y + 0.65, z + 4), 350)
			place("KitaKit", "Kita_LanternPost", CFrame.new(x + w - 4, y + 0.65, z + d - 3), 500)
			glow(V3(x, y + 8, z), 30, 0.5)
		end
		do -- camp: fire, logs to sit on, two tents, a stall, a string of lanterns
			local x, z, w, d = B.camp[1], B.camp[2], B.camp[3], B.camp[4]
			local y = level(x, z, B.camp[5])
			local f = V3(x - 22, y, z)
			for k = 0, 8 do
				local a = k * math.pi * 2 / 9
				far(part("FireStone", V3(1.3, 1.1, 1), CFrame.new(f + V3(math.cos(a) * 2.6, 0.4, math.sin(a) * 2.6)) * CFrame.Angles(0, -a, 0.2), rgb(96 + k * 9 % 24, 94, 90), M.Slate, nil, things), 350)
			end
			for k = 0, 3 do
				local a = k * math.pi / 2 + 0.4
				local out = V3(math.cos(a), 0, math.sin(a))
				log(f + out * 1.7 + up * 0.3, f - out * 0.2 + up * 2, 0.5, rgb(52, 38, 28), things, 350)
				if k > 0 then
					local side_ = V3(-out.Z, 0, out.X)
					log(f + out * 8.5 - side_ * 4 + up * 0.8, f + out * 8.5 + side_ * 4 + up * 0.8, 1.6, rgb(92, 70, 50), things, 500)
				end
			end
			local flame = part("CampFire", V3(1.6, 1.2, 1.6), CFrame.new(f + up * 0.9), rgb(255, 128, 40), M.Neon, { Transparency = 0.35, CanCollide = false, CanQuery = false }, things)
			local fire = Instance.new("ParticleEmitter")
			fire.Texture, fire.Rate, fire.Lifetime, fire.Speed = "rbxasset://textures/particles/fire_main.dds", 16, NumberRange.new(0.6, 1.1), NumberRange.new(3, 5)
			fire.Size, fire.LightEmission, fire.LightInfluence = NumberSequence.new(2.2, 0.3), 0.8, 0
			fire.Color = ColorSequence.new(rgb(255, 176, 84), rgb(255, 92, 32))
			fire.Transparency, fire.SpreadAngle, fire.EmissionDirection, fire.Parent = NumberSequence.new(0.35, 1), Vector2.new(12, 12), Enum.NormalId.Top, flame
			local light = Instance.new("PointLight")
			light.Range, light.Brightness, light.Color, light.Shadows, light.Parent = 54, 2.4, rgb(255, 150, 70), false, flame
			for k, c in { rgb(152, 104, 54), rgb(70, 92, 74) } do -- tents: two slanted cloths over a ridge
				local t = CFrame.new(x + 12 + k * 13, y, z - d + 9)
				for _, s in { -1, 1 } do
					far(part("Tent", V3(0.25, 8.6, 11), t * CFrame.new(s * 2.7, 3.35, 0) * CFrame.Angles(0, 0, s * 0.68), c, M.Fabric, { CastShadow = true }, things), 700)
				end
				log((t * CFrame.new(0, 6.6, -6)).Position, (t * CFrame.new(0, 6.6, 6)).Position, 0.35, BLACK, things, 300)
				far(part("TentFloor", V3(9.6, 0.15, 10.6), t * CFrame.new(0, 0.1, 0), c:Lerp(BLACK, 0.5), M.Fabric, GHOST, things), 300)
			end
			place("CityKit", "Cart_Oden", CFrame.new(x + w - 8, y, z + d - 9) * CFrame.Angles(0, math.pi / 2, 0), 600)
			strings(V3(x - 34, y, z - d + 2), V3(x + 2, y, z - d + 2), 10)
		end
		do -- lookout on the Skyline: benches, coin telescope, vending machine; bays along the road's side
			local x, north, south, w = B.look[1], B.look[2], B.look[3], B.look[4]
			local y = level(x, south - 12, B.look[5])
			for k = -1, 1 do
				place("CityKit", "Street_Bench_Wood", CFrame.new(x + k * 22, y, south - 5) * HOUSE, 400)
			end
			log(V3(x + 11, y, south - 3.5), V3(x + 11, y + 4.2, south - 3.5), 0.6, rgb(70, 76, 78), things, 350)
			far(part("Telescope", V3(2.6, 1.1, 1.1), CFrame.new(x + 11, y + 4.8, south - 3.5) * CFrame.Angles(0, math.pi / 2, 0) * CFrame.Angles(0, 0, 0.12), rgb(92, 104, 104), M.Metal, { Shape = Enum.PartType.Cylinder }, things), 350)
			place("KiriKit", "Kiri_VendingMachine", CFrame.new(x - w + 6, y, south - 9) * CFrame.Angles(0, -math.pi / 2, 0), 450)
			for k = 0, 5 do
				far(part("BayLine", V3(0.5, 0.1, 14), CFrame.new(x - 25 + k * 10, y + 0.03, south - 20), rgb(214, 208, 196), M.SmoothPlastic, GHOST, things), 450)
			end
			place("KitaKit", "Kita_LanternPost", CFrame.new(x + w - 5, y, south - 6), 600)
			glow(V3(x, y + 9, south - 8), 34, 0.5)
		end
	end,
	M = function()
		do -- cabins below the lake's wall: two houses, a fire, a pile of wood
			local x, z, w, d, y = room(B.cabins)
			cabin(CFrame.new(x - w + 11, y, z - 13) * CFrame.Angles(0, -math.pi / 2, 0), 0.05)
			cabin(CFrame.new(x - w + 11, y, z + 14) * CFrame.Angles(0, -math.pi / 2, 0), 0.22)
			for r = 0, 2 do
				for k = 0, 4 - r do
					log(V3(x - 14 + (k + r / 2) * 1.5, y + 0.75 + r * 1.3, z - d + 2), V3(x - 14 + (k + r / 2) * 1.5, y + 0.75 + r * 1.3, z - d + 8), 1.4, WOOD, things, 320)
				end
			end
			place("CityKit", "Traffic_KeiVan_V2", CFrame.new(x + 6, y, z + d - 7) * CFrame.Angles(0, math.pi / 2, 0), 700)
			place("CityKit", "Street_Bench_Wood", CFrame.new(x + w - 14, y, z - d + 4) * HOUSE, 350)
			place("KitaKit", "Kita_LanternPost", CFrame.new(x + w - 22, y, z - d + 4) * HOUSE, 600)
			glow(V3(x + w - 22, y + 8, z - d + 5), 34, 0.6)
		end
		do -- on the lake's wall: a small square and a jetty with two rowing boats
			local x, z, w, d, y = table.unpack(D.terraces[1])
			far(part("Paving", V3(w * 2 - 4, 1.2, d * 2 - 4), CFrame.new(x, y - 0.3, z), rgb(118, 120, 108), M.Cobblestone, nil, things), 900)
			local hit = workspace:Raycast(V3(x, y + 40, z - 70), V3(0, -100, 0), ray)
			if hit and hit.Material == M.Water then
				local wet = hit.Position.Y
				local top, a, b = wet + 1.9, z - d, z - 72
				local first = CFrame.lookAt(V3(x, y + 0.2, z - d + 3), V3(x, top, a - 7))
				local len = (V3(x, top, a - 7) - first.Position).Magnitude
				far(part("JettyRamp", V3(7, 0.6, len + 0.6), first * CFrame.new(0, -0.3, -len / 2), WOOD, M.WoodPlanks, { CastShadow = true }, things), 900)
				far(part("Jetty", V3(7, 0.6, a - 7 - b), CFrame.new(x, top - 0.3, (a - 7 + b) / 2), WOOD, M.WoodPlanks, { CastShadow = true }, things), 900)
				far(part("Jetty", V3(22, 0.6, 7), CFrame.new(x, top - 0.3, b - 3.5), WOOD, M.WoodPlanks, { CastShadow = true }, things), 900)
				for q = a - 10, b, -10 do
					for _, s in { -3.4, 3.4 } do
						local foot = math.max((bed(x + s, q) or wet - 12) - 1.5, wet - 30)
						log(V3(x + s, foot, q), V3(x + s, top + 1.6, q), 0.9, rgb(84, 64, 46), things, 600)
					end
				end
				place("KitaKit", "Kita_LanternPost", CFrame.new(x + 8, top, b - 4), 800)
				glow(V3(x + 8, top + 7, b - 4), 34, 0.6)
				for _, q in { { 9, b + 14, 8 }, { -9, b + 24, 172 } } do
					local cf = CFrame.new(x + q[1], wet - 0.15, q[2]) * CFrame.Angles(0, math.rad(q[3]), 0)
					local boat = place("ForestKit", "Rowing_Boat", cf, 800)
					if boat then
						boat:SetAttribute("Rest", cf) -- rocks on the water: LakeLife
						CS:AddTag(boat, "LakeBoat")
					end
				end
			else
				missing["water at the jetty"] = 1
			end
			for _, s in { -1, 1 } do
				place("CityKit", "Street_Bench_Wood", CFrame.new(x + s * 14, y + 0.3, z - d + 5), 350)
				place("KitaKit", "Kita_LanternPost", CFrame.new(x + s * 20, y + 0.3, z - 2), 600)
			end
			glow(V3(x, y + 9, z), 40, 0.6)
		end
		do -- the old fire tower over the Skyline: 93 high, stairs to the top, wide view
			local x, z, _, _, y = table.unpack(D.terraces[2])
			local cf = CFrame.new(x, y + 0.3, z)
			part("Paving", V3(31, 2, 31), CFrame.new(x, y - 0.7, z), rgb(118, 120, 108), M.Cobblestone, nil, things)
			local m = place("KitaKit", "Kita_FireTower", cf, 3200)
			if m and m:FindFirstChild("Body") then -- invisible boxes instead of the body, as in BuildKita: else the hatch is shut. In metres
				m.Body.CanCollide, m.Body.CanQuery = false, false
				local function block(x0, x1, y0, y1, z0, z1)
					part("TowerBlock", V3(x1 - x0, y1 - y0, z1 - z0) / 0.28, cf * CFrame.new(V3(x0 + x1, y0 + y1, z0 + z1) / 0.56), STONE, M.SmoothPlastic, { Transparency = 1, CanQuery = false }, m)
				end
				block(-3.4, 3.4, 19.4, 19.6, -3.4, 1.84)
				block(1, 3.4, 19.4, 19.6, 1.84, 3.4)
				block(-3.4, -1.6, 19.4, 19.6, 1.84, 3.4)
				block(-1.6, 1, 19.4, 19.6, 3.26, 3.4)
				block(-1.75, 1.75, 19.6, 23, -1.75, 1.75)
				block(1, 1.08, 19.6, 20.7, 1.8, 3.4)
				for _, u in { -3.35, 3.25 } do
					block(-3.4, 3.4, 19.6, 20.72, u, u + 0.1)
					block(u, u + 0.1, 19.6, 20.72, -3.4, 3.4)
				end
				for _, u in { -1, 1 } do
					for _, v in { -1, 1 } do
						local a, b = cf * (V3(u * 3.18, 0, v * 3.18) / 0.28), cf * (V3(u * 2.4, 19.4, v * 2.4) / 0.28)
						part("TowerBlock", V3(1.3, 1.3, (b - a).Magnitude), CFrame.lookAt((a + b) / 2, b), STONE, M.SmoothPlastic, { Transparency = 1, CanQuery = false }, m)
					end
				end
			end
			glow(V3(x, y + 74, z), 50, 0.7)
			glow(V3(x, y + 9, z + 12), 34, 0.5)
		end
		do -- paddock inside the ridge circuit: three open tents, tyres, bays, food truck
			local x, z, w, d, y = room(B.paddock)
			for k, c in { rgb(150, 58, 46), rgb(62, 84, 104), rgb(158, 122, 62) } do
				local t = CFrame.new(x - 32 + (k - 1) * 17, y, z - d + 9)
				for _, sx in { -1, 1 } do
					for _, sz in { -1, 1 } do
						far(part("TentPole", V3(0.4, 8.4, 0.4), t * CFrame.new(sx * 7, 4.2, sz * 6), rgb(176, 178, 176), M.Metal, nil, things), 420)
					end
					far(part("PitTent", V3(7.9, 0.25, 13.2), t * CFrame.new(sx * 3.65, 9.7, 0) * CFrame.Angles(0, 0, -sx * 0.32), c, M.Fabric, { CastShadow = true, CanCollide = false }, things), 800)
				end
				far(part("PitBench", V3(8, 3, 2.2), t * CFrame.new(0, 1.5, -5), rgb(92, 70, 50), M.WoodPlanks, nil, things), 350)
				far(part("ToolBox", V3(2.6, 1.6, 1.5), t * CFrame.new(-2, 3.8, -5), c:Lerp(BLACK, 0.2), M.Metal, nil, things), 260)
				for r = 0, 2 do
					far(part("Tyre", V3(1, 2.8, 2.8), t * CFrame.new(5.4, 0.5 + r, -4.6) * LAY, rgb(34, 34, 36), M.Rubber, { Shape = Enum.PartType.Cylinder }, things), 300)
				end
				far(part("BayLine", V3(0.5, 0.1, 13), t * CFrame.new(-8.4, 0.05, 1), rgb(214, 208, 196), M.SmoothPlastic, GHOST, things), 450)
			end
			place("NishiKit", "Nishi_FoodTruck", CFrame.new(x + w - 15, y, z - d + 6) * HOUSE, 900)
			place("NishiKit", "Nishi_StartLights", CFrame.new(x + w - 3, y, z + d - 4), 500)
			for k = 0, 2 do
				place("CityKit", "Race_TyreWall", CFrame.new(x + w - 2, y, z - 8 + k * 8.6) * CFrame.Angles(0, math.pi / 2, 0), 600)
			end
			place("CityKit", "Kiri_ParkingLamp", CFrame.new(x - w + 3, y, z + 2) * CFrame.Angles(0, -math.pi / 2, 0), 700, nil, true)
			glow(V3(x - w + 6, y + 16, z + 2), 50, 0.7)
			glow(V3(x + 4, y + 8, z - d + 8), 34, 0.6)
		end
		do -- rest stop on the highest point of the pass: tea house, drinks, bays, benches with a view over the bamboo. The ground follows the road (4 %)
			local x, z, w, d = room(B.rest)
			local south = B.rest[4]
			local function at(px, pz)
				return level(px, pz, B.rest[5])
			end
			local tx, tz = x + w - 23, south - 17
			local ty = math.max(at(tx - 19, tz), at(tx + 19, tz))
			part("Paving", V3(44, 4, 31), CFrame.new(tx, ty - 1.9, tz), rgb(118, 120, 108), M.Cobblestone, nil, things)
			place("KitaKit", "Kita_TeaHouse", CFrame.new(tx, ty + 0.1, tz), 1100)
			glow(V3(tx, ty + 8, tz - 18), 36, 0.6)
			for k = 0, 1 do
				local px = tx - 25 - k * 4.5
				place("KiriKit", "Kiri_VendingMachine", CFrame.new(px, at(px, south - 4), south - 4), 450)
			end
			for k = 0, 1 do
				local px = x - w + 10 + k * 13
				place("CityKit", "Street_Bench_Wood", CFrame.new(px, at(px, south - 4), south - 4) * HOUSE, 400)
			end
			place("CityKit", "Cart_Soba", CFrame.new(x - w + 9, at(x - w + 9, z), z) * CFrame.Angles(0, -math.pi / 2, 0), 600)
			for k = 0, 4 do
				local px, pz = x - 26 + k * 10, B.rest[2] + 20
				far(part("BayLine", V3(0.5, 0.1, 13), CFrame.new(px, at(px, pz) + 0.05, pz), rgb(214, 208, 196), M.SmoothPlastic, GHOST, things), 450)
			end
			place("KitaKit", "Kita_LanternPost", CFrame.new(x - w + 5, at(x - w + 5, south - 6), south - 6), 600)
			glow(V3(x - w + 12, at(x - w + 12, south - 8) + 9, south - 8), 36, 0.6)
		end
	end,
	E = function()
		do -- camp on the plateau: hut, three tents round a fire, wood, lanterns; the middle stays free for turning
			local x, z, w, d, y = room(B.camp)
			cabin(CFrame.new(x + w - 11, y, z - 14) * CFrame.Angles(0, math.pi / 2, 0), 0.12)
			campfire(V3(x - w + 15, y, z - 4))
			for k, c in { rgb(158, 84, 52), rgb(72, 92, 78), rgb(166, 130, 70) } do
				tent(CFrame.new(x - w + 9 + (k - 1) * 13, y, z - d + 8) * HOUSE, c)
			end
			for r = 0, 2 do
				for k = 0, 3 - r do
					local q = V3(x + 10 + (k + r / 2) * 1.5, y + 0.75 + r * 1.3, z - d + 2)
					log(q, q + V3(0, 0, 6), 1.4, WOOD, things, 320)
				end
			end
			strings(V3(x - w + 3, y, z + 9), V3(x - w + 3, y, z - d + 17), 8)
			place("CityKit", "Traffic_KeiVan_V1", CFrame.new(x + w - 8, y, z + 12), 700)
		end
		do -- hot spring. Above: hut, bays, drinks. Below, down a stair: three pools of rock with steam and a wide view
			local x, z, w, d, y = room(B.spring)
			cabin(CFrame.new(x + w - 11, y, z + 5) * CFrame.Angles(0, math.pi / 2, 0), 0.3)
			place("KiriKit", "Kiri_VendingMachine", CFrame.new(x + w - 4, y, z - 11) * CFrame.Angles(0, math.pi / 2, 0), 450)
			place("CityKit", "Street_Bench_Wood", CFrame.new(x + 8, y, z + d - 4) * HOUSE, 350)
			place("KitaKit", "Kita_LanternPost", CFrame.new(x - w + 12, y, z + d - 4) * HOUSE, 600)
			glow(V3(x - w + 12, y + 8, z + d - 5), 34, 0.6)
			local px, pz, pw, pd, py = table.unpack(D.terraces[1])
			far(part("Paving", V3(pw * 2 - 3, 1.2, pd * 2 - 3), CFrame.new(px, py - 0.35, pz), rgb(112, 112, 102), M.Slate, nil, things), 900)
			for k, q in { { -13, 1, 8.5 }, { 6, -2, 6.5 }, { 23, 2, 8 } } do -- { x, z, radius }
				local c = V3(px + q[1], py + 0.25, pz + q[2])
				local n = math.floor(q[3] * 2.1)
				for i = 0, n - 1 do -- the rim: boulders of different size, the front lower so that you can step in
					local a = i / n * math.pi * 2
					local size = 2.5 + (i * 7 + k * 3) % 5 * 0.24
					local low = math.sin(a) > 0.75
					far(part("PoolStone", V3(size + 0.9, if low then 1.5 else size, size), CFrame.new(c + V3(math.cos(a) * q[3], (if low then 0.5 else size * 0.38), math.sin(a) * q[3])) * CFrame.Angles((i % 3 - 1) * 0.14, -a + math.pi / 2, (i % 2 - 0.5) * 0.24), rgb(92 + i * 11 % 26, 92 + i * 11 % 24, 86 + i * 5 % 16), M.Rock, { CastShadow = true }, things), 700)
				end
				far(part("PoolBed", V3(0.3, q[3] * 2, q[3] * 2), CFrame.new(c + up * 0.1) * LAY, rgb(78, 96, 92), M.Pebble, { Shape = Enum.PartType.Cylinder }, things), 500)
				far(part("HotWater", V3(0.5, q[3] * 2 - 0.6, q[3] * 2 - 0.6), CFrame.new(c + up * 1.15) * LAY, rgb(122, 186, 184), M.Glass, { Shape = Enum.PartType.Cylinder, Transparency = 0.3, CanCollide = false, CanQuery = false }, things), 700)
				local s = part("SteamSource", V3(q[3], 0.4, q[3]), CFrame.new(c + up * 1.6), STONE, M.SmoothPlastic, { Transparency = 1, CanCollide = false, CanQuery = false }, things)
				local e = Instance.new("ParticleEmitter")
				e.Texture, e.Enabled, e.Rate, e.Lifetime, e.Speed = "rbxasset://textures/particles/smoke_main.dds", false, 5, NumberRange.new(3, 5), NumberRange.new(1, 2.4)
				e.Size, e.RotSpeed, e.LightInfluence, e.WindAffectsDrag, e.Drag = NumberSequence.new(3, 8), NumberRange.new(-14, 14), 1, true, 0.5
				e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.25, 0.8), NumberSequenceKeypoint.new(1, 1) })
				e.Color, e.Parent = ColorSequence.new(rgb(232, 236, 234)), s
				CS:AddTag(s, "ForestPetals") -- the client switches on only the nearest
				glow(c + V3(0, 5, -q[3] - 1), 26, 0.6)
			end
			for i = 4, 22 do -- a screen of round timber against the slope, beside the stair
				local sx = px - pw + 3 + i * 3
				local h = 7 + i * 5 % 3 * 0.5
				far(part("ScreenPole", V3(h, 0.9, 0.9), CFrame.new(sx, py + h / 2, pz - pd + 1.5) * LAY, CANE:Lerp(WOOD, i * 3 % 4 / 4), M.Wood, { Shape = Enum.PartType.Cylinder, CanQuery = false }, things), 420)
			end
			for _, h in { 2, 5.5 } do
				log(V3(px - pw + 14, py + h, pz - pd + 2.2), V3(px - pw + 70, py + h, pz - pd + 2.2), 0.5, CANE, things, 420)
			end
			place("KitaKit", "Kita_LanternPost", CFrame.new(px - pw + 5, py + 0.25, pz + pd - 4) * HOUSE, 700)
			place("KitaKit", "Kita_LanternPost", CFrame.new(px + pw - 4, py + 0.25, pz - pd + 5) * HOUSE, 700)
		end
		do -- the top of Mount Hakuren, 916 high: red gate, small shrine, telescopes. Highest point of the map
			local x, z, w, d, y = table.unpack(D.terraces[2])
			far(part("Paving", V3(w * 2 - 3, 1.6, d * 2 - 3), CFrame.new(x, y - 0.5, z), rgb(150, 154, 156), M.Cobblestone, nil, things), 1500)
			local top = y + 0.3
			local g = CFrame.new(x - 2, top, z + d - 5) -- the gate, over the stair's upper end
			for _, sx in { -1, 1 } do
				far(part("Torii", V3(17, 1.5, 1.5), g * CFrame.new(sx * 7, 8, 0) * LAY, RED, M.Wood, { Shape = Enum.PartType.Cylinder, CastShadow = true }, things), 2600)
				far(part("ToriiFoot", V3(3, 2.1, 2.1), g * CFrame.new(sx * 7, 1.2, 0) * LAY, BLACK, M.Wood, { Shape = Enum.PartType.Cylinder }, things), 900)
			end
			far(part("Torii", V3(17.5, 1.2, 1.1), g * CFrame.new(0, 12.6, 0), RED, M.Wood, nil, things), 2600)
			far(part("Torii", V3(21, 1.5, 1.6), g * CFrame.new(0, 16, 0), RED, M.Wood, nil, things), 2600)
			far(part("Torii", V3(22.6, 0.7, 2.3), g * CFrame.new(0, 17.1, 0), BLACK, M.Wood, { CastShadow = true }, things), 2600)
			far(part("SnowCap", V3(22, 0.4, 2), g * CFrame.new(0, 17.6, 0), rgb(236, 240, 244), M.Snow, GHOST, things), 1200)
			local h = CFrame.new(x + 2, top, z - d + 7) * HOUSE -- the shrine looks to the gate
			far(part("ShrineBase", V3(9, 2.4, 7.5), h * CFrame.new(0, 1.2, 0), rgb(126, 128, 126), M.Cobblestone, { CastShadow = true }, things), 900)
			far(part("ShrineHouse", V3(5.6, 5, 4.4), h * CFrame.new(0, 4.9, 0.4), WOOD, M.WoodPlanks, { CastShadow = true }, things), 900)
			local door = part("ShrineLight", V3(2.6, 3.4, 0.2), h * CFrame.new(0, 4.6, -1.9), rgb(214, 158, 92), M.Neon, { CanCollide = false, CanQuery = false }, things)
			door:SetAttribute("NeonColor", door.Color)
			CS:AddTag(door, "StreetLight")
			far(door, 1500)
			for _, sx in { -1, 1 } do
				far(part("ShrineRoof", V3(5.4, 0.7, 7.6), h * CFrame.new(sx * 2.1, 8.6, 0) * CFrame.Angles(0, 0, -sx * 0.62), ROOF, M.Slate, { CastShadow = true }, things), 900)
				far(part("SnowCap", V3(4.8, 0.35, 7), h * CFrame.new(sx * 2.25, 9.1, 0) * CFrame.Angles(0, 0, -sx * 0.62), rgb(236, 240, 244), M.Snow, GHOST, things), 900)
				place("CityKit", "Street_Bench_Wood", CFrame.new(x + sx * 14, top, z - 2) * CFrame.Angles(0, sx * math.pi / 2, 0), 350)
				telescope(V3(x + sx * 16, top, z + 7), if sx > 0 then 0 else math.pi)
				place("KitaKit", "Kita_LanternPost", CFrame.new(x + 2 + sx * 8, top, z - d + 5), 900)
			end
			glow(V3(x + 2, top + 8, z - d + 1), 48, 0.8)
			glow(V3(x - 2, top + 10, z + d - 5), 44, 0.7)
			for i, q in { { 5, 0.9 }, { 4, 1.9 }, { 2.8, 2.8 }, { 1.7, 3.5 } } do -- a heap of stones: the very top
				far(part("Cairn", V3(1.1, q[1], q[1] * 0.9), CFrame.new(x + 13, top + q[2] - 0.4, z - d + 5) * CFrame.Angles(0, i * 0.9, 0) * LAY, rgb(112 + i * 8, 114 + i * 8, 114 + i * 8), M.Rock, { Shape = Enum.PartType.Cylinder }, things), 600)
			end
		end
		do -- beside the summit car park, at the foot of the stair
			local x, z, w, d, y = table.unpack(D.terraces[3])
			far(part("Paving", V3(w * 2 - 3, 1.2, d * 2 - 3), CFrame.new(x, y - 0.35, z), rgb(118, 120, 112), M.Cobblestone, nil, things), 900)
			y += 0.25
			place("KiriKit", "Kiri_VendingMachine", CFrame.new(x + 12, y, z - d + 4) * HOUSE, 450)
			place("KiriKit", "Kiri_VendingMachine", CFrame.new(x + 7.5, y, z - d + 4) * HOUSE, 450)
			place("CityKit", "Cart_Oden", CFrame.new(x + w - 7, y, z) * CFrame.Angles(0, math.pi / 2, 0), 600)
			place("CityKit", "Street_Bench_Wood", CFrame.new(x + 1, y, z - d + 4) * HOUSE, 350)
			place("KitaKit", "Kita_LanternPost", CFrame.new(x - w + 5, y, z + 2), 700)
			glow(V3(x - w + 5, y + 8, z), 36, 0.6)
			glow(V3(x + 14, y + 8, z), 36, 0.6)
		end
	end,
}
PLACES[PART]()
local lamps = 0
for _, l in B.lamp do -- small lanterns behind the fence { x, z, turn, with light }
	local y = land(l[1], l[2])
	if y and free(l[1], y, l[2], 1.2) then
		-- behind a stone wall it stands on the wall's top
		local m = place("KitaKit", "Kita_LanternPost", CFrame.new(l[1], y - 0.1, l[2]) * CFrame.Angles(0, math.rad(l[3]), 0), 600, sides, true)
		if m then
			lamps += 1
			if l[4] == 1 then
				glow(V3(l[1], y + 7, l[2]), 27, 0.45)
			end
		end
	end
end
local rocks = 0
for _, r in B.rock do -- mossy boulders { x, z, kind, size, turn }
	local y, src = land(r[1], r[2]), forestKit:FindFirstChild("Shore_Rocks_V" .. r[3])
	if y and src and not white(r[1], r[2]) and free(r[1], y, r[2], 4) then
		local m = src:Clone()
		m:ScaleTo(src:GetScale() * r[4])
		m:PivotTo(CFrame.new(r[1], y - 0.6 * r[4], r[2]) * CFrame.Angles(0, math.rad(r[5]), 0))
		for _, p in m:GetDescendants() do
			if p:IsA("BasePart") then
				far(p, 520)
			end
		end
		m.Parent = things
		rocks += 1
	end
end
local trunks, bushes = 0, 0
for i, l in B.log do -- fallen trunks { x, z, turn, length, thickness }, mossy on top, along the ground
	local out = V3(math.cos(math.rad(l[3])), 0, math.sin(math.rad(l[3]))) * l[4] / 2
	local a, b = land(l[1] - out.X, l[2] - out.Z), land(l[1] + out.X, l[2] + out.Z)
	local m = land(l[1], l[2])
	if a and b and m and math.abs((a + b) / 2 - m) < 2 and free(l[1], m, l[2], 5) then
		local p, q = V3(l[1] - out.X, a + l[5] * 0.3, l[2] - out.Z), V3(l[1] + out.X, b + l[5] * 0.3, l[2] + out.Z)
		log(p, q, l[5], rgb(84 + i * 7 % 20, 66 + i * 5 % 14, 50), things, 420)
		far(part("Moss", V3((q - p).Magnitude * 0.7, l[5] * 0.5, l[5] * 0.94), CFrame.lookAt((p + q) / 2 + up * l[5] * 0.28, q + up * l[5] * 0.28) * CFrame.Angles(0, math.pi / 2, 0), rgb(82, 104, 54), M.Grass, GHOST, things), 260)
		trunks += 1
	end
end
for i, b in B.bush do -- undergrowth { x, z, turn, size, 1 = bush, 2 = tall grass }
	local y, n = land(b[1], b[2])
	local src = forestKit:FindFirstChild(if b[5] == 1 then "Bush_Round" else "Meadow_Tuft_V2")
	if y and src and n.Y > 0.7 and not white(b[1], b[2]) and free(b[1], y, b[2], 3) then
		local m = src:Clone()
		m:ScaleTo(src:GetScale() * b[4] * (if b[5] == 1 then 1 else 1.5))
		m:PivotTo(CFrame.new(b[1], y - 0.2, b[2]) * CFrame.Angles(0, math.rad(b[3]), 0))
		for _, p in m:GetDescendants() do
			if p:IsA("BasePart") then
				if b[5] == 2 then
					p.Color = if p.Name == "Flowers" then rgb(226, 220, 190) else rgb(64 + i * 7 % 22, 92 + i * 5 % 18, 44)
				end
				far(p, 190)
			end
		end
		m.Parent = things
		bushes += 1
	end
	if i % 100 == 0 then
		task.wait()
	end
end

-- 6. The forest { x, z, kind, size, turn, first row }. Every tree stands there as light model "Far" (first rows also as "Near", in full detail) for the client's
-- TreeSwap, and as a card for the distance. The cards lie in one persistent model, so that the slopes are never bare, however little is streamed in
local NAMES = { { "Cedar_Tree_V1", "Far_Cedar_V1" }, { "Cedar_Tree_V2", "Far_Cedar_V2" }, { "Mountain_Pine_V1", "Far_Pine_V1" }, { "Mountain_Pine_V2", "Far_Pine_V2" }, { "Zelkova_Tree_V1", "Far_Zelkova_V1" }, { "Maple_Tree_V1", "Far_Maple_V1" } }
local CARD_AT, CARDS_TO = 240, 3200 -- light model up to here, then the card; cards up to here
local count, firsts, steep, blocked, folders = 0, 0, 0, {}, {}
local cards = Instance.new("Model")
cards.Name, cards.ModelStreamingMode, cards.Parent = "FarTrees", Enum.ModelStreamingMode.Persistent, root
local function folder(x, z)
	local n = ("%d_%d"):format(x // 256, z // 256)
	if not folders[n] then
		folders[n] = Instance.new("Folder")
		folders[n].Name, folders[n].Parent = n, root
	end
	return folders[n]
end
local function stand(name, cf, size, parent, shadow, solid)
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
			p.CastShadow = shadow and p.Name ~= "Branches"
			p.CanCollide = solid and p.Name == "Trunk"
			p.CanQuery = p.CanCollide
		end
	end
	m.Parent = parent
	return m
end
-- On a slope below a lane a crown would hang over it: lowest branch and reach of every kind (measured at size 1), CLEAR over any road
local HANG, CLEAR = { { 10.7, 18 }, { 10.7, 15 }, { 22.8, 15 }, { 31, 12 }, { 10.4, 15 }, { 7.4, 15 } }, 14.3
local function overRoad(x, y, z, kind, size) -- which way the tree has to move, nil: it hangs over no road
	local low, away = y - 1 + HANG[kind][1] * size, nil
	for a = 0, 11 do
		local d = V3(math.cos(a * math.pi / 6), 0, math.sin(a * math.pi / 6))
		for reach = 5, HANG[kind][2] * size + 1, 4.5 do
			local from = V3(x, y + 34, z) + d * reach
			local hit = workspace:Raycast(from, V3(0, -60, 0), onTar) or workspace:Raycast(from, V3(0, -60, 0), onRoad)
			if hit and low < hit.Position.Y + CLEAR then
				away = (away or Vector3.zero) - d
			end
		end
	end
	return away
end
local moved, hanging = 0, 0
-- trees of a part built before that stand on or close to the new lanes: tree and card go to the Removed folder (a rerun brings them back first)
local cleared = 0
for _, name in { "MountainW", "MountainM", "MountainE" } do -- (the east, once built, must be built again after the middle)
	local other = name ~= ROOT and city:FindFirstChild(name)
	if other then
		local gone_ = {}
		for _, m in CS:GetTagged("TreeSwap") do
			local f = m:IsDescendantOf(other) and m:GetAttribute("Foot")
			if f and inBox(f) then
				for a = 0, 8 do
					if tar(f.X + (if a > 0 then math.cos(a * math.pi / 4) * 12 else 0), f.Z + (if a > 0 then math.sin(a * math.pi / 4) * 12 else 0)) then
						gone_[tostring(f)] = true
						table.insert(gone_, m)
						break
					end
				end
			end
		end
		local far_ = other:FindFirstChild("FarTrees")
		for _, p in if far_ and #gone_ > 0 then far_:GetChildren() else {} do
			if gone_[tostring(p:GetAttribute("Foot"))] then
				table.insert(gone_, p)
			end
		end
		for _, m in ipairs(gone_) do -- not the marks by foot
			local h = Instance.new("ObjectValue")
			h.Name, h.Value, h.Parent = "Home", m.Parent, m
			m.Parent = removed
			cleared += 1
		end
	end
end
local LEAVE = { ["-1662,-4071"] = true, ["-2305,-3025"] = true, ["-1690,-3116"] = true, ["-1969,-4732"] = true,
	["-727,-3419"] = true, ["-1244,-3309"] = true, ["-403,-3367"] = true, ["-89,-2798"] = true, ["-935,-3161"] = true,
	["1824,-2575"] = true, ["1903,-2577"] = true, ["4069,-2647"] = true, ["3145,-3261"] = true } -- measured after the build: a branch over a road, or a root in the air
for i, t in if PLANTS then B.trees else {} do
	local x, z = t[1], t[2]
	local y, n = land(x, z)
	local away = y and overRoad(x, y, z, t[3], t[4])
	for _ = 1, 4 do -- up to 16 further away from the road, else it is left out
		if not away or away.Magnitude < 0.1 then
			break
		end
		x, z = x + away.Unit.X * 4, z + away.Unit.Z * 4
		y, n = land(x, z)
		away = y and overRoad(x, y, z, t[3], t[4])
		moved += if away then 0 else 1
	end
	local low = y or 0 -- the lowest ground round the trunk: no roots in the air
	for a = 0, 5 do
		local q = y and land(x + math.cos(a * math.pi / 3) * 1.8 * t[4], z + math.sin(a * math.pi / 3) * 1.8 * t[4])
		low = math.min(low, q or low)
	end
	if away or LEAVE[("%d,%d"):format(x, z)] then
		hanging += 1
	elseif not y or n.Y < 0.55 or y - low > 3.5 or white(x, z) then
		steep += 1
	elseif not free(x, y, z, 5) then
		table.insert(blocked, ("(%d, %d)"):format(x, z))
	else
		local cf = CFrame.new(x, math.min(low - 0.2, y - 0.4 - (1 - n.Y) * 5), z) * CFrame.Angles(math.rad((i * 7 % 5 - 2) * 0.6), math.rad(t[5]), math.rad((i * 11 % 5 - 2) * 0.6))
		local m = Instance.new("Model")
		m.Name = "Tree"
		local light = stand(NAMES[t[3]][1] .. "_LOD", cf, t[4], m, t[6] == 0, t[6] == 0)
		if light then
			light.Name = "Far"
		end
		if t[6] == 1 then
			local near = stand(NAMES[t[3]][1], cf, t[4], m, true, true)
			if near then
				near.Name = "Near"
				if n.Y > 0.8 then
					leaves(V3(x, y, z), n, 15 * t[4], near, "ContactShadow", SHADOW, 0.3)
					if i % 2 == 0 then
						leaves(V3(x, y, z), n, 17, near, "Litter", LITTER, 0.42)
					end
				end
				firsts += 1
			end
		end
		local card = kit:FindFirstChild(NAMES[t[3]][2])
		if card then
			local c = card:Clone()
			c:ScaleTo(card:GetScale() * t[4])
			c:PivotTo(cf)
			local p = c:FindFirstChildWhichIsA("BasePart")
			p.Name = "FarTree"
			p:SetAttribute("Foot", V3(x, y, z))
			p:SetAttribute("NearAt", CARD_AT)
			p:SetAttribute("FarAt", CARDS_TO)
			CS:AddTag(p, "FarHide")
			p.Parent = cards
			c:Destroy()
		else
			missing[NAMES[t[3]][2]] = (missing[NAMES[t[3]][2]] or 0) + 1
		end
		m.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
		m:SetAttribute("Foot", V3(x, y, z))
		m:SetAttribute("SwapAt", if t[6] == 1 then 95 else 0) -- 0: never "Near", there is none
		m:SetAttribute("FarAt", CARD_AT)
		m:SetAttribute("Mountain", true)
		CS:AddTag(m, "TreeSwap")
		m.Parent = folder(x, z)
		count += 1
	end
	if i % 50 == 0 then
		task.wait()
	end
end
-- falling leaves and thin mist: ForestPetals.client.luau switches on only the nearest sources
local air = sub("Air")
local petal = forestKit:GetAttribute("PetalPicture") or ""
for i, f in B.fall do
	local y = land(f[1], f[2])
	if y then
		local p = part("LeafSource", V3(22, 2, 22), CFrame.new(f[1], y + 26, f[2]), STONE, M.SmoothPlastic, { Transparency = 1, CanCollide = false, CanQuery = false }, air)
		local e = Instance.new("ParticleEmitter")
		e.Texture, e.Enabled, e.Rate, e.Lifetime = petal, false, 2, NumberRange.new(6, 10)
		e.Size, e.Speed, e.EmissionDirection = NumberSequence.new(0.34), NumberRange.new(0.5, 1.4), Enum.NormalId.Bottom
		e.Acceleration, e.Rotation, e.RotSpeed = V3(0.3, -0.5, 0.2), NumberRange.new(0, 360), NumberRange.new(-140, 140)
		e.SpreadAngle, e.LightInfluence, e.WindAffectsDrag, e.Drag = Vector2.new(40, 40), 1, true, 0.6
		e.Color, e.Parent = ColorSequence.new(rgb(150, 128, 78)), p
		CS:AddTag(p, "ForestPetals")
		if i % 2 == 0 then
			local q = part("MistSource", V3(30, 1, 30), CFrame.new(f[1], y + 2.5, f[2]), STONE, M.SmoothPlastic, { Transparency = 1, CanCollide = false, CanQuery = false }, air)
			local s = Instance.new("ParticleEmitter")
			s.Texture, s.Enabled, s.Rate, s.Lifetime, s.Speed = "rbxasset://textures/particles/smoke_main.dds", false, 1.6, NumberRange.new(7, 11), NumberRange.new(0.2, 0.7)
			s.Size, s.RotSpeed, s.LightInfluence = NumberSequence.new(11, 20), NumberRange.new(-6, 6), 1
			s.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.35, 0.9), NumberSequenceKeypoint.new(1, 1) })
			s.Color, s.SpreadAngle, s.Parent = ColorSequence.new(rgb(214, 226, 214)), Vector2.new(80, 80), q
			CS:AddTag(q, "ForestPetals")
		end
	end
end
-- does anything old stand on the lanes?
local inWay = {}
for _, line in D.mini do
	for i = 1, #line do
		local y = tar(line[i][1], line[i][3])
		if y then
			for _, p in workspace:GetPartBoundsInBox(CFrame.new(line[i][1], y + 7, line[i][3]), V3(20, 12, 20), others) do
				if p.CanCollide and p.Name ~= "RoadTar" and not CS:HasTag(p, "MapV2Road") then
					inWay[p.Name] = inWay[p.Name] or ("%s (%d, %d)"):format(p.Name, p.Position.X, p.Position.Z)
				end
			end
		end
	end
end
local list, miss = {}, {}
for _, s in inWay do
	table.insert(list, s)
end
for n, k in missing do
	table.insert(miss, n .. " x" .. k)
end
local msg = ("BuildMountain %s: %d triangles, %d pieces of road; mouths: %d corners on old roads (without a road: %d %s), at most %.2f off the plan; %d old rails opened; ground: %d columns moved, %.1f up, %.1f down, %d with a new floor; %d pieces of fence, %d of stone wall, %d drifts of needles; %d steps; %d of %d lanterns, %d rocks, %d trunks, %d bushes; trees: %d of %d (%d in the first rows), %d too steep or wet, %d moved away from a road, %d left out over a road, %d where something stands: %s; %d trees and cards of older parts cleared from the new lanes; in the way on the lanes: %s; missing: %s"):format(
	PART, #D.tri, #TAR, #seam, #noRoad, table.concat(noRoad, " ", 1, math.min(#noRoad, 12)), worst, cutRails, shaped, most[1], most[2], floored, fences, walls, drifts, steps, lamps, #B.lamp, rocks, trunks, bushes, count, #B.trees, firsts, steep, moved, hanging, #blocked, table.concat(blocked, " ", 1, math.min(#blocked, 15)), cleared, if #list > 0 then table.concat(list, ", ", 1, math.min(#list, 15)) else "nothing", if #miss > 0 then table.concat(miss, ", ") else "none")
print(msg)
return msg

--!nocheck
-- Bamboo forest: a web of 19 narrow lanes on both slopes beside Bamboo Lane, walls of bamboo that close overhead, shrine with red gates, tea house with a pond, hidden
-- car meet, night stalls, old well, stairs between the lanes. Run in EDIT mode in CarGame_MapV2 after ImportBambooKit.
-- Reads ServerStorage.MapV2Data.Bamboo1 / Bamboo2 / Bamboo3 (Data/bamboo_1.json, _2, _3 as text). A rerun replaces City.Bamboo.
-- Before: ServerStorage.Bamboo_Terrain_before; a rerun starts from it. Moved originals (rails of the old roads at the mouths): ServerStorage.Bamboo_Removed.
assert(game.PlaceId == 101347881120570, "BuildBamboo: wrong place, only CarGame_MapV2 (101347881120570)")
local PLANTS = true -- false: only roads, ground and places (quick, for the driving test)
local CS, HS, store = game:GetService("CollectionService"), game:GetService("HttpService"), game:GetService("ServerStorage")
local M, V3, terrain, city = Enum.Material, Vector3.new, workspace.Terrain, workspace.City
local up, flat, rgb = Vector3.yAxis, Vector3.new(1, 0, 1), Color3.fromRGB
local function read(name)
	return HS:JSONDecode(assert(store.MapV2Data:FindFirstChild(name), "BuildBamboo: MapV2Data." .. name .. " is missing").Value)
end
local D, G, B = read("Bamboo1"), read("Bamboo2"), read("Bamboo3")
local kit = assert(store:FindFirstChild("BambooKit"), "BuildBamboo: run ImportBambooKit first")
local forestKit = assert(store:FindFirstChild("ForestKit"), "BuildBamboo: no ForestKit")
local LITTER = assert(kit:GetAttribute("LitterPicture"), "BuildBamboo: BambooKit has no LitterPicture")
local SHADOW = "rbxassetid://132206322789445" -- Contact_Shadow.png
local TOP = 420
local SOIL, STONE, MOSS, CANE, BLACK, RED = rgb(172, 148, 112), rgb(146, 144, 134), rgb(104, 110, 88), rgb(176, 148, 84), rgb(34, 30, 28), rgb(168, 52, 36)
local LAY = CFrame.Angles(0, 0, math.pi / 2) -- a cylinder's axis is its X
local GHOST = { CanCollide = false, CanQuery = false }
local missing = {}

if city:FindFirstChild("Bamboo") then
	city.Bamboo:Destroy()
end
for _, tag in { "BambooMap", "BambooCut" } do
	for _, p in CS:GetTagged(tag) do
		p:Destroy()
	end
end
local removed = store:FindFirstChild("Bamboo_Removed") or Instance.new("Folder")
removed.Name, removed.Parent = "Bamboo_Removed", store
for _, p in removed:GetChildren() do
	local home = p:FindFirstChild("Home")
	if home then
		p.Parent = home.Value
		home:Destroy()
	end
end
local root = Instance.new("Folder")
root.Name, root.Parent = "Bamboo", city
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
local before = store:FindFirstChild("Bamboo_Terrain_before")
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
	keep.Name, keep.Parent = "Bamboo_Terrain_before", store
end

-- 1. The lanes: one surface of triangles. D.vert { x, z, height, 1 = on the edge of an old road }, D.tri { three corners }.
-- Corners on an old road take its real height; the difference fades out over 40 studs
local roads = {}
for _, p in CS:GetTagged("MapV2Road") do
	if p:IsA("BasePart") and p.Name ~= "GuardRail" and p.Name ~= "WallRail" and p.Name ~= "RoadTar" and p.Transparency < 1 and p:IsDescendantOf(workspace) then
		table.insert(roads, p)
	end
end
for _, p in CS:GetTagged("MapV2Kirigaoka") do -- Kirigaoka's own streets don't have the tag MapV2Road
	if p:IsA("BasePart") and p:GetAttribute("RoadId") and p.Name ~= "GuardRail" and p.Name ~= "WallRail" and p.Transparency < 1 and p:IsDescendantOf(workspace) then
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
assert(#seam > 60, "BuildBamboo: the old roads were not found at the mouths: " .. table.concat(noRoad, " ", 1, math.min(#noRoad, 20)))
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
assert(worst < 5, ("BuildBamboo: an old road lies %.1f off the planned height"):format(worst))
local lanes = sub("Lanes")
local TAR, THICK = {}, 2
local function wedge(size, cf)
	local w = Instance.new("WedgePart")
	w.Name, w.Anchored, w.CanTouch, w.CastShadow, w.Color, w.Material = "RoadTar", true, false, false, SOIL, M.Asphalt
	w.TopSurface, w.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	w.Size, w.CFrame = size, cf
	w:SetAttribute("RoadId", "bamboo_lanes")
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
			p:SetAttribute("RoadId", "bamboo_lanes")
			CS:AddTag(p, "BambooMap")
		end
	end
end

-- 1b. The old roads' rails open at the mouths and at the stairs { x, z, height, 1 = at an old road }
local cutRails, cutEdges = 0, 0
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
for _, p in CS:GetTagged("MapV2Road") do
	if (p.Name == "GuardRail" or p.Name == "WallRail") and p:GetAttribute("RoadId") ~= "bamboo_lanes" and p:IsDescendantOf(workspace) and inBox(p.Position) then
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
					CS:AddTag(c, "BambooCut")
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
-- Kirigaoka's grey edge lies across the lanes at its two mouths: cut there, too, wherever it is higher than the lane
for _, p in city.Kirigaoka:GetDescendants() do
	if p.Name == "GroundEdge" and p:IsA("BasePart") and p.Position.X - p.Size.Magnitude / 2 < D.box[3] then
		local axes = { { p.CFrame.RightVector, p.Size.X, V3(1, 0, 0) }, { p.CFrame.UpVector, p.Size.Y, V3(0, 1, 0) }, { p.CFrame.LookVector, p.Size.Z, V3(0, 0, -1) } }
		table.sort(axes, function(a, b)
			return math.abs(a[1].Y) > math.abs(b[1].Y)
		end)
		local n, a, b = axes[1], axes[2], axes[3] -- upwards, along, across
		if a[2] < b[2] then
			a, b = b, a
		end
		local head = p.Position + n[1] * (n[2] / 2 * math.sign(n[1].Y))
		local runs, from = {}, nil
		for k = 0, math.ceil(a[2] / 0.5) do
			local s = math.min(-a[2] / 2 + k * 0.5, a[2] / 2)
			local out = true
			for t = -3, 3 do
				local q = head + a[1] * s + b[1] * (t / 6 * b[2])
				local hit = inBox(q) and workspace:Raycast(q + up * 4, V3(0, -9, 0), onTar)
				out = out and not (hit and hit.Position.Y < q.Y + 0.05)
			end
			if out and not from then
				from = s
			elseif not out and from then
				table.insert(runs, { from, s - 0.5 })
				from = nil
			end
		end
		if from then
			table.insert(runs, { from, a[2] / 2 })
		end
		if #runs ~= 1 or runs[1][2] - runs[1][1] < a[2] - 0.4 then
			for _, q in runs do
				if q[2] - q[1] > 0.5 then
					local c = p:Clone()
					c.Size = p.Size + a[3]:Abs() * (q[2] - q[1] - a[2])
					c.CFrame = p.CFrame + a[1] * ((q[1] + q[2]) / 2)
					CS:AddTag(c, "BambooCut")
					c.Parent = p.Parent
				end
			end
			local home = Instance.new("ObjectValue")
			home.Name, home.Value, home.Parent = "Home", p.Parent, p
			p.Parent = removed
			cutEdges += 1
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
local F = G.field
local function field(x, z) -- distance, height of the road, wall
	local u, v = math.clamp((x - D.box[1]) / F.cell, 0, #F.d[1] - 1.001), math.clamp((z - D.box[2]) / F.cell, 0, #F.d - 1.001)
	local i, j = math.floor(u), math.floor(v)
	local p, q = u - i, v - j
	local d, y, w = 0, 0, 0
	for a = 0, 1 do
		for b = 0, 1 do
			local k = (if a == 0 then 1 - p else p) * (if b == 0 then 1 - q else q)
			local row, col = j + b + 1, i + a
			d += k * CODE[F.d[row]:byte(col + 1)]
			y += k * (50 + 0.06 * (CODE[F.y[row]:byte(2 * col + 1)] * 64 + CODE[F.y[row]:byte(2 * col + 2)]))
			w += k * CODE[D.walls[row]:byte(col + 1)] / 5
		end
	end
	return d, y, w
end
local PO = D.pond -- x, z, half width, half depth, level
local function pondEdge(x, z)
	local dx, dz = (x - PO[1]) / PO[3], (z - PO[2]) / PO[4]
	return (math.sqrt(dx * dx + dz * dz) - 1) * PO[4] + 0.9 * math.noise(x / 6, z / 6, 3)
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
local shaped, most = 0, { 0, 0 }
for _, t in tall do
	local set = {}
	for ix = 1, 64 do
		for iz = 1, 64 do
			local x, z = t[1] + ix * 4 - 2, t[2] + iz * 4 - 2
			local now = inBox(V3(x, 0, z)) and bed(x, z)
			local old = now and workspace:Raycast(V3(x, TOP, z), V3(0, -TOP - 60, 0), onRoad)
			if old and old.Position.Y > now + 8 then -- the deck of the expressway high above: only a road on the ground counts, else the ground stays on the lanes under it
				old = workspace:Raycast(V3(x, now + 8, z), V3(0, -now - 68, 0), onRoad)
			end
			if now and not old then
				local keep = false
				for _, p in pads do
					local q = p.CFrame:PointToObjectSpace(V3(x, p.Position.Y, z))
					keep = keep or math.abs(q.X) < p.Size.X / 2 + 10 and math.abs(q.Z) < p.Size.Z / 2 + 10
				end
				if now and not keep then
					local d, ry, w = field(x, z)
					local y = now + 0.9 * math.noise(x / 21, z / 21, 4) * math.clamp((d - 8) / 16, 0, 1)
					for _, q in D.terraces do -- level ground for shrine, tea house and well
						local e = V3(math.max(math.abs(x - q[1]) - q[3], 0), 0, math.max(math.abs(z - q[2]) - q[4], 0)).Magnitude
						local reach = math.clamp(math.abs(y - q[5]) * 1.8, 10, 30)
						if e < reach then
							local k = e / reach
							k = k * k * (3 - 2 * k)
							y = q[5] * (1 - k) + y * k
						end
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
					local s = pondEdge(x, z)
					local water = s < 2.5
					if s < 0 then
						y = PO[5] - 0.4 - 1.2 * (1 - math.exp(s / 3)) -- about 1.5 deep, the bed shows
					elseif s < 5 then
						y = PO[5] + 0.7
					end
					water = water and y < PO[5] + 0.75
					most[1], most[2] = math.max(most[1], y - now), math.min(most[2], y - now)
					table.insert(set, { ix, iz, y, water, d, x, z })
				end
			end
		end
	end
	if #set > 0 then
		local a, c = t[3], t[4]
		for _, q in set do
			a, c = math.min(a, math.floor((q[3] - 12) / 4) * 4), math.max(c, math.ceil((q[3] + 8) / 4) * 4)
		end
		local region = Region3.new(V3(t[1], a, t[2]), V3(t[1] + 256, c, t[2] + 256))
		local vox = terrain:ReadVoxelChannels(region, 4, { "SolidMaterial", "SolidOccupancy", "LiquidOccupancy" })
		local mats, occ, liquid = vox.SolidMaterial, vox.SolidOccupancy, vox.LiquidOccupancy
		for _, q in set do
			local fill = q[3] - 2
			-- the floor of the forest: bare earth with old leaves, moss and grass in the light, a little mud in the hollows
			local n = math.noise(q[6] / 34, q[7] / 34, 9) + 0.45 * math.noise(q[6] / 9, q[7] / 9, 2)
			local face = if n > 0.22 then M.LeafyGrass elseif n < -0.42 then M.Mud else M.Ground
			for iy = 1, (c - a) // 4 do
				local y0 = a + (iy - 1) * 4
				local o = math.clamp((fill - y0) / 4, 0, 1)
				local m = mats[q[1]][iy][q[2]]
				occ[q[1]][iy][q[2]] = o
				if o == 0 then
					m = M.Air
				elseif q[4] and fill - y0 < 8 then
					m = if n > 0 then M.Limestone else M.Slate
				elseif m == M.Air or fill - y0 < 8 and GRASS[m] then
					m = face
				end
				mats[q[1]][iy][q[2]] = m
				liquid[q[1]][iy][q[2]] = if q[4] and o < 1 then math.clamp((PO[5] - y0) / 4, 0, 1) else 0
			end
		end
		terrain:WriteVoxelChannels(region, 4, { SolidMaterial = mats, SolidOccupancy = occ, LiquidOccupancy = liquid })
		shaped += #set
	end
	task.wait()
end
task.wait(0.8) -- raycasts see changed ground only some frames later
local wetHit = workspace:Raycast(V3(PO[1], TOP, PO[2]), V3(0, -TOP - 60, 0), ray)
local pond = if wetHit and wetHit.Material == M.Water then ("%.1f, %.1f deep"):format(wetHit.Position.Y, wetHit.Position.Y - bed(PO[1], PO[2])) else "DRY"
local function free(x, y, z, r) -- no road, rail, house or pillar here
	return #workspace:GetPartBoundsInBox(CFrame.new(x, y + 6, z), V3(r, 12, r), others) == 0
end

-- 3. Beside the lanes. G.rails: runs of { x, z, height, wall }: a low bamboo fence, or a mossy stone wall where the lane is cut into the slope.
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
			far(part("Cane", V3(v - u + 0.6, 0.36, 0.36), cf * CFrame.new(0, y, 0) * CFrame.Angles(0, math.pi / 2, 0) + more * 1.2, CANE, M.Wood, { Shape = Enum.PartType.Cylinder, CanCollide = false, CanQuery = false }, sides), 330)
		end
		far(part("CanePost", V3(3.7, 0.5, 0.5), CFrame.new(p + more * 1.2 + up * 1.75) * LAY, CANE:Lerp(BLACK, 0.18), M.Wood, { Shape = Enum.PartType.Cylinder, CanCollide = false, CanQuery = false }, sides), 380)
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
for r, run in G.rails do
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
			side(a + more * 0.5, b + more * 0.5, h, more, "bamboo_lanes")
		end
	end
	if r % 4 == 0 then
		task.wait()
	end
end
-- Bamboo Lane itself: the same fence instead of its grey rails, which stay as invisible walls
local restyled = 0
for _, p in CS:GetTagged("MapV2Road") do
	if (p.Name == "GuardRail" or p.Name == "WallRail") and p:GetAttribute("RoadId") == "bamboo_lane" and p:IsDescendantOf(workspace) and inBox(p.Position) then
		p:SetAttribute("ForestRail", p:GetAttribute("ForestRail") or p.Transparency)
		p.Transparency, p.CastShadow = 1, false
		local cf, len = p.CFrame, p.Size.Z
		if p.Size.X > p.Size.Z then
			cf, len = cf * CFrame.Angles(0, math.pi / 2, 0), p.Size.X
		end
		local foot = cf * CFrame.new(0, -p.Size.Y / 2, 0)
		local more = foot.RightVector
		if roadAt((foot.Position + more * 4).X, foot.Position.Y, (foot.Position + more * 4).Z) then
			more = -more
		end
		local n = math.max(1, math.floor(len / 11 + 0.5))
		for k = 1, n do
			side((foot * CFrame.new(0, 0, len / 2 - (k - 1) * len / n)).Position, (foot * CFrame.new(0, 0, len / 2 - k * len / n)).Position, 0, more, "bamboo_lane")
		end
		restyled += 1
	end
end
-- old leaves on the lanes, in thin drifts
local rng = Random.new(5)
local function leaves(at, n, size, parent, name, id, lift)
	local side_ = (Vector3.xAxis - n * n.X).Unit
	local p = part(name, V3(size, 0.1, size), CFrame.fromMatrix(at + n * lift, side_, n) * CFrame.Angles(0, rng:NextNumber(0, 6.28), 0), STONE, M.SmoothPlastic, { CanCollide = false, CanQuery = false, Transparency = 1 }, parent)
	local d = Instance.new("Decal")
	d.Face, d.Texture, d.Parent = Enum.NormalId.Top, id, p
	return p
end
local drifts = 0
for _, run in G.rails do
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
	end
	y[1], y[n] = first - 0.1, last + 0.1
	for _ = 1, 200 do -- no step under the ground, none higher than 1.7
		for i = 2, n - 1 do
			y[i] = math.max(y[i], pts[i][3] + 0.25)
		end
		for i = 2, n do
			local e = y[i] - y[i - 1]
			if math.abs(e) > 1.7 then
				local m = (math.abs(e) - 1.7) * math.sign(e)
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
		local at = q[1] + up * (y[i] - depth / 2)
		far(part("Step", V3(7.4 + i * 5 % 3 * 0.3, depth, 2.75), CFrame.lookAt(at, at + q[2]), rgb(k, k + 2, k - 12), M.Slate, { CastShadow = true }, stairs), 600)
		steps += 1
	end
	if s.name == "gates" then
		for i = 3, n - 1, 3 do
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
local HOUSE, shrine, tea, well = CFrame.Angles(0, math.pi, 0), D.terraces[1], D.terraces[2], D.terraces[3] -- the kits' models look to -Z
do -- shrine: hall at the back, paved court, two stone lanterns, looks south down the gates
	local x, z, y = shrine[1], shrine[2], shrine[5]
	far(part("Paving", V3(84, 1.4, 62), CFrame.new(x, y - 0.35, z + 2), rgb(128, 128, 116), M.Cobblestone, nil, things), 900)
	place("KiriKit", "Kiri_TempleHall", CFrame.new(x, y + 0.35, z - 10) * HOUSE, 1000)
	for _, s in { -1, 1 } do
		place("KitaKit", "Kita_LanternPost", CFrame.new(x + s * 11, y + 0.35, z + 28) * HOUSE, 600)
		place("KitaKit", "Kita_LanternPost", CFrame.new(x + s * 34, y + 0.35, z + 14) * HOUSE, 600)
	end
	glow(V3(x, y + 9, z + 20), 42, 0.7)
	place("CityKit", "Street_Bench_Wood", CFrame.new(x - 36, y + 0.35, z) * CFrame.Angles(0, -math.pi / 2, 0), 350)
end
do -- tea house, its pond with stones, reeds and lilies
	local x, z, y = tea[1], tea[2], tea[5]
	far(part("Paving", V3(50, 1.4, 38), CFrame.new(x - 20, y - 0.45, z), rgb(134, 130, 116), M.Cobblestone, nil, things), 900)
	place("KitaKit", "Kita_TeaHouse", CFrame.new(x - 20, y + 0.25, z - 2) * HOUSE, 900)
	glow(V3(x - 20, y + 8, z + 17), 34, 0.6)
	place("CityKit", "Street_Bench_Wood", CFrame.lookAt(V3(PO[1], y, PO[2] + 17), V3(PO[1], y, PO[2])), 350)
	for k = 0, 13 do
		local a = k * 0.45 + 0.2
		local r = 1.08 + 0.1 * (k * 5 % 3)
		local src = forestKit:FindFirstChild("Shore_Rocks_V" .. 1 + k % 3)
		local cx, cz = PO[1] + PO[3] * r * math.cos(a), PO[2] + PO[4] * r * math.sin(a)
		if src and k ~= 3 then
			local m = src:Clone()
			m:ScaleTo(src:GetScale() * (0.28 + 0.1 * (k * 7 % 4)))
			m:PivotTo(CFrame.new(cx, PO[5] - 0.3, cz) * CFrame.Angles(0, k * 1.7, 0))
			for _, p in m:GetDescendants() do
				if p:IsA("BasePart") then
					far(p, 400)
				end
			end
			m.Parent = things
		end
	end
	for k, n in { "Shore_Reeds_V1", "Shore_Reeds_V2", "Water_Lilies" } do
		local src = forestKit:FindFirstChild(n)
		if src then
			local m = src:Clone()
			m:ScaleTo(src:GetScale() * (if k == 3 then 0.5 else 0.7))
			local cf = CFrame.new(PO[1] + ({ -8, 8, 2 })[k], if k == 3 then PO[5] + 0.03 else PO[5] - 0.7, PO[2] + ({ -3, 3, 1 })[k])
			m:PivotTo(cf)
			for _, p in m:GetDescendants() do
				if p:IsA("BasePart") then
					p.CanCollide = false
					far(p, 350)
				end
			end
			if k < 3 then
				m:SetAttribute("Rest", cf)
				CS:AddTag(m, "WindReed")
			end
			m.Parent = things
		else
			missing[n] = 1
		end
	end
end
do -- the old well: ring of stones, dark water, two posts with a small roof, a bucket
	local x, z, y = well[1], well[2], well[5]
	for k = 0, 11 do
		local a = k * math.pi / 6
		local c = 118 + k * 11 % 26
		part("WellStone", V3(2.6, 3.6, 1.4), CFrame.new(x, y + 1.3, z) * CFrame.Angles(0, a, 0) * CFrame.new(0, 0, 4.4), rgb(c - 6, c, c - 16), M.Cobblestone, { CastShadow = true }, things)
	end
	part("WellWater", V3(0.4, 8, 8), CFrame.new(x, y + 1.2, z) * LAY, rgb(18, 34, 36), M.Glass, { Shape = Enum.PartType.Cylinder, Reflectance = 0.15 }, things)
	for _, s in { -1, 1 } do
		part("WellPost", V3(0.7, 10, 0.7), CFrame.new(x + s * 5, y + 5, z), rgb(74, 58, 42), M.Wood, { CastShadow = true }, things)
		part("WellRoof", V3(12.6, 0.5, 5.2), CFrame.new(x, y + 10.6, z + s * 2.2) * CFrame.Angles(s * 0.62, 0, 0), rgb(66, 70, 58), M.Wood, { CastShadow = true }, things)
	end
	part("WellBeam", V3(10.6, 0.7, 0.7), CFrame.new(x, y + 9, z), rgb(74, 58, 42), M.Wood, nil, things)
	part("WellRope", V3(0.14, 3.6, 0.14), CFrame.new(x, y + 7, z), rgb(150, 126, 84), M.Fabric, GHOST, things)
	part("WellBucket", V3(1.5, 1.3, 1.3), CFrame.new(x, y + 4.8, z) * LAY, rgb(96, 74, 50), M.Wood, { Shape = Enum.PartType.Cylinder, CanQuery = false }, things)
	glow(V3(x, y + 8, z + 3), 22, 0.4)
	place("KitaKit", "Kita_LanternPost", CFrame.new(x + 12, y - 0.1, z + 8), 500)
end
local function level(x, z, y)
	return tar(x, z) or y
end
do -- hidden car meet: bays along the north side, vending machines and a stall, lanterns on both sides
	local x, z, w, d = B.meet[1], B.meet[2], B.meet[3], B.meet[4]
	local y = level(x, z, B.meet[5])
	for k = 0, 6 do
		far(part("BayLine", V3(0.5, 0.1, 15), CFrame.new(x - w + 28 + k * 10, y + 0.02, z - d + 9), rgb(214, 208, 196), M.SmoothPlastic, GHOST, things), 450)
	end
	for k = 0, 1 do
		place("KiriKit", "Kiri_VendingMachine", CFrame.new(x + w - 4, y, z + 6 + k * 5) * CFrame.Angles(0, math.pi / 2, 0), 400)
	end
	place("CityKit", "Cart_Soba", CFrame.new(x + w - 14, y, z + d - 7), 600)
	strings(V3(x - 14, y, z - d + 1.5), V3(x + 14, y, z - d + 1.5), 8)
	strings(V3(x + 14, y, z - d + 1.5), V3(x + w - 3, y, z - d + 1.5), 8)
	strings(V3(x - 20, y, z + d - 1.5), V3(x + 14, y, z + d - 1.5), 10)
end
do -- night stalls beside the road in the south
	local x, z, w, d = B.stall[1], B.stall[2], B.stall[3], B.stall[4]
	local y = level(x, z, B.stall[5])
	for k, n in { "Cart_Sushi", "Cart_Oden", "Cart_Sweets", "Cart_HotDog" } do
		place("CityKit", n, CFrame.new(x - 54 + k * 21.5, y, z - d + 7) * HOUSE, 700)
	end
	strings(V3(x - w + 5, y, z - d + 1.5), V3(x - 16, y, z - d + 1.5), 8)
	strings(V3(x - 16, y, z - d + 1.5), V3(x + 16, y, z - d + 1.5), 8)
	strings(V3(x + 16, y, z - d + 1.5), V3(x + w - 5, y, z - d + 1.5), 8)
end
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
	if y and src and free(r[1], y, r[2], 3) then
		local m = src:Clone()
		m:ScaleTo(src:GetScale() * r[4])
		m:PivotTo(CFrame.new(r[1], y - 0.6 * r[4], r[2]) * CFrame.Angles(0, math.rad(r[5]), 0))
		for _, p in m:GetDescendants() do
			if p:IsA("BasePart") then
				far(p, 420)
			end
		end
		m.Parent = things
		rocks += 1
	end
end

-- 6. The bamboo { x, z, kind 3 to 6, size, looks towards, pair, first row, dry }. First rows stand there twice: Near in full detail, Far the light model (TreeSwap)
local count, pairs_, blocked, steep, folders = 0, 0, {}, 0, {}
local ON_EDGE = { ["981 -2068"] = true, ["-141 -2230"] = true } -- narrow wedges at two mouths: a stalk of these clumps stood on the lane
local function folder(x, z)
	local n = ("%d_%d"):format(x // 256, z // 256)
	if not folders[n] then
		folders[n] = Instance.new("Folder")
		folders[n].Name, folders[n].Parent = n, root
	end
	return folders[n]
end
local function stand(name, cf, size, limit, parent, shadow)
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
				far(p, if p.Name == "Leaves" then limit else limit * 0.8)
			end
			p.CastShadow = shadow and p.Name ~= "Branches"
		end
	end
	m.Parent = parent
	return m
end
for i, t in if PLANTS then B.plants else {} do
	local x, z = t[1], t[2]
	local y, n = land(x, z)
	if not y then
		steep += 1
	elseif n.Y < 0.62 then
		steep += 1
	elseif ON_EDGE[("%d %d"):format(x, z)] then
		table.insert(blocked, ("(%d, %d)"):format(x, z))
	elseif not free(x, y, z, 5) then
		table.insert(blocked, ("(%d, %d)"):format(x, z))
	else
		local name = "Bamboo_V" .. t[3]
		local lean = math.rad(1 + (i * 7 % 5) * 0.7)
		local cf = CFrame.new(x, y - 0.5, z) * CFrame.Angles(0, math.rad(t[5]), 0) * CFrame.Angles(-lean, 0, 0)
		local limit = if t[7] == 1 then 700 else 380
		if t[6] == 1 then
			local m = Instance.new("Model")
			m.Name = "Clump"
			local near, light = stand(name, cf, t[4], nil, m, true), stand(name .. "_LOD", cf, t[4], nil, m, false)
			if near and light then
				near.Name, light.Name = "Near", "Far"
				for _, p in light:GetChildren() do
					if p:IsA("BasePart") then
						p.CanCollide, p.CanQuery = false, false
					end
				end
				if n.Y > 0.8 then -- contact shadow and old leaves; with Near they go away in the distance
					leaves(V3(x, y, z), n, 13 * t[4] + 5, near, "ContactShadow", SHADOW, 0.3)
					if i % 2 == 0 then
						leaves(V3(x, y, z), n, 15, near, "Litter", LITTER, 0.42)
					end
				end
				m.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
				m:SetAttribute("Foot", V3(x, y, z))
				m:SetAttribute("SwapAt", 170)
				m:SetAttribute("FarAt", limit)
				m:SetAttribute("Bamboo", true)
				CS:AddTag(m, "TreeSwap")
				pairs_ += 1
			end
			m.Parent = folder(x, z)
		else
			stand(name .. "_LOD" .. (if t[8] == 1 then "_Dry" else ""), cf, t[4], limit, folder(x, z), false)
		end
		count += 1
	end
	if i % 60 == 0 then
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
		e.Texture, e.Enabled, e.Rate, e.Lifetime = petal, false, 3, NumberRange.new(6, 10)
		e.Size, e.Speed, e.EmissionDirection = NumberSequence.new(0.34), NumberRange.new(0.5, 1.4), Enum.NormalId.Bottom
		e.Acceleration, e.Rotation, e.RotSpeed = V3(0.3, -0.5, 0.2), NumberRange.new(0, 360), NumberRange.new(-140, 140)
		e.SpreadAngle, e.LightInfluence, e.WindAffectsDrag, e.Drag = Vector2.new(40, 40), 1, true, 0.6
		e.Color, e.Parent = ColorSequence.new(rgb(196, 204, 112)), p
		CS:AddTag(p, "ForestPetals")
		if i % 3 == 0 then
			local q = part("MistSource", V3(30, 1, 30), CFrame.new(f[1], y + 2.5, f[2]), STONE, M.SmoothPlastic, { Transparency = 1, CanCollide = false, CanQuery = false }, air)
			local s = Instance.new("ParticleEmitter")
			s.Texture, s.Enabled, s.Rate, s.Lifetime, s.Speed = "rbxasset://textures/particles/smoke_main.dds", false, 1.6, NumberRange.new(7, 11), NumberRange.new(0.2, 0.7)
			s.Size, s.RotSpeed, s.LightInfluence = NumberSequence.new(9, 16), NumberRange.new(-6, 6), 1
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
local msg = ("BuildBamboo: %d triangles, %d pieces of road; mouths: %d corners on old roads (without a road: %d %s), at most %.2f off the plan; %d old rails opened, %d edges of Kirigaoka cut, %d of Bamboo Lane now fence; ground: %d columns, %.1f up, %.1f down; pond %s; %d pieces of fence, %d of stone wall, %d leaf drifts; %d steps; %d of %d lanterns, %d rocks; bamboo: %d of %d (%d pairs), %d too steep or wet, %d where something stands: %s; in the way on the lanes: %s; missing: %s"):format(
	#D.tri, #TAR, #seam, #noRoad, table.concat(noRoad, " ", 1, math.min(#noRoad, 12)), worst, cutRails, cutEdges, restyled, shaped, most[1], most[2], pond, fences, walls, drifts, steps, lamps, #B.lamp, rocks, count, #B.plants, pairs_, steep, #blocked, table.concat(blocked, " ", 1, math.min(#blocked, 15)), if #list > 0 then table.concat(list, ", ", 1, math.min(#list, 15)) else "nothing", if #miss > 0 then table.concat(miss, ", ") else "none")
print(msg)
return msg

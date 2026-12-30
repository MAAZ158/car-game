--!nocheck
-- Lake Sakuya, step 3: island with tea house and red bridge, picnic lawn, food stalls, car park, jetty and boats, shore path, small red gates, pagoda.
-- Run in EDIT mode in CarGame_MapV2 after BuildLakeForest and ImportLakeKit. Reads ServerStorage.MapV2Data.LakeShore (Data/lake_shore.json as text).
-- A rerun replaces City.LakeShore. After a rerun of BuildLakeForest run this one again.
-- Heights come from the real ground. Changes the ground only under the car park, the tea house and the pagoda, and paints the paths.
-- Before: ServerStorage.LakeShore_Terrain_before. What was moved or cut (rails, chains, a few trees and bushes) lies in ServerStorage.LakeShore_Removed
-- and goes back to its place at the start of a rerun.
assert(game.PlaceId == 101347881120570, "BuildLakeShore: wrong place, only CarGame_MapV2 (101347881120570)")
local CS, HS, store = game:GetService("CollectionService"), game:GetService("HttpService"), game:GetService("ServerStorage")
local M, V3, terrain, city = Enum.Material, Vector3.new, workspace.Terrain, workspace.City
local D = HS:JSONDecode(store:WaitForChild("MapV2Data"):WaitForChild("LakeShore").Value)
local forest = assert(city:FindFirstChild("LakeForest"), "BuildLakeShore: run BuildLakeForest first")
local LEVEL, TOP, up, flat = D.level, 400, Vector3.yAxis, V3(1, 0, 1)
local rgb = Color3.fromRGB
local kits = {}
for _, n in { "ForestKit", "KitaKit", "CityKit", "KiriKit" } do
	table.insert(kits, store:FindFirstChild(n))
end

-- 0. Everything back as it was before the last run
local removed = store:FindFirstChild("LakeShore_Removed") or Instance.new("Folder")
removed.Name, removed.Parent = "LakeShore_Removed", store
for _, p in CS:GetTagged("ShoreCut") do -- shortened pieces; their originals follow
	p:Destroy()
end
for _, p in removed:GetChildren() do
	local home = p:FindFirstChild("Home")
	local back = home and home.Value
	if home then
		home:Destroy()
	end
	if back and back:IsDescendantOf(workspace) then
		p.Parent = back
	else
		p:Destroy() -- the forest was built anew in between: it has its own again
	end
end
local old = city:FindFirstChild("LakeShore")
if old then
	old:Destroy()
end
local root = Instance.new("Folder")
root.Name, root.Parent = "LakeShore", city
local moved = {}
local function away(p) -- out of the world, with a note of where it stood
	local home = Instance.new("ObjectValue")
	home.Name, home.Value = "Home", p.Parent
	home.Parent = p
	p.Parent = removed
	moved[p.Name] = (moved[p.Name] or 0) + 1
end

local ray, dry = RaycastParams.new(), RaycastParams.new()
ray.FilterType, ray.FilterDescendantsInstances = Enum.RaycastFilterType.Include, { terrain }
dry.FilterType, dry.FilterDescendantsInstances, dry.IgnoreWater = Enum.RaycastFilterType.Include, { terrain }, true
local function bed(x, z) -- the ground, also under water
	local hit = workspace:Raycast(V3(x, TOP, z), V3(0, -TOP - 60, 0), dry)
	return hit and hit.Position.Y or LEVEL
end
local function slope(x, z) -- its normal
	local hit = workspace:Raycast(V3(x, TOP, z), V3(0, -TOP - 60, 0), dry)
	return hit and hit.Normal or up
end
local function wet(x, z)
	local hit = workspace:Raycast(V3(x, TOP, z), V3(0, -TOP - 60, 0), ray)
	return hit ~= nil and hit.Material == M.Water
end
local roads = RaycastParams.new()
do
	local list = {}
	for _, p in CS:GetTagged("MapV2Road") do
		if p.Material == M.Asphalt and p:GetAttribute("ForestColor") then
			table.insert(list, p)
		end
	end
	assert(#list > 0, "BuildLakeShore: the coloured lake roads were not found")
	roads.FilterType, roads.FilterDescendantsInstances = Enum.RaycastFilterType.Include, list
end
local function road(x, z)
	local hit = workspace:Raycast(V3(x, TOP, z), V3(0, -TOP - 60, 0), roads)
	return hit and hit.Position.Y
end

local made = {}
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
local LAY = CFrame.Angles(0, 0, math.pi / 2) -- a cylinder's axis is its X
local function bollard(x, y, z, parent) -- a stone post; the invisible one in it is higher: a car at 40 jumped over the stone alone
	part("Bollard", V3(4.4, 1.4, 1.4), CFrame.new(x, y + 1.4, z) * LAY, rgb(150, 146, 140), M.Slate, { Shape = Enum.PartType.Cylinder, CastShadow = true }, parent)
	part("BollardWall", V3(10, 1.4, 1.4), CFrame.new(x, y + 5, z) * LAY, rgb(150, 146, 140), M.SmoothPlastic, { Shape = Enum.PartType.Cylinder, Transparency = 1, CanQuery = false }, parent)
end
local BLACK, IRON, STONE, WOOD, RED = rgb(26, 26, 30), rgb(92, 92, 98), rgb(150, 146, 140), rgb(122, 92, 64), rgb(168, 46, 34)
local missing = {}
local function place(name, cf, limit, parent)
	local src
	for _, k in kits do
		src = src or k:FindFirstChild(name)
	end
	if not src then
		missing[name] = (missing[name] or 0) + 1
		return nil
	end
	local m = src:Clone()
	m:PivotTo(cf)
	local lights = 0
	for _, p in m:GetDescendants() do
		if p:IsA("Light") then
			lights += 1
			p.Shadows = false
			if lights > 1 then
				p:Destroy() -- one real light for each thing
			end
		elseif p:IsA("BasePart") then
			p.Anchored, p.CanTouch = true, false
			if p.Material == M.Neon and not CS:HasTag(p, "NeonSign") and not CS:HasTag(p, "StreetLight") then
				if p.Color.R > 0.85 and p.Color.G > 0.7 then
					p.Color = rgb(255, 196, 122)
				end
				p:SetAttribute("NeonColor", p.Color)
				CS:AddTag(p, "StreetLight")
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
local function glow(at, range, bright, parent) -- a real light that goes on with the street lamps
	local p = part("PostLight", V3(0.4, 0.4, 0.4), CFrame.new(at), rgb(255, 190, 110), M.Neon, { CanCollide = false, CanQuery = false, Transparency = 1 }, parent)
	p:SetAttribute("NeonColor", p.Color)
	local g = Instance.new("PointLight")
	g.Range, g.Brightness, g.Color, g.Shadows, g.Parent = range, bright, rgb(255, 186, 112), false, p
	CS:AddTag(p, "StreetLight")
end
local function plate(name, a, b, wide, thick, color, mat, parent, more) -- its top runs from a to b
	return part(name, V3(wide, thick, (b - a).Magnitude + 0.1), CFrame.lookAt((a + b) / 2, b) * CFrame.new(0, -thick / 2, 0), color, mat, more, parent)
end
local function fence(a, b, parent) -- posts and chains as along the roads, with the invisible wall
	local k = math.max(1, math.round((b - a).Magnitude / 11.5))
	for i = 0, k do
		local p = a:Lerp(b, i / k)
		far(part("Post", V3(3.5, 0.85, 0.85), CFrame.new(p + up * 1.75) * LAY, BLACK, M.SmoothPlastic, { Shape = Enum.PartType.Cylinder, CanCollide = false }, parent), 420)
		far(part("PostCap", V3(1.15, 1.15, 1.15), CFrame.new(p + up * 3.7), BLACK, M.SmoothPlastic, { Shape = Enum.PartType.Ball, CanCollide = false, CanQuery = false }, parent), 420)
		if i > 0 then
			local o, last = a:Lerp(b, (i - 1) / k), nil
			for _, c in { { 0, 0 }, { 0.28, 0.85 }, { 0.72, 0.85 }, { 1, 0 } } do
				local q = o:Lerp(p, c[1]) + up * (3 - c[2])
				if last then
					far(part("Chain", V3(0.2, 0.2, (q - last).Magnitude + 0.06), CFrame.lookAt((last + q) / 2, q), IRON, M.Metal, GHOST, parent), 300)
				end
				last = q
			end
		end
	end
	part("ChainWall", V3(0.8, 9, (b - a).Magnitude), CFrame.lookAt((a + b) / 2, b) * CFrame.new(0, 4.5, 0), STONE, M.SmoothPlastic, { Transparency = 1, CanQuery = false }, parent)
end

-- 1. The ground: a copy of the places that change, once; then level under car park, tea house and pagoda
local CAR, TEA, PAG = D.car, D.tea, D.pagoda
local PADS = { { "car", CAR[1], CAR[2], CAR[3] / 2 + 1, CAR[4] / 2 + 1, 10 }, { "tea", TEA[1], TEA[2], 23, 17, 6 }, { "pagoda", PAG[1], PAG[2], 35, 35, 26 } }
local lo, hi = V3(1, 1, 1) * 1e9, V3(1, 1, 1) * -1e9
for _, path in D.paths do
	for _, q in path.p do
		local y = bed(q[1], q[2])
		lo, hi = lo:Min(V3(q[1], y, q[2])), hi:Max(V3(q[1], y, q[2]))
	end
end
for _, q in PADS do
	lo, hi = lo:Min(V3(q[2] - q[4] - q[6], 1e9, q[3] - q[5] - q[6])), hi:Max(V3(q[2] + q[4] + q[6], -1e9, q[3] + q[5] + q[6]))
end
if not store:FindFirstChild("LakeShore_Terrain_before") then
	local keep = Instance.new("Folder")
	local y0, y1 = math.floor((lo.Y - 24) / 4), math.ceil((hi.Y + 24) / 4)
	for x = math.floor(lo.X / 256) * 64, math.floor(hi.X / 256) * 64, 64 do
		for z = math.floor(lo.Z / 256) * 64, math.floor(hi.Z / 256) * 64, 64 do
			local r = terrain:CopyRegion(Region3int16.new(Vector3int16.new(x, y0, z), Vector3int16.new(x + 63, y1, z + 63)))
			r.Name = ("%d %d %d"):format(x, y0, z) -- its corner, in cells
			r.Parent = keep
		end
		task.wait()
	end
	keep.Name, keep.Parent = "LakeShore_Terrain_before", store
end
-- Always by channels: at the shore ground and water share a cell, and ReadVoxels/WriteVoxels would lose the water there
local function read(region)
	local vox = terrain:ReadVoxelChannels(region, 4, { "SolidMaterial", "SolidOccupancy", "LiquidOccupancy" })
	return vox.SolidMaterial, vox.SolidOccupancy, vox.LiquidOccupancy
end
local function write(region, mats, occ, liquid)
	terrain:WriteVoxelChannels(region, 4, { SolidMaterial = mats, SolidOccupancy = occ, LiquidOccupancy = liquid })
end
local tops = {}
local function level(q) -- { name, x, z, half width, half depth, edge }: flat inside, back to the old ground over the edge. Returns the height
	local X, Z, hx, hz, edge = q[2], q[3], q[4], q[5], q[6]
	local n, sum, most = 0, 0, -math.huge
	for dx = -0.95, 0.95, 0.19 do
		for dz = -0.95, 0.95, 0.19 do
			local y = bed(X + dx * hx, Z + dz * hz)
			n, sum, most = n + 1, sum + y, math.max(most, y)
		end
	end
	local want = if q[1] == "pagoda" then sum / n else most -- on the slope the middle, elsewhere never lower than now
	local kept = store.LakeShore_Terrain_before -- the height of the first run stays: measured again on the levelled ground it crept up with every rerun
	want = kept:GetAttribute(q[1]) or want
	kept:SetAttribute(q[1], want)
	local x0, z0 = math.floor((X - hx - edge) / 4) * 4 - 4, math.floor((Z - hz - edge) / 4) * 4 - 4
	local nx, nz = math.ceil((2 * (hx + edge)) / 4) + 3, math.ceil((2 * (hz + edge)) / 4) + 3
	local low = math.floor((want - 32) / 4) * 4
	local region = Region3.new(V3(x0, low, z0), V3(x0 + nx * 4, low + 64, z0 + nz * 4))
	local cols = {}
	for ix = 1, nx do
		for iz = 1, nz do
			local x, z = x0 + ix * 4 - 2, z0 + iz * 4 - 2
			local d = V3(math.max(math.abs(x - X) - hx, 0), 0, math.max(math.abs(z - Z) - hz, 0)).Magnitude
			local now = bed(x, z)
			if d < edge and not wet(x, z) and not road(x, z) then
				local k = d / edge
				k = k * k * (3 - 2 * k)
				table.insert(cols, { ix, iz, x, z, want * (1 - k) + now * k })
			end
		end
	end
	for _, c in cols do
		c[6] = c[5]
	end
	for _ = 1, 5 do
		local mats, occ, liquid = read(region)
		for _, c in cols do
			for iy = 1, 16 do
				local o = math.clamp((c[6] - low - (iy - 1) * 4) / 4, 0, 1)
				occ[c[1]][iy][c[2]] = o
				if o == 0 then
					mats[c[1]][iy][c[2]] = M.Air
				elseif mats[c[1]][iy][c[2]] == M.Air or mats[c[1]][iy][c[2]] == M.Grass then -- Grass grows blades, which would stand through the slabs
					mats[c[1]][iy][c[2]] = M.LeafyGrass
				end
				if o == 1 then
					liquid[c[1]][iy][c[2]] = 0
				end
			end
		end
		write(region, mats, occ, liquid)
		task.wait(0.5) -- raycasts see changed ground only some frames later
		for _, c in cols do
			c[6] += math.clamp((c[5] - bed(c[3], c[4])) * 0.8, -2, 2)
		end
	end
	return want
end
local function trunks() -- trees and bushes of the forest with their feet
	local list = {}
	for _, f in forest:GetChildren() do
		if f:IsA("Folder") and (f.Name == "Bushes" or f.Name:find("^%-?%d+_%-?%d+$")) then
			for _, m in f:GetChildren() do
				if m:IsA("Model") then
					local near = m:FindFirstChild("Near")
					local p = (near or m):GetPivot().Position
					table.insert(list, { m, p, bed(p.X, p.Z), f.Name == "Bushes" })
				end
			end
		end
	end
	return list
end
local green = trunks()
for _, q in PADS do
	tops[q[1]] = level(q)
end
local lifted = 0
for _, t in green do -- trees on the new slopes keep their feet in the ground
	local dy = bed(t[2].X, t[2].Z) - t[3]
	if math.abs(dy) > 0.3 then
		for _, p in t[1]:GetDescendants() do
			if p:IsA("BasePart") then
				p.CFrame += up * dy
			end
		end
		if t[1]:GetAttribute("Foot") then
			t[1]:SetAttribute("Foot", t[1]:GetAttribute("Foot") + up * dy)
		end
		lifted += 1
	end
end

-- 2. What stands in the way: trees named in the data, and bushes and lanterns on the paths
local function onPath(x, z, more)
	for _, path in D.paths do
		for _, q in path.p do
			if math.abs(q[1] - x) < 14 and (V3(q[1] - x, 0, q[2] - z)).Magnitude < path.wide / 2 + more then
				return true
			end
		end
	end
	return false
end
for _, t in green do
	local x, z = t[2].X, t[2].Z
	local go = t[4] and (onPath(x, z, 2) or math.abs(x - CAR[1]) < CAR[3] / 2 + 3 and z > CAR[2] - CAR[4] / 2 - 3 and z < CAR[2] + CAR[4] / 2 + 3)
	go = go or t[4] and math.abs(x - CAR[1]) < D.openings[1][3] + 1 and z > CAR[2] and z < CAR[2] + CAR[4] / 2 + 16 -- the way in
	for _, s in D.stalls do
		go = go or math.abs(x - s[2]) < 7 and math.abs(z - s[3]) < 4
	end
	for _, q in if t[4] then {} else D.gone do -- the builder may have stepped a tree a little to the side
		go = go or (V3(q[1] - x, 0, q[2] - z)).Magnitude < 3 and onPath(x, z, 1)
	end
	if not t[4] and not go then -- a trunk in the red gates or their steps (the builder had stepped it there)
		local foot = (t[1]:FindFirstChild("Near") or t[1]):GetScale() * 0.28 * 1.6
		for _, path in D.paths do
			for _, q in if path.name == "gates" then path.p else {} do
				go = go or (V3(q[1] - x, 0, q[2] - z)).Magnitude < path.wide / 2 + 1 + foot
			end
		end
	end
	if go then
		away(t[1])
	end
end
for _, m in forest.Shore:GetChildren() do -- reeds that would grow through a boat
	local at = m:GetPivot().Position
	for _, q in if m.Name:find("^Shore_Reeds") then D.boats else {} do
		if m.Parent == forest.Shore and (V3(q[1] - at.X, 0, q[2] - at.Z)).Magnitude < 8.5 then
			away(m)
		end
	end
end

-- 3. Openings in the chains { x, z, half width, 1 = only for people }
local bars = {}
for _, p in CS:GetTagged("MapV2Road") do
	if p:GetAttribute("ForestRail") and p:IsDescendantOf(workspace) then
		table.insert(bars, p)
	end
end
for _, p in forest.RoadSides:GetChildren() do
	if p.Name == "ChainWall" then
		table.insert(bars, p)
	end
end
local cuts, tight = 0, {}
for _, o in D.openings do
	local C, r, any = V3(o[1], 0, o[2]), o[3], 0
	for i = #bars, 1, -1 do
		local p = bars[i]
		local wide = p.Size.X > p.Size.Z and p.Name ~= "ChainWall"
		local len = if wide then p.Size.X else p.Size.Z
		if (p.Position * flat - C).Magnitude < len / 2 + r + 3 then
			local function at(s)
				return p.CFrame * (if wide then CFrame.new(s, 0, 0) else CFrame.new(0, 0, s))
			end
			local runs, from = {}, nil
			for k = 0, math.ceil(len / 0.5) do
				local s = math.min(-len / 2 + k * 0.5, len / 2)
				local out = (at(s).Position * flat - C).Magnitude >= r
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
						CS:AddTag(c, "ShoreCut")
						c.Parent = p.Parent
						table.insert(bars, c)
					end
				end
				away(p)
				table.remove(bars, i)
				any += 1
			end
		end
	end
	for _, p in forest.Chains:GetChildren() do
		if (p.Position * flat - C).Magnitude < r + (if p.Name == "Chain" then 1.5 else 0.3) then
			away(p)
		end
	end
	if any == 0 then
		table.insert(tight, ("(%d, %d)"):format(o[1], o[2]))
	end
	cuts += any
end

-- 4. Paths: trodden earth with ragged edges, only the top of the ground
local paint, painted = {}, 0
for _, path in D.paths do
	if path.name ~= "gates" then
		for i = 2, #path.p do
			local a, b = V3(path.p[i - 1][1], 0, path.p[i - 1][2]), V3(path.p[i][1], 0, path.p[i][2])
			for t = 0, 1, 0.25 do
				local c = a:Lerp(b, t)
				for dx = -8, 8, 2 do
					for dz = -8, 8, 2 do
						local x, z = c.X + dx, c.Z + dz
						if math.sqrt(dx * dx + dz * dz) < path.wide / 2 - 0.6 + 1.6 * math.noise(x / 9, z / 9, 5) then
							local cx, cz = math.floor(x / 4), math.floor(z / 4)
							paint[cx * 100000 + cz] = { cx, cz }
						end
					end
				end
			end
		end
	end
end
do
	local tiles = {}
	for _, c in paint do
		local k = (c[1] // 32) * 100000 + c[2] // 32
		tiles[k] = tiles[k] or { c[1] // 32, c[2] // 32, {} }
		table.insert(tiles[k][3], c)
	end
	local KEEP = { [M.Rock] = true, [M.Air] = true }
	for _, t in tiles do
		local a, b = math.huge, -math.huge
		for _, c in t[3] do
			local y = bed(c[1] * 4 + 2, c[2] * 4 + 2)
			a, b = math.min(a, y), math.max(b, y)
		end
		local low, n = math.floor((a - 12) / 4) * 4, math.ceil((b - a + 28) / 4)
		local region = Region3.new(V3(t[1] * 128, low, t[2] * 128), V3(t[1] * 128 + 128, low + n * 4, t[2] * 128 + 128))
		local mats, occ, liquid = read(region)
		for _, c in t[3] do
			local ix, iz, depth = c[1] % 32 + 1, c[2] % 32 + 1, 0
			for iy = n, 1, -1 do
				local m = mats[ix][iy][iz]
				if liquid[ix][iy][iz] > 0 then
					break
				elseif m ~= M.Air and occ[ix][iy][iz] > 0 then
					if not KEEP[m] then
						mats[ix][iy][iz] = M.Ground
						painted += if depth == 0 then 1 else 0
					end
					depth += 1
					if depth == 2 then
						break
					end
				end
			end
		end
		write(region, mats, occ, liquid)
	end
	task.wait(0.5)
end

-- 5. Lanterns { x, z, turn, 1 = lights the ground } and benches { x, z, looks towards }
local along = sub("Path")
for _, l in D.lamps do
	local y = bed(l[1], l[2])
	place("Kita_LanternPost", CFrame.new(l[1], y - 0.1, l[2]) * CFrame.Angles(0, math.rad(l[3]), 0), 700, along)
	if l[4] == 1 then
		glow(V3(l[1], y + 7, l[2]), 28, 0.45, along)
	end
end
for _, b in D.benches do
	local at = V3(b[1], bed(b[1], b[2]) - 0.1, b[2])
	place("Street_Bench_Wood", CFrame.lookAt(at, at + V3(b[3], 0, b[4])), 350, along)
end
for _, o in D.openings do -- a post in the middle: people walk through, cars don't
	if o[4] == 1 then
		local y = road(o[1], o[2]) or bed(o[1], o[2])
		bollard(o[1], y, o[2], along)
	end
end
-- the little bridge over the brook
do
	local a, b = V3(D.plank[1], 0, D.plank[2]), V3(D.plank[3], 0, D.plank[4])
	a, b = a + up * (bed(a.X, a.Z) + 0.15), b + up * (bed(b.X, b.Z) + 0.15)
	local h = CFrame.lookAt((a + b) / 2, b)
	local len = (b - a).Magnitude
	plate("PlankBridge", a, b, 8, 0.7, WOOD, M.WoodPlanks, along, { CastShadow = true })
	for _, s in { -1, 1 } do
		part("PlankBeam", V3(0.7, 1.1, len), h * CFrame.new(s * 3.6, -1.1, 0), rgb(92, 68, 48), M.Wood, nil, along)
		for k = 0, 3 do
			part("PlankPost", V3(0.5, 3.6, 0.5), h * CFrame.new(s * 3.8, 1.6, len * (k / 3 - 0.5) * 0.97), rgb(92, 68, 48), M.Wood, nil, along)
		end
		part("PlankRail", V3(0.55, 0.4, len), h * CFrame.new(s * 3.8, 3.4, 0), WOOD, M.Wood, nil, along)
	end
end

-- 6. The way down with the small red gates: stone steps where it is steep
local gates = sub("Gates")
do
	local p
	for _, path in D.paths do
		p = if path.name == "gates" then path.p else p
	end
	local pts, dist = {}, 0
	local nextAt = 4
	for i = 2, #p do
		local a, b = V3(p[i - 1][1], 0, p[i - 1][2]), V3(p[i][1], 0, p[i][2])
		local l = (b - a).Magnitude
		while nextAt <= dist + l do
			local q = a:Lerp(b, (nextAt - dist) / l)
			table.insert(pts, { q, (b - a).Unit, bed(q.X, q.Z) })
			nextAt += 2.6
		end
		dist += l
	end
	local y = {}
	for i, q in pts do
		y[i] = q[3] + 0.25
	end
	for i = 2, #pts do -- no step higher than 1.8, up or down
		y[i] = math.max(y[i], y[i - 1] - 1.8)
	end
	for i = #pts - 1, 1, -1 do
		y[i] = math.max(y[i], y[i + 1] - 1.8)
	end
	for i, q in pts do
		local depth = y[i] - q[3] + 1.6
		local k = 140 + i * 7 % 18
		local cf = CFrame.lookAt(q[1] + up * (y[i] - depth / 2), q[1] + q[2] + up * (y[i] - depth / 2))
		far(part("Step", V3(7.4 + i * 5 % 3 * 0.3, depth, 2.75), cf, rgb(k, k - 3, k - 10), M.Slate, { CastShadow = true }, gates), 900)
	end
	for _, g in D.gates do
		local at, n = V3(g[1], 0, g[2]), V3(g[3], 0, g[4])
		local foot = math.huge
		local top = -math.huge
		for i, q in pts do
			if (q[1] - at).Magnitude < 2 then
				top = math.max(top, y[i])
			end
		end
		for _, s in { -1, 1 } do
			local c = at + n * s * 4.8
			foot = math.min(foot, bed(c.X, c.Z))
		end
		top = if top > -math.huge then top else foot
		local cf = CFrame.lookAt(at + up * top, at + up * top + V3(-g[4], 0, g[3]))
		for _, s in { -1, 1 } do
			local h = top + 11.5 - foot + 1
			local c = at + n * s * 4.8
			far(part("Torii", V3(h, 1.05, 1.05), CFrame.new(c.X, foot - 1 + h / 2, c.Z) * LAY, RED, M.Wood, { Shape = Enum.PartType.Cylinder, CastShadow = true }, gates), 900)
			far(part("ToriiFoot", V3(3.6, 1.4, 1.4), CFrame.new(c.X, bed(c.X, c.Z) - 0.1, c.Z) * LAY, BLACK, M.Wood, { Shape = Enum.PartType.Cylinder }, gates), 900)
		end
		far(part("Torii", V3(12, 0.9, 0.9), cf * CFrame.new(0, 9.2, 0), RED, M.Wood, nil, gates), 900)
		far(part("Torii", V3(14.4, 1.1, 1.2), cf * CFrame.new(0, 11.4, 0), RED, M.Wood, nil, gates), 900)
		far(part("Torii", V3(15.4, 0.5, 1.7), cf * CFrame.new(0, 12.2, 0), rgb(44, 40, 40), M.Wood, { CastShadow = true }, gates), 900)
	end
end

-- 7. Island: red bridge and tea house on a low stone base
local island = sub("Island")
do
	local x, z = D.bridge[1], D.bridge[2]
	local y = math.max(bed(x, z - 19.5), bed(x, z + 19.5), LEVEL + 0.8) - 0.1
	place("Kita_RedBridge", CFrame.new(x, y, z), nil, island)
	for _, s in { -1, 1 } do -- no step at either end
		local a = V3(x, y + 0.15, z + s * 19.8)
		local out = z + s * 30
		plate("BridgeEnd", a, V3(x, bed(x, out) - 0.1, out), 11, 1.4, STONE, M.Slate, island)
	end
	local top = tops.tea + 0.9
	part("TeaBase", V3(45, 4, 33), CFrame.new(TEA[1], top - 2, TEA[2]), rgb(138, 134, 126), M.Slate, { CastShadow = true }, island)
	place("Kita_TeaHouse", CFrame.new(TEA[1], top, TEA[2]) * CFrame.Angles(0, math.pi, 0), nil, island) -- its front looks at the bridge
	part("TeaStep", V3(12, 1.2, 3), CFrame.new(TEA[1], top - 1.05, TEA[2] + 17.6), rgb(148, 144, 136), M.Slate, nil, island)
	glow(V3(TEA[1], top + 8, TEA[2] + 12), 40, 0.6, island)
end

-- 8. Pagoda on two stone steps, its front to the lake
local temple = sub("Pagoda")
do
	local y = tops.pagoda
	part("PagodaBase", V3(68, 4, 68), CFrame.new(PAG[1], y - 0.8, PAG[2]), rgb(128, 125, 118), M.Slate, { CastShadow = true }, temple)
	part("PagodaBase", V3(62, 2, 62), CFrame.new(PAG[1], y + 1.4, PAG[2]), rgb(142, 138, 130), M.Slate, { CastShadow = true }, temple)
	part("PagodaStep", V3(3, 1.2, 14), CFrame.new(PAG[1] + 32, y + 1.2, PAG[2]), rgb(150, 146, 138), M.Slate, nil, temple)
	part("PagodaStep", V3(3, 1.4, 14), CFrame.new(PAG[1] + 35.2, y + 0.1, PAG[2]), rgb(150, 146, 138), M.Slate, nil, temple)
	place("Kiri_Pagoda", CFrame.new(PAG[1], y + 2.4, PAG[2]) * CFrame.Angles(0, -math.pi / 2, 0), nil, temple)
	for _, s in { -1, 1 } do
		local c = V3(PAG[1] + 39, 0, PAG[2] + s * 10)
		place("Kita_LanternPost", CFrame.new(c.X, bed(c.X, c.Z) - 0.1, c.Z), 700, temple)
		glow(V3(c.X, bed(c.X, c.Z) + 7, c.Z), 30, 0.5, temple)
	end
end

-- 9. Car park: slab, way in from the lake road, bays, chains round it with a gap for the path
local lot = sub("CarPark")
do
	local X, Z, w, d = CAR[1], CAR[2], CAR[3], CAR[4]
	local y = tops.car + 0.35
	part("ParkingSlab", V3(w, 3, d), CFrame.new(X, y - 1.5, Z), rgb(205, 160, 112), M.Asphalt, nil, lot)
	local o = D.openings[1]
	local s = Z + d / 2 -- the slab's edge towards the road
	local N = 8
	for k = 1, N do -- strips: the road's edge is bent and not quite level
		local x = o[1] + (k - 0.5) / N * 2 * o[3] - o[3]
		local e, ry = s, nil
		while not ry and e < s + 40 do
			e += 0.5
			ry = road(x, e)
		end
		if ry then
			local e2 = e + 1.5
			local y2 = road(x, e2) or ry
			plate("CarParkEntrance", V3(x, y, s - 0.5), V3(x, y2 - 0.02, e2), 2 * o[3] / N + 0.1, 2, rgb(205, 160, 112), M.Asphalt, lot)
		else
			table.insert(tight, ("no road before the car park at x %d"):format(x))
		end
	end
	for k = 0, 11 do
		if k > 0 then
			far(part("BayLine", V3(0.5, 0.1, 18), CFrame.new(X - w / 2 + k * w / 12, y + 0.01, Z - d / 2 + 10), rgb(226, 220, 212), M.SmoothPlastic, GHOST, lot), 400)
		end
	end
	local gap = 6
	local c = function(x, z)
		return V3(x, y, z)
	end
	local x0, x1, z0, z1 = X - w / 2 + 0.6, X + w / 2 - 0.6, Z - d / 2 + 0.6, Z + d / 2 - 0.6
	fence(c(x0, z1), c(x0, z0), lot)
	fence(c(x1, z1), c(x1, z0), lot)
	fence(c(x0, z0), c(X - gap, z0), lot)
	fence(c(X + gap, z0), c(x1, z0), lot)
	fence(c(x0, z1), c(o[1] - o[3] - 1, z1), lot)
	fence(c(o[1] + o[3] + 1, z1), c(x1, z1), lot)
	bollard(X, y, z0, lot)
	plate("PathRamp", V3(X, y - 0.02, Z - d / 2 + 0.3), V3(X, bed(X, Z - d / 2 - 9) - 0.15, Z - d / 2 - 9), 10, 1.5, STONE, M.Slate, lot)
	for _, x in { X - w / 2 + 2.5, X + w / 2 - 2.5 } do
		place("Kita_LanternPost", CFrame.new(x, y, Z - d / 2 + 2.5), 700, lot)
		glow(V3(x, y + 7, Z - d / 2 + 2.5), 36, 0.6, lot)
	end
end

-- 10. Lawn: food stalls with their front to the lake, blankets with what people brought
local lawn = sub("Lawn")
for _, s in D.stalls do
	local y = -math.huge
	for dx = -5, 5, 5 do
		y = math.max(y, bed(s[2] + dx, s[3] - 2), bed(s[2] + dx, s[3] + 2))
	end
	place(s[1], CFrame.new(s[2], y - 0.1, s[3]), 700, lawn)
end
local CLOTH = { rgb(172, 58, 52), rgb(58, 82, 128), rgb(214, 196, 160), rgb(96, 122, 84) }
for _, m in D.mats do -- { x, z, turn, colour, what lies on it }
	local y, n = bed(m[1], m[2]), slope(m[1], m[2])
	local turn = CFrame.Angles(0, math.rad(m[3]), 0)
	local side = turn.RightVector
	side = (side - n * side:Dot(n)).Unit
	local cf = CFrame.fromMatrix(V3(m[1], y, m[2]) + n * 0.12, side, n)
	far(part("Blanket", V3(8, 0.16, 6), cf, CLOTH[m[4] + 1], M.Fabric, { CanCollide = false }, lawn), 380)
	far(part("BlanketStripe", V3(8.02, 0.17, 0.7), cf * CFrame.new(0, 0.01, 1.9), rgb(232, 226, 214), M.Fabric, GHOST, lawn), 250)
	far(part("LunchBox", V3(1.5, 0.75, 1.1), cf * CFrame.new(0.4, 0.45, -0.3) * CFrame.Angles(0, 0.4, 0), if m[5] == 0 then BLACK else rgb(120, 34, 30), M.SmoothPlastic, GHOST, lawn), 250)
	if m[5] > 0 then
		far(part("Flask", V3(1.4, 0.5, 0.5), cf * CFrame.new(1.9, 0.75, 0.5) * LAY, rgb(70, 96, 84), M.Metal, { Shape = Enum.PartType.Cylinder, CanCollide = false, CanQuery = false }, lawn), 250)
	end
	for k = 1, m[5] do
		far(part("Cushion", V3(0.45, 1.9, 1.9), cf * CFrame.new(-2.4 + (k - 1) * 1.2, 0.3, -1.6 + (k - 1) * 3) * LAY, CLOTH[(m[4] + k) % 4 + 1], M.Fabric, { Shape = Enum.PartType.Cylinder, CanCollide = false, CanQuery = false }, lawn), 250)
	end
end

-- 11. Jetty { x, z from, z to, width } and boats { x, z, turn, 1 afloat, 0 pulled up on the shore }
local water = sub("Boats")
do
	local J = D.jetty
	local x, a, b, w = J[1], J[2], J[3], J[4]
	local y = LEVEL + 2.2
	plate("JettyRamp", V3(x, bed(x, a + 9) + 0.05, a + 9), V3(x, y, a), w, 0.6, WOOD, M.WoodPlanks, water, { CastShadow = true })
	part("Jetty", V3(w, 0.6, a - b), CFrame.new(x, y - 0.3, (a + b) / 2), WOOD, M.WoodPlanks, { CastShadow = true }, water)
	for z = a - 2, b, -10.5 do
		for _, s in { -1, 1 } do
			local foot = bed(x + s * (w / 2 - 0.3), z) - 1.5
			local h = y + 1.7 - foot
			part("JettyPost", V3(h, 0.9, 0.9), CFrame.new(x + s * (w / 2 - 0.1), foot + h / 2, z) * LAY, rgb(84, 64, 46), M.Wood, { Shape = Enum.PartType.Cylinder }, water)
		end
	end
	place("Kita_LanternPost", CFrame.new(x + w / 2 - 1.2, y, b + 1.4), 700, water)
	glow(V3(x + w / 2 - 1.2, y + 7, b + 1.4), 32, 0.55, water)
end
local afloat, dryBoats = 0, {}
for _, q in D.boats do
	local depth = LEVEL - bed(q[1], q[2])
	local cf
	if q[4] == 1 then
		if depth < 0.7 then
			table.insert(dryBoats, ("(%d, %d) %.1f deep"):format(q[1], q[2], depth))
		end
		cf = CFrame.new(q[1], LEVEL - 0.15, q[2]) * CFrame.Angles(0, math.rad(q[3]), 0) -- the floor boards lie 0.7 over the keel; the boat rocks, and lower down water showed inside
	else
		local turn = CFrame.Angles(0, math.rad(q[3]), 0)
		local a, b = V3(q[1], 0, q[2]) + turn.LookVector * 5, V3(q[1], 0, q[2]) - turn.LookVector * 5
		a, b = a + up * bed(a.X, a.Z), b + up * bed(b.X, b.Z)
		cf = CFrame.lookAt((a + b) / 2 - up * 0.15, a) * CFrame.Angles(0, 0, math.rad(7))
	end
	local m = place("Rowing_Boat", cf, 800, water)
	if m and q[4] == 1 then
		m:SetAttribute("Rest", cf)
		CS:AddTag(m, "LakeBoat")
		afloat += 1
	end
end

-- 12. Wind: the same for petals, grass and, on the players' screens (LakeLife.client.luau), for crowns, reeds and boats
workspace.GlobalWind = V3(6, 0, 3)
local reeds = 0
for _, m in forest.Shore:GetChildren() do
	if m.Name:find("^Shore_Reeds") then
		m:SetAttribute("Rest", m:GetPivot())
		CS:AddTag(m, "WindReed")
		reeds += 1
	end
end

local function list(t)
	local l = {}
	for n, k in t do
		table.insert(l, n .. " " .. k)
	end
	table.sort(l)
	return if #l > 0 then table.concat(l, ", ") else "none"
end
local msg = ("BuildLakeShore: heights: car park %.1f, tea house %.1f, pagoda %.1f; %d trees and bushes moved with the ground; %d rail pieces cut for %d openings%s; %d columns of path; %d boats afloat%s; %d reeds in the wind\nmade: %s\nmoved away: %s\nmissing: %s"):format(
	tops.car, tops.tea, tops.pagoda, lifted, cuts, #D.openings, if #tight > 0 then " (NOT open: " .. table.concat(tight, " ") .. ")" else "", painted, afloat,
	if #dryBoats > 0 then " (aground: " .. table.concat(dryBoats, " ") .. ")" else "", reeds, list(made), list(moved), list(missing))
print(msg)
return msg

--!nocheck
-- Farmland: rolling fields between the roads, dirt tracks, farms, wind pumps, lone trees. The corn itself is made on every screen by CornField.client.luau from the plan
-- that this script puts into ReplicatedStorage.FarmData. Run in EDIT mode in CarGame_MapV2 after ImportFarmKit.
-- Reads ServerStorage.MapV2Data.Farmland1 / 2 / 3 (Data/farmland_1.json, _2, _3 as text). A rerun replaces City.Farmland.
-- Before: ServerStorage.Farmland_Terrain_before; a rerun starts from it. Moved originals (rails along the fields): ServerStorage.Farmland_Removed.
assert(game.PlaceId == 101347881120570, "BuildFarmland: wrong place, only CarGame_MapV2 (101347881120570)")
local CS, HS, store, RS = game:GetService("CollectionService"), game:GetService("HttpService"), game:GetService("ServerStorage"), game:GetService("ReplicatedStorage")
local M, V3, terrain, city = Enum.Material, Vector3.new, workspace.Terrain, workspace.City
local up, rgb = Vector3.yAxis, Color3.fromRGB
local texts = {}
for k = 1, 3 do
	texts[k] = assert(store.MapV2Data:FindFirstChild("Farmland" .. k), "BuildFarmland: MapV2Data.Farmland" .. k .. " is missing").Value
end
local G, P, B = HS:JSONDecode(texts[1]), HS:JSONDecode(texts[2]), HS:JSONDecode(texts[3])
local kit = assert(store:FindFirstChild("FarmKit"), "BuildFarmland: run ImportFarmKit first")
assert(RS:FindFirstChild("FarmCorn"), "BuildFarmland: run ImportFarmKit first")
local forestKit = store:FindFirstChild("ForestKit")
local TOP = 400
local BOX = { P.x0, P.z0, P.x0 + P.nx * 8 * P.cell, P.z0 + P.nz * 8 * P.cell }
local WOOD, GREY = rgb(112, 96, 78), rgb(122, 112, 98)
local LAY = CFrame.Angles(0, 0, math.pi / 2)
local missing = {}
if city:FindFirstChild("Farmland") then
	city.Farmland:Destroy()
end
local removed = store:FindFirstChild("Farmland_Removed") or Instance.new("Folder")
removed.Name, removed.Parent = "Farmland_Removed", store
for _, p in removed:GetChildren() do
	local home = p:FindFirstChild("Home")
	if home then
		p.Parent = home.Value
		home:Destroy()
	end
end
local root = Instance.new("Folder")
root.Name, root.Parent = "Farmland", city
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
local function inBox(q, more)
	return q.X > BOX[1] - more and q.X < BOX[3] + more and q.Z > BOX[2] - more and q.Z < BOX[4] + more
end

-- Farm things that stood on a dirt track, or a silo on one: { x, z in the plan, new x, new z }
local MOVED = {
	{ -4096, 792, -4102, 782 }, -- house: a track ended in its porch
	{ -2486, 316, -2472, 316 }, -- shed
	{ -3484, 1434, -3488, 1428 }, { -3456, 1424, -3472, 1400 }, -- silos
	{ -3512, 846, -3518, 842 }, { -3505, 852, -3497, 856 }, { -3430, 790, -3438, 786 }, { -2478, 284, -2478, 280 }, -- bales
}

-- The plan
local CODE = {}
for i = 0, 63 do
	CODE[("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"):byte(i + 1)] = i
end
local rows, columns, H = #G.rows, #G.rows[1] // 2, {}
for j, row in G.rows do
	H[j] = table.create(columns, 0)
	for i = 1, columns do
		H[j][i] = G.low + 0.02 * (CODE[row:byte(2 * i - 1)] * 64 + CODE[row:byte(2 * i)])
	end
end
local function plan(x, z) -- height, share of free ground (0 on a road, dealership or other district)
	local u, v = (x - G.x0) / G.step, (z - G.z0) / G.step
	if u < -2.2 or v < -2.2 or u >= columns - 1 or v >= rows - 1 then
		return nil, 0
	end
	u, v = math.max(u, 0), math.max(v, 0) -- west and north the field goes on for 24 to the highway's edge
	local i, j = math.floor(u), math.floor(v)
	local p, q = u - i, v - j
	local function at(a, b)
		return H[b + 1][a + 1], B.free[b + 1]:byte(a + 1) - 48
	end
	local a, fa = at(i, j)
	local b, fb = at(i + 1, j)
	local c, fc = at(i, j + 1)
	local d, fd = at(i + 1, j + 1)
	return (a * (1 - p) + b * p) * (1 - q) + (c * (1 - p) + d * p) * q, (fa * (1 - p) + fb * p) * (1 - q) + (fc * (1 - p) + fd * p) * q
end
-- distance to the next dirt track, by squares of 64
local grid = {}
for name, line in B.tracks do
	for i = 2, #line do
		local a, b = line[i - 1], line[i]
		for x = math.floor((math.min(a[1], b[1]) - 24) / 64), math.floor((math.max(a[1], b[1]) + 24) / 64) do
			for z = math.floor((math.min(a[2], b[2]) - 24) / 64), math.floor((math.max(a[2], b[2]) + 24) / 64) do
				local k = x * 1000 + z
				grid[k] = grid[k] or {}
				table.insert(grid[k], { a[1], a[2], b[1], b[2] })
			end
		end
	end
end
local function track(x, z)
	local best = 99
	for _, s in grid[x // 64 * 1000 + z // 64] or {} do
		local dx, dz = s[3] - s[1], s[4] - s[2]
		local t = math.clamp(((x - s[1]) * dx + (z - s[2]) * dz) / (dx * dx + dz * dz), 0, 1)
		best = math.min(best, math.sqrt((x - s[1] - dx * t) ^ 2 + (z - s[2] - dz * t) ^ 2))
	end
	return best
end
local function yard(x, z) -- below 1: inside a farm's yard
	local best = 9
	for _, y in B.yards do
		best = math.min(best, math.sqrt(((x - y[1]) / (y[3] * 1.12)) ^ 2 + ((z - y[2]) / (y[4] * 1.12)) ^ 2))
	end
	return best
end

-- The ground as before the first run
local lo = V3(math.floor(BOX[1] / 256) * 256, 0, math.floor(BOX[2] / 256) * 256)
local hi = V3(math.ceil(BOX[3] / 256) * 256, 0, math.ceil(BOX[4] / 256) * 256)
local before = store:FindFirstChild("Farmland_Terrain_before")
if before then
	for _, q in before:GetChildren() do
		local c = q.Name:split(" ")
		terrain:PasteRegion(q, Vector3int16.new(tonumber(c[1]), tonumber(c[2]), tonumber(c[3])), true)
	end
else
	before = Instance.new("Folder")
	for x = lo.X, hi.X - 1, 256 do
		for z = lo.Z, hi.Z - 1, 256 do
			local r = terrain:CopyRegion(Region3int16.new(Vector3int16.new(x / 4, -16, z / 4), Vector3int16.new(x / 4 + 63, 47, z / 4 + 63)))
			r.Name = ("%d %d %d"):format(x / 4, -16, z / 4)
			r.Parent = before
		end
		task.wait()
	end
	before.Name, before.Parent = "Farmland_Terrain_before", store
end
task.wait(0.8)
local dry = RaycastParams.new()
dry.FilterType, dry.FilterDescendantsInstances, dry.IgnoreWater = Enum.RaycastFilterType.Include, { terrain }, true
local function bed(x, z)
	local hit = workspace:Raycast(V3(x, TOP, z), V3(0, -TOP - 60, 0), dry)
	return hit and hit.Position.Y
end

-- 1. Roads near the fields, and their rails: open wherever a field lies behind
local roads, rails = {}, {}
for _, p in CS:GetTagged("MapV2Road") do
	if p:IsA("BasePart") and p:IsDescendantOf(workspace) and inBox(p.Position, p.Size.Magnitude / 2 + 60) then
		if p.Name == "GuardRail" then
			table.insert(rails, p)
		elseif p.Transparency < 1 and p.Name ~= "WallRail" and p.Name ~= "DeckWall" then
			table.insert(roads, p)
		end
	end
end
for _, p in CS:GetTagged("MapV2Junction") do -- the roundabout's asphalt has its own tag
	if p:IsA("BasePart") and p.Parent == city:FindFirstChild("Roads") and inBox(p.Position, p.Size.Magnitude / 2) then
		table.insert(roads, p)
	end
end
local onRoad = RaycastParams.new()
onRoad.FilterType, onRoad.FilterDescendantsInstances = Enum.RaycastFilterType.Include, roads
local function road(x, z)
	local hit = workspace:Raycast(V3(x, TOP, z), V3(0, -TOP - 60, 0), onRoad)
	return hit and hit.Position.Y
end
local opened = 0
for _, p in rails do
	local size = p.Size
	local along = if size.X > size.Z then p.CFrame.RightVector else p.CFrame.LookVector
	local out = V3(along.Z, 0, -along.X).Unit
	local field, half = false, math.max(size.X, size.Z) / 2
	for _, s in { -1, 1 } do
		local yes, all = 0, 0
		for _, t in { -0.8, 0, 0.8 } do
			local q = p.Position + along * half * t + out * s * 20 -- 15 is still the road's edge in the plan's coarse squares
			local y, free = plan(q.X, q.Z)
			all += 1
			if y and free > 0.9 and math.abs(y - p.Position.Y) < 7 then
				yes += 1
			end
		end
		field = field or yes == all
	end
	for t = -1, 1, 0.1 do -- a dirt track goes through here
		local q = p.Position + along * half * t
		local y = plan(math.clamp(q.X, BOX[1] + 1, BOX[3] - 1), math.clamp(q.Z, BOX[2] + 1, BOX[4] - 1))
		field = field or track(q.X, q.Z) < 9 and y and math.abs(y - p.Position.Y) < 9
	end
	if field then
		local home = Instance.new("ObjectValue")
		home.Name, home.Value, home.Parent = "Home", p.Parent, p
		p.Parent = removed
		opened += 1
	end
end

-- 2. The ground: hills after the plan, furrowed earth under the corn, grass and dust along the roads, worn earth on tracks and yards
local pads = {}
for _, p in CS:GetTagged("DealershipPlot") do
	if inBox(p.Position, 0) then
		table.insert(pads, p)
	end
end
local NATURE = { [M.Grass] = true, [M.LeafyGrass] = true, [M.Ground] = true, [M.Mud] = true, [M.Sand] = true, [M.Rock] = true, [M.Slate] = true, [M.Pavement] = true, [M.Asphalt] = true, [M.Concrete] = true, [M.Sandstone] = true }
local shaped, most, wet = 0, { 0, 0 }, 0
local AROUND = { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 }, { 0.7, 0.7 }, { -0.7, 0.7 }, { 0.7, -0.7 }, { -0.7, -0.7 } }
local memo = {}
local function roadAt(x, z) -- road height over this column of ground, asked once
	local k = x // 4 * 100000 + z // 4
	if memo[k] == nil then
		memo[k] = road(x // 4 * 4 + 2, z // 4 * 4 + 2) or false
	end
	return memo[k]
end
-- The next road at the same level as the field, within 12: its height and distance. Without this a ditch up to 3 deep stays between road and field.
local function edgeOf(x, z, y)
	for k = 1, 3 do
		for _, o in AROUND do
			local r = roadAt(x + o[1] * k * 4, z + o[2] * k * 4)
			if r and math.abs(r - y) < 6 then
				return r, k
			end
		end
	end
	return nil, 0
end
local function nextToField(x, z)
	for k = 1, 4 do
		for _, o in AROUND do
			local _, free = plan(x + o[1] * k * 4, z + o[2] * k * 4)
			if free > 0.35 and not roadAt(x + o[1] * k * 4, z + o[2] * k * 4) then
				return true
			end
		end
	end
	return false
end
for x0 = lo.X, hi.X - 1, 256 do
	for z0 = lo.Z, hi.Z - 1, 256 do
		local set, a, c = {}, math.huge, -math.huge
		for ix = 1, 64 do
			for iz = 1, 64 do
				local x, z = x0 + ix * 4 - 2, z0 + iz * 4 - 2
				local y, free = plan(x, z)
				local over = y and roadAt(x, z)
				local edge, steps = nil, 0
				if y and not over then
					edge, steps = edgeOf(x, z, y)
				end
				if y and (not over and (free > 0.35 or edge and nextToField(x, z)) or over and math.abs(over - y) < 6 and nextToField(x, z)) then
					local keep = false
					for _, p in pads do
						local q = p.CFrame:PointToObjectSpace(V3(x, p.Position.Y, z))
						keep = keep or math.abs(q.X) < p.Size.X / 2 + 6 and math.abs(q.Z) < p.Size.Z / 2 + 6
					end
					local was = not keep and bed(x, z)
					if was then
						local d = track(x, z)
						y += 0.16 * math.noise(x / 7, z / 7, 1) * math.clamp((d - 6) / 6, 0, 1) - 0.12 -- clods; the tracks are smooth
						if over then
							y = over - 0.5
						elseif edge then -- beside a road: just below its real edge
							y = (edge - 0.05) * (4 - steps) / 3 + y * (steps - 1) / 3
						elseif free < 0.95 then
							local k = math.clamp((free - 0.35) / 0.6, 0, 1)
							y = was * (1 - k) + y * k
						end
						most[1], most[2] = math.max(most[1], y - was), math.min(most[2], y - was)
						a, c = math.min(a, y, was), math.max(c, y, was)
						table.insert(set, { ix, iz, y, was, d, x, z, free })
					end
				end
			end
		end
		if #set > 0 then
			a, c = math.floor((a - 14) / 4) * 4, math.ceil((c + 10) / 4) * 4
			local region = Region3.new(V3(x0, a, z0), V3(x0 + 256, c, z0 + 256))
			local vox = terrain:ReadVoxelChannels(region, 4, { "SolidMaterial", "SolidOccupancy", "LiquidOccupancy" })
			local mats, occ, liquid = vox.SolidMaterial, vox.SolidOccupancy, vox.LiquidOccupancy
			for _, q in set do
				local fill = q[3] - 2
				local n = math.noise(q[6] / 37, q[7] / 37, 9) + 0.5 * math.noise(q[6] / 8, q[7] / 8, 2)
				local face
				if q[5] < 9 or yard(q[6], q[7]) < 1 then -- worn earth, grass where no wheel goes
					face = if q[5] < 2.5 and n > 0.12 or q[5] > 7 and n > 0.2 then M.Grass elseif n < -0.42 then M.Mud else M.Ground
				elseif q[8] < 0.999 or q[5] < 15 then -- the edge of a field
					face = if n > 0.1 then M.Grass elseif n > -0.3 then M.LeafyGrass else M.Ground
				else
					face = if n > 0.55 then M.LeafyGrass elseif n < -0.3 then M.Mud else M.Ground
				end
				for iy = 1, (c - a) // 4 do
					local y0 = a + (iy - 1) * 4
					local o = math.clamp((fill - y0) / 4, 0, 1)
					local m = mats[q[1]][iy][q[2]]
					occ[q[1]][iy][q[2]] = o
					if liquid[q[1]][iy][q[2]] > 0 then
						liquid[q[1]][iy][q[2]] = 0
						wet += 1
					end
					if o == 0 then
						m = M.Air
					elseif m == M.Air or fill - y0 < 8 and NATURE[m] then
						m = face
					end
					mats[q[1]][iy][q[2]] = m
				end
				shaped += 1
			end
			terrain:WriteVoxelChannels(region, 4, { SolidMaterial = mats, SolidOccupancy = occ, LiquidOccupancy = liquid })
		end
	end
	task.wait()
end
task.wait(0.8)
local worst, sum, tests = 0, 0, 0 -- is the ground where the corn expects it?
for x = BOX[1] + 30, BOX[3] - 30, 37 do
	for z = BOX[2] + 30, BOX[4] - 30, 37 do
		local y, free = plan(x, z)
		local now = y and free == 1 and not road(x, z) and bed(x, z)
		if now then
			worst, sum, tests = math.max(worst, math.abs(now - y)), sum + math.abs(now - y), tests + 1
		end
	end
end

-- 3. Farms, wind pumps, trees, bales
local things, solid = sub("Places"), sub("Solid")
local others = OverlapParams.new()
others.FilterType, others.FilterDescendantsInstances = Enum.RaycastFilterType.Exclude, { terrain, root }
local function block(name, cf, size, offset, turn) -- invisible, what cars and people hit
	return part(name, size, cf * CFrame.new(offset) * CFrame.Angles(0, turn or 0, 0), GREY, M.WoodPlanks, { Transparency = 1, CanQuery = false }, solid)
end
local LIMIT = { Farm_House = 2200, Farm_Barn = 2200, Farm_Silo = 2200, Farm_WindPump = 1800, Farm_Shed = 1100, Farm_Bale = 650 }
local FINE = { Farm_Paint_Trim = 900, Farm_Wood_Frame = 900, Farm_Wood_Ladder = 350, Glass = 700, Farm_Wood_Inside = 700 }
local SOLID = {
	Farm_House = function(cf, s)
		block("House", cf, V3(36, 36, 26) * s, V3(0, 17, 0) * s)
		block("Porch", cf, V3(44.5, 3.4, 9) * s, V3(4.2, 0.7, -17.5) * s)
		block("Porch", cf, V3(8.5, 3.4, 21) * s, V3(22.2, 0.7, -2.5) * s)
		block("Step", cf, V3(6.8, 1.2, 3.6) * s, V3(0, 0.3, -23.8) * s)
	end,
	Farm_Barn = function(cf, s) -- cars drive through: 20 wide, 16 high
		for _, x in { -1, 1 } do
			block("BarnSide", cf, V3(1.6, 18, 66) * s, V3(x * 23, 8, 0) * s)
			for _, z in { -1, 1 } do
				block("BarnFront", cf, V3(13, 18, 2) * s, V3(x * 16.6, 8, z * 33) * s)
			end
			for _, z in { -22, -11, 0, 11, 22 } do
				block("BarnPost", cf, V3(1.3, 18, 1.3) * s, V3(x * 15, 8, z) * s)
			end
		end
		for _, z in { -1, 1 } do
			block("BarnFront", cf, V3(30, 20, 1.4) * s, V3(0, 27, z * 33) * s)
		end
	end,
	Farm_Silo = function(cf, s)
		for k = 0, 2 do
			block("Silo", cf, V3(22, 32, 6.4) * s, V3(0, 15, 0), k * math.pi / 3)
			block("Silo", cf, V3(6.4, 32, 22) * s, V3(0, 15, 0), k * math.pi / 3)
		end
	end,
	Farm_WindPump = function(cf, s)
		for _, x in { -1, 1 } do
			for _, z in { -1, 1 } do
				block("PumpLeg", cf, V3(1.4, 14, 1.4) * s, V3(x * 4.6, 6, z * 4.6) * s)
			end
		end
	end,
	Farm_Shed = function(cf, s)
		block("Shed", cf, V3(18.4, 11, 14.4) * s, V3(0, 4.5, 0) * s)
	end,
	Farm_Bale = function(cf, s)
		block("Bale", cf, V3(5.6, 5.4, 5) * s, V3(0, 2.6, 0) * s)
	end,
}
local count, standing, hung = {}, {}, 0
for _, q in B.items do
	local name, x, z, turn, size = table.unpack(q)
	for _, m in MOVED do
		if m[1] == x and m[2] == z then
			x, z = m[3], m[4]
			break
		end
	end
	local y = bed(x, z)
	local src
	if name == "Tree" then
		src = store:FindFirstChild("MidKit") and store.MidKit:FindFirstChild("Zelkova_Tree_V3") or store:FindFirstChild("MountainKit") and store.MountainKit:FindFirstChild("Zelkova_Tree_V1")
	else
		src = kit:FindFirstChild(name)
	end
	if not src or not y then
		missing[name] = (missing[name] or 0) + 1
		continue
	end
	local reach = if name == "Farm_Barn" then 30 elseif name == "Farm_House" then 16 elseif name == "Farm_Shed" then 7 else 3
	local lowest, highest = y, y
	for k = 0, 7 do
		local b = bed(x + math.cos(k * math.pi / 4) * reach, z + math.sin(k * math.pi / 4) * reach) or y
		lowest, highest = math.min(lowest, b), math.max(highest, b)
	end
	hung = math.max(hung, highest - lowest)
	y = if name == "Farm_Barn" or name == "Farm_House" then (lowest + highest) / 2 elseif name == "Farm_Bale" then lowest else lowest + 0.1
	local cf = CFrame.new(x, y, z) * CFrame.Angles(0, math.rad(turn), 0)
	for _, p in workspace:GetPartBoundsInBox(cf + up * 12, V3(reach * 1.6, 18, reach * 1.6), others) do
		standing[p.Name] = (standing[p.Name] or 0) + 1
	end
	local m = src:Clone()
	m:ScaleTo(src:GetScale() * size)
	m:PivotTo(cf)
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") then
			p.Anchored, p.CanTouch, p.CastShadow = true, false, p.Name ~= "Glass" and p.Name ~= "Farm_Wood_Ladder"
			far(p, if name == "Tree" then 2600 else FINE[p.Name] or LIMIT[name])
			if p.Name == "Glow" then
				p:SetAttribute("NeonColor", p.Color)
				CS:AddTag(p, "StreetLight")
			elseif p.Name == "Farm_Tin_Rotor" then
				CS:AddTag(p, "WindWheel")
				p.CastShadow = false
			end
		end
	end
	if name == "Farm_House" or name == "Farm_Barn" then -- a warm lamp: under the porch, inside the barn
		for _, at in if name == "Farm_House" then { V3(-8, 10, -18), V3(10, 10, -18) } else { V3(0, 17, -14), V3(0, 17, 14) } do
			local p = part("PostLight", V3(0.5, 0.5, 0.5), cf * CFrame.new(at), rgb(255, 206, 140), M.Neon, { CanCollide = false, CanQuery = false }, things)
			p:SetAttribute("NeonColor", p.Color)
			CS:AddTag(p, "StreetLight")
			local g = Instance.new("PointLight")
			g.Range, g.Brightness, g.Color, g.Shadows, g.Parent = 34, 0.9, rgb(255, 178, 100), false, p
		end
	end
	m.Parent = things
	if SOLID[name] then
		SOLID[name](cf, size)
	end
	count[name] = (count[name] or 0) + 1
end
-- old fences round the yards: crooked posts, two boards, some gone
local boards = 0
for r, run in B.fence do
	for i, q in run do
		local y = bed(q[1], q[2])
		if y then
			local n = (r * 31 + i * 17) % 11
			far(part("FencePost", V3(0.7, 5.2, 0.7), CFrame.new(q[1], y + 1.7, q[2]) * CFrame.Angles((n - 5) * 0.012, n, (n % 4 - 1.5) * 0.03), WOOD:Lerp(GREY, n / 11), M.Wood, { CastShadow = true }, things), 450)
			local b = run[i + 1]
			local yb = b and bed(b[1], b[2])
			if yb then
				for k, h in { 1.5, 3.3 } do
					if (n + k * 3) % 9 ~= 0 then
						local u, v = V3(q[1], y + h + (n % 3 - 1) * 0.12, q[2]), V3(b[1], yb + h, b[2])
						far(part("FenceBoard", V3(0.25, 0.8, (v - u).Magnitude + 0.5), CFrame.lookAt((u + v) / 2, v), WOOD:Lerp(GREY, (n + k) % 7 / 7), M.WoodPlanks, { CanCollide = false, CanQuery = false }, things), 450)
						boards += 1
					end
				end
			end
		end
	end
end
-- telegraph poles along some tracks, wires hanging between them
local poles = 0
for _, line in B.poles do
	for _, q in line do -- one pole stood in the middle of a track
		if track(q[1], q[2]) < 6 then
			q[1] -= 9
		end
	end
	local last
	for i, q in line do
		local y = bed(q[1], q[2])
		if y then
			local nextOne = line[i + 1] or line[i - 1]
			local d = (V3(nextOne[1] - q[1], 0, nextOne[2] - q[2])).Unit * (if line[i + 1] then 1 else -1)
			local lean = CFrame.Angles((i * 7 % 5 - 2) * 0.012, 0, (i * 11 % 5 - 2) * 0.014)
			local cf = CFrame.lookAt(V3(q[1], y, q[2]), V3(q[1], y, q[2]) + d) * lean
			far(part("WirePole", V3(30, 1, 1), cf * CFrame.new(0, 13, 0) * LAY, WOOD, M.Wood, { Shape = Enum.PartType.Cylinder, CastShadow = true }, things), 1300)
			far(part("WireArm", V3(7, 0.5, 0.5), cf * CFrame.new(0, 26, 0), WOOD, M.Wood, { CanCollide = false, CanQuery = false }, things), 800)
			local ends = { (cf * CFrame.new(-3.1, 26.4, 0)).Position, (cf * CFrame.new(3.1, 26.4, 0)).Position }
			if last then
				for k = 1, 2 do
					local from = last[k]
					for s = 1, 5 do
						local t = s / 5
						local to = last[k]:Lerp(ends[k], t) - up * 3.4 * 4 * t * (1 - t)
						far(part("Wire", V3(0.12, 0.12, (to - from).Magnitude), CFrame.lookAt((from + to) / 2, to), rgb(34, 32, 30), M.SmoothPlastic, { CanCollide = false, CanQuery = false }, things), 520)
						from = to
					end
				end
			end
			last = ends
			poles += 1
		end
	end
end
-- 4. The plan for the corn, for every player's screen. No corn where something solid stands that the plan doesn't know (roundabout at -3160, 1100, turning pad at -3739, 153)
local stands = OverlapParams.new()
stands.FilterType, stands.FilterDescendantsInstances = Enum.RaycastFilterType.Exclude, { terrain, things }
local cut = 0
for j, line in P.blocks do
	local i, out = 0, {}
	for token in line:gmatch("[^,]+") do
		local x0, z0 = P.x0 + i * 8 * P.cell, P.z0 + (j - 1) * 8 * P.cell
		local half = 4 * P.cell
		local solids = {}
		if token ~= "0" then
			local y = plan(x0 + half, z0 + half) or 0
			for _, p in workspace:GetPartBoundsInBox(CFrame.new(x0 + half, y + 5, z0 + half), V3(half * 2 + 12, 40, half * 2 + 12), stands) do
				if p.CanCollide then
					table.insert(solids, p)
				end
			end
		end
		if token ~= "0" and (#solids > 0 or track(x0 + half, z0 + half) < 40) then
			local only = OverlapParams.new()
			only.FilterType, only.FilterDescendantsInstances = Enum.RaycastFilterType.Include, solids
			local digits, any = {}, false
			for a = 0, 7 do
				for d = 0, 1 do
					local v = if token == "1" then 15 else tonumber(token:sub(a * 2 + d + 1, a * 2 + d + 1), 16)
					for b = 0, 3 do
						local x, z = x0 + (d * 4 + b + 0.5) * P.cell, z0 + (a + 0.5) * P.cell
						if bit32.extract(v, b) == 1 and (track(x, z) < 10 or #workspace:GetPartBoundsInBox(CFrame.new(x, (plan(x, z) or 0) + 4, z), V3(12, 14, 12), only) > 0) then
							v -= 2 ^ b
							cut += 1
						end
					end
					any = any or v > 0
					table.insert(digits, ("%x"):format(v))
				end
			end
			token = if not any then "0" else table.concat(digits)
			if token == ("f"):rep(16) then
				token = "1"
			end
		end
		table.insert(out, token)
		i += 1
	end
	P.blocks[j] = table.concat(out, ",")
end
if not terrain:FindFirstChildOfClass("Clouds") then -- FarmMood makes them wider over the fields
	local clouds = Instance.new("Clouds")
	clouds.Cover, clouds.Density, clouds.Parent = 0.5, 0.3, terrain
end
local data = RS:FindFirstChild("FarmData") or Instance.new("Folder")
data.Name = "FarmData"
data:ClearAllChildren()
for name, text in { Ground = texts[1], Blocks = HS:JSONEncode(P) } do
	local v = Instance.new("StringValue")
	v.Name, v.Value, v.Parent = name, text, data
end
data:SetAttribute("X0", BOX[1])
data:SetAttribute("Z0", BOX[2])
data:SetAttribute("X1", BOX[3])
data:SetAttribute("Z1", BOX[4])
data:SetAttribute("LeafPicture", forestKit and forestKit:GetAttribute("PetalPicture") or "")
data.Parent = RS

-- what stood in the fields before?
local inCorn, j = {}, 0
for _, line in P.blocks do
	local i = 0
	for token in line:gmatch("[^,]+") do
		if token == "1" then
			local x, z = P.x0 + (i + 0.5) * 8 * P.cell, P.z0 + (j + 0.5) * 8 * P.cell
			local y = plan(x, z)
			for _, p in workspace:GetPartBoundsInBox(CFrame.new(x, y + 8, z), V3(42, 14, 42), others) do
				if p.CanCollide then
					inCorn[p.Name] = inCorn[p.Name] or { 0, math.floor(p.Position.X), math.floor(p.Position.Z) }
					inCorn[p.Name][1] += 1
				end
			end
		end
		i += 1
	end
	j += 1
end
local function say(t)
	local s = {}
	for k, v in t do
		table.insert(s, k .. " " .. (if type(v) == "table" then ("x%d (%d, %d)"):format(v[1], v[2], v[3]) else "x" .. v))
	end
	table.sort(s)
	return if #s > 0 then table.concat(s, ", ") else "nothing"
end
local msg = ("BuildFarmland: %d rails opened; %d columns of ground shaped, %.1f up, %.1f down, %d wet ones filled; ground off the plan: %.2f on average, %.2f at most (%d points); placed: %s; uneven under a house at most %.1f; %d fence boards, %d poles; on the spots stood: %s; %d spots without corn because something stands there; solid things in the corn: %s; missing: %s"):format(
	opened, shaped, most[1], most[2], wet, sum / math.max(tests, 1), worst, tests, say(count), hung, boards, poles, say(standing), cut, say(inCorn), say(missing))
print(msg)
return msg

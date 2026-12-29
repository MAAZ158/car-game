--!nocheck
-- Lake Sakuya, step 1: the ground. The oval lake becomes a natural one: bays, headlands, uneven banks, a real bed under the water, islets, brooks.
-- Run in EDIT mode in CarGame_MapV2. Reads ServerStorage.MapV2Data.LakeGround1 and LakeGround2 (Data/lake_ground_*.json as text; made by Tools/lake/terrain.py
-- and export.py). Touches only the columns in the data, all inside the lake road and at least 30 from it. A rerun gives the same.
-- The ground before: ServerStorage.Lake_Terrain_before (names = first cell x; attribute corner). WaterBefore: the water settings before.
assert(game.PlaceId == 101347881120570, "BuildLakeGround: wrong place, only CarGame_MapV2 (101347881120570)")
local HS, store, terrain = game:GetService("HttpService"), game:GetService("ServerStorage"), workspace.Terrain
local M, V3 = Enum.Material, Vector3.new
local data = store:WaitForChild("MapV2Data")
local parts = {}
for k = 1, 2 do
	parts[k] = HS:JSONDecode(data:WaitForChild("LakeGround" .. k).Value)
end
local D = parts[1]
local LEVEL, CELL = D.level, 4
-- the letters: 0 grass, 1 rock, 2 sand, 3 wet ground, 4 brook, 5 sand bed, 6 silt bed, 7 rock bed
local GROUND = { [0] = M.LeafyGrass, M.Rock, M.Sand, M.Mud, M.Mud, M.Sand, M.Mud, M.Rock }
local LOW, HIGH = -32, 208 -- the old lake is a block of water without a bed: solid ground goes in from LOW up

local code = {}
for i = 1, #D.letters do
	code[D.letters:byte(i)] = i - 1
end
local tiles, count, lox, loz, hix, hiz = {}, 0, math.huge, math.huge, -math.huge, -math.huge
local grid = {} -- [cell x][cell z] = the column
local function column(cx, cz, h, kind, top)
	-- x, z in the tile, wanted height, height put in (corrected below), material, under water, brook, x, z, water level, kind
	local q = { cx % 32 + 1, cz % 32 + 1, h, h, GROUND[kind % 8], kind >= 8, kind % 8 == 4, cx * CELL + 2, cz * CELL + 2, top or LEVEL, kind }
	local key = V3(cx // 32, 0, cz // 32)
	tiles[key] = tiles[key] or {}
	table.insert(tiles[key], q)
	grid[cx] = grid[cx] or {}
	grid[cx][cz] = q
	count += 1
	lox, loz, hix, hiz = math.min(lox, cx), math.min(loz, cz), math.max(hix, cx), math.max(hiz, cz)
end
local function at(cx, cz)
	return grid[cx] and grid[cx][cz]
end
for _, d in parts do
	for _, row in d.rows do
		local j, i, t = row[1], row[2], row[3]
		for k = 1, #t, 3 do
			local a, b, c = t:byte(k, k + 2)
			local kind = code[c]
			local x, z = d.x0 + (i + (k - 1) / 3) * CELL, d.z0 + j * CELL -- the point lies on a corner of the grid; the column is the cell that holds it
			local cx, cz = math.floor(x / CELL), math.floor(z / CELL)
			local h = (code[a] * 90 + code[b] - 160) / 10
			column(cx, cz, h, kind)
		end
	end
end

if not store:FindFirstChild("Lake_Terrain_before") then
	local keep = Instance.new("Folder")
	for x = lox - 2, hix + 2, 96 do
		local r = terrain:CopyRegion(Region3int16.new(Vector3int16.new(x, LOW // 4, loz - 2), Vector3int16.new(math.min(x + 95, hix + 2), HIGH // 4, hiz + 2)))
		r.Name = tostring(x)
		r.Parent = keep
		task.wait()
	end
	keep.Name = "Lake_Terrain_before"
	keep:SetAttribute("corner", ("x = name, y = %d, z = %d, in cells"):format(LOW // 4, loz - 2))
	keep:SetAttribute("WaterBefore", ("transparency %.2f, reflectance %.2f, wave size %.2f, wave speed %.1f, colour %s"):format(
		terrain.WaterTransparency, terrain.WaterReflectance, terrain.WaterWaveSize, terrain.WaterWaveSpeed, tostring(terrain.WaterColor)))
	keep.Parent = store
end

local ray = RaycastParams.new()
ray.FilterType, ray.FilterDescendantsInstances, ray.IgnoreWater = Enum.RaycastFilterType.Include, { terrain }, true
local rayWater = RaycastParams.new()
rayWater.FilterType, rayWater.FilterDescendantsInstances = Enum.RaycastFilterType.Include, { terrain }
local function look(cx, cz, params)
	return workspace:Raycast(V3(cx * CELL + 2, HIGH - 2, cz * CELL + 2), V3(0, LOW - HIGH, 0), params)
end

-- Corrections, measured in the place (S2a) ------------------------------------------------------------------------------------------
local SIDES = { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } }
local ax, az, bx, bz = lox - 26, loz - 26, hix + 26, hiz + 26
-- distance in studs to the nearest seed, and that seed's value (two sweeps over the grid)
local function spread(seed)
	local dist, val = {}, {}
	for x = ax, bx do
		dist[x], val[x] = {}, {}
		for z = az, bz do
			local v = seed(x, z)
			dist[x][z], val[x][z] = if v then 0 else math.huge, v
		end
	end
	local function sweep(x0, x1, z0, z1, d)
		for x = x0, x1, d do
			for z = z0, z1, d do
				for _, n in { { -d, 0, 4 }, { 0, -d, 4 }, { -d, -d, 5.66 }, { -d, d, 5.66 } } do
					local r = dist[x + n[1]]
					local o = r and r[z + n[2]]
					if o and o + n[3] < dist[x][z] then
						dist[x][z], val[x][z] = o + n[3], val[x + n[1]][z + n[2]]
					end
				end
			end
		end
	end
	sweep(ax, bx, az, bz, 1)
	sweep(bx, ax, bz, az, -1)
	return dist, val
end

-- 1. Specks of the old lake that the data leaves out (single columns with data on all four sides) get the mean of their neighbours
local specks = {}
for x = lox, hix do
	for z = loz, hiz do
		if not at(x, z) then
			local h, kind = 0, nil
			for _, n in SIDES do
				local q = at(x + n[1], z + n[2])
				h, kind = if q and h then h + q[3] / 4 else nil, q and q[11]
			end
			if h then
				table.insert(specks, { x, z, h, if kind == 4 then 3 else kind })
			end
		end
	end
end
for _, c in specks do
	column(c[1], c[2], c[3], c[4])
end

-- 2. By the south-east road the ground outside the data stands up to 55 higher than the data's edge: a rock bank up to it instead of a wall
local toWater = spread(function(x, z)
	local q = at(x, z)
	return q and q[6] or nil
end)
local rim = {}
for x = lox, hix do
	for z = loz, hiz do
		local q = at(x, z)
		for _, n in if q then SIDES else {} do
			if not at(x + n[1], z + n[2]) and not at(x + 2 * n[1], z + 2 * n[2]) then
				local hit = look(x + 2 * n[1], z + 2 * n[2], rayWater)
				if hit and hit.Material ~= Enum.Material.Water and hit.Position.Y - q[3] > 6 then
					rim[V3(x, 0, z)] = hit.Position.Y - 3
				end
			end
		end
	end
end
local toRim, rimHeight = spread(function(x, z)
	return rim[V3(x, 0, z)]
end)
local raised = 0
for x, line in grid do
	for z, q in line do
		local d, e = toRim[x][z], rimHeight[x][z]
		if e and d < 90 and not q[6] then
			q[7] = q[7] and d > 40 -- no brook water on the steep bank
			local slope = math.max(1.3, (e - LEVEL - 1) / math.max(d + toWater[x][z], 1))
			local h = e - slope * d + (math.noise(x / 5, z / 5, 3) * 5 + math.noise(x / 2, z / 2, 7) * 2) * math.min(1, d / 8)
			if h > q[3] + 0.5 and h > LEVEL + 0.6 then
				if h > q[3] + 2 then -- bare rock with some grass on it; a brook can't lie on so steep a bank
					q[5], q[7] = if math.noise(x / 6, z / 6, 11) > 0.28 then M.LeafyGrass else M.Rock, false
				end
				q[3], q[4] = h, h
				raised += 1
			end
		end
	end
end

-- 3. The river isn't in the data: its last 195 studs get a bed. Level with the lake as far as the data has water beside it (91), then the
-- water rises evenly to the river as it was (it stood up to 8 above the lake)
local function up(x, z) -- studs up the river from its mouth
	return (-3098 - x * CELL) * 0.727 + (-2494 - z * CELL) * 0.686
end
local wet = {}
local function isWet(x, z)
	local q = at(x, z)
	if q then
		return q[6]
	end
	local key = V3(x, 0, z)
	if wet[key] == nil then
		local top = look(x, z, rayWater)
		wet[key] = top ~= nil and top.Material == Enum.Material.Water
	end
	return wet[key]
end
local function between(x, z, dx, dz) -- water on both sides within 6 cells: a leftover pillar, not a bank
	local a, b = false, false
	for n = 1, 6 do
		a, b = a or isWet(x + dx * n, z + dz * n), b or isWet(x - dx * n, z - dz * n)
	end
	return a and b
end
local inRiver = {}
for x = -3260 // CELL, -3060 // CELL do
	for z = -2660 // CELL, -2460 // CELL do
		if not at(x, z) and up(x, z) <= 195 and (isWet(x, z) or between(x, z, 1, 0) and between(x, z, 0, 1) and between(x, z, 1, 1) and between(x, z, 1, -1)) then
			table.insert(inRiver, { x, z })
			wet[V3(x, 0, z)] = true
		end
	end
end
local toBank = spread(function(x, z)
	local q = at(x, z)
	return if q then not q[6] or nil else not wet[V3(x, 0, z)] or nil
end)
for _, c in inRiver do
	local s, bank = up(c[1], c[2]), toBank[c[1]][c[2]]
	local top = LEVEL + 0.085 * math.max(0, s - 91)
	local depth = math.min(1 + 0.5 * bank, 6) + math.max(0, s - 150) * 0.8 + math.noise(c[1] / 4, c[2] / 4, 5)
	column(c[1], c[2], top - math.max(depth, 1), if bank < 9 then 15 else 13, top)
end
for _, c in inRiver do -- the banks keep their ground, but the old, higher water inside them goes
	for dx = -2, 2 do
		for dz = -2, 2 do
			local x, z = c[1] + dx, c[2] + dz
			if not at(x, z) then
				column(x, z, 0, 0, at(c[1], c[2])[10])
				at(x, z)[12] = true
			end
		end
	end
end

-- 4. The bed: pale sand only in the shallows, brown ground below it, then the dark mud, with ragged borders (sand next to mud showed as a hard white line)
for x, line in grid do
	for z, q in line do
		if q[6] and (q[5] == M.Sand or q[5] == M.Mud) then
			local depth = q[10] - q[3] + math.noise(x / 7, z / 7, 21) * 3 + math.noise(x / 2.3, z / 2.3, 23) * 1.5
			q[5] = if depth < 2.6 then M.Sand elseif depth < 8 then M.Ground else M.Mud
		end
	end
end
--------------------------------------------------------------------------------------------------------------------------------------
local CHANNELS = { "SolidMaterial", "SolidOccupancy", "LiquidOccupancy" }
local LAYERS = (HIGH - LOW) // CELL
local PASSES = 4
local off, worst, spot = 0, 0, nil
for pass = 1, PASSES do -- the visible surface lies up to 2 away from what a column holds: put in, measure, correct
	for key, list in tiles do
		local corner = V3(key.X * 128, LOW, key.Z * 128)
		local region = Region3.new(corner, corner + V3(128, HIGH - LOW, 128))
		local vox = terrain:ReadVoxelChannels(region, CELL, CHANNELS)
		local mats, solid, liquid = vox.SolidMaterial, vox.SolidOccupancy, vox.LiquidOccupancy
		for _, q in list do
			local ix, iz, h = q[1], q[2], q[4]
			local water = if q[6] then q[10] elseif q[7] then q[3] + 1.2 else -math.huge
			for iy = 1, LAYERS do
				local y0 = LOW + (iy - 1) * CELL
				if q[12] then
					liquid[ix][iy][iz] = math.min(liquid[ix][iy][iz], math.clamp((q[10] - y0) / CELL, 0, 1))
					continue
				end
				local s = math.clamp((h - y0) / CELL, 0, 1)
				solid[ix][iy][iz] = s
				liquid[ix][iy][iz] = if s >= 1 then 0 else math.clamp((water - y0) / CELL, 0, 1)
				-- under the skin of sand, mud or grass: rock where it is rock, else plain ground
				mats[ix][iy][iz] = if s <= 0 then M.Air elseif q[5] == M.Rock or h - y0 < 9 then q[5] else M.Ground
			end
		end
		-- only the channels: what was read also holds a Size entry, which the write refuses
		terrain:WriteVoxelChannels(region, CELL, { SolidMaterial = mats, SolidOccupancy = solid, LiquidOccupancy = liquid })
		task.wait()
	end
	task.wait(0.6) -- raycasts see changed ground only some frames later
	off, worst, spot = 0, 0, nil
	for _, list in tiles do
		for n, q in list do
			local hit = workspace:Raycast(V3(q[8], HIGH - 2, q[9]), V3(0, LOW - HIGH, 0), ray)
			if hit and not q[12] then
				local e = q[3] - hit.Position.Y
				if math.abs(e) > 1 then
					off += 1
				end
				if math.abs(e) > worst then
					worst, spot = math.abs(e), hit.Position
				end
				if pass < PASSES then
					q[4] += math.clamp(e * 0.7, -2, 2)
				end
			end
			if n % 2000 == 0 then
				task.wait()
			end
		end
	end
end

-- Water: clear at the edge, dark over the deep. These settings hold for all water of the map (bay and sea too)
terrain.WaterTransparency = 0.62
terrain.WaterReflectance = 0.55
terrain.WaterWaveSize = 0.09
terrain.WaterWaveSpeed = 6
terrain.WaterColor = Color3.fromRGB(34, 84, 90)

local msg = ("BuildLakeGround: %d columns in %d tiles; more than 1 off: %d, worst %.1f at %s; water level %.1f; specks %d, bank raised %d, river %d"):format(
	count, (function() local n = 0 for _ in tiles do n += 1 end return n end)(), off, worst, tostring(spot), LEVEL, #specks, raised, #inRiver)
print(msg)
return msg

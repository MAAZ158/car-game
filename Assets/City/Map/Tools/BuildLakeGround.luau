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
for _, d in parts do
	for _, row in d.rows do
		local j, i, t = row[1], row[2], row[3]
		for k = 1, #t, 3 do
			local a, b, c = t:byte(k, k + 2)
			local kind = code[c]
			local x, z = d.x0 + (i + (k - 1) / 3) * CELL, d.z0 + j * CELL -- the point lies on a corner of the grid; the column is the cell that holds it
			local cx, cz = math.floor(x / CELL), math.floor(z / CELL)
			local h = (code[a] * 90 + code[b] - 160) / 10
			local key = V3(cx // 32, 0, cz // 32)
			tiles[key] = tiles[key] or {}
			-- x, z in the tile, wanted height, height put in (corrected below), material, under water
			table.insert(tiles[key], { cx % 32 + 1, cz % 32 + 1, h, h, GROUND[kind % 8], kind >= 8, kind % 8 == 4, cx * CELL + 2, cz * CELL + 2 })
			count += 1
			lox, loz, hix, hiz = math.min(lox, cx), math.min(loz, cz), math.max(hix, cx), math.max(hiz, cz)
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
			local water = if q[6] then LEVEL elseif q[7] then q[3] + 1.2 else -math.huge
			for iy = 1, LAYERS do
				local y0 = LOW + (iy - 1) * CELL
				local s = math.clamp((h - y0) / CELL, 0, 1)
				solid[ix][iy][iz] = s
				liquid[ix][iy][iz] = if s >= 1 then 0 else math.clamp((water - y0) / CELL, 0, 1)
				-- under the skin of sand, mud or grass: rock where it is rock, else plain ground
				mats[ix][iy][iz] = if s <= 0 then M.Air elseif q[5] == M.Rock or h - y0 < 9 then q[5] else M.Ground
			end
		end
		terrain:WriteVoxelChannels(region, CELL, vox)
		task.wait()
	end
	task.wait(0.6) -- raycasts see changed ground only some frames later
	off, worst, spot = 0, 0, nil
	for _, list in tiles do
		for n, q in list do
			local hit = workspace:Raycast(V3(q[8], HIGH - 2, q[9]), V3(0, LOW - HIGH, 0), ray)
			if hit then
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

local msg = ("BuildLakeGround: %d columns in %d tiles; more than 1 off: %d, worst %.1f at %s; water level %.1f"):format(
	count, (function() local n = 0 for _ in tiles do n += 1 end return n end)(), off, worst, tostring(spot), LEVEL)
print(msg)
return msg

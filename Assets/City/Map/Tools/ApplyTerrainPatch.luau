--!strict
-- Map v2: apply a terrain patch (Data/terrain_patch_*.json) without a new heightmap import. Run in EDIT mode in CarGame_MapV2, before
-- a partial BuildRoads run (which clears the ground above the roads again).
-- Reads ServerStorage.MapV2Data.Patch1..n (the file split into StringValues). Cells are 4x4 studs, their centres on multiples of 4, so
-- each voxel column lies between four of them: its height is their mean, and a column without all four stays as it is (the patch has a
-- border of unchanged cells). Above the new height: Air; from the old top up to it: the material the column's surface already has.
assert(game.PlaceId == 101347881120570, "ApplyTerrainPatch: wrong place, only CarGame_MapV2 (101347881120570)")

local data = game:GetService("ServerStorage"):WaitForChild("MapV2Data")
local chunks = {}
while data:FindFirstChild("Patch" .. #chunks + 1) do
	table.insert(chunks, (data["Patch" .. #chunks + 1] :: StringValue).Value)
end
local patch = game:GetService("HttpService"):JSONDecode(table.concat(chunks))
local heights: { [string]: number } = {}
for _, c in patch.cells or {} do
	heights[c[1] .. "," .. c[2]] = c[3]
end
-- v4.20: large patches come as rows { z, xStart, hex }: 4 hex digits per cell, height = value / 50 - 40
if patch.rows then
	patch.cells = {} -- the spot checks at the end read the cells
	for _, row in patch.rows do
		local z, x0, hex = row[1], row[2], row[3]
		for i = 1, #hex, 4 do
			local x, y = x0 + i - 1, tonumber(string.sub(hex, i, i + 3), 16) / 50 - 40
			heights[x .. "," .. z] = y
			table.insert(patch.cells, { x, z, y })
		end
	end
end

local SOLID = 0.02
local LIFT = 2 -- Studio draws (and rays hit) a column's surface 2 studs over its filled height
local TILE = 512 -- Roblox reads only so much terrain at once
local tiles = {}
for _, b in patch.boxes do
	for x = math.floor(b[1] / 4) * 4, b[2], TILE do
		for z = math.floor(b[3] / 4) * 4, b[4], TILE do
			table.insert(tiles, { x, math.min(x + TILE - 4, b[2]), z, math.min(z + TILE - 4, b[4]) })
		end
	end
end
local changed, report, crumbs = 0, {}, 0
for _, b in tiles do
	local columns, lo, hi = {}, math.huge, -math.huge
	for x = math.floor(b[1] / 4) * 4, b[2], 4 do
		for z = math.floor(b[3] / 4) * 4, b[4], 4 do
			local n, sum = 0, 0
			for _, k in { x .. "," .. z, x + 4 .. "," .. z, x .. "," .. z + 4, x + 4 .. "," .. z + 4 } do
				if heights[k] then
					n += 1
					sum += heights[k]
				end
			end
			if n == 4 then
				table.insert(columns, { x = x + 2, z = z + 2, y = sum / 4 - LIFT })
				lo, hi = math.min(lo, sum / 4 - LIFT), math.max(hi, sum / 4)
			end
		end
	end
	if #columns == 0 then
		continue
	end
	local x0, z0 = b[1], b[3]
	local y0, y1 = math.floor(lo / 4) * 4 - 24, math.ceil(hi / 4) * 4 + 80
	local region = Region3.new(Vector3.new(x0, y0, z0), Vector3.new(math.ceil(b[2] / 4) * 4 + 4, y1, math.ceil(b[4] / 4) * 4 + 4))
	local mats, occ = workspace.Terrain:ReadVoxels(region, 4)
	local ny = (y1 - y0) / 4
	for _, c in columns do
		local ix, iz = (c.x - x0 + 2) / 4, (c.z - z0 + 2) / 4
		local old, mat = 0, Enum.Material.Ground -- the top voxel with ground in it
		for iy = ny, 1, -1 do
			local m = mats[ix][iy][iz]
			if m ~= Enum.Material.Air and m ~= Enum.Material.Water and occ[ix][iy][iz] > SOLID then
				old, mat = iy, m
				break
			end
		end
		for iy = 1, ny do
			local full = math.clamp((c.y - (y0 + (iy - 1) * 4)) / 4, 0, 1)
			if full <= SOLID then -- M3h: not only 0: a top voxel under 2% full is stored as nearly empty ground and drawn as a cone
				if mats[ix][iy][iz] ~= Enum.Material.Water then -- M3g: also the crumbs under SOLID, or they hang over the lowered ground as cones
					mats[ix][iy][iz], occ[ix][iy][iz] = Enum.Material.Air, 0
				end
			elseif full < 1 or iy >= old then
				mats[ix][iy][iz], occ[ix][iy][iz] = mat, full
			end
		end
		changed += 1
	end
	-- M3h: the crumbs earlier patches left anywhere in this tile
	for ix = 1, #mats do
		for iy = 1, ny do
			for iz = 1, #mats[1][1] do
				local m = mats[ix][iy][iz]
				if occ[ix][iy][iz] <= SOLID and m ~= Enum.Material.Air and m ~= Enum.Material.Water then
					mats[ix][iy][iz], occ[ix][iy][iz] = Enum.Material.Air, 0
					crumbs += 1
				end
			end
		end
	end
	workspace.Terrain:WriteVoxels(region, 4, mats, occ)
	task.wait()
end

-- Check: 5 random cells in every box, not on a step (the side of a cut): those lie within 0.5 of all their neighbours.
task.wait(0.5) -- terrain raycasts see an edit only after a frame
local rp = RaycastParams.new()
rp.FilterType = Enum.RaycastFilterType.Include
rp.FilterDescendantsInstances = { workspace.Terrain }
rp.IgnoreWater = true
local worst = 0
for name, b in patch.boxes do
	local inside = {}
	for _, c in patch.cells do
		if c[1] > b[1] + 8 and c[1] < b[2] - 8 and c[2] > b[3] + 8 and c[2] < b[4] - 8 then
			local calm = true
			for dx = -4, 4, 4 do
				for dz = -4, 4, 4 do
					calm = calm and math.abs((heights[c[1] + dx .. "," .. c[2] + dz] or math.huge) - c[3]) < 0.5
				end
			end
			if calm then
				table.insert(inside, c)
			end
		end
	end
	for _ = 1, 5 do
		local c = inside[math.random(#inside)]
		local hit = workspace:Raycast(Vector3.new(c[1], c[3] + 100, c[2]), Vector3.new(0, -300, 0), rp)
		local off = if hit then hit.Position.Y - c[3] else math.huge
		worst = math.max(worst, math.abs(off))
		table.insert(report, ("%s (%d, %d) %.2f"):format(name, c[1], c[2], off))
	end
end
local msg = ("ApplyTerrainPatch %s: %d cells in the file, %d voxel columns set, %d crumbs removed, worst of the checks %.2f; %s"):format(patch.version, #patch.cells, changed, crumbs, worst, table.concat(report, "; "))
print(msg)
return msg

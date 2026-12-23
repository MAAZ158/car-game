--!nocheck
-- M6a2: raises the sea and the bay to Y 0, the height every plan uses (the terrain import left the surface at -32.5).
-- Run in EDIT mode in CarGame_MapV2, and again after every new terrain import. A second run changes nothing.
-- Only air above the existing water becomes water. No ground is changed. It works out everything first and stops before writing if the water would
-- leave the bay or the sea. Undo: ServerStorage.SeaBackup holds the terrain as it was (see UNDO).
local UNDO = false -- true: puts the old terrain back and does nothing else
assert(game.PlaceId == 101347881120570, "RaiseSea: wrong place, only CarGame_MapV2 (101347881120570)")
local terrain, store = workspace.Terrain, game:GetService("ServerStorage")
local WATER, AIR = Enum.Material.Water, Enum.Material.Air
local LOW, STEP = -64, 128 -- lowest height looked at; cells per block
-- name, x0, x1, z0, z1 (multiples of 4), a point in open water
local AREAS = {
	{ name = "Bay", 3900, 4760, 96, 2760, 4402, 602 },
	{ name = "Sea", -4760, -1000, 4160, 4760, -2998, 4602 },
}

if UNDO then
	local kept = assert(store:FindFirstChild("SeaBackup"), "RaiseSea: no SeaBackup")
	for _, a in AREAS do
		terrain:PasteRegion(assert(kept:FindFirstChild(a.name)), Vector3int16.new(a[1] // 4, LOW // 4, a[3] // 4), true)
	end
	return "RaiseSea: old terrain is back"
end

local function blocks(a, fn)
	for x = a[1], a[2] - 4, STEP * 4 do
		for z = a[3], a[4] - 4, STEP * 4 do
			local x1, z1 = math.min(x + STEP * 4, a[2]), math.min(z + STEP * 4, a[4])
			local region = Region3.new(Vector3.new(x, LOW, z), Vector3.new(x1, 0, z1))
			local mats, occ = terrain:ReadVoxels(region, 4)
			fn(region, mats, occ, (x - a[1]) // 4, (z - a[3]) // 4)
		end
		task.wait()
	end
end

-- 1. Which columns are open at the new surface and belong to the sea?
local plans = {}
for _, a in AREAS do
	local nx, nz = (a[2] - a[1]) // 4, (a[4] - a[3]) // 4
	local open, wet = {}, {} -- [i * nz + k]
	blocks(a, function(_, mats, _, ox, oz)
		local s = mats.Size
		for i = 1, s.X do
			for k = 1, s.Z do
				local top = mats[i][s.Y][k]
				if top == AIR or top == WATER then
					for j = s.Y, 1, -1 do -- a column with nothing in it lies outside the map
						if mats[i][j][k] ~= AIR then
							open[(ox + i - 1) * nz + oz + k - 1] = true
							break
						end
					end
				end
			end
		end
	end)
	local first = ((a[5] - a[1]) // 4) * nz + (a[6] - a[3]) // 4
	assert(open[first], "RaiseSea: no water found in " .. a.name)
	local list, n = { first }, 1
	wet[first] = true
	while n > 0 do
		local c = list[n]
		list[n] = nil
		n -= 1
		local i, k = c // nz, c % nz
		local x, z = a[1] + i * 4 + 2, a[3] + k * 4 + 2
		if (i == 0 or i == nx - 1 or k == 0 or k == nz - 1) and math.abs(x) < 4740 and math.abs(z) < 4740 then
			error(("RaiseSea STOP: %s would run out over the land at (%d, %d). Nothing was changed."):format(a.name, x, z))
		end
		for _, q in { { i - 1, k }, { i + 1, k }, { i, k - 1 }, { i, k + 1 } } do
			local d = q[1] * nz + q[2]
			if q[1] >= 0 and q[1] < nx and q[2] >= 0 and q[2] < nz and open[d] and not wet[d] then
				wet[d] = true
				n += 1
				list[n] = d
			end
		end
	end
	plans[a.name] = { wet = wet, nz = nz }
end

-- 2. Keep the old terrain (first run only)
if not store:FindFirstChild("SeaBackup") then
	local kept = Instance.new("Folder")
	kept.Name = "SeaBackup"
	for _, a in AREAS do
		local r = terrain:CopyRegion(Region3int16.new(Vector3int16.new(a[1] // 4, LOW // 4, a[3] // 4), Vector3int16.new(a[2] // 4 - 1, -1, a[4] // 4 - 1)))
		r.Name = a.name
		r.Parent = kept
	end
	kept.Parent = store
end

-- 3. Fill
local out = {}
for _, a in AREAS do
	local p, columns, cells = plans[a.name], 0, 0
	blocks(a, function(region, mats, occ, ox, oz)
		local s, changed = mats.Size, false
		for i = 1, s.X do
			for k = 1, s.Z do
				if p.wet[(ox + i - 1) * p.nz + oz + k - 1] then
					columns += 1
					for j = s.Y, 1, -1 do
						local m = mats[i][j][k]
						if m == AIR or (m == WATER and occ[i][j][k] < 1) then
							mats[i][j][k], occ[i][j][k] = WATER, 1
							cells += 1
							changed = true
						end
						if m ~= AIR then
							break
						end
					end
				end
			end
		end
		if changed then
			terrain:WriteVoxels(region, 4, mats, occ)
		end
	end)
	table.insert(out, ("%s: %d columns, %d cells filled"):format(a.name, columns, cells))
end
local ray = RaycastParams.new()
ray.FilterType, ray.FilterDescendantsInstances, ray.IgnoreWater = Enum.RaycastFilterType.Include, { terrain }, false
for _, a in AREAS do
	local hit = workspace:Raycast(Vector3.new(a[5], 100, a[6]), Vector3.new(0, -300, 0), ray)
	table.insert(out, ("%s surface at %s"):format(a.name, if hit then ("%.2f"):format(hit.Position.Y) else "nothing"))
end
return "RaiseSea: " .. table.concat(out, "; ")

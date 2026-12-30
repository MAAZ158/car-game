--!nocheck
-- Ground round the drift track: the grey paving left from the old city becomes meadow and forest floor, up to the roads on all sides. Only the material changes,
-- no height. Run in EDIT mode in CarGame_MapV2 after BuildDriftTrack (also after every rerun of it). Safe to run again.
assert(game.PlaceId == 101347881120570, "FixDriftGround: wrong place, only CarGame_MapV2 (101347881120570)")
local M, terrain = Enum.Material, workspace.Terrain
local track = assert(workspace.City:FindFirstChild("DriftTrack"), "FixDriftGround: run BuildDriftTrack first")
local BLOCKS = {
	{ { -930, 402 }, { -935, 282 }, { -945, 172 }, { -958, 79 }, { -973, 13 }, { -1144, -12 }, { -1286, -28 }, { -1397, -36 }, { -1523, -39 }, { -1633, -35 }, { -1744, -26 }, { -1869, -10 }, { -2028, 16 }, { -2110, 25 }, { -2118, 208 }, { -2121, 431 }, { -1893, 407 }, { -1794, 403 }, { -1646, 405 }, { -1370, 418 }, { -1224, 421 }, { -1079, 416 } },
	{ { -977, 1082 }, { -953, 947 }, { -939, 806 }, { -930, 631 }, { -929, 450 }, { -1076, 464 }, { -1224, 469 }, { -1372, 465 }, { -1648, 452 }, { -1793, 450 }, { -1905, 456 }, { -2121, 479 }, { -2112, 1069 }, { -1974, 1122 }, { -1899, 1142 }, { -1839, 1155 }, { -1699, 1170 }, { -1541, 1171 }, { -1505, 1085 }, { -1499, 1059 }, { -1502, 1017 }, { -1526, 903 }, { -1524, 865 }, { -1510, 829 }, { -1467, 850 }, { -1476, 874 }, { -1478, 900 }, { -1452, 1027 }, { -1451, 1064 }, { -1454, 1083 }, { -1487, 1167 }, { -1369, 1156 }, { -1260, 1140 }, { -1119, 1113 } },
} -- the two blocks between drift_loop, nishi_1, central_ave and market_st, cut by drift_lane
local D05 = { -1462, 948, -1308, 1094 } -- dealership: short grass only
local CELL = 4
local near, trunks = {}, {} -- cells close to the tar, and close to a trunk
local function mark(set, x, z, r)
	for cx = math.floor((x - r) / CELL), math.floor((x + r) / CELL) do
		for cz = math.floor((z - r) / CELL), math.floor((z + r) / CELL) do
			set[cx * 100000 + cz] = true
		end
	end
end
for _, p in track.Track:GetChildren() do
	if p:IsA("BasePart") and p.Name ~= "SkidMarks" then
		local r = p.CFrame.RightVector * p.Size.X / 2
		local u, l = p.CFrame.UpVector * p.Size.Y / 2, p.CFrame.LookVector * p.Size.Z / 2
		local ex = math.abs(r.X) + math.abs(u.X) + math.abs(l.X) + 13
		local ez = math.abs(r.Z) + math.abs(u.Z) + math.abs(l.Z) + 13
		for x = p.Position.X - ex, p.Position.X + ex, CELL do
			for z = p.Position.Z - ez, p.Position.Z + ez, CELL do
				near[math.floor(x / CELL) * 100000 + math.floor(z / CELL)] = true
			end
		end
	end
end
for _, m in track.Trees:GetChildren() do
	if m:IsA("Model") then
		local p = m:GetPivot().Position
		mark(trunks, p.X, p.Z, 9)
	end
end
local function inside(poly, x, z)
	local odd, j = false, #poly
	for i = 1, #poly do
		local a, b = poly[i], poly[j]
		if (a[2] > z) ~= (b[2] > z) and x < (b[1] - a[1]) * (z - a[2]) / (b[2] - a[2]) + a[1] then
			odd = not odd
		end
		j = i
	end
	return odd
end
local function here(x, z) -- a little under the edge of the roads too, so that no grey line stays
	for _, poly in BLOCKS do
		if inside(poly, x, z) or inside(poly, x + 6, z) or inside(poly, x - 6, z) or inside(poly, x, z + 6) or inside(poly, x, z - 6) then
			return true
		end
	end
	return false
end
local made = { Grass = 0, LeafyGrass = 0, Ground = 0 }
local X0, Z0, X1, Z1 = -2176, -64, -896, 1216
for x = X0, X1 - 1, 128 do
	for z = Z0, Z1 - 1, 128 do
		local region = Region3.new(Vector3.new(x, -32, z), Vector3.new(x + 128, 96, z + 128))
		local vox = terrain:ReadVoxelChannels(region, CELL, { "SolidMaterial", "SolidOccupancy", "LiquidOccupancy" })
		local mats, changed = vox.SolidMaterial, false
		for ix = 1, 32 do
			for iz = 1, 32 do
				local px, pz = x + ix * CELL - 2, z + iz * CELL - 2
				local new
				for iy = 1, 32 do
					local was = mats[ix][iy][iz]
					if was == M.Pavement or was == M.Asphalt then -- Asphalt: old shoulders and patches along the roads
						if new == nil then
							if not (if was == M.Asphalt then inside(BLOCKS[1], px, pz) or inside(BLOCKS[2], px, pz) else here(px, pz)) then
								break
							end
							local key = math.floor(px / CELL) * 100000 + math.floor(pz / CELL)
							local n = math.noise(px / 37, pz / 37, 4) + 0.5 * math.noise(px / 12, pz / 12, 9)
							local short = was == M.Asphalt or near[key] or px > D05[1] - 12 and px < D05[3] + 12 and pz > D05[2] - 12 and pz < D05[4] + 12
							-- bare earth and short grass under the trees, high grass in patches on the meadow
							new = if trunks[key] and n > -0.15 and not short then M.Ground elseif short or n < 0.05 then M.LeafyGrass else M.Grass
							made[new.Name] += 1
						end
						mats[ix][iy][iz] = new
						changed = true
					end
				end
			end
		end
		if changed then
			terrain:WriteVoxelChannels(region, CELL, { SolidMaterial = mats, SolidOccupancy = vox.SolidOccupancy, LiquidOccupancy = vox.LiquidOccupancy })
		end
		task.wait()
	end
end
local msg = ("FixDriftGround: %d columns of paving are now high grass, %d short grass, %d forest floor"):format(made.Grass, made.LeafyGrass, made.Ground)
print(msg)
return msg

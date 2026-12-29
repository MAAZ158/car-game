--!nocheck
-- Hanamori sakura forest: trees, petals on the ground, trails, rocks, petals in the air. Run in EDIT mode in CarGame_MapV2 after ImportForestKit.
-- Reads ServerStorage.MapV2Data.HanamoriForest (Data/hanamori_forest.json as text, grown by Tools/sakura/forest.py: old trees first, young ones into the light).
-- A rerun replaces City.HanamoriForest. It paints the top of the ground, never changes its height; the ground before is kept in ServerStorage.
assert(game.PlaceId == 101347881120570, "BuildForest: wrong place, only CarGame_MapV2 (101347881120570)")
local CS, HS, store = game:GetService("CollectionService"), game:GetService("HttpService"), game:GetService("ServerStorage")
local M, V3, terrain = Enum.Material, Vector3.new, workspace.Terrain
local D = HS:JSONDecode(store:WaitForChild("MapV2Data"):WaitForChild("HanamoriForest").Value)
local kit = assert(store:FindFirstChild("ForestKit"), "BuildForest: run ImportForestKit first")
local city = workspace.City
local PETALS = M.Salt -- not used anywhere else on the map; its colour below is the colour of fallen petals
local old = city:FindFirstChild("HanamoriForest")
if old then
	old:Destroy()
end
local root = Instance.new("Folder")
root.Name = "HanamoriForest"

-- The ground before, once
local lo, hi = V3(-160, -16, 3968), V3(4752, 48, 4752)
if not store:FindFirstChild("HanamoriForest_Terrain_before") then
	local keep = Instance.new("Folder")
	for x = lo.X, hi.X - 1, 512 do
		local r = terrain:CopyRegion(Region3int16.new(Vector3int16.new(x / 4, lo.Y / 4, lo.Z / 4), Vector3int16.new(math.min(x + 512, hi.X) / 4, hi.Y / 4, hi.Z / 4)))
		r.Name = tostring(x / 4)
		r.Parent = keep
	end
	keep.Name = "HanamoriForest_Terrain_before"
	keep:SetAttribute("corner", ("x = name, y = %d, z = %d, in cells"):format(lo.Y / 4, lo.Z / 4))
	keep.Parent = store
end

local ray = RaycastParams.new()
ray.FilterType, ray.FilterDescendantsInstances = Enum.RaycastFilterType.Include, { terrain }
local function land(x, z)
	local hit = workspace:Raycast(V3(x, 90, z), V3(0, -160, 0), ray)
	return hit and hit.Material ~= M.Water and hit.Position.Y or nil, hit and hit.Normal
end
local others = OverlapParams.new()
others.FilterType, others.FilterDescendantsInstances = Enum.RaycastFilterType.Exclude, { terrain, root }
local function free(x, y, z, r) -- no road, rail, house or sign at the trunk
	return #workspace:GetPartBoundsInBox(CFrame.new(x, y + 5, z), V3(r, 12, r), others) == 0
end

-- 1. Trees { x, z, kind, size, turn, lean, lean towards, tint, near a road, first rows }
local KIND = { "Sakura_Tree_B_V1", "Sakura_Tree_B_V2", "Sakura_Tree_B_V3", "Cedar_Tree_V2", "Zelkova_Tree_V1", "Pine_Tree_V1" }
local count, skipped, missing, taken = 0, 0, {}, {}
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
for i, t in D.trees do
	local x, z, kind, size = t[1], t[2], t[3], t[4]
	local y = land(x, z)
	local name = KIND[kind] .. (if t[9] == 1 and kind <= 3 then "" else "_LOD") .. (if kind <= 3 then "_T" .. t[8] else "")
	local src = kit:FindFirstChild(name)
	if not src then
		missing[name] = (missing[name] or 0) + 1
	elseif not y or not free(x, y, z, 5 * size) then
		skipped += 1
		taken[#taken + 1] = ("(%d, %d)"):format(x, z)
	else
		local m = src:Clone()
		m:ScaleTo(src:GetScale() * size)
		local lean, to = math.rad(t[6]), math.rad(t[7])
		local axis = V3(math.sin(to), 0, -math.cos(to)) -- leans towards (cos to, sin to)
		m:PivotTo(CFrame.new(x, y - 0.5 * size - 2 * math.sin(lean), z) * CFrame.fromAxisAngle(axis, lean) * CFrame.Angles(0, math.rad(t[5]), 0))
		local far = if t[10] == 1 then 1000 elseif t[4] < 0.55 then 350 else 600 -- the inner wood is hidden behind the first rows
		for _, p in m:GetChildren() do
			if p:IsA("BasePart") then
				p:SetAttribute("FarAt", if p.Name == "Trunk" or p.Name == "Branches" then far * 0.8 else far)
				CS:AddTag(p, "FarHide")
				p.CastShadow = p.Name ~= "Branches" and t[10] == 1
				if p.Name == "Trunk" then
					p.CanCollide = size > 0.5 -- a car drives over a sapling
				end
			end
		end
		m.Parent = folder(x, z)
		count += 1
	end
	if i % 60 == 0 then
		task.wait()
	end
end
root.Parent = city

-- 2. Ground: petals (runs of cells of 8), trails. Only the material of the top cells, height and shape stay
terrain:SetMaterialColor(PETALS, Color3.fromRGB(206, 160, 172))
local X0, Z0, G = D.grid[1], D.grid[2], D.grid[3]
local paint = {} -- "x z" of a cell of 4 (its middle) -> material
local rng = Random.new(7)
for j, runs in D.petals do
	for k = 1, #runs, 2 do
		for i = runs[k], runs[k + 1] do
			for _, o in { { 0, 0 }, { 4, 0 }, { 0, 4 }, { 4, 4 } } do
				local rim = i == runs[k] or i == runs[k + 1]
				if rng:NextNumber() < (if rim then 0.45 else 0.86) then -- frayed, with grass showing through
					paint[V3(math.floor((X0 + i * G + o[1]) / 4) * 4 + 2, 0, math.floor((Z0 + (j - 1) * G + o[2]) / 4) * 4 + 2)] = PETALS
				end
			end
		end
	end
end
for _, trail in D.trails do
	for i = 2, #trail do
		local a, b = trail[i - 1], trail[i]
		for t = 0, 1, 0.34 do
			local x, z = a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t
			local wide = 2.6 + 1.6 * math.noise(x / 40, z / 40, 3)
			for dx = -4, 4, 4 do
				for dz = -4, 4, 4 do
					local c = V3(math.floor((x + dx) / 4) * 4 + 2, 0, math.floor((z + dz) / 4) * 4 + 2)
					if (c - V3(x, 0, z)).Magnitude < wide then
						paint[c] = M.Ground
					end
				end
			end
		end
	end
end
local tiles, painted = {}, 0
for c, m in paint do
	local t = V3(math.floor(c.X / 256), 0, math.floor(c.Z / 256))
	tiles[t] = tiles[t] or {}
	table.insert(tiles[t], { c, m })
end
local GRASS = { [M.Grass] = true, [M.LeafyGrass] = true, [PETALS] = true, [M.Ground] = true, [M.Mud] = true }
for t, list in tiles do
	local region = Region3.new(V3(t.X * 256, -16, t.Z * 256), V3(t.X * 256 + 256, 48, t.Z * 256 + 256))
	local mats, occ = terrain:ReadVoxels(region, 4)
	for _, q in list do
		local ix, iz = (q[1].X - 2 - t.X * 256) / 4 + 1, (q[1].Z - 2 - t.Z * 256) / 4 + 1
		local depth = 0
		for iy = 16, 1, -1 do
			if occ[ix][iy][iz] > 0 and mats[ix][iy][iz] ~= M.Air then
				if not GRASS[mats[ix][iy][iz]] then
					break -- sand, pavement and water stay
				end
				mats[ix][iy][iz] = q[2]
				depth += 1
				if depth == 2 then
					painted += 1
					break
				end
			end
		end
	end
	terrain:WriteVoxels(region, 4, mats, occ)
	task.wait()
end

-- 3. Rocks half in the ground, benches in two clearings
local rocks = Instance.new("Folder")
rocks.Name, rocks.Parent = "Rocks", root
for _, q in D.rocks do
	local y = land(q[1], q[2])
	if y and free(q[1], y, q[2], q[3]) then
		local k = rng:NextNumber(88, 124)
		local p = Instance.new("Part")
		p.Name, p.Anchored, p.CanTouch = "Rock", true, false
		p.Size, p.Color, p.Material = V3(q[3], q[3] * 0.6, q[3] * 0.8), Color3.fromRGB(k, k - 2, k - 8), M.Slate
		p.CFrame = CFrame.new(q[1], y + q[3] * 0.08, q[2]) * CFrame.Angles(rng:NextNumber(-0.35, 0.35), rng:NextNumber(0, 6), rng:NextNumber(-0.35, 0.35))
		p:SetAttribute("FarAt", 400)
		CS:AddTag(p, "FarHide")
		p.Parent = rocks
	end
end
local cityKit = store:FindFirstChild("CityKit")
local seat = cityKit and cityKit:FindFirstChild("Street_Bench_Wood")
for _, b in D.bench do
	local y = land(b[1], b[2])
	if seat and y then
		local m = seat:Clone()
		m:PivotTo(CFrame.new(b[1], y, b[2]) * CFrame.Angles(0, math.rad(b[3]), 0))
		m.Parent = rocks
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
		p.Size, p.CFrame = V3(f[3], 2, f[3]), CFrame.new(f[1], y + 17, f[2])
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
local msg = ("BuildForest: %d of %d trees, %d left out (something stands there: %s); %d cells painted, %d petal sources; missing: %s"):format(
	count, #D.trees, skipped, table.concat(taken, " ", 1, math.min(#taken, 25)), painted, #air:GetChildren(), if #miss > 0 then table.concat(miss, ", ") else "none")
print(msg)
return msg

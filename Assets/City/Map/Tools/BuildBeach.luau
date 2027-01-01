--!nocheck
-- Yuhi Beach, part 1: the coast. Two sandy bays between three rocky headlands, sea bed, cliffs, stacks, black pines, torii in the sea, a firm way along the wet sand.
-- Run in EDIT mode in CarGame_MapV2 after ImportCoastKit. Reads ServerStorage.MapV2Data.Beach1 to Beach4 (Data/beach_1.json to _4 as text). A rerun replaces City.Beach.
-- Before: ServerStorage.Beach_Terrain_before; a rerun starts from it. Moved originals: ServerStorage.Beach_Removed (moved, not deleted).
assert(game.PlaceId == 101347881120570, "BuildBeach: wrong place, only CarGame_MapV2 (101347881120570)")
local CS, HS, store, RS = game:GetService("CollectionService"), game:GetService("HttpService"), game:GetService("ServerStorage"), game:GetService("ReplicatedStorage")
local M, V3, terrain, city, rgb = Enum.Material, Vector3.new, workspace.Terrain, workspace.City, Color3.fromRGB
local up = Vector3.yAxis
local D = {}
for k = 1, 4 do
	D[k] = HS:JSONDecode(assert(store.MapV2Data:FindFirstChild("Beach" .. k), "BuildBeach: MapV2Data.Beach" .. k .. " is missing").Value)
end
local kit, tree = assert(store:FindFirstChild("CoastKit"), "BuildBeach: run ImportCoastKit first"), RS.TreeKit
assert(RS:FindFirstChild("BeachKit") and tree:FindFirstChild("Coast_Pine_V1_Far_A"), "BuildBeach: run ImportCoastKit first")
local X0, Z0, NX, NZ, STEP = D[1].x0, D[1].z0, #D[1].rows[1] // 2, #D[1].rows + #D[2].rows, D[1].step -- centres of the columns
local CODE = {}
for i = 0, 63 do
	CODE[("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"):byte(i + 1)] = i
end
local H, KIND = {}, D[3].rows
for _, d in { D[1], D[2] } do
	for _, row in d.rows do
		local t = table.create(NX, 0)
		for i = 1, NX do
			t[i] = d.low + d.unit * (CODE[row:byte(2 * i - 1)] * 64 + CODE[row:byte(2 * i)])
		end
		table.insert(H, t)
	end
end
local function plan(x, z)
	local i, j = math.clamp(math.round((x - X0) / STEP) + 1, 1, NX), math.clamp(math.round((z - Z0) / STEP) + 1, 1, NZ)
	return H[j][i], KIND[j]:sub(i, i)
end
if city:FindFirstChild("Beach") then
	city.Beach:Destroy()
end
local removed = store:FindFirstChild("Beach_Removed") or Instance.new("Folder")
removed.Name, removed.Parent = "Beach_Removed", store
for _, p in removed:GetChildren() do
	local home = p:FindFirstChild("Home")
	if home then
		p.Parent = home.Value
		home:Destroy()
	end
end
local root = Instance.new("Folder")
root.Name, root.Parent = "Beach", city
local function sub(name, class)
	local f = Instance.new(class or "Folder")
	f.Name, f.Parent = name, root
	return f
end
local function part(name, size, cf, color, mat, parent)
	local p = Instance.new("Part")
	p.Name, p.Anchored, p.CanTouch, p.CastShadow, p.Size, p.CFrame, p.Color, p.Material = name, true, false, false, size, cf, color, mat
	p.TopSurface, p.BottomSurface, p.Parent = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth, parent
	return p
end

-- 1. Ground and sea
local LOW, TOP = -48, 112
local lo, hi = V3(X0 - 2, LOW, Z0 - 2), V3(X0 - 2 + NX * 4, TOP, Z0 - 2 + NZ * 4)
local before = store:FindFirstChild("Beach_Terrain_before")
if before then
	for _, q in before:GetChildren() do
		local c = q.Name:split(" ")
		terrain:PasteRegion(q, Vector3int16.new(tonumber(c[1]), tonumber(c[2]), tonumber(c[3])), true)
	end
else
	before = Instance.new("Folder")
	for x = lo.X, hi.X - 1, 256 do
		for z = lo.Z, hi.Z - 1, 256 do
			local x1, z1 = math.min(x + 256, hi.X), math.min(z + 256, hi.Z)
			local r = terrain:CopyRegion(Region3int16.new(Vector3int16.new(x / 4, LOW / 4, z / 4), Vector3int16.new(x1 / 4 - 1, TOP / 4 - 1, z1 / 4 - 1)))
			r.Name = ("%d %d %d"):format(x / 4, LOW / 4, z / 4)
			r.Parent = before
		end
		task.wait()
	end
	before.Name, before.Parent = "Beach_Terrain_before", store
end
task.wait(0.8)
local FACE = { s = M.Sand, w = M.Sand, b = M.Sand, g = M.Grass, r = M.Rock, f = M.Slate, m = M.LeafyGrass }
local shaped, wet = 0, 0
for x0 = lo.X, hi.X - 1, 256 do
	for z0 = lo.Z, hi.Z - 1, 256 do
		local nx, nz = (math.min(x0 + 256, hi.X) - x0) // 4, (math.min(z0 + 256, hi.Z) - z0) // 4
		local region = Region3.new(V3(x0, LOW, z0), V3(x0 + nx * 4, TOP, z0 + nz * 4))
		local vox = terrain:ReadVoxelChannels(region, 4, { "SolidMaterial", "SolidOccupancy", "LiquidOccupancy" })
		local mats, occ, liquid = vox.SolidMaterial, vox.SolidOccupancy, vox.LiquidOccupancy
		for ix = 1, nx do
			for iz = 1, nz do
				local i, j = (x0 - lo.X) // 4 + ix, (z0 - lo.Z) // 4 + iz
				local kind = KIND[j]:sub(i, i)
				if kind == "." then
					continue
				end
				local fill = H[j][i] - 2 -- the surface lies 2 above the filled height
				local face = FACE[kind]
				if kind == "r" and math.noise(i / 9, j / 9, 4) > 0.25 then
					face = M.Slate
				elseif kind == "g" and math.noise(i / 6, j / 6, 7) > 0.3 then
					face = M.LeafyGrass
				end
				for iy = 1, (TOP - LOW) // 4 do
					local y0 = LOW + (iy - 1) * 4
					local o = math.clamp((fill - y0) / 4, 0, 1)
					occ[ix][iy][iz] = o
					local m = mats[ix][iy][iz]
					mats[ix][iy][iz] = if o == 0 then M.Air elseif fill - y0 < 12 or m == M.Air or m == M.Water then face else m
					local w = if y0 < 0 and H[j][i] < 0.8 and o < 1 then 1 else 0 -- sea level 0, as RaiseSea
					liquid[ix][iy][iz] = w
					wet += w
				end
				shaped += 1
			end
		end
		terrain:WriteVoxelChannels(region, 4, { SolidMaterial = mats, SolidOccupancy = occ, LiquidOccupancy = liquid })
	end
	task.wait()
end
-- the sea goes on beyond the edge of the map: real water for 512, then a dark sheet to the horizon that is always loaded
terrain:FillBlock(CFrame.new((lo.X - 960) / 2, -16, hi.Z + 256), V3(-960 - lo.X, 32, 512), M.Water)
local far = sub("FarSea", "Model")
far.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
for x = -5, 3 do
	for z = 0, 3 do
		part("FarSea", V3(2048, 2, 2048), CFrame.new(x * 2048, -1.7, hi.Z + 500 + 1024 + z * 2048), rgb(22, 74, 92), M.SmoothPlastic, far)
	end
end
part("FarSea", V3(2048, 2, 2048), CFrame.new(lo.X - 1024, -1.7, hi.Z + 500 - 1024), rgb(22, 74, 92), M.SmoothPlastic, far)
for _, p in far:GetChildren() do
	p.CanCollide, p.CanQuery, p.Reflectance = false, false, 0.06
end
-- hazy islands on the horizon: depth, and something that moves slower than the coast while you drive
for _, q in { { -7400, 6900, 15, 30 }, { -6500, 8300, 19, 200 }, { -3050, 9800, 16, 75 }, { -2300, 9900, 11, 320 }, { 900, 9300, 14, 150 } } do
	local m = kit.Coast_Stack_V2:Clone()
	m.Name = "FarIsland"
	m:ScaleTo(m:GetScale() * q[3])
	m:PivotTo(CFrame.new(q[1], -60, q[2]) * CFrame.Angles(0, math.rad(q[4]), 0))
	for _, p in m:GetChildren() do
		p.CanCollide, p.CanQuery, p.CastShadow = false, false, false
	end
	m.Parent = far
end
task.wait(0.8)
local dry = RaycastParams.new()
dry.FilterType, dry.FilterDescendantsInstances, dry.IgnoreWater = Enum.RaycastFilterType.Include, { terrain }, true
local function bed(x, z)
	local hit = workspace:Raycast(V3(x, 200, z), V3(0, -260, 0), dry)
	return hit and hit.Position.Y, hit and hit.Normal
end
local sum, worst, tests, at = 0, 0, 0, ""
for j = 4, NZ - 4, 7 do
	for i = 4, NX - 4, 7 do
		local k = KIND[j]:sub(i, i)
		if k == "s" or k == "w" or k == "b" then
			local x, z = X0 + (i - 1) * 4, Z0 + (j - 1) * 4
			local y = bed(x, z)
			local d = if y then math.abs(y - H[j][i]) else 99
			sum, tests = sum + d, tests + 1
			if d > worst then
				worst, at = d, ("%d, %d"):format(x, z)
			end
		end
	end
end

-- 2. What stood here before: small things on the new ground are moved away, everything else is only counted
local others = OverlapParams.new()
others.FilterType, others.FilterDescendantsInstances = Enum.RaycastFilterType.Exclude, { terrain, root }
local stood, moved, done = {}, 0, {}
for x = lo.X + 32, hi.X - 32, 64 do
	for z = lo.Z + 32, hi.Z - 32, 64 do
		local _, kind = plan(x, z)
		for _, p in if kind == "." then {} else workspace:GetPartBoundsInBox(CFrame.new(x, 20, z), V3(64, 120, 64), others) do
			local y, k = plan(p.Position.X, p.Position.Z)
			if done[p] or k == "." or not p:IsDescendantOf(city) then
				continue
			end
			done[p] = true
			local top = p
			while top.Parent ~= city and not top.Parent:IsA("Folder") do
				top = top.Parent
			end
			if (top.Name:find("Tree") or top.Name:find("Bush") or top.Name:find("Rock") or top.Name:find("Palm") or top.Name:find("Umbrella") or top.Name:find("Lifeguard")) and not top:FindFirstChild("Home") and top.Parent ~= removed then
				local home = Instance.new("ObjectValue")
				home.Name, home.Value, home.Parent = "Home", top.Parent, top
				top.Parent = removed
				moved += 1
			elseif top.Parent ~= removed then
				stood[p.Name] = stood[p.Name] or { 0, math.round(p.Position.X), math.round(p.Position.Z) }
				stood[p.Name][1] += 1
			end
		end
	end
end

-- 3. Rocks, torii, driftwood, grass
local things, count, missing = sub("Things"), {}, {}
local LIMIT = { Coast_Boulder_V1 = 900, Coast_Boulder_V2 = 600, Coast_Slab_V1 = 1200, Driftwood_V1 = 420, Driftwood_V2 = 420, Beach_Grass = 230 }
for name, list in D[4].items do
	local pine, src = name:find("Coast_Pine") == 1, if name == "Torii" then kit:FindFirstChild("Coast_Torii") else kit:FindFirstChild(name)
	if pine then
		continue
	elseif not src then
		missing[name] = #list
		continue
	end
	for n, q in list do
		local x, y, z, turn, size = table.unpack(q)
		local m = src:Clone()
		m:ScaleTo(src:GetScale() * size)
		local cf = CFrame.new(x, y, z)
		if name == "Beach_Grass" or name:find("Driftwood") then
			local b, normal = bed(x, z)
			if b then
				cf = CFrame.new(x, b - 0.25, z)
				if name ~= "Beach_Grass" then
					local right = normal:Cross(V3(0, 0, 1)).Unit
					cf = CFrame.fromMatrix(V3(x, b - 0.35, z), right, normal)
				end
			end
		end
		m:PivotTo(cf * CFrame.Angles(0, math.rad(turn), 0))
		for _, p in m:GetChildren() do
			if LIMIT[name] then
				p:SetAttribute("FarAt", math.round(LIMIT[name] * math.clamp(size, 0.8, 1.3) / 100) * 100)
				CS:AddTag(p, "FarHide")
			end
			if LIMIT[name] and LIMIT[name] < 500 then
				p.CastShadow = false
			end
		end
		if name == "Beach_Grass" and n % 2 == 0 then
			m:SetAttribute("Rest", m:GetPivot())
			CS:AddTag(m, "WindReed") -- LakeLife moves it in the wind
		end
		m.Parent = things
		if n % 200 == 0 then
			task.wait()
		end
	end
	count[name] = #list
end

-- 4. Black pines: in the place only a sheet for the distance and an invisible trunk; MountainTrees makes the tree on the player's screen
local cards, trunks = sub("FarTrees", "Model"), sub("Trunks")
cards.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
local pines, blocked = 0, 0
for name, list in D[4].items do
	if name:find("Coast_Pine") ~= 1 then
		continue
	end
	for n, q in list do
		local x, _, z, turn, size = table.unpack(q)
		local y = bed(x, z)
		if not y or y < 3 or #workspace:GetPartBoundsInBox(CFrame.new(x, y + 9, z), V3(9, 14, 9), others) > 0 then
			blocked += 1
			continue
		end
		local src = tree[name .. "_Far_" .. (if n % 2 == 0 then "A" else "B")]
		local cf = CFrame.new(x, y - 0.5, z) * CFrame.Angles(0, math.rad(turn), 0)
		local p0 = src:FindFirstChildWhichIsA("BasePart")
		local rel = src:GetPivot():ToObjectSpace(p0.CFrame)
		local p = p0:Clone()
		p.Name, p.Size = "FarTree", p0.Size * size
		p.CFrame = cf * (CFrame.new(rel.Position * size) * rel.Rotation)
		p:SetAttribute("Foot", cf.Position)
		p:SetAttribute("NearAt", 300)
		p:SetAttribute("FarAt", 3200)
		p:SetAttribute("First", true)
		CS:AddTag(p, "FarHide")
		p.Parent = cards
		local t = part("TreeTrunk", V3(11 * size, 2.6 * size, 2.6 * size), CFrame.new(x, y + 5 * size, z) * CFrame.Angles(0, 0, math.pi / 2), rgb(90, 74, 62), M.Wood, trunks)
		t.Shape, t.Transparency = Enum.PartType.Cylinder, 1
		pines += 1
	end
end

-- 5. The firm way along the water: smooth, a little darker than the dry sand. Cars can leave it everywhere.
-- Concrete, not Sand: the cars' tyre script (A-Chassis, Tires.Simulated) brakes them to about 20 studs/s on Sand, Sandstone and Limestone.
local way, W, high = sub("SandWay"), D[4].way, 0
for i = 2, #W do
	local a, b = W[i - 1], W[i]
	local ya, yb = bed(a[1], a[2]), bed(b[1], b[2])
	if ya and yb then
		high = math.max(high, math.abs(ya - a[3]))
		local from, to = V3(a[1], a[3] + 0.06, a[2]), V3(b[1], b[3] + 0.06, b[2])
		local p = part("FirmSand", V3(36, 1, (to - from).Magnitude + 1.6), CFrame.lookAt((from + to) / 2, to) * CFrame.new(0, -0.5, 0), rgb(190, 183, 148), M.Concrete, way)
		p.Reflectance = 0
		CS:AddTag(p, "MapV2Road")
	end
end

-- 6. What the players' screens need (BeachLife, BeachMood)
local data = RS:FindFirstChild("BeachData") or Instance.new("Folder")
data.Name = "BeachData"
data:ClearAllChildren()
local v = Instance.new("StringValue")
v.Name, v.Value, v.Parent = "Shore", HS:JSONEncode({ shore = D[4].shore, spray = D[4].spray }), data
for k, n in { X0 = -4744, Z0 = 4040, X1 = -1000, Z1 = 4752 } do
	data:SetAttribute(k, n)
end
data.Parent = RS
local function say(t)
	local s = {}
	for k, q in t do
		table.insert(s, k .. " " .. (if type(q) == "table" then ("x%d (%d, %d)"):format(q[1], q[2], q[3]) else "x" .. q))
	end
	table.sort(s)
	return if #s > 0 then table.concat(s, ", ") else "nothing"
end
local msg = ("BuildBeach: %d columns of ground, %d cells of water; sand off the plan %.2f on average, %.2f at most at %s (%d points); placed %s; %d pines, %d left out; way %d pieces, ground there off by %.2f at most; %d small old things moved; still standing on the new ground: %s; missing: %s"):format(
	shaped, wet, sum / math.max(tests, 1), worst, at, tests, say(count), pines, blocked, #way:GetChildren(), high, moved, say(stood), say(missing))
print(msg)
return msg

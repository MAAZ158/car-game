--!nocheck
-- M3e: Kirigaoka's park trees. Run in EDIT mode in CarGame_MapV2 after BuildKirigaoka (M3g: it makes the grass and temple ground, as parts).
-- At most MAX_TREES simple trees inside the park polygons of markers.kirigaoka (anchored, only the trunk collides), at least ROAD_GAP from
-- every road's edge. A rerun replaces the trees.
assert(game.PlaceId == 101347881120570, "BuildKirigaokaPark: wrong place, only CarGame_MapV2 (101347881120570)")
local MAX_TREES, ROAD_GAP, SPACING = 150, 8, 34
local CROWN = 6.5 -- crown radius: kept off the road too
local H = game:GetService("HttpService")
local data = game.ServerStorage.MapV2Data
local function read(name: string)
	local t = {}
	while data:FindFirstChild(name .. #t + 1) do
		table.insert(t, data[name .. #t + 1].Value)
	end
	return H:JSONDecode(table.concat(t))
end
local K, roads = read("Markers").kirigaoka, {}
for _, r in read("Part").roads do
	if r.id:match("^kg") or r.id:match("^kirigaoka") then
		table.insert(roads, r)
	end
end
local rp = RaycastParams.new()
rp.FilterType = Enum.RaycastFilterType.Include
rp.FilterDescendantsInstances = { workspace.City.Kirigaoka } -- the ground tiles
rp.IgnoreWater = true

local function inside(poly, x: number, z: number): boolean
	local yes, j = false, #poly
	for i = 1, #poly do
		local a, b = poly[i], poly[j]
		if (a[3] > z) ~= (b[3] > z) and x < (b[1] - a[1]) * (z - a[3]) / (b[3] - a[3]) + a[1] then
			yes = not yes
		end
		j = i
	end
	return yes
end
local function box(poly): (number, number, number, number)
	local x0, x1, z0, z1 = math.huge, -math.huge, math.huge, -math.huge
	for _, p in poly do
		x0, x1, z0, z1 = math.min(x0, p[1]), math.max(x1, p[1]), math.min(z0, p[3]), math.max(z1, p[3])
	end
	return x0, x1, z0, z1
end
local function roadGap(x: number, z: number): number -- to the nearest road's edge
	local g = math.huge
	for _, r in roads do
		local P = r.points
		for i = 2, #P do
			local a, b = P[i - 1], P[i]
			if math.abs(a[1] - x) < 100 and math.abs(a[3] - z) < 100 then
				local dx, dz = b[1] - a[1], b[3] - a[3]
				local t = math.clamp(((x - a[1]) * dx + (z - a[3]) * dz) / math.max(dx * dx + dz * dz, 0.01), 0, 1)
				g = math.min(g, math.sqrt((a[1] + dx * t - x) ^ 2 + (a[3] + dz * t - z) ^ 2) - r.width / 2)
			end
		end
	end
	return g
end

local old = workspace.City:FindFirstChild("Park")
if old then
	old:Destroy()
end
local folder = Instance.new("Folder")
folder.Name = "Park"
folder.Parent = workspace.City
local function part(shape: Enum.PartType, name: string, size: Vector3, cf: CFrame, color: Color3, mat: Enum.Material, solid: boolean)
	local p = Instance.new("Part")
	p.Shape, p.Name, p.Anchored, p.Size, p.CFrame, p.Color, p.Material = shape, name, true, size, cf, color, mat
	p.CanCollide, p.CanTouch, p.CanQuery = solid, false, solid
	p.Parent = folder
end
local rng = Random.new(20)
local spots = {}
for _, poly in K.park.polygons do
	local x0, x1, z0, z1 = box(poly)
	for x = x0, x1, SPACING do
		for z = z0, z1, SPACING do
			local px, pz = x + rng:NextNumber(-11, 11), z + rng:NextNumber(-11, 11)
			if inside(poly, px, pz) and roadGap(px, pz) >= ROAD_GAP + CROWN then
				table.insert(spots, { px, pz })
			end
		end
	end
end
rng:Shuffle(spots)
local trees, nearest = 0, math.huge
for i = 1, math.min(#spots, MAX_TREES) do
	local x, z = spots[i][1], spots[i][2]
	local hit = workspace:Raycast(Vector3.new(x, 500, z), Vector3.new(0, -600, 0), rp)
	if hit then
		local s = rng:NextNumber(0.8, 1.2)
		local pink = rng:NextNumber() < 0.6 -- Sakura Park
		part(Enum.PartType.Cylinder, "Trunk", Vector3.new(11 * s, 1.4 * s, 1.4 * s), CFrame.new(hit.Position + Vector3.new(0, 4.5 * s, 0)) * CFrame.Angles(0, 0, math.pi / 2),
			Color3.fromRGB(92, 68, 52), Enum.Material.Wood, true)
		part(Enum.PartType.Ball, "Crown", Vector3.one * 2 * CROWN * s * 0.83, CFrame.new(hit.Position + Vector3.new(0, 13 * s, 0)),
			if pink then Color3.fromRGB(240, 176, 200) else Color3.fromRGB(86, 128, 70), Enum.Material.Grass, false)
		trees += 1
		nearest = math.min(nearest, roadGap(x, z))
	end
end
return ("Kirigaoka park: %d trees (%d spots), nearest trunk %.1f from a road's edge"):format(trees, #spots, nearest)

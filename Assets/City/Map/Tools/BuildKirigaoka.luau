--!nocheck
-- M3g: Kirigaoka as one even hillside. Run in EDIT mode in CarGame_MapV2. Reads ServerStorage.MapV2Data.Kirigaoka1..n (Data/kirigaoka.json).
-- The whole district lies in one plane, so nothing has to be cut or patched: every street is flat slabs in that plane with a round disc at
-- each bend, streets simply overlap at junctions, and the ground between them is flat tiles GROUND_DROP lower. Each older road joins over
-- a ribbon: thin triangles whose surface turns smoothly from the plane into the road's own slope.
-- BuildRoads leaves every road with builder = "kirigaoka" to this script.
-- STEP 1: only clears what earlier versions built here (run it before the terrain patch and BuildRoads).
-- STEP 2: clears and builds, then opens the older roads' guard rails where a street or ribbon passes.
local STEP = 1
assert(game.PlaceId == 101347881120570, "BuildKirigaoka: wrong place, only CarGame_MapV2 (101347881120570)")
local CS, H = game:GetService("CollectionService"), game:GetService("HttpService")
local TAG = "MapV2Kirigaoka"
local data = game:GetService("ServerStorage"):WaitForChild("MapV2Data")
local chunks = {}
while data:FindFirstChild("Kirigaoka" .. #chunks + 1) do
	table.insert(chunks, data["Kirigaoka" .. #chunks + 1].Value)
end
local K = H:JSONDecode(table.concat(chunks))
local city = workspace.City
local function folder(name: string)
	local f = city:FindFirstChild(name) or Instance.new("Folder")
	f.Name = name
	f.Parent = city
	return f
end
local Roads, Extra = folder("Roads"), folder("Kirigaoka")

-- Clear. JOINED: the older roads that end at the district; BuildRoads makes them again (shorter) after STEP 1.
local JOINED = { kirigaoka_e = true, kirigaoka_w = true, kirigaoka_gate = true, bamboo_lane = true, hanamori_rd = true, kn_1 = true, th_1 = true, h2_2 = true }
local X0, Z0, X1, Z1 = K.box[1] - 60, K.box[2] - 60, K.box[3] + 60, K.box[4] + 60
local cleared = 0
for _, p in CS:GetTagged(TAG) do
	p:Destroy()
end
for _, f in { "Roads", "Expressway", "Touge", "JunctionProps" } do
	for _, p in if city:FindFirstChild(f) then city[f]:GetDescendants() else {} do
		if p:IsA("BasePart") then
			local id = tostring(p:GetAttribute("RoadId") or "")
			local here = p.Position.X > X0 and p.Position.X < X1 and p.Position.Z > Z0 and p.Position.Z < Z1
			if id:match("^kg") or (here and (p:GetAttribute("LipRamp") or (STEP == 1 and JOINED[id]))) then
				p:Destroy()
				cleared += 1
			end
		end
	end
end
if STEP == 1 then
	return ("BuildKirigaoka step 1: %d old parts removed"):format(cleared)
end

local GX, GZ, PY, PX0, PZ0 = K.plane.gx, K.plane.gz, K.plane.y, K.plane.x0, K.plane.z0
local UP = Vector3.new(-GX, 1, -GZ).Unit
local function at(x: number, z: number, drop: number): Vector3 -- a point of the plane, drop lower
	return Vector3.new(x, GX * (x - PX0) + GZ * (z - PZ0) + PY - drop, z)
end
local ROAD_COLOR, ROAD_MAT = Color3.fromRGB(74, 76, 84), Enum.Material.Asphalt
local sample = Roads:FindFirstChildWhichIsA("BasePart") -- the same look as the streets BuildRoads made
if sample then
	ROAD_COLOR, ROAD_MAT = sample.Color, sample.Material
end
local THICK, TILE_THICK, GROUND_DROP, GREEN_DROP = 2, 4, 0.3, 0.2
local made = { slabs = 0, discs = 0, ribbon = 0, tiles = 0, green = 0, rails = 0 }
local function put(p: BasePart, name: string, size: Vector3, cf: CFrame, color: Color3, mat: Enum.Material, parent: Instance, id: string?)
	p.Name, p.Anchored, p.Size, p.CFrame, p.Color, p.Material = name, true, size, cf, color, mat
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	if id then
		p:SetAttribute("RoadId", id)
	end
	CS:AddTag(p, TAG)
	p.Parent = parent
	return p
end
-- Triangle a-b-c (top face) from two right wedges, split at the foot of the height on the longest side.
local function triangle(a: Vector3, b: Vector3, c: Vector3, thick: number, name: string, color: Color3, mat: Enum.Material, id: string?): number
	if (b - c).Magnitude > (a - b).Magnitude and (b - c).Magnitude >= (a - c).Magnitude then
		a, b, c = b, c, a
	elseif (a - c).Magnitude > (a - b).Magnitude then
		a, b, c = a, c, b
	end
	local foot, n = a + (b - a) * ((c - a):Dot(b - a) / (b - a):Dot(b - a)), 0
	for _, corner in { a, b } do
		if (corner - foot).Magnitude > 0.05 and (foot - c).Magnitude > 0.05 then
			local y, z = (corner - foot).Unit, (foot - c).Unit
			local x = y:Cross(z)
			local up = if x.Y > 0 then x else -x
			put(Instance.new("WedgePart"), name, Vector3.new(thick, (corner - foot).Magnitude, (foot - c).Magnitude),
				CFrame.fromMatrix((corner + c) / 2 - up * (thick / 2), x, y, z), color, mat, Extra, id)
			n += 1
		end
	end
	return n
end

-- Streets. Each lies a hair (at most 0.04) lower than the last, so overlapping tops don't flicker.
for i, r in K.roads do
	local drop = (i % 5) * 0.01
	for k = 2, #r.pts do
		local a, b = at(r.pts[k - 1][1], r.pts[k - 1][2], drop), at(r.pts[k][1], r.pts[k][2], drop)
		local back = (a - b).Unit
		local right = UP:Cross(back)
		put(Instance.new("Part"), r.cls, Vector3.new(r.w, THICK, (b - a).Magnitude), CFrame.fromMatrix((a + b) / 2 - UP * (THICK / 2), right, UP, back), ROAD_COLOR, ROAD_MAT, Roads, r.id)
		made.slabs += 1
	end
	for k = 1, #r.pts do
		if (k > 1 and k < #r.pts) or (k == 1 and r.caps[1] == 1) or (k == #r.pts and r.caps[2] == 1) then
			local c = at(r.pts[k][1], r.pts[k][2], drop + 0.004)
			local disc = put(Instance.new("Part"), "BendDisc", Vector3.new(THICK, r.w, r.w), CFrame.fromMatrix(c - UP * (THICK / 2), UP, UP:Cross(Vector3.xAxis).Unit), ROAD_COLOR, ROAD_MAT, Extra, r.id)
			disc.Shape = Enum.PartType.Cylinder -- its axis is X, here the plane's up
			made.discs += 1
		end
	end
end

-- Ribbons: secs[k] = left, centre, right (x, y, z each). The mini map draws only Roads, so each gets thin hidden slabs there too.
for _, r in K.ribbons do
	local S = {}
	for k, q in r.secs do
		S[k] = { Vector3.new(q[1], q[2], q[3]), Vector3.new(q[4], q[5], q[6]), Vector3.new(q[7], q[8], q[9]) }
	end
	for k = 2, #S do
		for s = 1, 2 do
			local a, b, c, d = S[k - 1][s], S[k - 1][s + 1], S[k][s], S[k][s + 1]
			made.ribbon += triangle(a, b, d, THICK, "RoadRibbon", ROAD_COLOR, ROAD_MAT, r.id)
			made.ribbon += triangle(a, d, c, THICK, "RoadRibbon", ROAD_COLOR, ROAD_MAT, r.id)
		end
	end
	for k = 1, #S - 4, 4 do -- for the mini map: under the surface, no collision, invisible
		local a, b = S[k][2], S[k + 4][2]
		local p = put(Instance.new("Part"), "local", Vector3.new(r.w, 0.2, (b - a).Magnitude), CFrame.lookAt((a + b) / 2 - Vector3.new(0, 6, 0), b - Vector3.new(0, 6, 0)), ROAD_COLOR, ROAD_MAT, Roads, r.id)
		p.Transparency, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = 1, false, false, false, false
	end
end

-- Ground tiles { x, z, size x, size z } and green areas, all in the plane.
local RX, RZ = Vector3.new(1, GX, 0), Vector3.new(0, GZ, 1)
local rightX = RX.Unit
for _, t in K.tiles do
	put(Instance.new("Part"), "GroundTile", Vector3.new(t[3] * RX.Magnitude + 0.02, TILE_THICK, t[4] * RZ.Magnitude + 0.02),
		CFrame.fromMatrix(at(t[1], t[2], GROUND_DROP) - UP * (TILE_THICK / 2), rightX, UP, rightX:Cross(UP)), Color3.fromRGB(150, 150, 148), Enum.Material.Pavement, Extra)
	made.tiles += 1
end
for _, o in K.overlays do
	local grass = o.mat == "Grass"
	for _, t in o.tris do
		made.green += triangle(at(t[1], t[2], GREEN_DROP), at(t[3], t[4], GREEN_DROP), at(t[5], t[6], GREEN_DROP), 1, if grass then "ParkGround" else "TempleGround",
			if grass then Color3.fromRGB(98, 128, 66) else Color3.fromRGB(150, 140, 122), Enum.Material[o.mat], nil)
	end
end

-- Guard rails and kerbs of the older roads: whatever stands on a street or ribbon goes; a long piece keeps the parts outside it.
local lines = {}
for _, r in K.roads do
	for k = 2, #r.pts do
		table.insert(lines, { r.pts[k - 1][1], r.pts[k - 1][2], r.pts[k][1], r.pts[k][2], r.w / 2 })
	end
end
for _, r in K.ribbons do
	for k = 2, #r.secs do
		table.insert(lines, { r.secs[k - 1][4], r.secs[k - 1][6], r.secs[k][4], r.secs[k][6], r.w / 2 })
	end
end
local function onStreet(p: Vector3): boolean
	for _, l in lines do
		local dx, dz = l[3] - l[1], l[4] - l[2]
		local t = math.clamp(((p.X - l[1]) * dx + (p.Z - l[2]) * dz) / math.max(dx * dx + dz * dz, 0.01), 0, 1)
		if (l[1] + dx * t - p.X) ^ 2 + (l[2] + dz * t - p.Z) ^ 2 < (l[5] - 0.5) ^ 2 then
			return true
		end
	end
	return false
end
local RAIL = { GuardRail = true, StreetKerb = true, KerbBevel = true, Pavement = true }
for _, f in { "Expressway", "Touge", "JunctionProps" } do
	for _, p in if city:FindFirstChild(f) then city[f]:GetDescendants() else {} do
		if p:IsA("BasePart") and RAIL[p.Name] and p.Position.X > X0 - 200 and p.Position.X < X1 + 300 and p.Position.Z > Z0 - 100 and p.Position.Z < Z1 + 100 then
			local alongX = p.Size.X > p.Size.Z
			local len = if alongX then p.Size.X else p.Size.Z
			local n = math.max(1, math.ceil(len / 2))
			local keep, hit, from = {}, false, nil
			for k = 1, n do
				local o = (k - 0.5) * len / n - len / 2
				if onStreet((p.CFrame * (if alongX then CFrame.new(o, 0, 0) else CFrame.new(0, 0, o))).Position) then
					hit = true
					if from then
						table.insert(keep, { from, (k - 1) * len / n - len / 2 })
						from = nil
					end
				elseif not from then
					from = (k - 1) * len / n - len / 2
				end
			end
			if hit then
				if from then
					table.insert(keep, { from, len / 2 })
				end
				for _, s in keep do
					local q, m, l = p:Clone(), (s[1] + s[2]) / 2, s[2] - s[1]
					q.Size = if alongX then Vector3.new(l, p.Size.Y, p.Size.Z) else Vector3.new(p.Size.X, p.Size.Y, l)
					q.CFrame = p.CFrame * (if alongX then CFrame.new(m, 0, 0) else CFrame.new(0, 0, m))
					q.Parent = p.Parent
				end
				p:Destroy()
				made.rails += 1
			end
		end
	end
end
return ("BuildKirigaoka: %d street slabs, %d discs, %d ribbon wedges, %d ground tiles, %d green wedges, %d rail/kerb pieces opened (%d old parts removed)"):format(
	made.slabs, made.discs, made.ribbon, made.tiles, made.green, made.rails, cleared)

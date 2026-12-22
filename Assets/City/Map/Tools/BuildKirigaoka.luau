--!nocheck
-- M3g: Kirigaoka as one even hillside. Run in EDIT mode in CarGame_MapV2. Reads ServerStorage.MapV2Data.Kirigaoka1..n (Data/kirigaoka.json).
-- The whole district lies in one plane, so nothing has to be cut or patched: every street is flat slabs in that plane with a round disc at
-- each bend, streets simply overlap at junctions, and the ground between them is flat tiles GROUND_DROP lower. Each older road joins over
-- a ribbon: thin triangles whose surface turns smoothly from the plane into the road's own slope.
-- BuildRoads leaves every road with builder = "kirigaoka" to this script.
-- STEP 1: only clears what earlier versions built here (run it before the terrain patch and BuildRoads).
-- STEP 2: clears and builds, opens the older roads' guard rails where a street or ribbon passes, then lowers ground that shows over its parts.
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

-- A ribbon that leaves an older road at a flat angle runs beside or under its slab for a while: there it takes the older road's height, up to
-- the section where its centre is clear of the slab; from there one smooth curve goes down to the last section that touches a street.
local FOLLOW = {} :: { [string]: string } -- emptied (M3h): data v4.23 brings the Hakuren link in at a steep angle and level with the road
local roadText = {}
while data:FindFirstChild("Part" .. #roadText + 1) do
	table.insert(roadText, data["Part" .. #roadText + 1].Value)
end
local oldRoads = {}
for _, r in H:JSONDecode(table.concat(roadText)).roads do
	oldRoads[r.id] = r
end
local function nearLine(P, x: number, z: number): (number, number) -- distance to a line of { x, y, z } points and its height there
	local bd, by = math.huge, 0
	for i = 2, #P do
		local a, b = P[i - 1], P[i]
		local dx, dz = b[1] - a[1], b[3] - a[3]
		local t = math.clamp(((x - a[1]) * dx + (z - a[3]) * dz) / math.max(dx * dx + dz * dz, 0.01), 0, 1)
		local d = math.sqrt((a[1] + dx * t - x) ^ 2 + (a[3] + dz * t - z) ^ 2)
		if d < bd then
			bd, by = d, a[2] + (b[2] - a[2]) * t
		end
	end
	return bd, by
end
for _, r in K.ribbons do
	local old = oldRoads[FOLLOW[r.id] or ""]
	if old then
		local S, n = r.secs, #r.secs
		local first, last = 1, n -- last section with a corner on a street; first one whose centre is on the older road
		for k = 1, n do
			for i = 1, 7, 3 do
				for _, st in K.roads do
					for j = 2, #st.pts do
						local a, b = st.pts[j - 1], st.pts[j]
						local d = nearLine({ { a[1], 0, a[2] }, { b[1], 0, b[2] } }, S[k][i], S[k][i + 2])
						if d < st.w / 2 + 1 then
							first = math.max(first, k)
						end
					end
				end
			end
			if last == n and nearLine(old.points, S[k][4], S[k][6]) < old.width / 2 + 2 then
				last = k
			end
		end
		local arc = { 0 }
		for k = 2, n do
			arc[k] = arc[k - 1] + math.sqrt((S[k][4] - S[k - 1][4]) ^ 2 + (S[k][6] - S[k - 1][6]) ^ 2)
		end
		local along = {}
		for k = last, n do
			local _, y = nearLine(old.points, S[k][4], S[k][6])
			along[k] = y
		end
		local L = arc[last] - arc[first]
		local y0, y1 = S[first][5], along[last]
		local m0, m1 = (y0 - S[first - 1][5]) / (arc[first] - arc[first - 1]), (along[last + 1] - y1) / (arc[last + 1] - arc[last])
		for k = first + 1, n do
			if k >= last then
				for i = 1, 7, 3 do
					local _, y = nearLine(old.points, S[k][i], S[k][i + 2])
					S[k][i + 1] = math.max(S[k][i + 1], y - 0.02)
				end
			else
				local t = (arc[k] - arc[first]) / L
				local y = y0 * (1 + 2 * t) * (1 - t) ^ 2 + y1 * t * t * (3 - 2 * t) + m0 * L * t * (1 - t) ^ 2 - m1 * L * t * t * (1 - t)
				local c = S[k][5]
				S[k][2], S[k][5], S[k][8] = y + (S[k][2] - c) * (1 - t), y, y + (S[k][8] - c) * (1 - t)
			end
		end
	end
end

-- MEET: a ribbon that comes in from the side meets the older road's real slabs: where each edge (and the centre) reaches them it takes their
-- height, faded in over the 60 before, and stays 0.06 under them from there on. The data's own heights left a lip of 0.9 on one side.
local MEET = { kgc_hakuren_link = "hakuren_rd" }
local FADE = 60
local slabRay = RaycastParams.new()
slabRay.FilterType = Enum.RaycastFilterType.Include
for _, r in K.ribbons do
	local slabs = {}
	for _, f in if MEET[r.id] then { "Roads", "Touge", "Expressway" } else {} do
		for _, p in city[f]:GetChildren() do
			if p:IsA("BasePart") and p:GetAttribute("RoadId") == MEET[r.id] and p.Name ~= "GuardRail" and p.Name ~= "KerbBevel" and p.Name ~= "StreetKerb" and p.Size.Y < 6 then
				table.insert(slabs, p)
			end
		end
	end
	slabRay.FilterDescendantsInstances = slabs
	for i = 1, if #slabs > 0 then 7 else 0, 3 do
		local S, lift, arc = r.secs, nil, { 0 }
		local function slabY(x: number, y: number, z: number): number?
			local hit = workspace:Raycast(Vector3.new(x, y + 5, z), Vector3.new(0, -10, 0), slabRay)
			return hit and hit.Position.Y
		end
		for k = 2, #S do
			arc[k] = arc[k - 1] + math.sqrt((S[k][i] - S[k - 1][i]) ^ 2 + (S[k][i + 2] - S[k - 1][i + 2]) ^ 2)
		end
		local enter
		for k = 2, #S do
			for t = 0.1, 1, 0.1 do
				local a, b = S[k - 1], S[k]
				local y = a[i + 1] + (b[i + 1] - a[i + 1]) * t
				local over = slabY(a[i] + (b[i] - a[i]) * t, y, a[i + 2] + (b[i + 2] - a[i + 2]) * t)
				if over then
					lift, enter = over - 0.03 - y, arc[k - 1] + (arc[k] - arc[k - 1]) * t
					break
				end
			end
			if lift then
				break
			end
		end
		for k = 2, if lift then #S else 0 do
			local over = if arc[k] >= enter then slabY(S[k][i], S[k][i + 1], S[k][i + 2]) else nil
			local t = math.clamp(1 - (enter - arc[k]) / FADE, 0, 1)
			S[k][i + 1] = if over then over - 0.06 else S[k][i + 1] + lift * t * t * (3 - 2 * t)
		end
	end
end

for _, r in K.ribbons do -- each ribbon runs 4 on into the older road, 0.06 under it: no wedge gap where their ends are not quite parallel
	local S, q = r.secs, {}
	for i = 1, 9 do
		local a, b = S[#S - 1], S[#S]
		local c = (i - 1) // 3 * 3
		local len = math.sqrt((b[c + 1] - a[c + 1]) ^ 2 + (b[c + 3] - a[c + 3]) ^ 2)
		q[i] = b[i] + (b[i] - a[i]) / math.max(len, 1) * 4 - (if i % 3 == 2 then 0.06 else 0)
	end
	table.insert(S, q)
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
-- LOOK: material -> { name, how far under the plane, thickness, colour }. "Street" (M3h) rounds the corners where streets meet and fills the
-- slivers of ground between two streets; "Pavement" is the ground beside the lots and the verge outside the loop.
local LOOK = {
	Street = { "StreetCorner", 0.045, THICK, ROAD_COLOR },
	Pavement = { "GroundEdge", GROUND_DROP, TILE_THICK, Color3.fromRGB(150, 150, 148) },
	Grass = { "ParkGround", GREEN_DROP, 1, Color3.fromRGB(98, 128, 66) },
	Cobblestone = { "TempleGround", GREEN_DROP, 1, Color3.fromRGB(150, 140, 122) },
}
made.corners, made.edge, made.walls = 0, 0, 0
for _, o in K.overlays do
	local l = LOOK[o.mat]
	local key = if o.mat == "Street" then "corners" elseif o.mat == "Pavement" then "edge" else "green"
	for _, t in o.tris do
		made[key] += triangle(at(t[1], t[2], l[2]), at(t[3], t[4], l[2]), at(t[5], t[6], l[2]), l[3], l[1], l[4],
			if o.mat == "Street" then ROAD_MAT else Enum.Material[o.mat], nil)
	end
end
-- The data keeps the ground 2.5 to 3 away from every ribbon, which left an open slot along both edges. A strip closes it wherever there is
-- ground on its other side, from 6 before the ribbon's first section (under the street) on; it lies just under the paving it touches.
local SLOT, REACH = 3.6, 6
local paved = {}
for _, o in K.overlays do
	if o.mat == "Pavement" then
		table.move(o.tris, 1, #o.tris, #paved + 1, paved)
	end
end
local function onGround(x: number, z: number): boolean
	for _, t in K.tiles do
		if math.abs(x - t[1]) <= t[3] / 2 and math.abs(z - t[2]) <= t[4] / 2 then
			return true
		end
	end
	for _, t in paved do
		local a = (t[3] - t[1]) * (z - t[2]) - (t[4] - t[2]) * (x - t[1])
		local b = (t[5] - t[3]) * (z - t[4]) - (t[6] - t[4]) * (x - t[3])
		local c = (t[1] - t[5]) * (z - t[6]) - (t[2] - t[6]) * (x - t[5])
		if (a >= 0 and b >= 0 and c >= 0) or (a <= 0 and b <= 0 and c <= 0) then
			return true
		end
	end
	return false
end
made.strips = 0
for _, r in K.ribbons do
	for i = 1, 7, 6 do
		local E = {} -- the edge and the way out from it, per section
		for k, q in r.secs do
			E[k] = { Vector3.new(q[i], q[i + 1], q[i + 2]), (Vector3.new(q[i] - q[4], 0, q[i + 2] - q[6])).Unit }
		end
		table.insert(E, 1, { E[1][1] - (E[2][1] - E[1][1]).Unit * REACH, E[1][2] })
		for k = 2, #E do
			local a, b, from, to = E[k - 1], E[k], nil, nil
			for t = 0, 1, 0.125 do
				local p = a[1]:Lerp(b[1], t) + a[2]:Lerp(b[2], t) * (SLOT + 0.4)
				if onGround(p.X, p.Z) then
					from, to = from or t, t
				end
			end
			if from and to > from then
				local function corner(t: number, out: number): Vector3
					local e = a[1]:Lerp(b[1], t)
					local p = e + a[2]:Lerp(b[2], t) * out
					return if out > 0 or k == 2 then at(p.X, p.Z, GROUND_DROP + 0.02) else p - Vector3.new(0, GROUND_DROP + 0.02, 0)
				end
				local inner = if k == 2 then -5 else -0.3 -- the lead-in reaches under the street: its corner with the ribbon was open too
				local p, q, u, v = corner(from, inner), corner(from, SLOT), corner(to, inner), corner(to, SLOT)
				made.strips += triangle(p, q, v, TILE_THICK, "GroundEdge", Color3.fromRGB(150, 150, 148), Enum.Material.Pavement, nil)
				made.strips += triangle(p, v, u, TILE_THICK, "GroundEdge", Color3.fromRGB(150, 150, 148), Enum.Material.Pavement, nil)
			end
		end
	end
end
-- Walls { x, z, x, z, bottom, top } along the edges of the dealership lots that lie below the hill.
for _, w in K.walls or {} do
	local a, b, h = Vector3.new(w[1], 0, w[2]), Vector3.new(w[3], 0, w[4]), w[6] - w[5]
	local mid = (a + b) / 2 + Vector3.new(0, w[5] + h / 2, 0)
	put(Instance.new("Part"), "LotWall", Vector3.new(1.2, h, (b - a).Magnitude + 0.6), CFrame.lookAt(mid, mid + (b - a)), Color3.fromRGB(120, 122, 126), Enum.Material.Concrete, Extra)
	made.walls += 1
end

-- Guard rails and kerbs of the older roads: whatever stands on a street or ribbon goes; a long piece keeps the parts outside it.
local lines = {}
for _, r in K.roads do
	for k = 2, #r.pts do
		local a, b = r.pts[k - 1], r.pts[k]
		table.insert(lines, { a[1], a[2], b[1], b[2], r.w / 2, at(a[1], a[2], 0).Y, at(b[1], b[2], 0).Y })
	end
end
for _, r in K.ribbons do
	for k = 2, #r.secs do
		local a, b = r.secs[k - 1], r.secs[k]
		table.insert(lines, { a[4], a[6], b[4], b[6], r.w / 2, a[5], b[5] })
	end
end
local function onStreet(p: Vector3): boolean -- p: the rail's foot; a street more than 2 below it runs past the older road's edge, the rail stays
	for _, l in lines do
		local dx, dz = l[3] - l[1], l[4] - l[2]
		local t = math.clamp(((p.X - l[1]) * dx + (p.Z - l[2]) * dz) / math.max(dx * dx + dz * dz, 0.01), 0, 1)
		if (l[1] + dx * t - p.X) ^ 2 + (l[2] + dz * t - p.Z) ^ 2 < (l[5] - 0.5) ^ 2 and p.Y - (l[6] + (l[7] - l[6]) * t) < 2 then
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
				if onStreet((p.CFrame * (if alongX then CFrame.new(o, -p.Size.Y / 2, 0) else CFrame.new(0, -p.Size.Y / 2, o))).Position) then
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
-- Ground over these parts: BuildRoads banks the older roads without knowing the ribbons (Hakuren Road's bank lay up to 15 over its link).
-- Every voxel column that shows over a part made here goes below it; beside a ribbon the bank keeps at most a 45 degree slope.
local terrain, SHOULDER, LIFT = workspace.Terrain, 16, 2 -- LIFT: Studio draws a column's surface 2 over its filled height
local partRay, groundRay = RaycastParams.new(), RaycastParams.new()
partRay.FilterType, groundRay.FilterType = Enum.RaycastFilterType.Include, Enum.RaycastFilterType.Include
local solid = {}
for _, name in { "Kirigaoka", "Roads", "Expressway", "Touge", "Plots" } do
	table.insert(solid, city:FindFirstChild(name))
end
partRay.FilterDescendantsInstances, groundRay.FilterDescendantsInstances, groundRay.IgnoreWater = solid, { terrain }, true
local BX0, BZ0, BX1, BZ1 = K.box[1], K.box[2], K.box[3], K.box[4]
local spans = {} -- ribbon centre pieces: a, b, half width
for _, r in K.ribbons do
	for k = 2, #r.secs do
		local a, b = r.secs[k - 1], r.secs[k]
		table.insert(spans, { Vector3.new(a[4], a[5], a[6]), Vector3.new(b[4], b[5], b[6]), r.w / 2 })
		for _, q in { a, b } do
			for i = 1, 7, 3 do
				BX0, BX1 = math.min(BX0, q[i] - SHOULDER), math.max(BX1, q[i] + SHOULDER)
				BZ0, BZ1 = math.min(BZ0, q[i + 2] - SHOULDER), math.max(BZ1, q[i + 2] + SHOULDER)
			end
		end
	end
end
local TILE = 256
local lowered, showing, painted, clock = 0, 0, 0, os.clock()
local left = {}
local function bankTop(x: number, z: number): number? -- the highest ground allowed beside a ribbon
	local best
	for _, s in spans do
		local d = (s[2] - s[1]) * Vector3.new(1, 0, 1)
		local t = math.clamp((Vector3.new(x, 0, z) - s[1] * Vector3.new(1, 0, 1)):Dot(d) / d:Dot(d), 0, 1)
		local p = s[1]:Lerp(s[2], t)
		local off = math.max(0, math.sqrt((p.X - x) ^ 2 + (p.Z - z) ^ 2) - s[3])
		if off < SHOULDER then
			best = math.min(best or math.huge, p.Y + off - 1)
		end
	end
	return best
end
for pass = 1, 6 do
	showing = 0
	table.clear(left)
	for tx = math.floor(BX0 / 4) * 4, BX1, TILE do
		for tz = math.floor(BZ0 / 4) * 4, BZ1, TILE do
			local todo, paint, lo, hi = {}, {}, math.huge, -math.huge
			local near = false
			for _, s in spans do
				near = near or (s[1].X > tx - 60 and s[1].X < tx + TILE + 60 and s[1].Z > tz - 60 and s[1].Z < tz + TILE + 60)
			end
			for x = tx + 2, tx + TILE - 2, 4 do
				if os.clock() - clock > 0.1 then
					task.wait()
					clock = os.clock()
				end
				for z = tz + 2, tz + TILE - 2, 4 do
					local cap, top, older, plot, open = math.huge, -math.huge, false, false, false -- open: no part over its middle
					local grass: number? = nil -- grass close under a part: its blades would grow through the road
					local over = false
					for _, o in { { 0, 0 }, { -1.9, -1.9 }, { 1.9, -1.9 }, { -1.9, 1.9 }, { 1.9, 1.9 } } do
						local from = Vector3.new(x + o[1], 400, z + o[2])
						local part, ground = workspace:Raycast(from, Vector3.new(0, -500, 0), partRay), workspace:Raycast(from, Vector3.new(0, -500, 0), groundRay)
						local g = if ground then ground.Position.Y else -math.huge
						top = math.max(top, g)
						open = open or (o[1] == 0 and part == nil)
						if part and CS:HasTag(part.Instance, TAG) then
							cap = math.min(cap, part.Position.Y - 1)
							over = over or g > part.Position.Y - 0.1
							if pass == 1 and ground and ground.Material == Enum.Material.Grass and g > part.Position.Y - 8 then
								grass = g
							end
							if g < part.Position.Y - 1.6 then
								break -- well under it: no need for the corners
							end
						elseif part then
							older = true
							plot = plot or part.Instance:IsDescendantOf(city.Plots)
						end
					end
					if cap == math.huge and near and not plot and (not older or pass > 2) then -- ground under an older road can hold up its neighbours
						cap = bankTop(x, z) or cap
						over = top > cap + 1
					end
					if open and not over and near and not plot and cap < math.huge then -- a corner under paving, the rest a bank beside it
						local bank = bankTop(x, z)
						if bank and top > bank + 1 then
							cap, over = bank, true
						end
					end
					if over and not plot then -- half under an older road: still lowered, its slab hides the rest
						showing += 1
						table.insert(left, ("%d,%d +%.1f"):format(x, z, top - cap))
						local y = cap - LIFT - (pass - 1) * 0.5
						table.insert(todo, { x, z, y })
						lo, hi = math.min(lo, y), math.max(hi, top)
					end
					if grass then
						table.insert(paint, { x, z })
						lo, hi = math.min(lo, grass - 8), math.max(hi, grass)
					end
				end
			end
			if #todo + #paint > 0 then
				local y0, y1 = math.floor(lo / 4) * 4 - 4, math.ceil(hi / 4) * 4 + 8
				local region = Region3.new(Vector3.new(tx, y0, tz), Vector3.new(tx + TILE, y1, tz + TILE))
				local mats, occ = terrain:ReadVoxels(region, 4)
				for _, c in todo do
					local ix, iz = (c[1] - tx + 2) / 4, (c[2] - tz + 2) / 4
					for iy = 1, (y1 - y0) / 4 do
						local full = math.clamp((c[3] - (y0 + (iy - 1) * 4)) / 4, 0, 1)
						if full < occ[ix][iy][iz] and mats[ix][iy][iz] ~= Enum.Material.Water then
							occ[ix][iy][iz] = full
							if full <= 0.02 then -- a voxel this empty is drawn as a cone
								mats[ix][iy][iz], occ[ix][iy][iz] = Enum.Material.Air, 0
							end
						end
					end
				end
				for _, c in paint do
					local col = mats[(c[1] - tx + 2) / 4]
					for iy = 1, (y1 - y0) / 4 do
						local iz = (c[2] - tz + 2) / 4
						if col[iy][iz] == Enum.Material.Grass then
							col[iy][iz] = Enum.Material.Ground
						end
					end
				end
				painted += #paint
				terrain:WriteVoxels(region, 4, mats, occ)
				lowered += #todo
			end
		end
	end
	if showing == 0 then
		break
	end
	task.wait(0.3) -- terrain rays see an edit only after a frame
end
-- M3h: crumbs (voxels at most 2% full, drawn as cones) up to 400 round the district: this runs last, so also those BuildRoads left.
local crumbs = 0
for tx = math.floor((K.box[1] - 400) / 4) * 4, K.box[3] + 400, TILE do
	for tz = math.floor((K.box[2] - 400) / 4) * 4, K.box[4] + 400, TILE do
		local region = Region3.new(Vector3.new(tx, -60, tz), Vector3.new(tx + TILE, 440, tz + TILE))
		local mats, occ = terrain:ReadVoxels(region, 4)
		local n = 0
		for ix = 1, #occ do
			for iy = 1, #occ[1] do
				for iz = 1, #occ[1][1] do
					local m = mats[ix][iy][iz]
					if occ[ix][iy][iz] <= 0.02 and m ~= Enum.Material.Air and m ~= Enum.Material.Water then
						mats[ix][iy][iz], occ[ix][iy][iz] = Enum.Material.Air, 0
						n += 1
					end
				end
			end
		end
		if n > 0 then
			terrain:WriteVoxels(region, 4, mats, occ)
			crumbs += n
		end
		task.wait()
	end
end
return ("BuildKirigaoka: %d corner wedges, %d ground edge wedges, %d strip wedges beside ribbons, %d lot walls, %d street slabs, %d discs, %d ribbon wedges, %d ground tiles, %d green wedges, %d rail/kerb pieces opened (%d old parts removed); ground lowered at %d columns, %d still showing [%s]; grass painted over at %d columns, %d crumbs removed"):format(
	made.corners, made.edge, made.strips, made.walls, made.slabs, made.discs, made.ribbon, made.tiles, made.green, made.rails, cleared, lowered, showing, table.concat(left, "; ", 1, math.min(#left, 30)), painted, crumbs)

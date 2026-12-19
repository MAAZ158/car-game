-- Map v2 at-grade junctions (stage M2a): roundabouts RB1-RB7, the HC T-junction and the X1 signal crossroads.
-- Run in EDIT mode in CarGame_MapV2 after BuildRoads, BuildMarkers, BuildDealerships, BuildMarketplace, BuildWaterfall.
-- Reads ServerStorage.MapV2Data (roads.json + markers.json). Everything it makes is tagged MapV2Junction and is destroyed
-- first on a rerun; road parts it cut stay cut (only BuildRoads brings them back), so rerunning gives the same result.
--
-- Each junction is level, at the mean height of its arms at the junction edge (data v4.12 has level platforms where the
-- roads climb). If an arm is more than 1 stud off that, the junction falls back to a plane fitted through its arms.
-- It also dresses the underpasses (DRESS), where an elevated deck crosses a ground road.
assert(game.PlaceId == 101347881120570, "BuildJunctions: wrong place, only CarGame_MapV2 (101347881120570)")

local CollectionService = game:GetService("CollectionService")
local HttpService = game:GetService("HttpService")
local TAG, ROAD_TAG = "MapV2Junction", "MapV2Road"
local LEVEL = true
local THICK = 2
local RING = 40 -- carriageway width
local APPROACH = 40 -- an arm is rebuilt over its last this many studs
local MAX_TILT = 0.082 -- Kagero Pass itself climbs 8.2% through RB4
local SKIRT, BLEND = 12, 24
local CUT_BLEND, CUT_SLOPE = 60, 0.8 -- a cut bank rises at most 39 degrees, over this many studs
local RAIL_DROP = 4
-- Underpasses with a real deck over a ground road. U2, U4 and U5 have none: minato_link passes 108 studs north of where
-- docks_rd starts, and the ring runs beside ring_frontage there, not over it.
local DRESS = { { "U1", "ring", "kirigaoka_gate" }, { "U6", "ring", "dockside" } }

type Spec = { kind: string, size: number, arms: { [string]: number }, names: { [string]: string }? }
-- arms: road id -> arm count expected by NEXT.md. names: sign text.
local SPECS: { [string]: Spec } = {
	RB1 = { kind = "ring", size = 200, arms = { nagamichi = 2, hanazono_rd = 1 } },
	RB2 = { kind = "ring", size = 200, arms = { central_ave = 2, farm_rd = 2 } },
	RB3 = { kind = "ring", size = 280, arms = { central_ave = 2, market_st = 2 } },
	RB4 = { kind = "ring", size = 200, arms = { kagero_pass = 2, market_st = 1 } },
	RB5 = { kind = "ring", size = 220, arms = { kagero_pass = 1, hakuren_rd = 1 },
		names = { kagero_pass = "Kagero Pass", hakuren_rd = "East Hwy / Summit hill climb" } },
	RB6 = { kind = "ring", size = 200, arms = { hanazono_rd = 2, lake_link = 1 } },
	RB7 = { kind = "ring", size = 200, arms = { market_st = 2, tekko_rd = 1, forest_rd = 1 } },
	HC = { kind = "box", size = 120, arms = { hakuren_rd = 2, hill_climb = 1 } },
	X1 = { kind = "box", size = 160, arms = { forest_rd = 2, beach_rd = 1, ring_frontage = 1 },
		names = { ring_frontage = "Shinbaya Core", beach_rd = "Yuhi Beach", forest_rdW = "Ginmon", forest_rdE = "Sakura Forest" } },
}
local ORDER = { "RB1", "RB2", "RB3", "RB4", "RB5", "RB6", "RB7", "HC", "X1" }
local GREEN = { highway = true, pass = true, skyline = true, exit = true, hillclimb = true }

local C = {
	road = Color3.fromRGB(28, 28, 32),
	concrete = Color3.fromRGB(150, 150, 150),
	white = Color3.fromRGB(240, 240, 240),
	grass = Color3.fromRGB(86, 125, 70),
	torii = Color3.fromRGB(200, 50, 40),
	steel = Color3.fromRGB(95, 98, 104),
	black = Color3.fromRGB(20, 20, 20),
	cityBoard = Color3.fromRGB(31, 79, 160),
	hwyBoard = Color3.fromRGB(31, 111, 67),
}

-- Data
local data = game:GetService("ServerStorage"):WaitForChild("MapV2Data")
local function readJson(prefix: string): any
	local t = {}
	while data:FindFirstChild(prefix .. #t + 1) do
		table.insert(t, (data[prefix .. #t + 1] :: StringValue).Value)
	end
	return HttpService:JSONDecode(table.concat(t))
end
local roads, centres = readJson("Part").roads, readJson("Markers").junctions

-- Clear the previous build
for _, p in CollectionService:GetTagged(TAG) do
	p:Destroy()
end
local city = workspace.City
local props = city:FindFirstChild("JunctionProps") or Instance.new("Folder")
props.Name = "JunctionProps"
props.Parent = city

local function flat(v: Vector3): Vector3
	return Vector3.new(v.X, 0, v.Z)
end
local function make(class: string, parent: Instance, name: string, size: Vector3, cf: CFrame, color: Color3, mat: Enum.Material, id: string): any
	local p = Instance.new(class) :: any
	p.Name = name
	p.Anchored = true
	p.Size = size
	p.CFrame = cf
	p.Color = color
	p.Material = mat
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p:SetAttribute("RoadId", id)
	CollectionService:AddTag(p, TAG)
	p.Parent = parent
	return p
end
local function include(list: { Instance }): RaycastParams
	local r = RaycastParams.new()
	r.FilterType = Enum.RaycastFilterType.Include
	r.FilterDescendantsInstances = list
	r.IgnoreWater = true
	return r
end
local onRoad = include({ city.Roads, city.Expressway, city.Touge })
local onTerrain = include({ workspace.Terrain })

local report, built = {}, {}
for _, id in ORDER do
	local spec = SPECS[id]
	local m = centres[id]
	local centre = Vector3.new(m[1], m[2], m[3])
	local ring = spec.kind == "ring"
	local half = spec.size / 2
	local ringId = id .. (if ring then "_ring" else "_box")
	local drive: { BasePart } = {} -- every surface this junction adds

	-- The box lies along its through road (HC); X1 stays square to the map, its arms keep their own skewed bearings.
	local axis = CFrame.new(centre)
	if id == "HC" then
		for _, r in roads do
			if r.id == "hakuren_rd" then
				local best, bi = math.huge, 1
				for i, p in r.points do
					local d = flat(Vector3.new(p[1], p[2], p[3]) - centre).Magnitude
					if d < best then
						best, bi = d, i
					end
				end
				local a, b = r.points[bi - 1], r.points[bi + 1]
				axis = CFrame.lookAlong(centre, Vector3.new(b[1] - a[1], 0, b[3] - a[3]))
			end
		end
	end
	local function sdf(p: Vector3): number -- horizontal distance outside the junction edge (negative inside)
		if ring then
			return flat(p - centre).Magnitude - half
		end
		local l = axis:PointToObjectSpace(Vector3.new(p.X, centre.Y, p.Z))
		return math.max(math.abs(l.X), math.abs(l.Z)) - half
	end

	-- Arms: walk each road outward from its point nearest the centre. path[1] is inside the junction.
	local arms, found = {}, {}
	for _, r in roads do
		if r.mode ~= "ground" then
			continue
		end
		local P, k, best = {}, 1, math.huge
		for i, p in r.points do
			P[i] = Vector3.new(p[1], p[2], p[3])
			local d = flat(P[i] - centre).Magnitude
			if d < best then
				best, k = d, i
			end
		end
		if best > 1.2 * half or math.abs(P[k].Y - centre.Y) > 15 then
			continue
		end
		if not spec.arms[r.id] then
			table.insert(report, ("%s: %s passes %.0f from the centre, not in the table: left alone"):format(id, r.id, best))
			continue
		end
		for _, step in { -1, 1 } do
			local path = {}
			local i = k
			while P[i] and (#path == 0 or sdf(P[i - step]) < 260) do
				table.insert(path, P[i])
				i += step
			end
			if #path > 1 and sdf(path[#path]) > 40 then
				local arm = { r = r, w = r.width, path = path, id = r.id }
				-- Point and outward direction where the centreline is d studs outside the junction edge.
				function arm.at(d: number): (Vector3, Vector3)
					for j = 2, #path do
						local s0, s1 = sdf(path[j - 1]), sdf(path[j])
						if s0 < d and s1 >= d then
							return path[j - 1]:Lerp(path[j], (d - s0) / (s1 - s0)), flat(path[j] - path[j - 1]).Unit
						end
					end
					return path[#path], flat(path[#path] - path[#path - 1]).Unit
				end
				table.insert(arms, arm)
				found[r.id] = (found[r.id] or 0) + 1
			end
		end
	end
	for rid, n in spec.arms do
		if found[rid] ~= n then
			table.insert(report, ("%s: %s has %d arms, table says %d"):format(id, rid, found[rid] or 0, n))
		end
	end
	for _, a in arms do
		local e = (a.at(0))
		local deg = math.deg(math.atan2(e.X - centre.X, -(e.Z - centre.Z))) % 360
		a.compass = ({ "N", "E", "S", "W" })[math.floor((deg + 45) / 90) % 4 + 1]
		table.insert(report, ("%s arm %s bearing %.0f width %d"):format(id, a.id, deg, a.w))
	end

	-- The junction plane: y = Y + gx*(x-cx) + gz*(z-cz), least squares through the arm heights at the edge.
	local gx, gz, Y = 0, 0, 0
	local fit = {}
	for _, a in arms do
		table.insert(fit, (a.at(0)))
		Y += fit[#fit].Y / #arms
	end
	local level, off = LEVEL, 0
	for _, e in fit do
		off = math.max(off, math.abs(e.Y - Y))
	end
	level = level and off <= 1
	if not level then
		local best = math.huge
		for ix = -41, 41 do
			for iz = -41, 41 do
				local tx, tz = ix * 0.002, iz * 0.002
				local g = math.sqrt(tx * tx + tz * tz)
				if g <= MAX_TILT then
					local mean = 0
					for _, e in fit do
						mean += (e.Y - tx * (e.X - centre.X) - tz * (e.Z - centre.Z)) / #fit
					end
					local q = (0.2 * g * half) ^ 2 -- no more tilt than the arms need
					for _, e in fit do
						q += (e.Y - tx * (e.X - centre.X) - tz * (e.Z - centre.Z) - mean) ^ 2
					end
					if q < best then
						best, gx, gz, Y = q, tx, tz, mean
					end
				end
			end
		end
	end
	Y += 0.16 -- above the roads' own class lift, and clear of r1_access, which joins right at RB6's rim
	local normal = Vector3.new(-gx, 1, -gz).Unit
	local function planeY(p: Vector3): number
		return Y + gx * (p.X - centre.X) + gz * (p.Z - centre.Z)
	end
	local function onPlane(p: Vector3, up: number?): Vector3
		return Vector3.new(p.X, planeY(p) + (up or 0), p.Z)
	end
	local function planeCf(p: Vector3, dir: Vector3): CFrame -- on the plane at p, -Z along dir
		local look = Vector3.new(dir.X, gx * dir.X + gz * dir.Z, dir.Z)
		return CFrame.lookAlong(onPlane(p), look, normal)
	end

	-- a. Cut. First read the road's real surface where each approach will start.
	for _, a in arms do
		a.len = APPROACH
		local p = (a.at(a.len))
		a.startY = -math.huge -- the highest point where the two overlap, so no corner of the old slab shows through
		for _, d in { a.len - 1.5, a.len, a.len + 1 } do
			local c, out = a.at(d)
			for _, x in { -0.48, 0, 0.48 } do
				local q = c + Vector3.new(-out.Z, 0, out.X) * a.w * x
				local hit = workspace:Raycast(q + Vector3.new(0, 6, 0), Vector3.new(0, -12, 0), onRoad)
				if hit and hit.Instance:GetAttribute("RoadId") == a.id then
					a.startY = math.max(a.startY, hit.Position.Y)
				end
			end
		end
		if a.startY == -math.huge then
			a.startY = p.Y
		end
	end
	local destroyed, shortened = 0, 0
	local function dead(p: Vector3, rid: string): boolean
		return sdf(p) < (if spec.arms[rid] then APPROACH - 1 else -6)
	end
	local op = OverlapParams.new()
	op.FilterType = Enum.RaycastFilterType.Include
	op.FilterDescendantsInstances = { city.Roads, city.Expressway, city.Touge }
	local R = half * 1.5 + APPROACH + 10
	for _, p in workspace:GetPartBoundsInBox(CFrame.new(centre), Vector3.new(2 * R, 60, 2 * R), op) do
		local rid = p:GetAttribute("RoadId")
		if not CollectionService:HasTag(p, ROAD_TAG) or p.Parent == city.Roads:FindFirstChild("TunnelShell") or p.Name == "Deck" or p.Name == "Ramp"
			or p.Name == "tunnel" or p.Name == "Pillar" then
			continue
		end
		if p:GetAttribute("Slab") or p.Name == "GuardRail" then
			-- Keep the stretches of its length that lie outside.
			local L = p.Size.Z
			local n = math.max(2, math.ceil(L))
			local keep, s0 = {}, nil
			for k = 0, n do
				local z = -L / 2 + L * k / n
				if not dead((p.CFrame * CFrame.new(0, 0, z)).Position, rid) then
					s0 = s0 or z
					if k == n then
						table.insert(keep, { s0, z })
					end
				elseif s0 then
					table.insert(keep, { s0, z })
					s0 = nil
				end
			end
			if #keep == 1 and keep[1][2] - keep[1][1] > L - 0.01 then
				continue
			end
			for _, k in keep do
				if k[2] - k[1] > 1 then
					local c = p:Clone()
					c.Size = Vector3.new(p.Size.X, p.Size.Y, k[2] - k[1])
					c.CFrame = p.CFrame * CFrame.new(0, 0, (k[1] + k[2]) / 2)
					c.Parent = p.Parent
					shortened += 1
				end
			end
			if #keep == 0 then
				destroyed += 1
			end
			p:Destroy()
		elseif dead(p.Position, rid) then
			p:Destroy()
			destroyed += 1
		end
	end

	-- b. Ring or box. Neighbouring slabs differ by 0.02 in height, so their overlaps don't flicker;
	-- 0.08 clears the last half stud of an approach that climbs into the edge.
	local function surface(class: string, parent: Instance, name: string, size: Vector3, topCf: CFrame, rid: string): BasePart
		local p = make(class, parent, name, size, topCf * CFrame.new(0, -size.Y / 2, 0), C.road, Enum.Material.Asphalt, rid)
		p:SetAttribute("Drive", true)
		table.insert(drive, p)
		return p
	end
	if ring then
		local len = 2 * half * math.tan(math.pi / 36) + 4
		for k = 0, 35 do
			local dir = Vector3.new(math.sin(k * math.pi / 18), 0, -math.cos(k * math.pi / 18))
			local cf = planeCf(centre + dir * (half - RING / 2), dir) * CFrame.new(0, 0.08 + 0.02 * (k % 3), 0)
			surface("Part", city.Roads, "arterial", Vector3.new(len, THICK, RING), cf, ringId)
		end
	else
		surface("Part", city.Roads, "arterial", Vector3.new(spec.size, THICK, spec.size), planeCf(centre, axis.LookVector) * CFrame.new(0, 0.08, 0), ringId)
	end

	-- c. Approaches: from the road's surface `len` outside the edge to just under the ring, rolled step by step from the
	-- road's level cross-section to the junction plane's, then a flare on each side.
	local function triangle(a: Vector3, b: Vector3, c: Vector3, rid: string)
		-- Two right wedges, split at the foot of the height on the longest side (as BuildRoads' curve joints).
		if (b - c).Magnitude > (a - b).Magnitude and (b - c).Magnitude >= (a - c).Magnitude then
			a, b, c = b, c, a
		elseif (a - c).Magnitude > (a - b).Magnitude then
			a, b, c = a, c, b
		end
		local foot = a + (b - a) * ((c - a):Dot(b - a) / (b - a):Dot(b - a))
		for _, corner in { a, b } do
			if (corner - foot).Magnitude > 0.1 then
				local y, z = (corner - foot).Unit, (foot - c).Unit
				local x = y:Cross(z)
				local up = if x.Y > 0 then x else -x
				local w = make("WedgePart", props, "EntryFlare", Vector3.new(THICK, (corner - foot).Magnitude, (foot - c).Magnitude),
					CFrame.fromMatrix((corner + c) / 2 - up * (THICK / 2), x, y, z), C.road, Enum.Material.Asphalt, rid)
				w:SetAttribute("Drive", true)
				table.insert(drive, w)
			end
		end
	end
	for _, a in arms do
		local inset = function(w: number): number
			return if ring then half - math.sqrt(half * half - w * w / 4) + 1 else 10
		end
		local p0 = (a.at(a.len))
		local p1 = (a.at(1))
		p0 = Vector3.new(p0.X, a.startY + 0.07, p0.Z)
		p1 = onPlane(p1)
		local dir = flat(p1 - p0).Unit
		local right = Vector3.new(-dir.Z, 0, dir.X)
		local roll1 = math.atan(gx * right.X + gz * right.Z)
		local n = math.max(1, math.ceil(math.abs(roll1) * a.w / 2 / 0.25))
		for k = 1, n do
			local q0, q1 = p0:Lerp(p1, (k - 1) / n), p0:Lerp(p1, k / n)
			local cf = CFrame.lookAt((q0 + q1) / 2, q1) * CFrame.Angles(0, 0, roll1 * k / n)
			surface("Part", city.Roads, "arterial", Vector3.new(a.w, THICK, (q1 - q0).Magnitude + 1), cf * CFrame.new(0, -0.02 * ((k - 1) % 2), 0), ringId)
		end
		-- Mouth: level with the junction from its edge inward, so a falling arm leaves no lip under the ring's rim.
		local w1 = a.w * 1.25
		local depth = inset(w1) + 2
		surface("Part", city.Roads, "arterial", Vector3.new(w1, THICK, depth), planeCf(p1 + dir * depth / 2, dir) * CFrame.new(0, -0.1, 0), ringId)
		a.grade = (p1.Y - p0.Y) / flat(p1 - p0).Magnitude
		local f0 = a.at(math.min(a.len, 36))
		local fy = p0:Lerp(p1, flat(f0 - p0).Magnitude / flat(p1 - p0).Magnitude).Y
		for _, s in { -1, 1 } do
			local e0 = Vector3.new(f0.X, fy, f0.Z) + right * s * (a.w / 2 - 0.5)
			triangle(e0 - Vector3.new(0, 0.06, 0), onPlane(p1 + right * s * (a.w / 2 - 0.5), -0.14), onPlane(p1 + right * s * (a.w * 0.625), -0.14), ringId)
		end
	end

	-- g. Terrain, column by column: cleared above the junction, filled below it, then held within a 45-degree cone for
	-- BLEND studs so it meets the natural ground. Clamping (not blending) keeps a rerun from moving it again.
	local reach = half * (if ring then 1 else 1.42) + SKIRT + CUT_BLEND
	local y0 = math.floor((Y - reach * 0.08 - BLEND - 24) / 4) * 4
	local y1 = math.ceil((Y + reach * 0.08 + BLEND + 80) / 4) * 4
	local x0, z0 = math.floor((centre.X - reach) / 4) * 4, math.floor((centre.Z - reach) / 4) * 4
	local nx, ny, nz = math.ceil(2 * reach / 4) + 1, (y1 - y0) / 4, math.ceil(2 * reach / 4) + 1
	local region = Region3.new(Vector3.new(x0, y0, z0), Vector3.new(x0 + nx * 4, y1, z0 + nz * 4))
	local mats, occ = workspace.Terrain:ReadVoxels(region, 4)
	local maxCut, maxFill = 0, 0
	local bank = {} -- columns cut beyond the skirt, for the bank-slope gate
	local roadOp = OverlapParams.new()
	roadOp.FilterType = Enum.RaycastFilterType.Include
	roadOp.FilterDescendantsInstances = { city.Roads, city.Expressway, city.Touge }
	for ix = 1, nx do
		if ix % 8 == 0 then
			task.wait()
		end
		for iz = 1, nz do
			local p = Vector3.new(x0 + ix * 4 - 2, 0, z0 + iz * 4 - 2)
			local d = sdf(p)
			if d > SKIRT + CUT_BLEND then
				continue
			end
			local top = planeY(p)
			-- Outside the edge, ground at or beside another road belongs to that road.
			if d > 0 then
				local clear = true
				for _, q in workspace:GetPartBoundsInBox(CFrame.new(p.X, top, p.Z), Vector3.new(12, 40, 12), roadOp) do
					clear = clear and q:GetAttribute("RoadId") == ringId
				end
				if not clear then
					continue
				end
			end
			-- Surface now: the top voxel with ground in it.
			local s, mat = y0, Enum.Material.Grass
			local water = false
			for iy = ny, 1, -1 do
				if mats[ix][iy][iz] == Enum.Material.Water then
					water = true
				elseif occ[ix][iy][iz] > 0.05 and mats[ix][iy][iz] ~= Enum.Material.Air then
					s, mat = y0 + (iy - 1) * 4 + 4 * occ[ix][iy][iz], mats[ix][iy][iz]
					break
				end
			end
			local slack = math.max(0, d - SKIRT)
			local lo, hi = if slack > BLEND then -math.huge else top - 1.2 - slack, top - 0.6 + slack * CUT_SLOPE
			if d < -2 then -- under the slabs: below their underside
				lo, hi = top - 3.5, top - 3
			end
			local bare = d < 10 -- plain Ground beside and under the slabs: grass blades grow through them
			if bare then
				mat = Enum.Material.Ground
			end
			if water and d > SKIRT then
				continue
			end
			local want = math.clamp(s, lo, hi)
			if not bare and want == s then
				continue
			end
			maxCut, maxFill = math.max(maxCut, s - want), math.max(maxFill, want - s)
			if slack > 0 and want < s then
				bank[ix * 10000 + iz] = p
			end
			if want > s and not bare then
				mat = Enum.Material.Grass
			end
			for iy = 1, ny do
				local b = y0 + (iy - 1) * 4
				local o = math.clamp((want - b) / 4, 0, 1)
				if o <= 0 then
					mats[ix][iy][iz], occ[ix][iy][iz] = Enum.Material.Air, 0
				elseif b + 4 > math.min(s, want) - 4 then
					mats[ix][iy][iz], occ[ix][iy][iz] = mat, o
				end
			end
		end
	end
	workspace.Terrain:WriteVoxels(region, 4, mats, occ)
	-- Under the approaches: filled to the slab, clear above it.
	for _, p in drive do
		if p.ClassName == "Part" and p.Size.Z ~= RING and p.Size.X ~= spec.size then
			workspace.Terrain:FillBlock(p.CFrame * CFrame.new(0, -THICK / 2 - 5, 0), Vector3.new(p.Size.X + 6, 6, p.Size.Z), Enum.Material.Ground)
		end
	end
	-- No grass near the slabs: its blades grow up through them (as BuildRoads does for tunnels and decks).
	for _, p in drive do
		local reach2 = Vector3.new(p.Size.X, 0, p.Size.Z).Magnitude / 2 + 4
		local box = Region3.new(p.Position - Vector3.new(reach2, 8, reach2), p.Position + Vector3.new(reach2, 6, reach2)):ExpandToGrid(4)
		for _, g in { Enum.Material.Grass, Enum.Material.LeafyGrass } do
			workspace.Terrain:ReplaceMaterial(box, 4, g, Enum.Material.Ground)
		end
	end
	local passes, left = 0, 0
	for pass = 1, 8 do
		task.wait(0.5) -- terrain raycasts see an edit only after a frame
		left = 0
		for _, p in drive do
			local nx2, nz2 = math.ceil((p.Size.X + 2) / 3), math.ceil((p.Size.Z + 16) / 3)
			local reachX, reachZ = p.Size.X / 2 + 1, p.Size.Z / 2 + (if p.Size.Z == RING then 1 else 8) -- 8: onto the old road past an approach
			local self = include({ p })
			if p.ClassName == "WedgePart" then
				local e = p.ExtentsSize
				reachX, reachZ, nx2, nz2 = e.X / 2, e.Z / 2, math.ceil(e.X / 3), math.ceil(e.Z / 3)
			end
			for i = 0, nx2 do
				for j = 0, nz2 do
					local off = Vector3.new((i / nx2 * 2 - 1) * reachX, 0, (j / nz2 * 2 - 1) * reachZ)
					local at = if p.ClassName == "WedgePart" then p.Position + off else (p.CFrame * CFrame.new(off.X, THICK / 2, off.Z)).Position
					if p.ClassName == "WedgePart" then
						local h = workspace:Raycast(at + Vector3.new(0, 8, 0), Vector3.new(0, -16, 0), self)
						if not h then
							continue
						end
						at = h.Position
					end
					if workspace:Raycast(at + Vector3.new(0, 10, 0), Vector3.new(0, -10.3, 0), onTerrain) then
						left += 1
						workspace.Terrain:FillBlock(CFrame.new(at + Vector3.new(0, 3.5, 0)), Vector3.new(6, 13, 6), Enum.Material.Air)
					end
				end
			end
		end
		if left == 0 then
			break
		end
		passes = pass
	end

	-- Guard rails along the edge where the ground falls away, open at every arm mouth. Looked for at 6 and 30 studs out:
	-- the skirt holds the first 12 studs level with the road.
	local rails = 0
	for k = 0, 71 do
		local p, dir, len -- p: middle of one stretch of the edge, dir: outward
		if ring then
			dir = Vector3.new(math.sin((k + 0.5) * math.pi / 36), 0, -math.cos((k + 0.5) * math.pi / 36))
			p, len = centre + dir * (half + 1), 2 * (half + 1) * math.tan(math.pi / 72) + 0.4
		else
			local side = axis.Rotation * CFrame.Angles(0, (k // 18) * math.pi / 2, 0)
			dir, len = side.LookVector, spec.size / 18
			p = centre + dir * (half + 1) + side.RightVector * ((k % 18 + 0.5) * len - half)
		end
		local mouth = false
		for _, a in arms do
			local e, out = a.at(0)
			local v = flat(p - e)
			mouth = mouth or (v:Dot(out) > -half and (v - out * v:Dot(out)).Magnitude < a.w * 0.625 + len / 2 + 1)
		end
		if not mouth then
			local drop = 0
			for _, d in { 6, 30 } do
				local q = onPlane(p + dir * d)
				local h = workspace:Raycast(q + Vector3.new(0, 60, 0), Vector3.new(0, -200, 0), onTerrain)
				drop = math.max(drop, if h then q.Y - h.Position.Y else 200)
			end
			if drop > RAIL_DROP then
				make("Part", props, "GuardRail", Vector3.new(0.8, 3, len), planeCf(p, Vector3.new(-dir.Z, 0, dir.X)) * CFrame.new(0, 1.5, 0), C.concrete, Enum.Material.Metal, ringId)
				rails += 1
			end
		end
	end

	-- Paint lies on whatever surface is under it.
	local surfaces = include({ city.Roads, city.Expressway, city.Touge, props })
	local function paint(at: Vector3, dir: Vector3, size: Vector3, turn: number?)
		local h = workspace:Raycast(Vector3.new(at.X, at.Y + 6, at.Z), Vector3.new(0, -14, 0), surfaces)
		if h and h.Instance:GetAttribute("RoadId") then
			local look = (dir - h.Normal * dir:Dot(h.Normal)).Unit
			local p = make("Part", props, "Paint", size, CFrame.lookAlong(h.Position, look, h.Normal) * CFrame.Angles(0, turn or 0, 0) * CFrame.new(0, 0.025, 0),
				C.white, Enum.Material.SmoothPlastic, ringId)
			p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = false, false, false, false
		end
	end
	-- d studs outside the edge, x studs to the right of the centreline as seen driving IN.
	local function spot(a: any, d: number, x: number): (Vector3, Vector3)
		local p, out = a.at(d)
		return p + Vector3.new(out.Z, 0, -out.X) * x, -out
	end

	if ring then
		for _, a in arms do
			-- Yield line across the entry lanes (traffic keeps left).
			for k = 1, math.floor(a.w / 2 / 6) do
				local p, dir = spot(a, 2, -(k * 6 - 3))
				paint(p, dir, Vector3.new(3.5, 0.05, 1.5))
			end
			if a.w >= 64 then
				local x = 2
				for _, s in { { 8, 10 }, { 5.5, 10 }, { 3, 10 } } do
					local p, dir = spot(a, x + s[2] / 2 + 2, 0)
					local h = workspace:Raycast(p + Vector3.new(0, 6, 0), Vector3.new(0, -14, 0), surfaces)
					if h then
						local look = (dir - h.Normal * dir:Dot(h.Normal)).Unit
						make("Part", props, "Splitter", Vector3.new(s[1], 1, s[2]), CFrame.lookAlong(h.Position, look, h.Normal) * CFrame.new(0, 0.1, 0), C.concrete, Enum.Material.Concrete, ringId)
					end
					x += s[2]
				end
			end
		end
		-- d. Island
		local rIn = half - RING
		local top = planeCf(centre, Vector3.new(0, 0, -1))
		make("Part", props, "Island", Vector3.new(3, 2 * (rIn - 2), 2 * (rIn - 2)), top * CFrame.new(0, 0.8 - 1.5, 0) * CFrame.Angles(0, 0, math.pi / 2), C.grass,
			Enum.Material.Grass, ringId).Shape = Enum.PartType.Cylinder
		for k = 0, 23 do
			local dir = Vector3.new(math.sin(k * math.pi / 12), 0, -math.cos(k * math.pi / 12))
			make("Part", props, "IslandKerb", Vector3.new(2 * rIn * math.tan(math.pi / 24), 3, 2.5), planeCf(centre + dir * (rIn - 1.25), dir) * CFrame.new(0, -0.5, 0), C.concrete,
				Enum.Material.Concrete, ringId)
		end
		if id == "RB5" then
			local face
			for _, a in arms do
				face = if a.id == "kagero_pass" then flat((a.at(0)) - centre).Unit else face
			end
			local base = CFrame.lookAlong(onPlane(centre, 0.8), face)
			for _, b in { { -11, 11, 3, 22, 3 }, { 11, 11, 3, 22, 3 }, { 0, 22 + 1.25, 34, 2.5, 4 }, { 0, 17, 28, 1.5, 2 } } do
				make("Part", props, "Torii", Vector3.new(b[3], b[4], b[5]), base * CFrame.new(b[1], b[2], 0), C.torii, Enum.Material.SmoothPlastic, ringId)
			end
		end
	else
		for _, a in arms do
			local signal = id == "X1"
			local stopAt = if signal then 31 else 3
			if signal then
				for k = 1, math.floor((a.w + 4) / 10) do
					local p, dir = spot(a, 16, (k - (math.floor((a.w + 4) / 10) + 1) / 2) * 10)
					paint(p, dir, Vector3.new(6, 0.05, 24))
				end
			end
			if signal or a.id == "hill_climb" then
				local p, dir = spot(a, stopAt, -a.w / 4)
				paint(p, dir, Vector3.new(a.w / 2 - 3, 0.05, 2))
			end
			if a.w == 64 then
				for k = 0, 5 do
					local p, dir = spot(a, stopAt + 8 + k * 10, 0)
					paint(p, dir, Vector3.new(if signal then 4 else 3, 0.05, 10))
				end
			end
			if id == "HC" and a.id == "hakuren_rd" then
				-- Turning left up the hill climb: the arm that has the hill climb on its left.
				local hill
				for _, b in arms do
					hill = if b.id == "hill_climb" then b.at(0) - centre else hill
				end
				local _, dir = spot(a, 0, 0)
				if Vector3.new(dir.Z, 0, -dir.X):Dot(hill) > 0 then
					for k = 0, 3 do
						for _, s in { -1, 1 } do
							local p, dr = spot(a, 8 + k * 12, -24 + s * 2.4)
							paint(p, dr, Vector3.new(1.2, 0.05, 7), s * math.rad(45))
						end
					end
				end
			end
		end
		if id == "X1" then
			-- Pole at each corner, its arm and head over the box.
			for k, c in { { -1, -1 }, { 1, -1 }, { 1, 1 }, { -1, 1 } } do
				local p = onPlane(centre + Vector3.new(c[1] * (half - 2), 0, c[2] * (half - 2)))
				local into = flat(centre - p).Unit
				local base = CFrame.lookAlong(p, into)
				make("Part", props, "SignalPole", Vector3.new(1, 18, 1), base * CFrame.new(0, 9, 0), C.steel, Enum.Material.Metal, ringId)
				make("Part", props, "SignalArm", Vector3.new(0.6, 0.6, 12), base * CFrame.new(0, 17.5, -6), C.steel, Enum.Material.Metal, ringId)
				-- The head faces the arm whose traffic has this corner ahead on its left.
				local face = ({ Vector3.new(0, 0, 1), Vector3.new(-1, 0, 0), Vector3.new(0, 0, -1), Vector3.new(1, 0, 0) })[k]
				local head = CFrame.lookAlong((base * CFrame.new(0, 14.2, -11)).Position, face)
				make("Part", props, "SignalHead", Vector3.new(2, 6, 2), head, C.black, Enum.Material.SmoothPlastic, ringId)
				for j, col in { Color3.fromRGB(255, 50, 40), Color3.fromRGB(255, 180, 30), Color3.fromRGB(50, 230, 110) } do
					make("Part", props, "SignalLamp", Vector3.new(0.3, 1.5, 1.5), head * CFrame.new(0, 2 - (j - 1) * 2, -1.05) * CFrame.Angles(0, math.pi / 2, 0), col, Enum.Material.Neon,
						ringId).Shape = Enum.PartType.Cylinder
				end
			end
		end
	end

	-- h. Signs: one per arm, beside the approach, with the other arms' destinations.
	local function label(a: any): string
		local n = spec.names
		return n and (n[a.id] or n[a.id .. a.compass]) or (a.r.name:gsub(" %b()", "") .. (if found[a.id] > 1 then " " .. a.compass else ""))
	end
	for _, a in arms do
		local lines = {}
		local _, dir = spot(a, 60, 0)
		for _, b in arms do
			if b ~= a then
				local to = flat((b.at(20)) - centre).Unit
				local turn = math.deg(math.atan2(dir.X * to.Z - dir.Z * to.X, dir:Dot(to))) -- + = right
				local arrow = if math.abs(turn) <= 45 then "↑" elseif turn > 0 then "→" else "←"
				table.insert(lines, { t = turn, s = arrow .. " " .. label(b) })
			end
		end
		table.sort(lines, function(p, q)
			return p.t < q.t
		end)
		-- 120 from the centre (further out where the ring itself is that big), 4 clear of every road edge.
		local placed = false
		for _, along in { math.max(120 - half, 20), 40, 60, 80, 100 } do
			for side = a.w / 2 + 16, a.w / 2 + 40, 4 do
				local p, look = spot(a, along, side)
				local base = CFrame.lookAlong(Vector3.new(p.X, (a.at(along)).Y, p.Z), look)
				if not placed and #workspace:GetPartBoundsInBox(base, Vector3.new(30, 40, 8), roadOp) == 0 then
					placed = true
					local ground = workspace:Raycast(p + Vector3.new(0, 30, 0), Vector3.new(0, -80, 0), onTerrain)
					local foot = if ground then ground.Position.Y else base.Y
					local b = CFrame.lookAlong(Vector3.new(p.X, math.max(foot, base.Y - 6), p.Z), look)
					make("Part", props, "SignPost", Vector3.new(1, 14, 1), b * CFrame.new(0, 6, 0), C.steel, Enum.Material.Metal, ringId)
					local board = make("Part", props, "SignBoard", Vector3.new(22, 7, 0.5), b * CFrame.new(0, 12, 0.75), if GREEN[a.r.cls] then C.hwyBoard else C.cityBoard,
						Enum.Material.SmoothPlastic, ringId)
					local gui = Instance.new("SurfaceGui")
					gui.Face = Enum.NormalId.Back -- toward the driver coming in
					gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
					gui.PixelsPerStud = 25
					local text = Instance.new("TextLabel")
					text.Size = UDim2.fromScale(0.94, 0.9)
					text.Position = UDim2.fromScale(0.03, 0.05)
					text.BackgroundTransparency = 1
					text.Font = Enum.Font.GothamBold
					text.TextColor3 = Color3.new(1, 1, 1)
					text.TextScaled = true
					text.TextXAlignment = Enum.TextXAlignment.Left
					local s = {}
					for _, l in lines do
						table.insert(s, l.s)
					end
					text.Text = table.concat(s, "\n")
					text.Parent = gui
					gui.Parent = board
				end
			end
		end
		if not placed then
			table.insert(report, ("%s: no clear spot for the %s sign"):format(id, a.id))
		end
	end

	built[id] = { centre = centre, half = half, ring = ring, arms = arms, spot = spot, ringId = ringId, planeY = planeY, sdf = sdf, bank = bank }
	local grades = {}
	for _, a in arms do
		if a.grade then
			table.insert(grades, ("%s%s %.1f%%"):format(a.id, a.compass, a.grade * 100))
		end
	end
	table.insert(report, ("%s: destroyed %d, shortened %d; centre %.1f (marker %.1f), tilt %.1f%%, arms within %.2f; rails %d; approaches %s; terrain cut %.1f fill %.1f, sweep passes %d, spots left %d"):format(
		id, destroyed, shortened, Y, centre.Y, math.sqrt(gx * gx + gz * gz) * 100, off, rails, table.concat(grades, ", "), maxCut, maxFill, passes, left))
end

-- Underpasses: abutment walls beside the ground road and a clearance board under each edge of the deck.
for _, u in DRESS do
	local function byId(id: string): any
		for _, r in roads do
			if r.id == id then
				return r
			end
		end
		error("BuildJunctions: no road " .. id)
	end
	local deck, road = byId(u[2]), byId(u[3])
	local m = centres[u[1]]
	local mark = Vector3.new(m[1], 0, m[3])
	local function nearest(r: any): (Vector3, Vector3) -- point and direction of the segment nearest the marker
		local best, p, dir = math.huge, Vector3.zero, Vector3.zero
		for i = 2, #r.points do
			local a, b = r.points[i - 1], r.points[i]
			local A, B = Vector3.new(a[1], a[2], a[3]), Vector3.new(b[1], b[2], b[3])
			local d = flat(B - A)
			local t = math.clamp(flat(mark - A):Dot(d) / d:Dot(d), 0, 1)
			local q = A:Lerp(B, t)
			if flat(q - mark).Magnitude < best then
				best, p, dir = flat(q - mark).Magnitude, q, d.Unit
			end
		end
		return p, dir
	end
	local over, along = nearest(deck)
	local at = nearest(road)
	local across = Vector3.new(-along.Z, 0, along.X)
	local under = over.Y - 4 -- deck thickness
	-- The road's centreline from 5 studs before the deck to 5 past it; a road that ends under the deck runs on straight.
	local reach = deck.width / 2 + 5
	local P = {}
	for _, p in road.points do
		table.insert(P, Vector3.new(p[1], at.Y, p[3]))
	end
	table.insert(P, 1, P[1] + (P[1] - P[2]).Unit * 100)
	table.insert(P, P[#P] + (P[#P] - P[#P - 1]).Unit * 100)
	local path = {}
	for i = 2, #P do
		local a, b = P[i - 1], P[i]
		local d0, d1 = flat(a - over):Dot(across), flat(b - over):Dot(across)
		local t0, t1 = 0, 1
		for _, lim in { -reach, reach } do
			if (d0 - lim) * (d1 - lim) < 0 then
				local t = (lim - d0) / (d1 - d0)
				if math.abs(d0) > reach and (d0 > 0) == (lim > 0) then
					t0 = t
				else
					t1 = t
				end
			end
		end
		if math.abs(a:Lerp(b, (t0 + t1) / 2):Dot(across) - over:Dot(across)) < reach then
			if #path == 0 then
				table.insert(path, a:Lerp(b, t0))
			end
			table.insert(path, a:Lerp(b, t1))
		end
	end
	for _, s in { -1, 1 } do
		local prev
		for i, p in path do
			local dir = flat(path[math.min(i + 1, #path)] - path[math.max(i - 1, 1)]).Unit
			local q = p + Vector3.new(-dir.Z, 0, dir.X) * s * (road.width / 2 + 4)
			if prev then
				make("Part", props, "Abutment", Vector3.new(2, under - at.Y + 2, (q - prev).Magnitude + 0.5), CFrame.lookAt(prev, q) * CFrame.new(0, (under - at.Y) / 2 - 1, -(q - prev).Magnitude / 2),
					C.concrete, Enum.Material.Concrete, u[1])
			end
			prev = q
		end
		-- The board hangs under the deck's edge, over the road, facing out.
		local edge = over + across * s * (deck.width / 2 - 0.5)
		local mid, best = over, math.huge
		for i = 2, #path do
			for k = 0, 8 do
				local q = path[i - 1]:Lerp(path[i], k / 8)
				local d = math.abs(flat(q - edge):Dot(across))
				if d < best then
					mid, best = q, d
				end
			end
		end
		local face = CFrame.lookAlong(Vector3.new(mid.X, under - 2.5, mid.Z), across * s)
		local board = make("Part", props, "ClearanceBoard", Vector3.new(30, 5, 0.5), face, C.black, Enum.Material.SmoothPlastic, u[1])
		local gui = Instance.new("SurfaceGui")
		gui.Face = Enum.NormalId.Front
		gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
		gui.PixelsPerStud = 25
		local text = Instance.new("TextLabel")
		text.Size = UDim2.fromScale(0.96, 0.8)
		text.Position = UDim2.fromScale(0.02, 0.1)
		text.BackgroundColor3 = Color3.fromRGB(255, 205, 0)
		text.Font = Enum.Font.GothamBold
		text.TextColor3 = C.black
		text.TextScaled = true
		text.Text = "16 studs"
		text.Parent = gui
		gui.Parent = board
	end
	table.insert(report, ("%s: %s over %s at %.0f, %.0f: underside %.1f above the road"):format(u[1], u[2], u[3], over.X, over.Z, under - at.Y))
end

local counts = {}
for _, n in { "Roads", "Expressway", "Touge", "JunctionProps" } do
	table.insert(counts, n .. " " .. #city[n]:GetChildren())
end
local msg = "BuildJunctions\n" .. table.concat(report, "\n") .. "\n" .. table.concat(counts, ", ")
print(msg)
_G.MapV2Junctions = built -- for the gate checks
return msg

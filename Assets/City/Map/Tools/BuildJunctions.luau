-- Map v2 at-grade junctions (stage M2a): roundabouts RB1-RB7, the HC T-junction and the X1 signal crossroads.
-- Run in EDIT mode in CarGame_MapV2 after BuildRoads, BuildMarkers, BuildDealerships, BuildMarketplace, BuildWaterfall.
-- Reads ServerStorage.MapV2Data (roads.json + markers.json). Everything it makes is tagged MapV2Junction and is destroyed
-- first on a rerun; road parts it cut stay cut (only BuildRoads brings them back), so rerunning gives the same result.
--
-- Each junction is level, at the mean height of its arms at the junction edge (data v4.12 has level platforms where the
-- roads climb). If an arm is more than 1 stud off that, the junction falls back to a plane fitted through its arms.
-- It also builds the covered underpasses (DRESS), where an elevated deck crosses a ground road.
-- SURFACE_ONLY = true (M2b2): no terrain writes, for a rerun after BuildRoads' surface-only run.
assert(game.PlaceId == 101347881120570, "BuildJunctions: wrong place, only CarGame_MapV2 (101347881120570)")

local CollectionService = game:GetService("CollectionService")
local HttpService = game:GetService("HttpService")
local TAG, ROAD_TAG = "MapV2Junction", "MapV2Road"
local SURFACE_ONLY = true
-- M2d: after a partial BuildRoads run: the junction ids whose props (portals, signals, ramp signs) are made again. The level junctions
-- (SPECS) keep everything they built; only the road parts that came back inside them are cut again. Empty: everything.
local ONLY: { string } = {}
local PARTIAL = #ONLY > 0
local LEVEL = true
local THICK = 2
local RING = 40 -- carriageway width
local APPROACH = 40 -- an arm is rebuilt over its last this many studs
local MAX_TILT = 0.082 -- Kagero Pass itself climbs 8.2% through RB4
local SKIRT, BLEND = 12, 24
local CUT_BLEND, CUT_SLOPE = 60, 0.8 -- a cut bank rises at most 39 degrees, over this many studs
local MOUTH = 8 -- the rim rail opens at an arm for the arm's width and this much on each side
-- Underpasses with a real deck over a ground road. U2, U4 and U5 have none: minato_link passes 108 studs north of where
-- docks_rd starts, and the ring runs beside ring_frontage there, not over it.
local DRESS = { { "U1", "ring", "kirigaoka_gate", "Kirigaoka Gate" }, { "U6", "ring", "dockside", "Dockside" } }
local WING = 12 -- a wedge of wall this long runs down from each portal corner
-- Bridges over a cut (M2c): junction, bridge, the road under it, the name on the portal band.
local BRIDGES = { { "U3", "market_st_br1", "sakura_coast", "Market St" }, { "U7", "sakura_coast_br1", "beach_rd", "Beach Road" } }
local COVER = 200 -- length of a covered underpass, centred on the deck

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
local GREEN = { highway = true, pass = true, skyline = true, exit = true, hillclimb = true, ramp = true }

local C = {
	road = Color3.fromRGB(28, 28, 32),
	concrete = Color3.fromRGB(150, 150, 150),
	pavement = Color3.fromRGB(120, 120, 124),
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
local markers = readJson("Markers")
local roadJson = readJson("Part")
local roads, centres = roadJson.roads, markers.junctions
local streetBoxes = roadJson.meta.street_zones.boxes
local plaza = markers.scramble_plaza -- M3c: Shinbaya Scramble, a level axis-aligned square (data v4.18)
local function plazaOut(p: Vector3): number -- horizontal distance outside the square (negative inside)
	if not plaza then
		return math.huge
	end
	return math.max(math.abs(p.X - plaza.center[1]) - plaza.size[1] / 2, math.abs(p.Z - plaza.center[3]) - plaza.size[2] / 2)
end

-- Clear the previous build
local function mine(id: string): boolean -- "U3_north" belongs to U3
	return not PARTIAL or table.find(ONLY, (id:match("^[^_]+"))) ~= nil
end
for _, p in CollectionService:GetTagged(TAG) do
	if mine(p:GetAttribute("RoadId")) then
		p:Destroy()
	end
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
local onTerrain = include({ workspace.Terrain })

-- A flat triangle (top face a-b-c) from two right wedges, split at the foot of the height on the longest side.
local function wedges(a: Vector3, b: Vector3, c: Vector3, parent: Instance, name: string, rid: string): { any }
	if (b - c).Magnitude > (a - b).Magnitude and (b - c).Magnitude >= (a - c).Magnitude then
		a, b, c = b, c, a
	elseif (a - c).Magnitude > (a - b).Magnitude then
		a, b, c = a, c, b
	end
	local mid = (a + b + c) / 3 -- 0.1 larger all round and lapped at the split, so no hairline crack stays open between neighbours
	a, b, c = a + (a - mid).Unit * 0.1, b + (b - mid).Unit * 0.1, c + (c - mid).Unit * 0.1
	local made = {}
	local foot = a + (b - a) * ((c - a):Dot(b - a) / (b - a):Dot(b - a))
	for _, corner in { a, b } do
		if (corner - foot).Magnitude > 0.05 and (foot - c).Magnitude > 0.05 then
			local y, z = (corner - foot).Unit, (foot - c).Unit
			local x = y:Cross(z)
			local up = if x.Y > 0 then x else -x
			table.insert(made, make("WedgePart", parent, name, Vector3.new(THICK, (corner - foot).Magnitude + 0.05, (foot - c).Magnitude),
				CFrame.fromMatrix((corner + c - y * 0.05) / 2 - up * (THICK / 2), x, y, z), C.road, Enum.Material.Asphalt, rid))
		end
	end
	return made
end

-- Cut a slab or rail: keep the stretches of its length where dead(p) is false. Returns false if nothing had to go.
-- A road strip (BuildRoads: a slab with wedges on top, attribute Strip) gets its wedges rebuilt over what is left.
local stripWedges: { [number]: { Instance } }, lastStrip = {}, 0
for _, p in city.Expressway:GetChildren() do
	if p.Name == "RoadStrip" then
		local k = p:GetAttribute("Strip")
		stripWedges[k] = stripWedges[k] or {}
		table.insert(stripWedges[k], p)
		lastStrip = math.max(lastStrip, k)
	end
end
local function cutLength(p: BasePart, dead: (Vector3) -> boolean): (boolean, number)
	local L = p.Size.Z
	local n = math.max(2, math.ceil(L))
	local function gone(z: number): boolean
		return dead((p.CFrame * CFrame.new(0, 0, z)).Position)
	end
	local keep, s0, was, any = {}, nil, nil, false
	for k = 0, n do
		local z = -L / 2 + L * k / n
		local now = gone(z)
		any = any or now
		local at = z
		if k > 0 and now ~= was then -- the exact place where it changes
			local lo, hi = z - L / n, z
			for _ = 1, 12 do
				local m = (lo + hi) / 2
				if gone(m) == was then
					lo = m
				else
					hi = m
				end
			end
			at = if now then lo else hi
		end
		if now then
			if s0 then
				table.insert(keep, { s0, at })
				s0 = nil
			end
		else
			s0 = s0 or at
			if k == n then
				table.insert(keep, { s0, z })
			end
		end
		was = now
	end
	if not any then
		return false, 1
	end
	local strip = p:GetAttribute("Strip")
	local kept = 0
	for _, k in keep do
		if k[2] - k[1] > 0.3 then
			local c = p:Clone()
			c.Size = Vector3.new(p.Size.X, p.Size.Y, k[2] - k[1])
			c.CFrame = p.CFrame * CFrame.new(0, 0, (k[1] + k[2]) / 2)
			c.Parent = p.Parent
			kept += 1
			if strip then
				lastStrip += 1
				c:SetAttribute("Strip", lastStrip)
				stripWedges[lastStrip] = {}
				local q = {}
				for _, side in { "L", "R" } do
					local a, b = p:GetAttribute(side .. "0"), p:GetAttribute(side .. "1")
					q[side .. "0"] = a:Lerp(b, (L / 2 - k[2]) / L) -- +Z is the strip's start
					q[side .. "1"] = a:Lerp(b, (L / 2 - k[1]) / L)
				end
				for name, v in q do
					c:SetAttribute(name, v)
				end
				for _, t in { { q.L0, q.R0, q.L1 }, { q.R0, q.R1, q.L1 } } do
					for _, w in wedges(t[1], t[2], t[3], city.Expressway, "RoadStrip", p:GetAttribute("RoadId")) do
						w.Color, w.Material = p.Color, p.Material
						w:SetAttribute("Strip", lastStrip)
						CollectionService:RemoveTag(w, TAG) -- a road part: a rerun of this tool must not delete it
						CollectionService:AddTag(w, ROAD_TAG)
						table.insert(stripWedges[lastStrip], w)
					end
				end
			end
		end
	end
	for _, w in strip and stripWedges[strip] or {} do
		w:Destroy()
	end
	p:Destroy()
	return true, kept
end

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

	-- a. Cut.
	for _, a in arms do
		a.len = APPROACH
	end
	local destroyed, shortened = 0, 0
	local function dead(p: Vector3, rid: string): boolean
		return sdf(p) < (if spec.arms[rid] then APPROACH - 0.01 else -6)
	end
	local op = OverlapParams.new()
	op.FilterType = Enum.RaycastFilterType.Include
	op.FilterDescendantsInstances = { city.Roads, city.Expressway, city.Touge }
	local R = half * 1.5 + APPROACH + 10
	for _, p in workspace:GetPartBoundsInBox(CFrame.new(centre), Vector3.new(2 * R, 60, 2 * R), op) do
		local rid = p:GetAttribute("RoadId")
		if not CollectionService:HasTag(p, ROAD_TAG) or p.Parent == city.Roads:FindFirstChild("TunnelShell") or p.Name == "Deck" or p.Name == "Ramp"
			or p.Name == "tunnel" or p.Name == "Pillar" or p.Name == "RoadStrip" then
			continue
		end
		if p:GetAttribute("Slab") or p.Name == "GuardRail" then
			local touched, kept = cutLength(p, function(q)
				return dead(q, rid)
			end)
			if touched then
				shortened += kept
				destroyed += if kept == 0 then 1 else 0
			end
		elseif dead(p.Position, rid) then
			p:Destroy()
			destroyed += 1
		end
	end

	if PARTIAL then
		-- M3h: BuildRoads also banked earth along the road that came back, up to the centre. Its slabs go above; here the ground that
		-- shows over this junction's own surface goes below it again.
		local showing, lowered = 0, 0
		if destroyed + shortened > 0 then -- also with SURFACE_ONLY: a partial BuildRoads run always writes terrain
			local own = {}
			local propOp = OverlapParams.new()
			propOp.FilterType = Enum.RaycastFilterType.Include
			propOp.FilterDescendantsInstances = { city.Roads, city.Expressway, city.JunctionProps }
			local FLAT = { arterial = true, Island = true, IslandKerb = true, EntryFlare = true }
			for _, p in workspace:GetPartBoundsInBox(CFrame.new(centre), Vector3.new(2 * R, 60, 2 * R), propOp) do
				if FLAT[p.Name] and p:GetAttribute("RoadId") == ringId then
					table.insert(own, p)
				end
			end
			local onOwn = include(own)
			local x0, z0, y0 = math.floor((centre.X - R) / 4) * 4, math.floor((centre.Z - R) / 4) * 4, math.floor((Y - 16) / 4) * 4
			local n, ny = math.ceil(2 * R / 4) + 1, 10
			local region = Region3.new(Vector3.new(x0, y0, z0), Vector3.new(x0 + n * 4, y0 + ny * 4, z0 + n * 4))
			for pass = 1, 6 do
				showing = 0
				local mats, occ = workspace.Terrain:ReadVoxels(region, 4)
				for ix = 1, n do
					if ix % 8 == 0 then
						task.wait()
					end
					for iz = 1, n do
						local cap, over, inside = math.huge, false, true
						for _, o in { { 0, 0 }, { -1.9, -1.9 }, { 1.9, -1.9 }, { -1.9, 1.9 }, { 1.9, 1.9 } } do
							local from = Vector3.new(x0 + ix * 4 - 2 + o[1], Y + 30, z0 + iz * 4 - 2 + o[2])
							local top = workspace:Raycast(from, Vector3.new(0, -60, 0), onOwn)
							local ground = top and workspace:Raycast(from, Vector3.new(0, -60, 0), onTerrain)
							inside = inside and top ~= nil
							if top then
								cap = math.min(cap, top.Position.Y)
								over = over or (ground ~= nil and ground.Position.Y > top.Position.Y - 0.1)
							end
						end
						if over then
							showing += 1
							cap -= (if inside then 3 else 2) + pass * 0.5
							for iy = 1, ny do
								local full = math.clamp((cap - (y0 + (iy - 1) * 4)) / 4, 0, 1)
								if full < occ[ix][iy][iz] and mats[ix][iy][iz] ~= Enum.Material.Water then
									occ[ix][iy][iz] = full
									if full <= 0.02 then -- a voxel this empty is drawn as a cone
										mats[ix][iy][iz], occ[ix][iy][iz] = Enum.Material.Air, 0
									end
								end
							end
						end
					end
				end
				if showing == 0 then
					break
				end
				lowered += showing
				workspace.Terrain:WriteVoxels(region, 4, mats, occ)
				task.wait(0.5) -- terrain raycasts see an edit only after a frame
			end
		end
		table.insert(report, ("%s: cut again: destroyed %d, shortened %d, ground lowered at %d columns, %d still showing"):format(id, destroyed, shortened, lowered, showing))
		continue
	end

	-- Each approach starts from the end edge of what is left of the road.
	for _, a in arms do
		local p, out = a.at(a.len)
		local right = Vector3.new(out.Z, 0, -out.X) -- of the way in
		local best = 3
		for _, q in workspace:GetPartBoundsInBox(CFrame.new(p), Vector3.new(a.w + 20, 20, a.w + 20), op) do
			if q:GetAttribute("Slab") and q:GetAttribute("RoadId") == a.id then
				local h = q.Size / 2
				for _, side in { 1, -1 } do
					local e = { (q.CFrame * CFrame.new(-h.X, h.Y, side * h.Z)).Position, (q.CFrame * CFrame.new(h.X, h.Y, side * h.Z)).Position }
					if q:GetAttribute("Strip") then
						local n = if side == 1 then "0" else "1"
						e = { q:GetAttribute("L" .. n), q:GetAttribute("R" .. n) }
					end
					local mid = (e[1] + e[2]) / 2
					local d = flat(mid - p).Magnitude - math.min(q.Size.Z, 20) * 0.005 -- two that overlap: the longer one
					if d < best then
						best = d
						a.start = if (e[1] - mid):Dot(right) < 0 then e else { e[2], e[1] }
					end
				end
			end
		end
		if not a.start then
			table.insert(report, ("%s: no road end found for %s"):format(id, a.id))
			a.start = { p - right * a.w / 2, p + right * a.w / 2 }
		end
	end

	-- b. Ring or box. Neighbouring slabs differ by 0.02 in height, so their overlaps don't flicker.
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
			local cf = planeCf(centre + dir * (half - RING / 2), dir) * CFrame.new(0, 0.03 + 0.02 * (k % 3), 0)
			surface("Part", city.Roads, "arterial", Vector3.new(len, THICK, RING), cf, ringId)
		end
	else
		surface("Part", city.Roads, "arterial", Vector3.new(spec.size, THICK, spec.size), planeCf(centre, axis.LookVector) * CFrame.new(0, 0.04, 0), ringId)
	end

	-- c. Approaches: one surface from the road's end edge to the junction plane's height at the junction edge, then a flare on
	-- each side.
	local function triangle(a: Vector3, b: Vector3, c: Vector3, rid: string)
		for _, w in wedges(a, b, c, props, "EntryFlare", rid) do
			w:SetAttribute("Drive", true)
			table.insert(drive, w)
		end
	end
	for _, a in arms do
		local inset = function(w: number): number
			return if ring then half - math.sqrt(half * half - w * w / 4) + 1 else 10
		end
		local p0 = (a.start[1] + a.start[2]) / 2
		local inner = 1
		if not ring then -- a box's edge is not square to every arm: stop where the arm's whole width is still outside it
			for d = 1, 20 do
				local q, o = a.at(d)
				local r = Vector3.new(-o.Z, 0, o.X) * a.w / 2
				inner = d
				if sdf(q + r) > 0.5 and sdf(q - r) > 0.5 then
					break
				end
			end
		end
		local p1 = onPlane((a.at(inner)))
		local dir = flat(p1 - p0).Unit
		local right = Vector3.new(-dir.Z, 0, dir.X)
		local e1, e2 = onPlane(p1 - right * a.w / 2), onPlane(p1 + right * a.w / 2)
		triangle(a.start[1], a.start[2], e1, ringId)
		triangle(a.start[2], e2, e1, ringId)
		-- A slab just underneath, for the mini map.
		local cf = CFrame.lookAt((p0 + p1) / 2, p1)
		local sink = 0.15
		for _, q in { a.start[1], a.start[2], e1, e2 } do
			sink = math.max(sink, 0.15 - cf:PointToObjectSpace(q).Y)
		end
		surface("Part", city.Roads, "arterial", Vector3.new(a.w, THICK, (p1 - p0).Magnitude), cf * CFrame.new(0, -sink, 0), ringId)
		-- Mouth: level with the junction from its edge inward, so a falling arm leaves no lip under the ring's rim.
		local w1 = a.w * 1.25
		local depth = inset(w1) + 1 + inner
		surface("Part", city.Roads, "arterial", Vector3.new(w1, THICK, depth), planeCf(p1 + dir * depth / 2, dir), ringId)
		a.grade = (p1.Y - p0.Y) / flat(p1 - p0).Magnitude
		local f0 = a.at(math.min(a.len, 36))
		local fy = p0:Lerp(p1, flat(f0 - p0).Magnitude / flat(p1 - p0).Magnitude).Y
		for _, s in { -1, 1 } do
			local e0 = Vector3.new(f0.X, fy, f0.Z) + right * s * (a.w / 2 - 0.5)
			triangle(e0 - Vector3.new(0, 0.06, 0), onPlane(p1 + right * s * (a.w / 2 - 0.5), -0.03), onPlane(p1 + right * s * (a.w * 0.625), -0.03), ringId)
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
	local passes, left = 0, 0
	if not SURFACE_ONLY then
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
	end -- not SURFACE_ONLY

	-- Guard rail round the whole outer edge, 1 stud outside it, open at every road that comes in (M2b3).
	local rails = 0
	local railEnds = {}
	local E: { Vector3 } = {} -- the edge, a point about every stud, first one repeated at the end
	if ring then
		local n = math.ceil(2 * math.pi * half)
		for k = 0, n do
			local t = 2 * math.pi * k / n
			table.insert(E, centre + Vector3.new(math.sin(t), 0, -math.cos(t)) * (half + 1.2)) -- 0.2: the ring is 36 flat slabs, their corners stick out 0.4
		end
	else
		for side = 0, 3 do
			local cf = axis * CFrame.Angles(0, -side * math.pi / 2, 0)
			for x = 0, 2 * half + 1 do
				table.insert(E, (cf * CFrame.new(x - half - 1, 0, -half - 1)).Position)
			end
		end
		table.insert(E, E[1])
	end
	local function open(p: Vector3): boolean
		for _, a in arms do
			local e, out = a.at(0)
			local v = flat(p - e)
			if v:Dot(out) > -half and (v - out * v:Dot(out)).Magnitude < math.max(a.w / 2 + MOUTH, a.w * 0.625 + 1.5) then
				return true
			end
		end
		for _, r in roads do -- a road that isn't an arm but comes in at the edge (r1_access at RB6)
			if r.mode == "ground" and not spec.arms[r.id] then
				for i = 2, #r.points do
					local q, t = r.points[i - 1], r.points[i]
					if math.abs(q[1] - p.X) < 80 and math.abs(q[3] - p.Z) < 80 and math.abs(q[2] - p.Y) < 8 then
						local A = Vector3.new(q[1], 0, q[3])
						local d = Vector3.new(t[1] - q[1], 0, t[3] - q[3])
						local u = math.clamp((flat(p) - A):Dot(d) / math.max(d:Dot(d), 0.01), 0, 1)
						if (flat(p) - A - d * u).Magnitude < r.width / 2 + MOUTH then
							return true
						end
					end
				end
			end
		end
		return false
	end
	local function rail(p: Vector3, q: Vector3)
		local l = (q - p).Magnitude
		if l > 0.5 then
			make("Part", props, "GuardRail", Vector3.new(0.8, 3, l + 0.1), CFrame.lookAt(p, q) * CFrame.new(0, 1.5, -l / 2), C.concrete, Enum.Material.Metal, ringId)
			rails += 1
		end
	end
	local rimRail, mouthLens = 0, {}
	local spans: { { number } } = {}
	local n0 = #E - 1
	local shutAt = {}
	for k = 1, n0 do
		shutAt[k] = not open(E[k])
	end
	local first = 1
	while first <= n0 and shutAt[first] do
		first += 1
	end
	local s0, gap = nil, 0
	for j = 1, n0 + 1 do -- once round, from an open place
		local k = (first + j - 2) % n0 + 1
		if j <= n0 and shutAt[k] then
			s0 = s0 or j
			if gap > 0 then
				table.insert(mouthLens, gap)
				gap = 0
			end
		else
			if s0 then
				table.insert(spans, { s0, j - 1 })
				s0 = nil
			end
			gap += 1
		end
	end
	if gap > 1 then -- the opening we started in
		mouthLens[1] = (mouthLens[1] or 0) + gap - 1
	end
	local function onEdge(j: number): Vector3
		return onPlane(E[(first + j - 2) % n0 + 1])
	end
	for _, sp in spans do
		local at = sp[1]
		table.insert(railEnds, onEdge(sp[1]))
		table.insert(railEnds, onEdge(sp[2]))
		while at < sp[2] do -- chords up to 60 that stay within 0.2 of the edge
			local to = at + 1
			local function fits(j: number): boolean
				local p, q = onEdge(at), onEdge(j)
				if (q - p).Magnitude > 60 then
					return false
				end
				for m = at + 1, j - 1 do
					local v = onEdge(m) - p
					local u = (q - p).Unit
					if (v - u * v:Dot(u)).Magnitude > 0.2 then
						return false
					end
				end
				return true
			end
			while to < sp[2] and fits(to + 1) do
				to += 1
			end
			rail(onEdge(at), onEdge(to))
			rimRail += (onEdge(to) - onEdge(at)).Magnitude
			at = to
		end
	end
	-- Each opening's ends run out beside the flare to where the arm's own rails start.
	for _, a in arms do
		local e, out = a.at(1)
		for side, s in { -1, 1 } do
			local right = Vector3.new(out.Z, 0, -out.X) * s
			local corner = onPlane(e + right * (a.w * 0.625 + 1.5))
			local to, best = nil, 30
			for _, q in railEnds do
				if flat(q - corner).Magnitude < best then
					to, best = q, flat(q - corner).Magnitude
				end
			end
			if to then
				local from = a.start[side] + right
				local d = flat(to - from)
				local t = flat(corner - from):Dot(d) / d:Dot(d)
				-- Straight there, unless that would cut across the flare.
				if t > 0 and t < 1 and flat(corner - from - d * t):Dot(right) > 0.3 then
					rail(from, corner)
					rail(corner, to)
				else
					rail(from, to)
				end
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
	table.insert(report, ("%s: destroyed %d, shortened %d; centre %.1f (marker %.1f), tilt %.1f%%, arms within %.2f; rails %d; approaches %s; terrain cut %.1f fill %.1f, sweep passes %d, spots left %d; rim rail %.0f of %.0f, openings %s"):format(
		id, destroyed, shortened, Y, centre.Y, math.sqrt(gx * gx + gz * gz) * 100, off, rails, table.concat(grades, ", "), maxCut, maxFill, passes, left, rimRail, n0, table.concat(mouthLens, "/")))
end

local function clearanceBoard(cf: CFrame, w: number, words: string, back: Color3, ink: Color3, id: string, name: string?)
	local board = make("Part", props, name or "ClearanceBoard", Vector3.new(w, 5, 0.5), cf, back, Enum.Material.SmoothPlastic, id)
	local gui = Instance.new("SurfaceGui")
	gui.Face = Enum.NormalId.Front
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 25
	local text = Instance.new("TextLabel")
	text.Size = UDim2.fromScale(0.94, 0.84)
	text.Position = UDim2.fromScale(0.03, 0.08)
	text.BackgroundTransparency = 1
	text.Font = Enum.Font.GothamBold
	text.TextColor3 = ink
	text.TextScaled = true
	text.Text = words
	text.Parent = gui
	gui.Parent = board
end
local YELLOW = Color3.fromRGB(255, 205, 0)

-- Covered underpasses: walls, a roof at the deck's underside and a portal face at each end, COVER studs along the ground road.
for _, u in DRESS do
	if not mine(u[1]) then
		continue
	end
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
	local deckY, best = 0, math.huge
	for _, p in deck.points do
		local d = flat(Vector3.new(p[1], 0, p[3]) - mark).Magnitude
		if d < best then
			deckY, best = p[2], d
		end
	end
	local under = deckY - 4 -- deck thickness
	-- The road's centreline; a road that ends under the deck (dockside) runs on straight and level.
	local P = {}
	for _, p in road.points do
		table.insert(P, Vector3.new(p[1], p[2], p[3]))
	end
	-- M3b: where another ground road carries on from an end (dockside -> sb_dock), the walls follow it, not a straight line.
	local onward = {} -- [1] before the first point, [2] after the last, each in driving order away from the road
	for _, o in roads do
		if o ~= road and o.mode == "ground" and not o.closed then
			for _, e in { { 1, 1 }, { #o.points, -1 } } do
				local q = Vector3.new(table.unpack(o.points[e[1]]))
				for k, mine2 in { P[1], P[#P] } do
					if not onward[k] and flat(q - mine2).Magnitude < 3 then
						onward[k] = {}
						local i = e[1] + e[2]
						while o.points[i] do
							table.insert(onward[k], Vector3.new(table.unpack(o.points[i])))
							i += e[2]
						end
					end
				end
			end
		end
	end
	for _, v in onward[1] or {} do
		table.insert(P, 1, v)
	end
	for _, v in onward[2] or {} do
		table.insert(P, v)
	end
	table.insert(P, 1, P[1] + flat(P[1] - P[2]).Unit * COVER)
	table.insert(P, P[#P] + flat(P[#P] - P[#P - 1]).Unit * COVER)
	local arc, mid = { 0 }, 0
	best = math.huge
	for i = 2, #P do
		local d = flat(P[i] - P[i - 1])
		arc[i] = arc[i - 1] + d.Magnitude
		local t = math.clamp(flat(mark - P[i - 1]):Dot(d) / d:Dot(d), 0, 1)
		local miss = flat(P[i - 1] + d * t - mark).Magnitude
		if miss < best then
			best, mid = miss, arc[i - 1] + d.Magnitude * t
		end
	end
	local function at(s: number): Vector3
		for i = 2, #P do
			if arc[i] >= s then
				return P[i - 1]:Lerp(P[i], (s - arc[i - 1]) / (arc[i] - arc[i - 1]))
			end
		end
		return P[#P]
	end
	local function dirAt(s: number): Vector3
		return flat(at(s + 4) - at(s - 4)).Unit
	end
	local s0, s1 = mid - COVER / 2, mid + COVER / 2
	local n = COVER / 10
	local wallX, low = road.width / 2 + 4, math.huge
	for k = 1, n do
		local sa, sb = s0 + (k - 1) * 10, s0 + k * 10
		local a, b = at(sa), at(sb)
		low = math.min(low, under - 2 - math.max(a.Y, b.Y))
		local bottom = math.min(a.Y, b.Y) - 2
		for _, side in { -1, 1 } do
			local da, db = dirAt(sa), dirAt(sb)
			local p = flat(a) + Vector3.new(-da.Z, 0, da.X) * side * wallX
			local q = flat(b) + Vector3.new(-db.Z, 0, db.X) * side * wallX
			make("Part", props, "UnderpassWall", Vector3.new(2, under - 2 - bottom, (q - p).Magnitude + 0.2),
				CFrame.lookAt(p, q) + Vector3.new(0, (under - 2 + bottom) / 2, 0) + (q - p) / 2, C.concrete, Enum.Material.Concrete, u[1])
		end
		-- Neighbouring roof pieces overlap at bends; 0.02 apart, so they don't flicker.
		make("Part", props, "UnderpassRoof", Vector3.new(2 * wallX + 2, 2, 10 + 2), CFrame.lookAt(flat(a), flat(b)) + (flat(b) - flat(a)) / 2 + Vector3.new(0, under - 1 - 0.02 * (k % 2), 0),
			C.concrete, Enum.Material.Concrete, u[1])
	end
	-- Lamps every 40 studs, hung 24 above the road: the roofs are 33 to 60 up, further than a 40-stud light lights.
	for s = s0 + 20, s1 - 20, 40 do
		local p = at(s)
		local y = math.min(under - 3, p.Y + 24)
		local lamp = make("Part", props, "UnderpassLamp", Vector3.new(6, 0.6, 1.5), CFrame.lookAlong(Vector3.new(p.X, y, p.Z), dirAt(s)), Color3.fromRGB(255, 225, 180), Enum.Material.Neon, u[1])
		local light = Instance.new("PointLight")
		light.Brightness, light.Range, light.Color = 1, 40, Color3.fromRGB(255, 225, 180)
		light.Parent = lamp
		make("Part", props, "UnderpassLampRod", Vector3.new(0.3, under - 2 - y, 0.3), CFrame.new(p.X, (under - 2 + y) / 2, p.Z), C.steel, Enum.Material.Metal, u[1])
	end
	-- Portal faces: a 6-high band with the name and the clearance.
	for _, e in { { s0, -1 }, { s1, 1 } } do
		local p, out = at(e[1]), dirAt(e[1]) * e[2]
		local face = CFrame.lookAlong(Vector3.new(p.X, under - 3, p.Z), out)
		make("Part", props, "PortalBand", Vector3.new(2 * wallX + 4, 6, 2), face, C.concrete, Enum.Material.Concrete, u[1])
		for _, b in { { x = -13, w = 36, text = u[4], back = C.cityBoard, ink = C.white }, { x = 20, w = 24, text = "16 studs", back = YELLOW, ink = C.black } } do
			clearanceBoard(face * CFrame.new(b.x, 0, -1.25), b.w, b.text, b.back, b.ink, u[1])
		end
	end
	-- Wing walls: from each portal corner a wedge runs down to the ground, inner face in line with the wall's.
	for _, e in { { s0, -1 }, { s1, 1 } } do
		local p, out = at(e[1]), dirAt(e[1]) * e[2]
		for _, side in { -1, 1 } do
			local foot = flat(p) + Vector3.new(-out.Z, 0, out.X) * side * wallX + out * (WING / 2)
			local h = workspace:Raycast(Vector3.new(foot.X, p.Y + 20, foot.Z) + out * (WING / 2), Vector3.new(0, -60, 0), onTerrain)
			local low = math.min(if h then h.Position.Y else p.Y, p.Y) - 0.5
			make("WedgePart", props, "UnderpassWall", Vector3.new(2, p.Y + WING - low, WING), CFrame.lookAlong(foot + Vector3.new(0, (p.Y + WING + low) / 2, 0), out), C.concrete,
				Enum.Material.Concrete, u[1])
		end
	end
	-- The road's rails stop 2 short of them.
	for _, f in { city.Expressway, city.Touge } do
		for _, p in f:GetChildren() do
			if p.Name == "GuardRail" and p:GetAttribute("RoadId") == road.id then
				cutLength(p, function(q)
					local bestD, s = math.huge, 0
					for i = 2, #P do
						local d = flat(P[i] - P[i - 1])
						local t = math.clamp(flat(q - P[i - 1]):Dot(d) / d:Dot(d), 0, 1)
						local miss = flat(P[i - 1] + d * t - q).Magnitude
						if miss < bestD then
							bestD, s = miss, arc[i - 1] + d.Magnitude * t
						end
					end
					return s > s0 - WING - 2 and s < s1 + WING + 2
				end)
			end
		end
	end
	table.insert(report, ("%s: covered underpass %d long over %s, headroom %.1f to the roof, %.1f under the portal bands"):format(u[1], COVER, road.id, low,
		under - 6 - math.max(at(s0).Y, at(s1).Y)))
end

-- M2c: the centreline point of r nearest to p (horizontal): the point, its distance, and the road's direction there.
local function nearest(r: any, p: Vector3): (Vector3, number, Vector3)
	local best, at, dir = math.huge, p, Vector3.zAxis
	for i = 2, #r.points do
		local a, b = Vector3.new(table.unpack(r.points[i - 1])), Vector3.new(table.unpack(r.points[i]))
		local d = flat(b - a)
		local q = a:Lerp(b, math.clamp(flat(p - a):Dot(d) / math.max(d:Dot(d), 0.01), 0, 1))
		local miss = flat(q - p).Magnitude
		if miss < best then
			best, at, dir = miss, q, d.Unit
		end
	end
	return at, best, dir
end
local roadById: { [string]: any } = {}
for _, r in roads do
	roadById[r.id] = r
end

-- M2c: a portal face on each side of a bridge over a cut, from the deck's underside up. BuildRoads makes the walls and the deck.
for _, u in BRIDGES do
	if not mine(u[1]) then
		continue
	end
	local deck, road = roadById[u[2]], roadById[u[3]]
	local P = deck.points
	local mid = Vector3.new(table.unpack(P[math.ceil(#P / 2)]))
	local c, _, along = nearest(road, mid)
	local cross = Vector3.new(-along.Z, 0, along.X)
	local a, b = nearest(deck, c - cross * road.width / 2), nearest(deck, c + cross * road.width / 2)
	local way = (b - a).Unit
	for _, side in { -1, 1 } do
		local out = flat(way):Cross(Vector3.yAxis).Unit * side
		local x = 0 -- a deck with a bend: the band stands outside its widest point
		for _, q in P do
			local v = Vector3.new(table.unpack(q)) - a
			if v:Dot(way) > 0 and v:Dot(way) < (b - a).Magnitude then
				x = math.max(x, v:Dot(out))
			end
		end
		local at = (a + b) / 2 + out * (x + deck.width / 2 + 2)
		local face = CFrame.lookAlong(at - Vector3.new(0, 1, 0), out)
		face *= CFrame.Angles(0, 0, math.asin(way.Y) * math.sign(face.RightVector:Dot(way))) -- level across, sloping with the deck
		make("Part", props, "PortalBand", Vector3.new(road.width + 12, 6, 2), face, C.concrete, Enum.Material.Concrete, u[1])
		clearanceBoard(face * CFrame.new(-13, 0, -1.25), 36, u[4], C.cityBoard, C.white, u[1])
		clearanceBoard(face * CFrame.new(20, 0, -1.25), 24, "16 studs", YELLOW, C.black, u[1])
	end
	table.insert(report, ("%s: portal faces on %s over %s"):format(u[1], u[2], u[3]))
end

-- M2c: traffic lights (markers.signals), visual only: on every approach a pole on the left kerb and a stop line 6 before the junction.
-- M3a: a scramble crossing also gets zebra stripes over every arm and both diagonals; its stop lines stand behind the stripes.
local SCRAMBLE = { Ginmon_Crossing = true, Shinbaya_Scramble = true }
local SIGNAL_ROADS = { Shinbaya_Scramble = { "sb_027", "sb_035" } } -- data v4.17 leaves this signal's road list empty
local paved = include({ city.Roads, city.Expressway, city.Touge })
local function roadPaint(p: Vector3, dir: Vector3, size: Vector3, id: string, parent: Instance?) -- white paint on the road surface, its length along dir
	if id ~= "Scramble" and plazaOut(p) < 0 then
		return -- the square has its own markings
	end
	local h = workspace:Raycast(p + Vector3.new(0, 6, 0), Vector3.new(0, -14, 0), paved)
	if h then
		local look = (dir - h.Normal * dir:Dot(h.Normal)).Unit
		local line = make("Part", parent or props, "Paint", size, CFrame.lookAlong(h.Position, look, h.Normal) * CFrame.new(0, 0.025, 0), C.white, Enum.Material.SmoothPlastic, id)
		line.CanCollide, line.CanTouch, line.CanQuery, line.CastShadow = false, false, false, false
	end
end
for _, sg in markers.signals or {} do
	if not mine(sg.id) or (plaza and sg.id == "Shinbaya_Scramble") then -- M3c: the square below builds its own
		continue
	end
	if #sg.roads == 0 then
		sg = table.clone(sg)
		sg.roads = SIGNAL_ROADS[sg.id] or {}
	end
	local centre = Vector3.new(table.unpack(sg.pos))
	local poles = 0
	-- Walking out from the centre along r: the first point `gap` clear of the other roads, and the way out.
	local function approach(r: any, step: number, gap: number): (Vector3?, Vector3)
		local i, best = 1, math.huge
		for n, q in r.points do
			local d = flat(Vector3.new(table.unpack(q)) - centre).Magnitude
			if d < best then
				best, i = d, n
			end
		end
		local walked = 0
		while r.points[i + step] and walked < 160 do
			local a, b = Vector3.new(table.unpack(r.points[i])), Vector3.new(table.unpack(r.points[i + step]))
			local L = flat(b - a).Magnitude
			for t = 0, L, 1 do
				local p, out = a:Lerp(b, t / L), flat(b - a).Unit
				local right = Vector3.new(out.Z, 0, -out.X) -- as seen driving in
				local clear = true
				for _, oid in sg.roads do
					if oid ~= r.id then
						for _, x in { 0, -r.width / 2 } do
							local _, d = nearest(roadById[oid], p + right * x)
							clear = clear and d > roadById[oid].width / 2 + gap
						end
					end
				end
				if clear then
					return p, out
				end
			end
			walked += L
			i += step
		end
		return nil, Vector3.zero
	end
	for _, rid in sg.roads do
		local r = roadById[rid]
		for _, step in { -1, 1 } do
			local e = r.points[if step == 1 then #r.points else 1]
			if flat(Vector3.new(table.unpack(e)) - centre).Magnitude < 60 then -- the road starts here: no approach on this side
				continue
			end
			local p, out = approach(r, step, 6)
			if not p then
				continue
			end
			local right = Vector3.new(out.Z, 0, -out.X)
			local stop = if SCRAMBLE[sg.id] then approach(r, step, 17) else p
			if stop then
				roadPaint(stop - right * r.width / 4, -out, Vector3.new(r.width / 2 - 2, 0.05, 2), sg.id)
			end
			local band = if SCRAMBLE[sg.id] then approach(r, step, 8) else nil
			if band then
				for x = 4 - r.width / 2, r.width / 2 - 4, 6 do
					roadPaint(band + right * x, out, Vector3.new(3, 0.05, 10), sg.id)
				end
			end
			local base = CFrame.lookAlong(p - right * (r.width / 2 + 3.5), right) -- the arm reaches over the lanes
			make("Part", props, "SignalPole", Vector3.new(1, 21, 1), base * CFrame.new(0, 7.5, 0), C.steel, Enum.Material.Metal, sg.id)
			make("Part", props, "SignalArm", Vector3.new(0.6, 0.6, 10), base * CFrame.new(0, 17.5, -5), C.steel, Enum.Material.Metal, sg.id)
			local head = CFrame.lookAlong((base * CFrame.new(0, 14.2, -9)).Position, out)
			make("Part", props, "SignalHead", Vector3.new(2, 6, 2), head, C.black, Enum.Material.SmoothPlastic, sg.id)
			for j, col in { Color3.fromRGB(255, 50, 40), Color3.fromRGB(255, 180, 30), Color3.fromRGB(50, 230, 110) } do
				make("Part", props, "SignalLamp", Vector3.new(0.3, 1.5, 1.5), head * CFrame.new(0, 2 - (j - 1) * 2, -1.05) * CFrame.Angles(0, math.pi / 2, 0), col, Enum.Material.Neon,
					sg.id).Shape = Enum.PartType.Cylinder
			end
			poles += 1
		end
	end
	if SCRAMBLE[sg.id] then
		local A, B = roadById[sg.roads[1]], roadById[sg.roads[2]]
		local c, _, u = nearest(A, centre)
		local _, _, v = nearest(B, centre)
		for k, s in { 1, -1 } do -- corner to corner; the second diagonal leaves out where it crosses the first
			local half = u * B.width / 2 + v * s * A.width / 2
			for t = 8, 2 * half.Magnitude - 8, 6 do
				local at = t - half.Magnitude
				if k == 1 or math.abs(at) > 8 then
					roadPaint(c + half.Unit * at, half.Unit, Vector3.new(10, 0.05, 3), sg.id)
				end
			end
		end
	end
	table.insert(report, ("%s: %d signal poles"):format(sg.id, poles))
end

-- M3c: Shinbaya Scramble at life size (markers.scramble_plaza): one level slab, top at the centre's height, with zebra bands on its 4
-- sides and both diagonals, a stop line 6 outside it on every arm, a signal pole on each corner and street lights, all outside it.
-- The road parts inside it are cut (a BuildRoads rerun brings them back; run this again after). Nothing else stands inside it.
if plaza and mine("Scramble") then
	local c = Vector3.new(table.unpack(plaza.center))
	local H = plaza.size[1] / 2
	local folder = props:FindFirstChild("Scramble") or Instance.new("Folder")
	folder.Name = "Scramble"
	folder.Parent = props
	local op = OverlapParams.new()
	op.FilterType = Enum.RaycastFilterType.Include
	op.FilterDescendantsInstances = { city.Roads, city.Expressway, city.Touge }
	local cut = 0
	for _, p in workspace:GetPartBoundsInBox(CFrame.new(c), Vector3.new(2 * H + 100, 24, 2 * H + 100), op) do
		if not CollectionService:HasTag(p, ROAD_TAG) or p.Name == "Deck" or p.Name == "Pillar" or p.Name == "RoadStrip" or p.Name == "tunnel"
			or p.Parent == city.Roads:FindFirstChild("TunnelShell") then
			continue
		end
		if p:GetAttribute("Slab") or p.Name == "GuardRail" then
			local half = p.CFrame.RightVector * p.Size.X / 2 -- only where its whole width is inside: a skewed end leaves no gap at the edge
			if cutLength(p, function(q)
				return plazaOut(q + half) < 0 and plazaOut(q - half) < 0
			end) then
				cut += 1
			end
		elseif plazaOut(p.Position) < 0 then
			p:Destroy()
			cut += 1
		end
	end
	local slab = make("Part", city.Roads, "Plaza", Vector3.new(2 * H, THICK, 2 * H), CFrame.new(c - Vector3.new(0, THICK / 2, 0)), C.road, Enum.Material.Asphalt, "Scramble")
	slab:SetAttribute("Drive", true)
	local stripes = 0
	local function paint(at: Vector3, along: Vector3, size: Vector3) -- flat on the slab, size.Z along `along`
		local p = make("Part", folder, "Paint", size, CFrame.lookAlong(Vector3.new(c.X + at.X, c.Y + 0.025, c.Z + at.Z), along), C.white, Enum.Material.SmoothPlastic, "Scramble")
		p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = false, false, false, false
		stripes += 1
	end
	local X, Z = Vector3.new(1, 0, 0), Vector3.new(0, 0, 1)
	for _, s in { -1, 1 } do -- a band 16 deep along each side: stripes 4 wide, gaps 4, the corners left plain
		for t = -H + 18, H - 18, 8 do
			paint(Vector3.new(t, 0, s * (H - 8)), Z, Vector3.new(4, 0.05, 16))
			paint(Vector3.new(s * (H - 8), 0, t), X, Vector3.new(4, 0.05, 16))
		end
	end
	for k, u in { Vector3.new(1, 0, 1).Unit, Vector3.new(1, 0, -1).Unit } do -- corner to corner; the second leaves out where it crosses the first
		local L = (H - 16) * math.sqrt(2)
		for t = -L + 12, L - 12, 8 do
			if k == 1 or math.abs(t) > 12 then
				paint(u * t, u, Vector3.new(16, 0.05, 4))
			end
		end
	end
	-- Arms: where a ground road's centreline leaves the square. A stop line on the way in, 6 outside it.
	local arms = {}
	for _, r in roads do
		if r.mode ~= "ground" then
			continue
		end
		for i = 2, #r.points do
			local a, b = Vector3.new(table.unpack(r.points[i - 1])), Vector3.new(table.unpack(r.points[i]))
			local da, db = plazaOut(a), plazaOut(b)
			if (da < 0) ~= (db < 0) then
				local e = a:Lerp(b, da / (da - db))
				local out = flat(if da < 0 then b - a else a - b).Unit
				local right = Vector3.new(out.Z, 0, -out.X) -- as seen driving in
				roadPaint(e + out * 7 - right * r.width / 4, -out, Vector3.new(r.width / 2 - 2, 0.05, 2), "Scramble", folder)
				table.insert(arms, ("%s %.0f,%.0f"):format(r.id, e.X, e.Z))
			end
		end
	end
	-- On the ground beside the square: a spot clear of roads and pillars, and the height of the ground there.
	local clearOp = OverlapParams.new()
	clearOp.FilterType = Enum.RaycastFilterType.Include
	clearOp.FilterDescendantsInstances = { city.Roads, city.Expressway, city.Touge }
	local function spot(p: Vector3): number?
		for _, q in workspace:GetPartBoundsInBox(CFrame.new(p.X, c.Y + 10, p.Z), Vector3.new(3, 40, 3), clearOp) do
			if q.Name ~= "Pavement" and q.Name ~= "StreetKerb" then
				return nil
			end
		end
		local h = workspace:Raycast(Vector3.new(p.X, c.Y + 30, p.Z), Vector3.new(0, -60, 0), include({ workspace.Terrain, props }))
		return h and h.Position.Y
	end
	local poles, lights = 0, 0
	for _, sx in { -1, 1 } do
		for _, sz in { -1, 1 } do
			-- M3d: a corner a road runs past (sb_029 at the south-west) moves out along the square's edge to the first clear spot
			local at, y = c + Vector3.new(sx * (H + 4), 0, sz * (H + 4)), nil
			for k = 0, 80, 2 do
				for _, q in { c + Vector3.new(sx * (H + 4 + k), 0, sz * (H + 4)), c + Vector3.new(sx * (H + 4), 0, sz * (H + 4 + k)) } do
					y = y or spot(q)
					if y then
						at = q
						break
					end
				end
				if y then
					break
				end
			end
			y = y or c.Y
			local base = CFrame.new(at.X, y, at.Z)
			make("Part", folder, "SignalPole", Vector3.new(1, 21, 1), base * CFrame.new(0, 10.5, 0), C.steel, Enum.Material.Metal, "Scramble")
			for _, d in { Vector3.new(sx, 0, 0), Vector3.new(0, 0, sz) } do -- car heads face the traffic coming in on the two arms beside this corner
				local head = CFrame.lookAlong(at + Vector3.new(0, y - at.Y + 15, 0) + d * 1.5, d)
				make("Part", folder, "SignalHead", Vector3.new(2, 6, 2), head, C.black, Enum.Material.SmoothPlastic, "Scramble")
				for j, col in { Color3.fromRGB(255, 50, 40), Color3.fromRGB(255, 180, 30), Color3.fromRGB(50, 230, 110) } do
					make("Part", folder, "SignalLamp", Vector3.new(0.3, 1.5, 1.5), head * CFrame.new(0, 2 - (j - 1) * 2, -1.05) * CFrame.Angles(0, math.pi / 2, 0), col, Enum.Material.Neon,
						"Scramble").Shape = Enum.PartType.Cylinder
				end
			end
			local ped = CFrame.lookAlong(at + Vector3.new(0, y - at.Y + 8, 0) - Vector3.new(sx, 0, 0) * 1, -Vector3.new(sx, 0, 0)) -- across the side
			make("Part", folder, "PedHead", Vector3.new(1.5, 3, 1.2), ped, C.black, Enum.Material.SmoothPlastic, "Scramble")
			make("Part", folder, "PedLamp", Vector3.new(1, 1, 0.1), ped * CFrame.new(0, 0.6, -0.62), Color3.fromRGB(255, 50, 40), Enum.Material.Neon, "Scramble")
			make("Part", folder, "PedLamp", Vector3.new(1, 1, 0.1), ped * CFrame.new(0, -0.6, -0.62), Color3.fromRGB(50, 230, 110), Enum.Material.Neon, "Scramble")
			poles += 1
		end
	end
	for _, side in { X, -X, Z, -Z } do -- street lights, 4 studs outside each side, where the ground is clear
		local along = Vector3.new(side.Z, 0, side.X)
		for _, t in { -80, -50, 50, 80 } do
			local at = c + side * (H + 4) + along * t
			local y = spot(at)
			if y then
				local base = CFrame.lookAlong(Vector3.new(at.X, y, at.Z), -side)
				make("Part", folder, "LampPost", Vector3.new(0.8, 18, 0.8), base * CFrame.new(0, 9, 0), C.steel, Enum.Material.Metal, "Scramble")
				make("Part", folder, "LampArm", Vector3.new(0.4, 0.4, 2.5), base * CFrame.new(0, 17.8, -1.25), C.steel, Enum.Material.Metal, "Scramble")
				local lamp = make("Part", folder, "Lamp", Vector3.new(1.2, 0.5, 2), base * CFrame.new(0, 17.4, -2.5), Color3.fromRGB(255, 240, 210), Enum.Material.Neon, "Scramble")
				local l = Instance.new("SpotLight")
				l.Face, l.Angle, l.Range, l.Brightness = Enum.NormalId.Bottom, 120, 45, 3
				l.Parent = lamp
				lights += 1
			end
		end
	end
	-- Ground over the slab: cleared from just below its top, a little deeper and wider each pass.
	local left = 0
	for pass = 0, 5 do
		task.wait(0.5)
		local spots = {}
		for x = -H + 2, H - 2, 4 do
			for z = -H + 2, H - 2, 4 do
				local top = Vector3.new(c.X + x, c.Y, c.Z + z)
				if workspace:Raycast(top + Vector3.new(0, 12, 0), Vector3.new(0, -11.97, 0), onTerrain) then
					table.insert(spots, top)
				end
			end
		end
		left = #spots
		if left == 0 or pass == 5 then
			break
		end
		for _, top in spots do
			workspace.Terrain:FillBlock(CFrame.new(top + Vector3.new(0, (10 - pass * 0.8) / 2, 0)), Vector3.new(4 + pass, 10 + pass * 0.8, 4 + pass), Enum.Material.Air)
		end
	end
	table.insert(report, ("Scramble: slab top %.2f, road parts cut %d, %d markings, arms %s, %d signal poles, %d street lights, spots with ground over the slab %d")
		:format(slab.Position.Y + THICK / 2, cut, stripes, table.concat(arms, "; "), poles, lights, left))
end

-- M3a: Ginmon's 28-wide streets (gm_*): a kerb and pavement on both sides, PAVEMENT wide and KERB high, open at every other road, and
-- stop lines where they enter a wider road. Akane Street also stops at the streets it crosses.
-- M3b: the same for every Shinbaya street (sb_*), whose stop lines stand where it meets a wider road. Town_Kerbs: a kerb alone along the
-- stretches inside a street zone of the other town roads that had guard rails there (BuildRoads now puts none inside a town).
local PAVEMENT, KERB = 6, 0.4
local function inStreetZone(p: Vector3): boolean
	for _, b in streetBoxes do
		if p.X >= b[1] and p.X <= b[3] and p.Z >= b[2] and p.Z <= b[4] then
			return true
		end
	end
	return false
end
local bbox = {}
for _, r in roads do
	local b = { math.huge, -math.huge, math.huge, -math.huge }
	for _, q in r.points do
		b = { math.min(b[1], q[1]), math.max(b[2], q[1]), math.min(b[3], q[3]), math.max(b[4], q[3]) }
	end
	bbox[r] = b
end
local function boxesMeet(r: any, o: any, m: number): boolean
	local a, b = bbox[r], bbox[o]
	return a[1] - m <= b[2] and b[1] - m <= a[2] and a[3] - m <= b[4] and b[3] - m <= a[4]
end
local beside = include({ city.Roads, city.Expressway, city.Touge, city.Plots }) -- paving, pads or a driveway beside the edge: no kerb
local STREETS = {
	{ id = "Ginmon_Streets", pick = function(r: any): boolean
		return r.id:match("^gm_") ~= nil
	end },
	{ id = "Shinbaya_Streets", pick = function(r: any): boolean
		return r.id:match("^sb_") ~= nil
	end },
	{ id = "Town_Kerbs", kerbOnly = true, pick = function(r: any): boolean
		if r.mode ~= "ground" or r.builder or r.id:match("^gm_") or r.id:match("^sb_") or r.cls == "local" or r.cls == "alley" or r.cls == "ramp" or r.cls == "highway" then
			return false
		end
		for _, q in r.points do
			if inStreetZone(Vector3.new(q[1], 0, q[3])) then
				return true
			end
		end
		return false
	end },
}
for _, grp in STREETS do
	if not mine(grp.id) then
		continue
	end
	local ID = grp.id
	local pavedStuds, lines = 0, 0
	local pavements = {}
	for _, r in roads do
		if not grp.pick(r) then
			continue
		end
		local S: { { p: Vector3, d: Vector3 } } = {} -- the centreline, every stud
		local pts = r.points
		if r.closed then
			pts = table.clone(pts)
			table.insert(pts, pts[1])
		end
		for i = 2, #pts do
			local a, b = Vector3.new(table.unpack(pts[i - 1])), Vector3.new(table.unpack(pts[i]))
			local L = flat(b - a).Magnitude
			for t = 0, L - 0.5 do
				table.insert(S, { p = a:Lerp(b, t / L), d = flat(b - a).Unit })
			end
		end
		local yields = {} -- the roads this one gives way to
		for _, o in if grp.kerbOnly then {} else roads do
			local gives = if ID == "Ginmon_Streets" then o.cls ~= "alley" or r.id == "gm_akane" else o.width > r.width
			if o ~= r and o.mode == "ground" and gives and boxesMeet(r, o, o.width / 2 + 8) then
				for k = 1, #S, 8 do
					if not yields[o.id] and select(2, nearest(o, S[k].p)) < o.width / 2 + 8 then
						yields[o.id] = o
					end
				end
			end
		end
		local function gap(p: Vector3): number -- to the edge of the nearest of those
			local g = math.huge
			for _, o in yields do
				local _, d = nearest(o, p)
				g = math.min(g, d - o.width / 2)
			end
			return g
		end
		for k = 2, if grp.kerbOnly then 0 else #S do
			local g0, g1 = gap(S[k - 1].p), gap(S[k].p)
			if (g0 > 4) ~= (g1 > 4) then
				local dir = if g1 < g0 then S[k].d else -S[k].d -- driving in, on the left
				roadPaint(S[k].p - Vector3.new(-dir.Z, 0, dir.X) * r.width / 4, dir, Vector3.new(r.width / 2 - 2, 0.05, 1.5), ID)
				lines += 1
			end
		end
		for _, side in { -1, 1 } do
			local edge: { Vector3? } = {} -- the kerb line's foot, nil where it stays open
			for k, s in S do
				local out = Vector3.new(-s.d.Z, 0, s.d.X) * side
				local at = s.p + out * (r.width / 2)
				local open = gap(s.p + out * (r.width / 2 + PAVEMENT / 2)) < (if r.id == "gm_akane" then PAVEMENT + 0.1 else 0.5)
					or (grp.kerbOnly and not inStreetZone(at)) or plazaOut(at) < 0
				for _, x in if open then {} else { 0.5, 3, 5.5 } do
					open = open or workspace:Raycast(at + out * x + Vector3.new(0, 4, 0), Vector3.new(0, -8, 0), if ID == "Ginmon_Streets" then paved else beside) ~= nil
				end
				local h = workspace:Raycast(at - out + Vector3.new(0, 4, 0), Vector3.new(0, -8, 0), paved)
				edge[k] = if h and not open then Vector3.new(at.X, h.Position.Y, at.Z) else nil
			end
			local a = 1
			while a < #S do
				local from = edge[a]
				if not from or not edge[a + 1] then
					a += 1
					continue
				end
				local b = a + 1
				while b < #S and b - a < 100 and edge[b + 1] do -- one straight piece while the kerb line stays within 0.12
					local to, fits = edge[b + 1] :: Vector3, true
					for m = a + 1, b do
						fits = fits and (from:Lerp(to, (m - a) / (b + 1 - a)) - (edge[m] :: Vector3)).Magnitude < 0.12
					end
					if not fits then
						break
					end
					b += 1
				end
				local to = edge[b] :: Vector3
				local cf = CFrame.lookAt((from + to) / 2, to)
				local x = if cf.RightVector:Dot(Vector3.new(-S[a].d.Z, 0, S[a].d.X) * side) > 0 then 1 else -1
				local len = (to - from).Magnitude + 0.04
				make("Part", props, "StreetKerb", Vector3.new(1, 2, len), cf * CFrame.new(x * 0.5, KERB - 1, 0), C.concrete, Enum.Material.Concrete, ID)
				-- M3c: a 45-degree bevel on the road side, so a car that clips the kerb rides up it instead of hanging on its edge
				local outward = cf.RightVector * x
				make("WedgePart", props, "KerbBevel", Vector3.new(len, KERB, KERB), CFrame.fromMatrix((cf * CFrame.new(0, KERB / 2 - 0.01, 0)).Position - outward * (KERB / 2),
					cf.UpVector:Cross(outward), cf.UpVector, outward), C.concrete, Enum.Material.Concrete, ID)
				if not grp.kerbOnly then
					table.insert(pavements, make("Part", props, "Pavement", Vector3.new(PAVEMENT - 1, 2, len), cf * CFrame.new(x * (1 + (PAVEMENT - 1) / 2), KERB - 1, 0), C.pavement, Enum.Material.Pavement, ID))
				end
				pavedStuds += len
				a = b
			end
		end
	end
	-- Ground standing over a pavement, also when SURFACE_ONLY: cleared from just below its top (drawn ground stands up to 2 over its fill, so the last passes go 3 down). Every
	-- pass cuts a little deeper and wider, as the same cut twice empties a voxel no further.
	local left = 0
	for pass = 0, 5 do
		task.wait(0.5) -- terrain raycasts see an edit only after a frame
		local spots = {}
		for _, p in pavements do
			for z = 0.5, p.Size.Z - 0.5, 3 do
				for _, x in { -2, 0, 2 } do
					local top = p.CFrame * CFrame.new(x, p.Size.Y / 2, z - p.Size.Z / 2)
					if workspace:Raycast(top.Position + Vector3.new(0, 12, 0), Vector3.new(0, -11.97, 0), onTerrain) then
						table.insert(spots, top)
					end
				end
			end
		end
		left = #spots
		if left == 0 or pass == 5 then
			break
		end
		for _, top in spots do
			workspace.Terrain:FillBlock(top * CFrame.new(0, (10 - pass * 0.8) / 2, 0), Vector3.new(4 + pass, 10 + pass * 0.8, 4 + pass), Enum.Material.Air)
		end
	end
	table.insert(report, ("%s: %s %.0f studs, %d stop lines, spots with ground over the pavement %d"):format(ID, if grp.kerbOnly then "kerb" else "pavement", pavedStuds, lines, left))
end

-- M2d: ramp direction signs: one at each end of each ramp, beside the road the ramp leaves or joins, on the ramp's side, facing the
-- traffic that can turn into it. On a deck the post stands on the deck's edge.
local RAMP_SIGNS = { -- ramp, the road at its start and the text there, the road at its end and the text there
	{ "IC1", "ic1_ramp", "spur", "→ Mt Hakuren", "kagero_pass", "↓ Shinbaya" },
	{ "IC2", "ic2_n", "central_ave", "↑ Ring North · Kagero Pass", "ring", "Central Ave · Ginmon" },
	{ "IC2", "ic2_s", "central_ave", "↓ Ring South · Beach", "ring", "Central Ave · Ginmon" },
	{ "IC3", "ic3_n", "minato_link", "↑ Mt Hakuren · Kirigaoka", "east_hwy_n", "Shinbaya · Docks" },
	{ "IC3", "ic3_s", "minato_link", "↓ Kaiko Bridge · Yuhi Beach", "east_hwy_n", "Shinbaya · Docks" },
	{ "U3", "u3_nw", "market_st", "Tekko · Nagamichi →", "sakura_coast", "Market St · Ginmon" },
	{ "U3", "u3_ne", "market_st", "← Docks · Kaiko", "sakura_coast", "Market St · Ginmon" },
	{ "U3", "u3_sw", "market_st_2", "← Tekko · Nagamichi", "sakura_coast", "Market St · Yuhi Beach" },
	{ "U3", "u3_se", "market_st_2", "Docks · Kaiko →", "sakura_coast", "Market St · Yuhi Beach" },
}
local signOp = OverlapParams.new()
signOp.FilterType = Enum.RaycastFilterType.Include
signOp.FilterDescendantsInstances = { city.Roads, city.Expressway, city.Touge, props }
for _, g in RAMP_SIGNS do
	if not mine(g[1]) then
		continue
	end
	local P = {}
	for k, q in roadById[g[2]].points do
		P[k] = Vector3.new(table.unpack(q))
	end
	for _, e in { { P[1], P[8], g[3], g[4] }, { P[#P], P[#P - 7], g[5], g[6] } } do
		local host = roadById[e[3]]
		local deck = host.mode == "elevated"
		local at, _, dir = nearest(host, e[1])
		local away = flat(e[2] - e[1]).Unit
		-- The way the traffic goes that can turn in; square to the ramp: the way that comes from the road's longer part.
		local travel = if dir:Dot(away) < 0 then -dir else dir
		if math.abs(dir:Dot(away)) < 0.3 then
			local a, b = Vector3.new(table.unpack(host.points[1])), Vector3.new(table.unpack(host.points[#host.points]))
			travel = if flat(a - at).Magnitude > flat(b - at).Magnitude then dir else -dir
		end
		local right = Vector3.new(-travel.Z, 0, travel.X)
		local side = if right:Dot(e[2] - e[1]) > 0 then 1 else -1
		local placed = false
		for _, back in { 40, 60, 80, 100, 120, 20, 0, -20, -40, -60 } do
			for out = 13, if deck then 13 else 45, 4 do
				if placed then
					break
				end
				local c, _, d = nearest(host, at - travel * back)
				d = if d:Dot(travel) < 0 then -d else d
				local p = c + Vector3.new(-d.Z, 0, d.X) * side * (host.width / 2 + out)
				if #workspace:GetPartBoundsInBox(CFrame.lookAlong(p + Vector3.new(0, 6, 0), d), Vector3.new(23, 30, 4), signOp) == 0 then
					placed = true
					local h = workspace:Raycast(p + Vector3.new(0, 30, 0), Vector3.new(0, -80, 0), onTerrain)
					local y = if deck or not h then c.Y else math.max(h.Position.Y, c.Y - 6)
					local base = CFrame.lookAlong(Vector3.new(p.X, y, p.Z), -d) -- its front faces the driver
					local post = if deck then side * 11.5 else 0 -- beside the deck's wall
					make("Part", props, "SignPost", Vector3.new(1, 17, 1), base * CFrame.new(post, 4.5, 0), C.steel, Enum.Material.Metal, g[1])
					clearanceBoard(base * CFrame.new(0, 12, -0.75), 22, e[4], C.hwyBoard, C.white, g[1], "SignBoard")
				end
			end
		end
		table.insert(report, ("%s: sign %s on %s %s"):format(g[1], g[2], e[3], if placed then "placed" else "HAS NO CLEAR SPOT"))
	end
end

-- M3d: kerb bevels at a corner. Two kerb pieces that meet at an angle overlap, so each bevel's end ran past the other's sloped face
-- into the road. Every bevel (the whole map) is trimmed at such an end by KERB * tan(angle / 2), so the pair meets like a mitre.
do
	local bevels = {}
	for _, p in city.JunctionProps:GetDescendants() do
		if p.Name == "KerbBevel" then
			table.insert(bevels, p) -- (one already trimmed, attribute Mitred, keeps its trim)
		end
	end
	local op = OverlapParams.new()
	op.FilterType = Enum.RaycastFilterType.Include
	op.FilterDescendantsInstances = bevels
	local cut: { [BasePart]: { number } } = {} -- bevel -> trim at its +X end, at its -X end
	for _, b in bevels do
		for _, o in workspace:GetPartsInPart(b, op) do
			local c = math.abs(o.CFrame.RightVector:Dot(b.CFrame.RightVector))
			if o ~= b and c < 0.996 and not b:GetAttribute("Mitred") then
				local d = KERB * math.tan(math.acos(c) / 2) + 0.02
				local plus = (b.Position + b.CFrame.RightVector * b.Size.X / 2 - o.Position).Magnitude < (b.Position - b.CFrame.RightVector * b.Size.X / 2 - o.Position).Magnitude
				cut[b] = cut[b] or { 0, 0 }
				local i = if plus then 1 else 2
				cut[b][i] = math.max(cut[b][i], d)
			end
		end
	end
	local trimmed = 0
	for b, t in cut do
		if b.Size.X > t[1] + t[2] + 0.1 then
			b.CFrame = b.CFrame * CFrame.new((t[2] - t[1]) / 2, 0, 0)
			b.Size = Vector3.new(b.Size.X - t[1] - t[2], b.Size.Y, b.Size.Z)
			b:SetAttribute("Mitred", true)
			trimmed += 1
		end
	end
	table.insert(report, ("Kerb bevels: %d of %d trimmed at a corner"):format(trimmed, #bevels))
end

local counts = {}
for _, n in { "Roads", "Expressway", "Touge", "JunctionProps" } do
	table.insert(counts, n .. " " .. #city[n]:GetChildren())
end
local msg = "BuildJunctions\n" .. table.concat(report, "\n") .. "\n" .. table.concat(counts, ", ")
print(msg)
_G.MapV2Junctions = built -- for the gate checks
return msg

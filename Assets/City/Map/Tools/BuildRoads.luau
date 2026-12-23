--!strict
-- Map v2 road builder (stage M1). Brief: Assets/City/Map/MAP_BRIEF.md §4 and M1 step 3.
-- Run in EDIT mode in CarGame_MapV2 (place 101347881120570), after the terrain import.
-- Reads ServerStorage.MapV2Data.Part1..n (roads.json split into StringValues). It removes only parts tagged
-- MapV2Road (plus its own TunnelShell folder) and builds them again. Run it ONCE on freshly imported terrain:
-- re-running on built terrain erodes tunnel cover (open cuts carve up to the surface, so more of the tunnel reads
-- as open next time).
-- SURFACE_ONLY = true (M2b2) is the safe rerun: it rebuilds slabs, joints, deck walls and rails, writes no terrain, and
-- leaves the parts whose shape depends on the untouched ground (KEEP) as they are.
assert(game.PlaceId == 101347881120570, "BuildRoads: wrong place, only CarGame_MapV2 (101347881120570)")

local CollectionService = game:GetService("CollectionService")
local HttpService = game:GetService("HttpService")
local ServerStorage = game:GetService("ServerStorage")
local TAG = "MapV2Road"

-- Data
local chunks = {}
local dataFolder = ServerStorage:WaitForChild("MapV2Data")
for i = 1, #dataFolder:GetChildren() do
	local v = dataFolder:FindFirstChild("Part" .. i)
	if not v then
		break
	end
	table.insert(chunks, (v :: StringValue).Value)
end
local roadData = HttpService:JSONDecode(table.concat(chunks))
-- M3e: links of data v4.20 that lie inside other streets (their middle within 4.1 studs of one, kg_135 7.9; kg_128 and kg_134 have no length). Built as
-- roads of their own they fought over the same junctions and left ledges up to 15 high. Empty this when the data drops them.
local INSIDE = "" -- emptied: data v4.21 no longer has these links
-- { first, last } point kept: the rest runs back over the road itself (kg_006: along on top of kg_000). A fold left spikes up to 7 high.
local KEEP = {} :: { [string]: { number } } -- emptied: data v4.21 has the roads already cut
local roads = {}
for _, r in roadData.roads do
	if r.builder ~= "kirigaoka" and not INSIDE:find(r.id, 1, true) then -- M3g: those are BuildKirigaoka.luau's
		local keep = KEEP[r.id]
		if keep then
			local last = if keep[2] < 0 then #r.points + 1 + keep[2] else keep[2]
			r.points = table.move(r.points, keep[1], last, 1, {})
		end
		table.insert(roads, r)
	end
end
local streetBoxes = roadData.meta.street_zones.boxes -- town street grids: no guard rails inside them (M3b)
local function isStreet(p: Vector3): boolean
	for _, b in streetBoxes do
		if p.X >= b[1] and p.X <= b[3] and p.Z >= b[2] and p.Z <= b[4] then
			return true
		end
	end
	return false
end
local markerChunks = {}
while dataFolder:FindFirstChild("Markers" .. #markerChunks + 1) do
	table.insert(markerChunks, (dataFolder["Markers" .. #markerChunks + 1] :: StringValue).Value)
end
local deadEnds = HttpService:JSONDecode(table.concat(markerChunks)).dead_ends or {}
local plaza = HttpService:JSONDecode(table.concat(markerChunks)).scramble_plaza -- M3c: a level square, no pillar within 6 of it
-- M3d: the Scramble Ring (scr_ring) is built by BuildScrambleRing.luau: one flush deck with its balcony, railings and pillars.
if HttpService:JSONDecode(table.concat(markerChunks)).scramble_ring then
	for i = #roads, 1, -1 do
		if roads[i].id == "scr_ring" then
			table.remove(roads, i)
		end
	end
end

-- Settings (brief §2 / M1 step 3)
local SURFACE_ONLY = true -- false only once, on freshly imported terrain
local KEEP = { TunnelWall = true, TunnelShoulder = true, TunnelRoof = true, PortalFace = true, Pillar = true, Pier = true, Tower = true, Abutment = true,
	Kerb = true, OsmBarrier = true, OsmSign = true, WallRail = true }
-- M2d: a partial rebuild. With road ids in ONLY, just their parts (rails, walls, pillars and wedges too, KEEP or not) are deleted and
-- built again; everything else stays. Terrain is then written only inside GROUND_BOXES { x0, x1, z0, z1 }, with the rules of a full run.
-- BuildJunctions has the same switch (ONLY), run it after. Empty: the whole map.
local ONLY: { string } = {}
-- M3e: Kirigaoka (around the box of the v4.20 terrain patch)
local GROUND_BOXES = { { 500, 4500, -2800, -400 } }
-- M3b: with ONLY set, the roads in RAILS_OF get just their guard rails built again (surfaces stay), and the elevated roads in
-- PILLARS_OF just their pillars inside GROUND_BOXES (decks stay).
local RAILS_OF: { string } = {}
local PILLARS_OF: { string } = {}
local PARTIAL = #ONLY > 0
local THICK = 2 -- ground and tunnel slabs
local DECK_THICK = 4 -- elevated and bridge decks
local OVERLAP = 4 -- two slabs at the same grade overlap by this much at their joint; any other joint is exact
local LAP = 0.05 -- "exact" ends still reach this far over the joint, or a hairline crack stays open (a 5% kink lifts it 0.0025)
local SAME_GRADE = 0.001
local FLUSH = 0.04 -- slabs whose planes differ by more than this along their joint get a wedge surface between them
local MAX_LEN = 2000 -- Roblox part limit is 2048
local TUNNEL_RUN = 64 -- tunnel slabs at most this long, so roof/open cut is decided locally
local MAX_TURN = math.rad(1) -- merge steps while the heading stays within 1°
local MAX_SIDE, MAX_UP = 0.5, 0.05 -- merged slab may miss a JSON point by at most this much (studs)
local PILLAR_EVERY = 150
local PIER_EVERY = 200 -- bridge piers (not kaiko_bridge, which has towers)
local TUNNEL_CLEAR = 24
local WALL_FACE = 3 -- a tunnel's walls stand this far outside the road's edge, inner face
local WALL_THICK = 4
local WALL_STEP = 4 -- their top line has a point every 4 studs
local WALL_SLOPE = 0.12 -- and rises or falls by at most this much per stud (NEXT.md allows 0.25; less looks calmer)
local WALL_END = 12 -- and runs down to the ground over the last 12
local MIN_COVER = 5 -- less terrain than this above the tunnel roof → open cut
local RAIL_DROP = 6
local SAME_LEVEL = 3 -- roads within this height of each other meet at a junction
local ALONGSIDE = 6 -- a road that joins another at a shallow angle meets its edge where it is up to this much higher or lower
local NEAR_DY = 15 -- rails and deck walls only make way for roads within this height
local RAIL_GAP = 12 -- rails stop this far beyond another road's edge, so junction mouths stay open
local RAMP_GAP = 8 -- ... where a ramp is one of the two (M2d)
local TUNNEL_GAP = 8 -- ... but run up to a tunnel's retaining wall (its outer face is 7 out)
local PUSH = 40 -- a rail that would stand on paving moves out past it, at most this far
local RAIL_LEN = 60
local FOOT_WALL = 8 -- deck side walls start this far from where a deck meets a ground road
local MOUTH_BLEND = 40 -- a cut end's banking is spread over this many studs of the yielding road
local RIDE = 0.025 -- ... and its height and grade correction over as many as keep the added grade change per 16 studs under this
local MOUTH_REACH = 120 -- at most
local SKIRT, BLEND = 12, 24 -- terrain at road-edge height beside ground roads, then a slope down to the natural ground
local TOUGE = { pass = true, skyline = true, exit = true, hillclimb = true }
-- Junction tops: higher class sits 0.02 higher per rank (highway > pass/Skyline > arterial > connector > local/alley).
local RANK = { ["local"] = 0, alley = 0, connector = 1, circuit = 1, arterial = 2, pass = 3, skyline = 3, exit = 3, hillclimb = 3, ramp = 3, highway = 4, elevated = 4 }

-- M2c: where a road dips under a bridge (U3, U7), its cut gets retaining walls like an open tunnel's. axis: the coordinate from..to
-- is on; bridge: the deck over it.
type Cut = { axis: string, from: number, to: number, bridge: string }
local CUTS: { [string]: Cut } = {
	sakura_coast = { axis = "X", from = -1330, to = -560, bridge = "market_st_br1" },
	beach_rd = { axis = "Z", from = 3640, to = 4300, bridge = "sakura_coast_br1" },
}
local CUT_FACE = 0.3 -- their inner face, outside the road's edge: where a guard rail would stand
local CUT_LEVEL = 45 -- the wall is as high as the highest ground within this many studs (the strip to the slip ramps)
local CUT_RAIL = 6 -- a wall at least this high carries a rail
local WALL_OVER = if PARTIAL then 0.3 else 1 -- an open cut's wall stands this far over the ground behind; built ground is already filled to 0.3 under it
-- M2d: two mouths where a wedge strip missed a crest; within 40 studs of them strips are at most 4 long.
local FINE = { { -2364, -3067 }, { -1020, -590 } } -- torii_lane / shrine_rd_2, kita_2 / market_st
local GORE = 60 -- two decks that part stay joined over this many studs
-- Dips left behind a tunnel wall that the bank filling misses: x from..to, z from..to, height at the first and last x.
local DIPS = { { x0 = -1914, x1 = -1880, z0 = -1154.5, z1 = -1146.5, y0 = 51.75, y1 = 52.15 } } -- Kurogane, M2b3

local C = {
	road = Color3.fromRGB(28, 28, 32),
	deck = Color3.fromRGB(70, 70, 76),
	concrete = Color3.fromRGB(150, 150, 150),
	rail = Color3.fromRGB(150, 150, 150),
}

local picked: { [string]: boolean }, railsOf: { [string]: boolean }, pillarsOf: { [string]: boolean } = {}, {}, {}
for _, id in ONLY do
	picked[id] = true
end
for _, id in RAILS_OF do
	railsOf[id] = true
end
for _, id in PILLARS_OF do
	pillarsOf[id] = true
end
local deckWalls: { [string]: boolean } = {} -- partial: decks a picked ramp joins get their side walls again (the openings move with the ramp)
for _, r in if PARTIAL then roads else {} do
	for _, ramp in if r.mode == "elevated" and not picked[r.id] then roads else {} do
		for _, e in if ramp.cls == "ramp" and picked[ramp.id] then { ramp.points[1], ramp.points[#ramp.points] } else {} do
			for _, q in r.points do
				deckWalls[r.id] = deckWalls[r.id] or ((q[1] - e[1]) ^ 2 + (q[3] - e[3]) ^ 2 < 900 and math.abs(q[2] - e[2]) < 3)
			end
		end
	end
end
local function works(id: string, name: string): boolean -- does this run make this part?
	if PARTIAL then
		return picked[id] or (deckWalls[id] and name == "DeckWall") or (railsOf[id] and name == "GuardRail")
	end
	return not (SURFACE_ONLY and KEEP[name])
end
local function inGround(p: Vector3, reach: number?): boolean -- may this run write terrain here?
	for _, b in if PARTIAL then GROUND_BOXES else {} do
		local m = reach or 0
		if p.X >= b[1] - m and p.X <= b[2] + m and p.Z >= b[3] - m and p.Z <= b[4] + m then
			return true
		end
	end
	return not PARTIAL
end

-- Clear the previous build
local lastStrip = 0
for _, p in CollectionService:GetTagged(TAG) do
	if works(p:GetAttribute("RoadId"), p.Name) or (PARTIAL and p.Name == "Pillar" and pillarsOf[p:GetAttribute("RoadId")] and inGround(p.Position)) then
		p:Destroy()
	elseif PARTIAL then
		lastStrip = math.max(lastStrip, p:GetAttribute("Strip") or 0)
	end
end
-- What the ramp data (v4.16) still misses by more than one stud: ic3_s is about 1 above East Hwy at that road's edge. Only Y changes.
-- A knot is { s along the road, height, grade }; between knots the height is a cubic.
do
	local byId = {}
	for _, r in roads do
		byId[r.id] = r
	end
	local function arcs(r: any): { number }
		local a = { 0 }
		for i = 2, #r.points do
			a[i] = a[i - 1] + math.sqrt((r.points[i][1] - r.points[i - 1][1]) ^ 2 + (r.points[i][3] - r.points[i - 1][3]) ^ 2)
		end
		return a
	end
	local function heightOf(id: string, x: number, z: number): (number, number)
		local best, y = math.huge, 0
		local P = byId[id].points
		for i = 2, #P do
			local a, b = P[i - 1], P[i]
			local dx, dz = b[1] - a[1], b[3] - a[3]
			local t = math.clamp(((x - a[1]) * dx + (z - a[3]) * dz) / math.max(dx * dx + dz * dz, 0.01), 0, 1)
			local d = math.sqrt((a[1] + dx * t - x) ^ 2 + (a[3] + dz * t - z) ^ 2)
			if d < best then
				best, y = d, a[2] + (b[2] - a[2]) * t
			end
		end
		return y, best
	end
	local function profile(id: string, knots: { { number } }, first: string?, last: string?)
		-- before the first knot the road lies on `first`, after the last one on `last`
		local r = byId[id]
		for i, s in arcs(r) do
			local p = r.points[i]
			if s <= knots[1][1] then
				p[2] = if first then (heightOf(first, p[1], p[3])) else knots[1][2]
			elseif s >= knots[#knots][1] then
				p[2] = if last then (heightOf(last, p[1], p[3])) else knots[#knots][2]
			else
				local k = 1
				while s > knots[k + 1][1] do
					k += 1
				end
				local a, b = knots[k], knots[k + 1]
				local L = b[1] - a[1]
				local t = (s - a[1]) / L
				p[2] = a[2] * (1 + 2 * t) * (1 - t) ^ 2 + b[2] * t * t * (3 - 2 * t) + L * t * (1 - t) * (a[3] * (1 - t) - b[3] * t)
			end
		end
	end
	-- Where the road's centreline comes within w of another's, from its end: s there, the other's height and its grade along this road.
	local function meets(id: string, other: string, w: number, fromEnd: boolean): (number, number, number)
		local r = byId[id]
		local a, n = arcs(r), #r.points
		local i, step = if fromEnd then n else 1, if fromEnd then -1 else 1
		while select(2, heightOf(other, r.points[i][1], r.points[i][3])) < w do
			i += step
		end
		local p, q = r.points[i - step], r.points[i]
		local lo, hi = 0, 1
		for _ = 1, 20 do
			local m = (lo + hi) / 2
			if select(2, heightOf(other, p[1] + (q[1] - p[1]) * m, p[3] + (q[3] - p[3]) * m)) < w then
				lo = m
			else
				hi = m
			end
		end
		local y0 = (heightOf(other, p[1], p[3]))
		local y = (heightOf(other, p[1] + (q[1] - p[1]) * lo, p[3] + (q[3] - p[3]) * lo))
		local y1 = (heightOf(other, q[1], q[3]))
		return a[i - step] + (a[i] - a[i - step]) * lo, y, (y1 - y0) / (a[i] - a[i - step])
	end
	-- From s on, down to the other road's height at its edge.
	local function tail(id: string, from: number, other: string)
		local r = byId[id]
		local a = arcs(r)
		local i = 2
		while a[i] < from do
			i += 1
		end
		local s1, y1, g1 = meets(id, other, byId[other].width / 2, true)
		local keep = {}
		for k = 1, i do
			keep[k] = r.points[k][2]
		end
		profile(id, { { a[i], keep[i], (keep[i] - keep[i - 1]) / (a[i] - a[i - 1]) }, { s1, y1, math.clamp(g1, -0.06, 0.06) } }, nil, other)
		for k, y in keep do
			r.points[k][2] = y
		end
	end
	if byId.ic3_s then
		tail("ic3_s", 100, "east_hwy_n")
	end
end
_G.MapV2RoadData = roads -- for the gates: the heights as built

local city = workspace:FindFirstChild("City") or Instance.new("Folder")
city.Name = "City"
city.Parent = workspace
local function folder(parent: Instance, name: string): Folder
	local f = parent:FindFirstChild(name) or Instance.new("Folder")
	f.Name = name
	f.Parent = parent
	return f :: Folder
end
local F = { Roads = folder(city, "Roads"), Expressway = folder(city, "Expressway"), Touge = folder(city, "Touge") }
-- Tunnel walls and roofs sit one level down: MapService draws every DIRECT child of Roads as road.
local shell = folder(F.Roads, "TunnelShell")

local count = { Roads = 0, Expressway = 0, Touge = 0, TunnelShell = 0, merged = 0 }
-- M6a: these parts of the Kaiko Bridge come from its model (BuildKaikoBridge.luau).
local MODELLED = { kaiko_bridge = { Tower = true, Abutment = true, DeckWall = true } }
local function part(parent: Instance, name: string, size: Vector3, cf: CFrame, color: Color3, material: Enum.Material, roadId: string): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.Size = size
	p.CFrame = cf
	p.Color = color
	p.Material = material
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p:SetAttribute("RoadId", roadId)
	if MODELLED[roadId] and MODELLED[roadId][name] then
		return p
	end
	if not works(roadId, name) and not (name == "Pillar" and pillarsOf[roadId] and inGround(cf.Position)) then
		return p -- the one already standing stays
	end
	CollectionService:AddTag(p, TAG)
	p.Parent = parent
	count[parent.Name] = (count[parent.Name] or 0) + 1
	return p
end

-- A flat triangle (top face a-b-c) from two right wedges, split at the foot of the height on the longest side.
local function triangle(a: Vector3, b: Vector3, c: Vector3, name: string, deck: boolean, roadId: string): { WedgePart }
	if (b - c).Magnitude > (a - b).Magnitude and (b - c).Magnitude >= (a - c).Magnitude then
		a, b, c = b, c, a
	elseif (a - c).Magnitude > (a - b).Magnitude then
		a, b, c = a, c, b
	end
	local mid = (a + b + c) / 3
	a, b, c = a + (a - mid).Unit * 2 * LAP, b + (b - mid).Unit * 2 * LAP, c + (c - mid).Unit * 2 * LAP
	local made = {}
	if not works(roadId, name) then
		return made
	end
	local foot = a + (b - a) * ((c - a):Dot(b - a) / (b - a):Dot(b - a))
	for _, corner in { a, b } do
		if (corner - foot).Magnitude < 0.05 or (foot - c).Magnitude < 0.05 then
			continue
		end
		local y, z = (corner - foot).Unit, (foot - c).Unit
		local x = y:Cross(z)
		local up = if x.Y > 0 then x else -x
		local w = Instance.new("WedgePart")
		w.Name = name
		w.Anchored = true
		w.Size = Vector3.new(THICK, (corner - foot).Magnitude + LAP, (foot - c).Magnitude)
		w.CFrame = CFrame.fromMatrix((corner + c - y * LAP) / 2 - up * (THICK / 2), x, y, z)
		w.Color = if deck then C.deck else C.road
		w.Material = if deck then Enum.Material.Concrete else Enum.Material.Asphalt
		w.TopSurface, w.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		w:SetAttribute("RoadId", roadId)
		CollectionService:AddTag(w, TAG)
		w.Parent = F.Expressway -- not Roads: the mini map draws every part there
		count.Expressway += 1
		table.insert(made, w)
	end
	return made
end

local lastWait = os.clock()
local function breathe() -- let Studio draw now and then
	if os.clock() - lastWait > 0.5 then
		task.wait()
		lastWait = os.clock()
	end
end

local rayParams = RaycastParams.new()
rayParams.FilterType = Enum.RaycastFilterType.Include
rayParams.FilterDescendantsInstances = { workspace.Terrain }
rayParams.IgnoreWater = true
local function groundY(x: number, z: number, from: number): number?
	local hit = workspace:Raycast(Vector3.new(x, from, z), Vector3.new(0, -(from + 100), 0), rayParams)
	return hit and hit.Position.Y
end
local waterParams = RaycastParams.new()
waterParams.FilterType = Enum.RaycastFilterType.Include
waterParams.FilterDescendantsInstances = { workspace.Terrain }
waterParams.IgnoreWater = false

-- Split a point list into straight runs (greedy): heading within 1° of the run's first step, every skipped
-- point within MAX_SIDE sideways and MAX_UP vertically of the chord, length ≤ maxLen.
local function heading(a: Vector3, b: Vector3): number
	return math.atan2(b.Z - a.Z, b.X - a.X)
end
local function runs(P: { Vector3 }, maxLen: number, brk: { [number]: boolean }?): { { number } }
	local out = {}
	local s, n = 1, #P
	local function ok(e: number): boolean
		local a, b = P[s], P[e]
		if (b - a).Magnitude > maxLen then
			return false
		end
		local h0 = heading(P[s], P[s + 1])
		for k = s + 1, e do
			local d = math.abs(heading(P[k - 1], P[k]) - h0)
			if math.min(d, 2 * math.pi - d) > MAX_TURN then
				return false
			end
		end
		local dx, dz = b.X - a.X, b.Z - a.Z
		local h2 = dx * dx + dz * dz
		if h2 < 1e-6 then
			return false
		end
		for k = s + 1, e - 1 do
			if brk and brk[k] then
				return false
			end
			local p = P[k]
			local t = ((p.X - a.X) * dx + (p.Z - a.Z) * dz) / h2
			if math.abs(p.Y - (a.Y + (b.Y - a.Y) * t)) > MAX_UP then
				return false
			end
			if math.abs((p.X - a.X) * dz - (p.Z - a.Z) * dx) / math.sqrt(h2) > MAX_SIDE then
				return false
			end
		end
		return true
	end
	while s < n do
		local e = s + 1
		while e + 1 <= n and ok(e + 1) do
			e += 1
		end
		table.insert(out, { s, e })
		s = e
	end
	return out
end

-- ── Road index: every centreline segment in a 64-stud grid, for "which road is near here" ────────────────
local function flat(v: Vector3): number
	return math.sqrt(v.X * v.X + v.Z * v.Z)
end
local CELL = 64
local segGrid: { [number]: { any } } = {}
local RD = {} -- per road: r, P, arc (horizontal, cumulative), L, idx, rank
for idx, r in roads do
	local P: { Vector3 } = {}
	for _, p in r.points do
		table.insert(P, Vector3.new(p[1], p[2], p[3]))
	end
	if r.closed then
		table.insert(P, P[1])
	end
	local arc = { 0 }
	for i = 2, #P do
		arc[i] = arc[i - 1] + flat(P[i] - P[i - 1])
	end
	local rd = { r = r, P = P, arc = arc, L = arc[#P], idx = idx, rank = RANK[r.cls] or 0, w = r.width }
	RD[idx] = rd
	for i = 2, #P do
		local a, b = P[i - 1], P[i]
		for cx = math.floor(math.min(a.X, b.X) / CELL), math.floor(math.max(a.X, b.X) / CELL) do
			for cz = math.floor(math.min(a.Z, b.Z) / CELL), math.floor(math.max(a.Z, b.Z) / CELL) do
				local k = cx * 1000 + cz
				segGrid[k] = segGrid[k] or {}
				table.insert(segGrid[k], { rd = rd, i = i })
			end
		end
	end
end
type Hit = { d: number, y: number, s: number, dir: Vector3, g: number }
-- Roads (except `skip`) whose centreline passes within `radius` of pos (horizontal): road → closest point, where
-- "closest" also counts the height difference, so a road that winds past twice gives the leg at pos's level.
local function near(pos: Vector3, radius: number, skip: any?): { [any]: Hit }
	local best = {}
	for cx = math.floor((pos.X - radius) / CELL), math.floor((pos.X + radius) / CELL) do
		for cz = math.floor((pos.Z - radius) / CELL), math.floor((pos.Z + radius) / CELL) do
			for _, sg in segGrid[cx * 1000 + cz] or {} do
				local rd = sg.rd
				if rd ~= skip then
					local a, b = rd.P[sg.i - 1], rd.P[sg.i]
					local dx, dz = b.X - a.X, b.Z - a.Z
					local L2 = dx * dx + dz * dz
					local traw = if L2 > 0 then ((pos.X - a.X) * dx + (pos.Z - a.Z) * dz) / L2 else 0
					local t = math.clamp(traw, 0, 1)
					local d = math.sqrt((pos.X - a.X - dx * t) ^ 2 + (pos.Z - a.Z - dz * t) ^ 2)
					-- M1g: beyond an open road's end the height follows its end grade (the JunctionPad plane), so a road cut
					-- there ends flush with the pad.
					local ty = if not rd.r.closed and ((sg.i == 2 and traw < 0) or (sg.i == #rd.P and traw > 1)) then traw else t
					local y = a.Y + (b.Y - a.Y) * ty
					if d <= radius and (not best[rd] or d + math.abs(pos.Y - y) < best[rd].d + math.abs(pos.Y - best[rd].y)) then
						best[rd] = { d = d, y = y, s = rd.arc[sg.i - 1] + (rd.arc[sg.i] - rd.arc[sg.i - 1]) * t,
							dir = if L2 > 0 then Vector3.new(dx, 0, dz).Unit else Vector3.zAxis, g = if L2 > 0 then (b.Y - a.Y) / math.sqrt(L2) else 0 }
					end
				end
			end
		end
	end
	return best
end
local function interior(rd: any, s: number): boolean -- not near the road's own ends (a continuation, not a mouth)
	return rd.r.closed or (s > rd.w / 2 and s < rd.L - rd.w / 2)
end
local function isGround(rd: any): boolean
	return rd.r.mode == "ground" or rd.r.mode == "tunnel"
end

-- ── Junction mouths (2b): which road yields where two roads at the same level overlap ────────────────────
-- A road that ENDS inside another (a T) yields to it; where two through roads cross, the lower rank yields
-- (ties: narrower, then later in roads.json). The yielding road's slabs stop at the other road's edge, and its
-- end takes the other road's height there, so no slab is stacked on another road's surface.
local stemOf: { [any]: { [number]: any } } = {} -- rd → { [1 | #P] = road it ends inside }
local mouths: { Vector3 } = {} -- every road end that meets another road (for the step measurement)
local CARRIES: { [string]: boolean } = {} -- bridges over a cut: the road they carry runs on at both ends, so their walls do too
for _, c in CUTS do
	CARRIES[c.bridge] = true
end
local footAt: { [any]: { [number]: boolean } } = {} -- deck rd → { [1 | #P] = meets a ground road }
for _, rd in RD do
	stemOf[rd], footAt[rd] = {}, {}
	if not rd.r.closed then
		for _, e in { 1, #rd.P } do
			local p = rd.P[e]
			local bestD = math.huge
			for other, h in near(p, 60, rd) do
				if math.abs(p.Y - h.y) < SAME_LEVEL and h.d < other.w / 2 + 2 then
					table.insert(mouths, p)
					if (rd.r.mode == "bridge" or rd.r.mode == "elevated") and isGround(other) and not CARRIES[rd.r.id] then
						footAt[rd][e] = true
					end
					if h.d < other.w / 2 and interior(other, h.s) and h.d < bestD then
						bestD = h.d
						stemOf[rd][e] = other
					end
				end
			end
		end
	end
end
-- Shared end nodes (M1e 2a): two or more ground roads END at one node. The lower rank yields (tie: the later road).
-- Two roads that continue each other's line (≤ 30° bend) never yield to each other, and such a through pair wins
-- over a road that only branches off there, so no pair is left with neither yielding.
local sharedYield: { [any]: { [number]: { [any]: boolean } } } = {}
local sharedCount = 0
local function outDir(rd: any, e: number): Vector3
	local v = rd.P[if e == 1 then 2 else #rd.P - 1] - rd.P[e]
	return Vector3.new(v.X, 0, v.Z).Unit
end
for _, rd in RD do
	sharedYield[rd] = { [1] = {}, [#rd.P] = {} }
end
for _, rd in RD do
	if not rd.r.closed and isGround(rd) then
		for _, e in { 1, #rd.P } do
			local p = rd.P[e]
			local node = { { rd = rd, e = e } }
			for other, h in near(p, 6, rd) do
				if not other.r.closed and isGround(other) and h.d < 3 then
					for _, oe in { 1, #other.P } do
						if flat(other.P[oe] - p) < 3 and math.abs(other.P[oe].Y - p.Y) < SAME_LEVEL then
							table.insert(node, { rd = other, e = oe })
						end
					end
				end
			end
			local function cont(a: any, b: any): boolean
				return outDir(a.rd, a.e):Dot(outDir(b.rd, b.e)) < -0.87
			end
			local function thru(a: any): boolean
				for _, b in node do
					if b ~= a and cont(a, b) then
						return true
					end
				end
				return false
			end
			local me = node[1]
			for k = 2, #node do
				local o = node[k]
				if not cont(me, o) then
					local mt, ot = thru(me), thru(o)
					local lower = rd.rank < o.rd.rank or (rd.rank == o.rd.rank and rd.idx > o.rd.idx)
					if (ot and not mt) or (mt == ot and lower) then
						sharedYield[rd][e][o.rd] = true
						sharedCount += 1
					end
				end
			end
		end
	end
end
local function yieldsTo(rd: any, i: number): (any?, Hit?)
	local p = rd.P[i]
	local pick, pickHit = nil, nil
	for other, h in near(p, 45, rd) do
		local fromStart, fromEnd = rd.arc[i], rd.L - rd.arc[i]
		local shared = (fromStart < 2 * other.w and sharedYield[rd][1][other]) or (fromEnd < 2 * other.w and sharedYield[rd][#rd.P][other])
		if h.d < other.w / 2 and math.abs(p.Y - h.y) < SAME_LEVEL and (interior(other, h.s) or shared) then
			local stem = (stemOf[rd][1] == other and fromStart < 2 * other.w) or (stemOf[rd][#rd.P] == other and fromEnd < 2 * other.w)
			local through = not stem
				and not (other.r.cls == "ramp" and (stemOf[other][1] == rd or stemOf[other][#other.P] == rd)) -- M2d: never to a ramp that ends on this road
				and (rd.rank < other.rank or (rd.rank == other.rank and (rd.w < other.w or (rd.w == other.w and rd.idx > other.idx))))
			-- M1g: a road running nearly alongside (< 30°) yields only where the other covers its whole width; cutting it
			-- where only its centreline was inside left its far half unpaved (ginmon_back/midtown_3, farm_link/farm_lane_s).
			if through and not shared then
				local v = rd.P[math.min(i + 1, #rd.P)] - rd.P[math.max(i - 1, 1)]
				local f = Vector3.new(v.X, 0, v.Z)
				if f.Magnitude > 0 and math.abs(f.Unit:Dot(h.dir)) > 0.87 then
					local right = Vector3.new(-f.Unit.Z, 0, f.Unit.X) * (rd.w / 2)
					for _, q in { p + right, p - right } do
						local hq = near(q, other.w, rd)[other]
						if not hq or hq.d > other.w / 2 + 2 then
							through = false
						end
					end
				end
			end
			if (stem or through or shared) and (not pickHit or h.d < pickHit.d) then
				pick, pickHit = other, h
			end
		end
	end
	return pick, pickHit
end

-- Pieces of each road between the mouths it yields at. A cut end: c = where the centreline reaches the other
-- road's edge, then e = a little further in, so a skewed end leaves no gap (both at the other road's height).
type Piece = { rd: any, P: { Vector3 }, arc: { number }, foot: { number }, brk: { [number]: boolean }, bank: { any } }
local pieces: { Piece } = {}
local function cutPoints(rd: any, outside: Vector3, inside: Vector3, other: any): (Vector3, Vector3, number, Hit?)
	local lo, hi = 0, 1
	for _ = 1, 20 do
		local m = (lo + hi) / 2
		local h = near(outside:Lerp(inside, m), other.w, rd)[other]
		if h and h.d < other.w / 2 then
			hi = m
		else
			lo = m
		end
	end
	local c = outside:Lerp(inside, lo)
	local dir = Vector3.new(inside.X - outside.X, 0, inside.Z - outside.Z).Unit
	local hc = near(c, other.w, rd)[other]
	local sin = hc and math.min(math.abs(dir.X * hc.dir.Z - dir.Z * hc.dir.X), 1) or 1 -- M1g: rounding past 1 gave a NaN slab
	local ext = math.min(rd.w / 2 * math.sqrt(1 - sin * sin) / math.max(sin, 0.05), rd.w / 2) + 1
	local e = c + dir * ext
	local he = near(e, other.w, rd)[other]
	local own = c.Y
	c = Vector3.new(c.X, hc and hc.y or c.Y, c.Z)
	e = Vector3.new(e.X, he and he.y or c.Y, e.Z)
	return c, e, c.Y - own, hc
end
local nCuts = 0
for _, rd in RD do
	local P = rd.P
	local inside = {}
	for i = 1, #P do
		inside[i] = (yieldsTo(rd, i))
	end
	rd.inside = inside -- for the corner patches
	local cur: { Vector3 }? = nil
	local foot: { number } = {}
	local startDy, endDy = nil, nil
	local startHit, endHit, startExt, endExt = nil, nil, 0, 0
	local startOther, endOther = nil, nil
	local function finish()
		if cur and #cur >= 2 then
			-- A cut end takes the other road's height and its slope along this road; a cubic fades both corrections out (M2b3: it only
			-- took the height, over 40 studs, which left grade jumps of up to 18% at the mouths on slopes).
			local function ease(dy: number, hit: any, from: number, step: number, last: number)
				local c, p1 = cur[from], cur[from + step] -- the cut point, and the next one out
				if not c or not p1 or not hit then
					return
				end
				local out = Vector3.new(p1.X - c.X, 0, p1.Z - c.Z).Unit
				local ownAt = c.Y - dy
				local ds = math.clamp(hit.g * hit.dir:Dot(out) - (p1.Y - ownAt) / flat(p1 - c), -0.15, 0.15)
				local L = MOUTH_BLEND
				while L < MOUTH_REACH and 16 * math.max(math.abs(6 * dy + 4 * ds * L), math.abs(6 * dy + 2 * ds * L)) / (L * L) > RIDE do
					L += 10
				end
				-- Not past the middle, nor past where a third road joins.
				local total, dist = 0, 0
				for k = from + step, last, step do
					total += flat(cur[k] - cur[k - step])
				end
				L = math.min(L, math.max(total / 2, math.min(total, MOUTH_BLEND)))
				for k = from + step, last, step do
					dist += flat(cur[k] - cur[k - step])
					if dist >= L then
						break
					end
					if dist > MOUTH_BLEND then
						for o, h in near(cur[k], 45 + rd.w / 2, rd) do
							if o ~= hit.other and h.d < (o.w + rd.w) / 2 + 4 and math.abs(h.y - cur[k].Y) < RAIL_DROP then
								L = math.max(MOUTH_BLEND, dist - 8)
							end
						end
					end
				end
				dist = 0
				for k = from + step, last, step do
					dist += flat(cur[k] - cur[k - step])
					local u = dist / L
					if u >= 1 then
						break
					end
					cur[k] += Vector3.new(0, dy * (1 - u * u * (3 - 2 * u)) + ds * L * u * (1 - u) ^ 2, 0)
				end
			end
			if startDy and startHit then
				startHit.other = startOther
				ease(startDy, startHit, 2, 1, if endDy then #cur - 2 else #cur)
			end
			if endDy and endHit then
				endHit.other = endOther
				ease(endDy, endHit, #cur - 1, -1, if startDy then 3 else 1)
			end
			-- 2b banking: within MOUTH_BLEND of a cut end, points every <= 8 studs, never merged, so each slab there can be
			-- rolled a bit more until the end matches the other road's slope across it.
			local total = 0
			for k = 2, #cur do
				total += flat(cur[k] - cur[k - 1])
			end
			local cs, ce = startExt, total - endExt -- arc of each cut point c
			local function beside(p: Vector3, other: any): boolean -- a shallow angle: still touching the road it joins
				local h = near(p, (other.w + rd.w) / 2 + 9, rd)[other]
				return h ~= nil and math.abs(h.y - p.Y) < ALONGSIDE
			end
			local function zone(a: number, p: Vector3): boolean
				return (startHit ~= nil and (a <= cs + MOUTH_BLEND or (a < cs + 250 and beside(p, startOther))))
					or (endHit ~= nil and (a >= ce - MOUTH_BLEND or (a > ce - 250 and beside(p, endOther))))
			end
			local function fine(p: Vector3): boolean
				for _, f in FINE do
					if (p.X - f[1]) ^ 2 + (p.Z - f[2]) ^ 2 < 1600 then
						return true
					end
				end
				return false
			end
			local out, brk, arc = { cur[1] }, {}, { 0 }
			for k = 2, #cur do
				local seg = flat(cur[k] - cur[k - 1])
				local a0 = arc[#arc]
				local most = if fine(cur[k - 1]) or fine(cur[k]) then 4 else 8
				if seg > most and (zone(a0, cur[k - 1]) or zone(a0 + seg, cur[k])) then
					local n = math.ceil(seg / most)
					for j = 1, n - 1 do
						table.insert(out, cur[k - 1]:Lerp(cur[k], j / n))
						table.insert(arc, a0 + seg * j / n)
					end
				end
				table.insert(out, cur[k])
				table.insert(arc, a0 + seg)
			end
			for k, a in arc do
				if zone(a, out[k]) then
					brk[k] = true
				end
			end
			local bank = {}
			if startHit then
				table.insert(bank, { at = cs, sign = 1, dir = startHit.dir, g = startHit.g, other = startOther })
			end
			if endHit then
				table.insert(bank, { at = ce, sign = -1, dir = endHit.dir, g = endHit.g, other = endOther })
			end
			for k, fv in foot do
				if fv == -1 then
					foot[k] = total
				elseif fv == -2 then
					foot[k] = ce
				end
			end
			table.insert(pieces, { rd = rd, P = out, arc = arc, foot = foot, brk = brk, bank = bank })
		end
		cur, foot, startDy, endDy = nil, {}, nil, nil
		startHit, endHit, startExt, endExt = nil, nil, 0, 0
	end
	for i = 1, #P do
		if not inside[i] then
			local skip = false
			if not cur then
				cur = {}
				if i > 1 then -- coming out of a mouth: start at the other road's edge
					local c, e, dy, hc = cutPoints(rd, P[i], P[i - 1], inside[i - 1])
					nCuts += 1
					startDy, startHit, startExt, startOther = dy, hc, flat(c - e), inside[i - 1]
					table.insert(cur :: any, e)
					table.insert(cur :: any, c)
					-- a data point a few studs past the cut would make a tiny, steep slab: skip it
					skip = flat(P[i] - c) < 6 and i < #P and not inside[i + 1]
					if isGround(inside[i - 1]) then
						table.insert(foot, flat(c - e)) -- arc position of the foot within the piece
					end
				elseif footAt[rd][1] then
					table.insert(foot, 0)
				end
			end
			if not skip then
				table.insert(cur :: any, P[i])
			end
			if i == #P and footAt[rd][#P] then
				table.insert(foot, -1) -- resolved to the piece length in finish()
			end
		elseif cur then -- going into a mouth: end at the other road's edge
			local c, e, dy, hc = cutPoints(rd, P[i - 1], P[i], inside[i])
			nCuts += 1
			endDy, endHit, endExt, endOther = dy, hc, flat(e - c), inside[i]
			if #cur >= 2 and flat(c - cur[#cur]) < 6 then
				table.remove(cur) -- same: no tiny slab just before the cut
			end
			table.insert(cur, c)
			table.insert(cur, e)
			if isGround(inside[i]) then
				table.insert(foot, -2) -- the foot is c, the second-last point
			end
			finish()
		end
	end
	finish()
end

-- ── Pass 1: slabs (all roads first, so rails and walls can see every road surface) ───────────────────────
local carve: { { cf: CFrame, size: Vector3 } } = {}
local shoulders: { { top: CFrame, len: number, out: number } } = {} -- the strips at the foot of the tunnel walls
local shoulderLeft = 0
local conform: { any } = {} -- ground slabs in Roads and Touge, and bridge decks (not elevated, not tunnels)
local built: { [string]: number } = {}
local slabGrid: { [number]: { BasePart } } = {}
type RunInfo = { pc: Piece, a: Vector3, b: Vector3, len: number, mid: Vector3, topCf: CFrame, arc0: number, extA: number, extB: number, strip: boolean, sid: number? }
local runInfo: { RunInfo } = {}

-- Corners of a run's end edge (side 1 = its a end, -1 = its b end): left, right as seen driving a → b.
local function edgeOf(ri: RunInfo, side: number): (Vector3, Vector3)
	local w = ri.pc.rd.w / 2
	return (ri.topCf * CFrame.new(-w, 0, side * ri.len / 2)).Position, (ri.topCf * CFrame.new(w, 0, side * ri.len / 2)).Position
end
local function planeY(ri: RunInfo, p: Vector3): number
	local n, o = ri.topCf.UpVector, ri.topCf.Position
	return o.Y - (n.X * (p.X - o.X) + n.Z * (p.Z - o.Z)) / n.Y
end
-- How far apart the two slab tops are, at worst, along the joint between run i's b end and run j's a end.
local function mismatch(i: RunInfo, j: RunInfo): number
	local worst = 0
	for _, p in { { edgeOf(i, -1) }, { edgeOf(j, 1) } } do
		for _, q in p do
			worst = math.max(worst, math.abs(planeY(i, q) - planeY(j, q)))
		end
	end
	return worst
end
local function endMeets(rd: any, e: number): boolean -- another road ends at this road end
	for other, h in near(rd.P[e], 6, rd) do
		if not other.r.closed and h.d < 3 and (h.s < 3 or h.s > other.L - 3) and math.abs(rd.P[e].Y - h.y) < SAME_LEVEL then
			return true
		end
	end
	return false
end

for _, rd in RD do
	built[rd.r.id] = 0
end
local strips, stripWedges, unflush, unflushAt = lastStrip, 0, 0, ""
-- Plan every piece first: its runs, which of them are strips, and the edges (joint 0 = the piece's start .. n = its end) that
-- another road's surface dictates.
type Plan = { pc: Piece, list: { RunInfo }, loop: boolean, ov: { [number]: { Vector3 } }, own: { [number]: { Vector3 } } }
local plans: { Plan } = {}
local planOf: { [any]: { Plan } } = {}
for _, pc in pieces do
	local P = pc.P
	local tunnel = pc.rd.r.mode == "tunnel"
	local lift = pc.rd.rank * 0.02

	-- Joints between runs; a joint less than 1 stud after the last one is dropped (repeated point, or a sliver where a loop is cut).
	local joints = { 1 }
	for _, run in runs(P, tunnel and TUNNEL_RUN or MAX_LEN, pc.brk) do
		count.merged += run[2] - run[1] - 1
		if flat(P[run[2]] - P[joints[#joints]]) >= 0.9 then
			table.insert(joints, run[2])
		elseif run[2] == #P and #joints > 1 then
			joints[#joints] = run[2]
		end
	end
	local list: { RunInfo } = {}
	for k = 2, #joints do
		local a, b = P[joints[k - 1]], P[joints[k]]
		local cf = CFrame.lookAt(a, b) -- slope follows the road; top edge on the centreline
		local mid = (a + b) / 2
		local topCf = CFrame.new(mid + Vector3.new(0, lift, 0)) * cf.Rotation -- centre of the top face
		-- Bank (2b): near a cut end, roll toward the other road's slope across this road (smoothstep over MOUTH_BLEND).
		local roll = 0
		local arcMid = (pc.arc[joints[k - 1]] + pc.arc[joints[k]]) / 2
		local right = Vector3.new(cf.RightVector.X, 0, cf.RightVector.Z)
		for _, bk in pc.bank do
			local u = math.max((arcMid - bk.at) * bk.sign, 0) / MOUTH_BLEND
			if u < 1 and right.Magnitude > 0.5 then
				roll += math.atan(bk.g * bk.dir:Dot(right.Unit)) * (1 - u * u * (3 - 2 * u))
			end
		end
		if roll ~= 0 then
			topCf *= CFrame.Angles(0, 0, roll)
		end
		table.insert(list, { pc = pc, a = a, b = b, len = (b - a).Magnitude, mid = mid, topCf = topCf, arc0 = pc.arc[joints[k - 1]],
			extA = OVERLAP / 2, extB = OVERLAP / 2, strip = false })
	end
	local n = #list
	if n > 0 then
		local plan = { pc = pc, list = list, loop = pc.rd.r.closed and n > 2 and flat(list[1].a - list[n].b) < 1, ov = {}, own = {} }
		table.insert(plans, plan)
		planOf[pc.rd] = planOf[pc.rd] or {}
		table.insert(planOf[pc.rd], plan)
	end
end

local function runAt(pl: Plan, k: number): RunInfo?
	return if pl.loop then pl.list[(k - 1) % #pl.list + 1] else pl.list[k]
end
-- The edge two neighbours share at joint k, left and right.
local function edge(pl: Plan, k: number): (Vector3, Vector3)
	if pl.loop then
		k = k % #pl.list
	end
	if pl.ov[k] then
		return pl.ov[k][1], pl.ov[k][#pl.ov[k]]
	end
	local i, j = runAt(pl, k), runAt(pl, k + 1)
	if i and j and i.strip and j.strip then
		local l0, r0 = edgeOf(i, -1)
		local l1, r1 = edgeOf(j, 1)
		-- On the bisector; the outer corner out to where the two edges would cross, so the strips cover the whole bend.
		local c = (l0 + l1 + r0 + r1) / 4
		local l, r = (l0 + l1) / 2 - c, (r0 + r1) / 2 - c
		local f = math.min((i.pc.rd.w / 2 / math.max(flat(l), 1)) ^ 2, 2)
		local fwd = i.b - i.a
		if (l1 - l0):Dot(fwd) > (r1 - r0):Dot(fwd) then
			l *= f
		else
			r *= f
		end
		return c + l, c + r
	elseif i and (not j or j.strip) then
		return edgeOf(i, -1)
	end
	return edgeOf(j :: RunInfo, 1)
end
local function corners(pl: Plan, k: number): (Vector3, Vector3, Vector3, Vector3)
	local l0, r0 = edge(pl, k - 1)
	local l1, r1 = edge(pl, k)
	return l0, r0, l1, r1
end

-- A strip's quads (left start, right start, left end, right end), left to right, and where across the road they split (0 to 1).
-- One quad, or more where an end edge is bent because the road it meets isn't straight across the mouth (ov[k].t).
local function quads(pl: Plan, k: number): ({ { Vector3 } }, { number })
	local ends: { any } = {}
	local l0, r0, l1, r1 = corners(pl, k)
	local ts = { 0, 1 }
	for i, e in { { k - 1, l0, r0 }, { k, l1, r1 } } do
		local o: any = pl.ov[if pl.loop then e[1] % #pl.list else e[1]] or { e[2], e[3] }
		ends[i] = { p = o, t = o.t or { 0, 1 } }
		for _, t in ends[i].t do
			if not table.find(ts, t) then
				table.insert(ts, t)
			end
		end
	end
	table.sort(ts)
	local function on(e: any, t: number): Vector3
		for m = 2, #e.t do
			if t <= e.t[m] then
				return e.p[m - 1]:Lerp(e.p[m], (t - e.t[m - 1]) / (e.t[m] - e.t[m - 1]))
			end
		end
		return e.p[#e.p]
	end
	local out = {}
	for m = 1, #ts - 1 do
		table.insert(out, { on(ends[1], ts[m]), on(ends[1], ts[m + 1]), on(ends[2], ts[m]), on(ends[2], ts[m + 1]) })
	end
	return out, ts
end

-- M2b2 smooth joints. Where the two slabs' planes meet along the joint, the slabs end exactly there (or overlap, if the
-- grade is the same). Where they don't (a bend on a slope, a banked mouth), one of the two becomes a strip: wedges whose
-- top runs between its neighbours' end edges, so the surface is continuous. Its slab stays just underneath for the mini map.
local sharp = 0
local function tryStrip(pl: Plan, k: number, least: number?): boolean
	local ri = runAt(pl, k) :: RunInfo
	ri.strip = true
	local l0, r0, l1, r1 = corners(pl, k)
	local dir = Vector3.new(ri.b.X - ri.a.X, 0, ri.b.Z - ri.a.Z).Unit
	local need = least or 0.6 * ri.len -- less on the inside of a bend would be a steep sliver
	ri.strip = (l1 - l0):Dot(dir) > need and (r1 - r0):Dot(dir) > need
	return ri.strip
end
for _, pl in plans do
	local n = #pl.list
	for k = 1, if pl.loop then n else n - 1 do
		local i, j = runAt(pl, k) :: RunInfo, runAt(pl, k + 1) :: RunInfo
		if i.strip and not j.strip and not tryStrip(pl, k) then
			tryStrip(pl, k, 0.05) -- still a sharp bend: carry on with strips
			tryStrip(pl, k + 1, 0.05)
		end
		if not i.strip and not j.strip then
			local m = mismatch(i, j)
			-- A mouth's end slab lies in the other road's plane: there rather the one before it.
			if m > FLUSH and not (if not pl.loop and k + 1 == n then tryStrip(pl, k) or tryStrip(pl, k + 1) else tryStrip(pl, k + 1) or tryStrip(pl, k)) then
				i.strip = true -- a sharp bend: neither fits beside the other's square end, so both, meeting on the bisector
				j.strip = tryStrip(pl, k + 1, 0.05)
				i.strip = j.strip and tryStrip(pl, k, 0.05)
				j.strip = i.strip
				if not i.strip then -- sharper still: their neighbours' ends on the bisector too
					local four = {}
					for m = k - 1, k + 2 do
						local ri = runAt(pl, m)
						if ri then
							four[m] = { ri = ri, was = ri.strip }
							ri.strip = true
						end
					end
					local fits = true
					for m in four do
						fits = tryStrip(pl, m, 0.05) and fits
						four[m].ri.strip = true
					end
					if not fits then
						-- The bend is tighter than the road is wide: the inside corners of a run that would turn inside out meet in one point.
						for m, v in four do
							local a, b = { edge(pl, m - 1) }, { edge(pl, m) }
							local dir = Vector3.new(v.ri.b.X - v.ri.a.X, 0, v.ri.b.Z - v.ri.a.Z).Unit
							for side = 1, 2 do
								if (b[side] - a[side]):Dot(dir) < 0.05 then
									local p = (a[side] + b[side]) / 2
									a[side], b[side] = p, p
									pl.ov[m - 1], pl.ov[m] = a, b
									sharp += 1
								end
							end
						end
					end
				end
			end
			if m > FLUSH and not (i.strip or j.strip) then
				unflush += 1
				if m > 0.1 then
					unflushAt ..= ("%s (%.0f, %.0f) %.2f; "):format(pl.pc.rd.r.id, i.b.X, i.b.Z, m)
				end
			end
		end
	end
end

-- A strip is two triangles; which way it is split, and the height on them.
local function halves(l0: Vector3, r0: Vector3, l1: Vector3, r1: Vector3): { { Vector3 } }
	return if (l0 - r1).Magnitude < (r0 - l1).Magnitude then { { l0, r1, r0 }, { l0, r1, l1 } } else { { r0, l1, l0 }, { r0, l1, r1 } }
end
local function onTriangles(t: { { Vector3 } }, q: Vector3): number
	local a, b = t[1][1], t[1][2] -- the shared diagonal
	local function sideOf(p: Vector3): number
		return (b.X - a.X) * (p.Z - a.Z) - (b.Z - a.Z) * (p.X - a.X)
	end
	local c = if sideOf(q) * sideOf(t[1][3]) > 0 then t[1][3] else t[2][3]
	local n = (b - a):Cross(c - a)
	return if math.abs(n.Y) < 1e-3 then (a.Y + b.Y) / 2 else a.Y - (n.X * (q.X - a.X) + n.Z * (q.Z - a.Z)) / n.Y
end
-- A quad turned in a bend on a slope bulges: along its diagonal the two triangles miss the straight line between its ends by up
-- to 0.4 studs, which is what a hairpin's bumps were. Cut it along the road into as many as keep that under TWIST.
local TWIST = 0.02
local function lengthwise(q: { Vector3 }): { { Vector3 } }
	local t = halves(q[1], q[2], q[3], q[4])
	local miss = 0
	for _, f in { 0.25, 0.5, 0.75 } do
		for _, x in { 0.25, 0.5, 0.75 } do
			local p = q[1]:Lerp(q[2], x):Lerp(q[3]:Lerp(q[4], x), f)
			miss = math.max(miss, math.abs(onTriangles(t, p) - p.Y))
		end
	end
	local len = math.min(flat(q[3] - q[1]), flat(q[4] - q[2])) -- pieces not under 2 studs on the inside of the bend
	local n = math.clamp(math.ceil(math.sqrt(miss / TWIST)), 1, math.clamp(math.floor(len / 2), 1, 6))
	local out = {}
	for m = 1, n do
		local a, b = (m - 1) / n, m / n
		table.insert(out, { q[1]:Lerp(q[3], a), q[2]:Lerp(q[4], a), q[1]:Lerp(q[3], b), q[2]:Lerp(q[4], b) })
	end
	return out
end
-- Height of a road's planned surface at q (its run there, extended), and how far q lies outside the road (negative: on it).
local function surfaceAt(rd: any, q: Vector3, notNear: number?): (number?, number)
	-- notNear: for a road that meets itself, skip its runs within 150 studs along it of this arc
	local best, y, out = 30, nil, math.huge
	for _, pl in planOf[rd] or {} do
		for k, ri in pl.list do
			if flat(ri.mid - q) < ri.len / 2 + rd.w + 30 and (not notNear or ri.arc0 < notNear - 150) then
				local py = planeY(ri, q)
				local l = ri.topCf:PointToObjectSpace(Vector3.new(q.X, py, q.Z))
				local past = math.max(math.abs(l.Z) - ri.len / 2, 0)
				local score = past + math.abs(l.X) * 0.01
				if score < best and math.abs(py - q.Y) < 12 then
					best, y, out = score, py, math.max(math.abs(l.X) - rd.w / 2, if past > 0 then past else -math.huge)
					if ri.strip then
						local qs, ts = quads(pl, k)
						local m = 1
						while m < #qs and l.X / rd.w + 0.5 > ts[m + 1] do
							m += 1
						end
						local quad
						for _, piece in lengthwise(qs[m]) do -- the first one whose far edge q has not passed
							quad = piece
							local e = piece[4] - piece[3]
							if e.X * (q.Z - piece[3].Z) - e.Z * (q.X - piece[3].X) >= 0 then
								break
							end
						end
						y = onTriangles(halves(quad[1], quad[2], quad[3], quad[4]), q)
					end
				end
			end
		end
	end
	return y, out
end
local pending = {}
-- Roads that carry each other on share one end edge (or, if their widths differ, the narrower takes the wider one's height).
do
	local ends = {}
	for _, pl in plans do
		local rd, n = pl.pc.rd, #pl.list
		if not rd.r.closed then
			for _, en in { { k = 0, at = pl.list[1].a, e = 1 }, { k = n, at = pl.list[n].b, e = #rd.P } } do
				if flat(en.at - rd.P[en.e]) < 1 then
					table.insert(ends, { pl = pl, rd = rd, k = en.k, e = en.e, at = en.at })
				end
			end
		end
	end
	for x, a in ends do
		for y = x + 1, #ends do
			local b = ends[y]
			if a.rd ~= b.rd and (a.at - b.at).Magnitude < SAME_LEVEL and outDir(a.rd, a.e):Dot(outDir(b.rd, b.e)) < -0.5
				and not sharedYield[a.rd][a.e][b.rd] and not sharedYield[b.rd][b.e][a.rd] then
				local al, ar = edge(a.pl, a.k)
				local bl, br = edge(b.pl, b.k)
				if (al - br).Magnitude < (al - bl).Magnitude then
					bl, br = br, bl
				end
				if a.rd.w == b.rd.w then
					local l, r = (al + bl) / 2, (ar + br) / 2
					for _, en in { a, b } do
						local el = (edge(en.pl, en.k))
						table.insert(pending, { pl = en.pl, k = en.k, e = if (el - l).Magnitude < (el - r).Magnitude then { l, r } else { r, l } })
					end
				else
					local thin, wide = a, b
					if a.rd.w > b.rd.w then
						thin, wide = b, a
					end
					local e = { edge(thin.pl, thin.k) }
					for c, q in e do
						e[c] = Vector3.new(q.X, (surfaceAt(wide.rd, q) or q.Y) - 0.02, q.Z)
					end
					table.insert(pending, { pl = thin.pl, k = thin.k, e = e })
				end
			end
		end
	end
end
-- M2c: a deck that ends in two ramps side by side (ic3). The ramps' start edges are the halves of its end edge.
local forks: { { any } } = {}
local forkEdges = {}
for _, rd in RD do
	local e, n = #rd.P, 0
	local two = {}
	if rd.r.mode == "elevated" and not rd.r.closed then
		for _, o in RD do
			if o ~= rd and o.r.cls == "ramp" and o.r.mode == "elevated" and math.abs(flat(o.P[1] - rd.P[e]) - o.w / 2) < 1 then
				n += 1
				two[n] = o
			end
		end
	end
	if n == 2 then
		local pl
		for _, q in planOf[rd] do
			pl = if flat(q.list[#q.list].b - rd.P[e]) < 1 then q else pl
		end
		local l, r = edge(pl, #pl.list)
		local mid, down = (l + r) / 2, Vector3.new(0, 0.02, 0)
		if flat(two[1].P[1] - l) > flat(two[2].P[1] - l) then
			two = { two[2], two[1] }
		end
		forkEdges = { { pl = planOf[two[1]][1], k = 0, e = { mid + (l - mid).Unit * two[1].w - down, mid - down } },
			{ pl = planOf[two[2]][1], k = 0, e = { mid - down, mid + (r - mid).Unit * two[2].w - down } } }
		two[3] = rd
		table.insert(forks, two)
	end
end
local ACROSS = 17 -- points looked at across a mouth
local function setEdge(pl: Plan, k: number, e: { Vector3 })
	pl.ov[k] = e
	for _, m in { k, k + 1 } do
		local ri = runAt(pl, m)
		if ri and not ri.strip and not tryStrip(pl, m, 0.05) and not unflushAt:find(pl.pc.rd.r.id .. " mouth", 1, true) then
			unflush += 1
			unflushAt ..= ("%s mouth (%.0f, %.0f); "):format(pl.pc.rd.r.id, ri.b.X, ri.b.Z)
		end
	end
end
for _, list in { pending, forkEdges } do
	for _, p in list do
		setEdge(p.pl, p.k, p.e)
	end
end
-- Mouths: the yielding road's end edges, and every corner before them that lies on the other road, take the other road's
-- height (0.02 under it), fading out over the first 8 studs beside it, so nothing of it stands up through the road it joins
-- and no step is left at that road's edge. Highest rank first, twice: some roads join one that joins a third.
table.sort(plans, function(a, b)
	return a.pc.rd.rank > b.pc.rd.rank or (a.pc.rd.rank == b.pc.rd.rank and a.pc.arc[#a.pc.arc] > b.pc.arc[#b.pc.arc])
end)
for _ = 1, 2 do
	for _, pl in plans do
		local rd, n = pl.pc.rd, #pl.list
		for _, bk in pl.pc.bank do
			-- The other road, and the ones that carry it on where it ends here.
			local others = { bk.other }
			for _, oe in { 1, #bk.other.P } do
				if not bk.other.r.closed then
					for o2 in near(bk.other.P[oe], 6, bk.other) do
						for _, e2 in { 1, #o2.P } do
							if o2 ~= rd and not o2.r.closed and flat(o2.P[e2] - bk.other.P[oe]) < 3 and next(sharedYield[o2][e2]) == nil then
								table.insert(others, o2)
							end
						end
					end
				end
			end
			-- A third road whose edge passes through the cut as well (sf_1 leaves sakura_coast where beach_rd does).
			for _, ri in pl.list do
				local u = bk.at - ri.arc0
				if u > -1 and u <= flat(ri.b - ri.a) + 1 then
					for o2, h in near(ri.a:Lerp(ri.b, math.clamp(u / flat(ri.b - ri.a), 0, 1)), 60, rd) do
						if o2.rank > rd.rank and h.d < o2.w / 2 + 2 and math.abs(ri.a.Y - h.y) < SAME_LEVEL and not table.find(others, o2) then
							table.insert(others, o2)
						end
					end
					break
				end
			end
			if bk.sign == -1 then
				table.insert(others, rd)
			end
			local held: { { out: number, weight: number } } = {} -- per point across: its state at the joint before, nearer the end
			for step = 0, n do
				local k = if bk.sign == 1 then step else n - step
				local ri = (if k == n then pl.list[n] else pl.list[k + 1]) :: RunInfo
				local arc = if k == n then ri.arc0 + flat(ri.b - ri.a) else ri.arc0
				local past = (arc - bk.at) * bk.sign -- studs along the road outside the cut
				pl.own[k] = pl.own[k] or { edge(pl, k) }
				local own = pl.own[k]
				local e, any, touching = {}, false, false
				for m = 1, ACROSS do
					e[m] = own[1]:Lerp(own[#own], (m - 1) / (ACROSS - 1))
				end
				for c, q in e do
					local y, weight, nearest = math.huge, 0, math.huge
					for m, o in others do
						local oy, out = surfaceAt(o, q, if o == rd then arc else nil)
						local u = math.clamp((9 - out) / 8, 0, 1)
						-- The joint after the one that was still on the other road holds its height too: that road's edge lies between.
						-- M3c: only a road near enough to matter (a far one, lower, won at sb_001/sb_004: 0.51)
						if held[c] and held[c].out < -0.3 and out < 17 then
							u = 1
						elseif held[c] and out < 17 then
							u = math.max(u, held[c].weight - 0.5)
						end
						u = if m == 1 and past < 0.5 then 1 else u
						nearest = math.min(nearest, out)
						if oy and math.abs(oy - q.Y) < ALONGSIDE and (u > weight or (u == weight and u > 0 and oy < y)) then
							y, weight = oy, u
						end
						touching = touching or out < 9 or u > 0
					end
					held[c] = { out = nearest, weight = weight }
					if weight > 0 then
						e[c] = Vector3.new(q.X, q.Y + (y - 0.02 - q.Y) * weight, q.Z)
						any = true
					end
				end
				if any then
					-- Keep only the points a straight line between their neighbours would miss.
					local keep: any = { e[1], t = { 0 } }
					local a = 1
					while a < ACROSS do
						local b = ACROSS
						local function straight(): boolean
							for m = a + 1, b - 1 do
								if math.abs(e[m].Y - e[a]:Lerp(e[b], (m - a) / (b - a)).Y) > 0.03 then
									return false
								end
							end
							return true
						end
						while b > a + 1 and not straight() do
							b -= 1
						end
						table.insert(keep, e[b])
						table.insert(keep.t, (b - 1) / (ACROSS - 1))
						a = b
					end
					setEdge(pl, k, keep)
				elseif past > MOUTH_BLEND + rd.w and not touching then
					break
				end
			end
		end
	end
end

for _, pl in plans do
	local pc, list, n = pl.pc, pl.list, #pl.list
	local r = pc.rd.r
	local w = r.width
	local deck = r.mode == "elevated" or r.mode == "bridge"
	local tunnel = r.mode == "tunnel"
	local touge = TOUGE[r.cls] and r.mode == "ground"
	local parent = (deck or r.cls == "ramp") and F.Expressway or touge and F.Touge or F.Roads
	local thick = deck and DECK_THICK or THICK
	for k = 1, n do
		local i, j = list[k], runAt(pl, k + 1)
		if j then
			local gi, gj = (i.b.Y - i.a.Y) / flat(i.b - i.a), (j.b.Y - j.a.Y) / flat(j.b - j.a)
			if i.strip or j.strip or math.abs(gi - gj) > SAME_GRADE or i.topCf.RightVector.Y ~= j.topCf.RightVector.Y then
				i.extB, j.extA = LAP, LAP
			end
		end
	end
	if not pc.rd.r.closed then
		if flat(list[1].a - pc.rd.P[1]) < 1 and endMeets(pc.rd, 1) then
			list[1].extA = LAP
		end
		if flat(list[n].b - pc.rd.P[#pc.rd.P]) < 1 and endMeets(pc.rd, #pc.rd.P) then
			list[n].extB = LAP
		end
	end

	for k, ri in list do
		local a, b, len, topCf = ri.a, ri.b, ri.len, ri.topCf
		local slope = math.abs(b.Y - a.Y) / math.max(flat(b - a), 0.01)
		local name = deck and (slope > 0.005 and "Ramp" or "Deck") or r.cls == "ramp" and "Ramp" or touge and "TougeRoad" or tunnel and "tunnel" or r.cls
		local sink = 0
		local l0, r0, l1, r1
		if ri.strip then
			ri.extA, ri.extB = 0, 0
			l0, r0, l1, r1 = corners(pl, k)
			for _, quad in quads(pl, k) do
				for _, q in quad do
					sink = math.max(sink, planeY(ri, q) - q.Y)
				end
			end
			for _, m in { k - 1, k + 1 } do
				local nb = runAt(pl, m)
				if nb and nb.strip and nb ~= ri then
					for _, side in { 1, -1 } do
						for _, q in { edgeOf(ri, side) } do
							local l = nb.topCf:PointToObjectSpace(q)
							if math.abs(l.X) < w / 2 and math.abs(l.Z) < nb.len / 2 then
								sink = math.max(sink, planeY(ri, q) - onTriangles(halves(corners(pl, if pl.loop then (m - 1) % n + 1 else m)), q))
							end
						end
					end
				end
			end
			sink += 0.15
		end
		local size = Vector3.new(w, thick, len + ri.extA + ri.extB)
		local slab = part(parent, name, size, topCf * CFrame.new(0, -thick / 2 - sink, (ri.extA - ri.extB) / 2), deck and C.deck or C.road,
			deck and Enum.Material.Concrete or Enum.Material.Asphalt, r.id)
		slab:SetAttribute("Slab", true)
		if ri.strip then
			strips += 1
			ri.sid = strips
			slab:SetAttribute("Strip", strips)
			slab:SetAttribute("L0", l0) -- BuildJunctions cuts strips across and needs their corners
			slab:SetAttribute("R0", r0)
			slab:SetAttribute("L1", l1)
			slab:SetAttribute("R1", r1)
			for _, whole in quads(pl, k) do
				for _, quad in lengthwise(whole) do
					for _, t in halves(quad[1], quad[2], quad[3], quad[4]) do
						for _, wd in triangle(t[1], t[2], t[3], "RoadStrip", deck, r.id) do
							wd:SetAttribute("Strip", strips)
							stripWedges += 1
						end
					end
				end
			end
		end
		built[r.id] += 1
		if not tunnel then
			table.insert(conform, { cf = topCf * CFrame.new(0, -thick / 2, 0), w = w, len = len, thick = thick, bridge = deck, id = r.id })
		end
		local reach = size.Z / 2 + w / 2
		for cx = math.floor((ri.mid.X - reach) / CELL), math.floor((ri.mid.X + reach) / CELL) do
			for cz = math.floor((ri.mid.Z - reach) / CELL), math.floor((ri.mid.Z + reach) / CELL) do
				local key = cx * 1000 + cz
				slabGrid[key] = slabGrid[key] or {}
				table.insert(slabGrid[key], slab)
			end
		end
		table.insert(runInfo, ri)
	end
	-- A strip's end is turned to its neighbour's, so beside a bend it is narrower than its road and the sunk slab shows there:
	-- carry both roads' side lines on to where they cross.
	for k = 1, if pl.loop then n else n - 1 do
		local i, j = runAt(pl, k) :: RunInfo, runAt(pl, k + 1) :: RunInfo
		if not (i.strip or j.strip) or pl.ov[k - 1] or pl.ov[k] or pl.ov[k + 1] then
			continue
		end
		local di, dj = Vector3.new(i.b.X - i.a.X, 0, i.b.Z - i.a.Z).Unit, Vector3.new(j.b.X - j.a.X, 0, j.b.Z - j.a.Z).Unit
		local turn = di.X * dj.Z - di.Z * dj.X
		if math.abs(turn) < 0.05 then
			continue
		end
		local a, c, b = { edge(pl, k - 1) }, { edge(pl, k) }, { edge(pl, k + 1) }
		for side = 1, 2 do
			local p, q = select(side, edgeOf(i, 1)), select(side, edgeOf(j, -1))
			local u = ((q.X - p.X) * dj.Z - (q.Z - p.Z) * dj.X) / turn
			local x = p + di * u
			if u < 0.5 or (q - x):Dot(dj) < 0.5 or flat(x - c[side]) < 0.15 or flat(x - c[side]) > w / 2 then
				continue
			end
			x = Vector3.new(x.X, if i.strip and j.strip then (planeY(i, x) + planeY(j, x)) / 2 else planeY(if i.strip then j else i, x), x.Z)
			for m, t in { { a[side], c[side], x }, { c[side], b[side], x } } do
				local ri = if m == 1 then i else j
				if ri.strip and (t[2] - t[1]):Cross(t[3] - t[1]).Magnitude > 0.5 then
					for _, wd in triangle(t[1], t[2], t[3], "RoadStrip", deck, r.id) do
						wd:SetAttribute("Strip", ri.sid)
						stripWedges += 1
					end
				end
			end
		end
	end
end

-- M1g: JunctionPad. Where roads END at one node and one yields (shared-node yield), the yielding road stops at the
-- other's half width round the node, but the other's slab has a square end there, so a wedge behind it stayed unpaved
-- (summit, skyline_w/skyline_shrine, hakuren_rd/kagero_pass, east_hwy_s and nagamichi corners). A disc of the other
-- road's width in the plane of its end slab fills it; near() extrapolates that plane, so the cut road ends flush.
-- In Expressway (not Roads): MapService's mini map string has no room left.
-- A round (or square) pad as a fan of 24 (72) triangles. Its rim lies just under every road it touches and on the road's extended
-- surface elsewhere (M2b2), so it never stands up through a road.
local FLAT_PAD, flatPads = 0.03, 0
local function fan(name: string, topCf: CFrame, r: number, square: boolean, on: { [any]: boolean }, rd: any)
	local n = if square then 72 else 24
	local function ring(f: number): { Vector3 }
		local rim = {}
		for k = 1, n do
			local a = 2 * math.pi * k / n
			local c, si = math.cos(a), math.sin(a)
			local R = r * f / (if square then math.max(math.abs(c), math.abs(si)) else 1)
			local q = (topCf * CFrame.new(c * R, 0, si * R)).Position
			local y = math.huge
			for o in on do
				local sy, out = surfaceAt(o, q)
				if sy and out < 0.5 then
					y = math.min(y, sy - 0.03)
				end
			end
			if y == math.huge then
				y = (surfaceAt(rd, q) or q.Y + 0.03) - 0.03
			end
			rim[k] = Vector3.new(q.X, y, q.Z)
		end
		return rim
	end
	local rim = ring(1)
	-- M3f: a pad tilted this far off its own roads stands over them (kg_093/kg_108: 3 studs up); those roads already meet without it.
	if name == "JunctionPad" then
		for _, q in rim do
			if topCf:PointToObjectSpace(q).Y > 3 then
				return
			end
		end
	end
	local inner, mid = rim, rim
	if square then -- its corners reach far enough for the roads under it to bend away
		inner, mid = ring(0.7), ring(0.8)
	end
	-- M3f: a flat round pad is one cylinder instead of 48 wedges (data v4.21 levels Kirigaoka's junctions).
	if not square then
		local up, right = topCf.UpVector, topCf.RightVector
		local worst = 0
		for _, q in rim do
			worst = math.max(worst, math.abs(topCf:PointToObjectSpace(q).Y))
		end
		if worst < 0.05 then
			-- the cylinder's axis is its X, here the pad's up
			local pad = part(F.Expressway, name, Vector3.new(THICK, 2 * r, 2 * r), CFrame.fromMatrix(topCf.Position - up * (THICK / 2), up, right), C.road, Enum.Material.Asphalt, rd.r.id)
			pad.Shape = Enum.PartType.Cylinder
			flatPads += 1
			return
		end
	end
	-- M3b: a square pad whose rings and centre all lie within FLAT_PAD of one plane (least squares; the rings are symmetric about the
	-- centre, so the terms separate) is one slab instead of 720 wedges. Shinbaya has dozens of square pads.
	if square then
		local pts = { Vector3.zero }
		for _, ringPts in { rim, inner, mid } do
			for _, q in ringPts do
				table.insert(pts, topCf:PointToObjectSpace(q))
			end
		end
		local sy, sxx, sxy, szz, szy = 0, 0, 0, 0, 0
		for _, q in pts do
			sy += q.Y
			sxx += q.X * q.X
			sxy += q.X * q.Y
			szz += q.Z * q.Z
			szy += q.Z * q.Y
		end
		local a, b, c = sy / #pts, sxy / sxx, szy / szz
		local worst = 0
		for _, q in pts do
			worst = math.max(worst, math.abs(a + b * q.X + c * q.Z - q.Y))
		end
		if worst < FLAT_PAD then
			local up = topCf:VectorToWorldSpace(Vector3.new(-b, 1, -c).Unit)
			local right = (topCf.RightVector - up * topCf.RightVector:Dot(up)).Unit
			local cf = CFrame.fromMatrix(topCf.Position + topCf.UpVector * a, right, up)
			part(F.Expressway, name, Vector3.new(2 * r + 2 * LAP, THICK, 2 * r + 2 * LAP), cf * CFrame.new(0, -THICK / 2, 0), C.road, Enum.Material.Asphalt, rd.r.id)
			flatPads += 1
			return
		end
		-- M3e: a hillside pad isn't flat, but rarely needs all 72 steps round it: the fewest (corners kept) that stay within FLAT_PAD.
		for _, few in { 8, 24 } do
			local step, off = n / few, 0
			for _, ringPts in { rim, inner, mid } do
				for k = 1, n do
					local a = (k - 1) // step * step -- k lies between the kept points a and a + step (0 is the last one)
					local p, q = ringPts[if a == 0 then n else a], ringPts[a + step]
					local d = Vector3.new(q.X - p.X, 0, q.Z - p.Z)
					local t = (ringPts[k] - p):Dot(d) / d:Dot(d)
					off = math.max(off, math.abs(p.Y + (q.Y - p.Y) * t - ringPts[k].Y))
				end
			end
			if off < FLAT_PAD then
				local function keep(ringPts: { Vector3 }): { Vector3 }
					local out = {}
					for k = step, n, step do
						table.insert(out, ringPts[k])
					end
					return out
				end
				rim, inner, mid, n = keep(rim), keep(inner), keep(mid), few
				break
			end
		end
	end
	for k = 1, n do
		local j = k % n + 1
		triangle(topCf.Position, inner[k], inner[j], name, false, rd.r.id)
		if square then
			for _, p in { { inner, mid }, { mid, rim } } do
				triangle(p[1][k], p[2][k], p[2][j], name, false, rd.r.id)
				triangle(p[1][k], p[2][j], p[1][j], name, false, rd.r.id)
			end
		end
	end
end
local pads: { { cf: CFrame, r: number, depth: number? } } = {}
local junctionPads = 0
do
	local done = {}
	for _, rd in RD do
		for _, e in { 1, #rd.P } do
			for other in sharedYield[rd][e] or {} do
				for _, oe in { 1, #other.P } do
					local key = other.idx * 2 + (if oe == 1 then 0 else 1)
					if flat(other.P[oe] - rd.P[e]) < 3 and not done[key] and not (rd.r.cls == "ramp" and stemOf[rd][e]) then -- two ramps that meet on a third road need none
						done[key] = true
						local n = other.P[oe]
						local along = CFrame.lookAt(n, other.P[if oe == 1 then 2 else #other.P - 1])
						local up = along.UpVector
						local top = n + Vector3.new(0, other.rank * 0.02 - 0.03, 0)
						local on = {}
						for o2 in near(n, 6) do
							for _, e2 in { 1, #o2.P } do
								if flat(o2.P[e2] - n) < 3 then
									on[o2] = true
								end
							end
							if o2.r.closed then -- M3b: a loop through the node (sb_ring at the beach tunnels) caps the pad too
								on[o2] = true
							end
						end
						-- M1h: at a right-angle turn a disc misses the outer corner (hanazono_rd/kurogane); there the pad stays square.
						fan("JunctionPad", CFrame.fromMatrix(top, along.RightVector, up), other.w / 2, math.abs(outDir(other, oe):Dot(outDir(rd, e))) <= 0.3, on, other)
						junctionPads += 1
						table.insert(pads, { cf = CFrame.fromMatrix(top, along.RightVector, up), r = other.w / 2 })
					end
				end
			end
		end
	end
end

-- M1g b: curve joints. Two slabs that meet at a bend leave a wedge open on the outer side (the sawtooth edge). Fill the
-- triangle node - corner - corner with two WedgeParts, same top. In Expressway, like the pads: the mini map doesn't draw them.
local wedges: { WedgePart } = {}
local jointWedges, jointGap = 0, 0 -- jointGap: widest corner gap left open after the filling
local function fillJoint(i: RunInfo, j: RunInfo, jStart: number, iEnd: number)
	-- iEnd / jStart: which end of each slab is at the node (-1 = the run's b end, 1 = its a end)
	if i.strip or j.strip then
		return -- a strip already reaches the other slab's edge
	end
	local pi_, pj = i.topCf * CFrame.new(0, 0, iEnd * i.len / 2), j.topCf * CFrame.new(0, 0, jStart * j.len / 2)
	local P = (pi_.Position + pj.Position) / 2 - Vector3.new(0, 0.01, 0)
	local out = pi_.LookVector * -iEnd -- from slab i toward the node
	local flip = if iEnd == jStart then -1 else 1 -- two road starts (or ends) at one node: the other's right is our left
	local wi, wj = i.pc.rd.w / 2, j.pc.rd.w / 2
	local overlap = (if iEnd == -1 then i.extB else i.extA) + (if jStart == 1 then j.extA else j.extB)
	for _, s in { -1, 1 } do
		local A = (pi_ * CFrame.new(s * wi, -0.01, 0)).Position
		local B = (pj * CFrame.new(s * flip * wj, -0.01, 0)).Position
		local AB = B - A
		local gap = AB.Magnitude - overlap
		if AB:Dot(out) > 0 and gap > (if overlap > 1 then 0.25 else 0.02) then
			local deck = i.pc.rd.r.mode == "elevated" or i.pc.rd.r.mode == "bridge"
			for _, wedge in triangle(A, B, P, "CurveJoint", deck, i.pc.rd.r.id) do
				jointWedges += 1
				table.insert(wedges, wedge)
			end
		else
			jointGap = math.max(jointGap, if AB:Dot(out) > 0 then gap else 0)
		end
	end
end
do
	local first, last = {}, {} -- piece → its first and last run
	for k, ri in runInfo do
		first[ri.pc] = first[ri.pc] or ri
		last[ri.pc] = ri
		local nx = runInfo[k + 1]
		if nx and nx.pc == ri.pc then
			fillJoint(ri, nx, 1, -1)
		end
	end
	local ends = {} -- open road ends: the slab there, for roads that continue each other
	for pc, ri in first do
		local lr = last[pc]
		if pc.rd.r.closed and flat(ri.a - lr.b) < 1 then
			fillJoint(lr, ri, 1, -1)
		elseif not pc.rd.r.closed then
			for _, en in { { ri = ri, at = ri.a, side = 1, e = 1 }, { ri = lr, at = lr.b, side = -1, e = #pc.rd.P } } do
				if flat(en.at - pc.rd.P[en.e]) < 1 then
					table.insert(ends, en)
				end
			end
		end
	end
	for k, a in ends do
		for m = k + 1, #ends do
			local b = ends[m]
			local ra, rb = a.ri.pc.rd, b.ri.pc.rd
			if ra ~= rb and (a.at - b.at).Magnitude < SAME_LEVEL and outDir(ra, a.e):Dot(outDir(rb, b.e)) < -0.5
				and not sharedYield[ra][a.e][rb] and not sharedYield[rb][b.e][ra] then
				fillJoint(a.ri, b.ri, b.side, a.side)
			end
		end
	end
end

-- Does a box (centre pos, half sizes hx/hy/hz, in a frame rotated like rot) touch any road slab? Slab-local test
-- of the box centre with the box's largest horizontal half size as margin (rails and walls are thin).
local function onSlab(pos: Vector3, hy: number, margin: number): boolean
	for _, s in slabGrid[math.floor(pos.X / CELL) * 1000 + math.floor(pos.Z / CELL)] or {} do
		local l = s.CFrame:PointToObjectSpace(pos)
		if math.abs(l.X) < s.Size.X / 2 + margin and math.abs(l.Z) < s.Size.Z / 2 + margin and math.abs(l.Y) < s.Size.Y / 2 + hy then
			return true
		end
	end
	return false
end
-- M1f: another road's slab inside a terrain column (x/z within margin, top between yLo - 2 and yHi + 12), so a skirt
-- block from a higher road never buries a lower road beside it (kn_1 under market_st/r7_access).
local function otherSlabIn(pos: Vector3, yLo: number, yHi: number, margin: number, id: string): boolean
	local cx, cz = math.floor(pos.X / CELL), math.floor(pos.Z / CELL)
	for dx = -1, 1 do
		for dz = -1, 1 do
			for _, s in slabGrid[(cx + dx) * 1000 + cz + dz] or {} do
				if s:GetAttribute("RoadId") ~= id and s.Position.Y > yLo - 2 and s.Position.Y < yHi + 12 then
					local l = s.CFrame:PointToObjectSpace(Vector3.new(pos.X, s.Position.Y, pos.Z))
					if math.abs(l.X) < s.Size.X / 2 + margin and math.abs(l.Z) < s.Size.Z / 2 + margin then
						return true
					end
				end
			end
		end
	end
	return false
end
-- Station spans along a run (run-local z, every ~2 studs) where ok(z) holds.
local function spans(len: number, ok: (number) -> boolean): { { number } }
	local out, s0, last = {}, nil, nil
	local n = math.max(1, math.ceil(len / 2))
	for k = 0, n do
		local z = -len / 2 + len * k / n
		if ok(z) then
			s0 = s0 or z
			last = z
		elseif s0 then
			table.insert(out, { s0, last })
			s0 = nil
		end
	end
	if s0 then
		table.insert(out, { s0, last })
	end
	return out
end
local function clearOf(pos: Vector3, rd: any, gap: number, dy: number?, ignore: { [any]: boolean }?): boolean -- no other road's centreline within its half width + gap
	for other, h in near(pos, 40 + gap, rd) do
		if not (ignore and ignore[other]) and h.d < other.w / 2 + gap and math.abs(pos.Y - h.y) < (dy or NEAR_DY) then
			return false
		end
	end
	return true
end

-- M1i: CornerPatch. A road that joins another at a shallow angle (or bends at its mouth) is cut where its CENTRELINE
-- reaches the other road, so part of its width beside the other road stayed unpaved. Carry its strip on, in the plane of
-- the other road and 0.05 lower, wherever an edge of it lies on no slab. In Expressway, like the pads.
local cornerPatches, patchAt = 0, {}
for _, rd in RD do
	for i = 2, #rd.P do
		local a, b = rd.P[i - 1], rd.P[i]
		local oa, ob = rd.inside[i - 1], rd.inside[i]
		local other = oa or ob
		if not other or flat(b - a) < 0.5 or (rd.r.cls ~= "ramp" and (rd.r.mode ~= "ground" or other.r.mode ~= "ground")) then
			continue
		end
		if not oa then
			a = (cutPoints(rd, a, b, other))
		elseif not ob then
			b = (cutPoints(rd, b, a, other))
		end
		local n = math.ceil(flat(b - a) / 8)
		for k = 1, n do
			local p, q = a:Lerp(b, (k - 1) / n), a:Lerp(b, k / n)
			local mid = (p + q) / 2
			local h = near(mid, other.w, rd)[other]
			local f = Vector3.new(q.X - p.X, 0, q.Z - p.Z)
			if not h or f.Magnitude < 0.1 then
				continue
			end
			local side = Vector3.new(-f.Unit.Z, 0, f.Unit.X) * (rd.w / 2 - 1)
			mid = Vector3.new(mid.X, h.y, mid.Z)
			local open = false
			for _, at in { p, mid, q } do
				local c = Vector3.new(at.X, h.y, at.Z)
				open = open or not onSlab(c + side, 2, 0) or not onSlab(c - side, 2, 0)
			end
			if open then
				local up = Vector3.new(-h.dir.X * h.g, 1, -h.dir.Z * h.g).Unit -- the other road's surface normal
				local look = Vector3.new(f.X, -(f.X * up.X + f.Z * up.Z) / up.Y, f.Z)
				local topCf = CFrame.lookAt(mid, mid + look, up) + Vector3.new(0, other.rank * 0.02 - 0.05, 0)
				local rows = {} -- its two ends, 9 points across, on the other road's surface (M2b2)
				for m, at in { p - f.Unit, q + f.Unit } do
					rows[m] = {}
					for s = -1, 1, 0.25 do
						local v = at + side.Unit * s * rd.w / 2
						v = Vector3.new(v.X, h.y, v.Z)
						local own, out = surfaceAt(rd, v)
						local oy, oOut = surfaceAt(other, v)
						oy = (oy or h.y) - 0.05
						if own and out < 12 and math.abs(own - oy) < 1.5 then -- beside the other road: on with its own surface
							oy = if oOut > 0.5 then own - 0.03 else math.min(oy, own - 0.03)
						end
						table.insert(rows[m], Vector3.new(v.X, oy, v.Z))
					end
				end
				local s = 1
				while s < 9 do
					local e = 9 -- as wide as both ends stay straight within 0.03
					while e > s + 1 do
						local straight = true
						for _, row in rows do
							for x = s + 1, e - 1 do
								straight = straight and math.abs(row[x].Y - row[s]:Lerp(row[e], (x - s) / (e - s)).Y) < 0.03
							end
						end
						if straight then
							break
						end
						e -= 1
					end
					triangle(rows[1][s], rows[1][e], rows[2][s], "CornerPatch", rd.r.mode == "elevated", rd.r.id)
					triangle(rows[1][e], rows[2][e], rows[2][s], "CornerPatch", rd.r.mode == "elevated", rd.r.id)
					s = e
				end
				if rd.r.mode == "ground" then
					table.insert(conform, { cf = topCf * CFrame.new(0, -THICK / 2, 0), w = rd.w, len = look.Magnitude, thick = THICK, bridge = false, id = rd.r.id })
				end
				cornerPatches += 1
				patchAt[rd.r.id] = (patchAt[rd.r.id] or 0) + 1
			end
		end
	end
end

-- M2b3: slivers. Near a mouth, any 2 x 2 spot of a road's own width that still has nothing on it gets a patch, on the surface of
-- whichever road is nearest there.
local slivers = 0
do
	local pavedParams = RaycastParams.new()
	pavedParams.FilterType = Enum.RaycastFilterType.Include
	pavedParams.FilterDescendantsInstances = { F.Roads, F.Expressway, F.Touge }
	local function height(q: Vector3): number?
		local y, least = nil, math.huge
		for o in near(q, 45) do
			local oy, out = surfaceAt(o, q)
			if oy and out < least then
				y, least = oy, out
			end
		end
		return y and y - 0.04
	end
	for _, rd in RD do
		if (rd.r.mode ~= "ground" and rd.r.cls ~= "ramp") or not works(rd.r.id, "CornerPatch") then
			continue
		end
		for i = 2, #rd.P do
			if (rd.inside[i - 1] == nil) == (rd.inside[i] == nil) then
				continue
			end
			for k = math.max(2, i - 3), math.min(#rd.P, i + 3) do
				breathe()
				local a, b = rd.P[k - 1], rd.P[k]
				local L = flat(b - a)
				if L < 0.5 then
					continue
				end
				local f = Vector3.new(b.X - a.X, 0, b.Z - a.Z).Unit
				local r = Vector3.new(-f.Z, 0, f.X)
				local spots = {}
				for x = -rd.w / 2 + 1, rd.w / 2 - 1 do -- 1 stud: a 1-stud gap slipped between spots 2 apart (farm_rd)
					for s = 0, L do
						table.insert(spots, a:Lerp(b, s / L) + r * x)
					end
					-- Round b too: the outside of a bend lies beside neither segment. Not round the road's last point (M3h): no bend there, and the
					-- half disc stuck out past the far edge of the road it meets (h2_1 into h2_2), so the rail stepped round it.
					for z = 0, if k == #rd.P then -1 else rd.w / 2 - 1 do
						if x * x + z * z < (rd.w / 2 - 1) ^ 2 then
							table.insert(spots, b + r * x + f * z)
						end
					end
				end
				do
					for _, q in spots do
						if not workspace:Raycast(q + Vector3.new(0, 5, 0), Vector3.new(0, -10, 0), pavedParams) then
							local c = {}
							for _, o in { { -1, -1 }, { 1, -1 }, { -1, 1 }, { 1, 1 } } do
								local at = q + f * o[1] * 1.3 + r * o[2] * 1.3
								local y = height(at)
								table.insert(c, y and Vector3.new(at.X, y, at.Z))
							end
							if #c == 4 then
								triangle(c[1], c[2], c[3], "CornerPatch", false, rd.r.id)
								triangle(c[2], c[4], c[3], "CornerPatch", false, rd.r.id)
								slivers += 1
							end
						end
					end
				end
			end
		end
	end
end

-- M2c: gores and flares. Between two decks that part (the ic3 split) or come together (ic2 and the ring) the wedge is paved, up to a
-- nose across it; a ground ramp that leaves a deck's side (ic1) gets a flare on each side of its mouth. Deck walls stay off them.
local gore: { Instance } = {}
local gores = 0
do
	local function at(rd: any, s: number): (Vector3, Vector3)
		local i = 2
		while i < #rd.P and rd.arc[i] < s do
			i += 1
		end
		local a, b = rd.P[i - 1], rd.P[i]
		return a:Lerp(b, math.clamp((s - rd.arc[i - 1]) / (rd.arc[i] - rd.arc[i - 1]), 0, 1)), Vector3.new(b.X - a.X, 0, b.Z - a.Z).Unit
	end
	local function on(rd: any, q: Vector3): Vector3
		return Vector3.new(q.X, ((surfaceAt(rd, q)) or q.Y) - 0.03, q.Z)
	end
	local function pave(a: Vector3, b: Vector3, c: Vector3, id: string, deck: boolean)
		if (b - a):Cross(c - a).Magnitude > 0.05 then
			for _, w in triangle(a, b, c, "CornerPatch", deck, id) do
				table.insert(gore, w)
			end
		end
	end
	-- A's inner edge at s, and the nearest point on B's edge; nil once they overlap.
	local function pair(A: any, B: any, s: number): (Vector3?, Vector3?)
		local c, d = at(A, s)
		local h = near(c, 120, A)[B]
		if not h then
			return nil, nil
		end
		local bc = (at(B, h.s))
		local side = if Vector3.new(-d.Z, 0, d.X):Dot(bc - c) > 0 then 1 else -1
		local p = c + Vector3.new(-d.Z, 0, d.X) * side * (A.w / 2 - 0.3)
		local hp = near(p, 120, A)[B]
		if not hp or hp.d < B.w / 2 - 0.3 then
			return nil, nil
		end
		local q0 = (at(B, hp.s))
		local q = q0 + Vector3.new(p.X - q0.X, 0, p.Z - q0.Z).Unit * (B.w / 2 - 0.3)
		return on(A, p), on(B, q)
	end
	local function fill(A: any, B: any, from: number, step: number, n: number) -- from the open end (the nose) to where they touch
		local p0, q0 = pair(A, B, from)
		if not p0 or not q0 then
			return
		end
		gores += 1
		local mid, across = (p0 + q0) / 2, q0 - p0
		part(F.Expressway, "DeckWall", Vector3.new(flat(across) + 1.5, DECK_THICK + 3 + math.abs(across.Y), 2),
			CFrame.lookAlong(Vector3.new(mid.X, math.max(p0.Y, q0.Y) + 3 - (DECK_THICK + 3 + math.abs(across.Y)) / 2, mid.Z), Vector3.new(-across.Z, 0, across.X)),
			C.concrete, Enum.Material.Concrete, A.r.id)
		for k = 1, n do
			local p, q = pair(A, B, from + step * k)
			if not p or not q then -- touching: on to the point where they meet
				p = on(B, (p0 + q0) / 2 + at(A, from + step * k) - at(A, from + step * (k - 1)))
				q = p
			end
			pave(p0 :: Vector3, q0 :: Vector3, p :: Vector3, A.r.id, true)
			pave(q0 :: Vector3, q :: Vector3, p :: Vector3, A.r.id, true)
			if p == q then
				break
			end
			p0, q0 = p, q
		end
	end
	for _, f in forks do
		fill(f[1], f[2], GORE, -4, GORE / 4)
	end
	for _, rd in RD do
		if rd.r.cls == "ramp" and rd.r.mode == "elevated" then
			local other = stemOf[rd][#rd.P]
			if other and other.r.mode == "elevated" then
				-- From where the ramp is 0.5 under the other deck.
				local s = rd.L
				while s > 0 do
					local c = (at(rd, s))
					local h = near(c, 120, rd)[other]
					if h and math.abs(h.y - c.Y) > 0.5 then
						break
					end
					s -= 1
				end
				fill(rd, other, s, 2, 100)
			end
		elseif rd.r.cls == "ramp" and stemOf[rd][1] and stemOf[rd][1].r.mode == "elevated" then
			local other = stemOf[rd][1]
			for _, side in { -1, 1 } do
				-- Where the ramp's own edge crosses the deck's edge.
				local s = rd.w
				local function edgeAt(v: number): Vector3
					local c, d = at(rd, v)
					return c + Vector3.new(-d.Z, 0, d.X) * side * (rd.w / 2 - 0.3)
				end
				while s > 0 do
					local h = near(edgeAt(s), 120, rd)[other]
					if h and h.d < other.w / 2 - 0.3 then
						break
					end
					s -= 0.5
				end
				if s <= 0 then -- this edge is already outside the deck where the ramp starts
					continue
				end
				local a = edgeAt(s)
				local h = near(a, 120, rd)[other]
				local _, d = at(rd, s)
				local t = h.dir * (if h.dir:Dot(Vector3.new(-d.Z, 0, d.X) * side) > 0 then 1 else -1)
				local far, deckFar = edgeAt(s + 24), a + t * (8 + 1)
				local last = { on(other, a), on(other, deckFar) }
				for k = 1, 4 do -- a straight line from 8 along the deck to 24 along the ramp, four quads
					local p = edgeAt(s + 6 * k)
					local q = deckFar:Lerp(far, k / 4)
					p, q = on(rd, p), on(rd, q)
					pave(last[1], last[2], p, rd.r.id, false)
					if k < 4 then
						pave(last[2], q, p, rd.r.id, false)
					end
					last = { p, q }
				end
			end
		end
	end
end
local goreParams = RaycastParams.new()
goreParams.FilterType = Enum.RaycastFilterType.Include
goreParams.FilterDescendantsInstances = gore
local function onGore(p: Vector3): boolean
	return #gore > 0 and workspace:Raycast(p + Vector3.new(0, 4, 0), Vector3.new(0, -8, 0), goreParams) ~= nil
end

-- M1g a: dead ends (markers.json dead_ends). turnaround: a round pad, 2 x the road's width, in the plane of the road's
-- end, with rails where the ground beside drops more than RAIL_DROP. osm_stub: barriers across the road 6 studs before
-- the end, and a sign.
local turnPads, stubs, railCount = 0, 0, 0
local function onTurnPad(p: Vector3): boolean
	for _, pd in pads do
		if pd.depth and flat(p - pd.cf.Position) < pd.r + 1 and math.abs(p.Y - pd.cf.Position.Y) < RAIL_DROP then
			return true
		end
	end
	return false
end
local deadAt: { Vector3 } = {}
local noCircle = {}
for _, d in deadEnds do
	local pos = Vector3.new(d.pos[1], d.pos[2], d.pos[3])
	local rd, e = nil, 1
	for _, o in RD do
		for _, oe in { 1, #o.P } do
			if o.r.id == d.road and (o.P[oe] - pos).Magnitude < 2 then
				rd, e = o, oe
			end
		end
	end
	if not rd then
		warn("BuildRoads: no road end at dead end", d.road, pos)
		continue
	end
	table.insert(deadAt, pos)
	local step = if e == 1 then 1 else -1
	local lift = Vector3.new(0, rd.rank * 0.02, 0)
	local R = d.width
	-- A circle that would cut into a road at another height doesn't fit (r7_access sticks out 22 studs past market_st,
	-- which is 3 higher): barriers close that end instead.
	local fits = true
	for other, h in near(pos, R + 45, rd) do
		local dy = math.abs(pos.Y - h.y)
		fits = fits and not (h.d < R + other.w / 2 + 1 and dy > 0.5 and dy < NEAR_DY)
	end
	if d.kind == "turnaround" and fits then
		local along = CFrame.lookAt(rd.P[e], rd.P[e + step])
		local up = along.UpVector
		local topCf = CFrame.fromMatrix(rd.P[e] + lift - Vector3.new(0, 0.03, 0), along.RightVector, up)
		fan("TurnaroundPad", topCf, R, false, { [rd] = true }, rd)
		turnPads += 1
		local depth, n = 12, 24
		for k = 1, n do
			local a = CFrame.Angles(0, 2 * math.pi * k / n, 0)
			local edge = (topCf * a * CFrame.new(0, 0, -R + 2)).Position
			depth = math.max(depth, math.min(edge.Y - (groundY(edge.X, edge.Z, edge.Y + 50) or edge.Y) + 2, 60))
			local high = false
			for _, off in { 3, 12 } do
				local p = (topCf * a * CFrame.new(0, 0, -R - off)).Position
				local g = groundY(p.X, p.Z, p.Y + 50)
				local wHit = workspace:Raycast(p + Vector3.new(0, 50, 0), Vector3.new(0, -150, 0), waterParams)
				high = high or not g or p.Y - g > RAIL_DROP or (wHit ~= nil and wHit.Material == Enum.Material.Water)
			end
			local railCf = topCf * a * CFrame.new(0, 1.5, -R - 0.6)
			local len = 2 * (R + 1) * math.tan(math.pi / n)
			local free = true
			for _, x in { -len / 2, 0, len / 2 } do
				local p = (railCf * CFrame.new(x, 0, 0)).Position
				free = free and clearOf(p, rd, 2, RAIL_DROP) and not onSlab(p, 2.2, 0.6)
			end
			if high and free and not isStreet(edge) then
				part(F.Expressway, "GuardRail", Vector3.new(len, 3, 0.8), railCf, C.rail, Enum.Material.Metal, d.road)
				railCount += 1
			end
		end
		table.insert(pads, { cf = topCf, r = R, depth = depth })
	else
		local face = CFrame.lookAt(rd.P[e] + lift, rd.P[e + step]) -- -Z: back along the road
		local n = math.floor(rd.w / 8)
		for k = 1, n do
			part(F.Expressway, "OsmBarrier", Vector3.new(7.6, 3, 2), face * CFrame.new((k - (n + 1) / 2) * 8, 1.5, -6), C.concrete, Enum.Material.Concrete, d.road)
		end
		if d.kind == "osm_stub" then
			for _, x in { -9, 9 } do
				part(F.Expressway, "OsmSign", Vector3.new(0.8, 12, 0.8), face * CFrame.new(x, 6, -4), C.rail, Enum.Material.Metal, d.road)
			end
			local board = part(F.Expressway, "OsmSign", Vector3.new(24, 6, 0.6), face * CFrame.new(0, 10, -4.6), Color3.fromRGB(235, 140, 40), Enum.Material.SmoothPlastic, d.road)
			local gui = Instance.new("SurfaceGui")
			gui.Face = Enum.NormalId.Front
			gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
			gui.PixelsPerStud = 20
			local label = Instance.new("TextLabel")
			label.Size = UDim2.fromScale(1, 1)
			label.BackgroundTransparency = 1
			label.Font = Enum.Font.GothamBold
			label.Text = "Road opens soon"
			label.TextColor3 = Color3.fromRGB(20, 20, 20)
			label.TextScaled = true
			label.Parent = gui
			gui.Parent = board
		else
			table.insert(noCircle, d.road)
		end
		stubs += 1
	end
end
-- M1g c: open ends. Every road end must touch another road's surface, a turnaround pad or an osm barrier row.
local openEnds = {}
for _, rd in RD do
	if not rd.r.closed then
		for _, e in { 1, #rd.P } do
			local p, touches = rd.P[e], false
			for _, q in deadAt do
				touches = touches or (q - p).Magnitude < 2
			end
			for other, h in near(p, 45, rd) do
				touches = touches or (h.d <= other.w / 2 + 2 and math.abs(p.Y - h.y) < SAME_LEVEL)
			end
			if not touches then
				table.insert(openEnds, ("%s (%.0f, %.0f, %.0f)"):format(rd.r.id, p.X, p.Y, p.Z))
			end
		end
	end
end

-- ── Pass 1b: deck walls, rails, tunnel shells, kerbs ─────────────────────────────────────────────────────
local tunnelLen: { [string]: { covered: number, open: number } } = {}
local wallCount, portalCount = 0, 0
local lastRoof: { [Piece]: boolean? } = {}
local tunnelRuns: { [Piece]: { { ri: RunInfo, roof: boolean } } } = {}
for _, ri in runInfo do
	local pc, len, mid, topCf = ri.pc, ri.len, ri.mid, ri.topCf
	local rd, r = pc.rd, pc.rd.r
	local w = r.width
	local deck = r.mode == "elevated" or r.mode == "bridge"
	local tunnel = r.mode == "tunnel"
	local touge = TOUGE[r.cls] and r.mode == "ground"
	local parent = deck and F.Expressway or touge and F.Touge or F.Roads
	local full = function(sp: { number }): boolean
		return sp[1] <= -len / 2 + 0.01 and sp[2] >= len / 2 - 0.01
	end

	if deck then
		local on: { [any]: boolean } = {} -- the roads a bridge over a cut carries on
		if CARRIES[r.id] then
			for _, e in { 1, #rd.P } do
				for o, h in near(rd.P[e], 6, rd) do
					on[o] = h.d < 3
				end
			end
		end
		for _, f in forks do -- a deck and the two ramps it ends in
			if rd == f[1] or rd == f[2] then
				on[f[3]] = true
			elseif rd == f[3] then
				on[f[1]], on[f[2]] = true, true
			end
		end
		-- Side walls, except within FOOT_WALL of a foot (2d) and across another road's mouth.
		for _, sx in { -(w / 2 + 0.5), w / 2 + 0.5 } do
			local sp = spans(len, function(z)
				local at = ri.arc0 + z + len / 2
				for _, f in pc.foot do
					if math.abs(at - f) < FOOT_WALL then
						return false
					end
				end
				local p = (topCf * CFrame.new(sx, 0, z)).Position
				return clearOf(p, rd, 1, nil, on) and not onGore(p)
			end)
			for _, s in sp do
				local l = if full(s) then len + OVERLAP else math.max(s[2] - s[1], 1)
				part(parent, "DeckWall", Vector3.new(1, DECK_THICK + 3, l), topCf * CFrame.new(sx, (3 - DECK_THICK) / 2, (s[1] + s[2]) / 2),
					C.concrete, Enum.Material.Concrete, r.id)
				wallCount += 1
			end
		end
	elseif CUTS[r.id] and (if PARTIAL then picked[r.id] else not SURFACE_ONLY) then
		-- M2c: the cut of a road under a bridge: walls in the next pass, and everything above the road cleared.
		local cut = CUTS[r.id]
		local a, b = (ri.a :: any)[cut.axis], (ri.b :: any)[cut.axis]
		if math.max(a, b) > cut.from and math.min(a, b) < cut.to then
			tunnelRuns[pc] = tunnelRuns[pc] or {}
			table.insert(tunnelRuns[pc], { ri = ri, roof = false })
			local n = math.ceil(len / 16)
			for k = 1, n do -- 16 at a time: only as high as the ground there, and never into the deck above
				local at = topCf * CFrame.new(0, 0, (0.5 - (k - 0.5) / n) * len)
				local h = 3
				for x = -w / 2, w / 2, 8 do
					for _, z in { -len / n / 2, 0, len / n / 2 } do
						local p = (at * CFrame.new(x, 0, z)).Position
						h = math.max(h, (groundY(p.X, p.Z, p.Y + 60) or p.Y) - p.Y + 5)
					end
				end
				table.insert(carve, { cf = at * CFrame.new(0, (h - 3) / 2, 0), size = Vector3.new(w + 2 * CUT_FACE + 5, h + 3, len / n + 2) })
			end
		end
	elseif tunnel and (if PARTIAL then picked[r.id] else not SURFACE_ONLY) then
		-- 2e: covered → walls + roof, carve only the inside; open cut (cover < MIN_COVER) → retaining walls, no roof.
		local g = groundY(mid.X, mid.Z, 3000)
		local roof = g ~= nil and g - (mid.Y + TUNNEL_CLEAR + 2) >= MIN_COVER
		tunnelRuns[pc] = tunnelRuns[pc] or {}
		table.insert(tunnelRuns[pc], { ri = ri, roof = roof })
		for _, sx in { -1, 1 } do -- the strip between the road and the wall
			part(shell, "TunnelShoulder", Vector3.new(WALL_FACE + 0.6, THICK, len + OVERLAP), topCf * CFrame.new(sx * (w + WALL_FACE + 0.4) / 2, -THICK / 2 - 0.06, 0),
				C.concrete, Enum.Material.Concrete, r.id)
			table.insert(shoulders, { top = topCf * CFrame.new(sx * (w + WALL_FACE + 0.4) / 2, -0.06, 0), len = len + OVERLAP, out = sx })
		end
		if roof then
			part(shell, "TunnelRoof", Vector3.new(w + 2 * (WALL_FACE + WALL_THICK), 2, len + OVERLAP), topCf * CFrame.new(0, TUNNEL_CLEAR + 1, 0), C.concrete,
				Enum.Material.Concrete, r.id)
		end
		-- Portal face where the cover starts or ends: concrete from the roof up to the ground, across the opening.
		local prev = lastRoof[pc]
		if prev ~= nil and prev ~= roof then
			local at = topCf * CFrame.new(0, 0, len / 2) -- the run's start (lookAt: -Z points to b)
			local gy = groundY(at.X, at.Z, 3000) or (at.Y + TUNNEL_CLEAR + 2)
			local h = math.max(gy - (at.Y + TUNNEL_CLEAR + 2) + 1, 2)
			part(shell, "PortalFace", Vector3.new(w + 2 * (WALL_FACE + WALL_THICK), h, 2), at * CFrame.new(0, TUNNEL_CLEAR + 2 + h / 2, roof and -1 or 1), C.concrete,
				Enum.Material.Concrete, r.id)
			portalCount += 1
		end
		lastRoof[pc] = roof
		local tl = tunnelLen[r.id] or { covered = 0, open = 0 }
		tunnelLen[r.id] = tl
		if roof then
			tl.covered += len
		else
			tl.open += len
		end
		-- Air inside the tube; in an open cut, all the way up through the thin cover.
		local h = roof and TUNNEL_CLEAR + 2 or math.max(TUNNEL_CLEAR, (g or mid.Y) - mid.Y + 8)
		-- From 3 below the road surface (under the slab): 4-stud voxels cleared only from the surface still show ground on the road.
		table.insert(carve, { cf = topCf * CFrame.new(0, (h - 3) / 2, 0), size = Vector3.new(w + 2 * WALL_FACE + 6, h + 3, len + OVERLAP) }) -- 3 into the walls: the voxel surface bulges
	end
end

-- M2b3: tunnel walls. One line per side, its inner face WALL_FACE outside the road's edge, with a point every WALL_STEP studs.
-- Covered: up to the roof. Open cut: max(ground + 1, road + 3), raised where needed to keep WALL_SLOPE, down
-- to the ground over the last WALL_END studs of the piece, and below any other road's slab. Boxes with a wedge on top, so the top
-- is one line. The ground behind is filled up to it in pass 4.
local backfill: { { p: Vector3, out: Vector3, dir: Vector3, top: number, cut: boolean } } = {}
local wallRails = 0
_G.MapV2Walls = {}
for pc, rs in tunnelRuns do
	local rd, r, w = pc.rd, pc.rd.r, pc.rd.w
	local cut = CUTS[r.id] ~= nil
	for _, sx in { -1, 1 } do
		type Station = { p: Vector3, out: Vector3, roof: boolean, top: number, cap: number, ground: number }
		local S: { Station } = {}
		local x = sx * (w / 2 + (if cut then CUT_FACE else WALL_FACE))
		for k, e in rs do
			local ri = e.ri
			local before, after = rs[k - 1], rs[k + 1]
			local function corner(other: any, side: number): Vector3
				local q = (ri.topCf * CFrame.new(x, 0, side * ri.len / 2)).Position
				return if other then (q + (other.ri.topCf * CFrame.new(x, 0, -side * other.ri.len / 2)).Position) / 2 else q
			end
			local p, q = corner(before, 1), corner(after, -1)
			local rv = ri.topCf.RightVector * sx
			local out = Vector3.new(rv.X, 0, rv.Z).Unit
			local n = math.max(1, math.ceil(flat(q - p) / WALL_STEP))
			-- The first point of a run stands at the same place as the run before's last one; both stay where the roof starts or ends.
			for m = if before and before.roof == e.roof then 1 else 0, n do
				local at = p:Lerp(q, m / n)
				local g, cap = -math.huge, math.huge
				for _, o in { 1, WALL_THICK + 1, WALL_THICK + 5 } do
					g = math.max(g, groundY(at.X + out.X * o, at.Z + out.Z * o, at.Y + 400) or -math.huge)
				end
				local cx, cz = math.floor(at.X / CELL), math.floor(at.Z / CELL)
				for dx = -1, 1 do
					for dz = -1, 1 do
						for _, sl in slabGrid[(cx + dx) * 1000 + cz + dz] or {} do
							if sl:GetAttribute("RoadId") ~= r.id then
								local c = at + out * (WALL_THICK / 2)
								local l = sl.CFrame:PointToObjectSpace(Vector3.new(c.X, sl.Position.Y, c.Z))
								if math.abs(l.X) < sl.Size.X / 2 + WALL_THICK / 2 + 0.5 and math.abs(l.Z) < sl.Size.Z / 2 + WALL_THICK / 2 + 0.5 then
									local y = (sl.CFrame * CFrame.new(math.clamp(l.X, -sl.Size.X / 2, sl.Size.X / 2), sl.Size.Y / 2, math.clamp(l.Z, -sl.Size.Z / 2, sl.Size.Z / 2))).Position.Y
									if y > at.Y - 1 then
										cap = math.min(cap, y - sl.Size.Y - 0.1)
									end
								end
							end
						end
					end
				end
				local top = if e.roof then at.Y + TUNNEL_CLEAR else math.max(g + WALL_OVER, at.Y + 3)
				if cut then -- the highest ground out to CUT_LEVEL; no wall where that is less than 3 above the road
					local high = g
					for o = WALL_THICK + 9, CUT_LEVEL, 4 do
						high = math.max(high, groundY(at.X + out.X * o, at.Z + out.Z * o, at.Y + 400) or -math.huge)
					end
					top = if high - at.Y > 3 then high + WALL_OVER else at.Y
				end
				table.insert(S, { p = at, out = out, roof = e.roof, cap = cap, ground = math.max(g, at.Y), top = top })
			end
		end
		-- Open stretches: no steeper than 1 stud per WALL_STEP, upward only.
		for _, way in { 1, -1 } do
			for k = if way == 1 then 2 else #S - 1, if way == 1 then #S else 1, way do
				local prev = S[k - way]
				if not S[k].roof and not prev.roof then
					S[k].top = math.max(S[k].top, prev.top - flat(S[k].p - prev.p) * WALL_SLOPE)
				end
			end
		end
		-- Where the wall begins and ends (it starts outside the road it meets), down to the ground.
		local function stands(st: Station): boolean
			return math.min(st.top, st.cap) > st.p.Y + 0.2
		end
		for _, way in { 1, -1 } do
			local k = if way == 1 then 1 else #S
			while S[k] and not stands(S[k]) do
				k += way
			end
			if S[k] and not S[k].roof then
				local from, m = S[k], k
				local low = math.max(from.ground, from.p.Y) + 0.1
				local far = k
				while S[far + way] and flat(S[far].p - from.p) < WALL_END and not S[far + way].roof do
					far += way
				end
				local span, high = math.max(flat(S[far].p - from.p), 1), S[far].top
				while m ~= far do
					S[m].top = math.min(S[m].top, low + (high - low) * flat(S[m].p - from.p) / span)
					m += way
				end
			end
		end
		-- M2d2: a wall that only just reaches CUT_RAIL gets no stray bit of rail.
		local run: { BasePart }, runLen = {}, 0
		local function endRun()
			for _, p in if runLen < 16 then run else {} do
				wallRails -= 1
				count.Expressway -= if p.Parent then 1 else 0 -- a part of a road that isn't picked was never placed
				p:Destroy()
			end
			run, runLen = {}, 0
		end
		local function box(a: number, b: number) -- stations a..b: a box up to the lower end, a wedge above it
			local p, q = S[a], S[b]
			local pt, qt = math.min(p.top, p.cap), math.min(q.top, q.cap)
			if a == b then
				return
			end
			local bottom = math.min(p.p.Y, q.p.Y) - 3
			local d = Vector3.new(q.p.X - p.p.X, 0, q.p.Z - p.p.Z)
			local out = Vector3.new(-d.Z, 0, d.X).Unit * sx
			if out:Dot(p.out) < 0 then
				out = -out
			end
			local low = math.min(pt, qt)
			local mid = Vector3.new((p.p.X + q.p.X) / 2, 0, (p.p.Z + q.p.Z) / 2) + out * (WALL_THICK / 2)
			local cf = CFrame.lookAlong(mid, if qt >= pt then -d.Unit else d.Unit) -- a wedge is high at its back (+Z)
			part(shell, "TunnelWall", Vector3.new(WALL_THICK, low - bottom, d.Magnitude + 0.1), cf + Vector3.new(0, (low + bottom) / 2, 0), C.concrete, Enum.Material.Concrete, r.id)
			local rise = math.abs(qt - pt)
			if rise >= 0.05 then
				local wd = Instance.new("WedgePart")
				wd.Name = "TunnelWall"
				wd.Anchored = true
				wd.Size = Vector3.new(WALL_THICK, rise, d.Magnitude + 0.04) -- lapped, so no seam stays open
				wd.CFrame = cf + Vector3.new(0, low + rise / 2, 0)
				wd.Color, wd.Material = C.concrete, Enum.Material.Concrete
				wd.TopSurface, wd.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
				wd:SetAttribute("RoadId", r.id)
				CollectionService:AddTag(wd, TAG)
				wd.Parent = shell
				count.TunnelShell += 1
			end
			if cut and pt - p.p.Y >= CUT_RAIL and qt - q.p.Y >= CUT_RAIL and p.cap == math.huge and q.cap == math.huge then
				local f, t = Vector3.new(p.p.X, pt, p.p.Z) + out, Vector3.new(q.p.X, qt, q.p.Z) + out
				local rail = part(F.Expressway, "WallRail", Vector3.new(0.8, 3, (t - f).Magnitude + 0.1), CFrame.lookAt(f, t) * CFrame.new(0, 1.5, -(t - f).Magnitude / 2), C.rail, Enum.Material.Metal, r.id)
				wallRails += 1
				table.insert(run, rail)
				runLen += (t - f).Magnitude
			else
				endRun()
			end
			table.insert(_G.MapV2Walls, { cut = cut, road = r.id, side = sx, roof = p.roof, a = Vector3.new(p.p.X, pt, p.p.Z), b = Vector3.new(q.p.X, qt, q.p.Z), capA = p.cap < p.top, capB = q.cap < q.top })
		end
		local a = 1
		while a < #S do
			if not (stands(S[a]) and stands(S[a + 1])) or S[a].roof ~= S[a + 1].roof then
				endRun()
				a += 1
				continue
			end
			local b = a + 1
			local function fits(e: number): boolean
				if S[e].roof ~= S[a].roof or not stands(S[e]) or flat(S[e].p - S[a].p) > TUNNEL_RUN then
					return false
				end
				local A, B = S[a], S[e]
				local at, bt = math.min(A.top, A.cap), math.min(B.top, B.cap)
				local u, L = Vector3.new(B.p.X - A.p.X, 0, B.p.Z - A.p.Z).Unit, flat(B.p - A.p)
				for m = a + 1, e - 1 do
					local v = Vector3.new(S[m].p.X - A.p.X, 0, S[m].p.Z - A.p.Z)
					local t = v:Dot(u)
					if (v - u * t).Magnitude > 0.1 or math.abs(math.min(S[m].top, S[m].cap) - (at + (bt - at) * t / L)) > 0.05 then
						return false
					end
				end
				return true
			end
			while b < #S and fits(b + 1) do
				b += 1
			end
			box(a, b)
			a = b
		end
		endRun()
		for k, st in S do
			if not st.roof and stands(st) then
				local nx = S[math.min(k + 1, #S)].p - S[math.max(k - 1, 1)].p
				table.insert(backfill, { p = st.p, out = st.out, dir = Vector3.new(nx.X, 0, nx.Z).Unit, top = math.min(st.top, st.cap), cut = cut })
			end
		end
	end
end

-- M2c: the outer wall of a ramp that runs onto a deck goes on past the ramp's own end, until it stands on the deck's wall line.
for _, rd in RD do
	local other = rd.r.cls == "ramp" and rd.r.mode == "elevated" and stemOf[rd][#rd.P]
	if not other or other.r.mode ~= "elevated" then
		continue
	end
	for _, sx in { -1, 1 } do
		local from: Vector3? = nil
		for i = 2, #rd.P do
			if rd.inside[i] ~= other then
				continue
			end
			local a, b = rd.P[i - 1], rd.P[i]
			if not rd.inside[i - 1] then
				a = (cutPoints(rd, a, b, other))
			end
			local d = Vector3.new(b.X - a.X, 0, b.Z - a.Z).Unit
			local n = math.ceil(flat(b - a) / 4)
			for k = 0, n do
				local p = a:Lerp(b, k / n) + Vector3.new(-d.Z, 0, d.X) * sx * (rd.w / 2 + 0.5)
				local h = near(p, 60, rd)[other]
				local free = h and h.d > other.w / 2
				if from and (free or flat(p - from) < 8) and flat(p - from) > 0.5 then
					part(F.Expressway, "DeckWall", Vector3.new(1, DECK_THICK + 3, (p - from).Magnitude + 0.6),
						CFrame.lookAt(from, p) * CFrame.new(0, (3 - DECK_THICK) / 2, -(p - from).Magnitude / 2), C.concrete, Enum.Material.Concrete, rd.r.id)
					wallCount += 1
				end
				from = if free then p else nil
			end
		end
	end
end
-- M2c: under each end of a bridge over a cut, a block from behind the cut's wall back to the end of the deck.
for id, cut in CUTS do
	local low, over
	for _, rd in RD do
		low = if rd.r.id == id then rd else low
		over = if rd.r.id == cut.bridge then rd else over
	end
	for _, e in if low and over then { 1, #over.P } else {} do
		local q = over.P[e]
		local h = near(q, 120, over)[low]
		local c = nil
		for i = 2, #low.P do
			if low.arc[i] >= h.s then
				c = low.P[i - 1]:Lerp(low.P[i], (h.s - low.arc[i - 1]) / (low.arc[i] - low.arc[i - 1]))
				break
			end
		end
		local out = Vector3.new(q.X - c.X, 0, q.Z - c.Z).Unit
		local near0, far0 = low.w / 2 + CUT_FACE + 9, h.d
		local top = math.min(over.P[1].Y, over.P[#over.P].Y) - DECK_THICK - 0.05
		local foot = c.Y - 3
		part(F.Expressway, "Abutment", Vector3.new(over.w + 4, top - foot, far0 - near0), CFrame.lookAlong(Vector3.new(c.X, (top + foot) / 2, c.Z) + out * (near0 + far0) / 2, out),
			C.concrete, Enum.Material.Concrete, over.r.id)
	end
end

-- M2b2/M2b3: guard rails along both edges of every ground road, except alleys and (M3b) anything but ramps and the highway inside a
-- town street grid (street_zones). Each side is one line 1 stud outside the edge through all of a piece's joints, walked every 2 studs, so rails
-- have neither gaps nor spikes at bends. Where the line would stand on paving (a pad, a corner patch) it moves out past it. Open
-- at other roads' mouths (only on the side they leave on), dealership plots, the Marketplace, car spawn points, turnaround pads
-- and barrier rows; 2 clear of walls. Every open stretch is kept in _G.MapV2RailGaps with its reason, for the coverage gate.
local railLen, railClasses = 0, {}
local railGaps, railWalked = {}, {}
do
	local allMarkers = HttpService:JSONDecode(table.concat(markerChunks))
	local lot = allMarkers.marketplace
	local solidOp = OverlapParams.new()
	solidOp.FilterType = Enum.RaycastFilterType.Include
	local solid: { Instance } = { city, workspace:FindFirstChild("Marketplace"), workspace:FindFirstChild("Dealerships") }
	solidOp.FilterDescendantsInstances = solid
	local WALL = { TunnelWall = true, PortalFace = true, DeckWall = true, Abutment = true, Pillar = true, Pier = true, Tower = true, PlotPad = true }
	local byPiece: { [Piece]: { RunInfo } } = {}
	local order = {}
	for _, ri in runInfo do
		if not byPiece[ri.pc] then
			byPiece[ri.pc] = {}
			table.insert(order, ri.pc)
		end
		table.insert(byPiece[ri.pc], ri)
	end
	local PAVED = { RoadStrip = true, CurveJoint = true, CornerPatch = true, JunctionPad = true, TurnaroundPad = true }
	local paving = {}
	for _, p in CollectionService:GetTagged(TAG) do
		-- M3e: a partial run lists only the paving near it: every ray costs time per listed part
		if (p:GetAttribute("Slab") or PAVED[p.Name]) and (not PARTIAL or #RAILS_OF > 0 or inGround(p.Position, 1000)) then
			table.insert(paving, p)
		end
	end
	local pavedParams = RaycastParams.new()
	pavedParams.FilterType = Enum.RaycastFilterType.Include
	pavedParams.FilterDescendantsInstances = paving
	local function pavedY(p: Vector3): (number?, Instance?)
		local hit = workspace:Raycast(p + Vector3.new(0, 4, 0), Vector3.new(0, -8, 0), pavedParams)
		if hit then
			return hit.Position.Y, hit.Instance
		end
		return nil, nil
	end
	local function railed(rd: any, p: Vector3): boolean -- M3b: no rail inside a town, whatever the class, except on ramps and the highway
		return rd.r.mode == "ground" and rd.r.cls ~= "alley" and (rd.r.cls == "ramp" or rd.r.cls == "highway" or not isStreet(p))
	end
	-- Roads that carry this one on at its end are no mouth: the rail runs up to them.
	local carriesOn: { [any]: { [any]: boolean } } = {}
	for _, rd in RD do
		carriesOn[rd] = {}
		for _, e in { 1, #rd.P } do
			for other in near(rd.P[e], 6, rd) do
				for _, oe in { 1, #other.P } do
					if not rd.r.closed and not other.r.closed and flat(other.P[oe] - rd.P[e]) < 3 and outDir(rd, e):Dot(outDir(other, oe)) < -0.5 then
						carriesOn[rd][other] = true
					end
				end
			end
		end
	end
	local function pastEnd(other: any, h: any, q: Vector3): boolean -- past the road's own end there is no corridor
		local P = other.P
		return not other.r.closed and ((h.s < 0.5 and (q - P[1]):Dot(outDir(other, 1)) < 0) or (h.s > other.L - 0.5 and (q - P[#P]):Dot(outDir(other, #P)) < 0))
	end
	-- A mouth: in another road's corridor, and 14 studs further out still in it (so that road leaves on this side: the far edge
	-- of a T and the outside of a hairpin stay railed).
	local function inMouth(p: Vector3, out: Vector3, skip: { [any]: boolean }, rd: any): boolean
		local q = p + out * 14
		for other, h in near(p, 40 + RAIL_GAP) do
			local lim = other.w / 2 + (if other.r.mode == "tunnel" then TUNNEL_GAP elseif other.r.cls == "ramp" or rd.r.cls == "ramp" then RAMP_GAP else RAIL_GAP)
			if not skip[other] and h.d < lim and math.abs(p.Y - h.y) < RAIL_DROP then
				local hq = near(q, 40 + RAIL_GAP)[other]
				if hq and hq.d < lim and not pastEnd(other, hq, q) then
					return true
				end
			end
		end
		return false
	end
	local function blocked(p: Vector3, dir: Vector3, rd: any): string?
		if onTurnPad(p) then
			return "turnaround"
		end
		for _, d in allMarkers.dealership_plots do
			local l = CFrame.lookAlong(Vector3.new(d.pos[1], p.Y, d.pos[3]), Vector3.new(d.look[1], 0, d.look[3])):PointToObjectSpace(p)
			if math.abs(l.X) < d.size[1] / 2 and l.Z < 0 and l.Z > -d.size[3] / 2 - 28 and math.abs(d.pos[2] - p.Y) < 10 then
				return "plot"
			end
			if d.road == rd.r.id and math.abs(l.X) < d.size[1] / 2 + 4 and math.abs(l.Z) < d.size[3] / 2 + 40 and math.abs(d.pos[2] - p.Y) < 15 then
				return "plot"
			end
		end
		if math.abs(p.X - lot.center[1]) < lot.size[1] / 2 + 6 and math.abs(p.Z - lot.center[3]) < lot.size[2] / 2 + 6 then
			return "marketplace"
		end
		for _, c in allMarkers.car_spawn_points do
			local v = Vector3.new(c.pos[1], c.pos[2], c.pos[3]) - p
			if flat(v) < 16 and math.abs(v.Y) < 10 then
				return "spawn"
			end
		end
		for _, q in deadAt do
			if flat(q - p) < math.sqrt((rd.w / 2 + 1) ^ 2 + 64) and math.abs(q.Y - p.Y) < 10 then
				return "barrier"
			end
		end
		for _, q in workspace:GetPartBoundsInBox(CFrame.lookAlong(p + Vector3.new(0, 0.4, 0), dir), Vector3.new(1, 2, 4), solidOp) do
			if WALL[q.Name] or (solid[2] and q:IsDescendantOf(solid[2])) or (solid[3] and q:IsDescendantOf(solid[3])) then
				return "wall"
			end
		end
		return nil
	end
	local laid: { [number]: { Vector3 } } = {} -- stations with a rail, in 8-stud cells
	local function cellOf(p: Vector3): number
		return math.floor(p.X / 8) * 10000 + math.floor(p.Z / 8)
	end
	local function hasRail(p: Vector3, within: number): boolean
		for dx = -1, 1 do
			for dz = -1, 1 do
				for _, q in laid[cellOf(p + Vector3.new(dx * 8, 0, dz * 8))] or {} do
					if (q - p).Magnitude < within then
						return true
					end
				end
			end
		end
		return false
	end
	-- One rail line. S: stations about 2 studs apart on the ground, 1 stud outside the edge; N: outward there; want: stations that
	-- should have a rail (others are skipped without counting); skip: roads that are no mouth here.
	local function railLine(S: { Vector3 }, N: { Vector3 }, want: { boolean }, skip: { [any]: boolean }, rd: any, side: string, fill: boolean)
		local off, why = {}, {}
		local onRoad: { [number]: boolean } = {} -- pushed out over another road's own slabs, not round a pad or a corner patch
		for k, p in S do
			breathe()
			off[k] = 0
			local last: Instance? = nil
			if want[k] then
				local y = nil
				local d, clear = 0, 0
				while d <= PUSH + 1 and clear < 2 do -- 1 stud past the paving, and nothing paved right behind either
					local py, on = pavedY(p + N[k] * (d - 1))
					if py then
						y, clear, last = py, 0, on
					else
						clear += 1
					end
					d += 1
				end
				-- The last paved sample was d - 4 studs out.
				if clear < 2 then
					why[k] = "mouth" -- paved as far as we look: another road leaves here
				elseif d > 3 then
					local lo, hi = d - 4, d - 3
					for _ = 1, 4 do
						local m = (lo + hi) / 2
						if pavedY(p + N[k] * m) then
							lo = m
						else
							hi = m
						end
					end
					off[k] = hi + 1
					onRoad[k] = last ~= nil and last:GetAttribute("RoadId") ~= rd.r.id and (last:GetAttribute("Slab") == true or last.Name == "RoadStrip")
					S[k] = Vector3.new(p.X, y :: number, p.Z)
				end
			end
		end
		-- M2d2: where another road leaves at more than about 45 degrees, its edge runs away from this road faster than a rail can follow.
		-- Those stations belong to the mouth: pushed out, they dragged the rail's end off across the grass.
		local steep = {}
		for k = 1, #S do
			for _, n in { k - 1, k + 1 } do
				if onRoad[k] and S[n] and not why[n] and off[k] - off[n] > 1.2 * flat(S[k] - S[n]) then
					steep[k] = true
				end
			end
		end
		for k in steep do
			why[k] = "mouth"
		end
		for k = 2, #S do -- move out gradually: at most 1 stud sideways per stud along
			if want[k] and want[k - 1] and not why[k - 1] then
				off[k] = math.max(off[k], off[k - 1] - (S[k] - S[k - 1]).Magnitude)
			end
		end
		for k = #S - 1, 1, -1 do
			if want[k] and want[k + 1] and not why[k + 1] then
				off[k] = math.max(off[k], off[k + 1] - (S[k + 1] - S[k]).Magnitude)
			end
		end
		for k = 1, #S do
			S[k] += N[k] * off[k]
		end
		local function lay(a: number, b: number) -- stations a..b: chords up to RAIL_LEN that stay within 0.2 sideways and 0.1 in height
			while a < b do
				local e = a + 1
				while e < b and (S[e + 1] - S[a]).Magnitude <= RAIL_LEN do
					local u = (S[e + 1] - S[a]).Unit
					local fits = true
					for k = a + 1, e do
						local v = S[k] - S[a]
						local miss = v - u * v:Dot(u)
						fits = fits and math.abs(miss.Y) < 0.1 and flat(miss) < 0.2
					end
					if not fits then
						break
					end
					e += 1
				end
				local p, q = S[a], S[e]
				local len = (q - p).Magnitude
				if len > 0.05 then
					part(if TOUGE[rd.r.cls] then F.Touge else F.Expressway, "GuardRail", Vector3.new(0.8, 3, len + 0.1),
						CFrame.lookAt(p, q) * CFrame.new(0, 1.5, -len / 2), C.rail, Enum.Material.Metal, rd.r.id)
					railCount += 1
					railLen += len
					railClasses[rd.r.cls] = (railClasses[rd.r.cls] or 0) + len
				end
				a = e
			end
			return
		end
		local s0, gap0, gapWhy = nil, nil, {}
		local walked = railWalked[rd.r.id] or { len = 0, rail = 0, cls = rd.r.cls }
		railWalked[rd.r.id] = walked
		local function closeGap(k: number)
			if gap0 then
				local len = 0
				for m = gap0 + 1, k do
					len += (S[m] - S[m - 1]).Magnitude
				end
				local main, most = "", 0
				for w, c in gapWhy do
					if c > most then
						main, most = w, c
					end
				end
				table.insert(railGaps, { road = rd.r.id, cls = rd.r.cls, side = side, len = len, why = main, from = S[gap0], to = S[k] })
				gap0, gapWhy = nil, {}
			end
		end
		for k = 1, #S + 1 do
			local reason: string? = "end"
			if k <= #S then
				if not want[k] or (fill and hasRail(S[k], 3)) then
					reason = "not railed"
				else
					local v = S[math.min(k + 1, #S)] - S[math.max(k - 1, 1)]
					local up = S[k] + Vector3.new(0, 1.5, 0)
					reason = why[k] or (if inMouth(up, N[k], skip, rd) then "mouth" else nil) or blocked(up, if flat(v) > 0.01 then v else Vector3.zAxis, rd)
					if not reason and pavedY(S[k]) then
						reason = "paved"
					end
					if not reason then -- never inside a road's own width, whatever its slabs look like there
						for o, h in near(S[k], 41) do
							if h.d < o.w / 2 + 0.5 and math.abs(S[k].Y - h.y) < RAIL_DROP and not pastEnd(o, h, S[k]) then -- M3h: pastEnd, or a T's far edge stays open
								reason = "paved"
							end
						end
					end
					if k > 1 and want[k - 1] then
						local step = (S[k] - S[k - 1]).Magnitude
						walked.len += step
						walked.rail += if reason then 0 else step
					end
				end
			end
			if not reason then
				s0 = s0 or k
				closeGap(k)
			else
				if reason ~= "end" and reason ~= "not railed" then
					gap0 = gap0 or k
					gapWhy[reason] = (gapWhy[reason] or 0) + 1
				else
					closeGap(math.min(k, #S))
				end
				if s0 then
					if k - s0 > 4 or (S[k - 1] - S[s0]).Magnitude >= 4 then -- a closed loop ends where it starts
						lay(s0, k - 1)
						for m = s0, k - 1 do
							local c = cellOf(S[m])
							laid[c] = laid[c] or {}
							table.insert(laid[c], S[m])
						end
					end
					s0 = nil
				end
			end
		end
	end

	local function relevant(rd: any): boolean -- partial: the picked roads, and those that share an end with one (their rails must be known)
		local yes = not PARTIAL or picked[rd.r.id] or railsOf[rd.r.id]
		for _, e in if yes then {} else { 1, #rd.P } do
			for o in near(rd.P[e], 6, rd) do
				yes = yes or picked[o.r.id]
			end
		end
		return yes
	end
	for _, pc in order do
		local rd = pc.rd
		if rd.r.mode ~= "ground" or rd.r.cls == "alley" or not relevant(rd) then
			continue
		end
		local list = byPiece[pc]
		local skip = table.clone(carriesOn[rd])
		skip[rd] = true
		for _, sx in { -1, 1 } do
			local x = sx * (rd.w / 2 + 1)
			local function off(ri: RunInfo, side: number): Vector3
				return (ri.topCf * CFrame.new(x, 0, side * ri.len / 2)).Position
			end
			local line = { off(list[1], 1) }
			for k = 2, #list do
				local i, j = list[k - 1], list[k]
				local q, c = (off(i, -1) + off(j, 1)) / 2, (i.b + j.a) / 2
				local v = Vector3.new(q.X - c.X, 0, q.Z - c.Z)
				local f = (x / math.max(v.Magnitude, 1)) ^ 2 -- out to where the two edges cross, if the bend leaves room for it
				if math.sqrt(math.max(x * x * f - x * x, 0)) < math.min(i.len, j.len) * 0.8 then
					q += v * (f - 1)
				end
				table.insert(line, q)
			end
			table.insert(line, off(list[#list], -1))
			local S, N, want = {}, {}, {} -- stations: every joint, and every 2 studs between
			for k = 2, #line do
				local right = list[k - 1].topCf.RightVector * sx
				local out = Vector3.new(right.X, 0, right.Z).Unit
				local n = math.max(1, math.ceil((line[k] - line[k - 1]).Magnitude / 2))
				for j = if k == 2 then 0 else 1, n do
					local p = line[k - 1]:Lerp(line[k], j / n)
					table.insert(S, p)
					table.insert(N, out)
					table.insert(want, railed(rd, p))
				end
			end
			railLine(S, N, want, skip, rd, if sx == 1 then "R" else "L", false)
		end
	end

	-- Round the outside of a corner where two roads end at one node (the rails of each stop at its own end): along one road's outer
	-- edge, round the node, and back along the other's, wherever no rail stands yet.
	local done = {}
	for _, rd in RD do
		if rd.r.closed or rd.r.mode ~= "ground" or rd.r.cls == "alley" or not relevant(rd) then
			continue
		end
		for _, e in { 1, #rd.P } do
			if rd.r.cls == "ramp" and stemOf[rd][e] then -- M2d: two ramps that start on a third road make no corner
				continue
			end
			local node = rd.P[e]
			local key = math.floor(node.X) * 20000 + math.floor(node.Z)
			if done[key] then
				continue
			end
			local arms = {}
			for o in near(node, 6) do
				for _, oe in { 1, #o.P } do
					if not o.r.closed and flat(o.P[oe] - node) < 3 and math.abs(o.P[oe].Y - node.Y) < SAME_LEVEL then
						local d = outDir(o, oe)
						table.insert(arms, { rd = o, e = oe, d = d, a = math.atan2(d.Z, d.X) })
						done[math.floor(o.P[oe].X) * 20000 + math.floor(o.P[oe].Z)] = true
					end
				end
			end
			if #arms < 2 then
				continue
			end
			table.sort(arms, function(p, q)
				return p.a < q.a
			end)
			for k, A in arms do
				local B = arms[k % #arms + 1]
				local turn = (B.a - A.a) % (2 * math.pi) - math.pi
				if turn < math.rad(2) then
					continue
				end
				local S, N, want, skip = {}, {}, {}, { [A.rd] = true, [B.rd] = true }
				local function along(arm: any, right: number, rev: boolean)
					local rows = {}
					local o = arm.rd
					local s = 0
					while s <= math.min(50, o.L) do
						local at = if arm.e == 1 then s else o.L - s
						local i = 2
						while i < #o.P and o.arc[i] < at do
							i += 1
						end
						local p = o.P[i - 1]:Lerp(o.P[i], (at - o.arc[i - 1]) / math.max(o.arc[i] - o.arc[i - 1], 0.01))
						local d = Vector3.new(o.P[i].X - o.P[i - 1].X, 0, o.P[i].Z - o.P[i - 1].Z).Unit * (if arm.e == 1 then 1 else -1)
						local n = Vector3.new(-d.Z, 0, d.X) * right
						table.insert(rows, if rev then #rows + 1 else 1, { p + n * (o.w / 2 + 1), n, railed(o, p) })
						s += 2
					end
					for _, r in rows do
						table.insert(S, r[1])
						table.insert(N, r[2])
						table.insert(want, r[3])
					end
				end
				along(A, 1, false) -- from 50 studs out to the node, on the side the gap is on (+90 degrees)
				local R0, R1 = A.rd.w / 2 + 1, B.rd.w / 2 + 1
				local n = math.ceil(turn * math.max(R0, R1) / 2)
				for m = 1, n - 1 do
					local t = A.a + math.pi / 2 + turn * m / n
					local out = Vector3.new(math.cos(t), 0, math.sin(t))
					table.insert(S, node + out * (R0 + (R1 - R0) * m / n))
					table.insert(N, out)
					table.insert(want, railed(A.rd, node) or railed(B.rd, node))
				end
				along(B, -1, true)
				railLine(S, N, want, skip, A.rd, "corner", true)
			end
		end
	end
end
_G.MapV2RailGaps, _G.MapV2RailWalked = railGaps, railWalked

-- Pier decks (2f): a low kerb across the deck at the outer (dead) end.
local kerbs = 0
for _, pc in pieces do
	local r = pc.rd.r
	if r.mode == "bridge" and r.id:match("^pier_") then
		for _, e in { { 1, 2 }, { #pc.P, #pc.P - 1 } } do
			local p, q = pc.P[e[1]], pc.P[e[2]]
			local alone = true
			for other, h in near(p, 80, pc.rd) do
				if math.abs(p.Y - h.y) < NEAR_DY then
					alone = false
				end
			end
			if alone then
				local cf = CFrame.lookAt(p, Vector3.new(q.X, p.Y, q.Z)) * CFrame.new(0, (pc.rd.rank * 0.02) + 0.5, -0.5)
				part(F.Expressway, "Kerb", Vector3.new(r.width, 1, 1), cf, C.concrete, Enum.Material.Concrete, r.id)
				kerbs += 1
			end
		end
	end
end

-- M2b: a pillar's face stays 4 studs outside every ground road that passes under its deck.
local function overGroundRoad(q: Vector3): boolean
	if plaza and math.max(math.abs(q.X - plaza.center[1]) - plaza.size[1] / 2, math.abs(q.Z - plaza.center[3]) - plaza.size[2] / 2) < 6 + 3 then
		return true -- 3: half a pillar
	end
	for _, o in RD do
		if o.r.mode == "ground" then
			local lim = o.w / 2 + 4 + 3 -- 3: half a pillar
			for i = 2, #o.P do
				local a, b = o.P[i - 1], o.P[i]
				if math.abs(a.X - q.X) < lim + 40 and math.abs(a.Z - q.Z) < lim + 40 and a.Y < q.Y - 10 then
					local d = Vector3.new(b.X - a.X, 0, b.Z - a.Z)
					local v = Vector3.new(q.X - a.X, 0, q.Z - a.Z)
					local t = math.clamp(v:Dot(d) / math.max(d:Dot(d), 0.01), 0, 1)
					if (v - d * t).Magnitude < lim then
						return true
					end
				end
			end
		end
	end
	return false
end

-- M3c: no pillar in the scramble square or within 6 of it (overGroundRoad), so a deck over it gets a support where its centreline is
-- 9.5 outside each side: one pillar if that spot is clear, else a bent (a column each side, clear of the ground roads, and a beam under
-- the deck). Keeps the span over the square near 220.
local plazaSup = {}
if plaza then
	local function out(q: Vector3): number
		return math.max(math.abs(q.X - plaza.center[1]) - plaza.size[1] / 2, math.abs(q.Z - plaza.center[3]) - plaza.size[2] / 2) - 9.5
	end
	for _, rd in RD do
		if rd.r.mode ~= "elevated" then
			continue
		end
		for i = 2, #rd.P do
			local a, b = rd.P[i - 1], rd.P[i]
			local da, db = out(a), out(b)
			if (da < 0) == (db < 0) then
				continue
			end
			local q = a:Lerp(b, da / (da - db))
			local top = q.Y - DECK_THICK
			local function column(c: Vector3)
				local g = groundY(c.X, c.Z, top) or -40
				part(F.Expressway, "Pillar", Vector3.new(6, top - g + 2, 6), CFrame.new(c.X, (top + g - 2) / 2, c.Z), C.concrete, Enum.Material.Concrete, rd.r.id)
			end
			local g = groundY(q.X, q.Z, top) or -40
			if not otherSlabIn(q, g - 2, top - 14, 6, rd.r.id) and not overGroundRoad(q) then
				column(q)
				table.insert(plazaSup, ("%s pillar (%.0f, %.0f)"):format(rd.r.id, q.X, q.Z))
				continue
			end
			local side = Vector3.new(-(b - a).Z, 0, (b - a).X).Unit
			local legs = {}
			for _, sgn in { -1, 1 } do
				for k = 0, rd.w / 2 + 150, 1 do -- M3c: west of the deck, sb_031 and sb_029 fill 120 studs
					local c = q + side * sgn * k
					if not overGroundRoad(c) and not otherSlabIn(c, (groundY(c.X, c.Z, top) or -40) - 2, top - 14, 6, rd.r.id) then
						table.insert(legs, c)
						break
					end
				end
			end
			if #legs < 2 then
				table.insert(plazaSup, ("%s NO CLEAR SPOT at (%.0f, %.0f)"):format(rd.r.id, q.X, q.Z))
				continue
			end
			for _, c in legs do
				column(c)
			end
			local mid, across = (legs[1] + legs[2]) / 2, Vector3.new(legs[2].X - legs[1].X, 0, legs[2].Z - legs[1].Z)
			part(F.Expressway, "Pillar", Vector3.new(6, 5, across.Magnitude + 6), CFrame.lookAt(Vector3.new(mid.X, top - 2.5, mid.Z), Vector3.new(mid.X, top - 2.5, mid.Z) + across),
				C.concrete, Enum.Material.Concrete, rd.r.id)
			table.insert(plazaSup, ("%s bent (%.0f, %.0f) legs %.0f apart"):format(rd.r.id, q.X, q.Z, across.Magnitude))
		end
	end
end

-- Pillars, towers, piers (whole road, from the JSON points).
for _, rd in RD do
	local r, P, w = rd.r, rd.P, rd.w
	if r.mode == "elevated" then
		-- Pillars about every PILLAR_EVERY studs along the road, down to the terrain.
		local dist = PILLAR_EVERY / 2
		for i = 2, #P do
			dist += (P[i] - P[i - 1]).Magnitude
			if dist >= PILLAR_EVERY then
				dist = 0
				-- M1g: never in another road's lane (7 stood in kirigaoka_gate, central_ave, circuit_rd, th_1, kn_1,
				-- bamboo_lane): try this point, then up to 4 points either way; none clear → no pillar here.
				local function try(k: number): boolean
					local q = P[i + k]
					if not q then
						return false
					end
					local top = q.Y - DECK_THICK
					local g = groundY(q.X, q.Z, top) or -40
					if otherSlabIn(q, g - 2, top - 14, 6, r.id) or overGroundRoad(q) then
						return false
					end
					if top - g > 1 then
						part(F.Expressway, "Pillar", Vector3.new(6, top - g + 2, 6), CFrame.new(q.X, (top + g - 2) / 2, q.Z), C.concrete,
							Enum.Material.Concrete, r.id)
					end
					return true
				end
				local placed = false
				for _, k in { 0, 1, -1, 2, -2, 3, -3, 4, -4 } do
					placed = placed or try(k)
				end
				-- M2b: skipping it would leave a gap of 300; a pillar on each side of the road instead.
				if not placed then
					for _, s in { -1, 1 } do
						local _ = try(s * 5) or try(s * 6) or try(s * 7) or try(s * 8)
					end
				end
			end
		end
	elseif r.id == "kaiko_bridge" then
		-- Two towers at ¼ and ¾ of the length: a column on each side and a crossbeam.
		local total, acc = 0, {}
		for i = 2, #P do
			total += (P[i] - P[i - 1]).Magnitude
			acc[i] = total
		end
		for _, frac in { 0.25, 0.75 } do
			local i = 2
			while acc[i] < total * frac do
				i += 1
			end
			local p, cf = P[i], CFrame.lookAt(P[i - 1], P[i]).Rotation
			local topY = p.Y + 90
			for _, sx in { -(w / 2 + 6), w / 2 + 6 } do
				local base = CFrame.new(p) * cf * CFrame.new(sx, 0, 0)
				local g = groundY(base.X, base.Z, p.Y - DECK_THICK) or -40
				part(F.Expressway, "Tower", Vector3.new(8, topY - g, 8), CFrame.new(base.X, (topY + g) / 2, base.Z) * cf, C.concrete,
					Enum.Material.Concrete, r.id)
			end
			part(F.Expressway, "Tower", Vector3.new(w + 20, 8, 8), CFrame.new(p.X, topY - 4, p.Z) * cf, C.concrete, Enum.Material.Concrete, r.id)
		end
		-- Abutments: a block across the deck at each end, 8 along the road, down to the terrain (below the deck).
		for _, e in { { P[1], P[2] }, { P[#P], P[#P - 1] } } do
			local cf = CFrame.lookAt(e[1], Vector3.new(e[2].X, e[1].Y, e[2].Z)).Rotation -- level
			local c = (CFrame.new(e[1]) * cf * CFrame.new(0, 0, -4)).Position -- 4 studs in from the end
			local top = c.Y - DECK_THICK
			local g = groundY(c.X, c.Z, top) or -40
			if top - g > 1 then
				part(F.Expressway, "Abutment", Vector3.new(w + 2, top - g, 8), CFrame.new(c.X, (top + g) / 2, c.Z) * cf, C.concrete,
					Enum.Material.Concrete, r.id)
			end
		end
	elseif r.mode == "bridge" then
		-- Piers every PIER_EVERY studs along the deck, down to the lake or sea bed (rays ignore water).
		local nextAt, acc = PIER_EVERY, 0
		for i = 2, #P do
			local seg = (P[i] - P[i - 1]).Magnitude
			while seg > 0 and acc + seg >= nextAt do
				local p = P[i - 1]:Lerp(P[i], (nextAt - acc) / seg)
				local top = p.Y - DECK_THICK
				local g = groundY(p.X, p.Z, top) or -40
				if top - g > 1 then
					part(F.Expressway, "Pier", Vector3.new(8, top - g, 8), CFrame.new(p.X, (top + g) / 2, p.Z) * CFrame.lookAt(P[i - 1], Vector3.new(P[i].X, P[i - 1].Y, P[i].Z)).Rotation,
						C.concrete, Enum.Material.Concrete, r.id)
				end
				nextAt += PIER_EVERY
			end
			acc += seg
		end
	end
end

-- Pass 2: make the terrain follow the ground roads. Rays first (so fills don't change what later rays see), then all
-- fills, then all clears (clears win), then the tunnels.
-- Ground slabs: fill where the centre or either end is > 1 above the terrain, deep enough to reach it (at least 12).
-- Skirt (2g): beside ground slabs, terrain at road-edge height for SKIRT studs, then steps down to the natural ground
-- over BLEND studs, where the ground beside is more than 1 below the edge. Not over water or another road.
-- Bridge decks: no fill; clear only where terrain rises above the deck bottom, so lake and sea water stay.
local fills, clears, skirts = {}, {}, {}
local lumps, lumpPasses = {}, 0
if not SURFACE_ONLY or PARTIAL then
	for _, c in conform do
		local touches = false -- partial: only under the picked roads (a clear beside a cut also eats the bank behind its wall)
		for z = if PARTIAL and not picked[c.id] then math.huge else -c.len / 2, c.len / 2, math.min(c.len, 16) do
			touches = touches or inGround((c.cf * CFrame.new(0, 0, z)).Position)
		end
		if not touches then
			continue
		end
		local maxGap, above = -math.huge, false
		local zs = { 0, -c.len / 2, c.len / 2 }
		if c.bridge then -- M1g: every 8 studs (terrain between the three samples stood 0.7 through the spur deck)
			for z = -c.len / 2 + 8, c.len / 2 - 8, 8 do
				table.insert(zs, z)
			end
		end
		for _, z in zs do
			-- M1g: bridge decks also sample both edges (a river bank rose 4-5 onto the Ryusei deck's north edge)
			for _, x in if c.bridge then { 0, -c.w / 2, c.w / 2 } else { 0 } do
				local p = (c.cf * CFrame.new(x, -c.thick / 2, z)).Position
				local g = groundY(p.X, p.Z, p.Y + 60)
				local gap = g and p.Y - g or 12
				if x == 0 then
					maxGap = math.max(maxGap, gap)
				end
				above = above or gap < 1 -- terrain within 1 below the slab bottom, or higher
			end
		end
		if not c.bridge and maxGap > 1 then
			table.insert(fills, { c = c, depth = math.max(12, maxGap + 2) })
		end
		if not c.bridge or above then
			table.insert(clears, c)
		end
		if not c.bridge then
			local top = c.cf * CFrame.new(0, c.thick / 2, 0) -- centre of the top face
			local n = math.max(1, math.ceil(c.len / 32))
			for k = 1, n do
				local z = -c.len / 2 + c.len * (k - 0.5) / n
				for _, sx in { -1, 1 } do
					local edge = (top * CFrame.new(sx * c.w / 2, 0, z)).Position
					local near1 = (top * CFrame.new(sx * (c.w / 2 + SKIRT / 2), 0, z)).Position
					local far = (top * CFrame.new(sx * (c.w / 2 + SKIRT + BLEND), 0, z)).Position
					local wHit = workspace:Raycast(near1 + Vector3.new(0, 60, 0), Vector3.new(0, -400, 0), waterParams)
					local g1 = wHit and wHit.Position.Y
					if wHit and wHit.Material ~= Enum.Material.Water and g1 and g1 < edge.Y - 1 and not onSlab(Vector3.new(near1.X, edge.Y, near1.Z), 4, 0) then
						local gf = groundY(far.X, far.Z, edge.Y + 60) or g1
						table.insert(skirts, { top = top, z = z, sx = sx, len = c.len / n, edgeY = edge.Y, g1 = g1, gf = math.min(gf, edge.Y), w = c.w, id = c.id,
							mat = wHit.Material })
					end
				end
			end
		end
	end
	for _, f in fills do
		local c = f.c
		workspace.Terrain:FillBlock(c.cf * CFrame.new(0, -c.thick / 2 - f.depth / 2, 0), Vector3.new(c.w + 4, f.depth, c.len), Enum.Material.Ground)
	end
	for _, s in skirts do
		local mat = if s.mat == Enum.Material.Air then Enum.Material.Ground else s.mat
		-- Shoulder: edge height, SKIRT wide; then 3 steps of BLEND/3 down toward the far ground.
		local blocks = { { s.w / 2, SKIRT, s.edgeY - 0.1 } }
		for k = 1, 3 do
			table.insert(blocks, { s.w / 2 + SKIRT + (k - 1) * BLEND / 3, BLEND / 3, s.edgeY - (s.edgeY - s.gf) * k / 4 })
		end
		local bottom = math.min(s.g1, s.gf) - 4
		for _, b in blocks do
			local h = b[3] - bottom
			local cx = s.sx * (b[1] + b[2] / 2)
			local p = (s.top * CFrame.new(cx, 0, s.z)).Position
			if h > 0.5 and not otherSlabIn(p, bottom, b[3], math.max(b[2], s.len) / 2 + 3, s.id) then
				workspace.Terrain:FillBlock(CFrame.new(p.X, bottom + h / 2, p.Z) * s.top.Rotation, Vector3.new(b[2], h, s.len + 2), mat)
			end
		end
	end
	-- M2c: no gap under the deck's edge where a ground ramp leaves it.
	for _, rd in RD do
		local other = rd.r.cls == "ramp" and rd.r.mode == "ground" and stemOf[rd][1]
		if other and other.r.mode == "elevated" then
			for i = 1, #rd.P do
				if rd.arc[i] < 100 then
					workspace.Terrain:FillCylinder(CFrame.new(rd.P[i] - Vector3.new(0, DECK_THICK + 0.6 + 6, 0)), 12, rd.w / 2 + 10, Enum.Material.Ground)
				end
			end
		end
	end
	for k = #pads, 1, -1 do
		if not inGround(pads[k].cf.Position, pads[k].r) then
			table.remove(pads, k)
		end
	end
	for _, pd in pads do
		workspace.Terrain:FillCylinder(pd.cf * CFrame.new(0, -THICK - (pd.depth or 12) / 2, 0), pd.depth or 12, pd.r, Enum.Material.Ground)
	end
	for _, pd in pads do
		workspace.Terrain:FillCylinder(pd.cf * CFrame.new(0, 3.5, 0), 13, pd.r, Enum.Material.Air)
		workspace.Terrain:FillCylinder(pd.cf * CFrame.new(0, 5.25, 0), 9.5, pd.r + 4, Enum.Material.Air) -- beside it: only above the surface
	end
	for _, c in clears do
		-- Under the road (its width only): from 3 below the surface to 10 above, so 4-stud voxels can't show through.
		-- Beside it (3 studs each side): only above the surface, so the skirt beside the edge stays (no trench).
		workspace.Terrain:FillBlock(c.cf * CFrame.new(0, (c.thick / 2 - 3 + 10) / 2, 0), Vector3.new(c.w, 13, c.len + 2), Enum.Material.Air)
		workspace.Terrain:FillBlock(c.cf * CFrame.new(0, c.thick / 2 + 0.5 + 4.75, 0), Vector3.new(c.w + 6, 9.5, c.len + 2), Enum.Material.Air)
		if c.bridge then
			-- M1g: grass voxels just under a deck that meets a bank grow blades up through it (Ryusei); plain Ground there.
			local top = (c.cf * CFrame.new(0, c.thick / 2, 0)).Position
			local reach = math.max(c.w, c.len) / 2 + 4
			local region = Region3.new(top - Vector3.new(reach, 10, reach), top + Vector3.new(reach, 2, reach)):ExpandToGrid(4)
			for _, m in { Enum.Material.Grass, Enum.Material.LeafyGrass } do
				workspace.Terrain:ReplaceMaterial(region, 4, m, Enum.Material.Ground)
			end
		end
	end
	-- M1g: the curve wedges too (from 3 below their top to 10 above); terrain stood up to 1.3 through them.
	for _, wd in wedges do
		local up = if wd.CFrame.RightVector.Y > 0 then 1 else -1
		workspace.Terrain:FillBlock(wd.CFrame * CFrame.new(up * (THICK / 2 + 3.5), 0, 0), Vector3.new(13, wd.Size.Y, wd.Size.Z), Enum.Material.Air)
		workspace.Terrain:FillBlock(wd.CFrame * CFrame.new(up * (THICK / 2 + 5.25), 0, 0), Vector3.new(9.5, wd.Size.Y + 8, wd.Size.Z + 8), Enum.Material.Air)
	end
	-- Pass 3: carve the tunnels.
	for _, c in carve do
		-- A 4-stud layer of plain Ground right under the carve: grass voxels there grow blades up through the road slab.
		workspace.Terrain:FillBlock(c.cf * CFrame.new(0, -c.size.Y / 2 - 2, 0), Vector3.new(c.size.X, 4, c.size.Z), Enum.Material.Ground)
		workspace.Terrain:FillBlock(c.cf, c.size, Enum.Material.Air)
		-- ...and no grass near the tunnel floor at all (blades also grow in from the sides).
		local low = (c.cf * CFrame.new(0, -c.size.Y / 2, 0)).Position
		local reach = math.max(c.size.X, c.size.Z) / 2 + 4
		local region = Region3.new(low - Vector3.new(reach, 8, reach), low + Vector3.new(reach, 7, reach)):ExpandToGrid(4)
		for _, m in { Enum.Material.Grass, Enum.Material.LeafyGrass } do
			workspace.Terrain:ReplaceMaterial(region, 4, m, Enum.Material.Ground)
		end
	end

	-- M2b3: the ground behind the open cuts' walls comes up to their top, then falls 1 in 2 until it meets the natural ground.
	task.wait(0.5)
	local banks = {}
	for _, f in backfill do
		breathe()
		-- M2c: beside a cut, level out to the bank of the cut, if there is one within 70 studs.
		local level = false
		if f.cut then
			for o = WALL_THICK + 4, 70, 4 do
				level = level or (groundY(f.p.X + f.out.X * o, f.p.Z + f.out.Z * o, f.top + 60) or -math.huge) > f.top - 1.3
			end
		end
		for o = WALL_THICK + 1, if level then 69 else WALL_THICK + 25, 4 do
			local p = f.p + f.out * (o + 3)
			local want = f.top - 0.3 - (if level then 0 else math.max(o - WALL_THICK - 5, 0) / 2)
			local g = groundY(p.X, p.Z, want + 60) or f.p.Y
			if g > want - 0.3 then
				break
			end
			if not otherSlabIn(Vector3.new(p.X, want, p.Z), g, want, 4, "") then
				table.insert(banks, { cf = CFrame.lookAlong(Vector3.new(p.X, (want + g) / 2 - 3, p.Z), f.dir), size = Vector3.new(6, want - g + 2, WALL_STEP + 2) }) -- filled to 2 under `want`: terrain is drawn 2 over its fill (M2d; the banks stood 1.7 over the walls)
			end
		end
	end
	for _, b in banks do
		workspace.Terrain:FillBlock(b.cf, b.size, Enum.Material.Grass)
	end
	for _, d in if PARTIAL then {} else DIPS do
		for x = d.x0, d.x1, 2 do
			local y = d.y0 + (d.y1 - d.y0) * (x - d.x0) / (d.x1 - d.x0)
			for z = d.z0, d.z1, 4 do
				workspace.Terrain:FillBlock(CFrame.new(x, y - (z - d.z0) * 0.075 - 3, z), Vector3.new(4, 6, 4), Enum.Material.Grass)
			end
		end
	end

	-- M2b3: ground left standing on the strip at the foot of the tunnel walls. The same cut twice empties a voxel no further, so each
	-- pass reaches a stud deeper into the wall.
	for pass = 1, 6 do
		task.wait(0.5) -- terrain raycasts see an edit only after a frame
		local left = {}
		for _, s in shoulders do
			breathe()
			local n = math.ceil(s.len / 2)
			for i = 0, n do
				local at = s.top * CFrame.new(0, 0, (i / n - 0.5) * s.len)
				for _, x in { -1.4, 0, 1.2 } do
					if workspace:Raycast((at * CFrame.new(x * s.out, 10, 0)).Position, Vector3.new(0, -9.85, 0), rayParams) then
						table.insert(left, at * CFrame.new(s.out * ((5 + pass) / 2 - 3.4), 3.5, 0))
						break
					end
				end
			end
		end
		for _, cf in left do
			workspace.Terrain:FillBlock(cf, Vector3.new(5 + pass, 13, 6), Enum.Material.Air)
		end
		shoulderLeft = #left
		if #left == 0 then
			break
		end
	end

	-- M1h Pass 4: one clear leaves partly filled 4-stud voxels standing at slab edges and on narrow curve wedges. Measure the
	-- terrain over every road surface (and lumps over 0.5 up to 2 studs beside it) and clear it, until none is left (at most 5 times).
	local function sweep(top: CFrame, beside: boolean, inward: number?)
		local u = top.UpVector
		if workspace:Raycast(top.Position + u * 10, u * (if beside then -9.5 else -9.9), rayParams) then
			table.insert(lumps, { top = top * CFrame.new(inward or 0, 0, 0), beside = beside })
		end
	end
	while lumpPasses < 5 do
		task.wait(0.5) -- terrain raycasts see an edit only after a frame
		lumps = {}
		for _, p in CollectionService:GetTagged(TAG) do
			breathe()
			if not inGround(p.Position, 80) then
				continue
			end
			local sz, slabCf = p.Size, p.CFrame
			local round = p:IsA("Part") and p.Shape == Enum.PartType.Cylinder
			if round then -- M3f: a round pad stands on its X axis: read it as a flat square, Y up
				sz, slabCf = Vector3.new(sz.Y, sz.X, sz.Z), CFrame.fromMatrix(p.Position, slabCf.UpVector, slabCf.RightVector)
			end
			if p:GetAttribute("Slab") or round or (p.Name == "JunctionPad" and p.ClassName == "Part") then -- M3b: a flat square pad sweeps like a slab
				local cut = CUTS[p:GetAttribute("RoadId")]
				local walled = cut and math.max(math.abs(p.Position[cut.axis] - cut.from), math.abs(p.Position[cut.axis] - cut.to)) < cut.to - cut.from
				local w = if p.Name == "tunnel" then sz.X + 2 * WALL_FACE - 1 elseif walled then sz.X else sz.X + 4 -- a tunnel's or cut's edge is its wall
				local nx, nz = math.ceil(w / 4), math.ceil(sz.Z / 4)
				for ix = 0, nx do
					local x = (ix / nx - 0.5) * w
					local beside = math.abs(x) > sz.X / 2
					-- keep the 6-wide clear on the road (in a tunnel it may reach into the wall)
					local inward = if beside or p.Name == "tunnel" then 0 else math.clamp(x, 3 - sz.X / 2, sz.X / 2 - 3) - x
					for iz = 0, nz do
						sweep(slabCf * CFrame.new(x, sz.Y / 2, (iz / nz - 0.5) * sz.Z), beside, inward)
					end
				end
			elseif p:IsA("WedgePart") and p.Name ~= "RoadStrip" and p.Name ~= "TunnelWall" then
				local side = if p.CFrame.RightVector.Y > 0 then 1 else -1
				local top = p.CFrame * CFrame.new(side * sz.X / 2, 0, 0) * CFrame.Angles(0, 0, -side * math.pi / 2) -- Y up
				local n = math.ceil(math.max(sz.Y, sz.Z) / 3)
				for iy = 0, n do
					for iz = iy, n do -- the wedge's solid half
						sweep(top * CFrame.new(-side * (iy / n - 0.5) * sz.Y, 0, (iz / n - 0.5) * sz.Z), false)
					end
				end
			end
		end
		if #lumps == 0 then
			break
		end
		lumpPasses += 1
		for _, l in lumps do
			-- On the road from 3 below the surface; beside it from 1 below, so the skirt stays.
			local low = if l.beside then -1 else -3
			local size = if l.beside then 6 else 5 + lumpPasses -- wider every pass: the same cut twice empties a voxel no further
			workspace.Terrain:FillBlock(l.top * CFrame.new(0, (low + 10) / 2, 0), Vector3.new(size, 10 - low, size), Enum.Material.Air)
		end
	end
	-- M2b3: grass voxels right under a road grow blades up through it: plain Ground there. Pieces over water are left alone.
	for _, p in CollectionService:GetTagged(TAG) do
		if not inGround(p.Position, 80) or not (p:GetAttribute("Slab") or p.Name == "CornerPatch" or p.Name == "TurnaroundPad" or p.Name == "JunctionPad" or p.Name == "CurveJoint") then
			continue
		end
		breathe()
		local cf, s = p.CFrame, p.Size
		local r, u, l = cf.RightVector, cf.UpVector, cf.LookVector
		local e = (Vector3.new(math.abs(r.X), math.abs(r.Y), math.abs(r.Z)) * s.X + Vector3.new(math.abs(u.X), math.abs(u.Y), math.abs(u.Z)) * s.Y
			+ Vector3.new(math.abs(l.X), math.abs(l.Y), math.abs(l.Z)) * s.Z) / 2
		local region = Region3.new(p.Position - e - Vector3.new(0, 6, 0), p.Position + e):ExpandToGrid(4)
		local mats, occ = workspace.Terrain:ReadVoxels(region, 4)
		local base = region.CFrame.Position - region.Size / 2
		local changed, water = false, false
		for x, plane in ipairs(mats) do -- ipairs: the table also has a Size key
			for y, row in plane do
				for z, m in row do
					if m == Enum.Material.Water then
						water = true
					elseif m == Enum.Material.Grass or m == Enum.Material.LeafyGrass then
						local q = cf:PointToObjectSpace(base + Vector3.new(x * 4 - 2, y * 4 - 2, z * 4 - 2))
						if math.abs(u.Y) < 0.5 or (math.abs(q.X) < s.X / 2 + 2 and math.abs(q.Z) < s.Z / 2 + 2) then
							row[z] = Enum.Material.Ground
							changed = true
						end
					end
				end
			end
		end
		if changed and not water then
			workspace.Terrain:WriteVoxels(region, 4, mats, occ)
		end
	end
end -- not SURFACE_ONLY

local missing = {}
for _, rd in RD do
	if (built[rd.r.id] or 0) == 0 then
		table.insert(missing, rd.r.id)
	end
end
local tl = {}
for id, v in tunnelLen do
	table.insert(tl, ("%s %d/%d"):format(id, v.covered, v.open))
end
table.sort(tl)
local pl = {}
for id, v in patchAt do
	table.insert(pl, id .. " " .. v)
end
table.sort(pl)
local railBy = {}
for cls, len in railClasses do
	table.insert(railBy, ("%s %.0f"):format(cls, len))
end
local msg = string.format("BuildRoads%s: gores %d, wall rails %d; strips %d (%d wedges), joints left not flush %d [%s], bends with a pinched inside %d; rail length %.0f (%s); Roads %d, Expressway %d, Touge %d, TunnelShell %d; points merged away %d; mouth cuts %d (shared-node yields %d, junction pads %d, %d of them one flat slab); corner patches %d (%s); slivers filled %d; curve wedges %d (widest gap left %.2f); turnaround pads %d, barrier rows %d (no room for a circle: %s); open ends %d%s; rails %d, deck walls %d, kerbs %d, portal faces %d; tunnel boxes %d; conform %d (fills %d, skirt chunks %d); terrain sweep passes %d, spots left %d, at tunnel walls %d; tunnels covered/open %s; roads without parts: %s",
	if PARTIAL then " (only " .. table.concat(ONLY, " ") .. ")" elseif SURFACE_ONLY then " (surface only, no terrain writes)" else "", gores, wallRails, strips, stripWedges, unflush, unflushAt, sharp, railLen, table.concat(railBy, ", "),
	count.Roads, count.Expressway, count.Touge, count.TunnelShell, count.merged, nCuts, sharedCount, junctionPads, flatPads, cornerPatches, table.concat(pl, ", "), slivers, jointWedges, jointGap, turnPads, stubs, table.concat(noCircle, ", "), #openEnds, if #openEnds > 0 then " [" .. table.concat(openEnds, "; ") .. "]" else "", railCount, wallCount, kerbs, portalCount, #carve, #conform, #fills, #skirts, lumpPasses, #lumps, shoulderLeft,
	table.concat(tl, ", "), #missing == 0 and "none" or table.concat(missing, ", "))
if #plazaSup > 0 then
	msg ..= "; square supports: " .. table.concat(plazaSup, ", ")
end
print(msg)
_G.MapV2Mouths = mouths -- for the junction step measurement
return msg

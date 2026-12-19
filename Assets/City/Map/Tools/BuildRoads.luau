--!strict
-- Map v2 road builder (stage M1). Brief: Assets/City/Map/MAP_BRIEF.md §4 and M1 step 3.
-- Run in EDIT mode in CarGame_MapV2 (place 101347881120570), after the terrain import.
-- Reads ServerStorage.MapV2Data.Part1..n (roads.json split into StringValues). It removes only parts tagged
-- MapV2Road (plus its own TunnelShell folder) and builds them again. Run it ONCE on freshly imported terrain:
-- re-running on built terrain erodes tunnel cover (open cuts carve up to the surface, so more of the tunnel reads
-- as open next time) and the skirt beside the roads hides the drops that decide where guard rails go.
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
local roads = HttpService:JSONDecode(table.concat(chunks)).roads
local markerChunks = {}
while dataFolder:FindFirstChild("Markers" .. #markerChunks + 1) do
	table.insert(markerChunks, (dataFolder["Markers" .. #markerChunks + 1] :: StringValue).Value)
end
local deadEnds = HttpService:JSONDecode(table.concat(markerChunks)).dead_ends or {}

-- Settings (brief §2 / M1 step 3)
local THICK = 2 -- ground and tunnel slabs
local DECK_THICK = 4 -- elevated and bridge decks
local OVERLAP = 4 -- slabs are this much longer than their step, so bends have no gaps
local MAX_LEN = 2000 -- Roblox part limit is 2048
local TUNNEL_RUN = 64 -- tunnel slabs at most this long, so roof/open cut is decided locally
local MAX_TURN = math.rad(1) -- merge steps while the heading stays within 1°
local MAX_SIDE, MAX_UP = 0.5, 0.05 -- merged slab may miss a JSON point by at most this much (studs)
local PILLAR_EVERY = 150
local PIER_EVERY = 200 -- bridge piers (not kaiko_bridge, which has towers)
local TUNNEL_CLEAR = 24
local MIN_COVER = 5 -- less terrain than this above the tunnel roof → open cut
local RAIL_DROP = 6
local SAME_LEVEL = 3 -- roads within this height of each other meet at a junction
local NEAR_DY = 15 -- rails and deck walls only make way for roads within this height
local RAIL_GAP = 16 -- touge rails stop this far beyond another road's edge, so junction mouths stay open
local FOOT_WALL = 8 -- deck side walls start this far from where a deck meets a ground road
local MOUTH_BLEND = 40 -- a cut end's height correction is spread over this many studs of the yielding road
local SKIRT, BLEND = 12, 24 -- terrain at road-edge height beside ground roads, then a slope down to the natural ground
local TOUGE = { pass = true, skyline = true, exit = true, hillclimb = true }
-- Junction tops: higher class sits 0.02 higher per rank (highway > pass/Skyline > arterial > connector > local/alley).
local RANK = { ["local"] = 0, alley = 0, connector = 1, circuit = 1, arterial = 2, pass = 3, skyline = 3, exit = 3, hillclimb = 3, highway = 4, elevated = 4 }

local C = {
	road = Color3.fromRGB(28, 28, 32),
	deck = Color3.fromRGB(70, 70, 76),
	concrete = Color3.fromRGB(150, 150, 150),
	rail = Color3.fromRGB(150, 150, 150),
}

-- Clear the previous build
for _, p in CollectionService:GetTagged(TAG) do
	p:Destroy()
end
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
	CollectionService:AddTag(p, TAG)
	p.Parent = parent
	count[parent.Name] = (count[parent.Name] or 0) + 1
	return p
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
					if (rd.r.mode == "bridge" or rd.r.mode == "elevated") and isGround(other) then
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
	local function finish()
		if cur and #cur >= 2 then
			-- Spread each cut end's height correction over MOUTH_BLEND studs (smoothstep), not one short slab.
			local lo, hi = if startDy then 3 else 1, if endDy then #cur - 2 else #cur
			if startDy then
				local dist = 0
				for k = 3, hi do
					dist += flat(cur[k] - cur[k - 1])
					local u = dist / MOUTH_BLEND
					if u >= 1 then
						break
					end
					cur[k] += Vector3.new(0, startDy * (1 - u * u * (3 - 2 * u)), 0)
				end
			end
			if endDy then
				local dist = 0
				for k = #cur - 2, lo, -1 do
					dist += flat(cur[k + 1] - cur[k])
					local u = dist / MOUTH_BLEND
					if u >= 1 then
						break
					end
					cur[k] += Vector3.new(0, endDy * (1 - u * u * (3 - 2 * u)), 0)
				end
			end
			-- 2b banking: within MOUTH_BLEND of a cut end, points every <= 8 studs, never merged, so each slab there can be
			-- rolled a bit more until the end matches the other road's slope across it.
			local total = 0
			for k = 2, #cur do
				total += flat(cur[k] - cur[k - 1])
			end
			local cs, ce = startExt, total - endExt -- arc of each cut point c
			local function zone(a: number): boolean
				return (startHit ~= nil and a <= cs + MOUTH_BLEND) or (endHit ~= nil and a >= ce - MOUTH_BLEND)
			end
			local out, brk, arc = { cur[1] }, {}, { 0 }
			for k = 2, #cur do
				local seg = flat(cur[k] - cur[k - 1])
				local a0 = arc[#arc]
				if seg > 8 and (zone(a0) or zone(a0 + seg)) then
					local n = math.ceil(seg / 8)
					for j = 1, n - 1 do
						table.insert(out, cur[k - 1]:Lerp(cur[k], j / n))
						table.insert(arc, a0 + seg * j / n)
					end
				end
				table.insert(out, cur[k])
				table.insert(arc, a0 + seg)
			end
			for k, a in arc do
				if zone(a) then
					brk[k] = true
				end
			end
			local bank = {}
			if startHit then
				table.insert(bank, { at = cs, sign = 1, dir = startHit.dir, g = startHit.g })
			end
			if endHit then
				table.insert(bank, { at = ce, sign = -1, dir = endHit.dir, g = endHit.g })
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
					startDy, startHit, startExt = dy, hc, flat(c - e)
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
			endDy, endHit, endExt = dy, hc, flat(e - c)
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
local conform: { any } = {} -- ground slabs in Roads and Touge, and bridge decks (not elevated, not tunnels)
local built: { [string]: number } = {}
local slabGrid: { [number]: { BasePart } } = {}
type RunInfo = { pc: Piece, a: Vector3, b: Vector3, len: number, mid: Vector3, topCf: CFrame, arc0: number }
local runInfo: { RunInfo } = {}

for _, rd in RD do
	built[rd.r.id] = 0
end
for _, pc in pieces do
	local r = pc.rd.r
	local P = pc.P
	local w = r.width
	local lift = pc.rd.rank * 0.02
	local deck = r.mode == "elevated" or r.mode == "bridge"
	local tunnel = r.mode == "tunnel"
	local touge = TOUGE[r.cls] and r.mode == "ground"
	local parent = deck and F.Expressway or touge and F.Touge or F.Roads
	local thick = deck and DECK_THICK or THICK

	for _, run in runs(P, tunnel and TUNNEL_RUN or MAX_LEN, pc.brk) do
		local a, b = P[run[1]], P[run[2]]
		local len = (b - a).Magnitude
		if flat(b - a) < 1 then
			continue -- repeated point, or a sliver left where a loop is cut
		end
		local cf = CFrame.lookAt(a, b) -- slope follows the road; top edge on the centreline
		local mid = (a + b) / 2
		local topCf = CFrame.new(mid + Vector3.new(0, lift, 0)) * cf.Rotation -- centre of the top face
		-- Bank (2b): near a cut end, roll toward the other road's slope across this road (smoothstep over MOUTH_BLEND).
		local roll = 0
		local arcMid = (pc.arc[run[1]] + pc.arc[run[2]]) / 2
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
		local slope = math.abs(b.Y - a.Y) / math.max(Vector2.new(b.X - a.X, b.Z - a.Z).Magnitude, 0.01)
		local name = deck and (slope > 0.005 and "Ramp" or "Deck") or touge and "TougeRoad" or tunnel and "tunnel" or r.cls
		local slab = part(parent, name, Vector3.new(w, thick, len + OVERLAP), topCf * CFrame.new(0, -thick / 2, 0), deck and C.deck or C.road,
			deck and Enum.Material.Concrete or Enum.Material.Asphalt, r.id)
		slab:SetAttribute("Slab", true)
		built[r.id] += 1
		if not tunnel and (not deck or r.mode == "bridge") then
			table.insert(conform, { cf = slab.CFrame, w = w, len = len, thick = thick, bridge = deck, id = r.id })
		end
		count.merged += run[2] - run[1] - 1
		local reach = (len + OVERLAP) / 2 + w / 2
		for cx = math.floor((mid.X - reach) / CELL), math.floor((mid.X + reach) / CELL) do
			for cz = math.floor((mid.Z - reach) / CELL), math.floor((mid.Z + reach) / CELL) do
				local k = cx * 1000 + cz
				slabGrid[k] = slabGrid[k] or {}
				table.insert(slabGrid[k], slab)
			end
		end
		table.insert(runInfo, { pc = pc, a = a, b = b, len = len, mid = mid, topCf = topCf, arc0 = pc.arc[run[1]] })
	end
end

-- M1g: JunctionPad. Where roads END at one node and one yields (shared-node yield), the yielding road stops at the
-- other's half width round the node, but the other's slab has a square end there, so a wedge behind it stayed unpaved
-- (summit, skyline_w/skyline_shrine, hakuren_rd/kagero_pass, east_hwy_s and nagamichi corners). A disc of the other
-- road's width in the plane of its end slab fills it; near() extrapolates that plane, so the cut road ends flush.
-- In Expressway (not Roads): MapService's mini map string has no room left.
local pads: { { cf: CFrame, r: number, depth: number? } } = {}
local junctionPads = 0
do
	local done = {}
	for _, rd in RD do
		for _, e in { 1, #rd.P } do
			for other in sharedYield[rd][e] or {} do
				for _, oe in { 1, #other.P } do
					local key = other.idx * 2 + (if oe == 1 then 0 else 1)
					if flat(other.P[oe] - rd.P[e]) < 3 and not done[key] then
						done[key] = true
						local n = other.P[oe]
						local along = CFrame.lookAt(n, other.P[if oe == 1 then 2 else #other.P - 1])
						local up = along.UpVector
						local top = n + Vector3.new(0, other.rank * 0.02 - 0.03, 0)
						local pad = part(F.Expressway, "JunctionPad", Vector3.new(THICK, other.w, other.w),
							CFrame.fromMatrix(top - up * (THICK / 2), up, along.LookVector), C.road, Enum.Material.Asphalt, other.r.id)
						-- M1h: at a right-angle turn a disc misses the outer corner (hanazono_rd/kurogane); there the pad stays square.
						if math.abs(outDir(other, oe):Dot(outDir(rd, e))) > 0.3 then
							pad.Shape = Enum.PartType.Cylinder
						end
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
	local pi_, pj = i.topCf * CFrame.new(0, 0, iEnd * i.len / 2), j.topCf * CFrame.new(0, 0, jStart * j.len / 2)
	local P = (pi_.Position + pj.Position) / 2 - Vector3.new(0, 0.01, 0)
	local out = pi_.LookVector * -iEnd -- from slab i toward the node
	local flip = if iEnd == jStart then -1 else 1 -- two road starts (or ends) at one node: the other's right is our left
	local wi, wj = i.pc.rd.w / 2, j.pc.rd.w / 2
	for _, s in { -1, 1 } do
		local A = (pi_ * CFrame.new(s * wi, -0.01, 0)).Position
		local B = (pj * CFrame.new(s * flip * wj, -0.01, 0)).Position
		local AB = B - A
		local gap = AB.Magnitude - OVERLAP
		if AB:Dot(out) > 0 and gap > 0.25 then
			-- Two right triangles, split at the foot M of the height onto the longest side.
			local p, q, apex = A, B, P
			if (P - A).Magnitude > (p - q).Magnitude then
				p, q, apex = P, A, B
			end
			if (P - B).Magnitude > (p - q).Magnitude then
				p, q, apex = P, B, A
			end
			local M = p + (q - p) * ((apex - p):Dot(q - p) / (q - p):Dot(q - p))
			for _, corner in { p, q } do
				local y, z = (corner - M).Unit, (M - apex).Unit
				local x = y:Cross(z)
				local up = if x.Y > 0 then x else -x
				local wedge = Instance.new("WedgePart")
				wedge.Name = "CurveJoint"
				wedge.Anchored = true
				wedge.Size = Vector3.new(THICK, (corner - M).Magnitude, (M - apex).Magnitude)
				wedge.CFrame = CFrame.fromMatrix((corner + apex) / 2 - up * (THICK / 2), x, y, z)
				local deck = i.pc.rd.r.mode == "elevated" or i.pc.rd.r.mode == "bridge"
				wedge.Color = if deck then C.deck else C.road
				wedge.Material = if deck then Enum.Material.Concrete else Enum.Material.Asphalt
				wedge.TopSurface, wedge.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
				wedge:SetAttribute("RoadId", i.pc.rd.r.id)
				CollectionService:AddTag(wedge, TAG)
				wedge.Parent = F.Expressway
				count.Expressway += 1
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
local function clearOf(pos: Vector3, rd: any, gap: number, dy: number?): boolean -- no other road's centreline within its half width + gap
	for other, h in near(pos, 40 + gap, rd) do
		if h.d < other.w / 2 + gap and math.abs(pos.Y - h.y) < (dy or NEAR_DY) then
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
		if not other or rd.r.mode ~= "ground" or other.r.mode ~= "ground" or flat(b - a) < 0.5 then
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
				local patch = part(F.Expressway, "CornerPatch", Vector3.new(rd.w, THICK, look.Magnitude + 2), topCf * CFrame.new(0, -THICK / 2, 0),
					C.road, Enum.Material.Asphalt, rd.r.id)
				table.insert(conform, { cf = patch.CFrame, w = rd.w, len = look.Magnitude, thick = THICK, bridge = false, id = rd.r.id })
				cornerPatches += 1
				patchAt[rd.r.id] = (patchAt[rd.r.id] or 0) + 1
			end
		end
	end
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
		local pad = part(F.Expressway, "TurnaroundPad", Vector3.new(THICK, 2 * R, 2 * R),
			CFrame.fromMatrix(topCf.Position - up * (THICK / 2), up, along.LookVector), C.road, Enum.Material.Asphalt, d.road)
		pad.Shape = Enum.PartType.Cylinder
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
			if high and free then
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
		-- Side walls, except within FOOT_WALL of a foot (2d) and across another road's mouth.
		for _, sx in { -(w / 2 + 0.5), w / 2 + 0.5 } do
			local sp = spans(len, function(z)
				local at = ri.arc0 + z + len / 2
				for _, f in pc.foot do
					if math.abs(at - f) < FOOT_WALL then
						return false
					end
				end
				return clearOf((topCf * CFrame.new(sx, 0, z)).Position, rd, 1)
			end)
			for _, s in sp do
				local l = if full(s) then len + OVERLAP else math.max(s[2] - s[1], 1)
				part(parent, "DeckWall", Vector3.new(1, DECK_THICK + 3, l), topCf * CFrame.new(sx, (3 - DECK_THICK) / 2, (s[1] + s[2]) / 2),
					C.concrete, Enum.Material.Concrete, r.id)
				wallCount += 1
			end
		end
	elseif r.mode == "ground" then
		-- Rails (2c) where the road sits more than RAIL_DROP above the terrain beside it (checked at ¼, ½, ¾), outside
		-- the edge, never on a road surface, and open across junction mouths. M1e 2b: on every ground road, also where
		-- the terrain within 12 studs of the edge is water or drops more than RAIL_DROP (quays, river banks).
		for _, sx in { -1, 1 } do
			local high = false
			for _, t in { 0.25, 0.5, 0.75 } do
				for _, off in if touge then { 3, 12 } else { 12 } do
					local p = (topCf * CFrame.new(sx * (w / 2 + off), 0, (t - 0.5) * len)).Position
					local g = groundY(p.X, p.Z, p.Y + 50)
					local wHit = workspace:Raycast(p + Vector3.new(0, 50, 0), Vector3.new(0, -150, 0), waterParams)
					if not g or p.Y - g > RAIL_DROP or (wHit and wHit.Material == Enum.Material.Water) then
						high = true
					end
				end
			end
			if high then
				for _, s in spans(len, function(z)
					local p = (topCf * CFrame.new(sx * (w / 2 + 1), 1.5, z)).Position
					-- M1g: a road more than RAIL_DROP below is no mouth to keep open (hz_s1 beside the Kurogane cut)
					return clearOf(p, rd, RAIL_GAP, RAIL_DROP) and not onSlab(p, 2.2, 0.6) and not onTurnPad(p) -- rail 3 tall: touching a surface counts
				end) do
					local z0, z1 = s[1] + 1, s[2] - 1
					if z1 - z0 >= 2 then
						-- City/quay rails go to Expressway: MapService draws every part in Roads/ as a street, and
						-- its MapData StringValue is capped at 200,000 characters (M1f boot failure).
						part(if touge then parent else F.Expressway, "GuardRail", Vector3.new(0.8, 3, z1 - z0), topCf * CFrame.new(sx * (w / 2 + 1), 1.5, (z0 + z1) / 2), C.rail,
							Enum.Material.Metal, r.id)
						railCount += 1
					end
				end
			end
		end
	elseif tunnel then
		-- 2e: covered → walls + roof, carve only the inside; open cut (cover < MIN_COVER) → retaining walls, no roof.
		local g = groundY(mid.X, mid.Z, 3000)
		local roof = g ~= nil and g - (mid.Y + TUNNEL_CLEAR + 2) >= MIN_COVER
		local wallH = roof and TUNNEL_CLEAR + 2 or math.clamp((g or mid.Y) - mid.Y + 1, 4, TUNNEL_CLEAR + 2)
		for _, sx in { -(w / 2 + 1), w / 2 + 1 } do
			-- M1g: under another road's slab the wall stops below it (it stood up through fm_1, hz_s1, sakura_coast and
			-- midtown_n2_br1). Stations every 2 studs; equal heights merge into one wall.
			local function capAt(z: number): number
				local p = (topCf * CFrame.new(sx, 0, z)).Position
				local lim = wallH
				local cx, cz = math.floor(p.X / CELL), math.floor(p.Z / CELL)
				for dx = -1, 1 do
					for dz = -1, 1 do
						for _, s in slabGrid[(cx + dx) * 1000 + cz + dz] or {} do
							if s:GetAttribute("RoadId") ~= r.id then
								local l = s.CFrame:PointToObjectSpace(Vector3.new(p.X, s.Position.Y, p.Z))
								if math.abs(l.X) < s.Size.X / 2 + 1.5 and math.abs(l.Z) < s.Size.Z / 2 + 1.5 then
									local sTop = (s.CFrame * CFrame.new(math.clamp(l.X, -s.Size.X / 2, s.Size.X / 2), s.Size.Y / 2, math.clamp(l.Z, -s.Size.Z / 2, s.Size.Z / 2))).Position.Y
									if sTop > p.Y - 1 and sTop - s.Size.Y - p.Y < lim then
										lim = math.max(0, sTop - s.Size.Y - p.Y - 0.1)
									end
								end
							end
						end
					end
				end
				return lim
			end
			local segs = {}
			local n = math.max(1, math.ceil(len / 2))
			for k = 0, n do
				local z = -len / 2 + len * k / n
				local h = capAt(z)
				h = if h >= wallH then wallH else math.floor(h * 2) / 2
				local last = segs[#segs]
				if last and last.h == h then
					last.z1 = z
				else
					table.insert(segs, { z0 = z, z1 = z, h = h })
				end
			end
			for k, sg in segs do
				local a = if k == 1 then -(len + OVERLAP) / 2 else sg.z0 - 1
				local b = if k == #segs then (len + OVERLAP) / 2 else sg.z1 + 1
				if sg.h >= 1 and b - a > 0.5 then
					part(shell, "TunnelWall", Vector3.new(2, sg.h, b - a), topCf * CFrame.new(sx, sg.h / 2, (a + b) / 2), C.concrete,
						Enum.Material.Concrete, r.id)
				end
			end
		end
		if roof then
			part(shell, "TunnelRoof", Vector3.new(w + 4, 2, len + OVERLAP), topCf * CFrame.new(0, TUNNEL_CLEAR + 1, 0), C.concrete,
				Enum.Material.Concrete, r.id)
		end
		-- Portal face where the cover starts or ends: concrete from the roof up to the ground, across the opening.
		local prev = lastRoof[pc]
		if prev ~= nil and prev ~= roof then
			local at = topCf * CFrame.new(0, 0, len / 2) -- the run's start (lookAt: -Z points to b)
			local gy = groundY(at.X, at.Z, 3000) or (at.Y + TUNNEL_CLEAR + 2)
			local h = math.max(gy - (at.Y + TUNNEL_CLEAR + 2) + 1, 2)
			part(shell, "PortalFace", Vector3.new(w + 8, h, 2), at * CFrame.new(0, TUNNEL_CLEAR + 2 + h / 2, roof and -1 or 1), C.concrete,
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
		local h = roof and TUNNEL_CLEAR or math.max(TUNNEL_CLEAR, (g or mid.Y) - mid.Y + 8)
		-- From 3 below the road surface (under the slab): 4-stud voxels cleared only from the surface still show ground on the road.
		table.insert(carve, { cf = topCf * CFrame.new(0, (h - 3) / 2, 0), size = Vector3.new(w + 2, h + 3, len + OVERLAP) })
	end
end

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
for _, c in conform do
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

-- M1h Pass 4: one clear leaves partly filled 4-stud voxels standing at slab edges and on narrow curve wedges. Measure the
-- terrain over every road surface (and lumps over 0.5 up to 2 studs beside it) and clear it, until none is left (at most 5 times).
local lumps, lumpPasses = {}, 0
local function sweep(top: CFrame, beside: boolean, inward: number?)
	local u = top.UpVector
	if workspace:Raycast(top.Position + u * 10, u * (if beside then -9.5 else -9.9), rayParams) then
		table.insert(lumps, { top = top * CFrame.new(inward or 0, 0, 0), beside = beside })
	end
end
while lumpPasses < 5 do
	task.wait(0.5) -- terrain raycasts see an edit only after a frame
	lumps = {}
	for k, p in CollectionService:GetTagged(TAG) do
		if k % 500 == 0 then
			task.wait()
		end
		local sz = p.Size
		if p:GetAttribute("Slab") or p.Name == "CornerPatch" then
			local w = if p.Name == "tunnel" then sz.X - 3 else sz.X + 4 -- a tunnel's edge is its wall
			local nx, nz = math.ceil(w / 4), math.ceil(sz.Z / 4)
			for ix = 0, nx do
				local x = (ix / nx - 0.5) * w
				local beside = math.abs(x) > sz.X / 2
				-- keep the 6-wide clear on the road (in a tunnel it may reach into the wall)
				local inward = if beside or p.Name == "tunnel" then 0 else math.clamp(x, 3 - sz.X / 2, sz.X / 2 - 3) - x
				for iz = 0, nz do
					sweep(p.CFrame * CFrame.new(x, sz.Y / 2, (iz / nz - 0.5) * sz.Z), beside, inward)
				end
			end
		elseif p.Name == "CurveJoint" then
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
		workspace.Terrain:FillBlock(l.top * CFrame.new(0, (low + 10) / 2, 0), Vector3.new(6, 10 - low, 6), Enum.Material.Air)
	end
end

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
local msg = string.format("BuildRoads: Roads %d, Expressway %d, Touge %d, TunnelShell %d; points merged away %d; mouth cuts %d (shared-node yields %d, junction pads %d); corner patches %d (%s); curve wedges %d (widest gap left %.2f); turnaround pads %d, barrier rows %d (no room for a circle: %s); open ends %d%s; rails %d, deck walls %d, kerbs %d, portal faces %d; tunnel boxes %d; conform %d (fills %d, skirt chunks %d); terrain sweep passes %d, spots left %d; tunnels covered/open %s; roads without parts: %s",
	count.Roads, count.Expressway, count.Touge, count.TunnelShell, count.merged, nCuts, sharedCount, junctionPads, cornerPatches, table.concat(pl, ", "), jointWedges, jointGap, turnPads, stubs, table.concat(noCircle, ", "), #openEnds, if #openEnds > 0 then " [" .. table.concat(openEnds, "; ") .. "]" else "", railCount, wallCount, kerbs, portalCount, #carve, #conform, #fills, #skirts, lumpPasses, #lumps,
	table.concat(tl, ", "), #missing == 0 and "none" or table.concat(missing, ", "))
print(msg)
_G.MapV2Mouths = mouths -- for the junction step measurement
return msg

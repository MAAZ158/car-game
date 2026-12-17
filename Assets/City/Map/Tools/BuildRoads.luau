--!strict
-- Map v2 road builder (stage M1). Brief: Assets/City/Map/MAP_BRIEF.md §4 and M1 step 3.
-- Run in EDIT mode in CarGame_MapV2 (place 101347881120570), after the terrain import.
-- Reads ServerStorage.MapV2Data.Part1..n (roads.json split into StringValues). Safe to re-run: it removes only
-- parts tagged MapV2Road (plus its own TunnelShell folder) and builds them again. Terrain carving in tunnels is
-- repeated, which is harmless.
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

-- Settings (brief §2 / M1 step 3)
local THICK = 2 -- ground and tunnel slabs
local DECK_THICK = 4 -- elevated and bridge decks
local OVERLAP = 4 -- slabs are this much longer than their step, so bends have no gaps
local MAX_LEN = 2000 -- Roblox part limit is 2048
local MAX_TURN = math.rad(1) -- merge steps while the heading stays within 1°
local MAX_SIDE, MAX_UP = 0.5, 0.05 -- merged slab may miss a JSON point by at most this much (studs)
local PILLAR_EVERY = 150
local PIER_EVERY = 200 -- kumo_bridge
local TUNNEL_CLEAR = 40
local MIN_COVER = 5 -- less terrain than this above the tunnel roof → open trench
local RAIL_DROP = 6
local TOUGE = { pass = true, skyline = true, exit = true, hillclimb = true }
-- Junction tops: higher class sits 0.02 higher per rank (highway > pass/Skyline > arterial > connector > local).
local RANK = { ["local"] = 0, connector = 1, circuit = 1, arterial = 2, pass = 3, skyline = 3, exit = 3, hillclimb = 3, highway = 4, elevated = 4 }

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

-- Split a point list into straight runs (greedy): heading within 1° of the run's first step, every skipped
-- point within MAX_SIDE sideways and MAX_UP vertically of the chord, length ≤ MAX_LEN.
local function heading(a: Vector3, b: Vector3): number
	return math.atan2(b.Z - a.Z, b.X - a.X)
end
local function runs(P: { Vector3 }): { { number } }
	local out = {}
	local s, n = 1, #P
	local function ok(e: number): boolean
		local a, b = P[s], P[e]
		if (b - a).Magnitude > MAX_LEN then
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

-- Pass 1: slabs, walls, rails, pillars, towers. Tunnel carving is collected and done last, so it can't change
-- the terrain heights other raycasts read.
local carve: { { cf: CFrame, size: Vector3 } } = {}
local conform: { { cf: CFrame, w: number, len: number } } = {} -- ground slabs in Roads and Touge (not decks, not tunnels)
local built: { [string]: number } = {}

for _, r in roads do
	local P: { Vector3 } = {}
	for _, p in r.points do
		table.insert(P, Vector3.new(p[1], p[2], p[3]))
	end
	if r.closed then
		table.insert(P, P[1])
	end
	local w = r.width
	local lift = (RANK[r.cls] or 0) * 0.02
	local deck = r.mode == "elevated" or r.mode == "bridge"
	local tunnel = r.mode == "tunnel"
	local touge = TOUGE[r.cls] and r.mode == "ground"
	local parent = deck and F.Expressway or touge and F.Touge or F.Roads
	local thick = deck and DECK_THICK or THICK
	built[r.id] = 0

	for _, run in runs(P) do
		local a, b = P[run[1]], P[run[2]]
		local len = (b - a).Magnitude
		if len < 0.01 then
			continue -- repeated point
		end
		local cf = CFrame.lookAt(a, b) -- slope follows the road; top edge on the centreline
		local mid = (a + b) / 2
		local topCf = CFrame.new(mid + Vector3.new(0, lift, 0)) * cf.Rotation -- centre of the top face
		local slope = math.abs(b.Y - a.Y) / math.max(Vector2.new(b.X - a.X, b.Z - a.Z).Magnitude, 0.01)
		local name = deck and (slope > 0.005 and "Ramp" or "Deck") or touge and "TougeRoad" or tunnel and "tunnel" or r.cls
		local slab = part(parent, name, Vector3.new(w, thick, len + OVERLAP), topCf * CFrame.new(0, -thick / 2, 0), deck and C.deck or C.road,
			deck and Enum.Material.Concrete or Enum.Material.Asphalt, r.id)
		built[r.id] += 1
		if not tunnel and (not deck or r.mode == "bridge") then
			table.insert(conform, { cf = slab.CFrame, w = w, len = len, thick = thick, bridge = deck })
		end
		count.merged += run[2] - run[1] - 1

		if deck then
			for _, sx in { -(w / 2 + 0.5), w / 2 + 0.5 } do
				part(parent, "DeckWall", Vector3.new(1, DECK_THICK + 3, len + OVERLAP), topCf * CFrame.new(sx, (3 - DECK_THICK) / 2, 0),
					C.concrete, Enum.Material.Concrete, r.id)
			end
		elseif touge then
			-- Rails where the road sits more than RAIL_DROP above the terrain beside it (checked at ¼, ½, ¾).
			for _, sx in { -1, 1 } do
				local high = false
				for _, t in { 0.25, 0.5, 0.75 } do
					local p = (topCf * CFrame.new(sx * (w / 2 + 3), 0, (t - 0.5) * len)).Position
					local g = groundY(p.X, p.Z, p.Y + 50)
					if not g or p.Y - g > RAIL_DROP then
						high = true
					end
				end
				if high then
					part(parent, "GuardRail", Vector3.new(0.8, 3, len + 1), topCf * CFrame.new(sx * (w / 2 + 0.4), 1.5, 0), C.rail,
						Enum.Material.Metal, r.id)
				end
			end
		elseif tunnel then
			local g = groundY(mid.X, mid.Z, 3000)
			local roof = g ~= nil and g - (mid.Y + TUNNEL_CLEAR) >= MIN_COVER
			local wallH = roof and TUNNEL_CLEAR + 2 or math.clamp((g or mid.Y) - mid.Y + 1, 4, TUNNEL_CLEAR + 2)
			for _, sx in { -(w / 2 + 1), w / 2 + 1 } do
				part(shell, "TunnelWall", Vector3.new(2, wallH, len + OVERLAP), topCf * CFrame.new(sx, wallH / 2, 0), C.concrete,
					Enum.Material.Concrete, r.id)
			end
			if roof then
				part(shell, "TunnelRoof", Vector3.new(w + 4, 2, len + OVERLAP), topCf * CFrame.new(0, TUNNEL_CLEAR + 1, 0), C.concrete,
					Enum.Material.Concrete, r.id)
			end
			-- Air inside the tube; in a trench, all the way up through the thin cover.
			local h = roof and TUNNEL_CLEAR or math.max(TUNNEL_CLEAR, (g or mid.Y) - mid.Y + 8)
			table.insert(carve, { cf = topCf * CFrame.new(0, h / 2, 0), size = Vector3.new(w + 2, h, len + OVERLAP) })
		end
	end

	if r.mode == "elevated" then
		-- Pillars about every PILLAR_EVERY studs along the road, down to the terrain.
		local dist = PILLAR_EVERY / 2
		for i = 2, #P do
			dist += (P[i] - P[i - 1]).Magnitude
			if dist >= PILLAR_EVERY then
				dist = 0
				local top = P[i].Y - DECK_THICK
				local g = groundY(P[i].X, P[i].Z, top) or -40
				if top - g > 1 then
					part(F.Expressway, "Pillar", Vector3.new(6, top - g + 2, 6), CFrame.new(P[i].X, (top + g - 2) / 2, P[i].Z), C.concrete,
						Enum.Material.Concrete, r.id)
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
		-- Abutments: a block across the deck at each end, 8 along the road, down to the terrain.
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
	elseif r.id == "kumo_bridge" then
		-- Piers every PIER_EVERY studs along the deck, down to the lake bed (rays ignore water).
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
-- Bridge decks: no fill; clear only where terrain rises above the deck bottom, so lake and sea water stay.
local fills, clears = {}, {}
for _, c in conform do
	local maxGap, above = -math.huge, false
	for _, z in { 0, -c.len / 2, c.len / 2 } do
		local p = (c.cf * CFrame.new(0, -c.thick / 2, z)).Position
		local g = groundY(p.X, p.Z, p.Y + 60)
		local gap = g and p.Y - g or 12
		maxGap = math.max(maxGap, gap)
		above = above or gap < 1 -- terrain within 1 below the slab bottom, or higher
	end
	if not c.bridge and maxGap > 1 then
		table.insert(fills, { c = c, depth = math.max(12, maxGap + 2) })
	end
	if not c.bridge or above then
		table.insert(clears, c)
	end
end
for _, f in fills do
	local c = f.c
	workspace.Terrain:FillBlock(c.cf * CFrame.new(0, -c.thick / 2 - f.depth / 2, 0), Vector3.new(c.w + 4, f.depth, c.len), Enum.Material.Ground)
end
for _, c in clears do
	-- From 3 below the road surface to 10 above the slab centre: with 4-stud voxels, clearing only from the slab centre
	-- left terrain up to ~1.1 above the road. Measured from the surface, so a deck's clear doesn't undercut the road it joins.
	local low, high = c.thick / 2 - 3, 10
	workspace.Terrain:FillBlock(c.cf * CFrame.new(0, (low + high) / 2, 0), Vector3.new(c.w + 6, high - low, c.len + 2), Enum.Material.Air)
end
-- Pass 3: carve the tunnels.
for _, c in carve do
	workspace.Terrain:FillBlock(c.cf, c.size, Enum.Material.Air)
end

local missing = {}
for _, r in roads do
	if (built[r.id] or 0) == 0 then
		table.insert(missing, r.id)
	end
end
local msg = string.format("BuildRoads: Roads %d, Expressway %d, Touge %d, TunnelShell %d; points merged away %d; tunnel boxes %d; conform %d (fills %d); roads without parts: %s",
	count.Roads, count.Expressway, count.Touge, count.TunnelShell, count.merged, #carve, #conform, #fills, #missing == 0 and "none" or table.concat(missing, ", "))
print(msg)
return msg

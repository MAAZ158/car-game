--!strict
-- Map v2 M3d: the Scramble Ring (data v4.19, markers.scramble_ring). Run in EDIT mode in CarGame_MapV2 after BuildRoads (ONLY with
-- ring_cross / ring_cross_s), which leaves scr_ring to this tool.
-- One flush deck (balcony r 165-189 + three one-way lanes r 189-239, top 75) of 10° segments, round pillars with radial cap beams
-- at the data's pillar_spots only, markings, lights, and on both edges a kerb, a glass railing and an invisible crash wall.
-- The deck segments go straight into City.Expressway (named "Deck", so the mini map draws them); everything else goes into
-- City.Expressway.ScrambleRing. Nothing is built inside r 165 (the open sky over the square).
local HttpService = game:GetService("HttpService")
local ServerStorage = game:GetService("ServerStorage")
assert(game.PlaceId ~= 118121598057756, "live place: stop")

local data = ServerStorage:WaitForChild("MapV2Data")
local function json(prefix: string): any
	local t = {}
	while data:FindFirstChild(prefix .. #t + 1) do
		table.insert(t, (data[prefix .. #t + 1] :: StringValue).Value)
	end
	return HttpService:JSONDecode(table.concat(t))
end
local M = json("Markers").scramble_ring
local roads = json("Part").roads
local ID = "scr_ring"

local C0 = Vector3.new(M.center[1], 0, M.center[3])
local TOP = M.deck_top
local R_IN, R_LANE, R_OUT = M.balcony_radius[1], M.drive_radius[1], M.drive_radius[2]
local THICK = 4 -- as BuildRoads' DECK_THICK
local SEG = 36 -- 10° segments
local KERB_H, KERB_W = M.railing.kerb[1], M.railing.kerb[2]
local GLASS_H, GLASS_T = M.railing.glass_height, M.railing.glass_thickness
local WALL_H, WALL_T = M.railing.crash_wall.height, M.railing.crash_wall.thickness
-- M3d crash test: at 1.5x top speed off a ramp a car climbed a 40-high wall and went over it, and rose to 69 over the deck at a
-- 60-high one; 100 leaves a margin.
WALL_H = math.max(WALL_H, 100)
local C = {
	deck = Color3.fromRGB(70, 70, 76),
	concrete = Color3.fromRGB(150, 150, 150),
	white = Color3.fromRGB(240, 240, 240),
	steel = Color3.fromRGB(95, 98, 104),
	glass = Color3.fromRGB(170, 190, 205),
}

-- Clear the previous ring, and the arms' rails, walls and kerbs on the ring and their pillars inside r 260.
local city = workspace:WaitForChild("City")
local X = city:WaitForChild("Expressway")
local removed = 0
local old = X:FindFirstChild("ScrambleRing")
if old then
	old:Destroy()
end
local function rOf(p: Vector3): number
	return Vector3.new(p.X - C0.X, 0, p.Z - C0.Z).Magnitude
end
local ARM_GLASS = 261
local ARM = { ring_cross = true, ring_cross_s = true }
local EDGE_PARTS = { GuardRail = true, DeckWall = true, Kerb = true, Pillar = true, OsmBarrier = true, WallRail = true }
for _, p in X:GetChildren() do
	if p:IsA("BasePart") then
		local id = p:GetAttribute("RoadId")
		if id == ID then
			p:Destroy()
		elseif ARM[id] and EDGE_PARTS[p.Name] then
			local long = p.Size.Z >= p.Size.X and p.CFrame.LookVector * p.Size.Z / 2 or p.CFrame.RightVector * p.Size.X / 2
			local r = math.min(rOf(p.Position + long), rOf(p.Position - long), rOf(p.Position))
			if (p.Name == "Pillar" and r < 260) or r < R_OUT + 2 then
				-- M3g: a wall can be 300 long (one per deck slab): keep it from ARM_GLASS outwards, where the ring's own arm railing ends
				local a, b = p.Position - long, p.Position + long -- a: the end at the ring
				if rOf(a) > rOf(b) then
					a, b = b, a
				end
				if p.Name == "DeckWall" and rOf(b) > ARM_GLASS + 4 and p.Size.Z >= p.Size.X then
					local lo, hi = 0, 1
					for _ = 1, 20 do
						local m = (lo + hi) / 2
						if rOf(a:Lerp(b, m)) < ARM_GLASS then
							lo = m
						else
							hi = m
						end
					end
					local q = p:Clone()
					q.Size = Vector3.new(p.Size.X, p.Size.Y, (b - a).Magnitude * (1 - hi))
					q.CFrame = p.CFrame.Rotation + a:Lerp(b, (1 + hi) / 2)
					q.Parent = X
				end
				p:Destroy()
				removed += 1
			end
		end
	end
end

local F = Instance.new("Folder")
F.Name = "ScrambleRing"
F.Parent = X
local count = 0
local function make(class: string, parent: Instance, name: string, size: Vector3, cf: CFrame, color: Color3, mat: Enum.Material): BasePart
	local p = Instance.new(class) :: BasePart
	p.Name, p.Anchored, p.Size, p.CFrame, p.Color, p.Material = name, true, size, cf, color, mat
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p:SetAttribute("RoadId", ID)
	p.Parent = parent
	count += 1
	return p
end
local function paint(name: string, size: Vector3, cf: CFrame)
	local p = make("Part", F, name, Vector3.new(size.X, 0.05, size.Z), cf, C.white, Enum.Material.SmoothPlastic)
	p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = false, false, false, false
end

-- Angle a (radians, around the centre): the point at radius r, the way out, and the way of travel (clockwise from above, north
-- = -Z: north -> east -> south, so a increases).
local function at(a: number, r: number, y: number): Vector3
	return Vector3.new(C0.X + math.cos(a) * r, y, C0.Z + math.sin(a) * r)
end
local function frame(a: number, r: number, y: number): CFrame -- Z along the travel, X outward
	local out = Vector3.new(math.cos(a), 0, math.sin(a))
	return CFrame.fromMatrix(at(a, r, y), out, Vector3.yAxis, out:Cross(Vector3.yAxis))
end

-- Arm openings on the outer edge: where an arm's deck (half width + 2) covers the point.
local arms = {}
for _, rd in roads do
	if ARM[rd.id] then
		local P = {}
		for _, q in rd.points do
			table.insert(P, Vector3.new(q[1], 0, q[3]))
		end
		table.insert(arms, { P = P, half = rd.width / 2 })
	end
end
local function onArm(p: Vector3, extra: number): boolean
	for _, arm in arms do
		for i = 2, #arm.P do
			local a, b = arm.P[i - 1], arm.P[i]
			local d, v = b - a, Vector3.new(p.X, 0, p.Z) - a
			local t = math.clamp(v:Dot(d) / math.max(d:Dot(d), 0.01), 0, 1)
			if (v - d * t).Magnitude < arm.half + extra then
				return true
			end
		end
	end
	return false
end

-- The default camera ignores parts more than 25% transparent, so the invisible crash walls do not pull it in (checked in the playtest).
-- Crash walls absorb a hit (no bounce: a car that rebounds with its speed kept can be thrown over the opposite wall). They keep some
-- grip: on a frictionless wall a nose-up car off a jump slid up to 135 over the deck.
local NO_BOUNCE = PhysicalProperties.new(0.7, 0.3, 0, 1, 100)
local LID_UP, LID_IN = 40, 30
local step = 2 * math.pi / SEG
local openings = 0
for k = 0, SEG - 1 do
	local a = k * step
	-- Deck: one box from r 165 to 239, as long as the outer edge's tangent (neighbours overlap; the tops are one plane).
	local outerLen = 2 * R_OUT * math.tan(step / 2)
	local deck = make("Part", X, "Deck", Vector3.new(R_OUT - R_IN, THICK, outerLen + 0.2), frame(a, (R_IN + R_OUT) / 2, TOP - THICK / 2), C.deck, Enum.Material.Concrete)
	deck:SetAttribute("Slab", true)

	-- Edges: kerb, glass with posts and top rail, crash wall. inner: on the deck side (nothing may stand inside r 165).
	for _, edge in { { r = R_IN, s = 1, len = 2 * R_IN * math.tan(step / 2), n = 3 }, { r = R_OUT, s = -1, len = outerLen, n = 4 } } do
		local s = edge.s -- +1: the deck lies outward of the edge
		-- Next to an arm's opening the pieces are 3 long, so none of them reaches more than 0.5 into the arm's lanes.
		local nearArm = s < 0 and onArm(frame(a, edge.r, TOP).Position, 40)
		local n = if nearArm then math.ceil(edge.len / 3) else edge.n
		local piece = (edge.len + 0.3) / n
		for j = 0, n - 1 do
			local t = -(edge.len + 0.3) / 2 + (j + 0.5) * piece -- along the edge's tangent, from the segment's middle
			local base = frame(a, edge.r, TOP) * CFrame.new(0, 0, t)
			if s < 0 and onArm(base.Position, 2) then
				openings += 1
				continue
			end
			make("Part", F, "RailKerb", Vector3.new(KERB_W, KERB_H, piece + 0.3), base * CFrame.new(s * KERB_W / 2, KERB_H / 2, 0), C.concrete, Enum.Material.Concrete)
			local gx = s * (GLASS_T / 2 + 0.1) -- on the kerb's outer half, next to the drop
			local g = make("Part", F, "RailGlass", Vector3.new(GLASS_T, GLASS_H, piece), base * CFrame.new(gx, KERB_H + GLASS_H / 2, 0), C.glass, Enum.Material.Glass)
			g.Transparency = 0.5
			make("Part", F, "RailTop", Vector3.new(0.5, 0.4, piece + 0.1), base * CFrame.new(gx, KERB_H + GLASS_H + 0.2, 0), C.steel, Enum.Material.Metal)
			make("Part", F, "RailPost", Vector3.new(0.6, GLASS_H, 0.6), base * CFrame.new(gx, KERB_H + GLASS_H / 2, piece / 2), C.steel, Enum.Material.Metal)
		end
		-- Crash wall: segments of at most 20, each lapping the next by 1. Outer: outside the glass (r 239-245); inner: r 165-171.
		local wr = edge.r + WALL_T / 2
		local wlen = 2 * wr * math.tan(step / 2)
		local wn = math.ceil(wlen / (if nearArm then 3 else 19))
		for j = 0, wn - 1 do
			local t = -wlen / 2 + (j + 0.5) * wlen / wn
			local cf = frame(a, wr, TOP) * CFrame.new(0, 0, t)
			if s < 0 and onArm(frame(a, R_OUT, TOP) * Vector3.new(0, 0, t), 2) then
				continue
			end
			local bottom = if s < 0 then TOP - THICK else TOP
			local w = make("Part", F, "CrashWall", Vector3.new(WALL_T, WALL_H + TOP - bottom, wlen / wn + 1), cf * CFrame.new(0, (WALL_H - (TOP - bottom)) / 2, 0), C.concrete, Enum.Material.SmoothPlastic)
			w.Transparency, w.CanCollide, w.CastShadow, w.CustomPhysicalProperties = 1, true, false, NO_BOUNCE
			-- Lid: an invisible overhang LID_UP over the deck, LID_IN deep over the deck from the wall, so a nose-up car that drives up
			-- the wall face (at 1.5x top speed off a ramp it climbed a 100-high wall) is stopped and drops back onto the deck.
			local depth = if s > 0 then LID_IN else LID_IN + WALL_T -- inner: r 165-195 (nothing inside r 165); outer: r 209-245
			local lr = if s > 0 then edge.r + depth / 2 else edge.r + WALL_T - depth / 2
			local llen = 2 * lr * math.tan(step / 2) / wn
			local lid = make("Part", F, "CrashLid", Vector3.new(depth, WALL_T, llen + 1), frame(a, lr, TOP + LID_UP + WALL_T / 2) * CFrame.new(0, 0, -2 * lr * math.tan(step / 2) / 2 + (j + 0.5) * llen), C.concrete, Enum.Material.SmoothPlastic)
			lid.Transparency, lid.CanCollide, lid.CastShadow, lid.CustomPhysicalProperties = 1, true, false, NO_BOUNCE
		end
	end
end

-- Arms: the ring's outer railing opens where an arm joins, and the arm's own deck walls (3 high) start further out. Along both
-- edges of each arm, from the ring's edge out to r 330, the same invisible crash wall (and the kerb and glass out to r 262), lapping
-- the ring's outer crash wall, so a car sliding wide at the merge cannot leave the deck there.
local armWalls = 0
for _, arm in arms do
	for i = 2, #arm.P do
		local p0, p1 = arm.P[i - 1], arm.P[i]
		local len = (p1 - p0).Magnitude
		local d = (p1 - p0) / len
		local nrm = Vector3.new(-d.Z, 0, d.X)
		for t = 0, len, 3 do
			local c = p0 + d * t
			for _, sg in { -1, 1 } do
				local edgeR = rOf(c + nrm * sg * arm.half)
				if edgeR < R_OUT - 1 or edgeR > 330 then
					continue
				end
				local q = c + nrm * sg * (arm.half + WALL_T / 2)
				local look = CFrame.lookAlong(Vector3.new(q.X, TOP, q.Z), d)
				local w = make("Part", F, "CrashWall", Vector3.new(WALL_T, WALL_H + THICK, 4), look * CFrame.new(0, (WALL_H - THICK) / 2, 0), C.concrete, Enum.Material.SmoothPlastic)
				w.Transparency, w.CanCollide, w.CastShadow, w.CustomPhysicalProperties = 1, true, false, NO_BOUNCE
				armWalls += 1
				if edgeR < 262 then
					local e = CFrame.lookAlong(Vector3.new(c.X, TOP, c.Z) + nrm * sg * (arm.half - KERB_W / 2), d)
					make("Part", F, "RailKerb", Vector3.new(KERB_W, KERB_H, 3.3), e * CFrame.new(0, KERB_H / 2, 0), C.concrete, Enum.Material.Concrete)
					local g = make("Part", F, "RailGlass", Vector3.new(GLASS_T, GLASS_H, 3), e * CFrame.new(0, KERB_H + GLASS_H / 2, 0) + nrm * sg * (KERB_W / 2 - GLASS_T / 2 - 0.1), C.glass, Enum.Material.Glass)
					g.Transparency = 0.5
				end
			end
		end
	end
end

-- Markings: the balcony line (solid, r 189), two dashed lane lines, arrows, and head-in bays (radial lines r 167-187, 12 apart).
local LINE = 0.5
local fine = 72
for k = 0, fine - 1 do
	local a = (k + 0.5) * 2 * math.pi / fine
	paint("BalconyLine", Vector3.new(LINE, 0, 2 * R_LANE * math.sin(math.pi / fine) + 0.4), frame(a, R_LANE, TOP + 0.025))
end
local laneW = (R_OUT - R_LANE) / 3
for _, r in { R_LANE + laneW, R_LANE + 2 * laneW } do
	local n = math.floor(2 * math.pi * r / 12)
	for k = 0, n - 1 do
		local a = k * 2 * math.pi / n
		if not onArm(at(a, r, TOP), -4) then
			paint("LaneLine", Vector3.new(0.4, 0, 6), frame(a, r, TOP + 0.025))
		end
	end
end
local arrows = 0
for k = 0, 7 do
	local a = (k + 0.5) * math.pi / 4
	for lane = 0, 2 do
		local r = R_LANE + (lane + 0.5) * laneW
		local cf = frame(a, r, TOP + 0.025) -- +Z = the way of travel (out x Y); the head is at +Z
		paint("Arrow", Vector3.new(0.6, 0, 6), cf)
		for _, sx in { -1, 1 } do
			paint("Arrow", Vector3.new(0.6, 0, 3), cf * CFrame.new(sx * 0.9, 0, 3 - 0.9) * CFrame.Angles(0, sx * math.rad(-35), 0))
		end
		arrows += 1
	end
end
local bayAt = (R_IN + R_LANE) / 2
local bays = math.floor(2 * math.pi * bayAt / 12)
for k = 0, bays - 1 do
	local a = k * 2 * math.pi / bays
	local cf = frame(a, (R_IN + 2 + R_LANE - 2) / 2, TOP + 0.025)
	paint("BayLine", Vector3.new(R_LANE - R_IN - 4, 0, 0.4), cf)
end

-- Pillars: a round column from the ground to a radial cap beam (r 165-239) under the deck, at each pillar spot only.
local CAP = 4
local pillars = {}
local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Include
params.FilterDescendantsInstances = { workspace.Terrain }
local any = RaycastParams.new()
any.FilterType = Enum.RaycastFilterType.Exclude
any.FilterDescendantsInstances = { F, workspace.Terrain }
for _, s in M.pillar_spots do
	local spot = Vector3.new(s[1], s[2], s[3])
	local a = math.atan2(spot.Z - C0.Z, spot.X - C0.X)
	local under = TOP - THICK - CAP
	local hit = workspace:Raycast(Vector3.new(spot.X, under - 1, spot.Z), Vector3.new(0, -200, 0), params)
	local g = if hit then math.min(hit.Position.Y, spot.Y) else spot.Y
	local onPart = workspace:Raycast(Vector3.new(spot.X, under - 1, spot.Z), Vector3.new(0, -200, 0), any)
	local col = make("Part", F, "Pillar", Vector3.new(under - g + 2, 8, 8), CFrame.new(spot.X, (under + g - 2) / 2, spot.Z) * CFrame.Angles(0, 0, math.pi / 2), C.concrete, Enum.Material.Concrete);
	(col :: Part).Shape = Enum.PartType.Cylinder
	make("Part", F, "PillarCap", Vector3.new(R_OUT - R_IN, CAP, 7), frame(a, (R_IN + R_OUT) / 2, under + CAP / 2), C.concrete, Enum.Material.Concrete)
	table.insert(pillars, ("(%.0f, %.0f) r %.0f g %.1f%s"):format(spot.X, spot.Z, rOf(spot), g,
		if onPart and onPart.Instance:IsDescendantOf(city) and onPart.Position.Y > g - 0.5 then " ON " .. onPart.Instance.Name else ""))
end

-- Lights: street lights on the outer kerb every ~70 studs (not at the arms), and soft up-lights under the inner edge.
local lights, ups = 0, 0
local n = math.floor(2 * math.pi * R_OUT / 70)
for k = 0, n - 1 do
	local a = (k + 0.25) * 2 * math.pi / n
	if onArm(at(a, R_OUT, TOP), 6) then
		continue
	end
	local base = frame(a, R_OUT - 1.5, TOP + KERB_H) * CFrame.Angles(0, -math.pi / 2, 0) -- looking inward
	make("Part", F, "LampPost", Vector3.new(0.8, 18, 0.8), base * CFrame.new(0, 9, 0), C.steel, Enum.Material.Metal)
	make("Part", F, "LampArm", Vector3.new(0.4, 0.4, 4), base * CFrame.new(0, 17.8, -2), C.steel, Enum.Material.Metal)
	local lamp = make("Part", F, "Lamp", Vector3.new(1.2, 0.5, 2), base * CFrame.new(0, 17.4, -4), Color3.fromRGB(255, 240, 210), Enum.Material.Neon)
	local l = Instance.new("SpotLight")
	l.Face, l.Angle, l.Range, l.Brightness = Enum.NormalId.Bottom, 120, 50, 3
	l.Parent = lamp
	lights += 1
end
for k = 0, 23 do
	local a = (k + 0.5) * 2 * math.pi / 24
	local up = make("Part", F, "UpLight", Vector3.new(1, 0.4, 1), frame(a, R_IN + 3, TOP - THICK - 0.2), Color3.fromRGB(255, 225, 180), Enum.Material.Neon)
	up.CanCollide, up.CastShadow = false, false
	local l = Instance.new("SpotLight")
	l.Face, l.Angle, l.Range, l.Brightness = Enum.NormalId.Top, 150, 14, 1.2
	l.Parent = up
	ups += 1
end

local msg = ("Scramble Ring: %d deck segments, %d parts, %d arm parts removed, %d edge pieces open for the arms, %d bays, %d arrows, %d lights, %d up-lights, %d arm crash-wall pieces; pillars: %s")
	:format(SEG, count, removed, openings, bays, arrows, lights, ups, armWalls, table.concat(pillars, "; "))
print(msg)
return msg

--!nocheck
-- Greybox city generator (Phase 1). Run in Studio EDIT mode (command bar, or the Studio MCP execute_luau).
-- Rebuilds Workspace.City from scratch with a fixed seed, so every run gives the same layout.
-- Land: X -3050..3050, Z -3750..3750 (about 6,000 x 7,500 studs) centred on (0, 0); water east of X 3050.
-- Returns a text report (part count, plot spacing, spawn points per district).

local CollectionService = game:GetService("CollectionService")
local ServerStorage = game:GetService("ServerStorage")
local rng = Random.new(20261206)

local LAND_X0, LAND_X1, LAND_Z0, LAND_Z1 = -3050, 3050, -3750, 3750
local ROAD_TOP = 0.2

-- Road widths in studs (full width, kerb to kerb). Change here and re-run the generator.
local ROAD_WIDTH = {
	alley = 28, -- downtown alleys: two cars side by side
	street = 48, -- downtown streets
	avenueNS = 90, avenueEW = 60, -- downtown main avenues (x = 0 runs under the expressway)
	residential = 48,
	touge = 36, -- hills pass
	docks = 60, -- docks roads
	dockLane = 28, -- lanes between container rows
	highway = 80,
	arterial = 50, -- district boundary roads
	["local"] = 40, -- open lots / airfield service roads
	runway = 60,
}
local RW = ROAD_WIDTH

local C = {
	ground = Color3.fromRGB(52, 54, 58), road = Color3.fromRGB(28, 28, 32), alley = Color3.fromRGB(40, 37, 42),
	pad = Color3.fromRGB(92, 94, 100), lot = Color3.fromRGB(44, 44, 50), barrier = Color3.fromRGB(150, 150, 150),
	pole = Color3.fromRGB(60, 60, 66), water = Color3.fromRGB(18, 36, 64), white = Color3.fromRGB(230, 230, 230),
}
-- Softer neon: pinks, purples, cyans, warm yellows (full 255 primaries glowed too hard at night).
local NEON = {
	Color3.fromRGB(255, 120, 190), Color3.fromRGB(175, 125, 255), Color3.fromRGB(100, 215, 250),
	Color3.fromRGB(255, 205, 120), Color3.fromRGB(255, 150, 110), Color3.fromRGB(130, 240, 190),
	Color3.fromRGB(235, 100, 215), Color3.fromRGB(125, 170, 255),
}
-- Generic shop words and fonts for lettered signs (no real brands).
local SIGN_WORDS = {
	"NOODLE BAR", "KARAOKE", "HOTEL", "24/7", "ARCADE", "PHARMACY", "RAMEN", "CLUB NOVA", "LUNA", "TATTOO", "PARTS",
	"GARAGE", "DINER", "PIZZA", "BOWLING", "CINEMA", "BAR", "MOTEL", "OPEN", "SUSHI", "VINYL", "GYM", "CAFE", "TURBO",
	"DRIFT", "CHROME", "AUTO SPA", "BEATS", "PIXEL", "DUMPLINGS", "LAUNDRY", "NIGHT OWL", "TACOS", "SKYLINE",
}
local SIGN_FONTS = {
	Enum.Font.GothamBlack, Enum.Font.Arcade, Enum.Font.Bangers, Enum.Font.FredokaOne, Enum.Font.Michroma,
	Enum.Font.Oswald, Enum.Font.PermanentMarker, Enum.Font.SciFi,
}
local SIGN_BACK = Color3.fromRGB(22, 20, 30)
local BUILDING = {
	Color3.fromRGB(58, 62, 74), Color3.fromRGB(46, 48, 58), Color3.fromRGB(70, 70, 80),
	Color3.fromRGB(40, 44, 56), Color3.fromRGB(84, 80, 90),
}
local CONTAINER = {
	Color3.fromRGB(160, 50, 40), Color3.fromRGB(40, 80, 150), Color3.fromRGB(50, 120, 70),
	Color3.fromRGB(200, 120, 40), Color3.fromRGB(110, 110, 115),
}
local LAMP = {
	downtown = Color3.fromRGB(255, 210, 230), highway = Color3.fromRGB(200, 220, 255),
	docks = Color3.fromRGB(255, 150, 60), warm = Color3.fromRGB(255, 195, 130), runway = Color3.fromRGB(60, 120, 255),
}

local DISTRICTS = {
	{ name = "Downtown", x0 = -1000, x1 = 1000, z0 = -1000, z1 = 1000 },
	{ name = "Hills", x0 = -3050, x1 = -1000, z0 = -3750, z1 = -1000 },
	{ name = "OpenLots", x0 = -1000, x1 = 3050, z0 = -3750, z1 = -1000 },
	{ name = "Residential", x0 = -3050, x1 = -1000, z0 = -1000, z1 = 3750 },
	{ name = "Docks", x0 = 1000, x1 = 3050, z0 = -1000, z1 = 1600 },
	{ name = "Docks", x0 = -1000, x1 = 1000, z0 = 1000, z1 = 1600 },
	{ name = "Airfield", x0 = -1000, x1 = 3050, z0 = 1600, z1 = 3750 },
}
local function districtOf(x, z)
	for _, d in DISTRICTS do
		if x >= d.x0 and x < d.x1 and z >= d.z0 and z < d.z1 then
			return d.name
		end
	end
	return "Edge"
end

-- ── Setup ──────────────────────────────────────────────────────────────
local old = workspace:FindFirstChild("City")
if old then
	old:Destroy()
end
-- Move the default template Baseplate/SpawnLocation out of the way (kept, not deleted).
for _, name in { "Baseplate", "SpawnLocation" } do
	local inst = workspace:FindFirstChild(name)
	if inst and not inst:GetAttribute("CitySpawn") then
		local keep = ServerStorage:FindFirstChild("OldTemplate") or Instance.new("Folder")
		keep.Name = "OldTemplate"
		keep.Parent = ServerStorage
		inst.Parent = keep
	end
end

local City = Instance.new("Folder")
City.Name = "City"
local F = {}
for _, name in { "Ground", "Roads", "Buildings", "Signs", "Lights", "Props", "Expressway", "Touge", "Plots", "SpawnPoints" } do
	local f = Instance.new("Folder")
	f.Name = name
	f.Parent = City
	F[name] = f
end

local function newPart(parent, name, size, cf, color, material)
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.Size = size
	p.CFrame = cf
	p.Color = color
	p.Material = material or Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = parent
	return p
end

-- Axis-aligned box, top at `top`; split into tiles because parts max out at 2048 studs.
local function slab(parent, name, x0, x1, z0, z1, top, thick, color, material)
	local MAX = 2000
	local nx, nz = math.ceil((x1 - x0) / MAX), math.ceil((z1 - z0) / MAX)
	local sx, sz = (x1 - x0) / nx, (z1 - z0) / nz
	local parts = {}
	for i = 0, nx - 1 do
		for j = 0, nz - 1 do
			table.insert(parts, newPart(parent, name, Vector3.new(sx, thick, sz),
				CFrame.new(x0 + sx * (i + 0.5), top - thick / 2, z0 + sz * (j + 0.5)), color, material))
		end
	end
	return parts
end

local function marker(parent, name, size, cf)
	local p = newPart(parent, name, size, cf, Color3.fromRGB(0, 255, 0))
	p.Transparency = 1
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	return p
end

-- Neon parts are dim by day; LightingController switches them to glowing Neon at night.
local function neonPart(parent, name, size, cf, color, tag)
	local p = newPart(parent, name, size, cf, color:Lerp(Color3.new(0, 0, 0), 0.55))
	p:SetAttribute("NeonColor", color)
	p.CastShadow = false
	CollectionService:AddTag(p, tag)
	return p
end

-- Some signs flicker or slowly shift colour at night (LightingController reads NeonEffect).
local function rollEffect()
	local r = rng:NextNumber()
	return (r < 0.08 and "Flicker") or (r < 0.2 and "Cycle") or nil
end

-- Lettered sign: dark panel with glowing SurfaceGui text, plus a thinner neon slab behind it whose
-- edges stick out 0.4 studs all round (a glowing frame). faces = panel faces that get text.
local function textSign(parent, size, cf, color, faces, vertical)
	local effect = rollEffect()
	local frameSize = size.X < size.Z and Vector3.new(size.X * 0.6, size.Y + 0.8, size.Z + 0.8)
		or Vector3.new(size.X + 0.8, size.Y + 0.8, size.Z * 0.6)
	local frame = neonPart(parent, "SignFrame", frameSize, cf, color, "NeonSign")
	frame:SetAttribute("NeonEffect", effect)
	local panel = newPart(parent, "SignPanel", size, cf, SIGN_BACK)
	panel.CastShadow = false
	panel:SetAttribute("TextColor", color)
	panel:SetAttribute("NeonEffect", effect)
	CollectionService:AddTag(panel, "NeonSign")
	local word = SIGN_WORDS[rng:NextInteger(1, #SIGN_WORDS)]
	local font = SIGN_FONTS[rng:NextInteger(1, #SIGN_FONTS)]
	local text = word
	if vertical then
		text = word:gsub(" ", ""):gsub("(.)", "%1\n"):sub(1, -2)
	end
	for _, face in faces do
		local gui = Instance.new("SurfaceGui")
		gui.Face = face
		gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
		gui.PixelsPerStud = 12
		gui.MaxDistance = 700
		gui.LightInfluence = 1
		local label = Instance.new("TextLabel")
		label.Size = UDim2.fromScale(0.9, 0.84)
		label.Position = UDim2.fromScale(0.05, 0.08)
		label.BackgroundTransparency = 1
		label.TextScaled = true
		label.Font = font
		label.Text = text
		label.TextColor3 = color
		label.Parent = gui
		gui.Parent = panel
	end
	return panel
end

-- Round logo sign: neon disc with a dark centre (no text). axis = direction the disc faces.
local function roundSign(parent, radius, pos, axis, color)
	local cf = CFrame.lookAt(pos, pos + axis) * CFrame.Angles(0, math.rad(90), 0) -- cylinder axis is X
	local ring = neonPart(parent, "SignRound", Vector3.new(0.5, radius * 2, radius * 2), cf, color, "NeonSign")
	ring.Shape = Enum.PartType.Cylinder
	ring:SetAttribute("NeonEffect", rollEffect())
	local inner = newPart(parent, "SignPanel", Vector3.new(0.7, radius * 1.4, radius * 1.4), cf, SIGN_BACK)
	inner.Shape = Enum.PartType.Cylinder
	inner.CastShadow = false
	local dot = neonPart(parent, "SignRound", Vector3.new(0.9, radius * 0.5, radius * 0.5), cf, NEON[rng:NextInteger(1, #NEON)], "NeonSign")
	dot.Shape = Enum.PartType.Cylinder
end

local function overlaps(a, b, pad)
	pad = pad or 0
	return a.x0 < b.x1 + pad and a.x1 > b.x0 - pad and a.z0 < b.z1 + pad and a.z1 > b.z0 - pad
end
local function inRects(x, z, list, pad)
	for _, r in list do
		if x > r.x0 - pad and x < r.x1 + pad and z > r.z0 - pad and z < r.z1 + pad then
			return true
		end
	end
	return false
end

local roads, blockers, buildings = {}, {}, {}

local function addRoad(kind, cx, cz, sx, sz, district, noPart)
	local r = {
		kind = kind, cx = cx, cz = cz, x0 = cx - sx / 2, x1 = cx + sx / 2, z0 = cz - sz / 2, z1 = cz + sz / 2,
		dir = sx >= sz and "x" or "z", hw = math.min(sx, sz) / 2, district = district or districtOf(cx, cz),
	}
	table.insert(roads, r)
	if not noPart then
		slab(F.Roads, kind, r.x0, r.x1, r.z0, r.z1, ROAD_TOP, 1, kind == "alley" and C.alley or C.road, Enum.Material.Asphalt)
	end
	return r
end
local function onRoad(x, z, pad, except)
	for _, r in roads do
		if r ~= except and x > r.x0 - pad and x < r.x1 + pad and z > r.z0 - pad and z < r.z1 + pad then
			return r
		end
	end
	return nil
end
local function inLand(rect, margin)
	return rect.x0 > LAND_X0 + margin and rect.x1 < LAND_X1 - margin and rect.z0 > LAND_Z0 + margin and rect.z1 < LAND_Z1 - margin
end
local function rectFree(rect, pad)
	if not inLand(rect, 20) then
		return false
	end
	for _, list in { roads, blockers, buildings } do
		for _, b in list do
			if overlaps(rect, b, pad) then
				return false
			end
		end
	end
	return true
end

-- ── Ground, water, map edge ────────────────────────────────────────────
slab(F.Ground, "Ground", LAND_X0, LAND_X1, LAND_Z0, LAND_Z1, 0, 6, C.ground, Enum.Material.Concrete)
for _, p in slab(F.Ground, "Water", LAND_X1, 3600, LAND_Z0, LAND_Z1, -3, 10, C.water, Enum.Material.Glass) do
	p.Transparency = 0.1
end
for _, w in {
	{ LAND_X0 - 10, LAND_X0, LAND_Z0 - 10, LAND_Z1 + 10 }, { 3600, 3610, LAND_Z0 - 10, LAND_Z1 + 10 },
	{ LAND_X0 - 10, 3610, LAND_Z0 - 10, LAND_Z0 }, { LAND_X0 - 10, 3610, LAND_Z1, LAND_Z1 + 10 },
} do
	for _, p in slab(F.Ground, "EdgeWall", w[1], w[2], w[3], w[4], 300, 310, C.barrier) do
		p.Transparency = 1
		p.CastShadow = false
	end
end
slab(F.Props, "QuayWall", LAND_X1 - 2, LAND_X1, LAND_Z0, LAND_Z1, 3, 3.2, C.barrier, Enum.Material.Concrete)

-- ── Highway ring + arterials ───────────────────────────────────────────
addRoad("highway", 0, -3550, 5680, RW.highway, "Highway")
addRoad("highway", 0, 3550, 5680, RW.highway, "Highway")
addRoad("highway", -2800, 0, RW.highway, 7180, "Highway")
addRoad("highway", 2800, 0, RW.highway, 7180, "Highway")
-- Outer jersey barriers (gap on the east side where the docks quay is).
slab(F.Props, "Barrier", -2842, 2842, -3594, -3590, 3.2, 3, C.barrier, Enum.Material.Concrete)
slab(F.Props, "Barrier", -2842, 2842, 3590, 3594, 3.2, 3, C.barrier, Enum.Material.Concrete)
slab(F.Props, "Barrier", -2844, -2840, -3594, 3594, 3.2, 3, C.barrier, Enum.Material.Concrete)
slab(F.Props, "Barrier", 2840, 2844, -3594, -1050, 3.2, 3, C.barrier, Enum.Material.Concrete)
slab(F.Props, "Barrier", 2840, 2844, 1650, 3594, 3.2, 3, C.barrier, Enum.Material.Concrete)

addRoad("arterial", -1000, 0, RW.arterial, 7100)
addRoad("arterial", 1000, -975, RW.arterial, 5150)
addRoad("arterial", 0, -1000, 5600, RW.arterial)
addRoad("arterial", -900, 1000, 3800, RW.arterial)
addRoad("arterial", 900, 1600, 3800, RW.arterial)

-- ── Expressway (elevated, x = 0) ───────────────────────────────────────
local DECK_TOP, DECK_HALF = 45, 35
table.insert(blockers, { x0 = -DECK_HALF - 6, x1 = DECK_HALF + 6, z0 = -3510, z1 = 3510 })
slab(F.Expressway, "Deck", -DECK_HALF, DECK_HALF, -3110, 3110, DECK_TOP, 3, C.road, Enum.Material.Asphalt)
slab(F.Expressway, "DeckWall", -DECK_HALF - 1, -DECK_HALF, -3110, 3110, DECK_TOP + 3, 3, C.barrier, Enum.Material.Concrete)
slab(F.Expressway, "DeckWall", DECK_HALF, DECK_HALF + 1, -3110, 3110, DECK_TOP + 3, 3, C.barrier, Enum.Material.Concrete)
do
	local run, rise = 400, DECK_TOP - ROAD_TOP
	local len, angle = math.sqrt(run * run + rise * rise), math.atan2(rise, run)
	-- North ramp climbs toward +Z, south ramp descends toward +Z.
	for _, ramp in { { z = -3310, a = -angle }, { z = 3310, a = angle } } do
		local cf = CFrame.new(0, (DECK_TOP + ROAD_TOP) / 2, ramp.z) * CFrame.Angles(ramp.a, 0, 0) * CFrame.new(0, -1.5, 0)
		newPart(F.Expressway, "Ramp", Vector3.new(DECK_HALF * 2, 3, len + 2), cf, C.road, Enum.Material.Asphalt)
	end
end

-- ── Downtown: streets, alleys, tall towers ────────────────────────────
-- { position, half width }
local ST, ART = RW.street / 2, RW.arterial / 2
local dtX = { { -1000, ART }, { -750, ST }, { -500, ST }, { -250, ST }, { 0, RW.avenueNS / 2 }, { 250, ST }, { 500, ST }, { 750, ST }, { 1000, ART } }
local dtZ = { { -1000, ART }, { -750, ST }, { -500, ST }, { -250, ST }, { 0, RW.avenueEW / 2 }, { 250, ST }, { 500, ST }, { 750, ST }, { 1000, ART } }
for i = 2, #dtX - 1 do
	addRoad(dtX[i][1] == 0 and "avenue" or "street", dtX[i][1], 0, dtX[i][2] * 2, 1950)
end
for i = 2, #dtZ - 1 do
	addRoad(dtZ[i][1] == 0 and "avenue" or "street", 0, dtZ[i][1], 1950, dtZ[i][2] * 2)
end

local function forBlocks(xs, zs, fn)
	for i = 1, #xs - 1 do
		for j = 1, #zs - 1 do
			local x0, x1 = xs[i][1] + xs[i][2], xs[i + 1][1] - xs[i + 1][2]
			local z0, z1 = zs[j][1] + zs[j][2], zs[j + 1][1] - zs[j + 1][2]
			if x1 - x0 > 30 and z1 - z0 > 30 then
				fn(x0, x1, z0, z1, i, j)
			end
		end
	end
end

-- ── Open Lots: parking pads, local roads ──────────────────────────────
addRoad("local", 880, -2000, 3760, RW["local"])
addRoad("local", 880, -2700, 3760, RW["local"])
addRoad("local", 1400, -2267, RW["local"], 2485)
local pads = {
	{ -500, -1500, 600, 560 }, { 700, -1500, 480, 560 }, { 2100, -1500, 760, 560 },
	{ -500, -2350, 560, 520 }, { 2100, -2350, 700, 520 }, { 700, -3100, 760, 600 },
}
for _, p in pads do
	local rect = { x0 = p[1] - p[3] / 2, x1 = p[1] + p[3] / 2, z0 = p[2] - p[4] / 2, z1 = p[2] + p[4] / 2 }
	table.insert(blockers, rect)
	slab(F.Roads, "ParkingLot", rect.x0, rect.x1, rect.z0, rect.z1, ROAD_TOP + 0.02, 1, C.lot, Enum.Material.Asphalt)
	for x = rect.x0 + 20, rect.x1 - 20, 24 do -- parking bay lines
		newPart(F.Props, "BayLine", Vector3.new(0.6, 0.05, 30), CFrame.new(x, ROAD_TOP + 0.05, rect.z0 + 25), C.white)
	end
end
-- Meet spot: neon pillars around pad 4.
for k = 0, 7 do
	local a = k / 8 * math.pi * 2
	local x, z = -500 + math.cos(a) * 300, -2350 + math.sin(a) * 280
	neonPart(F.Signs, "MeetPillar", Vector3.new(3, 26, 3), CFrame.new(x, 13, z), NEON[k % #NEON + 1], "NeonSign")
end

-- ── Docks / Industrial ────────────────────────────────────────────────
addRoad("local", 1900, 300, RW.docks, 2550)
addRoad("local", 1893, 300, 1735, RW.docks)
addRoad("local", 0, 1300, 1950, RW.docks)
local function containerYard(x0, x1, z0, z1)
	local x = x0 + 4
	local col = 0
	while x + 8 < x1 do
		col += 1
		local z = z0
		while z < z1 - 40 do
			local len = math.min(rng:NextInteger(80, 200), z1 - z)
			local stack = rng:NextInteger(1, 3)
			local rect = { x0 = x, x1 = x + 8, z0 = z, z1 = z + len }
			if rectFree(rect, 2) then
				table.insert(buildings, rect)
				newPart(F.Props, "Containers", Vector3.new(8, 8.6 * stack, len), CFrame.new(x + 4, 4.3 * stack, z + len / 2),
					CONTAINER[rng:NextInteger(1, #CONTAINER)], Enum.Material.CorrodedMetal)
			end
			z += len + RW.dockLane -- cross lane
		end
		if col % 3 == 0 then -- register some lanes as drivable (spawn points use them)
			addRoad("lane", x + 8 + RW.dockLane / 2, (z0 + z1) / 2, RW.dockLane, z1 - z0, "Docks", true)
		end
		x += 8 + RW.dockLane
	end
end
containerYard(1030, 1870, -970, 270)
containerYard(1030, 1870, 330, 1570)
for _, z in { -700, -200, 300, 800, 1300 } do -- quay cranes
	local cc = Color3.fromRGB(230, 140, 30)
	for _, lx in { 2880, 2960 } do
		for _, lz in { z - 18, z + 18 } do
			newPart(F.Props, "CraneLeg", Vector3.new(3, 70, 3), CFrame.new(lx, 35, lz), cc, Enum.Material.Metal)
		end
	end
	newPart(F.Props, "CraneBeam", Vector3.new(170, 6, 40), CFrame.new(2990, 73, z), cc, Enum.Material.Metal)
	neonPart(F.Signs, "CraneLight", Vector3.new(2, 2, 2), CFrame.new(3074, 77, z), Color3.fromRGB(255, 30, 30), "NeonSign")
end

-- ── Airfield: 3,000-stud straight + taxiway ──────────────────────────
addRoad("runway", 750, 2600, 3000, RW.runway)
addRoad("local", 893, 2000, 3735, RW["local"])
addRoad("local", -700, 2090, RW["local"], 960)
addRoad("local", 2200, 2090, RW["local"], 960)
for x = -700, 2200, 100 do
	newPart(F.Props, "RunwayDash", Vector3.new(30, 0.05, 1.5), CFrame.new(x, ROAD_TOP + 0.03, 2600), C.white)
	for _, side in { -1, 1 } do
		local light = neonPart(F.Lights, "RunwayLight", Vector3.new(1.5, 0.6, 1.5), CFrame.new(x, 0.5, 2600 + side * (RW.runway / 2 + 3)), LAMP.runway, "StreetLight")
		light.CanCollide = false -- cars snagged on them
	end
end

-- ── Residential: street grid ─────────────────────────────────────────
local RES, HW = RW.residential / 2, RW.highway / 2
local resX = { { -2800, HW }, { -2500, RES }, { -2200, RES }, { -1900, RES }, { -1600, RES }, { -1300, RES }, { -1000, ART } }
local resZ = { { -1000, ART }, { -700, RES }, { -400, RES }, { -100, RES }, { 200, RES }, { 500, RES }, { 1000, ART }, { 1300, RES },
	{ 1600, RES }, { 1900, RES }, { 2200, RES }, { 2500, RES }, { 2800, RES }, { 3100, RES }, { 3550, HW } }
for i = 2, #resX - 1 do
	addRoad("residential", resX[i][1], 1265, RW.residential, 4490)
end
for i = 2, #resZ - 1 do
	if resZ[i][1] ~= 1000 then
		addRoad("residential", -1900, resZ[i][1], 1775, RW.residential)
	end
end

-- ── Hills / touge pass (terrain + winding road) ───────────────────────
local TOUGE = {
	Vector3.new(-1025, 0, -1250), Vector3.new(-1350, 2, -1300), Vector3.new(-2400, 20, -1400), Vector3.new(-2560, 32, -1680),
	Vector3.new(-1550, 55, -1850), Vector3.new(-1380, 70, -2120), Vector3.new(-2420, 95, -2300), Vector3.new(-2580, 110, -2600),
	Vector3.new(-1750, 125, -2760), Vector3.new(-1420, 115, -3000), Vector3.new(-1700, 75, -3250), Vector3.new(-2350, 35, -3330),
	Vector3.new(-2620, 10, -3440), Vector3.new(-2700, 0, -3515),
}
local samples = {}
do
	local function cr(p0, p1, p2, p3, t)
		local t2, t3 = t * t, t * t * t
		return 0.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (3 * p1 - p0 - 3 * p2 + p3) * t3)
	end
	for i = 1, #TOUGE - 1 do
		local p0, p1, p2, p3 = TOUGE[math.max(i - 1, 1)], TOUGE[i], TOUGE[i + 1], TOUGE[math.min(i + 2, #TOUGE)]
		local n = math.max(2, math.ceil((p2 - p1).Magnitude / 30))
		for k = 0, n - 1 do
			table.insert(samples, cr(p0, p1, p2, p3, k / n))
		end
	end
	table.insert(samples, TOUGE[#TOUGE])
end
local function nearTouge(x, z, dist)
	for _, s in samples do
		if (s.X - x) ^ 2 + (s.Z - z) ^ 2 < dist * dist then
			return true
		end
	end
	return false
end

-- ── Dealership plots: reserved before buildings so nothing is built on them ──
local PLOT_W, PLOT_D = 110, 120
local candidates = {}
for _, r in roads do
	if r.kind == "arterial" or r.kind == "street" or r.kind == "residential" or r.kind == "local" or r.kind == "highway" then
		local a0, a1 = (r.dir == "x" and r.x0 or r.z0) + 80, (r.dir == "x" and r.x1 or r.z1) - 80
		for t = a0, a1, 100 do
			for _, side in { -1, 1 } do
				local rect, cf
				if r.dir == "x" then
					local zc = r.cz + side * (r.hw + 8 + PLOT_D / 2)
					rect = { x0 = t - PLOT_W / 2, x1 = t + PLOT_W / 2, z0 = zc - PLOT_D / 2, z1 = zc + PLOT_D / 2 }
					cf = CFrame.lookAt(Vector3.new(t, 0, zc), Vector3.new(t, 0, r.cz))
				else
					local xc = r.cx + side * (r.hw + 8 + PLOT_D / 2)
					rect = { x0 = xc - PLOT_D / 2, x1 = xc + PLOT_D / 2, z0 = t - PLOT_W / 2, z1 = t + PLOT_W / 2 }
					cf = CFrame.lookAt(Vector3.new(xc, 0, t), Vector3.new(r.cx, 0, t))
				end
				local outward = r.kind == "highway" and cf.Position.Magnitude > Vector3.new(r.cx, 0, r.cz).Magnitude
				if not outward and rectFree(rect, 4) and not nearTouge(cf.X, cf.Z, 150) then
					table.insert(candidates, { rect = rect, cf = cf, district = districtOf(cf.X, cf.Z) })
				end
			end
		end
	end
end
local plots = {}
do -- farthest-point sampling: each new plot is the candidate farthest from all chosen ones
	local best, bestD = nil, math.huge
	for _, c in candidates do
		local d = c.cf.Position.Magnitude
		if d < bestD then
			best, bestD = c, d
		end
	end
	table.insert(plots, best)
	while #plots < 20 do
		local pick, pickD = nil, -1
		for _, c in candidates do
			local m = math.huge
			for _, p in plots do
				m = math.min(m, (c.cf.Position - p.cf.Position).Magnitude)
			end
			if m > pickD and not overlaps(c.rect, plots[1].rect, 0) then
				pick, pickD = c, m
			end
		end
		if not pick then
			break -- ran out of candidates
		end
		table.insert(plots, pick)
	end
end
for id, p in plots do
	table.insert(blockers, p.rect)
	local cf = p.cf
	newPart(F.Plots, "PlotPad", Vector3.new(PLOT_W, 1, PLOT_D), cf * CFrame.new(0, ROAD_TOP + 0.05 - 0.5, 0), C.pad, Enum.Material.Concrete)
	local m = marker(F.Plots, "DealershipPlot", Vector3.new(PLOT_W, 1, PLOT_D), cf * CFrame.new(0, 1, 0))
	m:SetAttribute("PlotId", id)
	m:SetAttribute("District", p.district)
	CollectionService:AddTag(m, "DealershipPlot")
	local front = cf * CFrame.new(0, 0, -PLOT_D / 2 + 4)
	for _, sx in { -18, 18 } do
		newPart(F.Plots, "SignPole", Vector3.new(1, 16, 1), front * CFrame.new(sx, 8, 0), C.pole, Enum.Material.Metal)
	end
	neonPart(F.Signs, "DealerSign", Vector3.new(40, 6, 1), front * CFrame.new(0, 18, 0), NEON[id % #NEON + 1], "NeonSign")
end

-- ── Terrain for the hills (cleared first, only in the hills box) ──────
local T = workspace.Terrain
T:FillBlock(CFrame.new(-2025, 190, -2375), Vector3.new(2050, 400, 2750), Enum.Material.Air)
for i = 1, #samples - 1 do
	local a, b = samples[i], samples[i + 1]
	local mid, len = (a + b) / 2, (b - a).Magnitude
	local yaw = CFrame.lookAt(Vector3.new(a.X, 0, a.Z), Vector3.new(b.X, 0, b.Z)).Rotation
	if mid.Y > 6 then
		local top = mid.Y - 4
		T:FillBlock(CFrame.new(mid.X, (top - 12) / 2, mid.Z) * yaw, Vector3.new(RW.touge + 36, top + 12, len + 8), Enum.Material.Grass)
		if mid.Y > 20 then
			local t2 = mid.Y - 16
			T:FillBlock(CFrame.new(mid.X, (t2 - 12) / 2, mid.Z) * yaw, Vector3.new(RW.touge + 126, t2 + 12, len + 8), Enum.Material.Rock)
		end
	end
end
for _ = 1, 30 do
	local r = rng:NextNumber(70, 170)
	local x, z = rng:NextNumber(-2700, -1150), rng:NextNumber(-3450, -1150)
	local nearPlot = false
	for _, p in plots do
		if (p.cf.Position - Vector3.new(x, 0, z)).Magnitude < r + 120 then
			nearPlot = true
		end
	end
	if not nearPlot and not nearTouge(x, z, r + 45) then
		T:FillBall(Vector3.new(x, rng:NextNumber(-r * 0.5, r * 0.25), z), r, Enum.Material.Rock)
	end
end
-- Touge road parts + guard rails
for i = 1, #samples - 1 do
	local a, b = samples[i], samples[i + 1]
	local mid, len = (a + b) / 2, (b - a).Magnitude
	local cf = CFrame.lookAt(mid, b)
	newPart(F.Touge, "TougeRoad", Vector3.new(RW.touge, 6, len + 4), cf * CFrame.new(0, ROAD_TOP - 3, 0), C.road, Enum.Material.Asphalt)
	if mid.Y > 6 then
		for _, sx in { -(RW.touge / 2 + 0.4), RW.touge / 2 + 0.4 } do
			newPart(F.Touge, "GuardRail", Vector3.new(0.8, 3, len + 1), cf * CFrame.new(sx, ROAD_TOP + 1.5, 0), C.barrier, Enum.Material.Metal)
		end
	end
end

-- ── Buildings ─────────────────────────────────────────────────────────
-- One wall sign on a random face: a lettered panel (some large), a vertical blade sign, or a round logo.
local FACES = { -- wall normal, axis the face runs along, text face of a flat panel
	{ n = Vector3.xAxis, along = "z", face = Enum.NormalId.Right },
	{ n = -Vector3.xAxis, along = "z", face = Enum.NormalId.Left },
	{ n = Vector3.zAxis, along = "x", face = Enum.NormalId.Back },
	{ n = -Vector3.zAxis, along = "x", face = Enum.NormalId.Front },
}
local function sign(rect, h)
	local color = NEON[rng:NextInteger(1, #NEON)]
	local fi = rng:NextInteger(1, 4)
	local f = FACES[fi]
	local faceW = f.along == "z" and (rect.z1 - rect.z0) or (rect.x1 - rect.x0)
	local cx, cz = (rect.x0 + rect.x1) / 2, (rect.z0 + rect.z1) / 2
	local wall = Vector3.new(fi == 1 and rect.x1 or fi == 2 and rect.x0 or cx, 0, fi == 3 and rect.z1 or fi == 4 and rect.z0 or cz)
	local roll = rng:NextNumber()
	local kind = roll < 0.5 and "panel" or roll < 0.82 and "blade" or "round"
	local big = kind == "panel" and rng:NextNumber() < 0.25
	local w = kind == "blade" and 4 or kind == "round" and rng:NextInteger(5, 10)
		or math.min(big and rng:NextInteger(30, 50) or rng:NextInteger(14, 30), faceW - 4)
	local sh = kind == "blade" and rng:NextInteger(18, 36) or kind == "round" and w
		or (big and rng:NextInteger(10, 16) or rng:NextInteger(5, 9))
	sh = math.min(sh, h - 4)
	if sh < 4 or w < 4 then
		return
	end
	local maxY = math.min(h - sh / 2 - 1, 120)
	local y = maxY > sh / 2 + 2 and rng:NextNumber(sh / 2 + 2, maxY) or sh / 2 + 2
	local span = kind == "blade" and 0.8 or w
	local along = rng:NextNumber(-faceW / 2 + span / 2 + 1, faceW / 2 - span / 2 - 1)
	local alongV = f.along == "z" and Vector3.new(0, 0, along) or Vector3.new(along, 0, 0)
	if kind == "round" then
		roundSign(F.Signs, w / 2, wall + alongV + f.n * 0.4 + Vector3.new(0, y, 0), f.n, color)
	elseif kind == "blade" then
		local size = f.along == "z" and Vector3.new(4, sh, 0.8) or Vector3.new(0.8, sh, 4)
		local faces = f.along == "z" and { Enum.NormalId.Front, Enum.NormalId.Back } or { Enum.NormalId.Left, Enum.NormalId.Right }
		textSign(F.Signs, size, CFrame.new(wall + alongV + f.n * 2.4 + Vector3.new(0, y, 0)), color, faces, true)
	else
		local size = f.along == "z" and Vector3.new(0.6, sh, w) or Vector3.new(w, sh, 0.6)
		textSign(F.Signs, size, CFrame.new(wall + alongV + f.n * 0.35 + Vector3.new(0, y, 0)), color, { f.face }, false)
	end
end

-- Billboard on poles on top of a tall building, facing a random side.
local function roofSign(rect, h)
	local f = FACES[rng:NextInteger(1, 4)]
	local faceW = f.along == "z" and (rect.z1 - rect.z0) or (rect.x1 - rect.x0)
	local w = math.min(rng:NextInteger(30, 60), faceW - 6)
	if w < 16 then
		return
	end
	local sh = rng:NextInteger(12, 20)
	local c = Vector3.new((rect.x0 + rect.x1) / 2, h + 4 + sh / 2, (rect.z0 + rect.z1) / 2)
	local size = f.along == "z" and Vector3.new(0.8, sh, w) or Vector3.new(w, sh, 0.8)
	textSign(F.Signs, size, CFrame.new(c), NEON[rng:NextInteger(1, #NEON)], { f.face }, false)
	local side = f.along == "z" and Vector3.zAxis or Vector3.xAxis
	for _, k in { -0.35, 0.35 } do
		newPart(F.Signs, "SignPole", Vector3.new(1, 5, 1), CFrame.new(c + side * w * k - Vector3.new(0, sh / 2 + 2.5, 0)), C.pole, Enum.Material.Metal)
	end
end

local function building(x0, x1, z0, z1, h, signs, material)
	local rect = { x0 = x0, x1 = x1, z0 = z0, z1 = z1 }
	for _, b in blockers do
		if overlaps(rect, b, 3) then
			return nil
		end
	end
	if nearTouge((x0 + x1) / 2, (z0 + z1) / 2, 60) then
		return nil
	end
	table.insert(buildings, rect)
	newPart(F.Buildings, "Building", Vector3.new(x1 - x0, h, z1 - z0), CFrame.new((x0 + x1) / 2, h / 2, (z0 + z1) / 2),
		BUILDING[rng:NextInteger(1, #BUILDING)], material or Enum.Material.Concrete)
	for _ = 1, signs do
		sign(rect, h)
	end
	if h > 110 and rng:NextNumber() < 0.35 then
		roofSign(rect, h)
	end
	return rect
end

-- Downtown blocks, each split by an alley, then 2-3 towers per half.
forBlocks(dtX, dtZ, function(x0, x1, z0, z1, i, j)
	local halves
	if (i + j) % 2 == 0 then
		local mx = (x0 + x1) / 2
		addRoad("alley", mx, (z0 + z1) / 2, RW.alley, z1 - z0)
		halves = { { x0, mx - RW.alley / 2, z0, z1 }, { mx + RW.alley / 2, x1, z0, z1 } }
	else
		local mz = (z0 + z1) / 2
		addRoad("alley", (x0 + x1) / 2, mz, x1 - x0, RW.alley)
		halves = { { x0, x1, z0, mz - RW.alley / 2 }, { x0, x1, mz + RW.alley / 2, z1 } }
	end
	for _, hb in halves do
		local hx0, hx1, hz0, hz1 = hb[1] + 4, hb[2] - 4, hb[3] + 4, hb[4] - 4
		local n = rng:NextInteger(2, 3)
		local alongX = (hx1 - hx0) >= (hz1 - hz0)
		local total = alongX and (hx1 - hx0) or (hz1 - hz0)
		local seg = (total - (n - 1) * 4) / n
		for k = 0, n - 1 do
			local s0 = (alongX and hx0 or hz0) + k * (seg + 4)
			local cx, cz = (hx0 + hx1) / 2, (hz0 + hz1) / 2
			local d = math.sqrt(cx * cx + cz * cz)
			local h = rng:NextNumber(60, 140) + math.max(0, 1 - d / 1300) * rng:NextNumber(100, 280)
			if alongX then
				building(s0, s0 + seg, hz0, hz1, h, rng:NextInteger(1, 3))
			else
				building(hx0, hx1, s0, s0 + seg, h, rng:NextInteger(1, 3))
			end
		end
	end
end)

-- Residential: rows of small houses on two sides of each block; some corner stores with a sign.
forBlocks(resX, resZ, function(x0, x1, z0, z1)
	for _, row in { { z0 + 8, z0 + 36 }, { z1 - 36, z1 - 8 } } do
		for x = x0 + 10, x1 - 40, 50 do
			local w = rng:NextInteger(28, 38)
			building(x, x + w, row[1], row[2], rng:NextInteger(14, 26), (rng:NextNumber() < 0.08) and 1 or 0)
		end
	end
end)

-- Random filler (lots, docks warehouses, airfield hangars).
local function filler(x0, x1, z0, z1, count, wMin, wMax, hMin, hMax, signChance, material)
	local placed, tries = 0, 0
	while placed < count and tries < count * 40 do
		tries += 1
		local w, d = rng:NextNumber(wMin, wMax), rng:NextNumber(wMin, wMax)
		local x, z = rng:NextNumber(x0, x1 - w), rng:NextNumber(z0, z1 - d)
		local rect = { x0 = x, x1 = x + w, z0 = z, z1 = z + d }
		if rectFree(rect, 10) and not nearTouge(x + w / 2, z + d / 2, 80) then
			building(x, x + w, z, z + d, rng:NextNumber(hMin, hMax), rng:NextNumber() < signChance and rng:NextInteger(1, 2) or 0, material)
			placed += 1
		end
	end
end
filler(-975, 2760, -3510, -1025, 26, 40, 120, 12, 40, 0.35)
filler(1925, 2760, -975, 1575, 14, 90, 170, 25, 45, 0.15, Enum.Material.DiamondPlate)
filler(-975, 975, 1025, 1575, 10, 70, 140, 20, 40, 0.15, Enum.Material.DiamondPlate)
filler(-975, 2760, 2650, 3480, 14, 110, 200, 30, 55, 0.2, Enum.Material.Metal)
filler(-975, 2760, 2030, 2560, 10, 50, 110, 15, 30, 0.25)

-- ── Streetlights ──────────────────────────────────────────────────────
local function lamp(x, z, real, color, baseY)
	baseY = baseY or 0
	local pole = newPart(F.Lights, "LampPole", Vector3.new(0.8, 18, 0.8), CFrame.new(x, baseY + 9, z), C.pole, Enum.Material.Metal)
	pole.CastShadow = false
	local head = neonPart(F.Lights, "LampHead", Vector3.new(3, 0.6, 3), CFrame.new(x, baseY + 18.3, z), color, "StreetLight")
	if real then
		local l = Instance.new("SpotLight")
		l.Face = Enum.NormalId.Bottom
		l.Range = 45
		l.Angle = 110
		l.Brightness = 3
		l.Color = color
		l.Shadows = false
		l.Enabled = false
		l.Parent = head
	end
end
local SPACING = { street = 80, avenue = 80, arterial = 150, highway = 150, residential = 150, ["local"] = 150 }
local lampCount, realCount = 0, 0
for _, r in roads do
	local spacing = SPACING[r.kind]
	if spacing then
		local color = (r.district == "Downtown" and LAMP.downtown) or (r.kind == "highway" and LAMP.highway)
			or (r.district == "Docks" and LAMP.docks) or LAMP.warm
		local real = r.kind == "street" or r.kind == "avenue"
		local a0, a1 = (r.dir == "x" and r.x0 or r.z0), (r.dir == "x" and r.x1 or r.z1)
		local i = 0
		for t = a0 + spacing / 2, a1, spacing do
			i += 1
			local side = (i % 2 == 0) and 1 or -1
			local off = r.hw + 3
			local x, z = (r.dir == "x") and t or r.cx + side * off, (r.dir == "x") and r.cz + side * off or t
			if not onRoad(x, z, 2) and not inRects(x, z, buildings, 1) and not inRects(x, z, blockers, 0) and not nearTouge(x, z, RW.touge / 2 + 4) then
				lampCount += 1
				local isReal = real and lampCount % 2 == 0
				if isReal then
					realCount += 1
				end
				lamp(x, z, isReal, color)
			end
		end
	end
end
for k = 0, 40 do -- expressway deck lamps, alternating sides
	lampCount += 1
	lamp((k % 2 == 0) and -(DECK_HALF - 2) or (DECK_HALF - 2), -3000 + k * 150, false, LAMP.highway, DECK_TOP)
end
for i = 1, #samples, 7 do -- sparse touge lamps
	local s = samples[i]
	local nxt = samples[math.min(i + 1, #samples)]
	local right = CFrame.lookAt(s, nxt + Vector3.new(0, 0.001, 0)).RightVector
	local p = s + right * (RW.touge / 2 + 3)
	lampCount += 1
	lamp(p.X, p.Z, false, LAMP.warm, s.Y)
end

-- Expressway pillars (skip any that would block a ground road crossing underneath).
for z = -3000, 3000, 150 do
	local blocked = false
	for _, r in roads do
		if r.dir == "x" and 0 > r.x0 and 0 < r.x1 and z > r.z0 - 6 and z < r.z1 + 6 then
			blocked = true
		end
	end
	if not blocked then
		newPart(F.Expressway, "Pillar", Vector3.new(6, DECK_TOP - 3, 6), CFrame.new(0, (DECK_TOP - 3) / 2, z), C.barrier, Enum.Material.Concrete)
	end
end

-- ── Car spawn points (farthest-point sampling per district) ───────────
local spawnCands = {}
local function addCand(district, kind, pos, look)
	spawnCands[district] = spawnCands[district] or {}
	table.insert(spawnCands[district], { kind = kind, cf = CFrame.lookAt(pos, pos + look) })
end
for _, r in roads do
	if r.kind ~= "runway" then
		local a0, a1 = (r.dir == "x" and r.x0 or r.z0) + 30, (r.dir == "x" and r.x1 or r.z1) - 30
		for t = a0, a1, 40 do
			local lane = r.hw >= 20 and r.hw * 0.5 or 0
			local x, z = (r.dir == "x") and t or r.cx + lane, (r.dir == "x") and r.cz + lane or t
			if not onRoad(x, z, 8, r) and not inRects(x, z, buildings, 6) and not inRects(x, z, blockers, 4) then
				local look = r.dir == "x" and Vector3.new(1, 0, 0) or Vector3.new(0, 0, 1)
				addCand(r.district, r.kind, Vector3.new(x, ROAD_TOP + 1.5, z), look)
			end
		end
	end
end
for i = 2, #samples - 1, 3 do
	local s = samples[i]
	addCand("Hills", "touge", s + Vector3.new(0, ROAD_TOP + 1.5, 0), (samples[i + 1] - s) * Vector3.new(1, 0, 1))
end
local function fps(list, n, chosen)
	chosen = chosen or {}
	while #chosen < n and #chosen < #list do
		local pick, pickD = nil, -math.huge
		for _, c in list do
			local m = math.huge
			for _, p in chosen do
				m = math.min(m, (c.cf.Position - p.cf.Position).Magnitude)
			end
			if #chosen == 0 then
				m = -(c.cf.Position - Vector3.new(0, 0, 0)).Magnitude
			end
			if m > pickD then
				pick, pickD = c, m
			end
		end
		if not pick then
			break
		end
		table.insert(chosen, pick)
	end
	return chosen
end
local function ofKind(list, kind)
	local out = {}
	for _, c in list or {} do
		if c.kind == kind then
			table.insert(out, c)
		end
	end
	return out
end
local spawnPlan = {
	Downtown = fps(spawnCands.Downtown, 6, fps(ofKind(spawnCands.Downtown, "alley"), 2)),
	Docks = fps(spawnCands.Docks, 5, fps(ofKind(spawnCands.Docks, "lane"), 2)),
	OpenLots = fps(spawnCands.OpenLots, 4), Hills = fps(spawnCands.Hills, 4), Residential = fps(spawnCands.Residential, 4),
	Airfield = fps(spawnCands.Airfield, 4), Highway = fps(spawnCands.Highway, 4),
}
local spawnCount = 0
for district, list in spawnPlan do
	for _, c in list do
		spawnCount += 1
		local m = marker(F.SpawnPoints, "CarSpawnPoint", Vector3.new(8, 1, 16), c.cf)
		m:SetAttribute("District", district)
		m:SetAttribute("RoadKind", c.kind)
		CollectionService:AddTag(m, "CarSpawnPoint")
	end
end

-- Player spawn (Phase 2 moves players to their dealership).
local spawn = Instance.new("SpawnLocation")
spawn.Name = "SpawnLocation"
spawn.Anchored = true
spawn.Size = Vector3.new(12, 1, 12)
spawn.CFrame = CFrame.new(150, ROAD_TOP + 0.5, 0)
spawn.Neutral = true
spawn.Duration = 0
spawn:SetAttribute("CitySpawn", true)
spawn.Parent = City

City.Parent = workspace

-- ── Report ────────────────────────────────────────────────────────────
local partCount = 0
for _, d in City:GetDescendants() do
	if d:IsA("BasePart") then
		partCount += 1
	end
end
local lines = { ("Parts: %d | lamps: %d (real lights: %d) | roads: %d | buildings/containers: %d"):format(partCount, lampCount, realCount, #roads, #buildings) }
local perDistrict, nn, maxCenter = {}, {}, 0
for _, p in plots do
	perDistrict[p.district] = (perDistrict[p.district] or 0) + 1
	local m = math.huge
	for _, q in plots do
		if q ~= p then
			m = math.min(m, (p.cf.Position - q.cf.Position).Magnitude)
		end
	end
	table.insert(nn, m)
	maxCenter = math.max(maxCenter, p.cf.Position.Magnitude)
end
table.sort(nn)
local sum = 0
for _, v in nn do
	sum += v
end
local pd = {}
for k, v in perDistrict do
	table.insert(pd, k .. "=" .. v)
end
table.sort(pd)
table.insert(lines, ("Plots: %d | per district: %s"):format(#plots, table.concat(pd, ", ")))
table.insert(lines, ("Plot nearest-neighbour distance: min %d, avg %d, max %d | farthest plot from centre: %d"):format(math.floor(nn[1]), math.floor(sum / #nn), math.floor(nn[#nn]), math.floor(maxCenter)))
local sp = {}
for k, v in spawnPlan do
	local kinds = {}
	for _, c in v do
		kinds[c.kind] = (kinds[c.kind] or 0) + 1
	end
	local ks = {}
	for kk, vv in kinds do
		table.insert(ks, kk .. ":" .. vv)
	end
	table.insert(sp, ("%s=%d (%s)"):format(k, #v, table.concat(ks, " ")))
end
table.sort(sp)
table.insert(lines, ("Car spawn points: %d | %s"):format(spawnCount, table.concat(sp, ", ")))

-- Check: every plot / spawn marker stands on drivable ground with nothing solid inside its box (car height).
local solid = OverlapParams.new()
solid.FilterType = Enum.RaycastFilterType.Include
solid.FilterDescendantsInstances = { F.Buildings, F.Props, F.Signs, F.Lights, F.Expressway }
local floor = RaycastParams.new()
floor.FilterType = Enum.RaycastFilterType.Include
floor.FilterDescendantsInstances = { F.Ground, F.Roads, F.Plots, F.Touge }
local problems = {}
for _, folder in { F.Plots, F.SpawnPoints } do
	for _, m in folder:GetChildren() do
		if m.Name == "DealershipPlot" or m.Name == "CarSpawnPoint" then
			local hit = workspace:Raycast(m.Position + Vector3.new(0, 5, 0), Vector3.new(0, -20, 0), floor)
			local inside = 0
			for _, p in workspace:GetPartBoundsInBox(m.CFrame * CFrame.new(0, 4, 0), Vector3.new(m.Size.X, 6, m.Size.Z), solid) do
				if p.Name ~= "DealerSign" then -- the plot's own sign
					inside += 1
				end
			end
			if not hit or inside > 0 then
				table.insert(problems, ("%s %s: %s"):format(m.Name, tostring(m.Position), not hit and "no ground" or inside .. " parts inside"))
			end
		end
	end
end
table.insert(lines, #problems == 0 and "Marker check: all plots and spawn points on ground, nothing inside"
	or "Marker check FAILED:\n" .. table.concat(problems, "\n"))
return table.concat(lines, "\n")

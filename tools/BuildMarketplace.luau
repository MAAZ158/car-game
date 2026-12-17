--!nocheck
-- Builds the car marketplace (Phase 7, PHASE7_PLAN.md §A) on the empty parking lot south of downtown: an open hall
-- with a roof on pillars, 24 numbered display spots (MarketSpot1..24, read by ListingService), a "CAR MARKET" sign and
-- its own ParkingLot; cars enter by market_access on the west edge. Run in edit mode: loadstring this file. Re-running rebuilds
-- workspace.Marketplace only.
-- Lot centre, top and size come from markers.json marketplace (ServerStorage.MapV2Data.Markers*).
local markersJson = {}
for i = 1, 9 do
	local v = game.ServerStorage.MapV2Data:FindFirstChild("Markers" .. i)
	if not v then
		break
	end
	table.insert(markersJson, v.Value)
end
local mkt = game:GetService("HttpService"):JSONDecode(table.concat(markersJson)).marketplace
local CENTER = Vector3.new(mkt.center[1], 0, mkt.center[3])
local LOT_TOP = mkt.center[2]
local LOT_W, LOT_D = mkt.size[1], mkt.size[2]
local FLOOR = LOT_TOP + 0.2
local ROOF = LOT_TOP + 23.78
local ROWS, PER_ROW, SPOT_W, SPOT_D, AISLE = 2, 12, 14, 26, 30
local C = {
	floor = Color3.fromRGB(215, 215, 220),
	pad = Color3.fromRGB(235, 235, 240),
	trim = Color3.fromRGB(60, 60, 70),
	wall = Color3.fromRGB(200, 200, 205),
	sign = Color3.fromRGB(40, 200, 255),
	road = Color3.new(0.109804, 0.109804, 0.12549),
}

-- ParkingLot first (MapService draws it from City.Roads); replaces one built here before, wherever it was.
for _, p in workspace.City.Roads:GetChildren() do
	if p.Name == "ParkingLot" and p:GetAttribute("RoadId") == "marketplace" then
		p:Destroy()
	end
end
local lot = Instance.new("Part")
lot.Name = "ParkingLot"
lot.Anchored = true
lot.Size = Vector3.new(LOT_W, 1, LOT_D)
lot.CFrame = CFrame.new(CENTER.X, LOT_TOP - 0.5, CENTER.Z)
lot.Color = C.road
lot.Material = Enum.Material.Asphalt
lot.TopSurface = Enum.SurfaceType.Smooth
lot.BottomSurface = Enum.SurfaceType.Smooth
lot:SetAttribute("RoadId", "marketplace")
lot.Parent = workspace.City.Roads

local old = workspace:FindFirstChild("Marketplace")
if old then
	old:Destroy()
end
local root = Instance.new("Model")
root.Name = "Marketplace"
local spots = Instance.new("Folder")
spots.Name = "Spots"
spots.Parent = root

-- Box from world min/max corners.
local function box(name, x0, y0, z0, x1, y1, z1, color, material, props, parent)
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.Size = Vector3.new(x1 - x0, y1 - y0, z1 - z0)
	p.CFrame = CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
	p.Color = color or C.wall
	p.Material = material or Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	for k, v in props or {} do
		p[k] = v
	end
	p.Parent = parent or root
	return p
end
local function label(part, face, text, color)
	local gui = Instance.new("SurfaceGui")
	gui.Face = face
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 20
	local t = Instance.new("TextLabel")
	t.Size = UDim2.fromScale(1, 1)
	t.BackgroundTransparency = 1
	t.Text = text
	t.TextScaled = true
	t.Font = Enum.Font.GothamBlack
	t.TextColor3 = color or Color3.new(1, 1, 1)
	t.Parent = gui
	gui.Parent = part
end
local ghost = { Transparency = 1, CanCollide = false, CanQuery = false, CanTouch = false }

-- Hall: rows along x, cars face a centre aisle along x; open on the north (road) side and both ends.
local halfW = PER_ROW * SPOT_W / 2 + 16 -- 100
local halfD = SPOT_D + AISLE / 2 + 21 -- 62
local x0, x1, z0, z1 = CENTER.X - halfW, CENTER.X + halfW, CENTER.Z - halfD, CENTER.Z + halfD
assert(halfW + 2 <= LOT_W / 2 and halfD + 2 <= LOT_D / 2, "Marketplace hall (and roof) does not fit the ParkingLot")
box("Floor", x0, LOT_TOP, z0, x1, FLOOR, z1, C.floor, Enum.Material.Concrete)
box("Roof", x0 - 2, ROOF, z0 - 2, x1 + 2, ROOF + 1, z1 + 2, C.trim)
box("BackWall", x0, FLOOR, z0, x1, ROOF, z0 + 1, C.wall)
for x = x0, x1, 40 do
	box("Pillar", x - 1, FLOOR, z1 - 2, x + 1, ROOF, z1, C.trim)
end
for _, x in { x0, x1 - 2 } do
	box("Pillar", x, FLOOR, CENTER.Z - 1, x + 2, ROOF, CENTER.Z + 1, C.trim)
end
local sign = box("Sign", CENTER.X - 40, ROOF + 1, z1 + 1, CENTER.X + 40, ROOF + 9, z1 + 2, C.trim)
label(sign, Enum.NormalId.Back, "CAR MARKET", C.sign)

-- 24 spots: row 1 (north) faces south (-Z) to the aisle, row 2 faces north. A spot marker's -Z is the car's front.
local n = 0
for row = 1, ROWS do
	local zc = CENTER.Z + (if row == 1 then 1 else -1) * (AISLE / 2 + SPOT_D / 2)
	local turn = if row == 1 then CFrame.new() else CFrame.Angles(0, math.pi, 0)
	for i = 1, PER_ROW do
		n += 1
		local xc = CENTER.X + (i - (PER_ROW + 1) / 2) * SPOT_W
		local pad = box("Pad" .. n, xc - SPOT_W / 2 + 0.5, FLOOR, zc - SPOT_D / 2 + 0.5, xc + SPOT_W / 2 - 0.5, FLOOR + 0.05,
			zc + SPOT_D / 2 - 0.5, C.pad, nil, { CanCollide = false, CanQuery = false }, spots)
		-- Number painted at the aisle end of the pad.
		local num = box("Number" .. n, xc - 3, FLOOR, zc - 2, xc + 3, FLOOR + 0.06, zc + 2, C.pad, nil,
			{ Transparency = 1, CanCollide = false, CanQuery = false }, spots)
		num.CFrame = CFrame.new(xc, FLOOR + 0.03, zc) * turn * CFrame.new(0, 0, -(SPOT_D / 2 - 3))
		label(num, Enum.NormalId.Top, tostring(n), C.trim)
		local marker = box("MarketSpot" .. n, xc - 1, FLOOR, zc - 1, xc + 1, FLOOR + 1, zc + 1, nil, nil, ghost, spots)
		marker.CFrame = CFrame.new(xc, FLOOR + 0.5, zc) * turn
		marker:SetAttribute("Spot", n)
	end
end

root.Parent = workspace
return ("Marketplace built: %d spots, hall x %d..%d z %d..%d"):format(n, x0, x1, z0, z1)

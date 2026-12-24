-- The new dealerships (DEALERSHIP_V2_PLAN.md), built when the server starts from the models in ServerStorage.DealKit
-- (ImportDealKit.luau). Used only by DealershipService, and only while Config.Dealership.New is on; the old dealerships
-- then wait in ServerStorage.OldDealerships, so nothing in the place itself changes.
-- Shell (always there): outside, roof, floor, walls, glass, garage, terminal and markers, dark and with closed doors.
-- Open (claimed): lamps, name on the roof, ground floor interior. Floors: the upper floors the owner bought, each with its
-- pair of escalators; roof and roof piece move up. Close (freed): back to the dark shell.
-- Plot space: x across (to the left as seen from the street), z from the street (-60) to the back (60). The room's floor
-- lies LIFT above the plot; the garage stands on the plot itself. Geometry as in the test room (BuildDealRoom.luau).
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local cfg = Config.Dealership

local DealershipKit = {}

local LIFT = 0.3
DealershipKit.LIFT = LIFT -- the room's floor above the plot (StaffService)
local ROOF, STOREY = 19, 14 -- top of the ground floor's roof (= floor 2); from floor to floor above it
local M = Enum.Material
local NORTH, SOUTH, EAST, WEST = Vector3.new(0, 0, 1), Vector3.new(0, 0, -1), Vector3.new(1, 0, 0), Vector3.new(-1, 0, 0) -- back, street, +x, -x
local CREAM, STONE, BRONZE = Color3.fromRGB(218, 198, 166), Color3.fromRGB(198, 176, 144), Color3.fromRGB(92, 66, 38)
local DARK, OFF, WHITE = Color3.fromRGB(38, 36, 36), Color3.fromRGB(58, 54, 50), Color3.new(1, 1, 1)
local CEILING = Color3.fromRGB(212, 192, 162)
local GLOW, SPOT = Color3.fromRGB(150, 86, 56), Color3.fromRGB(255, 196, 128) -- GLOW: strips along the floor, the lamps' orange but softer
local GLOWING = { Lamps = cfg.LampColor, Neon_A = cfg.LampColor, Neon_B = Color3.fromRGB(24, 224, 255) } -- Neon_A: City's light lines
local PINK = Color3.fromRGB(255, 45, 149) -- Neon_A of the Neon style
local CAR_LAMP, ROOM_LAMP, MODEL_LAMPS = 0.5, 0.2, 0.35 -- brightness; MODEL_LAMPS: share of the models' own lamps
local UPPER = 0.75 -- upper floors are lower and closer to their lamps: this share of the ground floor's brightness
local STRIPS = { Deal_Platform_V1 = true, Deal_Reception = true } -- models whose Light part is a strip at the floor
local DECOR = { CanCollide = false, CanQuery = false, CastShadow = false }
local HIDDEN = { Transparency = 1, CanCollide = false, CanQuery = false, CastShadow = false }
-- The platforms of every floor: x, z, the side its ropes face, where the car looks. Displays 4(n-1)+1 to 4n stand on floor n.
local DISPLAYS = { { -11, -42, NORTH, WEST }, { -41, -42, NORTH, EAST }, { -7.4, 18, WEST, SOUTH }, { -44.6, 18, EAST, SOUTH } }

-- Floor n's floor top above the ground floor.
function DealershipKit.Top(n: number): number
	return if n <= 1 then 0 else ROOF + STOREY * (n - 2)
end
local top = DealershipKit.Top

local function put(parent: Instance, base: CFrame, name: string, size: Vector3, cf: CFrame, color: Color3, mat: Enum.Material, more: { [string]: any }?): BasePart
	local p = Instance.new("Part")
	p.Name, p.Anchored, p.CanTouch, p.Size, p.CFrame, p.Color, p.Material = name, true, false, size, base * cf, color, mat
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	for k, v in more or {} do
		(p :: any)[k] = v
	end
	p.Parent = parent
	return p
end

-- Box from corner to corner (plot space).
local function box(parent: Instance, base: CFrame, name: string, x0, y0, z0, x1, y1, z1, color: Color3, mat: Enum.Material, more: { [string]: any }?): BasePart
	return put(parent, base, name, Vector3.new(x1 - x0, y1 - y0, z1 - z0), CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), color, mat, more)
end

local function model(parent: Instance, base: CFrame, name: string, x, y, z, look: Vector3): Model?
	local src = ServerStorage.DealKit:FindFirstChild(name)
	if not src then
		warn("[DealershipKit] missing in ServerStorage.DealKit:", name)
		return nil
	end
	local m, at = src:Clone(), Vector3.new(x, y, z)
	m:PivotTo(base * CFrame.lookAt(at, at + look))
	for _, l in m:GetDescendants() do
		if l:IsA("Light") then
			l.Brightness *= MODEL_LAMPS
			if STRIPS[name] then
				l.Color = Color3.fromRGB(255, 160, 104)
			end
		elseif l:IsA("BasePart") and not l.CanCollide then
			l.CanQuery = false -- ropes, rails, trim: rays would hit their outline box (cars on show stood on the ropes)
		end
	end
	local strip = STRIPS[name] and m:FindFirstChild("Light") :: BasePart?
	if strip then
		strip.Color = GLOW
	end
	m.Parent = parent
	return m
end

local function lamp(parent: Instance, base: CFrame, class: string, x, y, z, range: number, brightness: number)
	local p = put(parent, base, "Lamp", Vector3.new(0.2, 0.2, 0.2), CFrame.new(x, y, z), SPOT, M.SmoothPlastic, HIDDEN)
	local l = Instance.new(class) :: any
	l.Color, l.Range, l.Brightness, l.Shadows = SPOT, range, brightness, false
	if class == "SpotLight" then
		l.Face, l.Angle = Enum.NormalId.Bottom, 75
	end
	l.Parent = p
end

-- Switches the outside's and the garage's lamps, and tints the room's glass while it is closed. Each lamp is replaced by a fresh copy: clients colour tagged parts
-- themselves (LightingController), and the server can't undo that on a part it never changed itself.
local function setLamps(parent: Instance, on: boolean)
	local garage = parent:FindFirstChild("Deal_Garage")
	for _, m in parent:GetChildren() do
		if m:IsA("BasePart") and m.Name == "Glass" then
			m.Color, m.Transparency = if on then WHITE else DARK, if on then 0.8 else 0.12
		end
		for name, color in if m:IsA("Model") then GLOWING else {} do
			local old = m:FindFirstChild(name) :: BasePart?
			if not old then
				continue
			end
			local new = old:Clone()
			if name == "Neon_A" and m:FindFirstChild("Neon_B") then
				color = PINK
			end
			new.Color, new.Material = if on then color else OFF, if on and m == garage then M.Neon else M.SmoothPlastic
			new:SetAttribute("NeonColor", if on and m ~= garage then color else nil)
			for _, tag in { "StreetLight", "NeonSign" } do
				new:RemoveTag(tag)
			end
			if on and m ~= garage then -- the garage is a room: lit by day too
				new:AddTag(if name == "Lamps" then "StreetLight" else "NeonSign")
			end
			for _, l in new:GetChildren() do
				if l:IsA("Light") then
					l.Enabled = on
				end
			end
			old:Destroy()
			new.Parent = m
		end
	end
end

local function pane(parent: Instance, base: CFrame, name: string, x0, y0, z0, x1, y1, z1)
	box(parent, base, name, x0, y0, z0, x1, y1, z1, WHITE, M.Glass, { Transparency = 0.8, CastShadow = false, Reflectance = 0.05 })
		:SetAttribute("SeeThrough", true) -- showroom labels show through it (LabelSightController)
end

-- The glass front and the glass front half of the sides, from y0 to y1; the middle starts door studs higher.
local function glass(parent: Instance, base: CFrame, y0: number, y1: number, door: number)
	for _, g in { { -52, 0, -50, -30.5, -49.6 }, { -21.5, 0, -50, 0, -49.6 }, { -30.5, door, -50, -21.5, -49.6 },
		{ -52, 0, -49.6, -51.6, -12 }, { -0.4, 0, -49.6, 0, -12 } } do
		pane(parent, base, "Glass", g[1], y0 + g[2], g[3], g[4], y1, g[5])
	end
end

local function walls(parent: Instance, base: CFrame, y0: number, y1: number)
	box(parent, base, "Wall", -52, y0, -12, -51, y1, 30, STONE, M.SmoothPlastic)
	box(parent, base, "Wall", -1, y0, -12, 0, y1, 30, STONE, M.SmoothPlastic)
	box(parent, base, "Wall", -51, y0, 29, -1, y1, 30, STONE, M.SmoothPlastic)
end

-- A piece of the outside at height h: 1 ground floor, 2 upper floor, 3 roof.
local function outside(parent: Instance, base: CFrame, style: string, piece: number, h: number): Model?
	local m = model(parent, base, ("Deal_Ext_%s_V%d"):format(style, piece), -26, h, -10, SOUTH)
	local cover = m and m:FindFirstChild("Cover") -- its wooden deck; the room has its own floor
	if cover then
		cover:Destroy()
	end
	for _, name in { "Trim", "Sign", "Lamps", "Neon_A", "Neon_B" } do -- their boxes cover the doorway for rays
		local p = m and m:FindFirstChild(name) :: BasePart?
		if p then
			p.CanQuery = false
		end
	end
	return m
end

-- What every floor has: glowing panels, four platforms with their display markers and lamps, lounges, the ceiling ring.
local function storey(r: Instance, s: Model, base: CFrame, n: number)
	local y = top(n)
	local ceiling = top(n + 1) - 1
	local panel = if n == 1 then "Deal_LightPanel_V1" else "Deal_LightPanel_V2"
	for i = 0, 3 do
		model(r, base, panel, -7.575 - i * 12.283, y, 28.78, SOUTH)
	end
	for i = 0, 2 do
		model(r, base, panel, -1.22, y, -4.61 + i * 13.1, WEST)
		model(r, base, panel, -50.78, y, -4.61 + i * 13.1, EAST)
	end
	box(r, base, "FootGlow", -50.3, y, 28.2, -1.7, y + 0.12, 28.35, GLOW, M.Neon, DECOR)
	box(r, base, "FootGlow", -1.8, y, -12, -1.65, y + 0.12, 28.2, GLOW, M.Neon, DECOR)
	box(r, base, "FootGlow", -50.35, y, -12, -50.2, y + 0.12, 28.2, GLOW, M.Neon, DECOR)
	for i, c in DISPLAYS do
		model(r, base, "Deal_Platform_V1", c[1], y, c[2], c[3])
		lamp(r, base, "SpotLight", c[1], ceiling - 0.3, c[2], 24, CAR_LAMP)
		-- Straight under the dealership's model: found there by name (GetPlotPart). The pad carries the lock sign, read from the middle of the room.
		local slot = (n - 1) * #DISPLAYS + i
		put(s, base, "DisplaySpot" .. slot, Vector3.new(2, 1, 2), CFrame.lookAlong(Vector3.new(c[1], y + 1, c[2]), c[4]), WHITE, M.SmoothPlastic, HIDDEN)
		put(s, base, "DisplayPad" .. slot, Vector3.new(2.6, 0.05, 6), CFrame.lookAlong(Vector3.new(c[1], y + 1.03, c[2]), if c[1] > -26 then NORTH else SOUTH), DARK, M.SmoothPlastic, HIDDEN)
	end
	for _, z in { -32, -8, 22 } do
		lamp(r, base, "PointLight", -26, ceiling - 3, z, 34, ROOM_LAMP)
	end
	for x, cognac in if n == 1 then { [-6.5] = false, [-45.5] = true } else { [-6.5] = false } do -- lounges: teal on the left as you walk in, cognac on the right
		local m = model(r, base, "Deal_Lounge", x, y, -22, SOUTH)
		for _, name in { "Sofa_A", "Sofa_B" } do
			local sofa = m and m:FindFirstChild(name) :: BasePart?
			if sofa then
				sofa.CanCollide = false -- its simple hull fills the seat; the boxes below take over
				local look = sofa:FindFirstChildOfClass("SurfaceAppearance")
				if look and cognac then
					look.Color = Color3.fromRGB(92, 64, 42)
				end
			end
		end
		for _, d in { -1, 1 } do
			local hidden = { Transparency = 1, CastShadow = false }
			put(r, base, "SofaSeat", Vector3.new(8.2, 1.5, 2.4), CFrame.new(x, y + 0.75, -22 + d * 5.8), CREAM, M.SmoothPlastic, hidden)
			put(r, base, "SofaBack", Vector3.new(8.2, 2.7, 0.7), CFrame.new(x, y + 1.35, -22 + d * 7.35), CREAM, M.SmoothPlastic, hidden)
			for _, dx in { -1.7, 1.7 } do
				local seat, at = Instance.new("Seat"), Vector3.new(x + dx, y + 1.6, -22 + d * 5.7)
				seat.Name, seat.Anchored, seat.CanCollide, seat.Transparency, seat.Size = "SofaSpot", true, false, 1, Vector3.new(2, 0.4, 1.6)
				seat.CFrame = base * CFrame.lookAt(at, at - Vector3.new(0, 0, d))
				seat.Parent = r
			end
		end
	end
	model(r, base, "Deal_CeilingRing", -26, ceiling - 4.286, -28, SOUTH)
	for i = 1, 48 do -- a thin bronze ring in short pieces (a cylinder part shows corners)
		put(r, base, "RoundFloor", Vector3.new(1.36, 0.1, 0.28), CFrame.new(-26, y, -28) * CFrame.Angles(0, i * math.pi / 24, 0) * CFrame.new(0, 0, 10.1), BRONZE, M.Metal, DECOR)
	end
	for _, l in if n > 1 then r:GetDescendants() else {} do
		if l:IsA("Light") then
			l.Brightness *= UPPER
		end
	end
end

local function closeDoor(shell: Model, base: CFrame)
	box(shell, base, "ClosedDoor", -30.5, 0, -49.95, -21.5, 12, -49.65, DARK, M.Metal)
end

-- True if the switch is on and the models are there. Moves the old dealerships and their street signs out of the way.
function DealershipKit.Prepare(): boolean
	if not cfg.New then
		return false
	end
	local folder, city = workspace:FindFirstChild("Dealerships"), workspace:FindFirstChild("City")
	if not ServerStorage:FindFirstChild("DealKit") or not folder then
		warn("[DealershipKit] ServerStorage.DealKit or workspace.Dealerships missing: using the old dealerships")
		return false
	end
	local store = Instance.new("Folder")
	store.Name, store.Parent = "OldDealerships", ServerStorage
	for _, m in folder:GetChildren() do
		m.Parent = store
	end
	for _, from in { city and city:FindFirstChild("Signs"), city and city:FindFirstChild("Plots") } do
		for _, d in from:GetChildren() do
			if d.Name == "DealerSign" or d.Name == "SignPole" then
				d.Parent = store
			end
		end
	end
	return true
end

-- The dark, closed building of one plot. base: the plot's frame at ground level.
function DealershipKit.Shell(marker: BasePart, base: CFrame): Model
	local district = marker:GetAttribute("District")
	local style = cfg.Styles[district]
	if not style then
		warn("[DealershipKit] no style for district", district, "- using City")
		style = "City"
	end
	local room = base + Vector3.new(0, LIFT, 0)
	local s = Instance.new("Model")
	s.Name = tostring(marker:GetAttribute("PlotId"))
	s:SetAttribute("Style", style)
	local shine = { Reflectance = 0.03 }

	box(s, room, "Paving", -54.6, -1, -60, 2.6, -0.02, 31.6, Color3.fromRGB(150, 143, 132), M.Slate)
	box(s, room, "Floor", -52, -1, -50, 0, 0, 30, CREAM, M.SmoothPlastic, shine)
	box(s, room, "Ceiling", -51.6, ROOF - 1.1, -49.6, -0.4, ROOF - 1, 29.5, CEILING, M.SmoothPlastic, DECOR)
	box(s, room, "Roof", -52, ROOF - 1, -50, 0, ROOF, 30, CREAM, M.Marble)
	glass(s, room, 0, ROOF - 1, 12)
	walls(s, room, 0, ROOF - 1)
	outside(s, room, style, 1, 0)
	local roofPiece = outside(s, room, style, 3, ROOF)
	if roofPiece then
		roofPiece.Name = "RoofPiece"
	end
	closeDoor(s, room)

	local garage = model(s, base, "Deal_Garage", 34, 0, -34.5, SOUTH)
	for _, d in garage and garage:GetDescendants() or {} do
		if d:IsA("Light") then
			d.Brightness /= MODEL_LAMPS -- the garage keeps its full lamps
		elseif d.Name == "Glass" then
			d:SetAttribute("SeeThrough", true)
		end
	end
	box(s, base, "DriveJoint", 19.9, -0.04, -60, 48.1, 0.03, -50.2, Color3.fromRGB(46, 46, 48), M.Slate, DECOR)
	for i = 0, 3 do
		box(s, base, "DriveSlab", 19.9 + i * 7.1, -0.04, -60, 26.8 + i * 7.1, 0.06, -50.2, Color3.fromRGB(138, 137, 133), M.Concrete, DECOR)
	end
	DealershipKit.Shut(s, base)
	-- Both prompts hang on the terminal; "GARAGE · n CARS" is written on the header (UpgradeService)
	box(s, base, "GarageTerminal", 17.6, 2, -43.2, 18, 5.5, -40.8, DARK, M.Metal)
	box(s, base, "GarageHeader", 24, 11.7, -50.3, 40, 13.1, -50.1, Color3.fromRGB(45, 38, 32), M.SmoothPlastic, DECOR)
	box(s, base, "GarageZone", 19, 0, -50, 41, 11, -20, WHITE, M.SmoothPlastic, HIDDEN)
	put(s, base, "GarageSpawn", Vector3.new(2, 1, 2), CFrame.new(30, 0.2, -34), WHITE, M.SmoothPlastic, HIDDEN)
	put(s, base, "PlayerSpawn", Vector3.new(2, 1, 2), CFrame.lookAlong(Vector3.new(10, 3, -40), EAST), WHITE, M.SmoothPlastic, HIDDEN)
	setLamps(s, false)
	s.Parent = workspace.Dealerships
	return s
end

-- The garage's plain door, down on a free plot.
function DealershipKit.Shut(shell: Model, base: CFrame)
	box(shell, base, "GarageShutter", 19.8, 0, -49.9, 48.2, 11.3, -49.6, DARK, M.Metal)
end

-- The free middle of the ground floor until floor 2 is bought: Deal_Garden from the kit once it exists, else a round bed.
local function garden(r: Model, base: CFrame)
	local g = Instance.new("Model")
	g.Name = "Garden"
	if ServerStorage.DealKit:FindFirstChild("Deal_Garden") then
		model(g, base, "Deal_Garden", -26, 0, 5, SOUTH)
	else
		local at = CFrame.new(-26, 0, 5)
		for i = 1, 24 do -- stone rim, radius 5.5
			put(g, base, "BedRim", Vector3.new(1.52, 1.5, 1), at * CFrame.Angles(0, i * math.pi / 12, 0) * CFrame.new(0, 0.75, 5.5), STONE, M.Slate)
		end
		put(g, base, "BedSoil", Vector3.new(1.2, 10.6, 10.6), at * CFrame.new(0, 0.6, 0) * CFrame.Angles(0, 0, math.pi / 2), Color3.fromRGB(70, 52, 38), M.Ground, { Shape = Enum.PartType.Cylinder })
		local leaf, blossom = Color3.fromRGB(74, 104, 58), Color3.fromRGB(236, 176, 190)
		for i = 0, 12 do -- one bush in the middle, two rings around it; every other one in blossom
			local ring = if i == 0 then 0 elseif i <= 4 then 2.1 else 3.8
			local size = if i == 0 then 3.4 elseif i <= 4 then 2.4 else 1.8
			put(g, base, "Bush", Vector3.one * size, at * CFrame.Angles(0, i * math.pi / (if i <= 4 then 2 else 4), 0) * CFrame.new(0, 1.2 + size * 0.2, ring),
				if i % 2 == 0 then blossom else leaf, M.Grass, { Shape = Enum.PartType.Ball, CanCollide = false })
		end
	end
	g.Parent = r
end

-- Opens a claimed plot: doors, lamps, the owner's name on the roof and the ground floor interior.
function DealershipKit.Open(s: Model, plotBase: CFrame, owner: string)
	local base = plotBase + Vector3.new(0, LIFT, 0)
	for _, name in { "ClosedDoor", "GarageShutter", "Interior" } do
		local old = s:FindFirstChild(name)
		if old then
			old:Destroy()
		end
	end
	setLamps(s, true)
	local roof = s:FindFirstChild("RoofPiece")
	local board = roof and roof:FindFirstChild("Sign")
	if board then
		local gui, t, neon = Instance.new("SurfaceGui"), Instance.new("TextLabel"), s:GetAttribute("Style") == "Neon"
		gui.Name, gui.Face, gui.SizingMode, gui.PixelsPerStud, gui.LightInfluence = "OwnerName", Enum.NormalId.Front, Enum.SurfaceGuiSizingMode.PixelsPerStud, 30, 0
		t.Text = owner:upper():gsub(" ", "\194\160") -- no-break spaces keep the name on one line
		t.Size, t.Position = UDim2.fromScale(0.94, if neon then 0.66 else 0.8), UDim2.fromScale(0.03, if neon then 0.035 else 0.1) -- Neon: its struts reach below the panel
		t.BackgroundTransparency, t.TextScaled, t.TextColor3, t.Font = 1, true, Color3.fromRGB(255, 214, 158), Enum.Font.GothamBold
		t.Parent, gui.Parent = gui, board
	end

	local r = Instance.new("Model")
	r.Name = "Interior"
	storey(r, s, base, 1)
	model(r, base, "Deal_Reception", -26, 0, -28.85, SOUTH)
	model(r, base, "Deal_ArtWall", -26, 0, -19, SOUTH)
	local statue = model(r, base, "Deal_Statue", -26, 0, 22.8, EAST)
	if statue then
		statue:ScaleTo(statue:GetScale() * 1.6)
	end
	lamp(r, base, "SpotLight", -26, 13.5, 22.8, 18, CAR_LAMP)
	garden(r, base)
	box(r, base, "CarStop", -30.5, 0, -50, -21.5, 12, -49.6, WHITE, M.SmoothPlastic, { Transparency = 1, CanQuery = false, CastShadow = false })
		.CollisionGroup = "CarDoor" -- the entrance is wide enough for a car; stops only them (VehicleService)
	local gold = Color3.fromRGB(190, 140, 60)
	box(r, base, "Carpet", -29.5, 0, -60, -22.5, 0.06, -38, Color3.fromRGB(128, 16, 24), M.Fabric, DECOR)
	box(r, base, "CarpetEdge", -29.8, 0, -60, -29.5, 0.07, -38, gold, M.Metal, DECOR)
	box(r, base, "CarpetEdge", -22.5, 0, -60, -22.2, 0.07, -38, gold, M.Metal, DECOR)
	box(r, plotBase, "TerminalScreen", 17.5, 2.9, -42.9, 17.6, 5.2, -41.1, cfg.LampColor, M.Neon, DECOR)
	r.Parent = s
end

-- Puts the roof, its plain ceiling and the outside's roof piece at height h.
local function setRoof(s: Model, base: CFrame, h: number)
	(s:FindFirstChild("Roof") :: BasePart).CFrame = base * CFrame.new(-26, h - 0.5, -10);
	(s:FindFirstChild("Ceiling") :: BasePart).CFrame = base * CFrame.new(-26, h - 1.05, -10.05)
	local piece, at = s:FindFirstChild("RoofPiece") :: Model?, Vector3.new(-26, h, -10)
	if piece then
		piece:PivotTo(base * CFrame.lookAt(at, at + SOUTH))
	end
end

-- Moves every player inside the box (plot space) to a place outside it; whoever sits there stands up first.
local function clearOut(base: CFrame, lo: Vector3, hi: Vector3, to: CFrame)
	for _, other in Players:GetPlayers() do
		local character = other.Character
		local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
		local hum = character and character:FindFirstChildOfClass("Humanoid")
		local at = root and base:PointToObjectSpace(root.Position)
		if hum and at and at:Max(lo) == at and at:Min(hi) == at then
			local weld = hum.SeatPart and hum.SeatPart:FindFirstChild("SeatWeld")
			if weld then
				weld:Destroy()
				hum.Sit = false
			end
			-- Someone who sat: their client moves them out of the seat itself and overwrites a server move before that
			task.delay(if weld then 0.5 else 0, function()
				if character.Parent then
					character:PivotTo(base * to)
				end
			end)
		end
	end
end

-- A strip whose top runs from a to b (plot space), 4 wide, 1 thick; it carries whoever stands on it. Anchored: nothing moves.
local function tread(parent: Instance, base: CFrame, a: Vector3, b: Vector3, speed: number): BasePart
	local x = (b - a).Unit
	local side = x:Cross(Vector3.yAxis).Unit
	local up = side:Cross(x)
	local p = put(parent, base, "Tread", Vector3.new((b - a).Magnitude, 1, 4), CFrame.fromMatrix((a + b) / 2 - up * 0.5, x, up, side), DARK, M.Metal)
	p.AssemblyLinearVelocity = base:VectorToWorldSpace(x * speed)
	return p
end

-- Floor n (n >= 2) with the pair of escalators that leads to it. Its slab is open over them: x -33..-19, z 2..20.
local function upperFloor(s: Model, base: CFrame, n: number)
	local r = Instance.new("Model")
	r.Name = "Floor" .. n
	local y0, y, ceiling = top(n - 1), top(n), top(n + 1) - 1
	for _, f in { { -52, -50, 0, 2 }, { -52, 2, -33, 20 }, { -19, 2, 0, 20 }, { -52, 20, 0, 30 } } do
		box(r, base, "Slab", f[1], y - 1, f[2], f[3], y, f[4], CREAM, M.SmoothPlastic, { Reflectance = 0.03 })
	end
	for _, f in { { -51.6, -49.6, -0.4, 2 }, { -51.6, 2, -33, 20 }, { -19, 2, -0.4, 20 }, { -51.6, 20, -0.4, 29.5 } } do
		box(r, base, "SlabCeiling", f[1], y - 1.1, f[2], f[3], y - 1, f[4], CEILING, M.SmoothPlastic, DECOR)
	end
	for _, e in { { -33.4, 2, -33, 20 }, { -19, 2, -18.6, 20 }, { -33.4, 1.6, -18.6, 2 } } do
		pane(r, base, "Railing", e[1], y, e[2], e[3], y + 3.4, e[4])
		box(r, base, "RailingTop", e[1] - 0.05, y + 3.4, e[2], e[3] + 0.05, y + 3.6, e[4], BRONZE, M.Metal)
	end
	glass(r, base, y, ceiling, 0)
	walls(r, base, y, ceiling)
	storey(r, s, base, n) -- before the outside: it dims every lamp in r
	outside(r, base, s:GetAttribute("Style"), 2, y)
	setLamps(r, true)
	for x, up in { [-22.3] = 1, [-29.7] = -1 } do -- left lane up, right lane down
		local speed = Config.Escalator.Speed * up
		model(r, base, if n == 2 then "Deal_Escalator_V1" else "Deal_Escalator_V2", x, y0, -7, SOUTH)
		tread(r, base, Vector3.new(x, y0 + 0.02, -10), Vector3.new(x, y0 + 0.02, -7), speed)
		local ramp = tread(r, base, Vector3.new(x, y0 + 0.02, -7), Vector3.new(x, y + 0.02, 20), speed)
		ramp:SetAttribute("EscalatorSpeed", speed)
		ramp:SetAttribute("Steps", y - y0) -- the client draws this many moving steps (EscalatorController)
		ramp:AddTag("EscalatorTread")
		tread(r, base, Vector3.new(x, y + 0.02, 20), Vector3.new(x, y + 0.02, 23), speed)
	end
	return r
end

-- Builds the bought upper floors that are missing, up to floor want.
function DealershipKit.Floors(s: Model, plotBase: CFrame, want: number)
	local base = plotBase + Vector3.new(0, LIFT, 0)
	local all = s:FindFirstChild("UpperFloors")
	local have = if all then #all:GetChildren() + 1 else 1
	if want <= have then
		return
	end
	if not all then
		all = Instance.new("Model")
		all.Name, all.Parent = "UpperFloors", s
		local bed = s:FindFirstChild("Garden", true) -- the escalators take its place
		if bed then
			bed:Destroy()
		end
	end
	setRoof(s, base, top(want + 1))
	for n = have + 1, want do
		-- Nobody may stand where the new escalators come
		clearOut(base, Vector3.new(-33.5, top(n - 1) - 1, -11), Vector3.new(-18.5, top(n) - 1, 24), CFrame.new(-16, top(n - 1) + 3, 0))
		upperFloor(s, base, n).Parent = all
	end
end

-- The owner left: everyone in the room stands up and is put on the pavement, then the room is emptied and goes dark. The
-- garage door follows when nobody is in there (DealershipService).
function DealershipKit.Close(s: Model, plotBase: CFrame)
	local base = plotBase + Vector3.new(0, LIFT, 0)
	clearOut(base, Vector3.new(-53, -2, -51), Vector3.new(1, top(Config.Upgrades.MaxFloors + 1), 31), CFrame.new(-26, 3, -57))
	local floors = s:FindFirstChild("UpperFloors")
	if floors then
		floors:Destroy()
		setRoof(s, base, ROOF)
	end
	for _, d in s:GetChildren() do
		if d.Name:match("^Display") then -- spots and pads of all floors
			d:Destroy()
		end
	end
	local interior, roof = s:FindFirstChild("Interior"), s:FindFirstChild("RoofPiece")
	local name = roof and roof:FindFirstChild("OwnerName", true)
	if interior then
		interior:Destroy()
	end
	if name then
		name:Destroy()
	end
	setLamps(s, false)
	closeDoor(s, base)
end

return DealershipKit

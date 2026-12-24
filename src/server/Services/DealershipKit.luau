-- The new dealerships (DEALERSHIP_V2_PLAN.md), built when the server starts from the models in ServerStorage.DealKit
-- (ImportDealKit.luau). Used only by DealershipService, and only while Config.Dealership.New is on; the old dealerships
-- then wait in ServerStorage.OldDealerships, so nothing in the place itself changes.
-- Shell (always there): outside, roof, floor, walls, glass, garage, terminal and markers, dark and with closed doors.
-- Open (claimed): lamps, name on the roof, ground floor interior. Close (freed): back to the dark shell.
-- Plot space: x across (to the left as seen from the street), z from the street (-60) to the back (60). The room's floor
-- lies LIFT above the plot; the garage stands on the plot itself. Geometry as in the test room (BuildDealRoom.luau).
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local cfg = require(ReplicatedStorage.Shared.Config).Dealership

local DealershipKit = {}

local LIFT = 0.3
local ROOF = 19 -- top of the ground floor's roof
local M = Enum.Material
local NORTH, SOUTH, EAST, WEST = Vector3.new(0, 0, 1), Vector3.new(0, 0, -1), Vector3.new(1, 0, 0), Vector3.new(-1, 0, 0) -- back, street, +x, -x
local CREAM, STONE, BRONZE = Color3.fromRGB(218, 198, 166), Color3.fromRGB(198, 176, 144), Color3.fromRGB(92, 66, 38)
local DARK, OFF, WHITE = Color3.fromRGB(38, 36, 36), Color3.fromRGB(58, 54, 50), Color3.new(1, 1, 1)
local GLOW, SPOT = Color3.fromRGB(255, 170, 80), Color3.fromRGB(255, 196, 128)
local GLOWING = { Lamps = cfg.LampColor, Neon_A = cfg.LampColor, Neon_B = Color3.fromRGB(24, 224, 255) } -- Neon_A: City's light lines
local PINK = Color3.fromRGB(255, 45, 149) -- Neon_A of the Neon style
local CAR_LAMP, ROOM_LAMP, MODEL_LAMPS = 0.5, 0.2, 0.35 -- brightness; MODEL_LAMPS: share of the models' own lamps
local DECOR = { CanCollide = false, CanQuery = false, CastShadow = false }
local HIDDEN = { Transparency = 1, CanCollide = false, CanQuery = false, CastShadow = false }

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
		end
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
local function setLamps(shell: Model, on: boolean)
	local garage = shell:FindFirstChild("Deal_Garage")
	for _, m in shell:GetChildren() do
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
	box(s, room, "Ceiling", -51.6, ROOF - 1.1, -49.6, -0.4, ROOF - 1, 29.5, Color3.fromRGB(212, 192, 162), M.SmoothPlastic, DECOR)
	box(s, room, "Roof", -52, ROOF - 1, -50, 0, ROOF, 30, CREAM, M.Marble)
	for _, g in { { -52, 0, -50, -30.5, -49.6 }, { -21.5, 0, -50, 0, -49.6 }, { -30.5, 12, -50, -21.5, -49.6 },
		{ -52, 0, -49.6, -51.6, -12 }, { -0.4, 0, -49.6, 0, -12 } } do
		box(s, room, "Glass", g[1], g[2], g[3], g[4], ROOF - 1, g[5], DARK, M.Glass, { CastShadow = false, Reflectance = 0.05 })
			:SetAttribute("SeeThrough", true) -- showroom labels show through it (LabelSightController)
	end
	box(s, room, "Wall", -52, 0, -12, -51, ROOF - 1, 30, STONE, M.SmoothPlastic)
	box(s, room, "Wall", -1, 0, -12, 0, ROOF - 1, 30, STONE, M.SmoothPlastic)
	box(s, room, "Wall", -51, 0, 29, -1, ROOF - 1, 30, STONE, M.SmoothPlastic)
	for piece, h in { V1 = 0, V3 = ROOF } do
		local m = model(s, room, ("Deal_Ext_%s_%s"):format(style, piece), -26, h, -10, SOUTH)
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
		if m and piece == "V3" then
			m.Name = "RoofPiece"
		end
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
	box(s, base, "GarageHeader", 24, 11.7, -50.3, 40, 13.1, -50.1, Color3.fromRGB(190, 140, 60), M.SmoothPlastic, DECOR)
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
	for i = 0, 3 do
		model(r, base, "Deal_LightPanel_V1", -7.575 - i * 12.283, 0, 28.78, SOUTH)
	end
	for i = 0, 2 do
		model(r, base, "Deal_LightPanel_V1", -1.22, 0, -4.61 + i * 13.1, WEST)
		model(r, base, "Deal_LightPanel_V1", -50.78, 0, -4.61 + i * 13.1, EAST)
	end
	box(r, base, "FootGlow", -50.3, 0, 28.2, -1.7, 0.12, 28.35, GLOW, M.Neon, DECOR)
	box(r, base, "FootGlow", -1.8, 0, -12, -1.65, 0.12, 28.2, GLOW, M.Neon, DECOR)
	box(r, base, "FootGlow", -50.35, 0, -12, -50.2, 0.12, 28.2, GLOW, M.Neon, DECOR)
	for _, c in { { -11, -42, NORTH }, { -41, -42, NORTH }, { -7.4, 18, WEST }, { -44.6, 18, EAST } } do
		model(r, base, "Deal_Platform_V1", c[1], 0, c[2], c[3])
		lamp(r, base, "SpotLight", c[1], ROOF - 1.3, c[2], 24, CAR_LAMP)
	end
	for _, z in { -32, -8, 22 } do
		lamp(r, base, "PointLight", -26, ROOF - 4, z, 34, ROOM_LAMP)
	end
	for x, cognac in { [-6.5] = false, [-45.5] = true } do -- lounges: teal on the left as you walk in, cognac on the right
		local m = model(r, base, "Deal_Lounge", x, 0, -22, SOUTH)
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
			put(r, base, "SofaSeat", Vector3.new(8.2, 1.5, 2.4), CFrame.new(x, 0.75, -22 + d * 5.8), CREAM, M.SmoothPlastic, hidden)
			put(r, base, "SofaBack", Vector3.new(8.2, 2.7, 0.7), CFrame.new(x, 1.35, -22 + d * 7.35), CREAM, M.SmoothPlastic, hidden)
			for _, dx in { -1.7, 1.7 } do
				local seat, at = Instance.new("Seat"), Vector3.new(x + dx, 1.6, -22 + d * 5.7)
				seat.Name, seat.Anchored, seat.CanCollide, seat.Transparency, seat.Size = "SofaSpot", true, false, 1, Vector3.new(2, 0.4, 1.6)
				seat.CFrame = base * CFrame.lookAt(at, at - Vector3.new(0, 0, d))
				seat.Parent = r
			end
		end
	end
	model(r, base, "Deal_CeilingRing", -26, ROOF - 5.286, -28, SOUTH)
	for i = 1, 48 do -- a thin bronze ring in short pieces (a cylinder part shows corners)
		put(r, base, "RoundFloor", Vector3.new(1.36, 0.1, 0.28), CFrame.new(-26, 0, -28) * CFrame.Angles(0, i * math.pi / 24, 0) * CFrame.new(0, 0, 10.1), BRONZE, M.Metal, DECOR)
	end
	model(r, base, "Deal_Reception", -26, 0, -28.85, SOUTH)
	model(r, base, "Deal_ArtWall", -26, 0, -19, SOUTH)
	local statue = model(r, base, "Deal_Statue", -26, 0, 22.8, EAST)
	if statue then
		statue:ScaleTo(statue:GetScale() * 1.6)
	end
	lamp(r, base, "SpotLight", -26, 13.5, 22.8, 18, CAR_LAMP)
	local gold = Color3.fromRGB(190, 140, 60)
	box(r, base, "Carpet", -29.5, 0, -60, -22.5, 0.06, -38, Color3.fromRGB(128, 16, 24), M.Fabric, DECOR)
	box(r, base, "CarpetEdge", -29.8, 0, -60, -29.5, 0.07, -38, gold, M.Metal, DECOR)
	box(r, base, "CarpetEdge", -22.5, 0, -60, -22.2, 0.07, -38, gold, M.Metal, DECOR)
	box(r, plotBase, "TerminalScreen", 17.5, 2.9, -42.9, 17.6, 5.2, -41.1, cfg.LampColor, M.Neon, DECOR)
	r.Parent = s
end

-- The owner left: everyone in the room stands up and is put on the pavement, then the room is emptied and goes dark. The
-- garage door follows when nobody is in there (DealershipService).
function DealershipKit.Close(s: Model, plotBase: CFrame)
	local base = plotBase + Vector3.new(0, LIFT, 0)
	for _, other in Players:GetPlayers() do
		local character = other.Character
		local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
		local hum = character and character:FindFirstChildOfClass("Humanoid")
		local at = root and base:PointToObjectSpace(root.Position)
		if hum and at and at.X > -53 and at.X < 1 and at.Z > -51 and at.Z < 31 and at.Y > -2 and at.Y < ROOF then
			local weld = hum.SeatPart and hum.SeatPart:FindFirstChild("SeatWeld")
			if weld then
				weld:Destroy()
				hum.Sit = false
			end
			-- Someone who sat: their client moves them out of the seat itself and overwrites a server move before that
			task.delay(if weld then 0.5 else 0, function()
				if character.Parent then
					character:PivotTo(base * CFrame.new(-26, 3, -57))
				end
			end)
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

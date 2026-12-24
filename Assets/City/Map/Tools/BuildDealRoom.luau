--!nocheck
-- Test room of the new dealership interior: two floors on plot 28, so the owner can walk through it. Run in EDIT mode in CarGame_MapV2.
-- Copies the models from ServerStorage.DealKit (ImportDealKit.luau; names as in Assets/Props/DEALERSHIP_INTERIOR.md on branch props).
-- The plot leaves the game while the room stands: its old dealership waits in ServerStorage.DealRoomPlot and its marker loses the tag
-- "DealershipPlot". RESTORE = true takes the room away and puts both back. A rerun replaces only the room.
local PLOT, RESTORE = 28, false
local STYLE = "Neon" -- the outside: Deal_Ext_<STYLE>_V1 to _V3 from the kit; "" builds the bare glass room
assert(game.PlaceId == 101347881120570, "BuildDealRoom: wrong place, only CarGame_MapV2 (101347881120570)")
local CS, store = game:GetService("CollectionService"), game:GetService("ServerStorage")
local function isPlot(name: any): boolean
	return tonumber(tostring(name):match("%d+")) == PLOT
end
local parked = store:FindFirstChild("DealRoomPlot")
if not parked then
	parked = Instance.new("Folder")
	parked.Name, parked.Parent = "DealRoomPlot", store
end
local marker, markerRef = nil, parked:FindFirstChild("Marker")
for _, m in CS:GetTagged("DealershipPlot") do
	if isPlot(m:GetAttribute("PlotId")) then
		marker = m
	end
end
marker = marker or (markerRef and markerRef.Value)
assert(marker, "BuildDealRoom: no marker for plot " .. PLOT)
if workspace:FindFirstChild("DealRoom") then
	workspace.DealRoom:Destroy()
end
-- The plot's old street sign and its poles would stand in front of the building, and the name is on the roof now: they wait with the old dealership
local signs = parked:FindFirstChild("StreetSign")
if not signs then
	signs = Instance.new("Folder")
	signs.Name, signs.Parent = "StreetSign", parked
end
for name, folder in { DealerSign = "Signs", SignPole = "Plots" } do
	for _, d in workspace.City[folder]:GetChildren() do
		if d.Name == name then
			local at = marker.CFrame:PointToObjectSpace(d.Position)
			if math.abs(at.X) < 24 and math.abs(at.Z + 56) < 5 then
				d.Parent = signs
			end
		end
	end
end
if RESTORE then
	for _, d in signs:GetChildren() do
		if d:GetAttribute("OldColor") then -- darkened by D1b
			d.Color = d:GetAttribute("OldColor")
			d.Material = Enum.Material.Neon
			d:SetAttribute("OldColor", nil)
			CS:AddTag(d, "NeonSign")
		end
		d.Parent = if d.Name == "SignPole" then workspace.City.Plots else workspace.City.Signs
	end
	CS:AddTag(marker, "DealershipPlot")
	for _, old in parked:GetChildren() do
		if old:IsA("Model") then
			old.Parent = workspace.Dealerships
		end
	end
	parked:Destroy()
	return "BuildDealRoom: room removed, plot " .. PLOT .. " is back in the game"
end
local kit = assert(store:FindFirstChild("DealKit"), "BuildDealRoom: no DealKit")
if not markerRef then
	markerRef = Instance.new("ObjectValue")
	markerRef.Name, markerRef.Value, markerRef.Parent = "Marker", marker, parked
end
CS:RemoveTag(marker, "DealershipPlot")
for _, old in workspace.Dealerships:GetChildren() do
	if isPlot(old.Name) then
		old.Parent = parked
	end
end

local root = Instance.new("Model")
root.Name = "DealRoom"
root.Parent = workspace
-- Plot space as in BuildDealerships: x across, z from the street (-60) to the back (60), y 0 = the finished ground floor, 0.3 above the plot
local base = CFrame.new(marker.Position.X, marker.Position.Y - 0.75 + 0.3, marker.Position.Z) * marker.CFrame.Rotation
local CREAM, STONE, BRONZE, DARK = Color3.fromRGB(218, 198, 166), Color3.fromRGB(198, 176, 144), Color3.fromRGB(92, 66, 38), Color3.fromRGB(38, 36, 36)
local CEILING = Color3.fromRGB(212, 192, 162)
local GLOW, SPOT = Color3.fromRGB(255, 170, 80), Color3.fromRGB(255, 196, 128)
-- Values that suit the game's bright night (ExposureCompensation 1): lamps over the cars, lamps for the whole room, share of the models' own lamps
local CAR_LAMP, ROOM_LAMP, MODEL_LAMPS, SHINE = 0.5, 0.2, 0.35, 0.03
local made, missing = { parts = 0, models = 0, lights = 0, cars = 0 }, {}
local M = Enum.Material
local function put(name: string, size: Vector3, cf: CFrame, color: Color3, mat: Enum.Material, more: { [string]: any }?)
	local p = Instance.new("Part")
	p.Name, p.Anchored, p.CanTouch, p.Size, p.CFrame, p.Color, p.Material = name, true, false, size, base * cf, color, mat
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	for k, v in more or {} do
		p[k] = v
	end
	p.Parent = root
	made.parts += 1
	return p
end
local function box(name, x0, y0, z0, x1, y1, z1, color, mat, more)
	return put(name, Vector3.new(x1 - x0, y1 - y0, z1 - z0), CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), color, mat, more)
end
local DECOR = { CanCollide = false, CanQuery = false, CastShadow = false }
local PANE = { Transparency = 0.8, CastShadow = false, Reflectance = 0.05 }
local function lamp(class: string, x, y, z, range, brightness)
	local p = box("Lamp", x - 0.1, y - 0.1, z - 0.1, x + 0.1, y + 0.1, z + 0.1, SPOT, M.SmoothPlastic, DECOR)
	p.Transparency = 1
	local l = Instance.new(class)
	l.Color, l.Range, l.Brightness, l.Shadows = SPOT, range, brightness, false
	if class == "SpotLight" then
		l.Face, l.Angle = Enum.NormalId.Bottom, 75
	end
	l.Parent = p
	made.lights += 1
end
local NORTH, SOUTH, EAST, WEST = Vector3.new(0, 0, 1), Vector3.new(0, 0, -1), Vector3.new(1, 0, 0), Vector3.new(-1, 0, 0) -- back, street, +x, -x
local function model(name: string, x, y, z, look: Vector3, share: number?) -- share of the model's own lamp brightness
	local src = kit:FindFirstChild(name)
	if not src then
		missing[name] = (missing[name] or 0) + 1
		return nil
	end
	local m, at = src:Clone(), Vector3.new(x, y, z)
	m:PivotTo(base * CFrame.lookAt(at, at + look))
	for _, l in m:GetDescendants() do
		if l:IsA("Light") then
			l.Brightness *= share or MODEL_LAMPS
		end
	end
	m.Parent = root
	made.models += 1
	return m
end
-- A strip whose top runs from a to b (plot space), w wide and 1 thick; speed carries whoever stands on it
local function strip(a: Vector3, b: Vector3, w: number, speed: number)
	local x = (b - a).Unit
	local side = x:Cross(Vector3.yAxis).Unit
	local up = side:Cross(x)
	local p = put("Tread", Vector3.new((b - a).Magnitude, 1, w), CFrame.fromMatrix((a + b) / 2 - up * 0.5, x, up, side), DARK, M.Metal)
	p.AssemblyLinearVelocity = base:VectorToWorldSpace(x * speed)
end

local TOP = { 0, 19, 33 } -- floors 1 and 2, and the roof
local cars = {}
local garage = game:GetService("ReplicatedStorage"):FindFirstChild("CarModels")
for _, c in garage and garage:GetChildren() or {} do
	table.insert(cars, c)
end
table.sort(cars, function(a, b)
	return a.Name < b.Name
end)
local function display(x, y, z, look: Vector3) -- a car for show only: no scripts, no tags, nothing to steal
	local src = cars[made.cars % math.max(#cars, 1) + 1]
	if not src then
		return
	end
	local c = src:Clone()
	c.Name = "ShowCar"
	for _, d in c:GetDescendants() do
		if d:IsA("BaseScript") or d:IsA("Sound") then
			d:Destroy()
		elseif d:IsA("BasePart") then
			d.Anchored = true
			if d:IsA("Seat") or d:IsA("VehicleSeat") then
				d.Disabled = true
			end
			for _, t in CS:GetTags(d) do
				CS:RemoveTag(d, t)
			end
		end
	end
	for _, t in CS:GetTags(c) do
		CS:RemoveTag(c, t)
	end
	local at = Vector3.new(x, y, z)
	c:PivotTo(base * CFrame.lookAt(at, at + look))
	local cf, size = c:GetBoundingBox()
	c:PivotTo(c:GetPivot() + (base * at).Y * Vector3.yAxis - (cf.Y - size.Y / 2) * Vector3.yAxis) -- wheels on the platform
	c.Parent = root
	made.cars += 1
end

for n = 1, 2 do
	local y, roof = TOP[n], TOP[n + 1] - 1 -- floor top, ceiling
	-- Floor. Upstairs it is open over the escalators: x -33..-19, z 2..20
	if n == 1 then
		box("Floor", -52, y - 1, -50, 0, y, 30, CREAM, M.SmoothPlastic, { Reflectance = SHINE })
	else
		for _, f in { { -52, -50, 0, 2 }, { -52, 2, -33, 20 }, { -19, 2, 0, 20 }, { -52, 20, 0, 30 } } do
			box("Floor", f[1], y - 1, f[2], f[3], y, f[4], CREAM, M.SmoothPlastic, { Reflectance = SHINE })
		end
		for _, r in { { -33.4, 2, -33, 20 }, { -19, 2, -18.6, 20 }, { -33.4, 1.6, -18.6, 2 } } do -- glass railing with a bronze edge
			box("Railing", r[1], y, r[2], r[3], y + 3.4, r[4], Color3.new(1, 1, 1), M.Glass, PANE)
			box("RailingTop", r[1] - 0.05, y + 3.4, r[2], r[3] + 0.05, y + 3.6, r[4], BRONZE, M.Metal)
		end
	end
	-- Plain ceiling under the slab above, inside the glass and walls; downstairs with the same opening, the roof has none
	for _, f in if n == 1 then { { -51.6, -49.6, -0.4, 2 }, { -51.6, 2, -33, 20 }, { -19, 2, -0.4, 20 }, { -51.6, 20, -0.4, 29.5 } } else { { -51.6, -49.6, -0.4, 29.5 } } do
		box("Ceiling", f[1], roof - 0.1, f[2], f[3], roof, f[4], CEILING, M.SmoothPlastic, DECOR)
	end
	-- Glass: the front and the front half of the sides. The entrance is 9 wide and 12 high
	local door = if n == 1 then 12 else 0
	box("Glass", -52, y, -50, -30.5, roof, -49.6, Color3.new(1, 1, 1), M.Glass, PANE)
	box("Glass", -21.5, y, -50, 0, roof, -49.6, Color3.new(1, 1, 1), M.Glass, PANE)
	box("Glass", -30.5, y + door, -50, -21.5, roof, -49.6, Color3.new(1, 1, 1), M.Glass, PANE)
	box("Glass", -52, y, -49.6, -51.6, roof, -12, Color3.new(1, 1, 1), M.Glass, PANE)
	box("Glass", -0.4, y, -49.6, 0, roof, -12, Color3.new(1, 1, 1), M.Glass, PANE)
	for _, x in if STYLE ~= "" then {} else { -52.1, -41.4, -30.7, -21.7, -11, -0.3 } do -- slim bronze frames
		box("Frame", x, y, -50.15, x + 0.4, roof, -49.5, BRONZE, M.Metal)
	end
	for _, z in if STYLE ~= "" then {} else { -37.5, -25 } do
		box("Frame", -52.1, y, z, -51.5, roof, z + 0.4, BRONZE, M.Metal)
		box("Frame", -0.5, y, z, 0.1, roof, z + 0.4, BRONZE, M.Metal)
	end
	if n == 1 and STYLE == "" then
		box("DoorHead", -30.7, 12, -50.2, -21.3, 12.6, -49.4, BRONZE, M.Metal)
	end
	-- Stone walls round the back half, glowing panels on them, a hidden warm line at their foot
	box("Wall", -52, y, -12, -51, roof, 30, STONE, M.SmoothPlastic)
	box("Wall", -1, y, -12, 0, roof, 30, STONE, M.SmoothPlastic)
	box("Wall", -51, y, 29, -1, roof, 30, STONE, M.SmoothPlastic)
	local panel = "Deal_LightPanel_V" .. n
	for i = 0, 3 do
		model(panel, -7.575 - i * 12.283, y, 28.78, SOUTH)
	end
	for i = 0, 2 do
		model(panel, -1.22, y, -4.61 + i * 13.1, WEST)
		model(panel, -50.78, y, -4.61 + i * 13.1, EAST)
	end
	box("FootGlow", -50.3, y, 28.2, -1.7, y + 0.12, 28.35, GLOW, M.Neon, DECOR)
	box("FootGlow", -1.8, y, -12, -1.65, y + 0.12, 28.2, GLOW, M.Neon, DECOR)
	box("FootGlow", -50.35, y, -12, -50.2, y + 0.12, 28.2, GLOW, M.Neon, DECOR)

	-- Four platforms with a show car and a spotlight each. The ropes point into the room, the open side to the glass or wall
	for _, c in { { -11, -42, NORTH, WEST }, { -41, -42, NORTH, EAST }, { -7.4, 18, WEST, SOUTH }, { -44.6, 18, EAST, SOUTH } } do
		model("Deal_Platform_V1", c[1], y, c[2], c[3])
		display(c[1], y + 1, c[2], c[4])
		lamp("SpotLight", c[1], roof - 0.3, c[2], 24, CAR_LAMP)
	end
	for _, z in { -32, -8, 22 } do -- soft light for the whole room
		lamp("PointLight", -26, roof - 3, z, 34, ROOM_LAMP)
	end
	-- Lounges: teal on the left as you walk in, cognac on the right. Upstairs only the left one
	for _, l in if n == 1 then { { -6.5, false }, { -45.5, true } } else { { -6.5, false } } do
		local m = model("Deal_Lounge", l[1], y, -22, SOUTH)
		for _, s in { "Sofa_A", "Sofa_B" } do
			local sofa = m and m:FindFirstChild(s)
			if sofa then
				sofa.CanCollide = false -- its simple hull fills the seat; the boxes below take over
				local look = sofa:FindFirstChildOfClass("SurfaceAppearance")
				if look and l[2] then
					look.Color = Color3.fromRGB(92, 64, 42)
				end
			end
		end
		for _, d in { -1, 1 } do
			local hidden = { Transparency = 1, CastShadow = false }
			box("SofaSeat", l[1] - 4.1, y, -22 + math.min(d * 4.6, d * 7), l[1] + 4.1, y + 1.5, -22 + math.max(d * 4.6, d * 7), CREAM, M.SmoothPlastic, hidden)
			box("SofaBack", l[1] - 4.1, y, -22 + math.min(d * 7, d * 7.7), l[1] + 4.1, y + 2.7, -22 + math.max(d * 7, d * 7.7), CREAM, M.SmoothPlastic, hidden)
			for _, dx in { -1.7, 1.7 } do
				local seat = Instance.new("Seat")
				local at = Vector3.new(l[1] + dx, y + 1.6, -22 + d * 5.7)
				seat.Name, seat.Anchored, seat.CanCollide, seat.Transparency, seat.Size = "SofaSpot", true, false, 1, Vector3.new(2, 0.4, 1.6)
				seat.CFrame = base * CFrame.lookAt(at, at - Vector3.new(0, 0, d))
				seat.Parent = root
				made.parts += 1
			end
		end
	end
	model("Deal_CeilingRing", -26, roof - 4.286, -28, SOUTH)
	-- Round floor design: a thin bronze ring of 48 short pieces (a cylinder part shows corners)
	for i = 1, 48 do
		put("RoundFloor", Vector3.new(1.36, 0.1, 0.28), CFrame.new(-26, y, -28) * CFrame.Angles(0, i * math.pi / 24, 0) * CFrame.new(0, 0, 10.1), BRONZE, M.Metal, DECOR)
	end
end

-- Ground floor only
model("Deal_Reception", -26, 0, -28.85, SOUTH)
model("Deal_ArtWall", -26, 0, -19, SOUTH)
local st = model("Deal_Statue", -26, 0, 22.8, EAST) -- between the two back cars, side-on to the street, under the high end of the escalators
if st then
	st:ScaleTo(st:GetScale() * 1.6)
end
lamp("SpotLight", -26, 13.5, 22.8, 18, CAR_LAMP)
local RED, GOLD = Color3.fromRGB(128, 16, 24), Color3.fromRGB(190, 140, 60)
for _, c in { { -60, -50, if STYLE ~= "" then 0 else -0.3 }, { -50, -38, 0 } } do
	box("Carpet", -29.5, c[3], c[1], -22.5, c[3] + 0.06, c[2], RED, M.Fabric, DECOR)
	box("CarpetEdge", -29.8, c[3], c[1], -29.5, c[3] + 0.07, c[2], GOLD, M.Metal, DECOR)
	box("CarpetEdge", -22.5, c[3], c[1], -22.2, c[3] + 0.07, c[2], GOLD, M.Metal, DECOR)
end

-- Escalators from floor 1 to floor 2: left lane (+x) up, right lane down. The dark steps are for the look, the treads carry the players
for _, e in { { -22.3, 1 }, { -29.7, -1 } } do
	local x, s = e[1], 6 * e[2]
	model("Deal_Escalator_V1", x, 0, -7, SOUTH)
	strip(Vector3.new(x, 0.02, -10), Vector3.new(x, 0.02, -7), 4, s)
	strip(Vector3.new(x, 0.02, -7), Vector3.new(x, 19.02, 20), 4, s)
	strip(Vector3.new(x, 19.02, 20), Vector3.new(x, 19.02, 23), 4, s)
	for i = 0, 18 do
		box("Step", x - 1.95, i, -7 + i * 27 / 19, x + 1.95, i + 1, -7 + (i + 1) * 27 / 19, DARK, M.DiamondPlate, DECOR)
	end
end

-- The outside: ground floor, one upper floor and the roof, stacked. Their pivot is the middle of the room. The wooden decks ("Cover") are left out,
-- the room has its own floors. Paving under the posts, level with the room's floor
if STYLE ~= "" then
	box("Paving", -54.6, -1, -60, 2.6, -0.02, 31.6, Color3.fromRGB(150, 143, 132), M.Slate)
	for i, h in { 0, 19, 33 } do
		local m = model("Deal_Ext_" .. STYLE .. "_V" .. i, -26, h, -10, SOUTH)
		local cover, lamps, board = m and m:FindFirstChild("Cover"), m and m:FindFirstChild("Lamps"), m and m:FindFirstChild("Sign")
		if cover then
			cover:Destroy()
		end
		if lamps then -- on at night, dim by day
			lamps.Color = Color3.fromRGB(200, 120, 70)
			lamps:SetAttribute("NeonColor", lamps.Color)
			CS:AddTag(lamps, "StreetLight")
		end
		for name, color in { Neon_A = Color3.fromRGB(255, 45, 149), Neon_B = Color3.fromRGB(24, 224, 255) } do
			local line = m and m:FindFirstChild(name)
			if line then
				line.Color = color
				line:SetAttribute("NeonColor", color)
				CS:AddTag(line, "NeonSign")
			end
		end
		for _, name in { "Trim", "Sign", "Lamps", "Neon_A", "Neon_B" } do -- their boxes cover the doorway for rays
			local p = m and m:FindFirstChild(name)
			if p then
				p.CanQuery = false
			end
		end
		if board and i == 3 then -- later the player's name
			local gui = Instance.new("SurfaceGui")
			gui.Face, gui.SizingMode, gui.PixelsPerStud, gui.LightInfluence = Enum.NormalId.Front, Enum.SurfaceGuiSizingMode.PixelsPerStud, 30, 0
			local t = Instance.new("TextLabel")
			t.Size, t.BackgroundTransparency, t.Text, t.TextScaled = UDim2.fromScale(1, 1), 1, "YOUR DEALERSHIP", true
			t.TextColor3, t.Font = Color3.fromRGB(255, 214, 158), Enum.Font.GothamBold
			if STYLE == "Neon" then -- this Sign part also holds the struts behind the panel, so its box is higher than the panel
				t.Size, t.Position = UDim2.fromScale(0.94, 0.66), UDim2.fromScale(0.03, 0.035)
			end
			t.Parent, gui.Parent = gui, board
		end
	end
end

-- The garage beside it, walls x 18 to 50 and z -50 to -19, its floor on the plot itself (0.3 under the room's). Plot x runs to the left as seen from
-- the street, so the model needs no turning: its glass room lands on the left (x 42 to 48), its workbench on the right (x 20 to 23)
model("Deal_Garage", 34, -0.3, -34.5, SOUTH, 1)
box("DriveJoint", 19.9, -0.34, -60, 48.1, -0.27, -50.2, Color3.fromRGB(46, 46, 48), M.Slate, DECOR)
for i = 0, 3 do
	box("DriveSlab", 19.9 + i * 7.1, -0.34, -60, 26.8 + i * 7.1, -0.24, -50.2, Color3.fromRGB(138, 137, 133), M.Concrete, DECOR)
end
-- Where the terminal goes: outside on the wall towards the driveway, 8 in front of the player's spawn point. Inside it would stand in the workbench.
-- Only for the look here; the game code moves the real one later
box("GarageTerminal", 17.6, 1.7, -43.2, 18, 5.2, -40.8, DARK, M.Metal)
box("TerminalScreen", 17.5, 2.6, -42.9, 17.6, 4.9, -41.1, Color3.fromRGB(200, 120, 70), M.Neon, DECOR)

-- Roof, and a light column over the room so that it is easy to find. For the test only
box("Roof", -52, 32, -50, 0, 33, 30, CREAM, M.Marble)
box("FindMe", -26.5, if STYLE ~= "" then 60 else 33, -10.5, -25.5, 400, -9.5, Color3.fromRGB(190, 130, 40), M.Neon, DECOR)

local gone = {}
for n, c in missing do
	table.insert(gone, n .. " x" .. c)
end
return ("BuildDealRoom: %d models, %d show cars, %d parts, %d lamps, missing: %s"):format(made.models, made.cars, made.parts, made.lights, if #gone > 0 then table.concat(gone, ", ") else "nothing")

--!nocheck
-- Builds one greybox car template per CarCatalog car into ReplicatedStorage.CarModels (Phase 1).
-- Run in Studio EDIT mode after A-Chassis 1.7.2 is in ServerStorage.ChassisSource (asset 13999609938).
-- Per-car numbers are NOT baked in: VehicleService sets Tune* attributes from CarCatalog stats (shared/CarStats)
-- on spawn and the patched A-Chassis Tune reads them. Returns a text report.
-- Mesh-bodied cars (STYLE.mesh): the body is the MeshParts of ServerStorage.CarMeshes[mesh] (laid out in DriveSeat
-- space, front -Z, as imported and normalised in Studio, see Assets/PIPELINE.md). Floor/Shell stay as invisible
-- collision; the lamp meshes become HeadlightL/R and TaillightL/R; Tyre/Rim/BrakeDisc/Caliper go in each wheel's Parts.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local CollectionService = game:GetService("CollectionService")

local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog:Clone()) -- a clone: Studio caches a required module
-- Attribute "Only" = "KazeRS,Kurokami": rebuild only those, keep the rest. None = rebuild every car (the CarModels
-- folder is replaced):
--   local t = game.ServerStorage.Tools.BuildCars:Clone(); t:SetAttribute("Only", "KazeRS"); return require(t)
local ONLY: { [string]: boolean }? = nil
if script:GetAttribute("Only") then
	ONLY = {}
	for id in script:GetAttribute("Only"):gmatch("[%w_]+") do
		ONLY[id] = true
	end
end
local chassis = ServerStorage.ChassisSource["A-Chassis 1.7.2"]

-- Looks only. Length is body length (wheelbase is fixed at 10), Height is the cabin height.
local STYLE = {} -- every car is a mesh car now; the box cars' code below is unused
-- Mesh cars (tools/CarSpecs.luau, imported by tools/ImportCar.luau). The driver sits on the modelled left-hand seat,
-- behind the wheel (VehicleService applies SeatOffset to the SeatWeld), in the low pose of DriverPoseController, and
-- lower in a low car, so head and hat stay under the roof.
local HEAD_TOP = 2.9 -- [TUNE] head top above the DriveSeat in that pose, SeatOffset Y = 0 (measured 2.91; 3.05 in Roblox's own pose)
local SEAT_Z = -0.1 -- [TUNE] back against the modelled seat, which is in the same place in every car (measured); -1 was in the steering wheel
local SEAT_X = { Kitsune = -0.97, Fujin = -1.1, Shiden = -0.97, RengokuV12 = -1.1, Puroton = -0.97 } -- roofs that narrow a lot: further inward, or the head or hat comes through the side (Puroton: the arm through the door)
local HAT = 0.4 -- [TUNE] room kept for hats
local MAX_DOWN = 0.5 -- [TUNE] deepest seat: feet stay above the car's underside
for id, spec in require(ServerStorage.Tools.CarSpecs:Clone()) do
	STYLE[id] = { color = spec.paint, length = spec.length, mesh = id,
		hideHats = (not spec.open and spec.head - 0.1 - HAT - HEAD_TOP < -MAX_DOWN - 0.15) or nil, -- even the deepest seat leaves no room for a hat (Shiden, Rengoku V12)
		seatOffset = Vector3.new(SEAT_X[id] or -1.32, math.clamp(spec.head - 0.1 - HAT - HEAD_TOP, -MAX_DOWN, 0), SEAT_Z) }
end
local GLOW = Color3.fromRGB(230, 230, 230) -- the same on every car; CarLook hides it until the owner buys a glow

local TUNE_PATCH = [==[
-- [car game] per-car values from CarCatalog stats, set as attributes by VehicleService before the car is parented.
do
	local car = script.Parent
	for _, key in { "SpeedLimit", "Weight", "SteerOuter", "SteerInner", "BrakeForce" } do
		local v = car:GetAttribute("Tune" .. key)
		if v then Tune[key] = v end
	end
	local t = car:GetAttribute("TuneTorqueScale")
	if t then
		Tune.PeakTorque *= t
		Tune.IdleTorque *= t
		Tune.RedlineTorque *= t
		Tune.T_Efficiency *= t -- turbo torque per PSI (2 turbos add up to 200 lb-ft unscaled otherwise)
	end
end

return Tune]==]

-- Plain-text replace of exactly one occurrence (asserts it's there once).
local function swap(src: string, old: string, new: string): string
	local i, j = src:find(old, 1, true)
	assert(i and not src:find(old, j + 1, true), "patch not found once: " .. old)
	return src:sub(1, i - 1) .. new .. src:sub(j + 1)
end

-- Removes the text from the line starting with `from` up to (not including) `to`.
local function cut(src: string, from: string, to: string): string
	local i = src:find(from, 1, true)
	local j = i and src:find(to, i, true)
	assert(i and j, "cut not found: " .. from)
	return src:sub(1, i - 1) .. src:sub(j)
end

-- Simple controls (owner, Phase 7, for younger players): W/Up throttle, S/Down brake and reverse, A/D steer, Shift
-- drift (DriftController); gamepad: triggers, left stick, B drift; phone: the chassis's tap buttons. Everything else
-- A-Chassis binds is removed: its key is deleted from Tune.Controls (a missing key never matches an input). Several
-- clashed with our keys: E prompts (shift up), M map (gearbox mode), gamepad X prompts (shift down).
local UNBIND = { "ToggleTCS", "ToggleABS", "ToggleCS", "ToggleTransMode", "ToggleMouseDrive", "ShiftUp", "ShiftDown",
	"Clutch", "PBrake", "MouseThrottle", "MouseBrake", "MouseClutch", "MouseShiftUp", "MouseShiftDown", "MousePBrake",
	"ContlrShiftUp", "ContlrShiftDown", "ContlrClutch", "ContlrPBrake", "ContlrToggleTMode", "ContlrToggleTCS",
	"ContlrToggleABS", "ContlrToggleCS" }

local function patchTune(tune: ModuleScript)
	local src = tune.Source
	local n3
	for _, name in UNBIND do
		local n
		src, n = src:gsub("\n%s*" .. name .. "%s*=%s*Enum%.[%w%.]+%s*,", "")
		assert(n == 1, "control not found: " .. name)
	end
	src = swap(src, '{"Auto", "Semi", "Manual"}', '{"Auto"}') -- automatic gearbox only
	-- No client-side auto flip: the server-checked Flip button is the only way (it's refused while a car is stolen).
	local nF
	src, nF = src:gsub("(Tune%.AutoFlip%s*=%s*)true", "%1false")
	assert(nF == 1, "AutoFlip patch failed")
	-- "Old" = auto-shifts into Drive/Reverse from a stop (no E press needed; A-Chassis already does this on mobile).
	local n4, n5
	src, n4 = src:gsub('(AutoShiftVers%s*=%s*)"New"', '%1"Old"')
	src, n5 = src:gsub("(Tune%.Stall%s*=%s*)true", "%1false") -- no stalling: players have no ignition key
	assert(n5 == 1, "Stall patch failed")
	-- Forgiving steering: full lock only at low speed, 20% lock from 160 km/h (stock keeps near full lock to 260 km/h).
	local n6, n7
	src, n6 = src:gsub("(Tune%.SteerDecay%s*=%s*)260", "%1160")
	src, n7 = src:gsub("(Tune%.MinSteer%s*=%s*)25", "%120")
	assert(n6 == 1 and n7 == 1, "steering patch failed")
	-- "Old" steering turns each front wheel with a world-space BodyGyro: its torque has no reaction on the car, so
	-- when the tyre resists it spins the whole car (self-rotation at low speed) and its damping lags the steering.
	-- "New" is a rigid AlignOrientation with reaction torque: forces stay inside the car, wheels follow input exactly.
	-- Manual = SteerOuter/SteerInner from the Handling stat. Faster steer-in and return (per tick, eased by SteerSmoothing).
	for _, pair in {
		{ '(PowerSteeringType%s*=%s*)"Old"', '%1"New"' },
		{ '(Tune%.SteeringType%s*=%s*)"Auto"', '%1"Manual"' },
		{ "(Tune%.SteerSpeed%s*=%s*)%.05", "%1.09" },
		{ "(Tune%.ReturnSpeed%s*=%s*)%.1", "%1.15" },
		{ "(Tune%.LoadDelay%s*=%s*)3", "%10" }, -- the car hung anchored in the air for 3 s before dropping
	} do
		local n
		src, n = src:gsub(pair[1], pair[2])
		assert(n == 1, "patch failed: " .. pair[1])
	end
	src, n3 = src:gsub("\nreturn Tune%s*$", "\n" .. TUNE_PATCH .. "\n")
	assert(n3 == 1 and n4 == 1, ("Tune patch failed (%d, %d)"):format(n3, n4))
	tune.Source = src

	-- Plugins with controls of their own: Ignition (F / gamepad B turned the engine off; AutoStart keeps it on),
	-- Controls Module (V: a key rebinding panel), MSteer Camera (mouse steering).
	for _, name in { "Ignition", "Controls Module", "MSteer Camera" } do
		tune.Plugins[name]:Destroy()
	end
	-- Gauges: its clickable TCS/ABS/ESC/CS/handbrake/gearbox buttons and the gear (auto clutch) button do nothing now.
	local gauges = tune.Plugins.Gauges.Gauges
	local gsrc = cut(gauges.Source, "--Auto Clutch Toggle", "-- Enable gauge light visibility")
	gsrc = cut(gsrc, "-- VirtalInput button toggles", "-- Warnings")
	-- V / gamepad L3 hid the gauges, G-force meter and tyre display.
	local V = "input.KeyCode == Enum.KeyCode.V or input.KeyCode == Enum.KeyCode.ButtonL3"
	gauges.Source = swap(gsrc, V, "false")
	for _, s in { tune.Plugins.GForces.GForces, tune.Plugins.Tires.Simulated } do
		s.Source = swap(s.Source, V, "false")
	end
	-- Phone: tap buttons only (no Tap/Tilt switch); the Jump button (get out) still shows when slow.
	local drive = tune["A-Chassis Interface"].Drive
	local dsrc = swap(drive.Source, "MobileUI.ModeSwitch.Visible = _Velocity.Magnitude < 5",
		"MobileUI.ModeSwitch.Visible = false")
	dsrc = swap(dsrc, "MobileUI.Jump.Visible = MobileUI.ModeSwitch.Visible", "MobileUI.Jump.Visible = _Velocity.Magnitude < 5")
	-- Reverse from any gear: A-Chassis shifts down only above 5 studs/s and reversed only from 1st, so a car stopped dead
	-- by a wall in 2nd could not back out.
	dsrc = swap(dsrc, "_CGear==1 and _InBrake > 0 and _Velocity.Magnitude < 5", "_InBrake > 0 and _Velocity.Magnitude < 5")
	-- Rolling out: DriftController sets CoastBrake while the throttle is let go. Only the wheels feel it, not the brake lights.
	drive.Source = swap(dsrc, "local brake = _GBrake", "local brake = math.max(_GBrake, _Tune.CoastBrake or 0)")

	-- Seat is enabled 1 s after setup finishes; enable it as soon as setup is done.
	local init = tune.Initialize
	local isrc, n = init.Source:gsub("task%.wait%(1%)%s*(script%.Parent%.Parent%.DriveSeat%.Disabled = false)", "%1")
	assert(n == 1, "Initialize patch failed")
	init.Source = isrc

	-- Tyres: TireWearOn = false keeps friction at its maximum (with wear on, cold tyres lost about 0.3 grip at the
	-- start of every drive). DriftController sets the per-car grip values.
	local tires = tune.Plugins.Tires.Tune
	local tsrc, m = tires.Source:gsub("(Tune%.TireWearOn%s*=%s*)true", "%1false")
	assert(m == 1, "Tires patch failed")
	tires.Source = tsrc
end

local folder = ReplicatedStorage:FindFirstChild("CarModels")
if folder and not ONLY then
	folder:Destroy()
	folder = nil
end
if not folder then
	folder = Instance.new("Folder")
	folder.Name = "CarModels"
	folder.Parent = ReplicatedStorage
end

-- Silver paint looks white in the game's daylight (seen on Oni R and Shogin), so silver is built darker. White cars and
-- real colours stay as they are.
local SILVER = 0.65 -- [TUNE] brightness kept
local function daylight(paint: Color3, from: number, to: number): Color3
	local h, s, v = paint:ToHSV()
	return if s < 0.15 and v > from and v < to then Color3.fromHSV(h, s, v * SILVER) else paint
end

local WHEEL_PARTS = { Tyre = true, Rim = true, BrakeDisc = true, Caliper = true }

-- Puts the mesh body of a STYLE.mesh car into m (see the header).
local function addMesh(m: Model, style, seatCF: CFrame, light)
	local source = ServerStorage.CarMeshes[style.mesh]
	for _, p in source:GetChildren() do
		local c = p:Clone()
		c.CFrame = seatCF * p.CFrame
		c.Anchored, c.Massless = true, true -- Initialize welds and unanchors
		c.CanCollide, c.CanTouch, c.CanQuery = false, false, false
		if p.Name == "Body_Paint" or p.Name == "Tailgate" or p.Name:match("^Door_[FR][LR]$") then
			c.Color = daylight(p.Color, 0.6, 0.86)
		elseif p.Name:match("^Rim_") then
			c.Color = daylight(p.Color, 0.35, 0.86) -- grey and silver rims too; white and black ones stay
		end
		local kind, wheel = p.Name:match("^(%a+)_(%u%u)$")
		if kind and WHEEL_PARTS[kind] then
			c.Name = kind
			c.Parent = m.Wheels[wheel].Parts
		elseif p.Name:match("^Headlight[LR]$") then
			light(c, Color3.fromRGB(255, 245, 220), true)
		elseif p.Name:match("^Taillight[LR]$") then
			light(c, Color3.fromRGB(255, 30, 40))
		else
			c.Parent = m.Body
		end
	end
	for _, w in m.Wheels:GetChildren() do
		if w:IsA("BasePart") then
			w.Transparency = 1 -- the tyre mesh is the visible wheel
		end
	end
	m:SetAttribute("SeatOffset", style.seatOffset)
	m:SetAttribute("HideHats", style.hideHats)
end

local report = {}
for id, car in CarCatalog do
	local style = STYLE[id]
	assert(style, "no STYLE for " .. id)
	if ONLY and not ONLY[id] then
		continue
	end
	local old = folder:FindFirstChild(car.ModelName)
	if old then
		old:Destroy()
	end
	local m = chassis:Clone()
	m.Name = car.ModelName
	patchTune(m["A-Chassis Tune"])
	local seatCF = m.DriveSeat.CFrame -- front is -Z, wheel centres at seat height, ground 1.2 below
	local L = style.length

	local function part(name, size, offset, color, material, collide, transparency)
		local p = Instance.new("Part")
		p.Name = name
		p.Size = size
		p.CFrame = seatCF * CFrame.new(offset)
		p.Color = color
		p.Material = material or Enum.Material.SmoothPlastic
		p.CanCollide = collide == true
		p.Massless = true -- A-Chassis sets the real mass with its weight brick
		p.Anchored = true -- Initialize unanchors after welding
		p.Transparency = transparency or 0
		p.TopSurface = Enum.SurfaceType.Smooth
		p.BottomSurface = Enum.SurfaceType.Smooth
		p.Parent = m.Body
		return p
	end
	-- name: a new box part's name, or an existing part (a lamp mesh) to set up as that light.
	local function light(name, size, offset, color, spot)
		local p = if typeof(name) == "Instance" then name else part(name, size, offset, color, Enum.Material.Neon)
		p.Parent = m.Body
		p:SetAttribute("NeonColor", color)
		CollectionService:AddTag(p, "Headlight")
		if spot then
			local s = Instance.new("SpotLight")
			s.Face = Enum.NormalId.Front
			local look = seatCF.LookVector -- a mesh lamp may be turned: shine along the car's front
			for _, f in Enum.NormalId:GetEnumItems() do
				if p.CFrame:VectorToWorldSpace(Vector3.FromNormalId(f)):Dot(look) > 0.9 then
					s.Face = f
				end
			end
			s.Range = 60
			s.Angle = 70
			s.Brightness = 3
			s.Color = color
			s.Enabled = false
			s.Parent = p
		end
		return p
	end

	-- Collision: a floor pan between the wheels and a full-width shell above the wheel tops (no wheel rubbing).
	-- Floor 3.2 wide: a front tyre (centre x 2.9, 1.2 wide, radius 1.2) at the max lock (Handling 10: 28 deg, inner
	-- 30.8 deg) reaches x 1.77; a 4.4 floor jammed the turned wheels (W + full steer = car stuck).
	local hide = if style.mesh then 1 else 0 -- mesh cars: Floor/Shell are invisible collision only
	part("Floor", Vector3.new(3.2, 1.2, L - 1), Vector3.new(0, 0.3, 0), style.color, nil, true, hide)
	part("Shell", Vector3.new(7.2, 0.9, L), Vector3.new(0, 2.05, 0), style.color, nil, true, hide)
	if style.mesh then
		addMesh(m, style, seatCF, function(p, color, spot)
			light(p, nil, nil, color, spot)
		end)
		light("Underglow", Vector3.new(4.2, 0.15, L - 2), Vector3.new(0, -0.35, 0), GLOW)
		m:SetAttribute("CarId", id)
		m.PrimaryPart = m.DriveSeat
		m.Parent = folder
		table.insert(report, ("%s: %d parts (mesh %s)"):format(id, #m.Body:GetDescendants(), style.mesh))
		continue
	end
	part("SideL", Vector3.new(0.3, 1.1, L - 6.4), Vector3.new(-3.45, 1.0, 0), style.color)
	part("SideR", Vector3.new(0.3, 1.1, L - 6.4), Vector3.new(3.45, 1.0, 0), style.color)
	local cabinLen = style.wagon and L * 0.62 or L * 0.45
	local cabinZ = style.wagon and L * 0.12 or L * 0.05
	part("Cabin", Vector3.new(6.2, style.height, cabinLen), Vector3.new(0, 2.5 + style.height / 2, cabinZ),
		Color3.fromRGB(20, 25, 35), Enum.Material.Glass, true, 0.35)
	part("Roof", Vector3.new(6.0, 0.2, cabinLen - 0.4), Vector3.new(0, 2.6 + style.height, cabinZ), style.color)
	light("HeadlightL", Vector3.new(1.4, 0.4, 0.2), Vector3.new(-2.6, 2.0, -L / 2 - 0.1), Color3.fromRGB(255, 245, 220), true)
	light("HeadlightR", Vector3.new(1.4, 0.4, 0.2), Vector3.new(2.6, 2.0, -L / 2 - 0.1), Color3.fromRGB(255, 245, 220), true)
	light("TaillightL", Vector3.new(1.4, 0.4, 0.2), Vector3.new(-2.6, 2.0, L / 2 + 0.1), Color3.fromRGB(255, 30, 40))
	light("TaillightR", Vector3.new(1.4, 0.4, 0.2), Vector3.new(2.6, 2.0, L / 2 + 0.1), Color3.fromRGB(255, 30, 40))
	light("Underglow", Vector3.new(4.2, 0.15, L - 2), Vector3.new(0, -0.35, 0), GLOW)

	m:SetAttribute("CarId", id)
	m.PrimaryPart = m.DriveSeat
	m.Parent = folder
	table.insert(report, ("%s: %d parts"):format(id, #m.Body:GetDescendants()))
end
table.sort(report)
return "CarModels built:\n" .. table.concat(report, "\n")

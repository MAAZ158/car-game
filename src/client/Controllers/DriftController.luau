-- Handling and drifting of the car you drive (owner, 2026-12-30: it must answer at once). shared/HandlingLogic works out
-- how the car should turn, slide and straighten; this reads the keys itself, before every physics step, and applies the
-- answer as forces on your own car. A-Chassis still does engine, gearbox, brakes, springs and the wheels you see.
-- DRIFT: Shift / gamepad B / on-screen button on touch screens. DriftLogic (Config.Drift) times the boost and holds the
-- speed while drifting. Tyre grip: TuneFrontGrip / TuneRearGrip, less while sliding (TuneDriftGrip), faded, never in one step.
-- On touch screens it also hides A-Chassis's big gauges (they cover most of a phone screen) and shows a small speed readout.
-- Works by editing the client's shared Tune tables, which A-Chassis re-reads every tick:
--   car["A-Chassis Tune"].SpeedLimit, SteerSpeed, ReturnSpeed, MinSteer, ESCThreshold, TCSLimit  (Drive script)
--   PlayerGui["A-Chassis Interface"].Tires.Tune.FMaxFriction, RMaxFriction (Tires plugin)
-- It also keeps the car on its wheels: more weight in the air, roll and pitch turned back (Config.Stability).
-- The forces are created on this client only; that works because the driver's client simulates the car (network owner).
-- shortcut: the boost is client-side (the driver owns the car's physics anyway); add a server check if exploits show up.
local ContextActionService = game:GetService("ContextActionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Config = require(ReplicatedStorage.Shared.Config)
local FreeCam = require(script.Parent.Parent.FreeCam)
local Settings = require(script.Parent.Parent.Settings)
local DriftLogic = require(ReplicatedStorage.Shared.DriftLogic)
local HandlingLogic = require(ReplicatedStorage.Shared.HandlingLogic)

local ACTION = "CarDrift"
local FLAT = Vector3.new(1, 0, 1)
local player = Players.LocalPlayer

local DriftController = {}

local padHeld, touchHeld = false, false -- gamepad B, on-screen button
local testHeld: boolean? = nil -- tests only
local held = false
local session -- see startSession
local label: TextLabel
local speedLabel: TextLabel
local driftButton: TextButton
-- A-Chassis UI frames hidden on touch screens (scripts inside keep running).
local HIDE_ON_TOUCH = { "Gauges", "GForces", "Tires" }

-- Shift itself is read every step (keys below); binding it keeps Roblox's own shift lock from taking the key.
local function onDriftInput(_, state, input)
	if input.KeyCode == Enum.KeyCode.ButtonB then
		padHeld = state == Enum.UserInputState.Begin
	end
	return Enum.ContextActionResult.Sink
end

local function key(a: Enum.KeyCode, b: Enum.KeyCode): boolean
	return UserInputService:IsKeyDown(a) or UserInputService:IsKeyDown(b)
end

-- What the driver asks for right now: steer (-1 left .. 1 right), throttle pressed, DRIFT held, brake/reverse pressed. Not A-Chassis's values:
-- its steering value follows the key late, and its throttle drops when traction control cuts in, which ended the help
-- in the middle of a drift.
local function controls(): (number, boolean, boolean, boolean)
	if FreeCam.IsOn() then
		return 0, false, false, false -- the keys fly the camera
	end
	local steer, power, drift, back = 0, false, padHeld or touchHeld, false
	if not UserInputService:GetFocusedTextBox() then
		steer = (if key(Enum.KeyCode.D, Enum.KeyCode.Right) then 1 else 0)
			- (if key(Enum.KeyCode.A, Enum.KeyCode.Left) then 1 else 0)
		power = key(Enum.KeyCode.W, Enum.KeyCode.Up)
		back = key(Enum.KeyCode.S, Enum.KeyCode.Down)
		drift = drift or key(Enum.KeyCode.LeftShift, Enum.KeyCode.RightShift)
	end
	if UserInputService.GamepadEnabled then
		for _, input in UserInputService:GetGamepadState(Enum.UserInputType.Gamepad1) do
			if steer == 0 and input.KeyCode == Enum.KeyCode.Thumbstick1 and math.abs(input.Position.X) > 0.12 then
				steer = math.clamp(input.Position.X * 1.1, -1, 1)
			elseif input.KeyCode == Enum.KeyCode.ButtonR2 and input.Position.Z > 0.2 then
				power = true
			elseif input.KeyCode == Enum.KeyCode.ButtonL2 and input.Position.Z > 0.1 then
				back = true
			end
		end
	end
	if UserInputService.TouchEnabled then -- A-Chassis's own touch buttons: only its values tell
		if steer == 0 and session.steerValue then
			steer = session.steerValue.Value -- -1..1
		end
		power = power or (session.throttleValue ~= nil and session.throttleValue.Value > 0.2)
		back = back or (session.brakeInput ~= nil and session.brakeInput.Value > 0.1)
	end
	if testHeld ~= nil then
		drift = testHeld
	end
	return steer, power, drift, back
end

local function endSession()
	if not session then
		return
	end
	session.carTune.SpeedLimit = session.baseLimit
	session.carTune.CoastBrake = 0
	session.carTune.ESCThreshold, session.carTune.TCSLimit = session.baseEsc, session.baseTcs
	session.push.Parent:Destroy()
	if session.wheelTune then
		session.wheelTune.FMaxFriction, session.wheelTune.RMaxFriction = session.baseFrontGrip, session.baseRearGrip
	end
	session = nil
	held, padHeld, touchHeld = false, false, false
	ContextActionService:UnbindAction(ACTION)
	label.Visible = false
	speedLabel.Visible = false
	driftButton.Visible = false
end

local function startSession(seat: VehicleSeat)
	local car = seat.Parent
	local tuneModule = car and car:FindFirstChild("A-Chassis Tune")
	if not (tuneModule and tuneModule:IsA("ModuleScript")) then
		return
	end
	local carTune = require(tuneModule)
	local attachment = Instance.new("Attachment")
	attachment.Name = "DriftBoostAttachment"
	attachment.Parent = seat
	local push = Instance.new("VectorForce")
	push.Attachment0 = attachment
	push.RelativeTo = Enum.ActuatorRelativeTo.World
	push.ApplyAtCenterOfMass = true
	push.Force = Vector3.zero
	push.Parent = attachment
	local assist = Instance.new("Torque")
	assist.Attachment0 = attachment
	assist.RelativeTo = Enum.ActuatorRelativeTo.World
	assist.Torque = Vector3.zero
	assist.Parent = attachment
	-- Hill hold: keeps the car where it stopped (the server's ParkBrake does the same for an empty car)
	local hold = Instance.new("LinearVelocity")
	hold.Name = "HillHold"
	hold.Attachment0 = attachment
	hold.RelativeTo = Enum.ActuatorRelativeTo.World
	hold.VelocityConstraintMode = Enum.VelocityConstraintMode.Plane
	hold.PrimaryTangentAxis, hold.SecondaryTangentAxis = Vector3.xAxis, Vector3.zAxis
	hold.PlaneVelocity = Vector2.zero
	hold.Enabled = false
	hold.Parent = attachment
	local mass = 0
	for _, p in car:GetDescendants() do
		if p:IsA("BasePart") and not p.Massless then
			mass += p:GetMass()
		end
	end
	local _, size = car:GetBoundingBox()
	local hcfg = Config.Handling
	carTune.SteerSpeed, carTune.ReturnSpeed, carTune.MinSteer = hcfg.WheelSpeed, hcfg.WheelReturn, hcfg.WheelMinSteer
	local ground = RaycastParams.new()
	ground.FilterType = Enum.RaycastFilterType.Exclude
	ground.FilterDescendantsInstances = { car, player.Character }
	ground.RespectCanCollide = true
	session = {
		push = push,
		assist = assist,
		hold = hold,
		holding = false,
		yawInertia = mass * (size.X ^ 2 + size.Z ^ 2) / 12, -- box approximation
		mass = mass,
		rollInertia = mass * (size.X ^ 2 + size.Y ^ 2) / 12,
		car = car,
		seat = seat,
		carTune = carTune,
		baseLimit = carTune.SpeedLimit,
		baseEsc = carTune.ESCThreshold,
		baseTcs = carTune.TCSLimit,
		frontGrip = car:GetAttribute("TuneFrontGrip"),
		rearGrip = car:GetAttribute("TuneRearGrip"),
		driftGrip = car:GetAttribute("TuneDriftGrip") or 0.6,
		launch = car:GetAttribute("TuneLaunchPush") or 0,
		logic = DriftLogic.new(Config.Drift),
		handling = HandlingLogic.new(hcfg, { lat = car:GetAttribute("TuneTurnGrip") or 78,
			angle = car:GetAttribute("TuneDriftAngle") or 38 }),
		ground = ground,
		crashAt = -math.huge,
	}
	-- No ContextActionService touch button: it does not appear while A-Chassis's touch UI is active, so we draw our own.
	ContextActionService:BindActionAtPriority(ACTION, onDriftInput, false, Enum.ContextActionPriority.High.Value,
		Enum.KeyCode.LeftShift, Enum.KeyCode.RightShift, Enum.KeyCode.ButtonB)
	local touch = UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled -- same rule as MapController
	-- Touch: right of the mini map (top left, MapController); the top centre is crowded on phones (chase HUD, alerts).
	label.AnchorPoint = if touch then Vector2.zero else Vector2.new(0.5, 0)
	label.Position = if touch then UDim2.fromOffset(Settings.MapSize() + 16, 8) else UDim2.new(0.5, 0, 0, 60)
	label.Size = UDim2.fromOffset(if touch then 150 else 260, 30)
	label.Visible = true
	speedLabel.Visible = touch
	driftButton.Visible = touch
end

-- The chassis UI (with the Tires plugin) is cloned into PlayerGui a moment after sitting down.
local function findWheelTune()
	local ui
	for _, gui in player.PlayerGui:GetChildren() do -- right after changing cars the previous car's is still there too
		local owner = gui.Name == "A-Chassis Interface" and gui:FindFirstChild("Car")
		if owner and owner.Value == session.car then
			ui = gui
		end
	end
	if not ui then
		return nil
	end
	if UserInputService.TouchEnabled then
		for _, name in HIDE_ON_TOUCH do
			local frame = ui:FindFirstChild(name)
			if frame and frame:IsA("GuiObject") then
				frame.Visible = false
			end
		end
	end
	local tires = ui:FindFirstChild("Tires")
	local tune = tires and tires:FindFirstChild("Tune")
	if ui:FindFirstChild("Values") then
		session.steerValue = ui.Values:FindFirstChild("SteerT") -- the button itself; SteerC adds A-Chassis's own countersteer
		session.throttleValue = ui.Values:FindFirstChild("Throttle") -- applied throttle 0..1
		session.brakeInput = ui.Values:FindFirstChild("InputBrake") -- the pedal, also while it reverses the car
	end
	return tune and tune:IsA("ModuleScript") and require(tune) or nil
end

-- Keeps the car on its wheels (Config.Stability). Returns the extra acceleration (down, in the air) and the torque that
-- turns roll and pitch back; right after a hit it also cuts tumbling and upward speed.
local function stabilise(frame: CFrame, velocity: Vector3, below: RaycastResult?): (Vector3, Vector3)
	local cfg = Config.Stability
	local seat = session.seat
	local up, look, right = frame.UpVector, frame.LookVector, frame.RightVector
	local spin = seat.AssemblyAngularVelocity
	local roll, pitch = spin:Dot(look), spin:Dot(right)
	if os.clock() - session.crashAt < cfg.HitTime then
		local r, p = math.clamp(roll, -cfg.HitTumble, cfg.HitTumble), math.clamp(pitch, -cfg.HitTumble, cfg.HitTumble)
		if r ~= roll or p ~= pitch then
			seat.AssemblyAngularVelocity = spin + look * (r - roll) + right * (p - pitch)
			roll, pitch = r, p
		end
		if velocity.Y > cfg.HitRise then
			seat.AssemblyLinearVelocity = Vector3.new(velocity.X, cfg.HitRise, velocity.Z)
		end
	end
	local down = if below then Vector3.zero else Vector3.new(0, -cfg.AirGravity, 0)
	if below and velocity.Magnitude < cfg.MinSpeed then
		return down, Vector3.zero
	end
	-- Level with the road it stands on; walls and steep things don't count as road
	local goal = if below and below.Normal.Y > 0.7 then below.Normal else Vector3.yAxis
	local tilt = math.acos(math.clamp(up:Dot(goal), -1, 1))
	local free = if below then math.rad(cfg.FreeTilt) else 0
	if tilt <= free then
		return down, Vector3.zero
	end
	local axis = up:Cross(goal)
	axis = if axis.Magnitude > 0.05 then axis.Unit else look -- on its roof: over the side
	local pull = axis * cfg.Upright * (tilt - free)
	local r = math.clamp(pull:Dot(look) - cfg.Damping * roll, -cfg.MaxAccel, cfg.MaxAccel)
	local p = math.clamp(pull:Dot(right) - cfg.Damping * pitch, -cfg.MaxAccel, cfg.MaxAccel)
	return down, look * r * session.rollInertia + right * p * session.yawInertia -- a car is about as hard to pitch as to turn
end

local function step(dt: number)
	local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	local seat = humanoid and humanoid.SeatPart
	if session and seat ~= session.seat then
		endSession()
	end
	if not session and seat and seat:IsA("VehicleSeat") then
		startSession(seat)
	end
	if not session then
		return
	end
	if not session.wheelTune then
		session.wheelTune = findWheelTune()
		if session.wheelTune then
			session.baseFrontGrip = session.frontGrip or session.wheelTune.FMaxFriction
			session.baseRearGrip = session.rearGrip or session.wheelTune.RMaxFriction
		end
	end

	dt = math.clamp(dt, 1 / 240, 0.1)
	local cfg, hcfg = Config.Drift, Config.Handling
	local steer, power, back
	steer, power, held, back = controls()
	local frame = session.seat.CFrame
	local velocity = session.seat.AssemblyLinearVelocity
	local kmh = velocity.Magnitude * 1.008
	speedLabel.Text = if Settings.Get("SpeedUnit") == "mph" then ("%d mph"):format(kmh * 0.6214) else ("%d km/h"):format(kmh)

	-- A crash (the speed jumps in one frame) must stay a crash: the help steps back and returns over CrashTime.
	-- What our own forces changed (a fast drift exit on a slow computer) is no crash.
	if session.lastVelocity and ((velocity - session.lastVelocity) * FLAT).Magnitude > 12 + (session.lastPush or 0) * dt then
		session.crashAt, session.handling.mode = os.clock(), "grip"
		session.logic.floor = nil -- no push back up to the speed from before it
	end
	session.lastVelocity = velocity
	local below = workspace:Raycast(frame.Position, -frame.UpVector * 4, session.ground)
	local grounded = frame.UpVector.Y > 0.5 and below ~= nil
	local fwd, lat = velocity:Dot(frame.LookVector), velocity:Dot(frame.RightVector)
	local yaw = -session.seat.AssemblyAngularVelocity.Y -- right is positive
	local aFwd, aLat, turn, slide, keep, push = session.handling:Step({ dt = dt, fwd = fwd, lat = lat, yaw = yaw, steer = steer,
		held = held, power = power, grounded = grounded,
		scale = math.clamp((os.clock() - session.crashAt) / hcfg.CrashTime, 0.1, 1) })
	-- A-Chassis's stability control brakes a sliding car and its traction control cuts the engine: off while sliding on purpose.
	local onPurpose = session.handling.mode ~= "grip"
	session.carTune.ESCThreshold = if onPurpose then math.huge else session.baseEsc
	session.carTune.TCSLimit = if onPurpose then 100 else session.baseTcs
	session.carTune.MinSteer = hcfg.WheelMinSteer + (hcfg.WheelDriftSteer - hcfg.WheelMinSteer) * slide -- wheels turn wide in a drift
	if session.wheelTune then
		session.wheelTune.FMaxFriction = session.baseFrontGrip * (1 - 0.25 * slide)
		session.wheelTune.RMaxFriction = session.baseRearGrip * (1 + slide * (session.driftGrip - 1))
	end

	local slip = DriftLogic.SlipAngle(frame.LookVector, velocity)
	local logic = session.logic
	local boosting = logic:Update(dt, held, velocity.Magnitude, slip)
	session.carTune.SpeedLimit = boosting and session.baseLimit * (1 + cfg.BoostPercent) or session.baseLimit
	local accel = frame.LookVector * aFwd + frame.RightVector * aLat
	-- SpeedLimit is km/h and 1 stud = 0.28 m, so km/h / 1.008 = studs/s.
	if boosting and grounded and velocity.Magnitude < session.carTune.SpeedLimit / 1.008 then
		accel += frame.LookVector * cfg.BoostAccel
	end
	-- Speed kept while drifting (DriftLogic) and while straightening after it (HandlingLogic), along the way it travels:
	-- tyres scrubbing sideways, traction control and downshifts bled 100 -> 35 km/h.
	local floor = logic:SpeedFloor(dt, held, power, velocity.Magnitude, slip)
	if floor then
		keep, push = floor, cfg.RetentionMaxAccel
	end
	local travel = velocity * FLAT
	if keep and grounded and keep > velocity.Magnitude and travel.Magnitude > 1 then
		accel += travel.Unit * math.min((keep - velocity.Magnitude) / 0.15, push)
	end
	-- Throttle let go: roll out like a real car in gear. Not in a drift, its exit or a boost, which keep their speed.
	-- Through the brakes: a push on the body is cancelled by A-Chassis's wheel motors.
	-- In reverse too, and below a walking pace the car is held where it is, also on a slope (owner, 1 Jan).
	local brake, holding = HandlingLogic.Rest(hcfg, { dt = dt, fwd = fwd, speed = velocity.Magnitude, power = power, back = back,
		grounded = grounded, free = held or boosting or floor ~= nil or session.handling.mode ~= "grip" },
		session.carTune.CoastBrake or 0, session.holding)
	session.carTune.CoastBrake, session.holding = brake, holding
	session.hold.MaxForce = session.seat.AssemblyMass * hcfg.HoldAccel
	session.hold.Enabled = holding and not session.seat.Anchored
	-- Launch push of the quickest cars (CarStats): throttle, on the ground, gripping, below 100 km/h (99.2 studs/s).
	if power and not held and not boosting and not floor and grounded and session.handling.mode == "grip" and fwd > -1 and fwd < 99.2 then
		accel += frame.LookVector * session.launch
	end
	local down, righting = stabilise(frame, velocity, below)
	session.push.Force = (accel + down) * session.mass
	session.lastPush = accel.Magnitude
	session.assist.Torque = Vector3.new(0, -turn * session.yawInertia, 0) + righting

	if boosting then
		label.Text = ("BOOST +%d%%  %.1fs"):format(cfg.BoostPercent * 100, logic.boostLeft)
		label.TextColor3 = Color3.fromRGB(255, 200, 40)
	elseif logic.cooldownLeft > 0 then
		label.Text = ("boost ready in %.1fs"):format(logic.cooldownLeft)
		label.TextColor3 = Color3.fromRGB(150, 150, 160)
	elseif logic.driftTime > 0 then
		label.Text = ("DRIFT %.1f / %.1fs"):format(logic.driftTime, cfg.MinDriftTime)
		label.TextColor3 = Color3.fromRGB(0, 230, 255)
	else
		label.Text = held and "drift: turn harder" or (if Settings.Touch() or not Settings.Get("KeyHints") then "hold DRIFT" else "hold DRIFT (Shift / B)")
		label.TextColor3 = Color3.fromRGB(200, 200, 210)
	end
end

function DriftController.Start()
	local gui = Instance.new("ScreenGui")
	gui.Name = "DriftHUD"
	gui.ResetOnSpawn = false
	label = Instance.new("TextLabel")
	label.Size = UDim2.fromOffset(260, 30)
	label.Position = UDim2.new(0.5, 0, 0, 60)
	label.AnchorPoint = Vector2.new(0.5, 0)
	label.BackgroundTransparency = 0.5
	label.BackgroundColor3 = Color3.fromRGB(15, 10, 25)
	label.Font = Enum.Font.GothamBold
	label.TextScaled = true
	label.Visible = false
	label.Parent = gui

	speedLabel = label:Clone()
	speedLabel.Size = UDim2.fromOffset(120, 28)
	speedLabel.Position = UDim2.new(0.5, 0, 1, -40)
	speedLabel.AnchorPoint = Vector2.new(0.5, 1)
	speedLabel.TextColor3 = Color3.fromRGB(255, 255, 255)
	speedLabel.Parent = gui

	driftButton = Instance.new("TextButton")
	driftButton.Name = "DriftButton"
	driftButton.Text = "DRIFT"
	driftButton.Font = Enum.Font.GothamBold
	driftButton.TextScaled = true
	driftButton.TextColor3 = Color3.fromRGB(0, 230, 255)
	driftButton.BackgroundColor3 = Color3.fromRGB(40, 20, 60)
	driftButton.BackgroundTransparency = 0.3
	driftButton.Size = UDim2.fromOffset(76, 76)
	-- Left side, under the mini map and above the steering pad, so the right thumb stays on the throttle.
	driftButton.AnchorPoint = Vector2.zero
	driftButton.Position = UDim2.fromOffset(24, Config.Map.SizeMobile + 48) -- below the mini map and cash counter
	driftButton.Visible = false
	Instance.new("UICorner", driftButton).CornerRadius = UDim.new(0.5, 0)
	driftButton.InputBegan:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.Touch or input.UserInputType == Enum.UserInputType.MouseButton1 then
			touchHeld = true
		end
	end)
	driftButton.InputEnded:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.Touch or input.UserInputType == Enum.UserInputType.MouseButton1 then
			touchHeld = false
		end
	end)
	driftButton.Parent = gui
	gui.Parent = player:WaitForChild("PlayerGui")
	-- Phone button size and left-handed side (Settings). Under the mini map if it fits above A-Chassis's drive row
	-- (Position {1, -90}); on short phones it sits just right of the map and cash column instead.
	local function place()
		local size = math.floor(76 * Settings.Get("ButtonSize"))
		local map = Settings.MapSize()
		local height = gui.AbsoluteSize.Y
		local y = if height > 0 then math.min(map + 48, height - 98 - size) else map + 48
		driftButton.Size = UDim2.fromOffset(size, size)
		if Settings.Get("LeftHanded") then
			driftButton.AnchorPoint = Vector2.new(1, 0)
			driftButton.Position = UDim2.new(1, -24, 0, y)
		else
			driftButton.AnchorPoint = Vector2.zero
			driftButton.Position = UDim2.fromOffset(if y < map + 40 then map + 16 else 24, y) -- cash ends at map + 40
		end
	end
	Settings.OnChanged(place)
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(place)

	RunService.PreSimulation:Connect(step) -- before physics, so a key counts in the same frame
end

-- Exposed for tests.
function DriftController._State()
	return session and {
		held = held,
		mode = session.handling.mode,
		turnRate = -math.deg(session.seat.AssemblyAngularVelocity.Y),
		slip = DriftLogic.SlipAngle(session.seat.CFrame.LookVector, session.seat.AssemblyLinearVelocity),
		limit = session.carTune.SpeedLimit,
		baseLimit = session.baseLimit,
		rearGrip = session.wheelTune and session.wheelTune.RMaxFriction,
		baseRearGrip = session.baseRearGrip,
		driftTime = session.logic.driftTime,
		boostLeft = session.logic.boostLeft,
		cooldownLeft = session.logic.cooldownLeft,
	}
end
function DriftController._SetHeld(v: boolean?) -- nil: the real keys again
	testHeld = v
end
function DriftController._ForceBoost()
	if session then
		session.logic.boostLeft = Config.Drift.BoostDuration
	end
end

return DriftController

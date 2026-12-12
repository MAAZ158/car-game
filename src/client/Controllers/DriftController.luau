-- Drift button (LeftShift / gamepad B / on-screen DRIFT button on touch screens) for A-Chassis cars.
-- Also applies the car's tyre grip (TuneFrontGrip / TuneRearGrip attributes from its Handling stat). Normal driving
-- always has full grip; the lower rear grip (TuneDriftGrip) and the drift assist only apply while DRIFT is held.
-- On touch screens it also hides A-Chassis's big gauges (they cover most of a phone screen) and shows a small speed readout.
-- Holding drift lowers rear tyre grip. DriftLogic (Config.Drift) turns a long enough drift into a short top-speed boost.
-- Works by editing the client's shared Tune tables, which A-Chassis re-reads every tick:
--   car["A-Chassis Tune"].SpeedLimit                         (Drive script speed limiter)
--   PlayerGui["A-Chassis Interface"].Tires.Tune.RMaxFriction (Tires plugin friction)
-- The boost also pushes the car forward (a drift scrubs speed, so a higher limit alone is not felt). The force is
-- created on this client only; that works because the driver's client simulates the car (network owner).
-- shortcut: the boost is client-side (the driver owns the car's physics anyway); add a server check if exploits show up.
local ContextActionService = game:GetService("ContextActionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Config = require(ReplicatedStorage.Shared.Config)
local Settings = require(script.Parent.Parent.Settings)
local DriftLogic = require(ReplicatedStorage.Shared.DriftLogic)

local ACTION = "CarDrift"
local player = Players.LocalPlayer

local DriftController = {}

local held = false
local session -- { car, seat, carTune, wheelTune, baseLimit, baseRearGrip, driftGrip, logic, push, mass }
local label: TextLabel
local speedLabel: TextLabel
local driftButton: TextButton
-- A-Chassis UI frames hidden on touch screens (scripts inside keep running).
local HIDE_ON_TOUCH = { "Gauges", "GForces", "Tires" }

local function setHeld(_, state)
	held = state == Enum.UserInputState.Begin
	return Enum.ContextActionResult.Sink
end

local function endSession()
	if not session then
		return
	end
	session.carTune.SpeedLimit = session.baseLimit
	session.push.Parent:Destroy()
	if session.wheelTune and session.baseRearGrip then
		session.wheelTune.RMaxFriction = session.baseRearGrip
	end
	session = nil
	held = false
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
	local mass = 0
	for _, p in car:GetDescendants() do
		if p:IsA("BasePart") and not p.Massless then
			mass += p:GetMass()
		end
	end
	local _, size = car:GetBoundingBox()
	session = {
		push = push,
		assist = assist,
		yawInertia = mass * (size.X ^ 2 + size.Z ^ 2) / 12, -- box approximation
		mass = mass,
		car = car,
		seat = seat,
		carTune = carTune,
		baseLimit = carTune.SpeedLimit,
		frontGrip = car:GetAttribute("TuneFrontGrip"),
		rearGrip = car:GetAttribute("TuneRearGrip"),
		driftGrip = car:GetAttribute("TuneDriftGrip") or 0.6,
		logic = DriftLogic.new(Config.Drift),
	}
	-- No ContextActionService touch button: it does not appear while A-Chassis's touch UI is active, so we draw our own.
	ContextActionService:BindAction(ACTION, setHeld, false, Enum.KeyCode.LeftShift, Enum.KeyCode.ButtonB)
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
	local ui = player.PlayerGui:FindFirstChild("A-Chassis Interface")
	if ui and UserInputService.TouchEnabled then
		for _, name in HIDE_ON_TOUCH do
			local frame = ui:FindFirstChild(name)
			if frame and frame:IsA("GuiObject") then
				frame.Visible = false
			end
		end
	end
	local tires = ui and ui:FindFirstChild("Tires")
	local tune = tires and tires:FindFirstChild("Tune")
	if session and ui and ui:FindFirstChild("Values") then
		session.steerValue = ui.Values:FindFirstChild("SteerC")
		session.throttleValue = ui.Values:FindFirstChild("Throttle") -- applied throttle 0..1
	end
	return tune and tune:IsA("ModuleScript") and require(tune) or nil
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
			session.wheelTune.FMaxFriction = session.frontGrip or session.wheelTune.FMaxFriction
			session.baseRearGrip = session.rearGrip or session.wheelTune.RMaxFriction
		end
	end

	local cfg = Config.Drift
	if session.wheelTune then
		session.wheelTune.RMaxFriction = held and session.baseRearGrip * session.driftGrip or session.baseRearGrip
	end
	local velocity = session.seat.AssemblyLinearVelocity
	local kmh = velocity.Magnitude * 1.008
	speedLabel.Text = if Settings.Get("SpeedUnit") == "mph" then ("%d mph"):format(kmh * 0.6214) else ("%d km/h"):format(kmh)
	local slip = DriftLogic.SlipAngle(session.seat.CFrame.LookVector, velocity)
	local logic = session.logic
	local boosting = logic:Update(dt, held, velocity.Magnitude, slip)
	session.carTune.SpeedLimit = boosting and session.baseLimit * (1 + cfg.BoostPercent) or session.baseLimit
	-- SpeedLimit is km/h and 1 stud = 0.28 m, so km/h / 1.008 = studs/s.
	local pushing = boosting and velocity.Magnitude < session.carTune.SpeedLimit / 1.008
	local flat = session.seat.CFrame.LookVector * Vector3.new(1, 0, 1)
	local force = pushing and flat.Unit * session.mass * cfg.BoostAccel or Vector3.zero
	-- Speed retention: the steered-in front tyres scrub sideways in a drift (plus TCS cuts and downshifts), which
	-- bled 100 -> 35 km/h. Top the speed back up to the drift's speed floor, along the direction of travel.
	local powered = session.throttleValue ~= nil and session.throttleValue.Value > 0.5
	local floor = logic:SpeedFloor(dt, held, powered, velocity.Magnitude, slip)
	local travel = velocity * Vector3.new(1, 0, 1)
	if floor and floor > velocity.Magnitude and travel.Magnitude > 1 then
		local accel = math.min((floor - velocity.Magnitude) / 0.15, cfg.RetentionMaxAccel)
		force += travel.Unit * session.mass * accel
	end
	session.push.Force = force

	-- Drift assist (only while DRIFT is held, above MinSpeed). Rigid steering gives the car no natural way to rotate
	-- into a slide, so:
	--  * steering: a yaw torque steers the slip angle toward DriftTargetSlip x steering amount (nose into the turn),
	--    damped on how fast the slip changes so it settles instead of spinning;
	--  * not steering: past AssistSlipAngle the nose is pulled back toward the direction of travel.
	local assistTorque = Vector3.zero
	local towardVelocity = math.sign(flat:Cross(velocity).Y) -- +Y torque turns the nose toward the velocity
	local steer = session.steerValue and session.steerValue.Value or 0 -- A-Chassis SteerC: -1 left .. 1 right
	local yawDir = -math.sign(steer) -- steering right yaws the car negative
	local slipInto = (towardVelocity == -yawDir) and slip or -slip -- + when the nose points into the turn
	local slipRate = (slipInto - (session.lastSlipInto or slipInto)) / math.max(dt, 1 / 240)
	session.lastSlipInto = slipInto
	if held and cfg.AssistStrength > 0 and velocity.Magnitude >= cfg.MinSpeed then
		local alpha = 0 -- rad/s^2
		if math.abs(steer) > 0.2 then
			local err = cfg.DriftTargetSlip * math.abs(steer) - slipInto
			alpha = yawDir * (cfg.DriftKp * math.rad(err) - cfg.DriftKd * math.rad(slipRate))
		elseif slip > cfg.AssistSlipAngle then
			alpha = towardVelocity * 40 * math.rad(slip - cfg.AssistSlipAngle) - 4 * session.seat.AssemblyAngularVelocity.Y
		end
		alpha = math.clamp(alpha, -cfg.DriftMaxYawAccel, cfg.DriftMaxYawAccel)
		assistTorque = Vector3.new(0, alpha * session.yawInertia * cfg.AssistStrength, 0)
	end
	session.assist.Torque = assistTorque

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
			held = true
		end
	end)
	driftButton.InputEnded:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.Touch or input.UserInputType == Enum.UserInputType.MouseButton1 then
			held = false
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

	RunService.Heartbeat:Connect(step)
end

-- Exposed for tests.
function DriftController._State()
	return session and {
		held = held,
		limit = session.carTune.SpeedLimit,
		baseLimit = session.baseLimit,
		rearGrip = session.wheelTune and session.wheelTune.RMaxFriction,
		baseRearGrip = session.baseRearGrip,
		driftTime = session.logic.driftTime,
		boostLeft = session.logic.boostLeft,
		cooldownLeft = session.logic.cooldownLeft,
	}
end
function DriftController._SetHeld(v: boolean)
	held = v
end
function DriftController._ForceBoost()
	if session then
		session.logic.boostLeft = Config.Drift.BoostDuration
	end
end

return DriftController

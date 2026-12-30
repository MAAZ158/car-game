-- Tail lights, brake lights and reverse lights of every driven car near you, on this screen only (owner's reference,
-- 2026-12-30: glowing red lamps with a red shine on the road; no indicators, no hazards).
--   night   lamps glow a deep red, a weak red shine on the road behind
--   brake   bright red with a strong shine, by day too; reverse: white lamps
-- Your own car reads the brake key; for others it is worked out from how they slow down, so nothing goes over the network.
-- LightingController sets the same lamps when night falls; this puts its own colours back at the next update.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Settings = require(script.Parent.Parent.Settings)

local CarLightsController = {}

-- [TUNE] Range: studs from the camera. BrakeAccel: slowing (studs/s^2) that lights another car's brakes; Hold: s they stay on.
local RATE, RANGE, SHINE_RANGE, SHINES, BRAKE_ACCEL, HOLD = 1 / 20, 350, 160, 6, 14, 0.15
local RED = { off = Color3.fromRGB(90, 8, 12), run = Color3.fromRGB(170, 10, 16), brake = Color3.fromRGB(255, 34, 34) }
local WHITE = { off = Color3.fromRGB(150, 150, 150), on = Color3.fromRGB(255, 244, 225) }
local SHINE = { run = 0.7, brake = 2.6, reverse = 1 }

type Car = { tails: { BasePart }, reverses: { BasePart }, light: SpotLight?, speed: number?, slowing: number, brakeUntil: number, state: string?, seat: VehicleSeat? }
local cars: { [Model]: Car } = {}

local function key(a: Enum.KeyCode, b: Enum.KeyCode): boolean
	return UserInputService:IsKeyDown(a) or UserInputService:IsKeyDown(b)
end

local function find(model: Model): Car?
	local tails, reverses = {}, {}
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			if d.Name:match("^Taillight[LR]$") then
				table.insert(tails, d)
			elseif d.Name:match("^Reverse[LR]?$") then
				table.insert(reverses, d)
			end
		end
	end
	local primary = model.PrimaryPart
	if #tails == 0 or not primary then
		return nil -- not streamed in yet
	end
	-- One light per car, between the lamps, looking back and down at the road
	local middle = Vector3.zero
	for _, t in tails do
		middle += primary.CFrame:PointToObjectSpace(t.Position) / #tails
	end
	local old = primary:FindFirstChild("TailShine")
	if old then
		old:Destroy()
	end
	local at = Vector3.new(0, middle.Y, middle.Z + 0.6)
	local attachment = Instance.new("Attachment")
	attachment.Name = "TailShine"
	attachment.CFrame = CFrame.lookAt(at, at + Vector3.new(0, -0.55, 1))
	local light = Instance.new("SpotLight")
	light.Face = Enum.NormalId.Front
	light.Angle = 130
	light.Range = 18
	light.Shadows = false
	light.Enabled = false
	light.Parent = attachment
	attachment.Parent = primary
	return { tails = tails, reverses = reverses, light = light, slowing = 0, brakeUntil = 0,
		seat = model:FindFirstChildWhichIsA("VehicleSeat", true) }
end

local function paint(parts: { BasePart }, color: Color3, glow: boolean)
	for _, p in parts do
		p.Color = color
		p.Material = if glow then Enum.Material.Neon else Enum.Material.SmoothPlastic
	end
end

local function update(dt: number)
	local folder, camera = workspace:FindFirstChild("Cars"), workspace.CurrentCamera
	if not folder or not camera then
		return
	end
	local night = workspace:GetAttribute("IsNight") == true
	local now = os.clock()
	local near = {}
	for _, model in folder:GetChildren() do
		local primary = model:IsA("Model") and model.PrimaryPart
		if not primary then
			continue
		end
		local distance = (primary.Position - camera.CFrame.Position).Magnitude
		if distance > RANGE then
			if cars[model] and cars[model].light then
				cars[model].light.Enabled = false
			end
			continue
		end
		local car = cars[model]
		if not car or not car.tails[1].Parent or not car.light or not car.light:IsDescendantOf(workspace) then
			car = find(model)
			cars[model] = car
			if not car then
				continue
			end
		end
		local seat = car.seat
		local occupant = seat and seat.Occupant
		local forward = primary.AssemblyLinearVelocity:Dot(primary.CFrame.LookVector)
		local speed = primary.AssemblyLinearVelocity.Magnitude
		-- Smoothed: other cars' speeds arrive in small steps. A drift bleeds up to a tenth per second, which is no braking.
		car.slowing += ((if car.speed then (car.speed - speed) / dt else 0) - car.slowing) * 0.4
		car.speed = speed
		local mine = occupant and Players:GetPlayerFromCharacter(occupant.Parent) == Players.LocalPlayer
		local reversing = occupant ~= nil and forward < -2
		if mine and not UserInputService.TouchEnabled then
			local pedal = not UserInputService:GetFocusedTextBox() and key(Enum.KeyCode.S, Enum.KeyCode.Down)
			pedal = pedal or UserInputService:IsGamepadButtonDown(Enum.UserInputType.Gamepad1, Enum.KeyCode.ButtonL2)
			if pedal and forward > 1 then
				car.brakeUntil = now + HOLD
			end
		elseif occupant and forward > 2 and car.slowing > math.max(BRAKE_ACCEL, speed * 0.2) then
			car.brakeUntil = now + HOLD
		end
		local state = if occupant and now < car.brakeUntil then "brake" elseif reversing then "reverse"
			elseif occupant and night then "run" else "off"
		-- LightingController may have painted them since (night fell, the car was painted)
		if state ~= car.state or car.tails[1].Color ~= (if state == "brake" then RED.brake elseif night and state ~= "off" then RED.run else RED.off) then
			car.state = state
			local red = if state == "brake" then RED.brake elseif night and state ~= "off" then RED.run else RED.off
			paint(car.tails, red, red ~= RED.off)
			paint(car.reverses, if state == "reverse" then WHITE.on else WHITE.off, state == "reverse")
		end
		if state ~= "off" and distance < SHINE_RANGE then
			table.insert(near, { car = car, distance = if mine then 0 else distance, state = state })
		elseif car.light then
			car.light.Enabled = false
		end
	end
	-- The shine on the road only for the nearest few: lights are what phones pay for
	table.sort(near, function(a, b)
		return a.distance < b.distance
	end)
	local most = if Settings.Get("LowEffects") then 1 else SHINES
	for i, n in near do
		local light = n.car.light :: SpotLight
		light.Enabled = i <= most
		light.Color = if n.state == "reverse" then WHITE.on else RED.brake
		light.Brightness = SHINE[n.state] * (if night then 1 else 0.4)
	end
	for model in cars do
		if not model.Parent then
			cars[model] = nil
		end
	end
end

function CarLightsController.Start()
	local acc = 0
	RunService.Heartbeat:Connect(function(dt)
		acc += dt
		if acc >= RATE then
			update(acc)
			acc = 0
		end
	end)
end

return CarLightsController

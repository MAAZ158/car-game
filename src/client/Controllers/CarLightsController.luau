-- Brake and reverse lights of every driven car near you, on this screen only, with a red shine on the road behind.
-- Owner, 2026-12-30: the lamps are red only while braking or reversing, day and night; otherwise dark glass. No indicators,
-- no hazards. Reversing also lights the white lamps.
-- Your own car reads the chassis's brake pedal (keys, gamepad or phone) and tells the server when it changes (attribute Braking
-- on the car): rolling out slows a car nearly as hard as braking, so others can't work it out from the speed.
-- LightingController repaints tagged lamps when night falls; this puts its own colours back at the next update.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Remotes = require(game:GetService("ReplicatedStorage").Shared.Remotes)
local Settings = require(script.Parent.Parent.Settings)

local CarLightsController = {}

-- [TUNE] Range: studs from the camera. Hold: s the brake lamps stay on. Send: s between messages to the server.
local RATE, RANGE, SHINE_RANGE, SHINES, HOLD, SEND = 1 / 20, 350, 160, 6, 0.15, 0.2
local RED = { off = Color3.fromRGB(70, 8, 11), on = Color3.fromRGB(255, 34, 34) }
local WHITE = { off = Color3.fromRGB(150, 150, 150), on = Color3.fromRGB(255, 244, 225) }
local SHINE = { brake = 2.6, reverse = 1.3 }

type Car = { tails: { BasePart }, reverses: { BasePart }, light: SpotLight?, brakeUntil: number, state: string?, seat: VehicleSeat? }
local cars: { [Model]: Car } = {}

local sentAt = 0

-- Is the brake pedal of the car you drive pressed?
local function pedalDown(model: Model): boolean
	for _, gui in Players.LocalPlayer.PlayerGui:GetChildren() do
		local car = gui.Name == "A-Chassis Interface" and gui:FindFirstChild("Car")
		local values = car and car.Value == model and gui:FindFirstChild("Values")
		if values and values:FindFirstChild("InputBrake") then
			return values.InputBrake.Value > 0.1
		end
	end
	return false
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
	return { tails = tails, reverses = reverses, light = light, brakeUntil = 0,
		seat = model:FindFirstChildWhichIsA("VehicleSeat", true) }
end

local function paint(parts: { BasePart }, color: Color3, glow: boolean)
	for _, p in parts do
		p.Color = color
		p.Material = if glow then Enum.Material.Neon else Enum.Material.SmoothPlastic
	end
end

local function update()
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
		local mine = occupant and Players:GetPlayerFromCharacter(occupant.Parent) == Players.LocalPlayer
		local reversing = occupant ~= nil and forward < -2
		local braking = model:GetAttribute("Braking") == true
		if mine then
			local pedal = pedalDown(model)
			-- Sent again until the server has it, so a lost message can't leave the lamps on
			if (pedal and forward > 1) ~= braking and now - sentAt > SEND then
				sentAt = now
				Remotes.SetBraking:FireServer(not braking)
			end
			braking = pedal
			-- Rolling back with the key let go is neutral in A-Chassis, not reverse: the lamps go dark
			reversing = reversing and pedal
		end
		if braking and forward > 1 then
			car.brakeUntil = now + HOLD
		end
		local state = if occupant and now < car.brakeUntil then "brake" elseif reversing then "reverse" else "off"
		local red = if state == "off" then RED.off else RED.on
		-- LightingController may have painted them since (night fell, the car was painted)
		if state ~= car.state or car.tails[1].Color ~= red then
			car.state = state
			paint(car.tails, red, state ~= "off")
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
		light.Color = RED.on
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
			update()
			acc = 0
		end
	end)
end

return CarLightsController

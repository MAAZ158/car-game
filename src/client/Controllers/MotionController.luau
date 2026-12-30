-- What speed and sliding look like, on this screen only (owner's keywords, 2026-12-30: volumetric smoke, per-object motion
-- blur, PBR; Assets/Look/KEYWORDS.md). Roblox has no real volumetric smoke or object blur, so both are imitated:
--   smoke   thick animated puffs from the rear tyres in a slide; they take the light around them (LightInfluence 1)
--   marks   rubber on the road behind the sliding tyres, fading after SKID_TIME s
--   rims    from BLUR_FROM studs/s a smeared disc in the rim's own colour lies over each rim, the spokes disappear
--   view    your own car only: the view widens with speed and streaks run along the screen edges, the car stays sharp
-- Works from how a car moves, so other players' cars show it too and nothing goes over the network.
-- Setting "Speed effects" (MotionEffects) switches the view part off; Low effects keeps thin smoke and the nearest cars only.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local LookAssets = require(ReplicatedStorage.Shared.LookAssets)
local Settings = require(script.Parent.Parent.Settings)

local MotionController = {}

local player = Players.LocalPlayer

-- [TUNE] studs, studs/s, degrees, seconds
local RANGE, MOST, MOST_LOW = 220, 8, 2
local SLIDE_SPEED, SLIDE_FROM, SLIDE_FULL = 22, 10, 32 -- slip angle: first smoke, thickest smoke
local SMOKE_RATE, SKID_TIME = 60, 9
local BLUR_FROM, BLUR_FULL, BLUR_DISC, BLUR_RIM = 35, 95, 0.6, 0.45
local VIEW_FROM, VIEW_FULL, VIEW_MAX = 60, 200, 14 -- extra field of view in degrees at VIEW_FULL
local STREAKS_FROM, STREAKS_MAX = 110, 0.45 -- opacity at VIEW_FULL
local SMOKE_FALLBACK = "rbxasset://textures/particles/smoke_main.dds" -- built into Roblox
local FLAT = Vector3.new(1, 0, 1)

type Wheel = { part: BasePart, rear: boolean, radius: number, ground: Attachment?, smoke: ParticleEmitter?, trail: Trail?,
	left: Attachment?, right: Attachment?, disc: Decal?, rims: { BasePart } }
type Car = { wheels: { Wheel }, made: { Instance }, slide: number }
local cars: { [Model]: Car } = {}
local streaks: ImageLabel
local view = 0
local viewCar = false

local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude
params.RespectCanCollide = true

local function smokeEmitter(parent: Instance): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	if LookAssets.TyreSmoke ~= "" then
		e.Texture = LookAssets.TyreSmoke
		e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
		e.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
	else
		e.Texture = SMOKE_FALLBACK
	end
	e.Color = ColorSequence.new(Color3.fromRGB(232, 233, 236), Color3.fromRGB(190, 193, 200))
	e.LightInfluence, e.LightEmission = 1, 0
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1.4, 0.3), NumberSequenceKeypoint.new(0.3, 4.2, 0.8),
		NumberSequenceKeypoint.new(1, 8.5, 1.6) })
	e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.7), NumberSequenceKeypoint.new(0.08, 0.35),
		NumberSequenceKeypoint.new(0.5, 0.6), NumberSequenceKeypoint.new(1, 1) })
	e.Lifetime = NumberRange.new(1.1, 1.9)
	e.Speed = NumberRange.new(2, 6)
	e.SpreadAngle = Vector2.new(35, 35)
	e.Rotation = NumberRange.new(0, 360)
	e.RotSpeed = NumberRange.new(-35, 35)
	e.Acceleration = Vector3.new(0, 3.5, 0)
	e.Drag = 2.2
	e.VelocityInheritance = 0.15
	e.ZOffset = -0.5
	e.Rate = 0
	e.Parent = parent
	return e
end

local function build(model: Model): Car?
	local primary, folder = model.PrimaryPart, model:FindFirstChild("Wheels")
	if not primary or not folder then
		return nil
	end
	local car: Car = { wheels = {}, made = {}, slide = 0 }
	for _, w in folder:GetChildren() do
		if not w:IsA("BasePart") then
			continue
		end
		local at = primary.CFrame:PointToObjectSpace(w.Position)
		local wheel: Wheel = { part = w, rear = at.Z > 0, radius = w.Size.Y / 2, rims = {} }
		if wheel.rear then
			local ground = Instance.new("Attachment")
			ground.Name = "TyreGround"
			ground.Parent = primary
			wheel.ground, wheel.smoke = ground, smokeEmitter(ground)
			local left, right = Instance.new("Attachment"), Instance.new("Attachment")
			left.Parent, right.Parent = primary, primary
			local trail = Instance.new("Trail")
			trail.Attachment0, trail.Attachment1 = left, right
			trail.FaceCamera = false
			trail.Lifetime = SKID_TIME
			trail.MinLength = 0.6
			trail.LightInfluence = 1
			trail.Color = ColorSequence.new(if LookAssets.SkidMark ~= "" then Color3.new(1, 1, 1) else Color3.fromRGB(18, 18, 18))
			trail.Texture = LookAssets.SkidMark
			trail.TextureMode = Enum.TextureMode.Wrap
			trail.TextureLength = 5
			trail.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.25), NumberSequenceKeypoint.new(0.6, 0.45),
				NumberSequenceKeypoint.new(1, 1) })
			trail.Enabled = false
			trail.Parent = primary
			wheel.left, wheel.right, wheel.trail = left, right, trail
			for _, x in { ground, left, right, trail } do
				table.insert(car.made, x)
			end
		end
		local parts = w:FindFirstChild("Parts")
		local far = w.Size.X / 2
		local size = 0
		local side = math.sign(at.X)
		local axis = primary.CFrame.RightVector * side
		for _, r in if parts then parts:GetChildren() else {} do
			if r:IsA("BasePart") and r.Name == "Rim" then
				table.insert(wheel.rims, r)
				local half = (math.abs(r.CFrame.RightVector:Dot(axis)) * r.Size.X + math.abs(r.CFrame.UpVector:Dot(axis)) * r.Size.Y
					+ math.abs(r.CFrame.LookVector:Dot(axis)) * r.Size.Z) / 2
				far = (r.Position - w.Position):Dot(axis) + half
				size = math.max(size, r.Size.Y, r.Size.Z, r.Size.X)
			end
		end
		if LookAssets.RimBlur ~= "" and size > 0 then
			local plate = Instance.new("Part")
			plate.Name = "RimBlur"
			plate.Size = Vector3.new(size, size, 0.05)
			plate.Transparency = 1
			plate.Massless = true
			plate.CanCollide, plate.CanTouch, plate.CanQuery, plate.CastShadow = false, false, false, false
			plate.CFrame = CFrame.lookAlong(w.Position + axis * (far + 0.02), axis)
			local decal = Instance.new("Decal")
			decal.Face = Enum.NormalId.Front
			decal.Texture = LookAssets.RimBlur
			decal.Transparency = 1
			decal.Parent = plate
			local weld = Instance.new("WeldConstraint")
			weld.Part0, weld.Part1 = w, plate
			weld.Parent = plate
			plate.Parent = model
			wheel.disc = decal
			table.insert(car.made, plate)
		end
		table.insert(car.wheels, wheel)
	end
	return car
end

local function clear(model: Model, car: Car)
	for _, x in car.made do
		x:Destroy()
	end
	for _, w in car.wheels do
		for _, r in w.rims do
			r.LocalTransparencyModifier = 0
		end
	end
	cars[model] = nil
end

local function animate(model: Model, car: Car, primary: BasePart, dt: number, low: boolean)
	local frame, velocity = primary.CFrame, primary.AssemblyLinearVelocity
	local speed = (velocity * FLAT).Magnitude
	local slip = 0
	if speed > SLIDE_SPEED and frame.UpVector.Y > 0.6 then
		slip = math.deg((velocity * FLAT):Angle(frame.LookVector * FLAT))
		slip = if slip > 100 then 0 else slip -- driving backwards
	end
	local wanted = math.clamp((slip - SLIDE_FROM) / (SLIDE_FULL - SLIDE_FROM), 0, 1)
	car.slide += (wanted - car.slide) * math.min(1, dt * 12)
	local blur = math.clamp((speed - BLUR_FROM) / (BLUR_FULL - BLUR_FROM), 0, 1)
	for _, w in car.wheels do
		if w.ground and w.smoke and w.trail and w.left and w.right then
			local on = car.slide > 0.05
			local hit = on and workspace:Raycast(w.part.Position, -frame.UpVector * (w.radius + 0.8), params)
			if hit then
				local at = hit.Position + hit.Normal * 0.05
				local across = frame.RightVector * w.part.Size.X * 0.42
				w.ground.WorldPosition = at
				w.left.WorldPosition, w.right.WorldPosition = at - across, at + across
				w.smoke.Rate = SMOKE_RATE * car.slide * math.clamp(speed / 70, 0.4, 1.3) * (if low then 0.3 else 1)
			else
				w.smoke.Rate = 0
			end
			w.trail.Enabled = hit ~= nil and hit ~= false and car.slide > 0.2
		end
		if w.disc then
			local strength = if low then 0 else blur
			w.disc.Transparency = 1 - strength * BLUR_DISC -- opaque spun metal: at full strength it read as a white hubcap
			local rim = w.rims[1]
			if rim then
				w.disc.Color3 = rim.Color
			end
			for _, r in w.rims do
				r.LocalTransparencyModifier = strength * BLUR_RIM
			end
		end
	end
end

-- Your own view: wider with speed, streaks at the edges. Leaves the camera alone when another script has set it.
local function updateView(speed: number?, dt: number)
	local camera = workspace.CurrentCamera
	local wanted = 0
	if speed and Settings.Get("MotionEffects") then
		wanted = math.clamp((speed - VIEW_FROM) / (VIEW_FULL - VIEW_FROM), 0, 1)
	end
	view += (wanted - view) * math.min(1, dt * 3)
	local shown = speed and Settings.Get("MotionEffects") and LookAssets.SpeedStreaks ~= "" and not Settings.Get("LowEffects")
	local amount = if shown then math.clamp(((speed :: number) - STREAKS_FROM) / (VIEW_FULL - STREAKS_FROM), 0, 1) else 0
	streaks.Visible = amount > 0.02
	if streaks.Visible then
		streaks.ImageTransparency = 1 - STREAKS_MAX * amount * (0.8 + 0.2 * math.random())
		local flip, grow = math.floor(os.clock() * 20) % 4, 1 + 0.12 * math.random()
		streaks.Size = UDim2.fromScale(grow, grow)
		streaks.ImageRectOffset = Vector2.new(if flip % 2 == 1 then 1024 else 0, if flip >= 2 then 576 else 0)
		streaks.ImageRectSize = Vector2.new(if flip % 2 == 1 then -1024 else 1024, if flip >= 2 then -576 else 576)
	end
	if not camera or camera.CameraType ~= Enum.CameraType.Custom then
		return -- photo mode, garage and collection views
	end
	if speed or viewCar then
		camera.FieldOfView = Settings.Get("FieldOfView") + VIEW_MAX * view
		viewCar = speed ~= nil or view > 0.01
	end
end

local function update(dt: number)
	local folder, camera = workspace:FindFirstChild("Cars"), workspace.CurrentCamera
	if not folder or not camera then
		return
	end
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local mySeat = humanoid and humanoid.SeatPart
	local low = Settings.Get("LowEffects") == true
	local near, characters, mySpeed = {}, {}, nil
	for _, p in Players:GetPlayers() do
		table.insert(characters, p.Character)
	end
	params.FilterDescendantsInstances = { folder, table.unpack(characters) }
	for _, model in folder:GetChildren() do
		local primary = model:IsA("Model") and model.PrimaryPart
		if not primary then
			continue
		end
		local mine = mySeat ~= nil and mySeat:IsA("VehicleSeat") and mySeat:IsDescendantOf(model)
		if mine then
			mySpeed = (primary.AssemblyLinearVelocity * FLAT).Magnitude
		end
		local d = if mine then 0 else (primary.Position - camera.CFrame.Position).Magnitude
		if d < RANGE then
			table.insert(near, { model = model, primary = primary, d = d })
		end
	end
	table.sort(near, function(a, b)
		return a.d < b.d
	end)
	local used = {}
	for i = 1, math.min(#near, if low then MOST_LOW else MOST) do
		local n = near[i]
		local car = cars[n.model]
		if not car and n.primary.AssemblyLinearVelocity.Magnitude > 5 then -- parked cars cost nothing
			car = build(n.model)
			cars[n.model] = car
		end
		if car then
			used[n.model] = true
			animate(n.model, car, n.primary, dt, low)
		end
	end
	for model, car in cars do
		if not used[model] then
			clear(model, car)
		end
	end
	updateView(mySpeed, dt)
end

function MotionController.Start()
	local gui = Instance.new("ScreenGui")
	gui.Name = "SpeedStreaks"
	gui.IgnoreGuiInset = true
	gui.ResetOnSpawn = false
	gui.DisplayOrder = -10 -- under every menu
	streaks = Instance.new("ImageLabel")
	streaks.AnchorPoint = Vector2.new(0.5, 0.5)
	streaks.Position = UDim2.fromScale(0.5, 0.5)
	streaks.BackgroundTransparency = 1
	streaks.Image = LookAssets.SpeedStreaks
	streaks.Visible = false
	streaks.Parent = gui
	gui.Parent = player:WaitForChild("PlayerGui")
	RunService:BindToRenderStep("CarMotion", Enum.RenderPriority.Camera.Value + 2, update)
end

return MotionController

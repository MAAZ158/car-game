--!nocheck
-- The farmland's light and air, on this screen only: by day always the last warm hour, dusty air, low sun with rays, wide clouds, dust in the wind; the wind pumps turn.
-- It fades in over FADE studs at the edge of the fields and out again, the rest of the map keeps its own light. Nights stay nights.
-- Goes into ReplicatedStorage.MapV2Client as a Script with RunContext = Client. Attributes, also while playing: On, Golden, Dust (true or false).
local Lighting, Run, RS, CS = game:GetService("Lighting"), game:GetService("RunService"), game:GetService("ReplicatedStorage"), game:GetService("CollectionService")
local touch = game:GetService("UserInputService").TouchEnabled
local V3, rgb = Vector3.new, Color3.fromRGB
for name, value in { On = true, Golden = true, Dust = true } do
	if script:GetAttribute(name) == nil then
		script:SetAttribute(name, value)
	end
end
local data = RS:WaitForChild("FarmData")
local X0, Z0, X1, Z1 = data:GetAttribute("X0"), data:GetAttribute("Z0"), data:GetAttribute("X1"), data:GetAttribute("Z1")
local FADE = 420
local GOLD = 17.25 -- time of day over the fields
-- what the server sets (day and night) stays the base; here only a mixture is shown
local base, mine, held = {}, {}, {}
local function hold(thing, prop)
	local key = thing.Name .. "." .. prop
	base[key] = thing[prop]
	table.insert(held, { thing, prop, key })
	return key
end
local function listen() -- a value that is not the one shown here last came from the server: the new base
	for _, h in held do
		local v = h[1][h[2]]
		if v ~= mine[h[3]] then
			base[h[3]] = v
		end
	end
end
local function blend(a, b, w)
	return if typeof(a) == "number" then a + (b - a) * w else a:Lerp(b, w)
end
local function show(thing, prop, key, goal, w)
	local v = if w <= 0 then base[key] else blend(base[key], goal, w)
	if thing[prop] ~= v then
		mine[key] = v
		thing[prop] = v
		mine[key] = thing[prop] -- as rounded by the engine
	end
end
local air = Lighting:FindFirstChildOfClass("Atmosphere") or Lighting:WaitForChild("Atmosphere")
local clouds = workspace.Terrain:FindFirstChildOfClass("Clouds")
local LOOK = { -- { thing, property, by day, at night }
	{ Lighting, "Ambient", rgb(92, 76, 62) },
	{ Lighting, "OutdoorAmbient", rgb(150, 124, 98) },
	{ Lighting, "Brightness", 1.5 }, -- 2.9 made the cards white towards the sun
	{ Lighting, "ColorShift_Top", rgb(70, 38, 8) },
	{ Lighting, "ExposureCompensation", 0.12 },
	{ Lighting, "EnvironmentDiffuseScale", 0.7 },
	{ Lighting, "EnvironmentSpecularScale", 0.35 },
	{ air, "Density", 0.40, 0.34 },
	{ air, "Haze", 2.3, 1.2 },
	{ air, "Glare", 0.55 },
	{ air, "Color", rgb(222, 190, 148) },
	{ air, "Decay", rgb(150, 106, 66) },
}
if clouds then
	table.insert(LOOK, { clouds, "Cover", 0.66 })
	table.insert(LOOK, { clouds, "Density", 0.42 })
	table.insert(LOOK, { clouds, "Color", rgb(255, 222, 184) })
end
for _, q in LOOK do
	q.key = hold(q[1], q[2])
end
local clockKey = hold(Lighting, "ClockTime")
local function effect(class, name)
	local e = Instance.new(class)
	e.Name, e.Enabled, e.Parent = name, false, Lighting
	return e
end
local grade, rays = effect("ColorCorrectionEffect", "FarmGrade"), effect("SunRaysEffect", "FarmRays")
local blur = if touch then nil else effect("DepthOfFieldEffect", "FarmDepth")
if blur then
	blur.FocusDistance, blur.InFocusRadius, blur.NearIntensity, blur.FarIntensity = 60, 420, 0, 0
end

-- Dust: small motes round the camera, and broad veils that drift over the ground with the wind
local cloud = Instance.new("Part")
cloud.Name, cloud.Anchored, cloud.CanCollide, cloud.CanQuery, cloud.CanTouch, cloud.Transparency, cloud.Size = "FarmDust", true, false, false, false, 1, V3(90, 34, 90)
cloud.Parent = workspace
local motes, veil = Instance.new("ParticleEmitter"), Instance.new("ParticleEmitter")
motes.Texture, motes.Rate, motes.Lifetime, motes.Speed = "rbxasset://textures/particles/sparkles_main.dds", if touch then 14 else 34, NumberRange.new(5, 9), NumberRange.new(0.2, 1)
motes.Size, motes.LightEmission, motes.LightInfluence = NumberSequence.new(0.09), 0.25, 1
motes.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.3, 0.35), NumberSequenceKeypoint.new(0.8, 0.45), NumberSequenceKeypoint.new(1, 1) })
motes.Color = ColorSequence.new(rgb(255, 224, 170))
veil.Texture, veil.Rate, veil.Lifetime, veil.Speed = "rbxasset://textures/particles/smoke_main.dds", if touch then 1.2 else 3, NumberRange.new(7, 11), NumberRange.new(0.5, 1.5)
veil.Size, veil.LightInfluence, veil.RotSpeed = NumberSequence.new(14, 34), 1, NumberRange.new(-6, 6)
veil.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.4, 0.93), NumberSequenceKeypoint.new(1, 1) })
veil.Color = ColorSequence.new(rgb(206, 168, 120))
for _, e in { motes, veil } do
	e.Shape, e.ShapeStyle, e.SpreadAngle = Enum.ParticleEmitterShape.Box, Enum.ParticleEmitterShapeStyle.Volume, Vector2.new(180, 180)
	e.Enabled, e.Parent = false, cloud
end

local function near(x) -- 0 outside, 1 over the fields
	local dx, dz = math.max(X0 - x.X, x.X - X1, 0), math.max(Z0 - x.Z, x.Z - Z1, 0)
	local w = math.clamp(1 - math.sqrt(dx * dx + dz * dz) / FADE, 0, 1)
	return w * w * (3 - 2 * w)
end
local function golden(t) -- the day's own clock to the clock over the fields: sunrise and sunset stay, between them the light runs to the last hour and waits
	if t <= 6.8 or t >= GOLD then
		return t
	elseif t < 8.6 then
		local k = (t - 6.8) / 1.8
		return 6.8 + (GOLD - 6.8) * k * k * (3 - 2 * k)
	end
	return GOLD
end
local now, was, rest = 0, false, {}
Run:BindToRenderStep("FarmMood", Enum.RenderPriority.Camera.Value + 5, function(dt)
	local camera = workspace.CurrentCamera.CFrame
	local goal = if script:GetAttribute("On") then near(camera.Position) else 0
	now += math.clamp(goal - now, -dt * 0.7, dt * 0.7)
	if now <= 0.002 and not was then
		return
	end
	local w = if now <= 0.002 then 0 else now
	was = w > 0
	listen()
	local t = base[clockKey]
	local day = math.clamp(math.min(t - 5.7, 18.8 - t) / 0.8, 0, 1)
	if script:GetAttribute("Golden") then
		show(Lighting, "ClockTime", clockKey, golden(t), w)
	else
		show(Lighting, "ClockTime", clockKey, t, 0)
	end
	for _, q in LOOK do
		local k = w * day
		local target = q[3]
		if q[4] then
			k, target = w, q[4] + (q[3] - q[4]) * day
		end
		show(q[1], q[2], q.key, target, k)
	end
	grade.Enabled, rays.Enabled = was, was and day > 0
	grade.TintColor = Color3.new(1, 1, 1):Lerp(rgb(255, 238, 214), w * day)
	grade.Saturation, grade.Contrast, grade.Brightness = -0.10 * w, 0.07 * w * day, 0.01 * w * day
	rays.Intensity, rays.Spread = 0.13 * w * day, 0.85
	if blur then
		blur.Enabled, blur.FarIntensity = was, 0.16 * w
	end
	local dust = script:GetAttribute("Dust") and w > 0.5
	motes.Enabled, veil.Enabled = dust and day > 0.2, dust
	if dust then
		cloud.CFrame = CFrame.new(camera.Position + camera.LookVector * V3(34, 0, 34) + V3(0, -2, 0))
		local wind = workspace.GlobalWind
		motes.Acceleration, veil.Acceleration = wind * 0.12, wind * 0.35
	end
end)
-- the wheels of the wind pumps, at their own pace
local wheels = {}
local function add(p)
	wheels[p] = { p.CFrame, math.random() * 6, 0.5 + math.random() * 0.5 }
end
for _, p in CS:GetTagged("WindWheel") do
	add(p)
end
CS:GetInstanceAddedSignal("WindWheel"):Connect(add)
CS:GetInstanceRemovedSignal("WindWheel"):Connect(function(p)
	wheels[p] = nil
end)
Run.Heartbeat:Connect(function(dt)
	local at = workspace.CurrentCamera.CFrame.Position
	for p, q in wheels do
		q[2] += dt * q[3]
		if (q[1].Position - at).Magnitude < 900 then
			p.CFrame = q[1] * CFrame.Angles(0, 0, q[2])
		end
	end
end)

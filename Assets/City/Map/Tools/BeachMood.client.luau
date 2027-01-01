--!nocheck
-- Yuhi Beach's light and air, on this screen only (made like FarmMood): by day a soft golden afternoon, clear blue-green sea, a little haze towards the horizon, thin high clouds.
-- It fades in over FADE studs and out again, the rest of the map keeps its own light. Nights stay nights. No SunRaysEffect.
-- Goes into ReplicatedStorage.MapV2Client as a Script with RunContext = Client. Attributes, also while playing: On, Golden.
local Lighting, Run, RS = game:GetService("Lighting"), game:GetService("RunService"), game:GetService("ReplicatedStorage")
local touch = game:GetService("UserInputService").TouchEnabled
local rgb = Color3.fromRGB
for name, value in { On = true, Golden = true } do
	if script:GetAttribute(name) == nil then
		script:SetAttribute(name, value)
	end
end
local data = RS:WaitForChild("BeachData")
local X0, Z0, X1, Z1 = data:GetAttribute("X0"), data:GetAttribute("Z0"), data:GetAttribute("X1"), data:GetAttribute("Z1")
local FADE = 360
local GOLD = 16.35 -- time of day at the sea: sun low, water still blue-green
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
	{ Lighting, "Ambient", rgb(84, 90, 96) },
	{ Lighting, "OutdoorAmbient", rgb(134, 140, 142) },
	{ Lighting, "Brightness", 2.1 },
	{ Lighting, "ColorShift_Top", rgb(54, 34, 12) },
	{ Lighting, "ExposureCompensation", 0.06 },
	{ Lighting, "EnvironmentDiffuseScale", 0.8 },
	{ Lighting, "EnvironmentSpecularScale", 0.75 },
	{ air, "Density", 0.30, 0.30 },
	{ air, "Haze", 1.5, 1.0 },
	{ air, "Glare", 0.25 },
	{ air, "Color", rgb(206, 218, 222) },
	{ air, "Decay", rgb(190, 166, 138) },
}
if clouds then
	table.insert(LOOK, { clouds, "Cover", 0.48 })
	table.insert(LOOK, { clouds, "Density", 0.16 })
	table.insert(LOOK, { clouds, "Color", rgb(255, 238, 218) })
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
local grade = effect("ColorCorrectionEffect", "BeachGrade") -- no SunRaysEffect: a white veil over the whole screen towards the sun (owner, 2027-01-02)
local blur = if touch then nil else effect("DepthOfFieldEffect", "BeachDepth")
if blur then
	blur.FocusDistance, blur.InFocusRadius, blur.NearIntensity, blur.FarIntensity = 90, 700, 0, 0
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
Run:BindToRenderStep("BeachMood", Enum.RenderPriority.Camera.Value + 5, function(dt)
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
	grade.Enabled = was
	grade.TintColor = Color3.new(1, 1, 1):Lerp(rgb(255, 247, 234), w * day)
	grade.Saturation, grade.Contrast, grade.Brightness = 0.03 * w, 0.06 * w * day, 0.01 * w * day
	if blur then
		blur.Enabled, blur.FarIntensity = was, 0.08 * w
	end
end)

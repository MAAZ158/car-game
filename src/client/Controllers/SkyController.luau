-- The living part of the sky, on this screen only (owner, 2027-01-01: "midnight black with aesthetic color and not too
-- bright"; his keywords: Assets/Look/KEYWORDS_SKY.md). The painted sky, air and colours are LookController's.
-- By day (owner, 1 Jan, keywords: Assets/Look/KEYWORDS_DAY.md):
--   clouds   Roblox's volumetric clouds BY DAY only; the weather changes slowly between nearly clear and broken cloud and
--            is the same for everyone (server time). No rain, no grey lid. They move with the wind. At night the sky is clear
--            Only while the painted day sky (LookAssets.DaySky...) is missing: that has its own big clouds (owner, 1 Jan:
--            the engine's hardly showed) and drifts slowly round instead. ROBLOX_CLOUDS = true shows both
--   shade    Roblox clouds cast no shadows, so now and then one passes the sun: its light drops a little, for everyone
--   flare    three faint discs when you look towards the sun and nothing is in front of it
-- By night:
--   stars    thousands of small ones from the engine over the painted ones, and the painted sky turns slowly
--   moon     a little larger
--   petals   a few cherry petals in the wind wherever nothing is overhead; thick drifts stay with the trees (map)
-- Low effects: no petals, shade or flare, and only the clouds the place itself has. By day stars and moon go back to the place's own.
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local LookAssets = require(ReplicatedStorage.Shared.LookAssets)
local LookController = require(script.Parent.LookController)
local Settings = require(script.Parent.Parent.Settings)

local SkyController = {}

local rgb = Color3.fromRGB
-- [TUNE] TURN: degrees per second, 0 = still. COVER and DENSE wander by the second number, WANDER = seconds per change.
local STARS, MOON, TURN = 4500, 14, 0.04
-- Density: low = light and white, high = dark and stormy (Roblox docs). WEATHER: seconds per change of weather.
local COVER, DENSE, WANDER, WEATHER, CLOUD_COLOR = { 0.56, 0.05 }, { 0.12, 0.03 }, 75, 260, rgb(250, 251, 255)
local WEATHER_COVER, WEATHER_DENSE = 0.16, 0.08 -- how far the weather swings, up and down
local ROBLOX_CLOUDS = false
local DAY_TURN = 0.05 -- degrees per second the painted day sky drifts
local WIND = Vector3.new(14, 0, 6) -- only if the place has no wind of its own
local SUN_SIZE, SHADE, SHADE_TIME = 11, 0.2, 55 -- degrees; most the sun loses behind a cloud; s per cloud
local FLARE = 0.1 -- opacity of the brightest disc
local FADE = 6 -- s for clouds to come and go
local PETALS, PETAL_BOX, PETAL_HEIGHT, ROOF = 7, 120, 24, 90

local clouds: Clouds? = nil
local place: { Cover: number, Density: number, Color: Color3, Enabled: boolean }? = nil -- the place's own clouds
local day: { stars: number, moon: number, turn: Vector3 }? = nil
local amount, turned = 0, 0
local shade = 0 -- 0 sun free .. 1 behind a cloud
local petals: ParticleEmitter? = nil
local petalBox: Part
local sinceRoof, free = 1, false

local painted = LookAssets.DaySkySide ~= "" and LookAssets.DaySkySide2 ~= "" and LookAssets.DaySkyUp ~= "" and LookAssets.DaySkyDown ~= ""
local overhead = RaycastParams.new()
overhead.FilterType = Enum.RaycastFilterType.Exclude

local function findClouds(): Clouds
	local c = workspace.Terrain:FindFirstChildOfClass("Clouds")
	if c then
		place = { Cover = c.Cover, Density = c.Density, Color = c.Color, Enabled = c.Enabled }
		return c
	end
	c = Instance.new("Clouds")
	c.Enabled = false
	c.Parent = workspace.Terrain
	return c
end

local function weatherAt(now: number): number
	return math.clamp(math.noise(now / WEATHER, 21.4) * 2, -1, 1)
end

-- show: by day. low: the place's own clouds, unchanged. At night none at all.
local function updateClouds(show: boolean, low: boolean, now: number, dt: number)
	local c = clouds or findClouds()
	clouds = c
	amount = math.clamp(amount + (if show then dt else -dt) / FADE, 0, 1)
	local own = place and place.Enabled and place
	c.Enabled = amount > 0 and (not low or own ~= nil)
	if not c.Enabled then
		return
	end
	local cover, dense = if own then own.Cover else COVER[1], if own then own.Density else DENSE[1]
	if not low then
		-- slow weather, quicker drift on top of it
		local weather = weatherAt(now)
		cover = COVER[1] + WEATHER_COVER * weather + COVER[2] * math.noise(now / WANDER, 3.7) * 2
		dense = DENSE[1] + WEATHER_DENSE * math.max(weather, -0.6) + DENSE[2] * math.noise(now / WANDER * 1.6, 11.2) * 2
	end
	c.Cover, c.Density = math.clamp(cover * amount, 0, 1), math.clamp(dense * amount, 0, 1)
	c.Color = if own and low then own.Color else CLOUD_COLOR
end

local function updateSun(on: boolean, now: number)
	-- a cloud before the sun: more often when there are more of them
	shade = if on then math.clamp(math.noise(now / SHADE_TIME, 7.9) * 4 + weatherAt(now) * 0.6 - 0.4, 0, 1) else 0
	local look, settled = LookController.Current()
	if on and look and os.clock() > settled then
		Lighting.Brightness = look.lighting.Brightness * (1 - SHADE * shade)
	end
end

-- Lens flare ---------------------------------------------------------------------------------------------------------
-- Discs on the line from the sun through the middle of the screen: { place on it (1 = sun, -1 = opposite), size, opacity, colour }
local DISCS = { { 0.45, 0.10, 0.6, rgb(255, 236, 205) }, { -0.35, 0.17, 1, rgb(205, 232, 255) }, { -0.8, 0.07, 0.8, rgb(255, 222, 190) } }
local flareGui: ScreenGui? = nil
local discs: { ImageLabel } = {}
local flare, sunFree, sinceSun = 0, false, 1

local function buildFlare()
	local gui = Instance.new("ScreenGui")
	gui.Name, gui.IgnoreGuiInset, gui.ResetOnSpawn, gui.DisplayOrder, gui.Enabled = "LensFlare", true, false, -10, false
	for i, d in DISCS do
		local image = Instance.new("ImageLabel")
		image.AnchorPoint, image.BackgroundTransparency = Vector2.new(0.5, 0.5), 1
		image.Size, image.SizeConstraint = UDim2.fromScale(d[2] :: number, d[2] :: number), Enum.SizeConstraint.RelativeYY
		image.Image, image.ImageColor3, image.ImageTransparency = LookAssets.Glow, d[4] :: Color3, 1
		image.Parent = gui
		discs[i] = image
	end
	gui.Parent = game:GetService("Players").LocalPlayer:WaitForChild("PlayerGui")
	flareGui = gui
end

local function updateFlare(on: boolean, dt: number)
	local gui, camera = flareGui, workspace.CurrentCamera
	if not gui or not camera then
		return
	end
	local sun = Lighting:GetSunDirection()
	local facing = camera.CFrame.LookVector:Dot(sun)
	local wanted = 0
	if on and facing > 0.5 and sun.Y > 0.02 then
		sinceSun += dt
		if sinceSun > 0.15 then
			sinceSun = 0
			sunFree = workspace:Raycast(camera.CFrame.Position, sun * 3000) == nil
		end
		if sunFree then
			wanted = math.clamp((facing - 0.5) / 0.4, 0, 1) * (1 - shade)
		end
	end
	flare += (wanted - flare) * math.min(1, dt * 5)
	gui.Enabled = flare > 0.02
	if gui.Enabled and facing > 0.05 then
		local p = camera:WorldToViewportPoint(camera.CFrame.Position + sun * 500)
		local middle = camera.ViewportSize / 2
		local line = Vector2.new(p.X, p.Y) - middle
		for i, d in DISCS do
			local at = middle + line * (d[1] :: number)
			discs[i].Position = UDim2.fromOffset(at.X, at.Y)
			discs[i].ImageTransparency = 1 - FLARE * (d[3] :: number) * flare
		end
	end
end

local function updateSky(night: boolean, dt: number)
	local sky = Lighting:FindFirstChildOfClass("Sky")
	if not sky then
		return
	end
	sky.SunAngularSize = SUN_SIZE
	if night then
		if not day then
			day = { stars = sky.StarCount, moon = sky.MoonAngularSize, turn = sky.SkyboxOrientation }
			sky.StarCount, sky.MoonAngularSize = STARS, MOON
			turned = 0
		end
		if TURN ~= 0 and LookAssets.NightSkySide ~= "" then
			turned = (turned + TURN * dt) % 360
			sky.SkyboxOrientation = Vector3.new(0, turned, 0)
		end
	elseif day then
		sky.StarCount, sky.MoonAngularSize, sky.SkyboxOrientation = day.stars, day.moon, day.turn
		day = nil
		turned = 0
	elseif painted then
		turned = (turned + DAY_TURN * dt) % 360
		sky.SkyboxOrientation = Vector3.new(0, turned, 0)
	end
end

local function buildPetals()
	petalBox = Instance.new("Part")
	petalBox.Name = "SkyPetals"
	petalBox.Size = Vector3.new(PETAL_BOX, 1, PETAL_BOX)
	petalBox.Anchored, petalBox.Transparency = true, 1
	petalBox.CanCollide, petalBox.CanQuery, petalBox.CanTouch, petalBox.CastShadow = false, false, false, false
	local e = Instance.new("ParticleEmitter")
	e.Texture = LookAssets.Petal
	e.EmissionDirection = Enum.NormalId.Bottom
	e.Lifetime, e.Speed = NumberRange.new(8, 12), NumberRange.new(1.5, 3.5)
	e.Acceleration, e.Drag = Vector3.new(0.9, -0.5, 0.5), 0.25
	e.SpreadAngle = Vector2.new(35, 35)
	e.Rotation, e.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-110, 110)
	e.Size = NumberSequence.new(0.3, 0.26)
	e.Squash = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.25, -0.9), NumberSequenceKeypoint.new(0.5, 0.1),
		NumberSequenceKeypoint.new(0.75, -1), NumberSequenceKeypoint.new(1, 0) }) -- tumbling
	e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.12, 0.1), NumberSequenceKeypoint.new(0.85, 0.15),
		NumberSequenceKeypoint.new(1, 1) })
	e.LightInfluence, e.LightEmission = 0.8, 0.1 -- pale by day, dim at night, brighter near a lamp
	e.Rate, e.Enabled = PETALS, false
	e.Parent = petalBox
	petalBox.Parent = workspace
	petals = e
end

local function updatePetals(on: boolean, dt: number)
	local e, camera = petals, workspace.CurrentCamera
	if not e or not camera then
		return
	end
	sinceRoof += dt
	if sinceRoof > 0.5 then
		sinceRoof = 0
		local player = game:GetService("Players").LocalPlayer
		overhead.FilterDescendantsInstances = { workspace:FindFirstChild("Cars") :: any, player.Character :: any }
		free = workspace:Raycast(camera.CFrame.Position, Vector3.new(0, ROOF, 0), overhead) == nil -- not in tunnels, rooms, under decks
	end
	e.Enabled = on and free
	if on then
		-- Ahead of a moving view, or a fast car would leave them all behind
		local humanoid = game:GetService("Players").LocalPlayer.Character
		local root = humanoid and humanoid.PrimaryPart
		local lead = if root then root.AssemblyLinearVelocity * Vector3.new(1, 0, 1) * 1.2 else Vector3.zero
		petalBox.CFrame = CFrame.new(camera.CFrame.Position + lead + Vector3.new(0, PETAL_HEIGHT, 0))
	end
end

function SkyController.Start()
	if LookAssets.Petal ~= "" then
		buildPetals()
	end
	if LookAssets.Glow ~= "" then
		buildFlare()
	end
	if workspace.GlobalWind.Magnitude < 0.1 then
		workspace.GlobalWind = WIND
	end
	RunService.RenderStepped:Connect(function(dt)
		updateFlare(workspace:GetAttribute("IsNight") ~= true and not LookController.Cloudy() and Settings.Get("LowEffects") ~= true, dt)
	end)
	local acc = 0
	RunService.Heartbeat:Connect(function(dt)
		acc += dt
		if acc < 0.1 then
			return
		end
		local night, low = workspace:GetAttribute("IsNight") == true, Settings.Get("LowEffects") == true
		local now = workspace:GetServerTimeNow() % 86400 -- same weather for everyone
		updateClouds(not night and (ROBLOX_CLOUDS or not painted), low, now, acc)
		updateSun(not night and not low and not LookController.Cloudy(), now)
		updateSky(night, acc)
		updatePetals(not low and not LookController.Cloudy(), acc) -- rain washes them out of the air
		acc = 0
	end)
end

return SkyController

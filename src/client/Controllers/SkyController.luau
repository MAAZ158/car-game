-- The living part of the sky, on this screen only (owner, 2027-01-01: "midnight black with aesthetic color and not too
-- bright"; his keywords: Assets/Look/KEYWORDS_SKY.md). The painted sky, air and colours are LookController's.
--   clouds   Roblox's volumetric clouds BY DAY only (owner, 1 Jan); cover and density wander slowly, so holes open and
--            close. At night the sky is clear
--   stars    thousands of small ones from the engine over the painted ones, and the painted sky turns slowly
--   moon     a little larger
--   petals   a few cherry petals in the wind wherever nothing is overhead; thick drifts stay with the trees (map)
-- Low effects: no petals, and only the clouds the place itself has. By day stars and moon go back to the place's own.
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local LookAssets = require(ReplicatedStorage.Shared.LookAssets)
local Settings = require(script.Parent.Parent.Settings)

local SkyController = {}

local rgb = Color3.fromRGB
-- [TUNE] TURN: degrees per second, 0 = still. COVER and DENSE wander by the second number, WANDER = seconds per change.
local STARS, MOON, TURN = 4500, 14, 0.04
local COVER, DENSE, WANDER, CLOUD_COLOR = { 0.5, 0.14 }, { 0.35, 0.12 }, 75, rgb(245, 246, 250)
local FADE = 6 -- s for clouds to come and go
local PETALS, PETAL_BOX, PETAL_HEIGHT, ROOF = 7, 120, 24, 90

local clouds: Clouds? = nil
local place: { Cover: number, Density: number, Color: Color3, Enabled: boolean }? = nil -- the place's own clouds
local day: { stars: number, moon: number, turn: Vector3 }? = nil
local amount, turned = 0, 0
local petals: ParticleEmitter? = nil
local petalBox: Part
local sinceRoof, free = 1, false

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
	-- Two slow waves over each other: one for how much sky is covered, one for how thick the cover is
	local cover, dense = if own then own.Cover else COVER[1], if own then own.Density else DENSE[1]
	if not low then
		cover += COVER[2] * math.noise(now / WANDER, 3.7) * 2
		dense += DENSE[2] * math.noise(now / WANDER * 1.6, 11.2) * 2
	end
	c.Cover, c.Density = math.clamp(cover * amount, 0, 1), math.clamp(dense * amount, 0, 1)
	c.Color = if own then own.Color else CLOUD_COLOR
end

local function updateSky(night: boolean, dt: number)
	local sky = Lighting:FindFirstChildOfClass("Sky")
	if not sky then
		return
	end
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
	local acc = 0
	RunService.Heartbeat:Connect(function(dt)
		acc += dt
		if acc < 0.1 then
			return
		end
		local night, low = workspace:GetAttribute("IsNight") == true, Settings.Get("LowEffects") == true
		updateClouds(not night, low, os.clock(), acc)
		updateSky(night, acc)
		updatePetals(not low, acc)
		acc = 0
	end)
end

return SkyController

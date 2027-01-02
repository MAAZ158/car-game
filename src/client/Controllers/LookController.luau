-- Colours of light, air and picture on this screen, by day and by night. Two looks (setting CinemaLook, on by default):
--   cinema   teal shadows and haze at night, signs and lamps stay warm (owner's reference, 2026-12-30, softer than it)
--   classic  the violet night from before
-- The teal sits in the ambient light and the air, not in a tint over everything: only what no lamp reaches turns teal.
-- EnvironmentSpecularScale 1: glossy paint mirrors the sky (LookAssets). Outdoors that is the skybox, and Roblox's night sky is
-- nearly black: so at night a sky with city-lit clouds takes its place, which shows on every car without a single lamp.
-- By day (owner, 1 Jan: deep blue overhead, pale cyan at the horizon, realistic, never cartoonish) the painted DaySky pictures.
-- cinema also has `golden`: warm air while the sun is low (GOLDEN_MORNING, GOLDEN_EVENING), so day and night meet softly.
-- A value missing in a look keeps what the place has. Opposite sides share a picture, so which face is which can't go wrong. Clouds, moon, stars and petals: SkyController.
-- Both nights have the same ambient brightness, and bloom stays soft (owner: neon must not hurt the eyes).
local Lighting = game:GetService("Lighting")
local TweenService = game:GetService("TweenService")

local LookAssets = require(game:GetService("ReplicatedStorage").Shared.LookAssets)
local Settings = require(script.Parent.Parent.Settings)

local LookController = {}

local rgb = Color3.fromRGB
-- [TUNE]
local GOLDEN_MORNING, GOLDEN_EVENING = 7.3, 16.9 -- golden before / after these clock times, while it isn't night
local LOOKS = {
	classic = {
		day = {
			lighting = { Ambient = rgb(70, 70, 80), OutdoorAmbient = rgb(128, 128, 140), Brightness = 2, ExposureCompensation = 0, EnvironmentSpecularScale = 1, ColorShift_Top = rgb(0, 0, 0) },
			grade = { Saturation = 0, Contrast = 0, TintColor = rgb(255, 255, 255) },
			atmosphere = { Density = 0.3, Color = rgb(199, 199, 199), Decay = rgb(106, 112, 125), Haze = 0, Glare = 0 },
			bloom = { Intensity = 0.6, Size = 24, Threshold = 1.5 },
		},
		night = { -- Roblox dims ambient a lot at night; exposure 1 keeps streets readable
			lighting = { Ambient = rgb(125, 122, 150), OutdoorAmbient = rgb(135, 132, 165), Brightness = 2, ExposureCompensation = 1, EnvironmentSpecularScale = 1, ColorShift_Top = rgb(0, 0, 0) },
			grade = { Saturation = 0.15, Contrast = 0.05, TintColor = rgb(240, 235, 255) },
			atmosphere = { Density = 0.28, Color = rgb(110, 95, 160), Decay = rgb(60, 50, 105), Haze = 0.4, Glare = 0 },
			bloom = { Intensity = 0.45, Size = 20, Threshold = 1.4 },
		},
	},
	cinema = {
		day = {
			-- white sun, blue light from the sky in the shade: that difference is what makes a photo of a clear day
			lighting = { Ambient = rgb(64, 72, 88), OutdoorAmbient = rgb(112, 125, 148), Brightness = 2.6, ExposureCompensation = 0, EnvironmentSpecularScale = 1, EnvironmentDiffuseScale = 0.6, ShadowSoftness = 0.25, ColorShift_Top = rgb(8, 5, 0) },
			grade = { Saturation = 0.06, Contrast = 0.08, TintColor = rgb(255, 253, 249) },
			atmosphere = { Density = 0.3, Color = rgb(196, 214, 228), Decay = rgb(178, 200, 218), Haze = 0.8, Glare = 0.2 },
			bloom = { Intensity = 0.45, Size = 24, Threshold = 1.6 },
			rays = { Intensity = 0.05, Spread = 0.7 },
		},
		golden = {
			lighting = { Ambient = rgb(70, 68, 80), OutdoorAmbient = rgb(122, 114, 130), Brightness = 2.3, ExposureCompensation = 0.1, EnvironmentSpecularScale = 1, EnvironmentDiffuseScale = 0.6, ShadowSoftness = 0.35, ColorShift_Top = rgb(28, 14, 2) },
			grade = { Saturation = 0.08, Contrast = 0.08, TintColor = rgb(255, 248, 238) },
			atmosphere = { Density = 0.32, Color = rgb(224, 196, 172), Decay = rgb(168, 112, 92), Haze = 1.4, Glare = 0.35 },
			bloom = { Intensity = 0.5, Size = 24, Threshold = 1.5 },
			rays = { Intensity = 0.08, Spread = 0.8 },
		},
		night = {
			lighting = { Ambient = rgb(104, 130, 146), OutdoorAmbient = rgb(112, 141, 158), Brightness = 2, ExposureCompensation = 1, EnvironmentSpecularScale = 1, ColorShift_Top = rgb(12, 18, 38) },
			grade = { Saturation = 0.14, Contrast = 0.15, TintColor = rgb(246, 246, 255) },
			atmosphere = { Density = 0.3, Color = rgb(24, 26, 46), Decay = rgb(14, 9, 26), Haze = 0.7, Glare = 0 },
			bloom = { Intensity = 0.5, Size = 22, Threshold = 1.4 },
		},
	},
}

local function effect(class: string, name: string?): any
	local e = if name then Lighting:FindFirstChild(name) else Lighting:FindFirstChildOfClass(class)
	if not e then
		e = Instance.new(class)
		e.Name = name or class
		e.Parent = Lighting
	end
	return e
end

-- Rain: the same look with the colour taken out, soft shadows and wet air. The veil is thicker haze for the seconds in
-- which the sky picture changes, so the change can't be seen. Only WeatherController calls SetRain.
local VEIL = 11 -- s to close, then to open
local raining, veil = false, false
local rainLooks: { [any]: { rain: any, veil: any } } = {}
local function grey(c: Color3, to: Color3, part: number): Color3
	return c:Lerp(to, part)
end
local function rainLook(look: any, night: boolean): any
	local made = rainLooks[look]
	if not made then
		local l, g, a, b = look.lighting, look.grade, look.atmosphere, look.bloom
		local lighting = table.clone(l)
		lighting.Brightness = l.Brightness * (if night then 0.6 else 0.42)
		lighting.ShadowSoftness = 1
		lighting.ColorShift_Top = rgb(0, 0, 0)
		if not night then
			lighting.Ambient, lighting.OutdoorAmbient = grey(l.Ambient, rgb(84, 91, 101), 0.8), grey(l.OutdoorAmbient, rgb(124, 131, 141), 0.8)
		end
		local grade = { Saturation = g.Saturation - (if night then 0.06 else 0.16), Contrast = g.Contrast + 0.02, TintColor = grey(g.TintColor, rgb(238, 244, 252), 0.7) }
		local air = if night then rgb(76, 83, 98) else rgb(168, 177, 187) -- night: the grey of lit wet air, darker again now that the road has its own brightness
		local function atmosphere(density: number, haze: number)
			return { Density = density, Color = grey(a.Color, air, 0.9), Decay = grey(a.Decay, air:Lerp(Color3.new(), 0.15), 0.9), Haze = haze, Glare = 0 }
		end
		-- lamps glow wider in wet air
		local bloom = { Intensity = b.Intensity + (if night then 0.15 else 0), Size = b.Size + (if night then 10 else 0), Threshold = b.Threshold }
		made = { rain = { lighting = lighting, grade = grade, atmosphere = atmosphere(if night then 0.4 else 0.37, if night then 2.6 else 2), bloom = bloom },
			veil = { lighting = lighting, grade = grade, atmosphere = atmosphere(0.45, 10), bloom = bloom } }
		rainLooks[look] = made
	end
	return if veil then made.veil else made.rain
end

local SIDES = { "SkyboxBk", "SkyboxFt", "SkyboxLf", "SkyboxRt" }
local daySky: { [string]: string }? = nil -- the place's own sky
local function applySky(night: boolean)
	local a = LookAssets
	local cloudy = raining and a.RainSkySide ~= "" and a.RainSkyUp ~= ""
	local hasNight = a.NightSkySide ~= "" and a.NightSkyUp ~= "" and a.NightSkyDown ~= ""
	local hasDay = a.DaySkySide ~= "" and a.DaySkySide2 ~= "" and a.DaySkyUp ~= "" and a.DaySkyDown ~= ""
	if not hasNight and not hasDay and a.RainSkySide == "" then
		return
	end
	local sky = effect("Sky")
	if not daySky then
		daySky = { SkyboxUp = sky.SkyboxUp, SkyboxDn = sky.SkyboxDn }
		for _, face in SIDES do
			(daySky :: any)[face] = sky[face]
		end
	end
	sky.CelestialBodiesShown = not cloudy -- no sun, moon or stars through the clouds
	for face, picture in daySky :: any do
		sky[face] = if cloudy and face ~= "SkyboxDn" then (if face == "SkyboxUp" then a.RainSkyUp else a.RainSkySide)
			elseif not night then (if not hasDay then picture
				elseif face == "SkyboxUp" then a.DaySkyUp
				elseif face == "SkyboxDn" then a.DaySkyDown
				elseif face == "SkyboxLf" or face == "SkyboxRt" then a.DaySkySide2
				else a.DaySkySide)
			elseif not hasNight then picture
			elseif face == "SkyboxUp" then LookAssets.NightSkyUp
			elseif face == "SkyboxDn" then LookAssets.NightSkyDown
			elseif LookAssets.NightSkySide2 ~= "" and (face == "SkyboxLf" or face == "SkyboxRt") then LookAssets.NightSkySide2
			else LookAssets.NightSkySide
	end
end

local shown: any, settled = nil, 0

-- The look on screen and the os.clock() from which its values stand still (SkyController dims the sun under clouds then)
function LookController.Current(): (any, number)
	return shown, settled
end

local function apply(seconds: number)
	local set: any = if Settings.Get("CinemaLook") then LOOKS.cinema else LOOKS.classic
	local clock = Lighting.ClockTime
	local low = clock < GOLDEN_MORNING or clock > GOLDEN_EVENING
	local look = if workspace:GetAttribute("IsNight") then set.night elseif low and set.golden then set.golden else set.day
	if raining or veil then
		look = rainLook(look, workspace:GetAttribute("IsNight") == true)
	end
	if look == shown then
		return -- another setting changed
	end
	shown, settled = look, os.clock() + seconds + 0.1
	applySky(workspace:GetAttribute("IsNight") == true)
	local info = TweenInfo.new(seconds)
	TweenService:Create(Lighting, info, look.lighting):Play()
	TweenService:Create(effect("ColorCorrectionEffect", "NightGrade"), info, look.grade):Play()
	TweenService:Create(effect("Atmosphere"), info, look.atmosphere):Play()
	TweenService:Create(effect("BloomEffect"), info, look.bloom):Play()
	TweenService:Create(effect("SunRaysEffect"), info, look.rays or { Intensity = 0, Spread = 0.7 }):Play()
end

-- Clouds over (or the sky clears): haze closes, the sky changes behind it, haze opens. Yields until that is done.
function LookController.SetRain(on: boolean, atOnce: boolean?)
	if on == raining then
		return
	end
	if not atOnce then
		veil = true
		apply(VEIL)
		task.wait(VEIL + 0.2)
	end
	raining, veil = on, false
	applySky(workspace:GetAttribute("IsNight") == true)
	apply(if atOnce then 0.5 else VEIL)
end
function LookController.Cloudy(): boolean
	return raining
end

function LookController.Start()
	-- What only some looks set goes back to the place's own value in the others
	for _, name in { "EnvironmentDiffuseScale", "ShadowSoftness" } do
		local own = (Lighting :: any)[name]
		for _, set in LOOKS do
			for _, look in set :: any do
				if look.lighting[name] == nil then
					look.lighting[name] = own
				end
			end
		end
	end
	Settings.OnChanged(function(s)
		apply(0.5)
		effect("BloomEffect").Enabled = not s.LowEffects
		effect("SunRaysEffect").Enabled = false -- a white veil over the whole screen when you drive towards the sun (owner, 2027-01-02)
	end)
	workspace:GetAttributeChangedSignal("IsNight"):Connect(function()
		apply(4)
	end)
	Lighting:GetPropertyChangedSignal("ClockTime"):Connect(function()
		apply(20) -- does nothing unless morning or evening light begins or ends
	end)
end

return LookController

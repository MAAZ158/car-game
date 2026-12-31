-- Colours of light, air and picture on this screen, by day and by night. Two looks (setting CinemaLook, on by default):
--   cinema   teal shadows and haze at night, signs and lamps stay warm (owner's reference, 2026-12-30, softer than it)
--   classic  the violet night from before
-- The teal sits in the ambient light and the air, not in a tint over everything: only what no lamp reaches turns teal.
-- EnvironmentSpecularScale 1: glossy paint mirrors the sky (LookAssets). Outdoors that is the skybox, and Roblox's night sky is
-- nearly black: so at night a sky with city-lit clouds takes its place, which shows on every car without a single lamp.
-- Opposite sides share a picture, so which face is which can't go wrong. Clouds, moon, stars and petals: SkyController.
-- Both nights have the same ambient brightness, and bloom stays soft (owner: neon must not hurt the eyes).
local Lighting = game:GetService("Lighting")
local TweenService = game:GetService("TweenService")

local LookAssets = require(game:GetService("ReplicatedStorage").Shared.LookAssets)
local Settings = require(script.Parent.Parent.Settings)

local LookController = {}

local rgb = Color3.fromRGB
-- [TUNE]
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
			lighting = { Ambient = rgb(66, 71, 82), OutdoorAmbient = rgb(122, 129, 143), Brightness = 2.2, ExposureCompensation = 0, EnvironmentSpecularScale = 1, ColorShift_Top = rgb(0, 0, 0) },
			grade = { Saturation = -0.05, Contrast = 0.08, TintColor = rgb(255, 252, 247) },
			atmosphere = { Density = 0.32, Color = rgb(190, 200, 210), Decay = rgb(98, 112, 130), Haze = 0.3, Glare = 0 },
			bloom = { Intensity = 0.6, Size = 24, Threshold = 1.5 },
		},
		night = {
			lighting = { Ambient = rgb(104, 130, 146), OutdoorAmbient = rgb(112, 141, 158), Brightness = 2, ExposureCompensation = 1, EnvironmentSpecularScale = 1, ColorShift_Top = rgb(12, 18, 38) },
			grade = { Saturation = 0.14, Contrast = 0.15, TintColor = rgb(246, 246, 255) },
			atmosphere = { Density = 0.3, Color = rgb(40, 42, 70), Decay = rgb(24, 16, 40), Haze = 0.9, Glare = 0 },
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

local SIDES = { "SkyboxBk", "SkyboxFt", "SkyboxLf", "SkyboxRt" }
local daySky: { [string]: string }? = nil -- the place's own sky
local function applySky(night: boolean)
	if LookAssets.NightSkySide == "" or LookAssets.NightSkyUp == "" or LookAssets.NightSkyDown == "" then
		return
	end
	local sky = effect("Sky")
	if not daySky then
		daySky = { SkyboxUp = sky.SkyboxUp, SkyboxDn = sky.SkyboxDn }
		for _, face in SIDES do
			(daySky :: any)[face] = sky[face]
		end
	end
	for face, picture in daySky :: any do
		sky[face] = if not night then picture
			elseif face == "SkyboxUp" then LookAssets.NightSkyUp
			elseif face == "SkyboxDn" then LookAssets.NightSkyDown
			elseif LookAssets.NightSkySide2 ~= "" and (face == "SkyboxLf" or face == "SkyboxRt") then LookAssets.NightSkySide2
			else LookAssets.NightSkySide
	end
end

local shown: any = nil
local function apply(seconds: number)
	local look = (if Settings.Get("CinemaLook") then LOOKS.cinema else LOOKS.classic)[if workspace:GetAttribute("IsNight") then "night" else "day"]
	if look == shown then
		return -- another setting changed
	end
	shown = look
	applySky(workspace:GetAttribute("IsNight") == true)
	local info = TweenInfo.new(seconds)
	TweenService:Create(Lighting, info, look.lighting):Play()
	TweenService:Create(effect("ColorCorrectionEffect", "NightGrade"), info, look.grade):Play()
	TweenService:Create(effect("Atmosphere"), info, look.atmosphere):Play()
	TweenService:Create(effect("BloomEffect"), info, look.bloom):Play()
end

function LookController.Start()
	Settings.OnChanged(function(s)
		apply(0.5)
		effect("BloomEffect").Enabled = not s.LowEffects
	end)
	workspace:GetAttributeChangedSignal("IsNight"):Connect(function()
		apply(4)
	end)
end

return LookController

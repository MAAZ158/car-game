-- Day-night cycle. Drives Lighting.ClockTime and the night colour grade (Lighting replicates to clients),
-- and sets workspace attribute IsNight so clients can switch neon signs, streetlights and headlights.
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Config = require(ReplicatedStorage.Shared.Config)

local LightingService = {}

local START_CLOCK = 14
local elapsed = 0
local clockOffset = 0

local function getGrade()
	local grade = Lighting:FindFirstChild("NightGrade") or Instance.new("ColorCorrectionEffect")
	grade.Name = "NightGrade"
	grade.Parent = Lighting
	local atmosphere = Lighting:FindFirstChildOfClass("Atmosphere") or Instance.new("Atmosphere")
	atmosphere.Parent = Lighting
	local bloom = Lighting:FindFirstChildOfClass("BloomEffect") or Instance.new("BloomEffect")
	bloom.Parent = Lighting
	return grade, atmosphere, bloom
end

local LOOKS = {
	day = {
		lighting = { Ambient = Color3.fromRGB(70, 70, 80), OutdoorAmbient = Color3.fromRGB(128, 128, 140), Brightness = 2,
			ExposureCompensation = 0 },
		grade = { Saturation = 0, Contrast = 0, TintColor = Color3.fromRGB(255, 255, 255) },
		atmosphere = { Density = 0.3, Color = Color3.fromRGB(199, 199, 199), Decay = Color3.fromRGB(106, 112, 125), Haze = 0, Glare = 0 },
		bloom = { Intensity = 0.6, Size = 24, Threshold = 1.5 },
	},
	night = {
		-- Playtest v2: brighter base so roads/buildings read at night; softer bloom so neon doesn't sting.
		lighting = { Ambient = Color3.fromRGB(125, 122, 150), OutdoorAmbient = Color3.fromRGB(135, 132, 165), Brightness = 2,
			ExposureCompensation = 1 }, -- Roblox dims ambient a lot at night; exposure 1 keeps streets readable
		grade = { Saturation = 0.15, Contrast = 0.05, TintColor = Color3.fromRGB(240, 235, 255) },
		atmosphere = { Density = 0.28, Color = Color3.fromRGB(110, 95, 160), Decay = Color3.fromRGB(60, 50, 105), Haze = 0.4, Glare = 0 },
		bloom = { Intensity = 0.45, Size = 20, Threshold = 1.4 },
	},
}

local function isNight(clock: number): boolean
	return clock >= Config.DayNight.NightStart or clock < Config.DayNight.NightEnd
end

local function applyLook(night: boolean, instant: boolean)
	local look = night and LOOKS.night or LOOKS.day
	local grade, atmosphere, bloom = getGrade()
	local info = TweenInfo.new(instant and 0 or 4)
	TweenService:Create(Lighting, info, look.lighting):Play()
	TweenService:Create(grade, info, look.grade):Play()
	TweenService:Create(atmosphere, info, look.atmosphere):Play()
	TweenService:Create(bloom, info, look.bloom):Play()
	workspace:SetAttribute("IsNight", night)
end

-- For tests: jump the cycle to a given ClockTime (0-24).
function LightingService.SetClock(clock: number)
	local cycleSeconds = Config.DayNight.CycleMinutes * 60
	clockOffset = clock - (START_CLOCK + elapsed / cycleSeconds * 24)
end

function LightingService.Init()
	local night = isNight(START_CLOCK)
	applyLook(night, true)
	local acc = 0
	RunService.Heartbeat:Connect(function(dt)
		elapsed += dt
		acc += dt
		if acc < 0.25 then -- update 4x a second; plenty for a 20-minute day
			return
		end
		acc = 0
		local cycleSeconds = Config.DayNight.CycleMinutes * 60
		local clock = (START_CLOCK + elapsed / cycleSeconds * 24 + clockOffset) % 24
		Lighting.ClockTime = clock
		local nowNight = isNight(clock)
		if nowNight ~= night then
			night = nowNight
			applyLook(night, false)
		end
	end)
end

return LightingService

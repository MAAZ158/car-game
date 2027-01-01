-- Day-night cycle. Drives Lighting.ClockTime and sets workspace attribute IsNight, so clients can switch neon signs,
-- streetlights, headlights and the colours of the light (LookController: each player can choose the look).
-- Also the weather: workspace attribute Raining, one shower per night and per day (Config.DayNight.RainShare); what it looks
-- like is WeatherController's. It never changes how a car drives (owner, 2 Jan).
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config)

local LightingService = {}

local START_CLOCK = 14
local elapsed = 0
local clockOffset = 0

local function isNight(clock: number): boolean
	return clock >= Config.DayNight.NightStart or clock < Config.DayNight.NightEnd
end

-- The shower of the running night or day, in hours of the game clock since it began
local rainFrom, rainTo = 0, 0
local forced: boolean? = nil
local random = Random.new()
local function lengthOf(night: boolean): number
	local c = Config.DayNight
	return if night then 24 - c.NightStart + c.NightEnd else c.NightStart - c.NightEnd
end
local function pickRain(night: boolean)
	local length = lengthOf(night)
	local long = length * Config.DayNight.RainShare
	rainFrom = random:NextNumber(0, length - long)
	rainTo = rainFrom + long
end

-- For tests and the dev panel: true = rain now, false = dry, nil = as planned.
function LightingService.SetRain(on: boolean?)
	forced = on
end

-- For tests: jump the cycle to a given ClockTime (0-24).
function LightingService.SetClock(clock: number)
	local cycleSeconds = Config.DayNight.CycleMinutes * 60
	clockOffset = clock - (START_CLOCK + elapsed / cycleSeconds * 24)
end

function LightingService.Init()
	local night = isNight(START_CLOCK)
	workspace:SetAttribute("IsNight", night)
	workspace:SetAttribute("Raining", false)
	pickRain(night)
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
			workspace:SetAttribute("IsNight", night)
			pickRain(night)
		end
		local hours = (clock - (if night then Config.DayNight.NightStart else Config.DayNight.NightEnd)) % 24
		local rain = if forced ~= nil then forced else hours >= rainFrom and hours < rainTo
		if rain ~= workspace:GetAttribute("Raining") then
			workspace:SetAttribute("Raining", rain)
		end
	end)
end

return LightingService

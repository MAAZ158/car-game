-- Day-night cycle. Drives Lighting.ClockTime and sets workspace attribute IsNight, so clients can switch neon signs,
-- streetlights, headlights and the colours of the light (LookController: each player can choose the look).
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

-- For tests: jump the cycle to a given ClockTime (0-24).
function LightingService.SetClock(clock: number)
	local cycleSeconds = Config.DayNight.CycleMinutes * 60
	clockOffset = clock - (START_CLOCK + elapsed / cycleSeconds * 24)
end

function LightingService.Init()
	local night = isNight(START_CLOCK)
	workspace:SetAttribute("IsNight", night)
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
		end
	end)
end

return LightingService

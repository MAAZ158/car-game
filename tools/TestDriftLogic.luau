--!nocheck
-- Self-check for src/shared/DriftLogic.luau. Run in Studio: require a clone of ServerStorage.Tools.TestDriftLogic.
-- Simulates 60 FPS with the real Config.Drift values and checks the boost timing rules.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Config = require(ReplicatedStorage.Shared.Config)
local DriftLogic = require(ReplicatedStorage.Shared.DriftLogic)

local cfg = Config.Drift
local DT = 1 / 60
local FAST, SLIP = cfg.MinSpeed + 20, cfg.MinSlipAngle + 10

local function run(logic, seconds, held, speed, slip)
	local boostFrames = 0
	for _ = 1, math.round(seconds / DT) do
		if logic:Update(DT, held, speed, slip) then
			boostFrames += 1
		end
	end
	return boostFrames * DT
end

-- 1. Drifting just under MinDriftTime gives no boost.
local l = DriftLogic.new(cfg)
assert(run(l, cfg.MinDriftTime - 0.1, true, FAST, SLIP) == 0, "boost came too early")

-- 2. Continuous drift: boost starts at MinDriftTime and lasts BoostDuration.
l = DriftLogic.new(cfg)
assert(run(l, cfg.MinDriftTime - DT, true, FAST, SLIP) == 0)
local boosted = run(l, cfg.BoostDuration + 0.5, true, FAST, SLIP)
assert(math.abs(boosted - cfg.BoostDuration) < 0.05, "boost lasted " .. boosted)

-- 3. Cooldown: drifting during the cooldown earns nothing; after it, a new drift works again.
assert(run(l, cfg.BoostCooldown - 0.6, true, FAST, SLIP) == 0, "boost during cooldown")
assert(l.driftTime == 0, "drift time counted during cooldown")
run(l, 0.2, false, FAST, SLIP)
assert(l.cooldownLeft == 0, "cooldown did not end")
assert(run(l, cfg.MinDriftTime + 0.1, true, FAST, SLIP) > 0, "no boost after cooldown")

-- 4. Too slow, too straight or button not held: never drifting; letting go resets progress.
l = DriftLogic.new(cfg)
assert(run(l, 5, true, cfg.MinSpeed - 1, SLIP) == 0, "boost below MinSpeed")
assert(run(l, 5, true, FAST, cfg.MinSlipAngle - 1) == 0, "boost below MinSlipAngle")
assert(run(l, 5, true, FAST, cfg.MaxSlipAngle + 1) == 0, "spin (above MaxSlipAngle) counted as drift")
assert(run(l, 5, false, FAST, SLIP) == 0, "boost without button")
run(l, cfg.MinDriftTime - 0.2, true, FAST, SLIP)
run(l, DT, false, FAST, SLIP)
assert(l.driftTime == 0, "releasing did not reset drift time")

-- 5. Speed retention: a powered real drift may lose at most (1 - SpeedRetention) per second; spins and lifting off get no floor.
l = DriftLogic.new(cfg)
local floor
for _ = 1, 120 do -- 2 s, car losing speed fast
	floor = l:SpeedFloor(DT, true, true, 10, SLIP)
end
assert(l:SpeedFloor(DT, true, true, 100, SLIP) == 100, "floor must follow the speed up")
for _ = 1, 120 do
	floor = l:SpeedFloor(DT, true, true, 50, SLIP)
end
assert(math.abs(floor - 100 * cfg.SpeedRetention ^ 2) < 0.5, "floor after 2 s: " .. tostring(floor))
assert(l:SpeedFloor(DT, true, true, 100, cfg.MaxSlipAngle + 1) == nil, "spin got a speed floor")
assert(l:SpeedFloor(DT, true, false, 100, SLIP) == nil, "no throttle got a speed floor")
assert(l:SpeedFloor(DT, false, true, 100, SLIP) == nil, "not held got a speed floor")

-- 6. Slip angle helper.
assert(math.abs(DriftLogic.SlipAngle(Vector3.new(0, 0, -1), Vector3.new(0, 0, -50))) < 0.01)
assert(math.abs(DriftLogic.SlipAngle(Vector3.new(0, 0, -1), Vector3.new(50, 0, -50)) - 45) < 0.01)
assert(DriftLogic.SlipAngle(Vector3.new(0, 0, -1), Vector3.new(0, 0, 0)) == 0)

return "DriftLogic: all checks passed"

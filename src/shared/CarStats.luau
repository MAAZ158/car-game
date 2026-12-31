-- Turns a CarCatalog car's stats into A-Chassis tune values. VehicleService stores the result as attributes on the
-- spawned car; the patched A-Chassis Tune (tools/BuildCars.luau) and DriftController read them.
local CarStats = {}

-- Engine power multiplier = ACCEL_K * Weight / Acceleration (more mass or a quicker 0-100 needs more torque).
-- Calibrated in playtest against measured 0-100 km/h times (see PROGRESS.md): 0.0016 gave times 10-11% under target
-- for both the slowest and the quickest car, so it was scaled by 0.895.
CarStats.ACCEL_K = 0.00143
-- Launch push (studs/s^2) for cars quicker than LAUNCH_FROM s: throttle ramp, gear changes and traction control cost the
-- quickest cars most (driving-13: Shiden with the Rengoku V12's numbers did 2.73-2.82 s for 2.5, rear grip 2 did not help;
-- 4 studs/s^2 made it 2.41-2.45, so about 0.085 s per 1; driving-16: K 8 -> 10, the Puroton itself did 2.76-2.81 for 2.6).
CarStats.LAUNCH_FROM, CarStats.LAUNCH_K = 2.9, 10

function CarStats.TuneValues(car)
	local steer = 16 + 1.2 * car.Handling -- outer wheel lock in degrees: Handling 5 = 22, 10 = 28
	return {
		TuneSpeedLimit = car.TopSpeed, -- km/h
		TuneWeight = car.Weight,
		TuneTorqueScale = CarStats.ACCEL_K * car.Weight / car.Acceleration,
		TuneLaunchPush = math.max(0, CarStats.LAUNCH_K * (CarStats.LAUNCH_FROM - car.Acceleration)), -- DriftController
		TuneSteerOuter = steer,
		TuneSteerInner = steer * 1.1,
		-- Tyre friction (Roblox caps it at 2). Rear a bit grippier than front so normal driving stays stable.
		TuneFrontGrip = 1.5 + 0.05 * car.Handling,
		TuneRearGrip = math.min(2, 1.7 + 0.03 * car.Handling),
		TuneBrakeForce = car.Weight * (0.9 + 0.1 * car.Braking), -- kgf; Braking 5 = 1.4 x weight (A-Chassis default ratio)
		-- Arcade handling (HandlingLogic): most sideways acceleration in studs/s^2 (at most 95: with the engine that stays under what
		-- ChaseService takes for a ram, HitJumpSpan), and the full drift angle in degrees.
		TuneTurnGrip = math.min(95, 60 + 3.5 * car.Handling), -- Handling 4 = 74, 9 = 91.5
		TuneDriftAngle = 28 + 2 * car.DriftAbility, -- 5 = 38, 8 = 44
		TuneDriftGrip = 0.75 - 0.03 * car.DriftAbility, -- rear grip multiplier while DRIFT is held: 5 = 0.6
	}
end

-- A CarCatalog car's top speed in studs/s (TopSpeed is km/h; 1 stud = 0.28 m in A-Chassis).
function CarStats.TopSpeedStuds(car): number
	return car.TopSpeed / 1.008
end

return CarStats

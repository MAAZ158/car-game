Task: driving-22
Branch: driving-hold (exists on origin; = night-sky + this change)
Status: OWNER (on the owner's laptop)

# The car stops in reverse and stays on a slope

Owner, 1 Jan: forwards the car stops when W is let go. In reverse it keeps going at the same speed, and on a slope it keeps rolling. "Make it so that the car stops at a slope." Skies and black paint are approved: don't touch them. Steering, drift and drift exit are final too.

## What is new (compiled, simulated, never run in Studio)
- `HandlingLogic.Rest`: no pedal = automatic braking in both directions (`CoastBrake`), and below 3 studs/s the car is held (`HoldBrake` in the chassis plus `HillHold`, a `LinearVelocity` on the driver's client) until a pedal is pressed or a hit makes it faster than 8.
- `VehicleService`: the parking brake of an empty car stays on lightly (35) when another driver is near. It was off then.

## Do
1. `game file.rbxl`, backup, Rojo for the local file only, merge `origin/driving-hold`. Keep local ids, TestSave, DataService. Never publish, upload nothing.
2. The Drive script in all car templates must contain `_Tune.CoastBrake` (`BuildCars` patch). If one lacks it, patch only that line.
3. Measure in Play with real keys, Kaze RS, Shiden and one SUV or heavy car:

| Check | Target |
|---|---|
| Reverse at full reverse speed, let S go | Brakes evenly, stands in about 1 to 2 s. **Before** the change: note the old value |
| Slope of 10, 20 and 30 degrees: drive up, let W go; drive down, let W go; reverse up and down, let S go | Stops and then moves less than 0.2 studs in 20 s. Nose up, nose down and across the slope |
| A real slope in the map (ramp or mountain road) | The same |
| Pull away from the hold: W uphill, S downhill, after 5 s standing | At once, no jerk, rolls back less than 1 stud |
| Get out on the slope; then another car drives past within 60 studs | The empty car stays |
| Forwards, flat: 143 to standing | About 3.5 s as before |
| Hit a held car and an empty parked car at 60 | Both are pushed away, nobody is stuck or launched; a chase ram still counts once |
| Drift and let Shift go; W to S and back; wall crash | As before |
| R (flip) and the pad's free cam while standing on a slope | Work |

4. If reverse still doesn't brake, the chassis ignores its brake in gear R: find the place in the Drive script where the wheel motors get their torque and let `brake` count there in reverse too (one small `swap` in `BuildCars`, and the same in the templates). If the car creeps on a slope, raise `HoldAccel` (45) first. Tune yourself, at most 60 minutes.

## Report
Table with before and after, changed numbers, what wasn't tested. `PROGRESS.md`, commit with `[task driving-22]`, push `driving-hold`. Then tell the owner in one line where a good slope is, so he can try it.

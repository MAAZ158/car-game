Task: driving-1
Branch: driving (exists on origin)
Status: READY

# New handling and drifting: check it in Studio, then let the owner drive

The code is on the branch (made from `cars-in-game`), compiled and simulated, never run in Studio. The owner's words: the steering is terrible, the car and its wheels must follow the key at once, Shift must drift properly, and after releasing drift the car must not hang sideways without catching speed. `PROGRESS.md` top entry and the header of `DriftController.luau` say how it works. Work only in CarGame_MapV2 (place 101347881120570), never the normal place.

## Steps
1. Ask whether the map work is finished and saved; don't start while it runs. Pull, serve this branch with Rojo (CLAUDE.md, "Rojo"). Check that `HandlingLogic` is in the place and `StarterPlayer.EnableMouseLockOption` is false.
2. **Read A-Chassis's own source** (`ServerStorage.ChassisSource`, `Drive` script) and answer:
   - Does it read `SteerSpeed`, `ReturnSpeed` and `MinSteer` from the Tune table on every tick? If it copies them once, the values set in `DriftController.startSession` come too late: then set them in `patchTune` in `tools/BuildCars.luau` instead (0.25, 0.3, 40; the replaced lines are there) and rebuild all cars, backup first.
   - Is there a stability control (ESC) or traction control that brakes or cuts power while the car slides on purpose? If so, make it stand down while `session.handling.mode` is not `"grip"`, the smallest way that works. Say what you did.
   - Is `Values.SteerC` -1..1 at every speed? Touch screens use it.
3. Solo playtest, `TestSave = true` set locally and never committed. **Real keys**, level road, cars Kaze RS, Kuro Ryu, Shiden. Log per physics step: mode, turn rate, slip, speed (`DriftController._State()`), and the angle of a front wheel.

| Test | Target |
|---|---|
| W + D at 50, 100 and top speed | Turn rate at 90 % within 0.2 s of the key, straight within 0.25 s of letting go; front wheels at their lock within 0.12 s |
| W + D from standstill, and S + D backwards | Drives off, no jam, reversing turns the right way |
| W + Shift + D for 2 s at 50 and 100 | Slip over 15 degrees within 0.35 s, steady at 35 to 50, no spin, boost after 1 s |
| Release Shift, keep W, no steering | Slip under 5 degrees within 0.6 s; lowest speed in the next 2 s at least 90 % of the speed at release |
| Drift right, then hold A | Swaps to a left drift within 0.8 s, no spin |
| Shift pressed before the turn, and tapped 10 times quickly | Reacts every time, camera never locks |
| Full lock at top speed; a 13 % slope; over a crest | No flip, no wobble, no pull in the air |
| Into a wall at 60; two-player T-bone at 60 | It stays a crash, not steered away |
| **Ram check:** biggest flat change of velocity within 0.1 s while turning, drifting and leaving a drift | Under 9.5. ChaseService takes 10 for a ram. If higher: lower `ExitForce`, then `ExitAccel`, then `DriftForce` |
| Phone simulator: steer and DRIFT button | Same behaviour |

4. A target missed: tune only `Config.Handling`, at most 3 rounds. If it wobbles left and right, lower `TurnSnap` first. A plain bug in the code: fix it. If a target still fails, stop and report the numbers.
5. Run `TestDriftLogic` and `CarImpact.Check()`.
6. Then ask your user whether to publish CarGame_MapV2 with the test save on, so that the owner can drive online. Only on his yes: check `DataService.TestSave` in a playtest, publish only that place, close its old servers. Afterwards `TestSave` off again.

## Limits
- Don't change car stats (the owner is sending new speeds and accelerations), crashes, lights, sounds or the map.
- Don't merge. Stop after 40 minutes with what you have.

## Report
The table with measured numbers per car, the answers from step 2, every value or line you changed.

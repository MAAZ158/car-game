Task: driving-3
Branch: driving (exists on origin)
Status: READY

# Drift: tyres first, then the body, and round the corner at high speed

The owner drove it: handling is "really nice and responsive", leave it alone. The drift is not right yet: "the whole car is changing direction immediately, I just want the tyres to change direction when I click the left or right key", and at high speed "the car still continues in one direction". The new drift is on `origin/driving-drift`, simulated, never run in Studio (top entry of `PROGRESS.md`).

## Steps
1. **`driving-2` first:** its report isn't on GitHub. Commit what you have on `driving` (values changed, ram table, colours, city drive, whether the place was published) as `[task driving-2]`. What wasn't done there: colours and city drive still count, the ram test is replaced by the one below.
2. Ask whether map work is running or unsaved; wait if so. Merge `origin/driving-drift` into `driving`, serve it with Rojo (CLAUDE.md). `TestSave = true` only locally. Only CarGame_MapV2 (101347881120570) or your private copy.
3. Solo playtest, real keys, cars Kaze RS, Kuro Ryu, Shiden, level road, W held:

| Test | Target |
|---|---|
| Shift + D at 100 and top speed: front wheel angle | At its lock within 0.15 s, clearly visible from behind (at least 12 degrees) |
| Same: nose turned after 0.1 s / 0.25 s | At most 8 / 25 degrees |
| Same: slip | Over 15 degrees within 0.5 s, steady 35 to 50, no spin |
| **Direction of travel** turned after 2 s of Shift + D | At least 100 degrees at 100 studs/s, at least 70 at 200 |
| Release Shift, W held | Slip under 5 degrees within 0.7 s; the car goes on where the nose pointed (direction of travel turns towards the nose by at least half of the slip); speed at least 90 % |
| Right drift, then hold A | Left drift within 1.2 s, passes through straight, no snap |
| Drift on a 13 % slope and over a crest | No flip, no lift-off |
| Handling without Shift | Same numbers as in `driving-1` |

4. **Two players in a chase:** 10 rams on a moving, sometimes drifting car, half with about 150 ms lag: at least 9 counted, each once. Shiden: 10 drifts and 5 side swaps close past the chased car without touching: 0 counted.
5. Missed: tune only `DriftBuild` (0.35 to 0.7), `DriftTurn`, `DriftTurnFall`, `DriftForce`, `ExitTurn`, `WheelDriftSteer`; at most 3 rounds. Fix plain bugs. Then report.
6. Ask your user whether to publish CarGame_MapV2 with the test save on for the owner's drive. Only on his yes: check `DataService.TestSave` in a playtest, publish only that place, close its old servers. `TestSave` off afterwards.

## Limits
No car stats, no map, no merge into other branches. Stop after 40 minutes with what you have.

## Report
The tables with numbers per car, what you changed, and whether the place was published.

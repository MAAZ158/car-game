Task: driving-3
Branch: driving (exists on origin)
Status: OWNER (the owner does this one on his own laptop; on any other PC there is no new task)

# Drift: tyres first, then the body, and round the corner at high speed

The owner drove it: handling is "really nice and responsive", leave it alone. The drift is not right yet: "the whole car is changing direction immediately, I just want the tyres to change direction when I click the left or right key", and at high speed "the car still continues in one direction". The new drift is on `origin/driving-drift`, simulated, never run in Studio (top entry of `PROGRESS.md`).

## Steps
1. **Setup, once.** Check Roblox Studio, its MCP server and Rojo (`rokit.toml`); install what is missing. Work in a separate worktree of the repo for branch `driving`, so the car, prop and map folders stay as they are. **Work only in a local copy of the place** (a `.rbxl` file of CarGame_MapV2, opened from disk, never published): map work goes on in the real one. Serve with Rojo for that file only (CLAUDE.md, "Rojo"). Check that car meshes, `ServerStorage.CarMeshes` and `ReplicatedStorage.CarModels` load; missing ones: stop and report. `TestSave` works only in the real place, so spawn the test cars by script.
2. Fetch, and merge `origin/driving-drift` into `driving`.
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

4. **Two players in a chase** (Studio's local server with 2 players; if that is too slow on the laptop, leave it for the friend and say so): 10 rams on a moving, sometimes drifting car, half with about 150 ms lag: at least 9 counted, each once. Shiden: 10 drifts and 5 side swaps close past the chased car without touching: 0 counted.
5. Missed: tune only `DriftBuild` (0.35 to 0.7), `DriftTurn`, `DriftTurnFall`, `DriftForce`, `ExitTurn`, `WheelDriftSteer`; at most 3 rounds. Fix plain bugs. Then report.
6. Then let the owner drive in Studio himself (Play), and tune with him: he says what feels off, you change the numbers above, he drives again. **Don't publish:** the friend does that later in the real place.

## Limits
No car stats, no map, no merge into other branches. Before the owner drives, stop after 30 minutes with what you have.

## Report
The tables with numbers per car, what you changed.

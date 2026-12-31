Task: driving-13
Branch: car-speeds (exists on origin)
Status: OWNER (the owner does this one on his own laptop; on any other PC there is no new task)

# The owner tries his own car speeds and changes them

His top speeds and 0-100 times for all 20 cars are in `CarCatalog` on `car-speeds`. He wants to drive them himself and change what he doesn't like, before the friend puts them online.

## Set up (at most 25 minutes)
1. Push any local work on `driving-look-wip` first. Backup of `game file.rbxl`. Check out `car-speeds`, Rojo for the local file only (PlaceId 0). Never publish, upload nothing.
2. **Only on this laptop, never committed:**
   - `LookAssets.luau` from `origin/driving-look-wip`: the pictures on `car-speeds` belong to the friend's account and may not load here.
   - `Config.Dealership.TestSave = true`, so he owns every car. Don't use world spawns: they vanish after 120 s.
3. The place's cars are older than the code: make the `Drive` changes of `tools/BuildCars.luau` in the 18 cars (reverse from any gear if missing, and `local brake = math.max(_GBrake, _Tune.CoastBrake or 0)`), without rebuilding them. Check that rolling out from 140 takes about 3.5 s.
4. Puroton and Rengoku V12 aren't in this file. Leave them out of the garage here if they cause errors. To try their speeds, use the Shiden with their `TopSpeed`, `Acceleration` and `Weight` for that run (local only).

## Measure
Long flat plate made inside the playtest, real W: Kaze RS, Oni R, Hayate, Kitsune, Shiden, then the Shiden with the Rengoku's numbers. 0 to 99.2 studs/s, top speed, distance to it. Targets: 0-100 within 7 %, top speed within 2 %.

If a car misses:
- 0-100 a little off for all: `CarStats.ACCEL_K`.
- Quick cars spin their wheels or traction control cuts in: rear grip first (at most 2), then a push along the nose in `DriftController`, only with throttle, on the ground, not in a drift, below 100 km/h, only as much as is missing.
- Top speed not reached: gearing or redline in the `BuildCars` tune patch, for all cars alike (and in the cars of this file), then 0-100 again.

No other handling change. Then tell him he can drive.

## With the owner
He drives and says what to change, in his own words. Per round: change the numbers in `CarCatalog`, start a new playtest, tell him old and new number of the changed cars in one line. Keep the order of the classes (Stock < Street < Sport < Super < Hyper in top speed); if a wish breaks it, say so and do what he decides.
Ask him about one open point: the Shiden (3.0 s) loses the start against Kitsune, Kurokami (2.9) and Fujin (2.85), which cost less than half; 2.7 would fix it.

While he drives, watch for: going through a wall or rail at full speed, streets that load too late, a drift from full speed that ends in a spin.

## Finish, when he says "Approved"
Final table of all 20 cars (top speed, 0-100, measured where driven), what was calibrated, problems seen. `PROGRESS.md`, commit with `[task driving-13]` (without the local changes of step 2), push `car-speeds`. The friend's part comes after that (`tasks/driving-14.md`).

Task: driving-14
Branch: car-speeds (exists on origin)
Status: WAITING (after driving-13 on the owner's laptop; then copy to tasks/NEXT.md on main with Status: READY)

# The owner's speeds for all 20 cars: measure, calibrate, publish

For the friend's PC. The owner sent a top speed and a 0-100 km/h time for every car (31 Dec); they are in `CarCatalog` on `car-speeds` (= `driving-release` plus the numbers). Steering and drift are simulated up to 250 km/h, all checks pass. **Not run:** whether the engine really reaches them. Up to now nothing went above 210 km/h or below 3.2 s.

**The owner tested and tuned them on his laptop first (`driving-13`): take his final numbers from `CarCatalog` as they are, and his calibration as the starting point.**

## Steps
1. Ask your user: is the free cam's online test finished, no map task running? Place CarGame_MapV2 (101347881120570) only; **STOP if `PlaceId == 118121598057756`**. Backup, serve `car-speeds` for this place only, `TestSave` on (local, never committed).
2. **Measure** on a long flat plate made inside the playtest, real W, one car per class first: Kaze RS, Oni R, Hayate, Kitsune, Rengoku V12. 0 to 99.2 studs/s, and the top speed after it stops rising. Then the other 15.
   Targets: 0-100 within 7 %, top speed within 2 %, reached within a sensible run (Rengoku V12: under 3,000 studs).
3. **If a car misses:**
   - 0-100 a little off for all: `CarStats.ACCEL_K`.
   - Quick cars spin their wheels or traction control cuts in (likely below 3.0 s): first the rear grip (at most 2), then a launch push along the nose in `DriftController`, only with throttle, on the ground, not in a drift, below 100 km/h, only as much as is missing.
   - Top speed not reached: gearing or redline in the `BuildCars` tune patch, for all cars alike, then measure 0-100 again.
   No other handling change. At most 30 minutes for this step; report what still misses.
4. **At the new speeds:** Rengoku V12 and Kaze RS in the real city: brake from full speed, Elevated Ring at full speed, one drift from full speed, a rail at 45 degrees at full speed (doesn't climb or go through), wall at full speed (doesn't go through), roads and buildings loaded in time on Sakura Coast Highway. Gauges show the speed correctly above 210.
5. **Two players:** Rengoku V12 rams at about 200 studs/s: counts once; a hard drift exit at full speed next to another car counts as no ram.
6. Report to your user, get his yes, then publish as in `driving-12` (`TestSave` as he decided there). He drives the Kaze RS and the Rengoku V12 on the iPad.

## Report
A table with all 20 cars: target and measured 0-100 and top speed; what was changed; results of 4 and 5; fps at full speed. `PROGRESS.md`, commit with `[task driving-14]`, push `car-speeds`.

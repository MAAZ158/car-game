Task: driving-14
Branch: car-speeds (exists on origin)
Status: READY

# The owner's approved car speeds into the online game

For the friend's PC. The owner chose a top speed and a 0-100 time for all 20 cars, drove them on his laptop and approved them (31 Dec). Measured there: Kaze RS, Oni R, Hayate, Kitsune, Shiden, and the Shiden with the numbers of Rengoku V12 and Puroton; all within 7 % (0-100) and 2 % (top speed). `car-speeds` = your newest `driving-release` (free cam, no blur) + these numbers + a small launch push for cars quicker than 2.9 s (`CarStats.LAUNCH_K`). **The numbers in `CarCatalog` are final: calibrate, don't change them.**

## Steps
1. Ask your user: free cam work finished, no map task running? Place CarGame_MapV2 (101347881120570) only; **STOP if `PlaceId == 118121598057756`**. Backup, serve `car-speeds` for this place only, `TestSave` on (local, never committed).
2. **Measure** on a long flat test plate, real W: Rengoku V12, Puroton, Fujin (never measured themselves), Kaze RS as a cross-check. 0 to 99.2 studs/s and top speed. If one misses: `LAUNCH_K` or `ACCEL_K` only.
3. **Launch push:** Fujin and Rengoku V12: start and go straight into a drift, start on a slope, start in a curve. No jerk, no spin, no lifted nose.
4. **Full speed, 250 km/h, Rengoku V12:** wall head-on and rail at 45 degrees (not through, not over), one drift, Elevated Ring, Sakura Coast Highway (streets there in time).
5. **Two players:** ram in a chase at about 200 studs/s counts once; a launch or a hard drift exit next to another car counts as no ram.
6. Tell your user the result. On his yes publish 101347881120570 (`TestSave` as he decided in `driving-12`). He drives the Kaze RS and the Rengoku V12 on the iPad. If it's bad there, ask him, then go back to the version from before.

At most 45 minutes. If something fails and isn't fixed quickly, leave it and report; don't publish a version in which cars go through walls.

## Report
Measured numbers, a line for each point of 3 to 5, fps at full speed. `PROGRESS.md`, commit with `[task driving-14]`, push `car-speeds`. It then replaces `driving-release` as the newest version.

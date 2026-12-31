Task: driving-16
Branch: wall-crash (exists on origin)
Status: READY

# The owner's car speeds and wall crashes into the online game

For the friend's PC. Replaces `driving-14`. The owner drove and approved both on his laptop (31 Dec): top speed and 0-100 for all 20 cars, and the crashes into walls ("absolutely beautiful"). `wall-crash` = your newest version + speeds + crashes. **Final: the numbers in `CarCatalog` and how a crash looks and feels.** Calibrate and fix faults only. The car itself never changes visually in a crash.

## 1. Before
Ask your user: no map task running? Place CarGame_MapV2 (101347881120570) only; **STOP if `PlaceId == 118121598057756`**. Pull `wall-crash`, `servePlaceIds` for this place only, `TestSave` on (local, never committed). Backup `<date>_driving-16_before`.

## 2. Pictures (ask your user: 4 small ones, same account as always)
`Assets/Look/`: `Spark.png`, `Impact_Color.png`, `Impact_Normal.png`, `Impact_Rough.png` -> **image** ids into `Spark`, `ImpactColor`, `ImpactNormal`, `ImpactRough` in `LookAssets`. Never seen in the game so far: the mark lies flat on the wall, right way out, not flickering, gone after 40 s; sparks are warm streaks along their way (then maybe `SPARK_SIZE` back towards 0.22).

## 3. Speeds
Long flat test plate, real W: Rengoku V12, Puroton, Fujin (never measured themselves), Kaze RS as a cross-check. Targets: 0-100 within 7 %, top speed within 2 %. If one misses: `LAUNCH_K` or `ACCEL_K` only. Fujin and Rengoku V12 also: start straight into a drift, on a slope, in a curve: no jerk, no spin.

## 4. Crashes in the real city
| Check | Target |
|---|---|
| Rengoku V12 at full speed: wall, rail at 45 degrees | Not through, not over; one hit |
| No false hits | Kerb, slope, tunnel, garage door, parked car, dealership floor: nothing |
| **The frame of a hit at 200** | On the laptop 75-92 ms even with the effects off. Measure here with and without `WallCrashController`; report, fix only what comes from the effects |
| Settings | "Crash camera shake" and "Speed effects" really switch shake and blur off |

## 5. Two players
The other sees sparks, dust and chips. A ram in a chase at about 200 counts once; a wall crash, a launch or a drift exit next to another car counts as no ram.

## 6. Publish
Tell your user the result. On his yes publish 101347881120570 (`TestSave` as he decided in `driving-12`). iPad: Kaze RS and Rengoku V12, one hard wall crash, one scrape along a rail. If it's bad there, ask him, then go back to the version from before.

At most 60 minutes. Don't publish a version in which cars go through walls.

## Report
Measured numbers, a line per check, fps, a picture of the wall mark in `Assets/Previews/<date>_crash/`. `PROGRESS.md`, commit with `[task driving-16]`, push `wall-crash`. It is then the newest version.

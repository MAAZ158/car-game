Task: driving-15
Branch: wall-crash (exists on origin)
Status: OWNER (on the owner's laptop; `tasks/NEXT.md` on main belongs to the friend's `driving-14` meanwhile)

# Crashes into walls: test, tune, show the owner

The measure is `Assets/Look/KEYWORDS_CRASH.md` (his 10 keywords). New: `WallCrashController`, `CarDents`, 6 pictures. Compiled, **never run in Studio**: expect to fix things. `wall-crash` = `car-speeds` + this.

## Set up
1. `game file.rbxl`, backup, Rojo for the local file only. Never publish, upload nothing. Check out `wall-crash`; keep the local-only changes from `driving-13` (LookAssets ids that load here, TestSave, DataService). New keys in `LookAssets` that are empty switch that part off.
2. Owned cars, not world spawns (they vanish after 120 s).

## Test, in this order (real keys; `WallCrashController.Log` shows each hit)
| Check | Target |
|---|---|
| Wall head-on at 40, 100, 200 studs/s | One hit counted each time, none missed; bounces off a little (up to 16 studs/s), never up, never through; S works afterwards |
| Wall at 30 and 60 degrees, 100 studs/s | Slides on, turns a little when hit off-centre, no spin of more than about 45 degrees |
| Rail, scraping along at 60 to 120 | Steady sparks at the side that touches, backwards along the rail; a scrape is not a crash (no big shake) |
| No false hits | Hard braking, drift exit, kerb, jump and landing, 13 % slope, tunnel, other car, garage door: nothing |
| Sparks, dust, bits | Seen from the driver's view; dust in the wall's colour; bits land and disappear, never touch a car or a person |
| Shake and blur | Strong at 200, small at 40; over after 0.6 s; the camera is exactly where it was, no drift after ten crashes; nothing flashes; both settings switch them off |
| Dents | Here probably "no permission" for the meshes: then doors, lamps and trim near the hit shift slightly, nothing floats away or stays behind. If meshes do bend: `CarDents._State()` |
| Second player | Sees sparks, dust and bits of the other car's crash |
| Chase | A wall crash next to another car counts as no ram |
| Frame rate | Crash at 200 in the city at night: the frame of the hit under 25 ms, no hitch on getting in |

Fix what fails, tune the numbers at the top of the files. No change to handling, drift, speeds, `CrashController`. At most 45 minutes, then show the owner: 40, 100 and 200 into a wall, a scrape along a rail. He decides how strong: he hasn't said whether he wants it realistic or dramatic; it is set in between.

## Report
Each keyword yes or no with what is missing, the table with results, changed numbers. Pictures in `Assets/Previews/<date>_crash/`. `PROGRESS.md`; after his approval commit with `[task driving-15]` (without local-only changes), push `wall-crash`.

**Later on the friend's PC:** upload the 6 pictures, real dents (his account owns the car meshes), publish.

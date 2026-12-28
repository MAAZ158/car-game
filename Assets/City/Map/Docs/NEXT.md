# NEXT: Kita K3, finish the main streets: pavements, lines, crossings, lamps. About 25 minutes

Written by the owner's map Claude, 28 Dec 2026. K2 looks wonderful; all your corrections stay, the ones to the light too. You were right about the two main streets: they look empty and dark. This step finishes them and closes the ragged corner at the arcade. Plan: `Assets/Previews/2026-12-28_kita-k3-plan/plan.jpg`.

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; don't publish. **Never at the same time as a car task, and don't serve `map-v2` with Rojo.** First ask whether the place was saved after the phone test, and check that `TestSave` is off. Backup: `2026-12-28_K3_before.rbxm` (`City`). The step lowers a little ground under the pavements: also copy the terrain of x -2176 to -896, y -16 to 112, z -1152 to 0 to `ServerStorage.Kita_K3_Terrain_before` (`CopyRegion`, in pieces).

## Steps
1. `Data/kita_streets.json` as text into `ServerStorage.MapV2Data` as the StringValue **`KitaStreets`** (71,710 characters).
2. Run **`Tools/FinishKitaStreets.luau`** -> `City.Kita.Streets`. In my test: 1,922 plain parts, 658 of 658 lines, 77 of 77 lamps, nothing missing. Don't run the other Kita scripts.
3. Run `Tools/TagFarHide.luau` (now also the lines, 800).
4. Checks, save, log.

## What it builds
- Pavement 12 wide, 0.35 above the asphalt, light kerb: both sides of `kita_2`, `kita_3`, `kita_r1`, Kita's side of `kita_1`, `market_st`, `drift_loop` and `hanazono_rd`. It leaves lanes, tunnel, stairs and the dealership's front free.
- Middle and edge lines on the four streets of Kita; zebra crossings and stop lines at the big crossing, at the lantern stairs and at the alley.
- 77 double lamps, the same as in the lanes.

## Checks (only these)
1. **Look, day and night:** big crossing with the arcade, foot of the lantern stairs, mouths of the lanes and the tunnel. No gap, no flicker, no grass through the pavement, no ditch along the lawns.
2. **Heights:** the pavement follows the street; where another street or a lane joins there is no jump above 0.6.
3. **Doors:** ways that cross the pavement: no step above 1.25, nothing blocked. No lamp in front of a door, a lane or on a zebra crossing.
4. **Drive with Kaze:** `kita_2` and `kita_3` at 60, and at 45 with two wheels over the kerb: jolt below 2. Into three lanes and the tunnel.
5. **The dealership D20:** its way in is free.
6. **Frame rate** at night, level 21 and 3: big crossing, lookout to the west. The lamps must light warm, not white; too bright: lower only the new ones and tell me.
7. If you correct something, correct it in the script and tell me what.

**One small thing from your list, if it takes less than 10 minutes:** the bath house's invisible slope over the lockers: `Body` without collision and invisible boxes for walls, floor and tub, as you did with the fire tower. Otherwise leave it.

## Finish
The owner saves; no phone test. Pictures in `Assets/Previews/2026-12-28_kita-k3/`: big crossing with the arcade at night, lantern stairs from across the street, `kita_3` along its length by day, whole district from above. Log, one line in `MAP_WORKFLOW.md`, commit, push. Report.

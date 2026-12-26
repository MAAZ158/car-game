# NEXT: Midtown M2, the rest of the district, and four corrections in the city centre. About 45 minutes

Written by the owner's map Claude, 26 Dec 2026. The city centre is excellent, the phone test (Midtown and the ring ramps) was smooth. All your changes in `BuildMidtown.luau` are kept. Plan: `Assets/Previews/2026-12-26_midtown-m2-plan/Midtown_district_plan.jpg` (plain blocks).

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; don't publish. **Never at the same time as a car task, and don't serve `map-v2` with Rojo** (older `src/`). **First: is `TestSave` off again in the open place, and has the owner saved after that?** If not, do that first. Log the phone test: smooth, nothing to fix. Backup: `2026-12-26_M2_before.rbxm` (`City`).

## Steps
1. Upload `Mid_Slab.fbx` (branch `props`; its `Mid_Sheet` and `Room_Sheet` are the known files), id into `ImportMidKit.luau`, run it.
2. New `Data/midtown.json` into `MapV2Data.Midtown`, run **`BuildMidtown.luau`** (corrections below).
3. `Data/midtown_district.json` as text into a new StringValue `MapV2Data.MidtownDistrict`, run **`BuildMidtownDistrict.luau`**. **In this order:** on its first run it keeps the untouched ground of its box in `ServerStorage.MidtownDistrict_Terrain_before` (never delete it) and pastes it back at every rerun. If `BuildMidtown` changes terrain again later, delete that copy only after pasting it back.

## Corrections in `BuildMidtown`
- **Metro:** real stairs, 16 steps down to a landing with a closed shutter, 12 deep; the stone of the square is open there, two bollards keep cars out.
- **Pale stone** darker and warmer, for the night.
- **Lobbies** of Round, Slab, Step and Office hide far away and a warm block shows instead: same tag `GinRooms` and same client script as in Ginmon. Check that it handles them.
- `Mid_Round` (-52, 1128) and `Mid_Office` (-171, 1114), which stood 2.5 and 1.0 too high, moved to the district script, which sets the floor level with the pavement in front and cuts the ground inside.

## What the district script builds
81 buildings (25 Round, 23 Slab, 22 Office, 8 Step, exchange, gate tower, `Shin_ParkingGarage`), 6 shortcut lanes 28 wide with a mouth at both ends, the drive of the car park, 30 trees, 124 lamps. My test on the height data: nothing missing, tallest foundation 2.4, steepest lane 6.6 %. Not in my test: old raised earth, pavement, kerbs, street furniture.

## Fix what the reports list
As in M1: small things out of the mouths (originals into `ServerStorage.MidtownDistrict_Removed`), log each. A tower that the script leaves out because it would stand on a road, or a clash with a dealership (D22 at (121, 2771)), the tunnel ramp (x -70 to 330, z 1884 to 1996) or a road: write it down with position, don't solve it.

## Checks (only these)
1. **Lanes:** Kaze at 45 through all six, both ways, and through the gate tower; into the car park and up one floor. No jolt at mouths and corners, no hole beside the asphalt, nothing scraped.
2. **Ground:** no trench and no hole round the towers, none into the Ginmon tunnel; list floors more than 1 above or below the pavement in front. Look at the five worst.
3. **Metro stairs:** a player walks down and up again; no terrain shows in the shaft; a car can't drive in.
4. **Lobbies:** near they are furnished, far away warm; no visible jump in the light while driving down the boulevard.
5. **Frame rate at night**, Studio in front, level 3 and 21: boulevard (43 before at level 21) and the street in front of the gate tower. **Below 40 at level 21 or below 55 at level 3:** try, one after the other, `CastShadow` off for `Branches` and `Leaves` of the trees and for `Trim_Light` and `Rooms`; report the numbers with and without.
6. Pale stone at night under the boulevard's lamps: no longer white.
7. Light lines and lamps go on and off with the others.

## Phone test
As before: the owner saves; `TestSave = true` in the open place only, **check in a playtest that `DataService.TestSave` is true ($10,000,000, 17 cars)**; he publishes **CarGame_MapV2** and closes the old servers; afterwards `TestSave` off, save, don't publish. For him to try: one lap through the whole of Midtown, the gate tower, the car park, the metro stairs on foot.

## Finish
Pictures in `Assets/Previews/2026-12-26_midtown-m2/`: the district from above, by night from the expressway, the gate tower from the driver's view, a street with `Mid_Slab`, the metro stairs. Log, one line in `MAP_WORKFLOW.md`, commit, push. Report.

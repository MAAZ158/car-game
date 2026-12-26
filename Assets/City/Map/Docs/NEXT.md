# NEXT: Tekko Yard T2, refinery, oil tanks, truck depot and lorry park. About 35 minutes

Written by the owner's map Claude, 27 Dec 2026. Part 1 looks fantastic, the hall above all. All your changes in both scripts are kept.

## Before anything else
**The owner's phone test of part 1.** Ask him how it went and log it. If something was wrong there, fix that first and tell him. Then `TestSave` off, check it, he saves, no publishing.

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; don't publish. **Never at the same time as a car task, and don't serve `map-v2` with Rojo** (older `src/`). Backup: `2026-12-27_T2_before.rbxm` (`City`). Never delete `ServerStorage.Tekko_Terrain_before`.

## Your question about the white concrete: decided
Terrain `Concrete` stands nowhere else on the map but in 3 cells beside the mountain road at (3714, -2400) (noted when Ginmon was built). So the script now sets its colour to a worn, warm dark grey, (92, 86, 79). **Check once** that nothing else on the map changes: count `Concrete` cells outside Tekko Yard. If there are many, stop and say where. Feet and edges are a little darker, the steel coils no longer white.

## Steps
Run `Tools/BuildTekko.luau`; it now has **`PARTS = { 1, 2 }`**: part 1 again with the new colours and the other half of the rails, part 2 new. `Data/tekko.json` hasn't changed since T1. All models of part 2 are in the kit.
My test on the height data, part 2: 31 big pieces (16 oil tanks, 5 gas tanks, 3 refinery groups, 2 halls, workshop, chimney, silos, water tower, fuel stop), 25 lorries, 10 trees, 103 fence pieces, up to 84 lamps, two pipelines over the main street.

## Fix what the report lists
As in T1; originals into `ServerStorage.Tekko_Removed`, log each. A road or a spawn point (one at (-2419, 2927), one at (-3347, 2648)): keep it free, write it down if something stands there.

## Checks (only these)
1. Part 1 is as before: hall, lane, crossing. Ground by day and by night: worn and dark, no hard steps, not black.
2. **Drive** with Kaze at 45: main street under both pipelines, between the oil tanks, through the lorry park and round the fuel stop. No jolt, nothing invisible in the way; tanks and gas tanks have Hull collision: no wall in front of them.
3. **Level crossing:** rails through to the east side, flat.
4. **Workshop:** the car fits through each of the three doors and out again; furniture near, warm block far (`GinRooms`).
5. **Lorries:** wheels on the ground, none in another one, none on the street.
6. **Pipelines** meet, legs off the road, at least 30 free over the street.
7. **Frame rate at night**, Studio in front, level 3 and 21: main street in the middle, lorry park.
8. Lamps go on and off.

## Phone test
The owner saves; `TestSave = true` in the open place only, **check in a playtest that `DataService.TestSave` is true ($10,000,000, 18 cars)**; he publishes **CarGame_MapV2** and closes the old servers; afterwards `TestSave` off, save, don't publish. For him to try: weave between the oil tanks, the lorry park, the main street from end to end at night.

## Finish
Pictures in `Assets/Previews/2026-12-27_tekko-t2/`: from above by day (for the ground colour), refinery by night, between the oil tanks, lorry park with fuel stop, main street with pipelines. Log, one line in `MAP_WORKFLOW.md`, commit, push. Report.

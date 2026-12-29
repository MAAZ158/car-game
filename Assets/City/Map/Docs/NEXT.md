# NEXT: Sakura S2, step 1: the ground and the water of Lake Sakuya. About 20 minutes, no uploads

Written by the owner's map Claude, 29 Dec 2026. S1b is lovely; your corrections stay. New: `Docs/REALISM.md`, the owner's ten points for all map work. This task covers **3 weathering** (of the ground) and **5 water refraction**, and only the ground: no trees, no models. Plan: `Assets/Previews/2026-12-29_lake-plan/` (Blender pictures).

The lake is a perfect oval and only a block of water with no bed. It becomes a natural lake: bays, headlands, steep and flat banks, a bed down to 24 deep, islets, brooks.

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; don't publish. **Never at the same time as a car task, and don't serve `map-v2` with Rojo.** First ask whether the place was saved after the S1b phone test, and check that `TestSave` is off. Backup: `2026-12-29_S2a_before.rbxm` (`City`). The script keeps the old ground in `ServerStorage.Lake_Terrain_before`; never delete it.

## Steps
1. `Data/lake_ground_1.json` (169,240 characters) and `lake_ground_2.json` (7,599) as text into `ServerStorage.MapV2Data` as the StringValues **`LakeGround1`** and **`LakeGround2`**.
2. Look first: is anything standing inside the lake road (parts, trees, markers) that the new ground would bury or leave in the air? List it. A marker or a light post: move it to the new ground. Anything bigger: tell me before you go on.
3. Run `Tools/BuildLakeGround.luau`. In my test outside Studio: 57,220 columns, 39,568 with water. It writes with `WriteVoxelChannels` (ground and water share a cell, for a clean shore line), measures the visible surface and corrects itself in four passes.

## Checks (only these)
1. **Shape** from above against `Lake_map.jpg`: bays, big island in the south-west, three islets, river flows in from the north-west without a wall or step.
2. **Shore line**, close up in five places: water meets the ground cleanly, no floating water, no holes, no staircase of cells. The band just above the water is dark and wet, sand in flat bays, bare rock on steep banks.
3. **Water:** shallow edges clear enough to see the bed, dark over the deep. The settings hold for **all** water: look at the bay by the docks and the sea too. If they look worse there than before (old values: attribute `WaterBefore` on the kept folder), find a middle way by eye and tell me the numbers. Look again at graphics level 3: how does the water look on a phone?
4. **Brooks:** three; water lies in them, not above the banks. If it looks bad, leave them as damp ground and tell me.
5. **Lake road:** nothing changed under or beside it; drive it once at 60: jolt below 2.
6. **Swimming:** a player who falls in can swim and get out on the south shore.
7. **Frame rate** at level 21 and 3, from the south shore looking north.
8. If you correct something, correct it in the script and tell me what.

## Finish
The owner saves; no phone test yet (it comes with the forest). Pictures in `Assets/Previews/2026-12-29_lake-ground/`: from above, a flat bay and a rocky bank close up, south shore towards the island, the same at level 3. Log, one line in `MAP_WORKFLOW.md`, commit, push. Report.

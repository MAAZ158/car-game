# NEXT: Sakura S1, the Hanamori cherry forest. About 45 minutes

Written by the owner's map Claude, 29 Dec 2026. K3 is very good; all your corrections stay. Now the first nature area: a real cherry forest on both sides of `sf_1` and `sf_2`, south of the Sakura Coast Highway. The owner's one wish: **it must look like a forest that grew there, not like trees somebody placed.** So the positions are grown by a script (old trees first, young ones into the light, twins from one root, thin patches, clearings, a dark cedar stand). Please don't straighten, thin out evenly or line up anything. Plan: `Assets/Previews/2026-12-29_sakura-forest-plan/`.

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; don't publish. **Never at the same time as a car task, and don't serve `map-v2` with Rojo.** First ask whether the place was saved after K3, and check that `TestSave` is off. Backup: `2026-12-29_S1_before.rbxm` (`City`). The build script keeps the ground itself in `ServerStorage.HanamoriForest_Terrain_before`; don't delete it.

## 1. Uploads (from the account that owns the other map uploads)
From branch `props` (fetch first), folder `Assets/Props/`. Put the ids into `Tools/ImportForestKit.luau`.
- **9 pictures:** `Sakura_Petal/Export/Sakura_Petal`; `Sakura_Tree_B/Export/Sakura_B_Leaves_Pale` and `Sakura_B_Leaves_Soft` (new and paler, real blossom is nearly white); `Cedar_Tree/Export/Cedar_Bark`, `Cedar_Leaves`, each with `_Normal` and `_Rough`.
- **8 models (FBX):** `Sakura_Tree_B_V2`, `Sakura_Tree_B_V3`, `Sakura_Tree_B_V1_LOD`, `_V2_LOD`, `_V3_LOD`, `Cedar_Tree_V2_LOD`, `Zelkova_Tree_V1_LOD`, `Pine_Tree_V1_LOD`. The other pictures and `Sakura_Tree_B_V1` are up already, their ids are in the script.

## 2. Build
1. Check that no terrain on the map uses the material **`Salt`**; it becomes the fallen petals. If it is used somewhere, take another unused one in `BuildForest.luau` (`PETALS`) and tell me.
2. Run `Tools/ImportForestKit.luau` -> `ServerStorage.ForestKit`. Nothing may be left under "without id". Look at one of each: upright, foot at 0, leaves cut out cleanly, three blossom tints (`_T1` nearly white, `_T2` pale pink, `_T3` a little deeper). None may look candy pink.
3. `Data/hanamori_forest.json` as text into `ServerStorage.MapV2Data` as the StringValue **`HanamoriForest`** (123,864 characters).
4. Run `Tools/BuildForest.luau` -> `City.HanamoriForest`. In my test: 2,524 trees, 135 petal sources, about 23,300 ground cells, nothing missing. It leaves out trees where something stands and lists them: a few are fine, more than about 60 are not, then tell me where.
5. `Tools/ForestPetals.client.luau` into `ReplicatedStorage.MapV2Client` as a Script with `RunContext` = Client, like `FarHide`.
6. Don't run `TagFarHide.luau` for this; the forest has its own limits. I changed that script so that a later run leaves them alone.

## Checks (only these)
1. **Look, day and night:** from `sf_1` at (940, 4286) towards (1190, 4336), from the highway, on the trail near (1000, 4500), from above. Does it read as a forest? Report honestly what looks artificial, with a picture. By night the blossoms must not glow.
2. **Trees:** no trunk on a road, in a rail or in a building; none floating or with its root plate in the air on slopes; crowns don't hang into the lane lower than 14.
3. **Ground:** petals frayed, no squares and no straight edges; sand, asphalt and water unpainted.
4. **Hiding:** drive `sf_1` at 60: no visible popping in the first rows. If trees appear in view, raise the limits in `BuildForest.luau` and tell me.
5. **Drive with Kaze:** `sf_1` and `sf_2`, whole length, at 60: jolt below 2. A trunk stops the car, a sapling doesn't.
6. **Petals in the air:** a few, slow, only near the camera; on after driving away and back.
7. **Frame rate:** level 21 and 3, by day, at the point from check 1 and from the middle of the forest. Below 50 at level 3: first lower the inner limits (600 -> 450), then the first rows (1000 -> 750), and tell me the numbers.
8. If you correct something, correct it in the script and tell me what.

## Finish
The owner saves. Then a **phone test** (this is the most trees we ever had): `TestSave = true` in the open place only, check `DataService.TestSave` in a playtest, publish only CarGame_MapV2, close old servers; afterwards `TestSave` off, save, don't publish. Owner's or friend's click for every save and publish.
Pictures in `Assets/Previews/2026-12-29_sakura-forest/`: the road view of check 1 by day and night, the trail, a clearing, from above. Log, one line in `MAP_WORKFLOW.md`, commit, push. Report.

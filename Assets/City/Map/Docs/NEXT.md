# NEXT: Sakura S1, the Hanamori cherry forest, the cherry highway and the circle. About 60 minutes

**Changed on 29 Dec, evening (version 3). If you already started or built an earlier version: pull, upload what is new, load the JSON again and run the scripts again; `BuildForest` replaces its own work.**

Written by the owner's map Claude, 29 Dec 2026. K3 is very good; all your corrections stay. Now the first nature area: a real cherry forest on both sides of `sf_1` and `sf_2`, south of the Sakura Coast Highway. The owner's one wish: **it must look like a forest that grew there, not like trees somebody placed.** So the positions are grown by a script (old trees first, young ones into the light, twins from one root, thin patches, clearings, a dark cedar stand). Please don't straighten, thin out evenly or line up anything. Plan: `Assets/Previews/2026-12-29_sakura-forest-plan/`.

New since version 1, all the owner's wishes:
- **The clean look on every road of the region** (version 3; `Hanamori_forest_road.jpg`, `Sakura_forest_road_2.jpg`): the highway, `sf_1`, `sf_2` and `beach_rd` south of the highway get posts and chains instead of the grey rails, stone edge, warm grey road, petals along the edges, a thin middle line; `sf_1` and `sf_2` also hedges, azaleas and lanterns.
- **The Sakura Coast Highway from x 302 to 4402 as a cherry avenue** (`Sakura_highway.jpg`): big old trees on both sides bent over the road, black posts with chains, a low stone edge, a warm grey-beige road, petals along the edges, clipped hedges and azaleas, small paper lanterns. It must feel like driving through a tunnel of blossom.
- **The end of `sf_2` as a circle** (`Sakura_circle.jpg`): the old pad is replaced by a bigger one (radius 80) with an island and one very large old cherry tree, a straw rope, rocks, benches and soft light from below.

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; don't publish. **Never at the same time as a car task, and don't serve `map-v2` with Rojo.** First ask whether the place was saved after K3, and check that `TestSave` is off. Backup: `2026-12-29_S1_before.rbxm` (`City`). The build script keeps the ground itself in `ServerStorage.HanamoriForest_Terrain_before`; don't delete it.

## 1. Uploads (from the account that owns the other map uploads)
From branch `props` (fetch first), folder `Assets/Props/`. Put the ids into `Tools/ImportForestKit.luau`.
- **13 pictures:** `Sakura_Petal/Export/Sakura_Petal` and `Petal_Scatter` (fallen petals, for the road's edges); `Bush_Round/Export/Bush_Sheet_LightFlowers`, `Bush_Sheet_Normal`, `Bush_Sheet_Rough` (if the bushes' sheets are already up, take those ids); `Sakura_Tree_B/Export/Sakura_B_Leaves_Pale` and `Sakura_B_Leaves_Soft` (new and paler, real blossom is nearly white); `Cedar_Tree/Export/Cedar_Bark`, `Cedar_Leaves`, each with `_Normal` and `_Rough`.
- **11 models (FBX):** `Bush_Hedge_V1`, `Bush_Round`, `Bush_Azalea_V2`; `Sakura_Tree_B_V2`, `Sakura_Tree_B_V3`, `Sakura_Tree_B_V1_LOD`, `_V2_LOD`, `_V3_LOD`, `Cedar_Tree_V2_LOD`, `Zelkova_Tree_V1_LOD`, `Pine_Tree_V1_LOD`. The other pictures and `Sakura_Tree_B_V1` are up already, their ids are in the script.

## 2. Build
1. Check that no terrain on the map uses the material **`Salt`**; it becomes the fallen petals. If it is used somewhere, take another unused one in `BuildForest.luau` (`PETALS`) and tell me.
2. Run `Tools/ImportForestKit.luau` -> `ServerStorage.ForestKit`. Nothing may be left under "without id". Look at one of each: upright, foot at 0, leaves cut out cleanly, three blossom tints (`_T1` nearly white, `_T2` pale pink, `_T3` a little deeper). None may look candy pink.
3. `Data/hanamori_forest.json` as text into `ServerStorage.MapV2Data` as the StringValue **`HanamoriForest`** (154,895 characters).
4. Run `Tools/BuildForest.luau` -> `City.HanamoriForest`. In my test: 2,873 trees, 406 of them as near/far pairs, 206 petal sources, 277 bushes, 69 lanterns, nothing missing; circle: grade about 0.006. It leaves out trees where something stands and lists them: a few are fine, more than about 60 are not, then tell me where.
5. `Tools/ForestPetals.client.luau` and `Tools/TreeSwap.client.luau` into `ReplicatedStorage.MapV2Client` as Scripts with `RunContext` = Client, like `FarHide`. Install `FarHide.client.luau` again too (it now looks at 900 parts per step, because of the many posts). TreeSwap shows a roadside tree in full detail near the camera and its light model farther away.
6. What the script changes on things that stand there already: the `GuardRail` and `WallRail` parts of the highway (x 302 to 4402) and of everything south of it become **invisible but stay solid** (attribute `ForestRail`), the asphalt there gets the warm colour (old one in `ForestColor`), two rails of `sf_2` are shortened (`ForestCF`, `ForestSize`), the old `TurnaroundPad` moves to `ServerStorage.HanamoriForest_Removed`. Don't delete that folder. A later `BuildRoads` run would undo this; then run `BuildForest` again.
7. Don't run `TagFarHide.luau` for this; the forest has its own limits. I changed that script so that a later run leaves them alone.

## Checks (only these)
1. **Look, day and night:** from `sf_1` at (940, 4286) towards (1190, 4336), from the highway, on the trail near (1000, 4500), from above. Does it read as a forest? Report honestly what looks artificial, with a picture. By night the blossoms must not glow.
2. **Highway**, by day and night, from (2020, 4004) looking east and in a car from end to end: the crowns nearly meet over the road and no branch hangs lower than 14 over the lanes; posts and chains follow the edge with no holes except at the mouths; petals on the road don't flicker; the road's colour starts and ends cleanly; the dealerships D16, D17, D18 stay visible and free. Push a car against the chain at 40: it is held, as by the rail before.
   **All roads of the region:** no grey rail left anywhere, the corners at the mouths and the walls of `beach_rd` included; chains close at the joints and follow the curves; the stone edge has no gaps or steps in bends; no black patch of road between warm ones. The streets north of the highway stay as they are for now.
3. **Circle:** drive in at 50, two rounds, out again: jolt below 1; no old rail, no black pad, no grass through the disc; the ground meets the stone edge without a ditch. The car spawn point near (4175, 4386) is free. The big tree's trunk is solid, its crown clears a car.
4. **Trees:** no trunk on a road, in a rail or in a building; none floating or with its root plate in the air on slopes; crowns don't hang into the lane lower than 14.
5. **Ground:** petals frayed, no squares and no straight edges; sand, asphalt and water unpainted.
6. **Hiding:** drive `sf_1` at 60 and the highway at full speed: no visible popping in the first rows, no tree missing for a moment when it changes to full detail. If trees appear in view, raise the limits in `BuildForest.luau` and tell me.
7. **Drive with Kaze:** `sf_1` and `sf_2`, whole length, at 60: jolt below 2. A trunk stops the car, a sapling doesn't.
8. **Petals in the air:** a few, slow, only near the camera; on after driving away and back.
9. **Frame rate:** level 21 and 3, by day, at the point from check 1 (now with chains), from the middle of the forest and on the highway at (2020, 4004); on the highway also by night. Below 50 at level 3: first lower the inner limits (600 -> 450), then the first rows (1000 -> 750), then full detail (`SwapAt`), and tell me the numbers.
10. If you correct something, correct it in the script and tell me what.

## Finish
The owner saves. Then a **phone test** (this is the most trees we ever had): `TestSave = true` in the open place only, check `DataService.TestSave` in a playtest, publish only CarGame_MapV2, close old servers; afterwards `TestSave` off, save, don't publish. Owner's or friend's click for every save and publish.
Pictures in `Assets/Previews/2026-12-29_sakura-forest/`: the road view of check 1 by day and night, the trail, a clearing, the highway by day and night, the circle from the road and from above. Log, one line in `MAP_WORKFLOW.md`, commit, push. Report.

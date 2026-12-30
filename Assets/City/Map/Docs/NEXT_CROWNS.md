# WAITING: Sakura polish: new cherry crowns in both forests. About 35 minutes, most of it uploads

**Do not start this before the drift track is built, checked and saved.** Then this becomes the new `NEXT.md`.

Written by the owner's map Claude, 30 Dec 2026. You were right about the crowns: large flat sheets, white streaks from the side. New: small twigs in round clusters that point all ways, and a new blossom picture without the black twigs. For **all** cherry trees of Hanamori and Lake Sakuya, also the older kind (it had the same fault, laid like roof tiles). Covers points **1 instancing, 2 PBR, 4 ambient occlusion** of `Docs/REALISM.md`. Pictures: `Assets/Previews/2026-12-30_new-crowns/`.

All your corrections in the lake island stay (heights, stone posts, boats, gates, light on the water).

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; don't publish before the iPad test. **Never at the same time as a car task, and don't serve `map-v2` with Rojo.** Ask whether the place was saved after the drift track; `TestSave` is off. Backup: `<date>_Crowns_before.rbxm` (`City`) and one of `ServerStorage.ForestKit`. Never delete `ForestKit_Old`.

**Ask the owner or his friend for a yes before step 2.2:** it replaces about 4,900 trees.

## 1. Uploads (same account as the other map uploads)
Branch `props` (fetch first), `Assets/Props/`. Ids into `Tools/ImportCrowns.luau`.
- **4 pictures** from `Sakura_Blossom/Export` (not the files of the same name in `Sakura_Tree`): `Sakura_Blossom_Soft`, `_Pale`, `_Normal`, `_Rough`.
- **12 models:** `Sakura_Cloud/Export`: V1 to V3, each also `_LOD`; `Sakura_Fractal/Export`: V1 to V3, each also `_LOD` (**new files under the old names**, upload them again). In the script the `Sakura_Cloud` ones go behind `Sakura_Tree_B_...`, as written there.
- Not needed: the bark pictures (up already).

## 2. Build
1. `Tools/ImportCrowns.luau`: new trees into `ForestKit` under the old names, the old 36 models into `ForestKit_Old`. Then look at one near and one light tree of each kind: upright, foot at 0, blossoms cut out, both sides visible. Compare one old and one new side by side at crown height and send the picture.
2. `Tools/SwapCrowns.luau` (after the yes): exchanges every tree in place. Same foot, size, turn, lean, tint, distances and tags; no ground, no roads; the two forest builders needn't run. Trees whose new crown hangs lower than 14 over a road are turned on their foot. My trial with 800 models: no difference in place, size and tags, forward and back. `BACK = true` brings the old trees back.

## Checks (only these)
1. Report of the script: how many trees, how many turned, "still lower than 14" (should be 0). No old mesh left: a second run says 0 trees.
2. **Look, day and night,** from the same spots as before: lake road (picture 01 and 02 of `2026-12-30_lake-forest`), crown height (picture 10), the lawn (picture 01 of `lake-shore`), and the Hanamori highway. Are the sheets and white streaks gone? Too pink, too pale, too dark inside? Honest words and pictures.
3. **From far:** does the forest change visibly where near becomes light (about 210 to 290 studs)?
4. **Wind and glow** still work on the new trees; crowns don't come off the trunk.
5. **Kaze at 60** once round the lake and once along the Hanamori highway: nothing touches the roof.
6. **Frame rate, Studio in front,** level 21 and 3, by day: lake road, lawn, jetty (it had 53 before), Hanamori highway. The new trees have a little more triangles: near 7,000 to 8,400 instead of 5,600 to 7,300, light 1,700 to 2,300 instead of 1,200 to 1,600. Below 50 at level 3, or more than 5 less than before at level 21: first `SwapAt` 40 nearer, then the inner limit 520 -> 440, and tell me.
7. If you correct something, correct it in the script and tell me what.

## Finish
The owner or his friend saves. Then the **iPad test**: `TestSave = true` in the open place only, check `DataService.TestSave` in a playtest, publish only CarGame_MapV2, close old servers; round the lake, then along the Hanamori highway. Smooth? Afterwards `TestSave` off, save, don't publish. If somebody sees his own money or cars: stop.
Pictures in `Assets/Previews/<date>_new-crowns-built/`. Log, one line in `MAP_WORKFLOW.md`, commit, push. Report.

# NEXT: Sakura polish for all four sakura regions, in one go. About 60 minutes

Written by the owner's map Claude, 30 Dec 2026. The owner ordered it: "hanamuri then sakura polish". No stop in between, one report at the end.

Hanamori II is very good, thank you. Both corrections in `BuildHanamori2.luau` stay. This task mends what your reports called artificial. **No area is rebuilt**: the trees are exchanged in place, the rest is added by one script.

## The owner's ten points come first (`Docs/REALISM.md`)
**The report answers each one with yes or no, a number or a picture.**

| # | Point | What changes now | How you check it |
|---|---|---|---|
| 1 | Instancing | 12 tree models replace 12, 2 new tufts | Count of different MeshIds before and after |
| 2 | PBR materials | Pale stone bed in the basins | Close-up at a basin |
| 3 | Weathering | Lawns with drifts of longer grass and flowers | Lawn beside a road |
| 4 | Ambient occlusion | Contact shadows under all roadside trees, the old ones 1.3 times as wide | Trunk on a lawn, forest and lake |
| 5 | Water refraction | Basins 1.5 deep instead of 3 | The bed is seen in the middle, too |
| 6 | Caustics | Tiles of 5 instead of 8, fading towards shore and net edge | From above: no hard squares |
| 7 | Subsurface scattering | Unchanged (`LakeLife`, attribute `Glow`) | **One picture with and one without `Glow`**, same place, towards the sun |
| 8 | Wind | Unchanged | Crowns still move after the exchange |
| 9 | Volumetric light | Sun shafts twice as strong, more spray | Shafts between the trees, spray at a fall |
| 10 | Global illumination | Bounce light twice as strong; blossom follows the night light | Under a crown by day, a road at night |

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; don't publish before the iPad test. **Never at the same time as a car task, and don't serve `map-v2` with Rojo.** Ask whether the place was saved after Hanamori II; `TestSave` is off. Backup: `<date>_SakuraPolish_before.rbxm` (`City` and `ServerStorage.ForestKit`). Never delete `ForestKit_Old`, `ForestKit_Old2`, `SakuraPolish_Removed`, `SakuraPolish_Terrain_before`.

**Step 2 replaces about 8,000 tree models. Ask the person at the PC for a yes before it, once.** `BACK = true` in `SwapCrowns2.luau` brings the old trees back.

## 1. Upload (same account as the other map uploads): 14 models, no pictures
Branch `props` (fetch first), ids into the top of `Tools/ImportCrowns2.luau`:
- `Assets/Props/Sakura_Cloud/Export`: 6 FBX, `Assets/Props/Sakura_Fractal/Export`: 6 FBX. **Same names as on 29 Dec, new content: upload them again, don't reuse the old ids.**
- `Assets/Props/Meadow_Tuft/Export`: `Meadow_Tuft_V1.fbx`, `Meadow_Tuft_V2.fbx`

## 2. Run in edit mode, in this order
1. `ImportCrowns2.luau`: new trees and tufts into `ForestKit`, the trees of 29 Dec into `ForestKit_Old2` (36 models).
2. `SwapCrowns2.luau`: every cherry tree in place. New: a tree that was widened (up to 1.6 times) also gets a higher crown, so the twigs are no longer pulled into long smears.
3. `SakuraPolish.luau` -> `City.SakuraPolish`. My dry run for Hanamori II alone: 14 trees at the lookout put aside, 8 made smaller, 239 columns of the basins raised, all eight 1.4 to 1.5 deep, 380 tufts. On the whole map up to 2,200 tufts.
4. Scripts for the players' screens in `ReplicatedStorage.MapV2Client`: new text for **`LakeLife`** and **`ForestLight`**, and the new **`BlossomNight`** (Script, `RunContext` Client).

**Look at the reports first.** A basin "DRY", fewer than 5,000 trees exchanged, or no trees put aside at the lookout: don't delete anything, tell me.

## Checks (only these)
1. **Crowns close up by day**, same places as `2026-12-30_hanamori-2/03` and `/17` and one widened tree on the Hanamori highway: are the bright streaks and smears gone or fewer? Pictures beside the old ones.
2. **Lanes:** nothing lower than 14 over a coloured road (the report of `SwapCrowns2` says it); drive 1 minute through the forest with Kaze.
3. **Night**, same place as `2026-12-30_hanamori-2/04`: crowns softly pink-white, neither violet nor glaring. Too dark or still violet: change the attribute `Night` of `BlossomNight` while playing, then write the value into the script and tell me. Also run the clock from 17 to 20: no visible jumps, no stutter while the colours change.
4. **Lookout:** view over the blossom from its south edge, day and night. If a tree still stands in it, tell me which.
5. **Basins** from above and from the side: bed visible, no hard squares, falls still end at the water, no water beside a rim. The lake and the pond, too: the net fades out softly.
6. **Lawns:** tufts stand on the grass, none on a road, path or stairs, none floating. Honest words on how they look: too many, too few, too large?
7. **Lanterns** round, light at night, rings in place.
8. **Frame rate, Studio in front,** level 21 and 3, before and after at the same places: lowest bend (4200, -1400), lookout, highway (4445, -1700), lake shore road, Hanamori forest. Below 50 at level 3: first `TUFTS_MOST` 2200 -> 1200, then the caustics tiles in `LakeLife` 120 / 40 -> 70 / 24, then shafts.
9. Open from before, on foot: the trails to the glade and round the pond.
10. If you correct something, correct it in the script and tell me what.

## Finish
The owner's friend saves. Then the **iPad test**: `TestSave = true` in the open place only, check `DataService.TestSave` in a playtest, publish only CarGame_MapV2, close old servers; one drive through all four regions by day and by night, stop at the lookout and at a basin. Afterwards `TestSave` off, save, don't publish. If somebody sees his own money or cars: stop.
Pictures in `Assets/Previews/<date>_sakura-polish/`, best as before/after from the same spot. Log, one line in `MAP_WORKFLOW.md`, commit, push. Report with the table of the ten points.

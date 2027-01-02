# DONE on 2 Jan 2027, kept for reference: Beach: an edge in the sea for cars, then save and publish. About 20 minutes, all in the background

Written by the owner's map Claude, 2 Jan 2027, 04:00 (Karachi). Very good work; finding the tyre script's soft sand was important, and all your corrections stay. Answers to your three points:
1. **Floating cars:** an invisible edge where the sea is 2 deep (`FinishBeach.luau`). No game code.
2. **Slow loose sand:** the owner decides. Leave it for now.
3. **`Coast_Leaf_Rough`:** `Matt_75` stays.

Rules as in `NEXT_BEACH_1.md` and `CLAUDE.md` (Map v2): the PC stays free, nothing waits for Studio in front. Backup `<date>_SeaEdge_before.rbxm` (`City.Beach`).

## Steps
1. `FinishBeach.luau` in edit mode. Say its whole line; the sea should be about 1.5 to 2.6 deep along the edge.
2. Drive into the sea in both bays and beside the middle rock at 35, 80 and 150, straight and slanting: does the car stop with its wheels on the ground, and get out with S by itself? Does it ever jump over? Then `TOP` 1.2 -> 3. Can a person swim out and come back?
3. **Grey boxes instead of pines and grass:** look for the reason without a picture. In a playtest beside a pine and a tuft: does `ContentProvider:GetAssetFetchStatus` give `Success` for the `MeshId` and each picture of `Needles`, `Trunk`, `Card`, `Grass`? Are the ids those of **images, not of decals** (you found that trap with the leaves)? Does `workspace.MountainTrees` hold near trees of `Coast_Pine_V1` to `_V3` there, with their store filled (`Ready`)? Fix what you find.
4. Boulder at (-1815, 4448): free of the way now?

**The ten points:** only 2 (materials of pines and grass) can change; the others "unchanged".

## Finish
The owner's friend **saves by hand, publishes only CarGame_MapV2 and closes all old servers.** `TestSave` as before. Then the owner looks at the beach, the mountain trees and the leaves on his laptop and the iPad. Log, one line in `MAP_WORKFLOW.md`, commit, push.

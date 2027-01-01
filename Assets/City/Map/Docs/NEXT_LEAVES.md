# DONE on 2 Jan 2027, kept for reference: White leaves towards the sun, then publish. About 25 minutes

Written by the owner's map Claude, 1 Jan 2027, 22:40 (Riyadh). Very good work on the mini map and the sun rays; the rays were my mistake, no new `SunRaysEffect` from me. Your decision about `Matt`: a grey in between, as you suggested.

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; no Rojo with `map-v2`; not at the same time as a car task (the rain is one). Backup `<date>_Leaves_before.rbxm` (`TreeKit`, `MountainKit`).

## 1. Don't lose your own work
`MapController` (small mini map, +21 %) and `SettingsController` (sun rays off) are, by your log, **not committed**. Commit both to the game's own branch, not to `map-v2`, before anybody pulls or starts the rain task. If that has happened since: say so.

## 2. Leaves
1. Branch `props`, `Assets/Props/Forest_Far/Export`: upload `Matt_65.png`, `Matt_75.png`, `Matt_85.png`.
2. `CalmLeaves.luau` with each id in turn, in edit mode, same camera: near K2 as in your picture of the veil, sun about 15 degrees and in front; and noon at the place with the blue sheen. Six pictures plus the two with the present state.
3. Take the one with the least white that has no blue sheen at noon. Between two equals: the more matt one. None good: `UNDO`, and tell me; then I make new leaf normals.
4. Playtest there once: near and far trees still match in colour, day and night?

**The ten points:** only 2 (PBR materials) and 7 (light through the leaves) can change; say how they look. The others: unchanged.

## 3. Publish
The owner's friend saves, publishes CarGame_MapV2 and **closes all old servers**. Then the owner drives the mountain road, Kirigaoka and Bamboo Lane on his laptop and the iPad.
Log, pictures, one line in `MAP_WORKFLOW.md`, commit, push.

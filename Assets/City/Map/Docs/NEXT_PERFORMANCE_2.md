# DONE on 1 Jan 2027, kept for reference: Performance, part 2: the jerks while driving (streaming). About 75 minutes, then one test on the iPad

Written by the owner's map Claude, 1 Jan 2027, 15:10 (Riyadh). Part 1 was excellent: trees complete at 300, the pit closed, your queue in `MapCells` is far better than mine. All your corrections stay. The owner finds the farmland beautiful.

**What is left, from your table:** at level 21 Kirigaoka 37 fps, Bamboo Lane 24 (level 3: 39). You found the reason: **the processor is the limit, and the slowest frames are the map being sent and unpacked while you drive.** The radius is 2048, so a fast car always loads a huge circle.
**The idea:** a smaller circle, and beyond it Roblox's own light version of every house (`LevelOfDetail = SLIM`), so that the city doesn't vanish. Our mountain cards are persistent and the corn is made on the device: both stay anyway.

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` and `default.project.json` untouched (the radius is changed in the place's `Workspace` only); **never at the same time as a car task, don't serve `map-v2` with Rojo.** Backup `<date>_Performance2_before.rbxm`.
**First: the owner's friend saves the place by hand.** According to your log that hasn't happened since before the farmland.

## 1. What costs in D (Bamboo Lane, the worst drive)
Like your list for A: stand at two spots on Bamboo Lane, level 21 and level 3, and hide in turn bamboo, mountains, houses of Kirigaoka, sakura trees, small things, shadows. fps each time. Then E, which is still open: the hill and the corn at 100, old and new `CornField`. **Studio in front; if it isn't, throw the value away as you did.** Because this PC moves by a quarter by itself: **each comparison three times, alternating** (before, after, before, after ...), and give the middle value.

## 2. Smaller circle
1. `SetSlim.luau` in edit mode. Say its whole list. Important are the words **"TALL and loose"**: towers built of loose parts get no light version. Put the loose parts of one tower into a `Model` each (only parents change, nothing moves; not if a script finds them by their path, so search for the folder's name first). More than about 30 towers, or unclear which part belongs where: leave it and tell me.
2. Drives A and D with `StreamingTargetRadius` **2048, 1536 and 1024**, `StreamingMinRadius` 512 each time. Mean fps, slowest 1 %, frames over 33 ms, memory. Does a road or a house ever come too late at 300 (drive B, and the coast highway at top speed)?
3. **Choose** the largest radius that at least halves the frames over 33 ms in D, or else 1024 if it is clearly better than 2048. Set it in the place. If nothing helps: back to 2048, `SetSlim` UNDO, and say so.

## 3. Text for me
`ExportTrees.luau` (changes nothing): join its texts to `Assets/City/Map/Data/trees_placed.json`, commit. The engine still works on 11,000 single cards: without the mountains you had 12 fps more. I make about 150 large pieces of forest from them, so that only the cards near the player are single ones. Bamboo and cherry trees perhaps the same way, depending on step 1.

## The owner's ten points (`Docs/REALISM.md`). **The report answers each one.**
| # | Point | Here |
|---|---|---|
| 1 | Instancing | Fewer things loaded at once: instances and memory at each radius |
| 2, 3, 4 | PBR materials, weathering, ambient occlusion | Near houses unchanged; do the light versions far away match in colour, also at night with lit windows? |
| 5, 6 | Water refraction, caustics | Lake seen from the mountain at the new radius: is it there? |
| 7, 8 | Subsurface scattering, wind | Unchanged: one look at sakura and corn |
| 9, 10 | Volumetric light, global illumination | Haze towards the horizon must hide the change; no hole between city and sky |

## 4. Test on the iPad (also for the farmland and part 1)
The light versions exist **only after publishing**, and Roblox needs a few minutes for them. So: `TestSave = true` in the open place only, check `DataService.TestSave` in a playtest, the friend publishes **only CarGame_MapV2**, close old servers, wait 5 minutes, join again.
1. Skyline of Shinbaya from Tekko, from the mountain and from the coast highway, day and night: whole, or holes, grey blocks, dark windows? If it looks bad: say so with a picture; the radius then goes back up.
2. Drives: between the houses of Kirigaoka, Bamboo Lane, K1 at top speed, through the corn with two devices. Lag, late trees, heat, a crash?
3. **A cheap or old Android phone** if anybody can borrow one. The same drives.
Afterwards `TestSave` off, save, don't publish.
Pictures in `Assets/Previews/<date>_performance2/` (the same skyline view at 2048 and at the new radius). Log with the tables, one line in `MAP_WORKFLOW.md`, commit, push.

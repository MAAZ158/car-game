# NEXT: D1: test room of the new dealership interior. About 30 minutes, most of it uploads

Written by the owner's map Claude, 24 Dec 2026. The owner approved the interior design; all eight models look excellent. This puts them together **once**, on two floors, so that he can walk through it on his phone. **No game code, no other dealership changes.**

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; Rojo with `servePlaceIds`; branch `map-v2`, **pull first**, and fetch `props`; `src/` untouched; don't publish. Ask whether M4f was saved, then back up `Dealerships` and the marker of plot 28: `G:\roblox games\car-game-backups\2026-12-24_D1_before.rbxm`.

## Steps
1. **On `props`:** the owner's side accepts the statue's size (6 x 9.5 x 5.9). Set `"approved": true` and run the final `Deal_Statue` build and export. The other answers are in `ASK_BEFORE_IMPORT.md`.
2. **Import:** write `Assets/City/Map/Tools/ImportDealKit.luau` the way `ImportShinKit.luau` works (private uploads, one prototype per surface, rerun adds only what is missing) into `ServerStorage.DealKit`. Values from each `Export/studio.json`, including the **metal maps, tints, `light` objects, transparency and double-sided parts**. Upload `Deal_Sheet` once. Skip the `_Palette` files and `Deal_Escalator_V2`, `Deal_Platform_V2`.
   - Models: `Deal_Reception`, `Deal_ArtWall`, `Deal_Platform_V1`, `Deal_Escalator_V1`, `Deal_LightPanel_V1`, `_V2`, `Deal_Lounge`, `Deal_CeilingRing`, `Deal_Statue`. Scaled 1/0.28, pivot as in the notes, front at -Z.
   - Light panels: `Deal_LightPanel_Emissive.png` as `EmissiveMaskContent`, tint 255, 214, 158, strength 1.
3. **Build:** run `Assets/City/Map/Tools/BuildDealRoom.luau` as it is. It parks the old dealership of plot 28 in `ServerStorage.DealRoomPlot`, takes the tag off its marker (so no player gets that plot) and builds `workspace.DealRoom`. Expected: 39 models, 8 show cars, 14 lamps, missing: nothing. `RESTORE = true` undoes all of it.
4. **Look at it at night and by day.** Compare with `Assets/Previews/2026-12-24_deal-room-plan/`. Soft and warm, nothing glaring white. If the floor or the neon strips are too bright, change only the colours, `Reflectance` and lamp values at the top of the script, two tries at most, and write the final values into it.

## Checks (only these)
- Walk in at the door, round the reception, to both lounges: no invisible walls. Sit on one sofa: the player faces the table and can stand up again.
- Escalators: ride up, walk round floor 2, ride down; also run and jump on them once. Nobody is flung, stuck or falls through the opening.
- Cars stand on their platforms, wheels down, and offer no steal or enter prompt.
- Join with one player: he gets another plot, and there are no new errors. Name the ones that appear.
- Frame rate at night, level 3 and 21, 5 s each: in the entrance looking in, on floor 2, and from the street 80 away. Number of parts and triangles of `DealRoom`.

## Finish
- Screenshots in `Assets/Previews/2026-12-24_deal-room/`: from the street, entrance, reception close, lounge, escalators, floor 2, all at night; entrance and street by day too.
- File → Save (ask the owner). Entry in `Assets/PROGRESS_ASSETS.md`, commit, push to `map-v2` (statue: to `props`). Report parts, frame rates and final values.

## For later, not now
- Softer windows in Shinbaya, the shop door at (1259, 2481), roads between the buildings.
- Dealership game code (display spots, floors, escalators, staff) and the six exteriors, after the owner's test.

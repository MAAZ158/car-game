# NEXT: scrap crane and diner, Tekko Yard complete. About 15 minutes

Written by the owner's map Claude, 27 Dec 2026. Both models are on branch `props` now (b577539, 61316e6) and look great. Your limits in `TagFarHide.luau` (2,500 and 900) and the tagged wall signs are kept: good catch. Midtown's square looking east stays as it is until the check of the whole map at the end.

## Before anything else
**The owner's phone test of the hiding in the distance.** Ask him how it went and log it. If something was wrong there, fix that first and tell him. Then `TestSave` off, check it, he saves, no publishing.

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; don't publish. **Never at the same time as a car task, and don't serve `map-v2` with Rojo** (older `src/`). Backup: `2026-12-27_last_before.rbxm` (`City.Tekko` is enough).

## Steps
1. **Upload.** Ask your owner whether the two models are uploaded to Roblox already; if so, take those ids. Otherwise, from branch `props`:
   - `Tekko_ScrapCrane.fbx` and its four pictures `Tekko_ScrapCrane_Colours` (plain, `_Normal`, `_Rough`, `_Metal`). The `_Palette` pictures aren't needed.
   - `Tekko_Diner.fbx`. **No pictures:** `Tekko_Sheet` and `Room_Sheet` are uploaded already.
2. **Ids** into `ImportTekkoKit.luau`: two models, and four pictures (new lines, now 0). The crane now has `sheet = "Tekko_ScrapCrane_Colours"`. Run it: expected about 105 x 60 x 68 and 70 x 30 x 42.
3. Run **`Tools/AddTekkoLast.luau`**. It puts both models on the concrete feet that are there already; **the district isn't built again**. If it says that a foot wasn't found or that something stands in a box, look and fix it. (The hanging wreck and the free middle of the crane count as its box: a car stack listed there matters only if it touches a leg.) `BuildTekko.luau` knows both models too, for later runs.

I tested the scripts only for errors, not in Studio.

## Checks (only these)
1. **Crane:** drive through under it at 45, both ways, and weave round the legs at 30. No invisible wall between the legs: if there is one, its precise collision failed; then use invisible blocks for the eight legs and two sills and switch the collision of `Body` off.
2. **Diner:** the glass front looks west to the new street, the sign stands free. **Walk through the door** and up to the counter. If the way is closed, invisible blocks for the walls, floor and roof, `Body` without collision, as in the model's notes.
3. **Windows have no glass** in the model. If a car or a player gets stuck in them, put slim clear glass parts in (Transparency 0.75, with collision).
4. **Rooms:** furniture near, the warm block far (`GinRooms`), it doesn't stick out of the walls.
5. **Night and day:** sign, lamps and red lamps go on and off; soft and warm, not white.
6. Frame rate at night, level 21, Studio in front: in front of the diner, and in the middle of the scrapyard. Not slower than before (56 and 60).

## Phone test
The owner saves; `TestSave = true` in the open place only, **check in a playtest that `DataService.TestSave` is true ($10,000,000, 18 cars)**; he publishes **CarGame_MapV2** and closes the old servers; afterwards `TestSave` off, save, don't publish. For him to try: drive under the crane, walk into the diner, drift beside it at night.

## Finish
Pictures in `Assets/Previews/2026-12-27_tekko-last/`: crane by day and at night, diner from the street at night, inside the diner, drift pad with the diner. Log, one line in `MAP_WORKFLOW.md` (Tekko Yard complete), commit, push. Report.

# NEXT: Sakura S1b, polish of the forest, then the phone test. About 25 minutes

Written by the owner's map Claude, 29 Dec 2026. S1 is very good work: the measured ground, the branches read from the real crowns and the higher wall behind the chains all stay. You were also right about what looks artificial. This step fixes exactly that.

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; don't publish before the phone test. **Never at the same time as a car task, and don't serve `map-v2` with Rojo.** First ask whether the place was saved after S1, and check that `TestSave` is off. Backup: `2026-12-29_S1b_before.rbxm` (`City`). Never delete `HanamoriForest_Terrain_before` and `HanamoriForest_Removed`.

## Steps
1. **Upload 3 pictures** from branch `props` (fetch first), `Assets/Props/Sakura_Petal/Export/`: `Petal_Few`, `Petal_Rare`, `Petal_Patch`. Ids into `MORE` in `Tools/ImportForestKit.luau`. No new models.
2. Run `Tools/ImportForestKit.luau` (only sets the three pictures).
3. Run `Tools/BuildForest.luau`; it replaces `City.HanamoriForest`. The JSON is unchanged.
4. Install `Tools/TreeSwap.client.luau` again (it now also hides the petal pictures under far trees).

## What changes
- **Crowns 1.2 to 1.32 times as wide**, same height, same triangles, so that the trees close up to a wood instead of standing apart like balls. Your branch check measures the widened crowns.
- **Petals on the road** thin out in three bands from the chain to the middle; the hard line along the strip goes.
- **Petals on the grass:** the painted ground is thinner and close to the grass colour; the pink comes from a round picture of petals under each roadside tree.
- **Road warmer** (186, 158, 134), because it came out grey.
- **The old tree of the circle** is much broader; the rope is laid round its real trunk.
- **Lanterns and tree lights weaker**: they burned the blossoms white.

## Checks (only these)
1. **Look**, same places as your pictures 01, 03, 05, 06, 07, 08, 09. Do the trees read as one wood now? Do the leaves look stretched? Then take less in `widen`. Is the road warm beige by day as in the owner's picture? If not, change `WARM` by eye. Is anything still burned white at night?
2. **Petal pictures** under the trees: lie on the grass, not floating, not cut off by the ground in big pieces, no flicker against each other or the road.
3. **Highway:** the crowns come closer over the road; nothing lower than 14 over the lanes; tell me how many trees were turned and stepped back. If more than 40 of the avenue's trees step back, tell me before you go on.
4. **Circle:** two rounds at 50; the wide crown clears a car; the rope lies on the bark.
5. **Frame rate, still open from S1, Studio in front:** level 21 and 3 by day on `sf_1`, in the middle of the forest and on the highway at (2020, 4004), the highway also by night. Below 50 at level 3: inner limit 600 -> 450, then first rows 1000 -> 750, then `SwapAt`.
6. If you correct something, correct it in the script and tell me what.

## Finish
The owner saves. Then the **phone test**: `TestSave = true` in the open place only, check `DataService.TestSave` in a playtest, publish only CarGame_MapV2, close old servers; drive the highway end to end, `sf_1`, `sf_2` and the circle; ask how smooth it is and whether trees pop up. Afterwards `TestSave` off, save, don't publish. If somebody sees his own money or cars: stop. The owner or his friend clicks every save and publish.
Pictures in `Assets/Previews/2026-12-29_sakura-forest-2/`, same views as before. Log, commit, push. Report.

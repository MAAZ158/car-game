# NEXT: Tekko Yard T3, scrapyard, power station and west coast. About 40 minutes

Written by the owner's map Claude, 26 Dec 2026. Part 2 looks great, the refinery and the pipelines above all. All your changes in `BuildTekko.luau` are kept.

## Before anything else
**The owner's phone test of part 2.** Ask him how it went and log it. If something was wrong there, fix that first and tell him. Then `TestSave` off, check it, he saves, no publishing.

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; don't publish. **Never at the same time as a car task, and don't serve `map-v2` with Rojo** (older `src/`). Backup: `2026-12-27_T3_before.rbxm` (`City`). Never delete `ServerStorage.Tekko_Terrain_before`.

## Steps
1. **One oil tank less in part 2.** The tight east half gets a wide middle: move the tank at (-3347.6, 3077.9) with its `Foot` and anything fixed to it into `ServerStorage.Tekko_Removed`. Only this one. It is already out of `Data/tekko.json`, so part 2 needs no new run.
2. **`Tekko_ScrapCrane`:** if it is on branch `props` now, ask your owner to upload it, put the id into `ImportTekkoKit.luau` and run that. **If not, go on without it:** its place stays empty and the report lists it as missing. `Tekko_Diner` is for part 4.
3. **Renew the data:** `Data/tekko.json` has changed (new `floors`, other fences and car stacks). Put it into `MapV2Data` again, as many `Tekko<n>` values as it needs, and remove any left over.
4. Run `Tools/BuildTekko.luau`; it now has **`PARTS = { 3 }`**. Parts 1 and 2 stay as they stand.

## New: smooth floors
Your note about the steps of 2 is solved for the scrapyard, because it is made for chases: one sloping concrete slab, 594 x 330, `YardFloor`, with ramps (`YardRamp`) of 10 all round. The ground above it is cut, everything on it stands on the slab's height. Two winding lanes, 19 wide, cross it from north to south and one from west to east; no car stack stands in them. In my test the slab slopes 0.4 % by 0.8 % and the steepest ramp is 0.7 high on 10.
The rest of part 3 is normal ground. Where a car would drive there and it jolts, add a lane to `YARD_LANES`, as you did in part 2.

My test on the height data, part 3: 58 big pieces (17 oil tanks, 11 silos, 9 turbine halls, 2 cooling towers, 3 chimneys, 4 pressed-car piles, crusher, crane and others), 86 car stacks, 42 trees, 91 lamps, 114 fence pieces, one new street `tekko_cross_s` (1.5 %).

## Fix what the report lists
As before; originals into `ServerStorage.Tekko_Removed`, log each. A road or a spawn point: keep it free.

## Checks (only these)
1. **Scrapyard floor:** no ground through the slab, no gap at its edges, ramps meet the ground on all four sides.
2. **Drive** with Kaze at 45: the lane west to east, both lanes north to south, on and off the slab at each opening. Then weave between the stacks at 30. No jolt above 2, nothing invisible in the way.
3. **Cooling towers, tanks, silos:** no invisible wall in front of them; steam comes out of the towers.
4. **New street** `tekko_cross_s`: flush at both ends.
5. **Oil tanks in part 2:** weave through the east half at 30; it should no longer brush a tank.
6. **Farmland, beach and dealerships** next to part 3 are untouched.
7. **Frame rate at night**, Studio in front, level 3 and 21: middle of the scrapyard, and looking from there at the power station. Below 50: say which models cost most, before changing anything.
8. Lamps go on and off.

## Phone test
The owner saves; `TestSave = true` in the open place only, **check in a playtest that `DataService.TestSave` is true ($10,000,000, 18 cars)**; he publishes **CarGame_MapV2** and closes the old servers; afterwards `TestSave` off, save, don't publish. For him to try: a chase through the scrapyard, round the cooling towers, along the west coast at night.

## Finish
Pictures in `Assets/Previews/2026-12-27_tekko-t3/`: scrapyard from above and from the driver's seat, power station at night, west works, the coast, oil tanks of part 2 from above. Log, one line in `MAP_WORKFLOW.md`, commit, push. Report.

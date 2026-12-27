# NEXT: smoother in the distance, and the last two models of Tekko Yard. About 20 minutes

Written by the owner's map Claude, 27 Dec 2026. Tekko Yard is complete and looks great. Your measurement (each group hidden in turn) was exactly what I needed. All your changes in `BuildTekko.luau` are kept.

## Before anything else
**The owner's phone test of part 4.** Ask him how it went, also about stutter on the main street looking east, and log it. If something was wrong there, fix that first and tell him. Then `TestSave` off, check it, he saves, no publishing.

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; don't publish. **Never at the same time as a car task, and don't serve `map-v2` with Rojo** (older `src/`). Backup: `2026-12-27_far_before.rbxm` (`City`).

## Decided: how the 45 frames become 60
Ginmon and the trees cost their full triangles even where they are a few pixels high. From now on they aren't drawn in the distance: Ginmon's buildings beyond 1,500, trees beyond 900. Models higher than 110 always stay, so the skyline doesn't change. Streaming settings stay as they are.

1. `Tools/FarHide.client.luau` into `ReplicatedStorage.MapV2Client` (new folder) as a `Script` with `RunContext = Client`, like `GinRooms`.
2. Run `Tools/TagFarHide.luau` in edit mode. It only sets the tag `FarHide` and the attribute `FarAt`. Log what it prints. **Run it again after every later rebuild of Ginmon, Midtown or Tekko** (one line in `MAP_WORKFLOW.md`).

I couldn't test this in Studio. If `LocalTransparencyModifier` doesn't save triangles, or something else sets it too, tell me the numbers instead of building another way.

## Tekko Yard, small things
3. **Fuel stop roofs** were a big white plate. `BuildTekko.luau` now makes them (112, 106, 98); set the same colour on every `FuelRoof` in `City.Tekko`, no new run.
4. **`Tekko_ScrapCrane` and `Tekko_Diner`:** if they are on `props` now, ask your owner to upload them, ids into `ImportTekkoKit.luau`, run that, then `BuildTekko.luau` with `PARTS = { 3, 4 }` **before step 2**. Guard rails stay open. If only one is there, build only its part (crane 3, diner 4). If neither is there, leave this step out.

## Checks (only these)
1. **Main street looking east at night, Studio in front, level 21 and level 3:** frames and triangles before and after. Goal: 55 or more, and below 1.2 million triangles.
2. The same from the middle of Ginmon Dori and from Midtown's square: not slower than before.
3. **Drive towards Ginmon** from Tekko Yard at 45, by day and by night: is it visible how buildings or trees appear? If a building clearly pops up, raise `HOUSE` in steps of 250, trees in steps of 150, and measure again.
4. Driving away and back: everything comes back, also the night windows; rooms still switch at 330 and 380.
5. If built in step 4: drive under the crane at 30, and to the diner's door; lamps on and off.

## Phone test
The owner saves; `TestSave = true` in the open place only, **check in a playtest that `DataService.TestSave` is true ($10,000,000, 18 cars)**; he publishes **CarGame_MapV2** and closes the old servers; afterwards `TestSave` off, save, don't publish. For him to try: main street of Tekko Yard looking east at night, then drive to Ginmon and watch whether houses or trees pop up.

## Finish
Pictures in `Assets/Previews/2026-12-27_far/`: main street looking east before and after, Ginmon from about 1,300 away, crane and diner if built. Log, commit, push. Report.

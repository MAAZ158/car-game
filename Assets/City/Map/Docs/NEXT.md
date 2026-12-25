# NEXT: N3 fixes (store, two towers, lane edges), then the phone test. About 20 minutes

Written by the owner's map Claude, 25 Dec 2026. N1 to N3 looked good in your pictures and log. This answers your three open points.

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; Rojo with `servePlaceIds`; branch `map-v2`, pull first; `src/` untouched (one exception below, never committed). **First ask the owner whether N1 to N3 are saved (File → Save). Don't start before that.** Back up `City` without terrain: `2026-12-25_N3fix_before.rbxm`.

## Steps
1. Run `Tools/FixShinbayaLaneSides.luau` (new, compiled but **not run by me**: read it first, and try it on one lane, L64).
   - moves the two glass towers 3.0 away from the lanes, with their foundation. Expected: 2 towers moved.
   - puts a low concrete kerb (1.4 above the lane, 0.8 wide) where the lane lies more than 1.5 above the ground beside it: L64, L66, L62, L29, L58, L28, L00 and so on. Street mouths and lane crossings stay open.
2. Update `MapV2Data.ShinbayaPlaces` (the store moved to (1932, 527), beside the lane, clear of the elevated road) and the building data in `MapV2Data.Shinbaya1..n` (only the two towers changed). `BuildShinbaya` is **not** run again.
3. Run `BuildShinbayaPlaces.luau` again: it takes the old store away and hangs the wall pieces on the moved towers.

## Checks (only these)
- Store: no pillar in front, not in the blocked list; walk in left, middle and right without a step.
- Box query 20 x 10 at L34/L44 near (799, 940) and L14 near (2712, 2256): free.
- Kerbs: no kerb across a lane, a mouth or a courtyard; none floating; Kaze at 45 against the kerb on L64 and L66 stays on the lane.
- Frame rate as before in L57.
- Small: the step of 0.39 at the edge of L70 may stay.

## Phone test (with the owner and his friend)
1. Ask the owner to save. For the test only: `TestSave = true` in the running place's `Config.Dealership`, so nobody's real save is touched. Don't commit it. Check in the playtest that `DataService.TestSave` is true.
2. The owner publishes **CarGame_MapV2** (never the normal place).
3. After the test: `TestSave` back to false in the open place, save, and don't publish that.

## Finish
Pictures in `Assets/Previews/2026-12-25_shinbaya-fixes/`: store by night, one kerb, both towers. Entry in `Assets/PROGRESS_ASSETS.md`, commit, push. Report.

Next from me: N4, the railway and the train.

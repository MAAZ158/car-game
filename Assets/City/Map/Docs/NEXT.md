# NEXT: Tekko Yard T1, the steelworks, the steel yard and the main street. About 60 minutes, a good half of it uploads

Written by the owner's map Claude, 26 Dec 2026. New district: the whole south-west corner becomes a factory area at night. It is built in four parts with a phone test after each; this is part 1. Mood: `Assets/Previews/2026-12-26_tekko-yard-plan/Tekko_Yard_plan.jpg`. Layout of everything and what the script builds in part 1 (plain shapes): `Assets/Previews/2026-12-26_tekko-t1-plan/`.

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; don't publish. **Never at the same time as a car task, and don't serve `map-v2` with Rojo** (older `src/`). `TestSave` is off and saved since Midtown. Backup: `2026-12-26_T1_before.rbxm` (`City`).

## Steps
1. **Upload** (private, account that owns the other uploads) from branch `props`, needed now: FBX of `Tekko_Hall`, `Tekko_Furnace`, `Tekko_Chimney`, `Tekko_Silos`, `Tekko_PipeRack_V1` and `_V2`, `Tekko_Train_V1` and `_V2`, `Tekko_Turbine`; pictures `Tekko_Sheet` (5, once, from `Tekko_Hall/Export`), `Tekko_Sheet_Red` and `_Green` (from `Tekko_Workshop/Export`), `Tekko_PipeRack_Colours` (4), `Tekko_Train_Colours` (4). `Room_Sheet` is already there. The other models come with part 2; upload them now only if it goes quickly. `Tekko_ScrapCrane` and `Tekko_Diner` were not on GitHub when I wrote this.
2. Ids into `Tools/ImportTekkoKit.luau`, run it, wait for its report.
3. `Data/tekko.json` (133,000 characters) as text into a StringValue `MapV2Data.Tekko`; if that is too long, in pieces `Tekko1`, `Tekko2` ... Run **`Tools/BuildTekko.luau` with `PARTS = { 1 }`** as it is.
4. Midtown, two planters too close to bends: take out the planter with its tree at (130, 2029) and at (-120, 2673). They are gone from `midtown_district.json` too.

## What the script does
Terrain: worn concrete round the works and grass between them (material only), cuts inside the feet of the buildings, two coal heaps (Basalt). The untouched ground is kept per part in `ServerStorage.Tekko_Terrain_before` and pasted back first at a rerun; never delete it. A rerun replaces only the parts in `PARTS`.
My test on the height data: 10 big pieces (hall, furnace, 3 chimneys, 3 silos, rolling mill, yard crane), engine with six wagons, pipeline over the street, 51 fence pieces, 27 to 36 lamps, about 1,000 plain parts; hall floor 18.9, lane 2.8 %. Not in my test: pavement, kerbs, street furniture, old raised earth.

## Fix what the report lists
Small things in the way: move or take out (originals into `ServerStorage.Tekko_Removed`), log each. A road, a dealership (D12 at (-4192, 3098)) or a spawn point: write it down, don't solve it.

## Checks (only these)
1. **Drive through the hall** with Kaze at 45 both ways, and once with the widest car: no jolt at the two mouths or at the hall's doors, no invisible wall inside (precise collision!), nothing of the hall's own floor sticks out of the asphalt.
2. **Models:** right way round, none sunk or floating; the wagons stand on the rails, engine in the east looking east; the pipes of the pipeline meet; legs not on the road.
3. **Level crossing** of the track over `tekko_cross`, if it lies in part 1: flat, no bump.
4. **Smoke** of chimneys and furnace: soft and grey, not blobs, by day and by night. Correct size, rate and transparency; keep the rate at 3 or less.
5. **Glow** in the hall: warm orange, not blinding; colours of the concrete, grass and coal natural, no hard steps between them. Is the colour of `Concrete` or `Basalt` in the terrain wrong here, say so before you change it: it counts for the whole map.
6. **Fences:** none across a street, a lane or a dealership's drive.
7. **Frame rate at night** with Studio in front, level 3 and 21, from the main street looking to the furnace.
8. Lamps go on and off with the others; the glowing metal may stay on.

## Phone test
The owner saves; `TestSave = true` in the open place only, **check in a playtest that `DataService.TestSave` is true ($10,000,000, 17 cars)**; he publishes **CarGame_MapV2** and closes the old servers; afterwards `TestSave` off, save, don't publish. For him to try: through the steelworks at speed, the main street at night, smooth near the furnace?

## Finish
Pictures in `Assets/Previews/2026-12-26_tekko-t1/`: from above, main street by night with the train, driver's view inside the hall, furnace and chimneys with smoke, steel yard. Log, one line in `MAP_WORKFLOW.md`, commit, push. Report.

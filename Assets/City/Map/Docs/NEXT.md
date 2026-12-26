# NEXT: Midtown M1, the city centre: main square, boulevard, sky tower and twin towers. About 45 minutes, half of it uploads

Written by the owner's map Claude, 26 Dec 2026. This replaces the plaza with the glass ring; the owner wants a real city centre. Mood: `Assets/Previews/2026-12-26_midtown-city-centre-plan/Midtown_city_centre.jpg`; what the script builds: `Built_by_script.jpg` in the same folder (towers and trees are plain blocks there). The two spirals at the Scramble Ring stay as they are.

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; don't publish. **Never at the same time as a car task, and don't serve `map-v2` with Rojo** (older `src/`). Ask whether the ring ramps are saved. Backup: `2026-12-26_M1_before.rbxm` (`City`). If an older `workspace.City.Midtown` exists, the script replaces it.

## Steps
1. **Upload** (private, account that owns the other uploads) from branch `props`: the FBX of `Mid_Round`, `Mid_Office`, `Mid_Step`, `Mid_Twin`, `Mid_Gate`, `Mid_Exchange`, `Mid_SkyTower` and `Zelkova_Tree_V3`; pictures: `Mid_Sheet` (5, once), `Mid_Office_Outside` (5), `Zelkova_Bark` and `Zelkova_Leaves` (3 each). `Room_Sheet` and the light panel are already there. `Mid_Gate` and `Mid_Exchange` come later in the district, so they can wait if time is short. **`Mid_Slab` is not needed here;** if it is on `props` by now, upload it too.
2. Ids into `Tools/ImportMidKit.luau`, run it. The light lines keep the colours of the owner's pictures.
3. `Data/midtown.json` as text into `MapV2Data.Midtown` (StringValue), run `Tools/BuildMidtown.luau`. No terrain change; a rerun replaces everything.

My test on the height data: 13 towers, 30 trees, 29 lamps, about 450 plain parts, nothing missing, square 18.6, court 18.3. Pavement, kerbs and street furniture were not in my test.

## Fix what the report lists
Lamps, signs, kerb pieces or guard rails in the way of the boulevard's four mouths: move or take out (originals into `ServerStorage.Midtown_Removed`), log each. A road, a building or a dealership: stop and write it down.

## Checks (only these)
1. **Boulevard:** Kaze from the west avenue over the east avenue, between the twin towers to the road by the expressway and back, at 45 and at top speed. No jolt at the four mouths, no flicker between road and pavement. Once with the lowest new car.
2. **Square:** into a show bay and out again. The pool's rim stops a car; nobody gets stuck between planters, lawns and pavilions.
3. **Fountains:** 18 jets look like water by day and night, fall back into the pool, not grey smoke. Correct colour, size and rate if needed; keep the rate low.
4. **Towers:** right way round (doors to the boulevard or the street), none sunk or floating, lobby floors not covered by stone, windows lit.
5. **Footbridge** touches the walls of `Mid_Step` (-39, 1252) and of the twin tower (65, 1252): no gap, not through a window into a room. Shorten or lengthen it if needed.
6. **Pavilions:** a player can walk into a cafe; the glass doesn't flicker. The metro stairs are only painted: they must look dark, not like a flat black mat. If they do, say so with a picture.
7. **Frame rate at night** with Studio in front, level 3 and 21, from the square looking to the sky tower.
8. Light lines go on and off with the others.

## Phone test, together with the ramps in Shinbaya
The owner saves. `TestSave = true` in the open place only; **check in a playtest that `DataService.TestSave` is true ($10,000,000, 16 or 17 cars)**; he publishes **CarGame_MapV2** and closes the old servers; afterwards `TestSave` off, save, don't publish. For him to try: both spirals in Shinbaya with a low, wide supercar; the boulevard at top speed; the square with fountains: does it stay smooth?

## Finish
Pictures in `Assets/Previews/2026-12-26_midtown-m1/`: the square from above, by night from the street with the fountains, driver's view on the boulevard, a cafe inside, the footbridge. Log, one line in `MAP_WORKFLOW.md`, commit, push. Report.

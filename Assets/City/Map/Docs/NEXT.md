# NEXT: Midtown M1, the plaza with the glass ring, sky tower and twin towers. About 45 minutes, half of it uploads

Written by the owner's map Claude, 26 Dec 2026. The two spirals at the Scramble Ring are great; both your corrections are kept and copied into the new script. Plan: `Assets/Previews/2026-12-26_midtown-m1-plan/Midtown_plaza_plan.jpg` (towers there are plain blocks).

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; don't publish. **Never at the same time as a car task, and don't serve `map-v2` with Rojo** (older `src/`). Ask whether the ring ramps are saved. Backup: `2026-12-26_M1_before.rbxm` (`City`).

## Steps
1. **Upload** (private, account that owns the other uploads) from branch `props`: the FBX of `Mid_Round`, `Mid_Office`, `Mid_Step`, `Mid_Twin`, `Mid_Gate`, `Mid_Exchange`, `Mid_SkyTower` and `Zelkova_Tree_V3`; pictures: `Mid_Sheet` (5, once), `Mid_Office_Outside` (5), `Zelkova_Bark` and `Zelkova_Leaves` (3 each). `Room_Sheet` and the light panel are already there. **`Mid_Slab` was not on GitHub when I wrote this.** If it is there now, upload it too; if not, go on without it: the script leaves its three places empty and lists them.
2. Ids into `Tools/ImportMidKit.luau`, run it. The light lines keep the colours of the owner's pictures.
3. `Data/midtown.json` as text into `MapV2Data.Midtown` (StringValue), run `Tools/BuildMidtown.luau`. No terrain change; a rerun replaces everything.

My test on the height data: 10 of 13 towers (3 are `Mid_Slab`), 15 trees, 15 lamps, about 2,050 plain parts, plaza 18.5, ring deck 44.5, spirals 14.9 %. Pavement, kerbs and street furniture were not in my test.

## Fix what the report lists
Lamps, signs, kerb pieces or guard rails in the way of an apron: move or take out (originals into `ServerStorage.Midtown_Removed`), log each. A road, a building or a dealership: stop and write it down.

## Checks (only these)
1. **Drive** with Kaze at 30, and once with the lowest, widest new car: from the east avenue up the spiral, round the ring, into a bay and out, down to the west avenue. No jolt at the aprons, mouths and spiral ends; no scraping; the low car's lip stays free.
2. **Walls:** no gap at the mouths, none beside the glass walkway; no invisible wall on the ring, on the plaza or under the ring. A car can't get onto the walkway, a player can walk to the tower.
3. **Under the ring:** the lower end of each spiral has at least 13 clear.
4. **Towers:** right way round (doors to the street or the court), none sunk or floating, lobby floors not covered by stone, windows lit. Drive between the twin towers, along the court lane.
5. **Walkway door** sits on the tower's wall at (65, 1416), not in the air.
6. **Frame rate at night** with Studio in front, level 3 and 21, from the ring's deck looking to the sky tower.
7. Light lines go on and off with the others.

## Phone test, together with the ramps in Shinbaya
The owner saves. `TestSave = true` in the open place only; **check in a playtest that `DataService.TestSave` is true ($10,000,000, 16 or 17 cars)**; he publishes **CarGame_MapV2** and closes the old servers; afterwards `TestSave` off, save, don't publish. For him to try: both spirals in Shinbaya with a low, wide supercar; both spirals and the ring in Midtown; does it stay smooth near the sky tower?

## Finish
Pictures in `Assets/Previews/2026-12-26_midtown-m1/`: plaza from above, from the driver's view on the ring, by night from the street, twin towers with the walkway, one lobby. Log, one line in `MAP_WORKFLOW.md`, commit, push. Report.

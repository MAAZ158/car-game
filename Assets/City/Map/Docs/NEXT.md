# NEXT: Nishi N2, all buildings. About 60 minutes, half of it uploading

Written by the owner's map Claude, 27 Dec 2026. N1 is great, and every one of your changes in `BuildNishiGround.luau` was right (the green ground above all) and stays. The owner's phone test of N1 was good.

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; don't publish. **Never at the same time as a car task, and don't serve `map-v2` with Rojo** (older `src/`). Backup: `2026-12-27_N2_before.rbxm` (`City`). `TestSave` is off at the start: check it.

## Steps
1. **Upload** from branch `props`: 17 FBX and 46 pictures, listed with their folders in `Tools/ImportNishiKit.luau`. Ask your owner first whether some are uploaded already.
   - `Nishi_Sheet` exists in four versions. Take it from `Nishi_CarWash/Export`; it also fits Factory and UsedCars (only empty cells differ).
   - **`Nishi_Bowling` is different:** upload its own four pictures under the names `Nishi_Bowling_Sheet...`.
2. Fill in the ids, run `ImportNishiKit.luau`. Expected sizes: Garage 45 x 35 x 24, Factory 60 x 30 x 29, House 22 x 32 x 33, Danchi 170 x 35 x 60, CarWash 42 x 120 x 25, PartsMall 150 x 84 x 28, Bowling 130 x 90 x 50, ParkingTower 34 x 34 x 110.
3. `Data/nishi_buildings.json` as text into `ServerStorage.MapV2Data.NishiBuildings` (23,000 characters).
4. Run **`Tools/BuildNishi.luau`**. It builds `City.Nishi.Buildings` and needs `KiriKit`, `CityKit` and `MidKit` too (houses, shops, vans, trees of other districts are used again). `BuildNishiGround` needn't run again.
5. Look at what it returns, then the checks. Run `TagFarHide.luau` again.

## What it builds
172 buildings: 54 `Nishi_House`, 54 Kirigaoka houses and flats, 17 factories, 13 garages, 9 corner stores and more, set by hand rules along the streets, all fronts to the street, at slightly different distances and angles. **Never everything in one line: that is wanted.** Also 144 yards, 106 trees, garden walls, vegetable beds, 57 poles with wires, a shrine with a red gate.
- **Danchi and PartsMall stand at scale 0.9,** otherwise they don't fit.
- **Parts mall:** the gap in the roof wall must be on its **west** side. A round ramp (one and a quarter turns, 20 wide, 6.6 %) leads up to it from `nishi_mall_w`. If the gap is on the east side, the model is mirrored: tell me, don't turn it.
- **Room lights** are weak and warm (0.4), after your change in the diner.
- **Start lights** stand beside the start line you moved (z 1920). All lamps are lit for now.
- My test: 172 of 172, highest foot 1.3, no building on a street, 890 plain parts. Not tested in Studio.

## Checks (only these)
1. **Buildings:** nothing on a street, pavement or path; none sunk or floating; look along main lane, river road, `nishi_1` and five lanes.
2. **Drive with Kaze:** into two garages of each design and both bays of a tyre shop; **through the car wash from end to end** at 30; **up the round ramp to the parking roof and down again** at 20 to 25. If the ramp is too tight for the turning circle, tell me the smallest radius that works.
3. **Lanes at 45:** all lanes again, `nishi_lane_14` too: no pole, wall, machine or yard edge in the way. A jolt above 2 at a yard: fix it.
4. **Meet car park:** food trucks, bowling hall and towers leave the way from the west entrance to the bays free.
5. **Bowling hall, parts store, used car office:** look in from outside; nothing burnt out white at night.
6. **Night:** windows, lamps, signs on and off; warm.
7. **Frame rate at night**, Studio in front, level 3 and 21: main lane looking north from the bridge, meet car park, park. **This one is still open from N1, so please get the PC for five minutes.** Below 50: say which models cost most, change nothing.
8. **Left from N1:** the slope that sticks out over the river's edge; the river road's walk hangs 2 over the channel wall: cut it back to 17 if that is quick.

## Phone test
The owner saves; `TestSave = true` in the open place only, **check in a playtest that `DataService.TestSave` is true ($10,000,000, 18 cars)**; he publishes **CarGame_MapV2** and closes the old servers; afterwards `TestSave` off, save, don't publish. For him to try: the parking roof, the car wash, a chase through the lanes, the meet car park at night.

## Finish
Pictures in `Assets/Previews/2026-12-27_nishi-n2/`: district from above, main lane by day, a lane with poles, garages, apartment blocks, parking roof with the ramp, meet car park at night, river road at night. Log, one line in `MAP_WORKFLOW.md`, commit, push. Report.

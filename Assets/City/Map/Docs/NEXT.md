# NEXT: Nishi N1, streets, river and park. About 35 minutes

Written by the owner's map Claude, 27 Dec 2026. The crane and the diner look great, and your weaker diner light stays. Next is Nishi, the car culture district between Tekko Yard and Ginmon. The owner approved the plan (`Assets/Previews/2026-12-27_nishi-plan/Nishi_plan.jpg`). **This step needs no new models:** ground, streets, river, park, lots. The buildings come in N2.

## Before anything else
**The owner's phone test of the crane and the diner.** Ask him how it went and log it. If something was wrong there, fix that first and tell him. Then `TestSave` off, check it, he saves, no publishing.

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; don't publish. **Never at the same time as a car task, and don't serve `map-v2` with Rojo** (older `src/`). Backup: `2026-12-27_N1_before.rbxm` (`City`). The script keeps the untouched ground in `ServerStorage.Nishi_Terrain_before`: never delete it.

## Steps
1. `Data/nishi_ground.json` as text into a new StringValue `ServerStorage.MapV2Data.NishiGround` (49,000 characters, one is enough).
2. Run `Tools/BuildNishiGround.luau`. It builds `City.Nishi.Ground` and puts opened kerbs and rails into `ServerStorage.Nishi_Removed`.
3. Look at what it returns and fix it (below).
4. Run `Tools/TagFarHide.luau` again (it now knows Nishi's maples and pines).
5. One line in `MAP_WORKFLOW.md`: **after a new run of `BuildTekko` part 4, run `BuildNishiGround` again**, the areas touch.

## How it works, so that you can judge it
- **One smooth surface:** I worked out one height surface beforehand. All streets, lots, bridges and banks lie on it, so nothing should step by 2 as in Tekko. At streets that exist the script measures the real height, and the last 60 studs follow it.
- **`ends, measured minus planned height`** should be between -0.4 and 0.4. In my test all were about -0.45, only because the stand-in for the roads lies too low. A single one beyond 1: look there.
- **`in the way of the streets`:** what stood there before. Move small things (poles, signs, trees) into `Nishi_Removed` and log them. A road, a spawn or anything bigger: tell me instead.
- **River:** a shallow concrete channel, 34 wide and 12 deep, **cars can drive in it.** The water is a thin part without collision, 1 above the bed. Two ramps lead out, into the park and to the lane in the east. Railings along both banks.
- My test: 32 streets, steepest 2.9 %, 188 lot tiles, 46 river sections, 132 trees, 52 lamps, 3,050 plain parts. I couldn't test it in Studio.

## Checks (only these)
1. **Drive with Kaze at 45:** main lane from north to south over the bridge; the middle street; the river road; at least five of the narrow lanes; every joint with a street that exists. No jolt above 2, no grass through the asphalt.
2. **River:** from the park down the ramp, through the whole channel under the street bridge and both footbridges, out by the other ramp, and back. Nothing touches the roof, no gap a car could get stuck in, no terrain in the channel, no hole beside the ramp walls.
3. **Railings** hold a car that drives against them at 45 from the river road.
4. **Ginmon tunnel** under Nishi: drive through it once, the river and the pond haven't cut into it.
5. **Pond, football pitch, sand, paths:** nothing floats, no terrain comes through.
6. **Drag strip:** full speed from the start line to the finish and brake before the street.
7. **Night:** street lamps, park lamps and floodlights warm and soft; frame rate at level 3 and 21 in the park and on the bridge, Studio in front. Below 50: say what costs most, change nothing.
8. Farmland, Tekko's east side and Ginmon's first row look as before.

## Phone test
The owner saves; `TestSave = true` in the open place only, **check in a playtest that `DataService.TestSave` is true ($10,000,000, 18 cars)**; he publishes **CarGame_MapV2** and closes the old servers; afterwards `TestSave` off, save, don't publish. For him to try: a chase through the river, the narrow lanes, the drag strip.

## Finish
Pictures in `Assets/Previews/2026-12-27_nishi-n1/`: whole district from above, park and pond, river with the bridge from the river road, inside the channel, drag strip, meet car park at night. Log, commit, push. Report.

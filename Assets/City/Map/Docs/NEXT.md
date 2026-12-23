# NEXT: Map M4d: Shinbaya test block, the first neon city. About 60–80 minutes

Written by the owner's map Claude, 23 Dec 2026, after M6c (`9069ce2`): the docks are great, and your changes to `BuildDocks.luau` are kept. **Import 13 building models and 13 signs once, then one script. No BuildRoads run, no terrain change.**

## What it is
Pictures with your real models, placed by the script: `Assets/Previews/2026-12-23_map-shinbaya-block/`.
Everything within 600 studs of the crossing: 103 buildings (sky tower, station, 4 screen buildings, 14 neon towers, 9 glass towers, 75 smaller ones), 125 small hanging signs, 29 street lamps, about 136,000 triangles. It is a **test**: the owner looks at it and drives it on a phone before the other 1,190 buildings follow.

## Files
- `Data/shinbaya_buildings.json` **v2**: whole district with neon colours, signs, lamps. 183 KB.
- `Tools/BuildShinbaya.luau`: new. Ran in my mock (103 buildings, 125 signs, 29 lamps, missing nothing); never in Studio. `RADIUS = 600` is the test block; don't change it.

## Rules
Only place 101347881120570; **STOP** if `PlaceId == 118121598057756`. Branch `map-v2`, **pull first**. `src/` untouched, never delete `ServerStorage.OldMap`, don't publish. **Ask first whether the docks (M6c) were saved.** Then back up: `G:\roblox games\car-game-backups\2026-12-23_M4d_before.rbxm`. Take the models from `props` without switching branches; no FBX on `map-v2`.

## Decided
- Screen building: collision `Hull`, so it follows the curve.
- Signs: at the scales inside the limit, at the left edge of slim shops and neon shops only. The script does it.
- Sky tower: `BuildShinbaya.luau` sets the `TowerLight` tag, `Tower` and `Zone` as `Shin_SkyTower/NOTES.md` asks. **If you pulled this task before 24 Dec 02:10 (Karachi), pull again before step 4**: the first version tagged it `NeonSign`. In `ImportShinKit` give the two towers' `Neon_` parts no tag. Until `tower-lights` is merged it simply glows turquoise, day and night. Don't merge it in this task.
- Not used yet: `Shin_DiamondGlass`, `Shin_DepartmentStore` (none in this block), `Shin_LatticeTower`.

## Steps
1. **`Tools/ImportShinKit.luau`**, written like `ImportKiriKit.luau`: fills `ServerStorage.ShinKit` with the models listed at the top of `BuildShinbaya.luau`. Values from each `Export/studio.json`. Scaled to studs, `WorldPivot` at the foot (signs too: foot, middle), front −Z. Import only what this block needs, plus `Shin_DepartmentStore` and `Shin_LatticeTower` if there is time.
   - `Body` gets three SurfaceAppearances `SheetA`, `SheetB`, `SheetC` (the shared `Shinbaya_Sheet`, `_B`, `_C`; same normal and roughness). **Upload the shared sheet once**, not per model. The script keeps one per building.
   - Station: `Trim` also gets the three sheets; `Glass` see-through, `CastShadow` off.
   - `NeonTower_V1` shows screen picture A, `_V2` picture B.
   - **Screens must glow at night.** Try `SurfaceAppearance.EmissiveMaskContent` with a plain white mask and an `EmissiveStrength` that looks bright, not washed out. If this Studio doesn't have it, use a `SurfaceGui` with the picture on the flat screens and tag the part `StreetLight`; on the curved screen use a `Decal`-free fallback of your choice. Report which one you used.
   - Texture packs: copy finished surfaces over missing ones, as before.
2. **Load the data:** cut `shinbaya_buildings.json` into pieces under 190,000 characters: StringValues `Shinbaya1`, `Shinbaya2` … in `ServerStorage.MapV2Data`.
3. **Look first:** list parts under `workspace.City` (not terrain, streets, kerbs, the ring or dealerships) that stand inside the 103 footprints between Y 10 and 60. Expected: none, or lamps and signs. If a building or wall stands there, stop and report.
4. **Run `BuildShinbaya.luau`.** Expected: 103 buildings, 125 signs, 29 lamps, missing: nothing, station ramps drop about 2, "ground not as planned: nowhere" (a few entries under 3 are fine).

## Checks (only these)
- **Standing right:** no building on a street, dealership pad, ring pillar or car spawn point; none floating; fronts face their street.
- **Crossing:** the square, all crosswalks and every way up to and down from the ring are free.
- **Station:** through the hall at **top speed**, both ways, in the middle and along each side: no invisible wall. In and out over both ramps without a jump, clear of the sky tower's corner.
- **Drive at 45:** once round the crossing, out and back on three wide streets, through four narrow streets. No sign or roof touches the car.
- **Ring:** one lap; no building reaches into the road or the balcony.
- **Night:** windows, shops, neon lines, signs and screens on; off or dimmed by day. **Owner's rule: shop light at street level is soft and warm, never glaring white.** If it is too bright in Roblox, report it with a screenshot; don't change the models.
- **Frame rate,** draw calls and triangles: middle of the crossing, on the ring, in a narrow street, day and night. Also at graphics level 1 to 3 if you can set it.

## Finish
- Screenshots in `Assets/Previews/2026-12-23_map-M4d/`: the crossing by night and by day, from the ring, a wide street, a narrow street by night, inside the station, from above.
- File → Save. Entry in `Assets/PROGRESS_ASSETS.md`, commit, push to `map-v2`. Report time, counts, checks and drives.

## For later, not now
- The other 1,190 buildings and the lattice tower at (1692, 2300) come after the owner's phone test.
- Roads between the buildings (owner's wish), pavements, benches, food carts, neon strips.
- Docks: raise the first north plates to Quay Road, the corner at Pier 1. Kerbs stay.

Task: cars-stock
Branch: cars-in-game (exists on origin, made from garage-paint)
Status: READY

# The three Stock cars in the game: Kaze RS (new body), Shinobi and Kuro

Shinobi replaces the Pacer Hatch, Kuro the Rook Wagon; the Kaze RS keeps its place and gets its new Meshy body. The first Meshy cars in the game: they prove the import path for the other 11. Work only in CarGame_MapV2 (place 101347881120570), never the normal place. Publish nothing.

The code is already written on this branch, but has not run in Studio yet: `tools/ImportCar.luau`, `tools/CarSpecs.luau`, `tools/CarAssets.luau`, `tools/BuildCars.luau`, plus the catalog entries and the save remap (`DataService` RETIRED). Read their header comments, not the whole pipeline. Upload facts: `git show origin/cars:Assets/PIPELINE.md`, "Export settings" and "Textures".

## Steps
1. Serve this branch with Rojo to CarGame_MapV2 only (CLAUDE.md, "Rojo"). Back up `ReplicatedStorage.CarModels` and `ServerStorage.CarMeshes` as `.rbxm`.
2. `git fetch origin cars`, then extract the files to a temp folder outside the repo; don't commit them:
   `git archive -o <temp>/cars.tar origin/cars Assets/Cars/Kaze_RS_Meshy/Export Assets/Cars/Shinobi/Export Assets/Cars/Kuro/Export`
3. Upload per car, with the game names only and the same owner as the earlier Kaze RS body:
   - the FBX as a Model
   - each `*_Overlay.png` as a Decal (Kaze RS 6, Shinobi 4, Kuro 4); note the image id, not the decal id
   - not `Trim_Color.png`: it is inside the FBX
   Write the ids into `tools/CarAssets.luau` under `KazeRS`, `Shinobi` and `Kuro`.
4. Run `ImportCar` for each car, then `BuildCars` with `Only = "KazeRS,Shinobi,Kuro"`. If a module lacks permission, run its source directly with `execute_luau`. Then remove the `PacerHatch` and `RookWagon` templates from `CarModels` (they are in the backup).
   A failed check in `ImportCar` means the file arrived differently than expected: fix the cause in the tool, never loosen the check.
5. Seat height: put a normal R15 avatar in all three. The top of the head must stay under the roof (Kuro's is the lowest) and the feet above the ground. Measure and set `DRIVER_TOP` in `BuildCars` (it lowers the seat in low cars), then rebuild the three.

## Test (solo playtest; one short 2-player check)
Test with `Config.Dealership.TestSave = true`, set locally and never committed: that save lives in memory only. The live game shares the real saves and doesn't know Shinobi and Kuro yet, so no real save may get one.
- All three spawn, drive straight, steer and stop. Wheels turn, nothing floats or drags.
- Garage paint: a Body colour changes body, doors and tailgate, keeps the dark lines, and leaves glass and trim alone. Rims, Headlight and Underglow work too.
- Night: head- and taillights glow. Day: no part is plain grey or missing its texture.
- All three stand correctly on a showroom display.
- New player: the starter pick shows Kaze RS, Shinobi and Kuro, and picking one works.
- `RemapRetired` on a made-up profile table: a painted Pacer Hatch becomes a Shinobi and a Rook Wagon a Kuro, each with its colour.
- 2 players: steal one Kuro from its owner; the chase starts and a ram counts.
- Cost: frame time and memory with 16 Kuro on displays against 16 of the old Kaze RS (`CarMeshes.KazeRS_old`).

## Limits
- Don't touch the other placeholder cars, prices, doors, brake/reverse light code or patch notes: later tasks.
- Stop and report when an upload is refused, or after 2 failed tries on the same problem.
- At most 5 pictures in `Assets/Previews/<date>_cars-stock/`: each car front 3/4 by day, all three from behind at night, Kuro with a driver seen from the side.

## Reply
Test results in one line each, the measured `DRIVER_TOP`, the two cost numbers, anything that looks wrong next to the previews on `origin/cars`, and the commit hash. Remind the owner to save the place.

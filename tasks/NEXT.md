Task: cars-1
Branch: cars-in-game (exists on origin, made from garage-paint)
Status: READY

# First two Meshy cars in the game: Kaze RS (new body) and Kurokami (new car)

A pilot: these two prove the import path, the other 12 follow in one later task. Work only in CarGame_MapV2 (place 101347881120570), never the normal place. Publish nothing. The import code is already written on this branch but has not run in Studio yet: `tools/ImportCar.luau`, `tools/CarSpecs.luau`, `tools/CarAssets.luau`, `tools/BuildCars.luau`. Read their header comments, not the whole pipeline. Upload facts: `git show origin/cars:Assets/PIPELINE.md`, "Export settings" and "Textures".

## Steps
1. Serve this branch with Rojo to CarGame_MapV2 only (CLAUDE.md, "Rojo"). Back up `ReplicatedStorage.CarModels` and `ServerStorage.CarMeshes` as `.rbxm`.
2. `git fetch origin cars`, then extract the files to a temp folder outside the repo; don't commit them:
   `git archive -o <temp>/cars.tar origin/cars Assets/Cars/Kaze_RS_Meshy/Export Assets/Cars/Kurokami/Export`
3. Upload per car, with the game names only and the same owner as the earlier Kaze RS body:
   - the FBX as a Model
   - each `*_Overlay.png` as a Decal (Kaze RS 6, Kurokami 4); note the image id, not the decal id
   - not `Trim_Color.png`: it is inside the FBX
   Write the ids into `tools/CarAssets.luau` under `KazeRS` and `Kurokami`.
4. Run `ImportCar` for both cars, then `BuildCars` with `Only = "KazeRS,Kurokami"`. If a module lacks permission, run its source directly with `execute_luau`.
   A failed check in `ImportCar` means the file arrived differently than expected: fix the cause in the tool, never loosen the check.
5. Seat height: put a normal R15 avatar in both cars. The top of the head must stay under the roof and the feet above the ground. Measure and set `DRIVER_TOP` in `BuildCars` (it lowers the seat in low cars), then rebuild both.

## Test (solo playtest; one short 2-player check)
- Both spawn, drive straight, steer and stop. Wheels turn, nothing floats or drags.
- Garage paint: a Body colour changes body and doors (Kaze RS also its tailgate), keeps the dark lines, and leaves glass, trim and Kurokami's black roof alone. Rims, Headlight and Underglow work too.
- Night: head- and taillights glow. Day: no part is plain grey or missing its texture.
- Both stand correctly on a showroom display.
- 2 players: steal one Kurokami; the chase starts and a ram counts.
- An existing Kaze RS in a save is still there, with its colour.
- Cost: frame time and memory with 16 Kurokami on displays against 16 of the old Kaze RS (`CarMeshes.KazeRS_old`).
- Put the test save back afterwards; no Kurokami may stay in it, the live game doesn't know that car.

## Limits
- Don't touch the other placeholder cars, prices, doors, brake/reverse light code or patch notes: later tasks.
- Stop and report when an upload is refused, or after 2 failed tries on the same problem.
- At most 5 pictures in `Assets/Previews/<date>_cars-1/`: each car front 3/4 by day, each rear 3/4 at night, one Kurokami with a driver seen from the side.

## Reply
Test results in one line each, the measured `DRIVER_TOP`, the two cost numbers, anything that looks wrong next to `origin/cars` previews, and the commit hash. Remind the owner to save the place.

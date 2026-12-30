Task: cars-hyper
Branch: cars-hyper (exists on origin, made from `driving`)
Status: READY

# The last two cars: Puroton and Rengoku V12 (both Hyper, both additional)

For the friend's PC. Same path as `cars-fujin-shiden`. Work only in CarGame_MapV2 (place 101347881120570), never the normal place. Publish nothing. `tasks/NEXT.md` belongs to the owner's driving work: leave it alone.

The code is on this branch, compiled but not run in Studio: specs, two catalog entries, seats. New: `open = true` in `CarSpecs` for a car with nothing over the driver (Puroton), so hats stay on there. Nothing else changed since `driving`.

## Steps
1. Ask whether the map work (sakura polish) is finished and saved. Don't start while it is running. Pull, serve this branch with Rojo (CLAUDE.md, "Rojo"), check that `CarCatalog` in the place has `RengokuV12`. Back up `ReplicatedStorage.CarModels` and `ServerStorage.CarMeshes` as `.rbxm`.
2. `git fetch origin cars` (must be `48d8888` or newer: both FBX files were cleaned there), then extract to a temp folder outside the repo; don't commit it:
   `git archive -o <temp>/cars.tar origin/cars Assets/Cars/Puroton/Export Assets/Cars/Rengoku_V12/Export`
3. Upload as before, same owner, game names only: per car the FBX as a Model and its 4 `*_Overlay.png` as Decals (image id, not decal id). Not `Trim_Color.png`. Ids into `tools/CarAssets.luau` under `Puroton` and `RengokuV12`.
4. Run `ImportCar` for both (37 and 38 parts), then `BuildCars` with `Only = "Puroton,RengokuV12"`. A failed check: fix the cause in the tool, never loosen the check.

## Test (solo playtest only)
`Config.Dealership.TestSave = true`, set locally and never committed.
- Both cars: spawn, drive, steer, brake, drift once; nothing floats, no grey part, nothing under the road. A Body colour changes body and doors (on the Puroton the rear wing too) and leaves glass and trim alone. The engine cover (`Tailgate`) stays black in every colour: intended.
- Lights: headlights at night; tail lights red only while braking, reverse lamps only in reverse.
- Driver in the Puroton: open car. Sits on the seat, hands near the wheel, no leg or shoe below the car, head not in the windscreen frame, hat visible.
- Driver in the Rengoku V12: low roof. Head and hair under the roof and inside the side windows, hat hidden, back after getting out.
- A bad seat: tune only that car (`SEAT_X`, or its own seat depth), at most 2 rounds.
- The test save holds 20 different cars.

Don't repeat rams, 2 players, road edges, cost or any test on the older cars.

## Limits
- Don't touch driving numbers, doors, light code, the map or patch notes.
- Stop and report when an upload is refused, after 2 failed tries on the same problem, or after 20 minutes.
- At most 5 pictures in `Assets/Previews/<date>_cars-hyper/`: each car front 3/4 by day, both from behind at night while braking, each driver from the side.

## Reply
One line per test, anything that looks wrong next to the previews on `origin/cars`, the commit hash. Short entry in `PROGRESS.md`, commit with `[task cars-hyper]`, push `cars-hyper`, don't merge. `TestSave` off again. Remind the owner to save the place, not publish.

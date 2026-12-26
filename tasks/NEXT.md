Task: cars-fujin-shiden
Branch: cars-in-game (exists on origin)
Status: READY

# Two new cars: Fujin (Super) and Shiden (Hyper)

Same path as `cars-super`. Work only in CarGame_MapV2 (place 101347881120570), never the normal place. Publish nothing.

The code is already on this branch, compiled but not run in Studio: two catalog entries (Shiden replaces the Aurex Zenith, the last box car), their seats (`SEAT_X`), and `HideHats`. The Shiden's roof is about 0.4 lower than any other car's: the head fits, a hat can't, so `DriverPoseController` hides hats and shoulder and back accessories while someone drives it. Hair stays.

## Steps
1. Ask whether the map work (Midtown) is finished and saved, and don't start while it is running. Pull, serve this branch with Rojo (CLAUDE.md, "Rojo"), check that `CarCatalog` in the place has `Shiden`. Back up `ReplicatedStorage.CarModels` and `ServerStorage.CarMeshes` as `.rbxm`.
2. `git fetch origin cars`, then extract to a temp folder outside the repo; don't commit it:
   `git archive -o <temp>/cars.tar origin/cars Assets/Cars/Fujin/Export Assets/Cars/Shiden/Export`
3. Upload as before, same owner, game names only: per car the FBX as a Model and its 4 `*_Overlay.png` as Decals (image id, not decal id). Not `Trim_Color.png`. Ids into `tools/CarAssets.luau` under `Fujin` and `Shiden`.
4. Run `ImportCar` for both, then `BuildCars` with `Only = "Fujin,Shiden"`. Remove the `AurexZenith` template. A failed check: fix the cause in the tool, never loosen the check.

## Test (solo playtest only)
`Config.Dealership.TestSave = true`, set locally and never committed.
- Both cars: spawn, drive, steer, brake; nothing floats, no grey part; a Body colour changes body and doors and leaves glass and trim alone; lamps glow at night. The frame of the rear window (`Tailgate`) stays black in every colour: intended.
- Driver in the Shiden: head and hair under the roof and inside the side windows, no hat visible, no leg or shoe below the car. If the head doesn't fit, tune only this car (`SEAT_X`, or its own seat depth), at most 2 rounds.
- After getting out of the Shiden the hat is back. In the Fujin the hat stays visible and inside.
- Road edge in Ginmon: both cars once, not stuck.
- The test save holds 18 different cars, no Aurex Zenith.

Don't repeat rams, 2 players, cost or any test on the older cars.

## Limits
- Don't touch doors, brake/reverse lights or patch notes: later tasks.
- Stop and report when an upload is refused, or after 2 failed tries on the same problem.
- At most 5 pictures in `Assets/Previews/<date>_cars-fujin-shiden/`: each car front 3/4 by day, both from behind at night, the Shiden's driver from the side and from the front.

## Reply
One line per test, anything that looks wrong next to the previews on `origin/cars`, the commit hash. Add the entry to `PROGRESS.md`. `TestSave` off again. Remind the owner to save the place, not publish.

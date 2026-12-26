Task: cars-super
Branch: cars-in-game (exists on origin)
Status: READY

# The four Super cars: Kitsune, Arashikage, Kurotora, Kurokami, and the driver's seat in every car

Same path as `cars-sport`. Work only in CarGame_MapV2 (place 101347881120570), never the normal place. Publish nothing.

The code is already on this branch, compiled but not run in Studio: four catalog entries (Kitsune replaces the Nyx Spectre) and, in `tools/BuildCars.luau`:
- **Seat:** your finding in the Oni V8 was right for all cars. The modelled seat is in the same place in every one, so `SEAT_Z` = -0.1 everywhere, and the height now comes from the roof right over the head (`head` in `CarSpecs`).
- **Rims:** grey rims are built darker, like the silver paint.

## Steps
1. Ask whether the last work is saved. Pull, serve this branch with Rojo (CLAUDE.md, "Rojo"), check that `CarCatalog` in the place has `Kurotora`. Back up `ReplicatedStorage.CarModels` and `ServerStorage.CarMeshes` as `.rbxm`.
2. `git fetch origin cars`, then extract to a temp folder outside the repo; don't commit it:
   `git archive -o <temp>/cars.tar origin/cars Assets/Cars/Kitsune/Export Assets/Cars/Arashikage/Export Assets/Cars/Kurotora/Export Assets/Cars/Kurokami/Export`
3. Upload as before, same owner, game names only: per car the FBX as a Model and its 4 `*_Overlay.png` as Decals (image id, not decal id). Not `Trim_Color.png`. Ids into `tools/CarAssets.luau` under `Kitsune`, `Arashikage`, `Kurotora`, `Kurokami`.
4. Run `ImportCar` for these four only, then `BuildCars` **without** `Only`: it rebuilds all 17 cars from the meshes already in the place and drops the Nyx Spectre. A failed check: fix the cause in the tool, never loosen the check.

## Test (solo playtest only)
`Config.Dealership.TestSave = true`, set locally and never committed.
- The four new cars: spawn, drive, steer, brake; nothing floats, no grey part; a Body colour changes body, doors and tailgate and leaves glass and trim alone; lamps glow at night. Kitsune's tailgate and the roofs of Kitsune and Kurokami stay black in every colour: intended.
- Driver, looked at in Oni V8, Kurokami, Kitsune, Kuro and Kaze RS: sits against the seat back and behind the steering wheel, not in it; head and an ordinary hat inside, no shoe or leg below the car. If all five are off the same way, tune `SEAT_Z` once and rebuild. The Raiden 8 has no roof: the head may show.
- Rims of Hayate and Oni V8 by day: dark grey, not light.
- Getting out still puts the player beside the car (one car is enough).

Don't repeat city driving, rams, 2 players, cost, old saves or paint on the older cars.

## Limits
- Don't touch the Aurex Zenith, doors, brake/reverse lights or patch notes: later tasks.
- Stop and report when an upload is refused, or after 2 failed tries on the same problem.
- At most 7 pictures in `Assets/Previews/<date>_cars-super/`: each new car front 3/4 by day, the four from behind at night, the drivers of Oni V8 and Kurokami from the side.

## Reply
One line per test, the final `SEAT_Z`, anything that looks wrong next to the previews on `origin/cars`, the commit hash. Add the entry to `PROGRESS.md`. Remind the owner to save the place, not publish.

Task: cars-sport
Branch: cars-in-game (exists on origin)
Status: READY

# The five Sport cars: Raikou, Ryūjin, Oni V8, Raiden 8, Hayate

Same path as `cars-street`. Work only in CarGame_MapV2 (place 101347881120570), never the normal place. Publish nothing.

The code is already on this branch, compiled but not run in Studio: five catalog entries (Raikou replaces the Kestrel GT), silver paint built darker (`daylight` in `tools/BuildCars.luau`), and a Credits page in the SORA guide (`Guides.luau`).

## Steps
1. Ask whether the last work is saved. Pull, serve this branch with Rojo (CLAUDE.md, "Rojo"), check that `CarCatalog` in the place has `Raikou`. Back up `ReplicatedStorage.CarModels` and `ServerStorage.CarMeshes` as `.rbxm`.
2. `git fetch origin cars`, then extract to a temp folder outside the repo; don't commit it:
   `git archive -o <temp>/cars.tar origin/cars Assets/Cars/Raikou/Export Assets/Cars/Ryujin/Export Assets/Cars/Oni_V8/Export Assets/Cars/Raiden_8/Export Assets/Cars/Hayate/Export`
3. Upload as before, same owner, game names only: per car the FBX as a Model and its 4 `*_Overlay.png` as Decals (image id, not decal id). Not `Trim_Color.png`. Ids into `tools/CarAssets.luau` under `Raikou`, `Ryujin`, `OniV8`, `Raiden8`, `Hayate`.
4. Run `ImportCar` for each of the five, then `BuildCars` with `Only = "Raikou,Ryujin,OniV8,Raiden8,Hayate,OniR,Shogin"` (the last two get the darker silver). Remove the `KestrelGT` template. A failed check: fix the cause in the tool, never loosen the check.

## Test (solo playtest only)
`Config.Dealership.TestSave = true`, set locally and never committed.
- The five new cars: spawn, drive, steer, brake; nothing floats, no grey part; a Body colour changes body, doors and tailgate and leaves glass and trim alone; lamps glow at night. Raiden 8's tailgate stays black in every colour: intended.
- Driver in the Oni V8 (lowest roof) and the Raiden 8: head under the roof, no shoe below, nothing through the bonnet.
- Silver by day on Oni R, Shogin, Ryūjin and Oni V8: clearly silver next to the white Kaminari GT, not white and not dark grey. If not, tune `SILVER` once and rebuild these four.
- SORA guide, Start tab: the Credits page opens, all text readable. `Guides.Check()` and `tools/TestRarityText.luau` find nothing.

Don't repeat city driving, rams, 2 players, cost or old saves.

## Limits
- Don't touch the Super and Hyper placeholders, doors, brake/reverse lights or patch notes: later tasks.
- Stop and report when an upload is refused, or after 2 failed tries on the same problem.
- At most 7 pictures in `Assets/Previews/<date>_cars-sport/`: each new car front 3/4 by day, the five from behind at night, the silver cars next to the Kaminari GT.

## Reply
One line per test, the final `SILVER`, anything that looks wrong next to the previews on `origin/cars`, the commit hash. Add the entry to `PROGRESS.md`. Remind the owner to save the place, not publish.

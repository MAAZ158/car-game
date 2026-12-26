Task: cars-street
Branch: cars-in-game (exists on origin)
Status: READY

# The four Street cars: Kuro Ryū, Kaminari GT, Oni R, Shogin, and a lower driving pose

Same path as `cars-stock`, which worked. Work only in CarGame_MapV2 (place 101347881120570), never the normal place. Publish nothing.

The code is already on this branch, compiled but never run in Studio: the four catalog entries (Kuro Ryū replaces the Vanta Coupe), the seat numbers in `tools/BuildCars.luau`, and the new `DriverPoseController`. Read those, not the whole pipeline.

## Steps
1. The Ginmon work may have run in this place from `map-v2`, which has older scripts. Ask whether that work is saved, and don't start while it is still running. Then stop its Rojo and serve this branch (CLAUDE.md, "Rojo"). Check that `CarCatalog` in the place has `KuroRyu`. Back up `ReplicatedStorage.CarModels` and `ServerStorage.CarMeshes` as `.rbxm`.
2. `git fetch origin cars`, then extract to a temp folder outside the repo; don't commit it:
   `git archive -o <temp>/cars.tar origin/cars Assets/Cars/Kuro_Ryu/Export Assets/Cars/Kaminari_GT/Export Assets/Cars/Oni_R/Export Assets/Cars/Shogin/Export`
3. Upload as in `cars-stock`, same owner, game names only: per car the FBX as a Model and its 4 `*_Overlay.png` as Decals (image id, not decal id). Not `Trim_Color.png`. Write the ids into `tools/CarAssets.luau` under `KuroRyu`, `KaminariGT`, `OniR`, `Shogin`.
4. Run `ImportCar` for each of the four, then `BuildCars` with `Only = "KuroRyu,KaminariGT,OniR,Shogin,Kuro"` (Kuro gets a new seat height). Remove the `VantaCoupe` template. A failed check: fix the cause in the tool, never loosen the check.
5. **Driving pose**, on an R15 avatar in the Kuro: legs stretched to the front, back leaning a little, head upright. If a joint bends the wrong way, turn its sign in `POSE`. Measure the head top above the DriveSeat with the seat not lowered (Kaze RS), set `HEAD_TOP` in `BuildCars`, and rebuild if it is more than 0.05 off. Good when no shoe shows under the Kuro, the head is under the roof and nothing sticks through the bonnet. A very tall hat may still come through. At most 2 rounds of tuning.

## Test (solo playtest; one short 2-player check)
`Config.Dealership.TestSave = true`, set locally and never committed.
- The four new cars: spawn, drive, steer, brake; nothing floats, no grey part; a Body colour changes body, doors and tailgate and leaves glass and trim alone; lamps glow at night.
- Pose: gone after getting out (normal walking); in the 2-player check, the other player sees it too.
- City streets: drive the Kuro and the Oni R about a minute each, over kerbs, a slope and a bridge ramp. Does the underside visibly go into the road, or does the car get stuck?
- 2 players: 3 separate rams on a moving stolen car, set up again before each one. How many count? For one that doesn't, copy its `ChaseService.HitLog` line. Don't change the ram code.

Don't repeat the other `cars-stock` tests (starter pick, showroom, cost, old saves).

## Limits
- Don't touch the Sport, Super and Hyper placeholders, doors, brake/reverse lights or patch notes: later tasks.
- Stop and report when an upload is refused, or after 2 failed tries on the same problem.
- At most 6 pictures in `Assets/Previews/<date>_cars-street/`: each new car front 3/4 by day, the four from behind at night, Kuro with a driver seen from the side.

## Reply
One line per test, the measured `HEAD_TOP`, anything that looks wrong next to the previews on `origin/cars`, the commit hash. Add the entry to `PROGRESS.md`. Remind the owner to save the place, not publish.

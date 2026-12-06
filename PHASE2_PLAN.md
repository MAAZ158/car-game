# Undo the Phase 2 start, restore main, then re-plan Phase 2

## Context
Auto mode was turned on by mistake, and I started building Phase 2 without your approval. Cars no longer load in Studio.
You asked for, in order:
1. A report of everything I changed.
2. A diagnosis of why cars don't load.
3. The Phase 2 work saved on a branch named `phase2-draft`.
4. `main` restored to `a1b42e5`, with Studio matching it.
5. A playtest confirming cars work as before.
6. The full Phase 2 plan, built only after you approve it.

Approving this plan approves **Part A only**, the restore. Part B is shown for review, and I will build nothing from it until you approve it separately after the restore.

---

## 1. REPORT: what was changed for Phase 2 (all checked read-only)

**Git**
- On `main`. No local commits: `origin/main..HEAD` is empty, and HEAD = `a1b42e5` = GitHub.
- The drift commit `a1b42e5` was pushed. It contains no Phase 2 code, because I staged it hunk by hunk to keep Phase 2 out.
- All the Phase 2 work is uncommitted in the working tree:

| File | Change |
|---|---|
| `src/client/Controllers/TestCarPicker.luau` | **deleted** |
| `src/server/Services/DataService.luau` | modified: `AddCar`, `HasPickedBeginner` player attribute |
| `src/server/Services/VehicleService.luau` | modified: test-car request removed, `SeatDriver` added, `carUuid` parameter on `SpawnCar` |
| `src/shared/Config.luau` | modified: `Vehicle.TestCarCooldown` removed, `Garage` block added |
| `src/shared/Remotes.luau` | modified: `RequestTestCar` removed; 4 new remotes |
| `src/server/RateLimit.luau` | new |
| `src/server/Services/DealershipService.luau` | new |
| `src/client/Controllers/BeginnerPickController.luau` | new |
| `src/client/Controllers/GarageController.luau` | new |
| `tools/BuildDealerships.luau` | new |

**Studio place** (current state, read-only check)
- **Scripts:** Rojo synced every file above into the place.
  - Present: `ServerScriptService.RateLimit`, `Services.DealershipService`, the two new Controllers, and `ServerStorage.Tools.BuildDealerships`.
  - Gone: `TestCarPicker`. `VehicleService` no longer has `RequestTestCar`.
  - These scripts are still there after Studio restarted, so the place was saved with them.
- **CarModels:** not changed by Phase 2. All 7 are present, each with A-Chassis Tune, a seat, and the 3.2-wide floor from commit `5b54eba`, which is part of `main`.
- **Workspace.City:** not changed. 1047 `LampPole`s, the same count as the last city build report. The lamp removal never ran.
- **Workspace.Dealerships:** does not exist. Both runs of the builder were blocked, so it never ran.
- **Other changes:**
  - No other instances were created, deleted or edited in edit mode. Everything else ran inside playtests, which don't persist.
  - The Studio-only test profile wasn't changed: nobody picked a car, so `AddCar` never ran.
- **Rojo:** the `rojo serve` process isn't running anymore, and Studio's Output shows "Couldn't connect to the Rojo server".

## 2. DIAGNOSE: why cars don't load
Nothing is broken in CarModels, A-Chassis or how VehicleService spawns a car. **There is no longer any way to get a car:**
- `TestCarPicker` and the `RequestTestCar` remote are removed. That was the only way to spawn a car in Phase 1.
- Phase 2's replacement is the garage menu. It needs `workspace.Dealerships`, which was never built.
  - With no garage terminal, there's no prompt, no menu and no spawn.
  - The beginner pick screen also covers the screen.
  - The server logs one warning: `[DealershipService] workspace.Dealerships missing`.
- **Runtime errors:** none from the scripts in the Phase 2 playtest. The current Output errors are only Rojo connection warnings.

---

## Part A: restore steps (to run after you approve)

**3. Save the work on a branch and put it on GitHub**
1. `git switch -c phase2-draft`.
2. Add this report and plan as `PHASE2_PLAN.md` at the repo root of that branch.
3. `git add -A`, then commit: "Phase 2 draft (untested, not approved): dealerships, garage, beginner pick + plan".
4. `git push -u origin phase2-draft`. The branch appears on GitHub next to `main`.

`main` is not pushed. It doesn't change: it stays at `a1b42e5`, which is already on GitHub.

**4. Restore main**
- Run `git switch main`. Main is already at `a1b42e5` with no local commits, so switching leaves a clean working tree that matches GitHub. No reset is needed.
- Check: `git status` is clean, and `git rev-parse HEAD` = `a1b42e5` = `origin/main`.

**Resync Studio**
- Start `rojo serve` again in the background. If the Studio plugin doesn't reconnect by itself, you click **Connect**.
- Then check the place matches `main`, read-only:
  - `TestCarPicker` is back, and `Remotes` has `RequestTestCar`.
  - `VehicleService` has `onTestCarRequest` again.
  - `DealershipService`, the 2 new Controllers and the `BuildDealerships` tool are gone.
- **Leftover Rojo may not remove:** `ServerScriptService.RateLimit`. It sits directly under ServerScriptService, which the project marks `$ignoreUnknownInstances = true`. If it's still there:
  1. Print its source; it's my own file and also saved on the branch.
  2. Delete that one ModuleScript.
- **CarModels and City:** no rebuild. Neither was changed (see step 1), and rebuilding would only add churn.
- **You, afterwards:** save the place. Also publish it if the live game was published while it had the Phase 2 scripts.

**5. Confirm with a playtest** (real input)
- The test car picker shows. A real mouse click spawns a Bolt Mini, and a real E gets you in.
- Bolt 0–100 is about 7.4–7.5 s.
- W + D from a standstill drives off smoothly. Before: 0 → 59 km/h in about 4 s, no jammed wheels.
- Drift at 100 km/h: the boost fires after 1 s, and speed is about 74–82 after 2–3 s.
- No errors in the Output.

I'll report the numbers, then stop.

**Not needed from you:** I'll add nothing to PROGRESS.md and make no commit on `main` for the restore, because `main` doesn't change.

---

## Part B: Phase 2 plan (for review only; not approved by this plan)
This is the plan you approved earlier, unchanged except for the "Changes after the first attempt" section.

### Context
Every player gets a dealership plot with a mini garage. Players own cars: a beginner pick on first join, then they take a car out of the garage and drive it back in to store it. The Phase 1 test-car picker goes away.

**Done when:** a brand-new player joins at their dealership, picks a beginner car (it saves), spawns it in their garage, drives out into the city, drives back in to store it, and everything is still there after rejoining.

**What already exists and gets reused:**
- **Plot markers:** 20 `DealershipPlot` markers (110 × 120, −Z faces the road, road edge 8 studs out, no curbs). Each has a sign whose poles stand at x ±18.
- **Data:** the DataService template already has `Cars`, `Dealership.GarageSize = 5` and `HasPickedBeginner`.
- **VehicleService:** `SpawnCar` gives one active car per player. `Despawn` refuses Hot or in-chase cars. Cars despawn when their owner leaves.
- **CarCatalog:** the 3 beginner cars and their stats.

### Key design choices
- **Stored is the default:** saved data never marks a car as out. A car in the world is just a model with a `CarUuid` attribute. Storing it, the owner leaving, or a shutdown or crash despawns it, and it is back in the garage. Nothing can get stuck or be lost.
- **One car out at a time.** Spawning another returns the first, unless it is Hot or in a chase.
- **Garage limit:** `GarageHasRoom(player)` = cars in the garage < `Dealership.GarageSize`. It is checked from Phase 3 on.

### 1. Geometry: `tools/BuildDealerships.luau`
A one-time edit-mode tool, like BuildCity. It creates `workspace.Dealerships.<PlotId>`, and re-running it rebuilds only that folder. Coordinates below are plot-local.

**Buildings:**
- Showroom: x −50…0, z −50…−10, 18 tall, with a glass front.
- Office: x −50…−15, z −10…20, 12 tall.

**Mini garage:**
- Inner space x 19…41 (22 wide) by z −50…−20 (30 deep), 11 tall.
- Walls on the left, right and back, plus a roof.
- The front is an open bay facing the road. Cars are 7.2 × about 16 studs.
- The driveway runs 10 studs over the plot plus the 8-stud gap to the road.

**Invisible markers the server reads:** `GarageZone`, `GarageSpawn`, `GarageTerminal` and `PlayerSpawn`.

**Driveway check:**
- The tool only **lists** street lamps standing in a driveway (`REMOVE_LAMPS = false`).
- Removing them needs your explicit OK per run.
- Any other blocker found there is reported and left alone.

### 2. Server
**`DealershipService` (new)**
- **Plot assignment:**
  - A random free plot on join; it's freed on leave. The player gets a `PlotId` attribute.
  - If no plot is free, it warns.
- **Spawning at the dealership:** on every `CharacterAdded`, `RequestStreamAroundAsync`, then pivot the character to `PlayerSpawn`.
- **"Garage" ProximityPrompt** on each terminal (E on PC, tap on mobile, range 10).
  - It works only for the plot owner, and other players' clients hide it.
  - Triggering it fires `OpenGarage(list)`.
- **`SpawnOwnedCar(uuid)` checks:**
  1. Rate limit / cooldown of 3 s.
  2. You own the uuid.
  3. You're within 40 studs of your own garage.
  4. The bay isn't blocked by another car.

  On success it calls `SpawnCar` at `GarageSpawn` with `CarUuid`, then seats you automatically with `VehicleService.SeatDriver`. On failure the client gets a `Notify` toast.
- **Drive-in storing:** a loop checks 5 times a second.
  - A car is marked `LeftGarage` once it has been outside its owner's garage zone.
  - If it then comes back inside **its owner's own** zone and `CanStore` passes, the driver is moved to `PlayerSpawn` and the car despawns.
  - Driving into another player's garage does nothing.
- **Safe flag:** the same loop sets an `InDealership` attribute on any car inside any plot.
- **Hooks for later phases:**
  - `CanStore` refuses Hot cars; Phase 5 adds the `DealershipLockTime` check.
  - `GetGarageZone`, for the chase delivery point.
  - `GarageHasRoom`.
- **`PickBeginnerCar(carId)` checks:** rate limit, data loaded, `HasPickedBeginner` still false, and `carId` is a beginner car. Then `AddCar`, set `HasPickedBeginner = true`, and the player attribute.

**`DataService`**
- `AddCar(player, carId)` → uuid. The record follows the §16 schema, keyed by a GUID.
- Sets a `HasPickedBeginner` player attribute when data loads.

**`RateLimit`:** a minimum time between calls, per player and per key. Every new remote handler calls it first.

**`VehicleService`**
- Remove the test-car request.
- Add the `carUuid` parameter.
- Add `SeatDriver`.

**`Config`:** add `Garage = { SpawnCooldown = 3, PickCooldown = 1, RequestRange = 40, PromptRange = 10 }` and remove `Vehicle.TestCarCooldown`.

### 3. Remotes
- Remove `RequestTestCar`.
- Add `PickBeginnerCar` and `SpawnOwnedCar` (client → server), plus `OpenGarage` and `Notify` (server → client).
- No `StoreCar` remote: storing is detected on the server.

### 4. Client
- Delete `TestCarPicker`.
- **`BeginnerPickController`:** a full-screen picker with 3 cards showing the 6 stats and a large Pick button. It fits a phone in landscape.
- **`GarageController`:** the owned-car list (an "OUT" tag on the car in the city), a Close button, `Notify` toasts, and hiding other players' garage prompts.

### 5. Tests (real input)
1. **Fresh player:** reset only the Studio test profile (you OK this). The player spawns at their own `PlayerSpawn`, and the pick screen shows on PC and on a phone in the simulator.
2. **Pick** Pacer Hatch with a real click. Data shows 1 car with `IsBeginner`, and `HasPickedBeginner` is true. A second pick is ignored.
3. **Garage menu** with real E: a screenshot on PC and mobile. Clicking the car spawns it in the garage with the player seated.
4. **Drive out** with W: `LeftGarage` turns true and `InDealership` turns false on the road.
5. **Drive in** with W (the lining-up is scripted): the car is stored, the player is at `PlayerSpawn`, and data still has the car.
6. **Rejoin:** no pick screen, and the car is in the menu and drives.
7. **Abuse checks:** a bad uuid, a request from far away, spamming, a second pick, and driving into someone else's garage all do nothing.
8. **Wrap-up:** add PROGRESS.md, commit and push, and remind you to publish.

### Changes after the first attempt
- **Build order: geometry first, and you run it.**
  - Step 1 is that **you** run `BuildDealerships` in Studio's command bar, unless you grant `execute_luau` permission. The auto-mode check blocks me from running it.
  - The code that removes `TestCarPicker` only lands after the garage exists and works, so no state is left without a way to get a car.
- **Work on a branch:** Phase 2 continues on `phase2-draft`. It's merged into `main` only after the done-test passes and you approve.
- **`RateLimit` moves** to `src/server/Util/RateLimit.luau`. That's a filesystem folder, so Rojo removes it cleanly if it's ever deleted, unlike the root of ServerScriptService.

# Progress Log

## 2026-12-06 — Phase 1 plan (revised) — AWAITING APPROVAL, not built yet

**Done when:** a player can spawn any test car, drive across the city's districts, drift for a boost on PC and mobile, and see the city change from day to night. All of it streams smoothly on a simulated phone.

### 1. Map size
Top speeds per rarity (studs per second, stored in CarCatalog):

| Rarity | Top speed | Time to cross the map at top speed |
|---|---|---|
| Stock | 110 sps | ~2 min 50 s |
| Street | 135 sps | ~2 min 20 s |
| Sport | 160 sps | ~2 min |
| Super | 185 sps | ~1 min 45 s |
| Hyper | 210 sps | ~1 min 30 s |

- Hyper: 210 sps × 90 s = 18,900 studs of road. Roads are about 15% longer than a straight line, so the map is about **16,000 × 16,000 studs**, centred on (0, 0) (everything within ±8,000, so physics stays stable).
- Trade-off: that's big for 20 players (dealerships about 3,500 studs apart). If playtests feel empty, lower Hyper's top speed rather than rebuild the map. For example, 160 sps gives a map of about 12,500 × 12,500.

### 2. City layout: districts (neon night city, Tokyo street-racing vibe)

| District | Where | Feel | Roads |
|---|---|---|---|
| Neon Downtown | Centre, ~4,000 × 4,000 | Tall towers, the most neon and signs | Tight 30-stud streets, 14-stud alleys for losing chasers |
| Docks / Industrial | East coast | Warehouses, container rows, cranes, dim lights | Wide 50-stud roads, container mazes |
| Hills / Touge pass | North-west | Winding mountain road with switchbacks and drops, few lights | One 24-stud winding two-lane road |
| Residential | South-west | Low houses, quieter | 36-stud streets |
| Open Lots / Meet Spot | North | Big car parks for car meets and spawns | Open tarmac |
| Airfield Straight | South | A 4,000-stud dead-straight road for racing later | 60 studs wide |
| Highway | Ring around the city, plus an elevated expressway through downtown | Fast chases | 80 studs wide, on/off ramps into every district |

- **Neon signs** (tagged `NeonSign`) go on building fronts: densest downtown and in alleys, a few at the docks and lots, none in the hills.
- **Streetlights** (tagged `StreetLight`): about every 150 studs on main roads and the highway, every 80 studs downtown, sparse on the touge.
- Both are greybox parts for now; real art comes in Phase 12.

### 3. Dealerships and spawn points
- 20 `DealershipPlot` spots spread across districts, each 2,500–4,000 studs from its nearest neighbour: roughly 4 downtown, 3 docks, 2 hills, 4 residential, 3 lots, 2 airfield side, 2 along the highway. A distance report will show none is stuck far from everything.
- About 36 `CarSpawnPoint` markers, at least 4 per district, mixing alleys and wide roads.

### 4. StreamingEnabled (big map on mobile)

| Setting | Value | Why |
|---|---|---|
| StreamingEnabled | on | Required for this map size |
| StreamingTargetRadius | 2,048 studs | At 210 sps you cover about 2,000 studs in 10 s |
| StreamingMinRadius | 512 studs | The 400-stud chase zone always stays loaded |
| StreamOutBehavior | Opportunistic | Frees memory on phones |
| StreamingIntegrityMode | PauseOutsideLoadedArea | Brief pause instead of driving into the void |
| Car models | ModelStreamingMode = Atomic | A car always streams in whole |

Rule for all client code: use WaitForChild and CollectionService "added" signals; never assume a part already exists on the client. The server always has the whole map.

### 5. Day-night cycle
- **LightingService (server)** advances `Lighting.ClockTime` and sets an `IsNight` attribute.
- **LightingController (client)** switches the tagged lights on each device:
  - Night: neon signs, streetlights and car headlights on; purple-blue fog and more saturated colours.
  - Day: normal sun, lights off.
- For phone performance, signs and lamp heads use the glowing Neon material. Real light sources only downtown and on headlights, with shadows off.
- New Config values: `DayNight = { CycleMinutes = 20, NightStart = 18.5, NightEnd = 6.0 }`.

### 6. Driving feel (semi-realistic, forgiving)
- A-Chassis tuning per car: weight goes up with rarity, strong brakes, ABS and traction control on, speed-sensitive steering.
- Mobile: check what this A-Chassis version offers on touchscreens. If it's weak, add on-screen throttle, brake and steering controls.

### 7. Drift and boost
- `DriftController` uses ContextActionService: Left Shift on PC, an on-screen button on mobile, B on gamepad.
- Holding drift lowers rear tyre grip. It counts as drifting only while speed is at least `MinSpeed` and the slide angle is at least `MinSlipAngle`.
- After `MinDriftTime` (1.5 s) of drifting: top speed +`BoostPercent` (10%) for `BoostDuration` (2 s), then `BoostCooldown` (5 s). A small indicator shows boost and cooldown.
- New Config values: `Drift = { MinDriftTime = 1.5, BoostPercent = 0.10, BoostDuration = 2, BoostCooldown = 5, MinSlipAngle = 15, MinSpeed = 30 }`.
- The boost runs on the driver's device. Server-side speed checks against cheating come in the Phase 12 anti-exploit review.

### 8. VehicleService: replace rule
- Each player has at most one active, safe car. A new spawn despawns the old one only if its `State` isn't `Hot` and `InChase` isn't true; otherwise the old car stays.
- `Despawn()` itself refuses to remove a Hot or in-chase car.
- From Phase 4, a stolen car is taken off the owner's active-car slot entirely.

### 9. Build approach
- **A-Chassis:** search the Creator Store, show the asset, scan every script for `require(<number>)`, `loadstring`, `getfenv`/`setfenv`, obfuscated text and HttpService. Nothing is inserted without approval.
- **City generator:** `tools/build_city.luau` in the repo, run through the Studio MCP; output under `Workspace.City` in the place file (about 8,000–10,000 parts).
- **New code:**
  - `src/shared/Remotes.luau`
  - `src/server/Services/VehicleService.luau`, `LightingService.luau`
  - `src/client/Controllers/DriftController.luau`, `LightingController.luau`, a temporary `TestCarPicker`, mobile controls if needed
  - Config additions; car stats (top speed, weight) in CarCatalog

### 10. Tests
1. `rojo build` passes; map size, plot spacing and spawn-point counts check out.
2. All 7 cars spawn with the right attributes. Measure each car's top speed on the airfield straight against CarCatalog, and work out the Hyper crossing time.
3. Drift: grip drops, boost starts after 1.5 s, lasts 2 s, then 5 s cooldown. Test with PC keys and the mobile touch button.
4. Day-night: shortened cycle; day vs night screenshots downtown.
5. Mobile: phone device simulator, memory and frame rate at top speed on the highway.
6. Replace rule: set a car to Hot, spawn again, both cars exist.
7. A human drives it to judge the feel.

**Approval points:** the A-Chassis asset, the day/night look, and the driving/drift feel.

## 2026-12-06 — Review fixes before Phase 1 — DONE

- Added `src/client/Main.client.luau`: client controller loader (mirrors Main.server; loads ModuleScripts in a `Controllers` folder if it exists). Fresh clones now have `src/client`; verified a fresh clone builds with `rojo build`.
- CarCatalog: added Hyper placeholder `AurexZenith` (Aurex Zenith, $180,000). Every rarity in `Config.RarityWeights` now has at least one car (checked in playtest).
- DataService: Studio uses store `PlayerData_Studio`; live servers use `PlayerData_v1`. Studio tests never touch live data. (The Phase 0 1234 test wrote to `PlayerData_v1` from Studio, then reset to 1000.)
- DataService: comment that all cash changes must go through `AddCash` so leaderstats stays in sync.
- Removed the UTF-8 BOM from `.gitignore`.
- Deleted the leftover `StarterPlayer.StarterPlayerScripts.Client` LocalScript (source: `print("[car game] client synced via Rojo")`).
- `rbxassetid://203785492` is a Creator Store **sound**, "Pop Close Sound" by Zyleak. Nothing in the place references it (edit DataModel, server or client at runtime). The warning also fires in edit mode with no playtest running → most likely a Studio plugin loading the sound as an image. Not part of the game; left alone.
- Playtest: data loads (Cash 1000, leaderstats in sync), ProfileStore says data will be saved, no errors.

## 2026-12-06 — Phase 0 retest — PASSED

- Studio API access turned on. Log: `[ProfileStore]: Roblox API services available - data will be saved`.
- Start: Cash = 1000 → set to 1234 via `DataService.AddCash` → stopped playtest → started again → loaded Cash = 1234. No errors in logs.
- Test data reset back to 1000 afterwards.
- Project pushed to GitHub so a second developer can work on it.
- **Next step:** Phase 1 (city greybox + driving).

## 2026-12-06 — Phase 0 (Foundations) — FAILED (blocked: Studio API access off)

**Built**
- Rojo 7.7.1 pinned in `rokit.toml`; `default.project.json` maps `src/server` → ServerScriptService, `src/packages` → ServerScriptService.Packages, `src/shared` → ReplicatedStorage.Shared, `src/client` → StarterPlayerScripts (all with `$ignoreUnknownInstances`, so Rojo won't delete place content it doesn't manage).
- `src/shared/Config.luau` — design doc §15 values.
- `src/shared/CarCatalog.luau` — 6 fictional placeholder cars (3 beginner Stock: BoltMini, PacerHatch, RookWagon; VantaCoupe Street; KestrelGT Sport; NyxSpectre Super).
- `src/packages/ProfileStore.luau` — MadStudioRoblox/ProfileStore @ 45c9847.
- `src/server/Services/DataService.luau` — ProfileStore session per player (store `PlayerData_v1`, §16 schema template), kick on load failure, `GetData`, `AddCash`, Cash in leaderstats.
- `src/server/Main.server.luau` — service loader (Init all, then Start all).
- `.gitignore`, `git init`, design doc copied in.

**Studio changes**
- Deleted leftover `ReplicatedStorage.Shared` ModuleScript (source: `return {}`) — it shadowed the Shared folder and broke requires.
- Deleted leftover `ServerScriptService.Server` Script (source: `print("[car game] server synced via Rojo")`).

**Test results**
- `rojo build` — OK.
- Playtest: player starts with Cash = 1000 (leaderstats and profile data) — OK.
- Save/rejoin test — NOT RUN. Log: `StudioAccessToApisNotAllowed ... [ProfileStore]: Roblox API services unavailable - data will not be saved`. ProfileStore fell back to mock data.

**Bugs fixed**
- ProfileStore first download (PowerShell redirect) added a UTF-8 BOM → parse error U+FEFF. Re-downloaded via bash; all source files verified BOM-free.

**Known / open**
- Leftover `StarterPlayer.StarterPlayerScripts.Client` LocalScript (prints "[car game] client synced via Rojo") still in the place; not deleted (not approved yet).
- Repeated warning `rbxassetid://203785492 ... Asset type does not match` comes from something already in the place, not from our code.

**Next step**
- Turn on Game Settings → Security → Enable Studio Access to API Services (place must be published), then rerun: start → Cash 1000 → set 1234 → stop → start → Cash 1234. Then Phase 1.

# Plan: Car Game — Rojo setup + full phase roadmap (build Phase 0 now)

## Context
The user has a locked design doc (`Car_Game_Design_Doc.md`) for a Roblox car-dealership game built around bidding, stealing and chases. Development uses Roblox Studio + **Rojo**: code lives in files and syncs into Studio, while the city and car models live in the place file (built with the Studio MCP). The project folder `g:\roblox games\claude projects` is empty. `rokit 1.2.0` and `git` are installed; Rojo is not yet added. The design doc stays the spec for every rule and number. This plan maps each phase to the files, remotes and checks that build it. **This session builds Phase 0 only**, as the doc's §0 rule says; each later phase gets its own detailed plan when we reach it.

## Conventions (all phases)
- **Rojo layout (`default.project.json`):**
  - `src/server` → `ServerScriptService` (`Main.server.lua`, `Services/*.lua`)
  - `src/shared` → `ReplicatedStorage.Shared` (`Config`, `CarCatalog`, small shared helpers)
  - `src/client` → `StarterPlayer.StarterPlayerScripts` (`Main.client.lua`, `Controllers/*.lua`)
  - `src/gui` → `StarterGui` (only if UI is built in code; UI made in Studio stays in the place file)
  - `src/packages` → `ServerScriptService.Packages` (ProfileStore)
  - `ReplicatedStorage.Remotes` is created in code by a tiny `Remotes` module (shared) so remotes are declared in one place
- **Service pattern:** each service is a ModuleScript with `Init()` (and optional `Start()`). `Main.server.lua` requires every module in `Services/` and calls `Init` on each, then `Start` on each. The client works the same way with Controllers.
- **Server-authoritative:** remotes carry requests only. Every handler checks rate limit → distance → ownership/cash → timers. One shared `RateLimit` helper (per player, per remote, using a token bucket) is added the first time a remote exists (Phase 2).
- **All numbers come from `Config`** (doc §15). New tunables get added there, never hard-coded.
- **Car instance tagging:** every spawned car model gets attributes `CarId`, `OwnerUserId`, `Rarity`, and `State` (`Parked`/`Driven`/`Hot`/`InDealership`/`WorldSpawn`). Services read and write these attributes, so the client can show them without extra remotes.
- **Progress log:** `PROGRESS.md` gets an entry after each session (doc §0).

---

## Phase 0 — Foundations ← BUILD NOW
**Files**
- `rokit.toml` (`rokit init`, `rokit add rojo-rbx/rojo`), `.gitignore`, `git init`
- `default.project.json` (layout above)
- `Car_Game_Design_Doc.md` (copied in), `PROGRESS.md`
- `src/shared/Config.lua`: the exact §15 table
- `src/shared/CarCatalog.lua`: 6 placeholder fictional cars, e.g. 3 beginner Stock cars (`Bolt Mini`, `Pacer Hatch`, `Rook Wagon`), plus one Street, one Sport and one Super. Fields: `Id, Name, Rarity, BaseValue, IsBeginner, ModelName`. Hyper is added later.
- `src/packages/ProfileStore.lua`: the single file from the MadStudioRoblox/ProfileStore GitHub repo
- `src/server/Services/DataService.lua`: profile template = the §16 schema with `Cash = Config.StartingCash`; loads on PlayerAdded, releases on PlayerRemoving, kicks if loading fails; `GetData(player)`, `AddCash(player, n)`; mirrors Cash to `leaderstats`
- `src/server/Main.server.lua`: the service loader

**Studio setup (user):** run `rojo plugin install`, open or create the place, turn on Game Settings → Security → *Enable Studio Access to API Services*, run `rojo serve`, then click Connect.

**Done when:** a new player has Cash = 1000; after changing Cash and rejoining, the new value persists.

## Phase 1 — City greybox + driving
- **Place (Studio MCP):** a greybox city (road grid, blocks, intersections, open lots, sized for 20 players), parts tagged `CarSpawnPoint` (for Phase 3) and 20 `DealershipPlot` anchors (for Phase 2).
- **Chassis:** insert A-Chassis from the Creator Store (preview it first) and build one template car per CarCatalog `ModelName` into `ReplicatedStorage.CarModels`.
- **Server:** `VehicleService.lua`: `SpawnCar(player, carId, cframe)` / `Despawn`, sets network owner to the driver, sets attributes.
- **Client:** `DriftController.lua` (hold Shift/button → lower rear tyre friction), `SpeedometerController.lua`.
- **Remotes:** `RequestTestCar` (debug only, removed in Phase 2).
- **Done when:** a player can spawn a test car, drive around the city and drift.

## Phase 2 — Dealerships + beginner cars
- **Server:** `DealershipService.lua` (assigns a plot on join and frees it on leave, sets the plot's spawn point, and keeps a safe zone volume so any car inside gets `State=InDealership`); `GarageService` logic inside DealershipService (stores cars, spawns an owned car at the plot exit, drives a car in to store it).
- **Data:** a new car record gets a generated UUID (`HttpService:GenerateGUID`), `AcquiredAt = os.time()`, `IsBeginner`.
- **Client:** `BeginnerPickController.lua` (picks 1 of 3 on first join), a simple garage list UI.
- **Remotes:** `PickBeginnerCar`, `SpawnOwnedCar`, `StoreCar`. The `RateLimit` helper is added here.
- **Done when:** a new player picks a beginner car, it saves, and they can spawn it from their dealership.

## Phase 3 — Random spawns + bid-or-steal
- **Server:** `CarSpawnService.lua`: a loop with a random interval (`Spawn.IntervalMin/Max`) and a weighted roll (`RarityWeights`); picks a random `CarSpawnPoint`; broadcasts a zone centre offset randomly inside `RadiusSize`; starts the 15s countdown when the first player is within `InteractRange`; takes bids (min bid = car `BaseValue`, no cap — `BidCaps` removed in Phase 3; cash checked when the bid is placed and again when the countdown ends, earliest bid wins a tie, money removed); despawns after `DespawnAfter`.
- **Server:** `StealService.lua` (part 1): `StartUnlock(player, car)` records the start time and target-zone size by rarity; `SubmitUnlock(player, hits, elapsed)` checks the result is plausible (minimum time per hit, attempt count).
- **Client:** `SpawnAlertController`, `BidController`, `UnlockBarController` (the marker-and-zone minigame, `UnlockHitsNeeded` hits, a miss resets progress).
- **Remotes:** `CarSpawned` (S→C), `CountdownUpdate` (S→C), `PlaceBid`, `StartUnlock`, `SubmitUnlock`.
- **Done when:** spawned cars can be won by bidding or stolen with the unlock bar, and the winner owns the car in their data.

## Phase 4 — Stealing player cars
- **Server:** `StealService.lua` (part 2): a Heartbeat check per thief–target pair: target speed below `JackSpeedThreshold` for `JackHoldTime` with the thief within `JackRange` opens the jack window. Cars left in the city skip this step. When the unlock starts, the owner gets an alert. The steal cancels if the owner speeds up or leaves range. On success: eject the driver, move ownership to a pending/hot state, `State=Hot`.
- **Safe rules (one function `IsStealable(carRecord, model)`):** not beginner, not `InDealership`, `LockedUntil < now`, `ProtectedUntil < now`, not a chase cutscene car.
- **Client:** `StealAlertController` (owner warning), jack-window prompt.
- **Remotes:** `StealAlert` (S→C), reuse `StartUnlock`/`SubmitUnlock`.
- **Done when:** one player can steal another's car in the city, and every safe rule blocks stealing correctly.

## Phase 5 — Chase system
- **Server:** `ChaseService.lua`: a chase object `{carId, owner, holder, phase, hp, chasers{}, hitsBy{}, startedAt}`.
  - Owner cutscene (`CutsceneTime`), then the owner picks a car, which spawns marked as the cutscene car.
  - A zone of `ZoneRadius` follows the car; players inside get an invite during the first `JoinWindow` seconds; at most `MaxChasers`.
  - Hit detection on the server: on `Touched` between a registered chaser's car and the hot car, check relative speed ≥ `HitMinRelSpeed` and the per-chaser `HitCooldown`, then subtract `DamagePerHit`.
  - Phase 1 / Phase 2 rules, `OwnerHitsToRecover`, the 1-minute dealership lock (`DealershipLockTime`, enforced by DealershipService), the leave rule, the `MaxDuration` timeout.
  - Ownership moves in DataService only when the chase ends. A pending steal is held in memory; if the server shuts down, the car stays with the owner.
- **Client:** `ChaseHUDController` (HP bar, zone ring, timer), `ChaseInviteController`, owner cutscene camera.
- **Remotes:** `ChaseStarted`, `ChaseInvite`, `JoinChase`, `ChaseUpdate`, `ChaseEnded`, `PickCutsceneCar`.
- **Done when:** a full chase works in a 3+ player test with every outcome (thief keeps, chaser takes, owner recovers, leave, timeout); tested with the Studio MCP `multiplayer_playtest`.

## Phase 6 — Core economy → MVP PLAYTEST
- **Server:** `EconomyService.lua`: `InstantSell(player, carId)` (pays `InstantSellPercent` × value, and the car must be in the dealership), `GetNetWorth(player)` (cash + the sum of each car's value), updates the `leaderstats` NetWorth value.
- **Remotes:** `InstantSell`.
- **Done when:** players can sell cars and see a net worth leaderboard. Then playtest the steal → chase loop with 4–5 friends.

## Phase 7 — Showroom trading
- EconomyService/DealershipService: the `ForSale`/`SalePrice` toggle, limited to the display slot count; buying in person (a ProximityPrompt at the display spot, with a server distance check); `SalesTax`; the protection rule (`price ≥ ProtectionMinPricePercent × value` and the seller owned it ≥ `ProtectionMinOwnedHours`), which sets `ProtectedUntil`; badge text on the listing.
- **Remotes:** `SetForSale`, `BuyListedCar`.

## Phase 8 — iPad UI
- `IPadController` with one module per app (Market, Travel, Alerts, Garage, My Dealership, Raceboard, Leaderboard, Texts, Updates). Most apps read from existing remotes; new ones are `GetMarketListings` (RemoteFunction) and `SendText`, which is filtered with `TextService:FilterStringAsync`, as Roblox requires.

## Phase 9 — Dealership upgrades
- `Dealership.Upgrades` in data; upgrade costs in Config. Display slots and garage size are limits that are already checked. Staff are NPCs that walk to listed cars. The detailing, tuning and repair bays change `Customization`/`Tuning`/value; tuning stays within the car's heat class.
- **Remotes:** `BuyUpgrade`, `ApplyDetailing`, `ApplyTuning`, `RepairCar`.

## Phase 10 — Racing
- `RaceService.lua`: tracks as checkpoint parts in the place; heats are filtered by rarity, and locked cars are kept out of Heats 4–5; the prize pool is paid by the game (top 3 get 50/30/20) with a daily cap per player in `RaceStats`; Raceboard challenges with wagers (check Roblox policy first, doc §18); the Friday Heat 5 event grants `Freeze` (`ExpiresAt`, one use a day), and the freeze is wired into StealService.
- **Remotes:** `JoinRace`, `RaceUpdate`, `PostChallenge`, `AcceptChallenge`, `UseFreeze`.

## Phase 11 — Monetisation
- `MonetizationService.lua`: car lock with Robux (a Developer Product using `ProcessReceipt`, which grants the lock idempotently through the profile) or cash (`CashLockPercent`), setting `LockedUntil = now + LockDays`; fast travel (Robux), blocked during a chase, in a hot car or while your car is being unlocked; cosmetics.
- **Remotes:** `BuyLock`, `FastTravel`.

## Phase 12 — Polish & launch prep
- Real art and models with fictional branding, sounds, VFX, mobile controls (drift button, iPad scaling), an anti-exploit review of every remote, a 20-player performance test (MCP micro-profiler).

---

## Verification (Phase 0, this session)
1. `rojo build -o build/test.rbxl` succeeds, which shows the project file is valid.
2. With Rojo connected in Studio: start the MCP `solo_playtest`, then use `eval_server_runtime` to check that the player's `leaderstats.Cash == 1000` and that the profile is active.
3. Set Cash to 1234, stop the playtest, play again, and confirm it still reads 1234. Check that `get_runtime_logs` shows no errors, then reset the test data.
4. Add the session entry to `PROGRESS.md` (what was built, files, bugs, next step = Phase 1).

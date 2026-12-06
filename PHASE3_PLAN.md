# Phase 3 plan: random spawns + bid-or-steal (design doc §4, §6, §7)

Status: **waiting for approval. Nothing is built yet.**

**Done when** (doc §17): spawned cars can be won by bidding or stolen with the unlock bar, and the winner owns the car in their data.

**Decisions** (your answers):
- **Steal = deliver to keep.**
  - A stolen spawn car is Hot.
  - The thief must wait `Steal.DealershipLockTime` (120 s), then drive it into their own garage. Only then is it saved to their data.
  - If they leave the game, or the car is destroyed first, it's gone.
  - Phase 5 adds the chase without changing this rule.
- **Bids: only the winner pays.**
  - A bid must be more than the current top bid, at most your cash, and at most `BidCaps[rarity]`.
  - When the countdown ends, the top bidder pays. If they can't afford it any more, the car goes to the next-highest bidder who can.
  - Money paid leaves the game. Losing bidders pay nothing.
  - A steal during the countdown cancels all bids; nobody pays.

**Reused from Phases 1–2:**
- **Config:** `Config.Spawn`, already tuned in Phase 1:
  - Interval 75–105 s, Countdown 15, DespawnAfter 120, RadiusSize 300, InteractRange 12, MaxActiveSpawns 2.
  - Also `RarityWeights`, `BidCaps`, `Steal.UnlockHitsNeeded = 3` and `Steal.DealershipLockTime`.
- **Spawn points:** 36 `CarSpawnPoint` markers in the city.
- **`VehicleService`:** `SpawnCar`, `SeatDriver`, `IsProtected` (Hot cars are never despawned) and the replace rule.
- **`DealershipService`:**
  - Drive-in store loop.
  - `CanStore`, which already has a `shortcut:` note for the Phase 5 lock check; Phase 3 adds that check now.
  - `GarageHasRoom`.
  - `notify`.
- **Server helpers:** `DataService.AddCar` / `AddCash` and `Util/RateLimit`.

#### 1. Server: `CarSpawnService` (new)
- **Spawn loop:**
  - Every random `IntervalMin..IntervalMax` seconds, while fewer than `MaxActiveSpawns` spawns are active:
    1. Roll a rarity with `RarityWeights`.
    2. Pick a random non-beginner car of that rarity from `CarCatalog`.
    3. Pick a free `CarSpawnPoint`, one with no car within 30 studs.
  - If the catalog has no car of the rolled rarity, re-roll.
- **World car:** spawned through a new `VehicleService.SpawnWorldCar(carId, cframe)`.
  - It's the same build as `SpawnCar`, but with no owner and no "Drive" prompt.
  - It has `State = "WorldSpawn"` and a `SpawnId` attribute.
  - The car is anchored until it's won or stolen, so nobody can push it away.
- **Alert to everyone:** a `CarSpawned` event with the spawn id, rarity, car name and **zone centre**.
  - The zone centre is the real spot moved randomly by up to `RadiusSize / 2`, so the circle always contains the car.
  - Players who join later get the active spawns.
- **First arrival:**
  - A 5 Hz check: the first living player within `InteractRange` of the car starts the `Countdown` (15 s).
  - `CountdownUpdate` goes to everyone (seconds left and the top bid).
- **Bidding:** the `PlaceBid(spawnId, amount)` handler checks, in order:
  1. Rate limit.
  2. An integer amount.
  3. The countdown is running.
  4. The player is within `InteractRange`.
  5. The amount is more than the top bid and at most `BidCaps[rarity]`.
  6. The amount is at most the player's cash.
  7. `GarageHasRoom`.

  Ties can't happen, since a new bid must beat the top bid, so the earliest bid wins.
- **End of countdown:**
  1. Walk the bids from highest to lowest. The first bidder who's still in the game, can pay (`AddCash(-amount)`) and has garage room wins.
  2. The winner gets `DataService.AddCar`. The world car becomes their active car: `OwnerUserId`, `CarUuid`, `State = "Parked"`, unanchored, and a Drive prompt.
  3. The replace rule applies, so their previous safe car returns to the garage.
  4. Everyone gets a "Sold to X for $Y" toast.
- **Nobody wins:** with no bids and no steal, the car keeps waiting. It despawns `DespawnAfter` seconds after it spawned. Spawns already in a countdown finish the countdown first.

#### 2. Server: `StealService` part 1 (new; spawned cars only)
- **`StartUnlock(spawnId)` checks:**
  - Rate limit.
  - Within `InteractRange`.
  - The car is a WorldSpawn and not already being unlocked by someone else (one thief at a time).
  - The player's garage has room.

  It records the start time and returns the target zone width for the car's rarity.
- **`SubmitUnlock(spawnId, presses)`:** `presses` is a list of each press's time since the start plus hit/miss.
  - **Plausible means all of these:**
    - At least `UnlockHitsNeeded` hits in a row at the end.
    - Each press at least `Steal.MinPressGap` apart.
    - The total time is at least the server's own elapsed time minus a ping allowance, and not more than `UnlockTimeout`.
    - At most `MaxUnlockPresses` presses.
  - If plausible and the player is still in range, **the steal succeeds**:
    1. Bids are cancelled.
    2. The car becomes `State = "Hot"` with `OwnerUserId` = thief, `StolenAt` = now and `HotSpawnCar = true`. It isn't added to the thief's data.
    3. The car is unanchored, and the thief is seated with `SeatDriver`.
  - Otherwise the unlock ends, and the player can try again.
- **Known limit:** the client decides whether each press is a hit; the server checks timing only. The doc §16 asks only for a plausibility check. This gets a `shortcut:` comment, to be upgraded to a server-side marker if exploits show up.
- **Delivery:** `DealershipService.CanStore` gets one new case. A Hot car with `HotSpawnCar` can be stored once `now - StolenAt >= DealershipLockTime` and the garage has room.
  - Storing calls `AddCar` first, then stores the car as usual.
  - Before the lock time ends, driving into your garage shows "Wait Ns before you can store this car".
- **Thief leaves the game:** `CarSpawnService` destroys their Hot spawn car directly, since `Despawn` refuses Hot cars on purpose.

#### 3. Config additions
- `Spawn.ZoneJitter = 150` (half of RadiusSize).
- `Spawn.MinBidStep = 50`.
- `Spawn.CountdownTick = 0.2`.
- `Steal.UnlockZone = { Stock = 0.25, Street = 0.2, Sport = 0.15, Super = 0.11, Hyper = 0.08 }`: the target zone as a fraction of the bar width.
- `Steal.MarkerSpeed = 1.2`: bar widths per second.
- `Steal.MinPressGap = 0.25`.
- `Steal.UnlockTimeout = 30`.
- `Steal.MaxUnlockPresses = 20`.
- `Steal.BidRateLimit = 0.3`.

All of these are [TUNE] starting values.

#### 4. Remotes
- **Client → server:** `PlaceBid`, `StartUnlock`, `SubmitUnlock`.
- **Server → client:**
  - `CarSpawned` and `SpawnEnded` (won, stolen or despawned).
  - `CountdownUpdate`.
  - `UnlockStarted`, which carries the zone width and marker speed.
- `Notify` is reused.

#### 5. Client
- **`SpawnAlertController`:**
  - A banner: "Sport car spotted! (Kestrel GT)", with the distance to the zone.
  - A see-through ring on the ground at the zone centre, kept client-side.
  - Countdown and top bid while active.
- **`BidController`:**
  - Opens when you're within `InteractRange` during the countdown.
  - Shows the top bid and the cap.
  - Buttons: +$50, +$500, a type-your-own box, and Bid.
  - Sized for phones as well.
- **`UnlockBarController`:**
  - A "Steal" prompt (E or tap) on the world car.
  - A bar with a moving marker and a target zone. Space, a click or a tap stops it.
  - 3 hits in a row are needed; a miss resets the progress.
  - Sends the presses with `SubmitUnlock`.
- **Hot car HUD:** "STOLEN: wait 1:53 before storing" counts down, then shows "Drive to your garage".

#### 6. Tests (real input; positioning players and forcing a spawn is scripted)
A test-only server function, `CarSpawnService.SpawnNow(carId, pointIndex)`, is called from the server eval only. It's not a remote.
1. **Spawn loop:** 200 simulated rolls match `RarityWeights` within ±5%. There are never more than 2 active spawns, and a car despawns at `DespawnAfter` with no countdown.
2. **Alert:** the banner and ring show on PC and phone. The ring contains the car, and the zone centre isn't the exact spot.
3. **Countdown:** it starts when the first player reaches the car, not before.
4. **Bid win** (2 players, `multiplayer_playtest`):
   - Outbidding works.
   - A bid over the cap or over your cash is refused.
   - The winner pays, and the loser pays nothing.
   - The winner has the car in their data and can drive it.
   - The car is still there after rejoining.
5. **Winner can't pay** at the end: the next-highest bidder gets the car.
6. **Steal:**
   - The unlock bar with a real Space or click: a miss resets the progress, and 3 hits steal the car.
   - The car is Hot, the thief is seated, and bids are cancelled.
   - Driving into your own garage before 120 s is refused, with a message.
   - After 120 s, driving in stores the car, and the data has it.
7. **Abuse:**
   - Rejected: bids from far away, before the countdown, or after it ends.
   - Rejected: fake spawn ids and non-integer amounts.
   - Rejected unlocks: presses that come too fast, too few hits, and a second thief on the same car.
   - Spamming remotes is rate-limited.
8. **Thief leaves** with a Hot car: the car is removed, and no data is changed.
9. **Wrap-up:** PROGRESS.md, push the branch, and remind you to publish.

#### Build order (after approval, on branch `phase3-draft`)
1. Config and Remotes.
2. `SpawnWorldCar`, then `CarSpawnService` (spawn loop, alert and countdown) and its tests.
3. Bidding and its tests.
4. `StealService`, the unlock bar and delivery, with their tests.
5. Wrap-up. It's merged into `main` only after your approval.

**Not in Phase 3:** chases (Phase 5), stealing player-owned cars (Phase 4) and iPad alerts (Phase 8).

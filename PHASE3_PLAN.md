# Phase 3 plan: random spawns + bid-or-steal (design doc §4, §6, §7)

Status: **approved with changes (v2, 2026-12-07). Building on branch `phase3-draft`.**

**Done when** (doc §17): spawned cars can be won by bidding or stolen with the unlock bar, and the winner owns the car in their data.

## Changes approved in v2 (these replace the matching parts of v1)
1. **No bid caps:**
   - The minimum bid is the car's `CarCatalog` `BaseValue`.
   - Each new bid must beat the top bid by at least `Spawn.MinBidStep` and be at most the player's cash. There's no maximum.
   - `BidCaps` is removed from Config and from the design doc table, replaced by "min bid = car value".
   - A single bidder pays exactly what they bid, so `BaseValue` if nobody went higher.
2. **Studio-only test cash:** a small "+$10,000" button.
   - It's shown only when `RunService:IsStudio()` is true.
   - The server handles it behind the same `IsStudio()` check, and the remote isn't even created in a live server.
3. **Abandoned stolen car:**
   - A Hot car with no driver for `Steal.AbandonTime = 30` s is removed. Phase 3 spawn cars have no owner to return to.
   - The timer resets when the thief gets back in.
   - **From Phase 4:** a stolen *player-owned* car left without a driver for 30 s instead goes back to its real owner's garage.
4. **Unlock bar:**
   - `Steal.MarkerSpeed = 1.0`.
   - `Steal.UnlockZone = { Stock = 0.25, Street = 0.21, Sport = 0.17, Super = 0.14, Hyper = 0.07 }`. Hyper is meant to be really hard.
   - It's tested on a phone too, and the report gives how many attempts a Hyper unlock took.
5. **On foot only:** bidding and starting an unlock require the player not to be seated. That way a won car never replaces a car the player is sitting in.
6. **Phase 6 note (not built now):** Heat 1 first place pays about Street car value / 5.5 (about $1,100), so 5–6 wins buy a Street car. This is added to the design doc's Phase 6 notes.

## Decisions (from v1)
- **Steal = deliver to keep.**
  - A stolen spawn car is Hot.
  - The thief must wait `Steal.DealershipLockTime` (120 s), then drive it into their own garage. Only then is it saved to their data.
  - If they leave the game, abandon it (change 3), or the car is destroyed first, it's gone.
  - Phase 5 adds the chase without changing this rule.
- **Bids: only the winner pays.**
  - When the countdown ends, the top bidder pays. If they can't afford it any more, the car goes to the next-highest bidder who can.
  - Money paid leaves the game. Losing bidders pay nothing.
  - A steal during the countdown cancels all bids; nobody pays.

## Reused from Phases 1–2
- **Config:** `Config.Spawn` (interval 75–105 s, Countdown 15, DespawnAfter 120, RadiusSize 300, InteractRange 12, MaxActiveSpawns 2), `RarityWeights`, `Steal.UnlockHitsNeeded = 3` and `Steal.DealershipLockTime`.
- **Spawn points:** 36 `CarSpawnPoint` markers in the city.
- **`VehicleService`:** `SpawnCar`, `SeatDriver`, `IsProtected` (Hot cars are never despawned) and the replace rule.
- **`DealershipService`:** the drive-in store loop, `CanStore` (it gets the lock-time check now), `GarageHasRoom` and `notify`.
- **Server helpers:** `DataService.AddCar` / `AddCash` and `Util/RateLimit`.

## 1. Server: `CarSpawnService` (new)
- **Spawn loop:**
  - Every random `IntervalMin..IntervalMax` seconds, while fewer than `MaxActiveSpawns` spawns are active:
    1. Roll a rarity with `RarityWeights`.
    2. Pick a random non-beginner car of that rarity from `CarCatalog`.
    3. Pick a free `CarSpawnPoint`, one with no car within 30 studs.
  - If the catalog has no car of the rolled rarity, re-roll.
- **World car:** spawned through a new `VehicleService.SpawnWorldCar(carId, cframe)`.
  - It's the same build as `SpawnCar`, but with no owner and no "Drive" prompt.
  - It has `State = "WorldSpawn"` and a `SpawnId` attribute.
  - The car is anchored until it's won or stolen.
- **Alert to everyone:** `CarSpawned` with the spawn id, rarity, car name, minimum bid and **zone centre**.
  - The zone centre is the real spot moved randomly by up to `ZoneJitter`, so the circle always contains the car.
  - Players who join later get the active spawns.
- **First arrival:**
  - A 5 Hz check: the first living player on foot within `InteractRange` starts the `Countdown` (15 s).
  - `CountdownUpdate` goes to everyone.
- **Bidding:** the `PlaceBid(spawnId, amount)` handler checks:
  1. Rate limit.
  2. An integer amount.
  3. The countdown is running.
  4. The player is on foot and within `InteractRange`.
  5. The amount is at least `BaseValue`, or at least the top bid + `MinBidStep` if there's a bid already.
  6. The amount is at most the player's cash.
  7. `GarageHasRoom`.
- **End of countdown:**
  1. Walk the bids from highest to lowest. The first bidder who's still in the game, can pay and has room wins.
  2. The winner gets `AddCar`. The world car becomes their active car: owner set, `CarUuid` set, `State = "Parked"`, unanchored, and a Drive prompt.
  3. The replace rule returns their previous safe car to the garage. It can't be one they're sitting in (change 5).
  4. Everyone gets a "Sold to X for $Y" toast.
- **Nobody wins:** the car despawns `DespawnAfter` seconds after it spawned. A running countdown finishes first.

## 2. Server: `StealService` part 1 (new; spawned cars only)
- **`StartUnlock(spawnId)` checks:**
  - Rate limit.
  - The player is on foot and within `InteractRange`.
  - The car is a WorldSpawn and not being unlocked by someone else.
  - The player's garage has room.

  It records the start time and sends the zone width and marker speed.
- **`SubmitUnlock(spawnId, presses)`:** `presses` holds each press's time since the start plus hit/miss.
  - **Plausible means all of these:**
    - It ends in `UnlockHitsNeeded` hits in a row.
    - Each press is at least `Steal.MinPressGap` after the previous one.
    - The reported time is no more than the server's own elapsed time plus a ping allowance, and within `UnlockTimeout`.
    - At most `MaxUnlockPresses` presses.
  - If plausible and the player is still in range, **the steal succeeds**:
    1. Bids are cancelled.
    2. The car becomes `State = "Hot"`, with the thief as `OwnerUserId`, `StolenAt` set and `HotSpawnCar = true`.
    3. The car is unanchored, and the thief is seated.
  - Otherwise the unlock ends, and the player can try again.
- **Known limit:** the client decides hit or miss; the server checks timing only (doc §16 asks for a plausibility check). This is marked with a `shortcut:` comment.
- **Delivery:** a Hot `HotSpawnCar` car can be stored once `now - StolenAt >= DealershipLockTime` and the garage has room. Storing calls `AddCar` first. Before that, driving in shows "Wait Ns before you can store this car".
- **Thief leaves the game, or the car is abandoned for `AbandonTime`:** the Hot spawn car is destroyed directly, since `Despawn` refuses Hot cars on purpose.

## 3. Config changes
- **Removed:** `BidCaps`.
- **New `Spawn` values:**
  - `ZoneJitter = 150`
  - `MinBidStep = 50`
  - `BidRateLimit = 0.3`
- **New `Steal` values:**
  - `UnlockZone = { Stock = 0.25, Street = 0.21, Sport = 0.17, Super = 0.14, Hyper = 0.07 }` (the zone's width as a fraction of the bar)
  - `MarkerSpeed = 1.0` (bar widths per second)
  - `MinPressGap = 0.25`
  - `UnlockTimeout = 30`
  - `MaxUnlockPresses = 20`
  - `AbandonTime = 30`
- **New `Studio` values:** `TestCashAmount = 10000` (Studio only).

All of these are [TUNE] starting values.

## 4. Remotes
- **Client → server:** `PlaceBid`, `StartUnlock`, `SubmitUnlock`, and `StudioAddCash` (created in Studio only).
- **Server → client:** `CarSpawned`, `SpawnEnded`, `CountdownUpdate` and `UnlockStarted`. `Notify` is reused.

## 5. Client
- **`SpawnAlertController`:** a banner ("Sport car spotted! Kestrel GT"), the distance, and a see-through ring at the zone centre. While the countdown runs, it shows the countdown and the top bid.
- **`BidController`:**
  - Opens when you're on foot within `InteractRange` during the countdown.
  - Shows the minimum and the top bid.
  - Buttons: +$50, +$500, a type-your-own box, and Bid.
  - Sized for phones as well.
- **`UnlockBarController`:**
  - A "Steal" prompt (E or tap) on the world car.
  - A moving marker and a target zone; Space, a click or a tap stops it.
  - 3 hits in a row are needed; a miss resets the progress.
- **Hot car HUD:** "STOLEN: wait 1:53 before storing", then "Drive to your garage". It also warns when the car is about to be removed for being abandoned.
- **Studio test cash button:** "+$10,000", created only when `RunService:IsStudio()` is true.

## 6. Tests (real input; positioning players and forcing a spawn is scripted)
A test-only server function, `CarSpawnService.SpawnNow(carId, pointIndex)`, is called from the server eval only. It's not a remote.
1. **Spawn loop:** 200 simulated rolls match `RarityWeights` within ±5%. There are never more than 2 active spawns, and a car despawns at `DespawnAfter`.
2. **Alert:** the banner and ring show on PC and phone, and the ring contains the car.
3. **Countdown:** it starts on first arrival on foot, not before.
4. **Bid win:**
   - Refused: a bid below `BaseValue`, a bid that doesn't beat the top bid by `MinBidStep`, a bid above your cash, and a bid while seated.
   - A single bidder pays exactly `BaseValue`.
   - The winner has the car in their data, can drive it, and it's still there after rejoining.
   - With 2 players (`multiplayer_playtest`): outbidding works and the loser pays nothing.
5. **Winner can't pay:** the next-highest bidder gets the car.
6. **Steal:**
   - The unlock bar with a real Space or click: a miss resets the progress, and 3 hits steal the car.
   - The car is Hot, the thief is seated, and bids are cancelled.
   - Driving into your garage is refused before 120 s and works after; the data then has the car.
   - **Hyper on a phone (simulator, real taps):** the report gives the number of attempts.
7. **Abandon:** leaving the Hot car for 30 s removes it. Getting back in resets the timer.
8. **Studio cash:** the button adds $10,000 in Studio. The code path is checked to do nothing outside Studio, and the remote isn't created there.
9. **Abuse:**
   - Rejected: fake ids, non-integer amounts, bids from far away, before the countdown or after it ends.
   - Rejected unlocks: presses that come too fast, too few hits, and a second thief on the same car.
   - Spamming remotes is rate-limited.
10. **Thief leaves** with a Hot car: the car is removed, and no data is changed.
11. **Wrap-up:** PROGRESS.md, push `phase3-draft`, and remind you to publish.

## Build order (branch `phase3-draft`)
1. Config, Remotes, the design doc edits (the BidCaps change and the Phase 6 note) and the Studio cash button.
2. `SpawnWorldCar` and `CarSpawnService` (spawn loop, alert and countdown), with their tests.
3. Bidding and its tests.
4. `StealService`, the unlock bar, delivery and abandon, with their tests.
5. Wrap-up. It's merged into `main` only after your approval.

**Not in Phase 3:** chases (Phase 5), stealing player-owned cars (Phase 4) and iPad alerts (Phase 8).

# Phase 5: police-free PvP chases + mini map (design doc §8, §17)
**Done when** (doc §17): a full chase works in a 3+ player test with every outcome: thief keeps, chaser takes, owner recovers, leave, timeout. The mini map shows the player, roads, dealerships and, during a chase, the chased car and chasers, on PC and on mobile.

## Decisions (from the owner)
1. **What starts a chase:** stealing a world-spawn car of rarity **Super or Hyper**. Stock, Street and Sport spawn steals don't start a chase; they work exactly as in Phase 3. Whether stealing another player's car starts one is open: **Q1**.
2. **Chase values:**
   - `ZoneRadius` 800 studs, at most 5 chasers (plus the owner), car HP 100.
   - Phase 2 at HP 50, `OwnerHitsToRecover` 5, `MaxDuration` 480 s.
   - Already in `Config.Chase`; kept.
3. **On-foot steals are still allowed during a chase.** Anyone may break into the chased car with the unlock bar when it's stopped or slow (Phase 4 rules).
4. **The owner keeps "Take back"** (Phase 4 Q4) during a chase. A successful take-back ends the chase as "owner recovers".
5. **Chasers earn a mild cash reward per hit:** `Chase.HitReward` = $50, at most `Chase.MaxRewardPerChase` = $300 per chaser per chase, with anti-farming rules (§5).
6. **Store lock stays 60 s** (`Steal.DealershipLockTime`, done in Phase 4). It restarts for every new holder.
7. **A mini map** in a screen corner: the player, roads, dealerships, and during a chase the chased car and the chasers (§7).
8. **The owner gets a cutscene and car-choice screen** when their stolen car's chase starts, then that car spawns next to them (§3). It can't be stolen during the chase (`CutsceneCar`, already blocked by `IsStealable`).

## Reused from Phases 1–4
- **`StealService`:**
  - `steal()` is where a chase starts.
  - `hotCars`, `IsStealable`, `TrustedSpeed` (reported speed vs measured movement).
  - Re-steal, take-back, the abandon timer and the leave rules.
  - `HotSpawnCar` / `HotPlayerCar` attributes, `OriginalOwnerUserId`, `StolenAt`.
- **`DealershipService`:**
  - `CanStore` / `store`: delivery after the lock. Spawn cars go through `AddCar`; player cars move the record, including the `MessageAsync` path for an offline owner.
  - `GarageHasRoom`.
- **`VehicleService`:** `SpawnCar`, `SeatDriver`, `IsProtected`, `ReleaseActive`, the `CarHull` (now as long as the visible body).
- **`CarImpact`:** `Closing` / `Speed` for hit checks on the server.
- **`DataService`:** `AddCash`, `GetData`.
- **`CarReach`:** distances to the car's body.
- **Client:** the Phase 4 Hot HUD, `StealAlertController` (banner and alarm), `GarageController` (car list for the choice screen), and CrashController feedback (hits already have sound, sparks and shake).
- **Test harness:** `tools/TestHarness.luau` (`Pair`, `TBone`, `Cleanup`), extended for 3 players.

## 1. Server: `ChaseService` (new, `src/server/Services/ChaseService.luau`)
- **One chase object per chased car:**

  ```lua
  { id, model, kind = "spawn" | "player", ownerId?, holder: Player, phase = 1 | 2, hp,
    chasers = { [Player] = { hits, reward, lastHit, joinedAt } }, ownerHits, startedAt, joinUntil,
    lastHitAt = { [Player] = number } }
  ```

- **`ChaseService.Start(model, thief)`** is called from `StealService.steal()`:
  - For a spawn car whose rarity is in `Chase.Rarities` (`{ Super = true, Hyper = true }`).
  - For a player car, according to Q1.
  - It refuses a car that already has a chase (a re-steal changes the holder instead, §4).
- **Model attributes**, so every client can draw the HUD and map without a remote per change:
  - `ChaseId`, `ChaseHP`, `ChasePhase`.
  - `ChaseHolderId`; the holder is also `OwnerUserId`, as today.
- **10 Hz server loop:**
  - Zone and join window.
  - Hit checks (§5).
  - End checks: delivery, HP 0, leave, timeout, take-back, car removed.
- **Ownership in data changes only when the chase ends**, through the Phase 4 paths:
  - **Delivery:** `DealershipService.store`.
  - **Owner recovers:** nothing changes in data.
  - **Spawn car not delivered:** the model is removed, and nobody gets it.
  - **Server shutdown mid-chase:** the car stays with the owner. Nothing was written yet.
- **Multiple chases at the same time** are allowed, one per chased car (see Q11).

## 2. Chase zone and joining
- **The zone:** a circle of `ZoneRadius` (800) that follows the chased car. The server reads the car's position at 10 Hz.
- **Invites:** for the first `JoinWindow` (30) seconds, every player whose character is inside the zone gets an invite: a banner with a "Join chase" button, and key J on PC. Players who enter the zone during the window get it too. These players get no invite:
  - The holder, the owner (they're in it automatically), and anyone already in a chase.
- **Joining (`JoinChase` C→S) checks:**
  - The chase exists and its window is open.
  - The player is in the zone (server distance), and isn't the holder, the owner or in another chase.
  - Fewer than `MaxChasers` (5) have joined.
  - The car rule from Q5.
  - Rate limited to 2 per second.
- **Registered chasers stay registered** until the chase ends, even outside the zone (Q12).

## 3. Owner cutscene and car choice (player-car chases only)
1. When the chase starts, the owner gets `ChaseCutscene { chaseId, cars = [...] }`.
   - The camera flies to the stolen car and shows the thief for `CutsceneTime` (5 s). That is the thief's head start.
   - The cars listed are those in their garage that can be spawned: not stolen and not already out. Beginner cars are included.
2. After the camera sequence, a choice screen lists those cars (name, rarity, picture slot).
   - **Choosing (`PickChaseCar` C→S uuid) checks:** they're the owner of an active chase, the choice window is open (`Chase.PickWindow`, 15 s), the uuid is theirs and can be spawned, and once per chase.
   - The car spawns next to the owner on the nearest road, with `CutsceneCar = true`, and they're seated in it.
3. **Skipping or the window running out:** no car spawns, and they stay on foot. They're still in the chase, and Take back still works.
4. While the owner's character is on foot, their old active car (if any) follows the normal Phase 2 rules. The cutscene car is that player's active car until the chase ends.
   - Then `CutsceneCar` is cleared, and it's a normal car again.
5. **Spawn-car chases have no owner and no cutscene** (see Q2 for phase 2).

## 4. Chase phases and outcomes
- **Phase 1 (thief escaping):** HP 100. Each valid hit from a registered chaser or the owner takes `DamagePerHit` (10).
  - **Thief delivers** (store after the 60 s lock, HP > 0): the thief keeps it. **Outcome: thief keeps.**
  - **HP reaches 0:** whoever has the most hits takes the car; on a tie, whoever landed the last hit.
    - If that's the owner: **outcome: owner recovers.**
    - Otherwise the car goes to that chaser (how is Q3), and phase 2 begins.
- **Phase 2 (new holder delivering):**
  - HP resets to `Phase2HP` (50).
  - `StolenAt` resets, so the new holder's 60 s lock starts.
  - **Who can still chase:**
    - Player car: only the original owner (doc §8). `OwnerHitsToRecover` (5) owner hits → **owner recovers**.
    - Spawn car: Q2.
  - **New holder delivers: outcome: chaser takes** (the record moves, or `AddCar` for a spawn car).
- **On-foot re-steal by someone else** (decision 3):
  - The new thief becomes the holder, the phase and HP are kept, and their 60 s lock starts.
  - A registered chaser who re-steals leaves the chaser list (Q4).
- **Owner Take back** (decision 4): **owner recovers**, in either phase.
- **Leave rules:**
  - The holder leaves → player car: back to the owner; spawn car: removed. **Outcome: leave.**
  - The owner leaves → the chase goes on. Delivery then moves the record by the Phase 4 offline path (`MessageAsync`).
  - A chaser leaves → dropped from the list.
- **Abandon:** the holder gets out and the car has no driver for `Steal.AbandonTime` (30 s) → the same as holder leaves (Q8).
- **Timeout:** `MaxDuration` (480 s) with no result → player car back to the owner; spawn car removed. **Outcome: timeout.**
- **Fast travel** is to be disabled for everyone in a chase. Fast travel arrives in Phase 11; this plan only marks players with a `InChase` attribute it can check.

## 5. Hits: server-verified, with farm protection
The driver owns their car's physics, so the server can't trust `Touched` or the client. It checks every candidate pair itself at 10 Hz.
- **Candidates:** (registered chaser's driven car or the owner's car) × (the chased car).
- **A hit counts when all of these hold:**
  1. The two `CarHull`s are within `Chase.HitRange` (1.5 studs) on the server: flat box distance, the same separating-axis test as CrashController. In the Phase 4 tests the server saw contacts as −1.3 to +0.7 studs.
  2. The closing speed (`CarImpact.Closing`, using `TrustedSpeed`-style velocities: the smaller of reported and measured) is at least `HitMinRelSpeed` (20).
  3. That chaser's `HitCooldown` (1 s) has passed.
  4. Both cars' measured speeds are believable (at most `Chase.MaxPlausibleSpeed`, the car's top speed × 1.3). A teleported or speed-hacked car scores nothing that tick.
  5. The chaser is in a car they're driving, not on foot, and not the holder.
- **On a hit:**
  - HP − `DamagePerHit`.
  - `ChaseHit` (S→C) to everyone in the chase, for a "−10" pop and "+$50".
  - Hit counts go up for the tie rule.
- **Cash per hit (anti-farming)**, all in Config:
  - `HitReward` $50 per hit, at most `MaxRewardPerChase` $300 per chaser per chase.
  - The reward is **held** in the chase object and paid with `DataService.AddCash` **when the chase ends** (any outcome). The payout is then void (logged, nothing paid) if:
    - The chase lasted under `Chase.MinRewardChaseTime` (60 s).
    - The chased car moved less than `Chase.MinRewardDistance` (300 studs) over the whole chase. Two friends bumping a parked car earn nothing.
  - **Same pair of players:** a chaser earns from the same holder at most `Chase.PairRewardCap` ($600) per `Chase.PairRewardWindow` (3600 s), tracked in server memory.
  - **The owner and the holder never earn hit cash** (Q6). A friend can't steal your car so you can ram it for money.
  - Only hits during an active chase count. A car that isn't really in a chase can't be "hit" for money, because only chase candidates are checked.
- **Logging:** each counted or refused hit is logged (playtest test hook `ChaseService.Log`, last 20), for tuning `HitRange`.

## 6. Client
- **`ChaseController` (new):**
  - Invite banner and Join button (key J).
  - HP bar over the chased car (BillboardGui) and at the top of the screen for participants.
  - Phase label, time left, and "−10 / +$50" pops.
  - End banner with the outcome.
  - Reads the model's `Chase*` attributes and the `ChaseHit` / `ChaseEnded` remotes.
- **`ChaseCutsceneController` (new):** the owner's 5 s camera sequence (Scriptable camera, then back to Custom) and the car-choice screen. It works with touch: big buttons, no keys needed.
- **Hot HUD:** the Phase 4 Hot HUD also shows HP for the holder.

## 7. Mini map (new `MapController`; map data from `MapService`)
- **What it shows:**
  - Roads, expressway and touge as simple shapes.
  - The 20 dealership plots, with your own highlighted.
  - You, as an arrow turning with your heading.
  - During a chase: the chased car (red, pulsing), chasers (orange), the owner (blue) and the zone circle.
  - Who sees chase markers: Q9.
- **Where the data comes from:** clients only have about 2,048 studs of the city streamed in, but the city is about 5,700 × 7,200 studs. So at startup the server reads `workspace.City`:
  - Roads (155 parts), Expressway (51), Touge (684, merged to about 150 straight segments) and Plots (20).
  - It packs them into one JSON `StringValue` in `ReplicatedStorage` (about 15–25 KB, sent once on join).
  - No remote. Nothing goes into the place file.
- **Chase marker positions:**
  - From `ChaseUpdate` (S→C, 2 Hz, only to participants and anyone allowed to see it by Q9), smoothed on the client.
  - Cars inside your streaming radius use the live model position instead.
- **Drawing:**
  - One `Frame` per road segment (about 380 in all) inside a canvas that moves with you.
  - The canvas is in a `CanvasGroup` (clips the circle and the rotation, if Q10 picks rotating).
  - Each frame only the canvas position or rotation and at most 8 markers change.
- **PC:**
  - Bottom-left circle, 220 px.
  - M toggles a large full-screen map: drag to pan, scroll to zoom.
- **Mobile and tablet:**
  - 140 px in the top-left, away from the A-Chassis touch controls and the drift button.
  - Tap opens the large map, and tap again or ✕ closes it.
  - Scaled with the existing UI scale rule (`UISizeConstraint`).
- **Performance budget, checked in the tests:**
  - Under 0.3 ms of client frame time with the map open (MicroProfiler, `MapController` label).
  - Under 3 MB of extra client memory (`get_memory_breakdown`, GUI + CanvasGroup texture).
  - JSON under 30 KB.
  - Map building spread over a few frames at join (no hitch).
  - A setting to hide the mini map (also helps low-end phones).

## 7b. Network and rate limits (all C→S remotes validated on the server)

| Remote | Dir | Payload | Server checks | Rate limit |
|---|---|---|---|---|
| `ChaseInvite` | S→C | chaseId, carName, rarity, joinUntil | — | — |
| `JoinChase` | C→S | chaseId | chase exists, window open, in zone (server distance), not holder/owner/in another chase, slots left, car rule (Q5) | 2/s |
| `ChaseCutscene` | S→C | chaseId, cars | — | — |
| `PickChaseCar` | C→S | chaseId, uuid | is that chase's owner, pick window open, uuid owned + spawnable, once per chase | 2/s |
| `ChaseHit` | S→C | chaseId, hitterName, hp, reward | — | — |
| `ChaseUpdate` | S→C | chaseId, car pos, chaser/owner positions, timeLeft | — (2 Hz, participants + Q9 viewers) | — |
| `ChaseEnded` | S→C | chaseId, outcome, winnerName, rewards | — | — |

Wrong types, unknown ids and spam are ignored (`RateLimit` util, as in Phases 3–4).

## 8. Config (all `[TUNE]`)
```lua
Chase = { ZoneRadius = 800, JoinWindow = 30, MaxChasers = 5, StolenCarHP = 100,
	DamagePerHit = 10, HitMinRelSpeed = 20, HitCooldown = 1,
	Phase2HP = 50, OwnerHitsToRecover = 5, MaxDuration = 480, CutsceneTime = 5,
	-- new in Phase 5:
	Rarities = { Super = true, Hyper = true }, -- spawn-car steals of these rarities start a chase
	PickWindow = 15, -- s the owner has to pick a cutscene car
	HitRange = 1.5, -- studs between hulls (server) that count as contact
	MaxPlausibleSpeedFactor = 1.3, -- x the car's top speed; faster = ignored tick
	HitReward = 50, MaxRewardPerChase = 300, -- $ per hit / cap per chaser per chase
	MinRewardChaseTime = 60, MinRewardDistance = 300, -- payout void below these
	PairRewardCap = 600, PairRewardWindow = 3600, -- $ one chaser can earn from one holder per window
	UpdateRate = 2 }, -- Hz of ChaseUpdate
Map = { SizePC = 220, SizeMobile = 140, StudsPerPixel = 6, BigMapKey = "M", Rotate = false }, -- Rotate: Q10
```

## 9. Tests (3–4 player playtests; real input where timing allows, setup scripted in playtest evals; every car added by `TestHarness` is removed at the end)
1. **What starts a chase:**
   - A Super and a Hyper spawn steal start a chase.
   - Stock, Street and Sport steals don't.
   - Player-car steals follow Q1.
2. **Invites:**
   - P3 inside the zone gets the invite and joins with real J or the button.
   - P4 outside the zone gets none.
   - After 30 s the join is refused.
   - A 6th chaser is refused.
3. **Owner cutscene:**
   - 5 s camera, the choice screen lists only spawnable cars, and the picked car spawns next to the owner with `CutsceneCar`, which can't be stolen.
   - A skip or a timeout leaves the owner on foot.
   - A forged `PickChaseCar` (wrong owner, someone else's uuid, after the window, twice) is refused.
4. **Hits:**
   - A ram at ≥ 20 closing gives −10 HP and a hold of +$50.
   - A gentle push (< 20) gives nothing.
   - Two rams within 1 s count once.
   - A hit by a non-chaser counts nothing.
   - A faked velocity, or a car teleported next to the chased car, counts nothing.
   - Logged `HitRange` contacts are checked against what both screens showed.
5. **Outcomes** (each ends with the right data on rejoin):
   - **Thief keeps:** delivered after 60 s with HP > 0.
   - **Chaser takes:** HP 0 → the top chaser gets the car (Q3) → phase 2 at HP 50 → delivers after their 60 s lock.
   - **Owner recovers:**
     - By most hits at HP 0.
     - By 5 owner hits in phase 2.
     - By Take back on foot.
   - **Leave:** the holder leaves → the car is back with the owner (spawn car removed).
   - **Timeout:** 480 s, shortened in the test with a Studio-only config override → back to the owner.
6. **On-foot re-steal mid-chase:** P4 steals the stopped chased car. P4 is the holder, HP and phase are kept, and P4's lock starts.
7. **Rewards and farming:**
   - $50 per hit, capped at $300.
   - Paid only at the end.
   - Void for a chase under 60 s or under 300 studs.
   - Pair cap $600 per hour.
   - Owner and holder earn nothing.
   - Cash checked in data after rejoin.
8. **Mini map:**
   - Roads match the city (screenshot next to a top-down capture).
   - Dealerships and your own plot are shown.
   - Chase markers appear and disappear with the chase, as Q9 decides.
   - Large map with M, and tap on the device simulator (phone and tablet), not covering the touch controls.
   - Frame time, memory and JSON size within the §7 budget, measured.
9. **Regression:**
   - Phase 3 spawns and bids.
   - Phase 4 jack, steal, alarm, delivery and take-back.
   - Crashes (head-on, T-bone) still bounce.
   - 0–100 and the drift self-test unchanged.

## Build order (after approval, on branch `phase5-draft`)
1. `ChaseService` core: start on Super/Hyper spawn steals, zone, invites, join, attributes, end and timeout rules.
2. Server hit checks + HP + phases + outcomes + reward hold and payout + anti-farming.
3. Player-car chases (per Q1), owner cutscene and car choice.
4. Client chase UI (`ChaseController`, `ChaseCutsceneController`).
5. `MapService` + `MapController` (PC, then mobile).
6. Tests, PROGRESS.md, push. No merge until you approve.

## Approval points
1. **This plan**, with answers to the open questions below.
2. **After step 2** (server chase works in a 3-player test with debug output, no UI yet): a short report with hit-check numbers, before any UI is built.
3. **After step 5:** screenshots of the chase HUD, cutscene and mini map on PC, phone and tablet, before the full test round.
4. **Final playtest → merge** when you approve.

## Open questions (gameplay only, for the owner)
1. **Player-car steals:** when a thief steals ANOTHER PLAYER'S car (any rarity), does that always start a chase, or only when the car is Super or Hyper?
2. **Spawn-car chase, phase 2:** a spawn car has no owner. After a chaser takes it at HP 0, who can still chase it in phase 2? (a) nobody: the new holder only has to deliver before the timeout; (b) the previous thief; (c) all the other chasers, with HP 50.
3. **How the top chaser gets the car at HP 0:**
   - (a) The thief is ejected and the top chaser is placed in the driver's seat right away; their own car is left parked.
   - (b) The car stops and the thief is ejected; the top chaser has a few seconds where only they can get in, then anyone can steal it on foot.
4. **On-foot re-steal mid-chase:** a third player steals the chased car on foot. Planned: they become the holder, and HP and phase are kept. Should a registered chaser be allowed to do this? If so, they'd leave the chaser list, and their held reward stays.
5. **Joining:** must a player already be driving a car to join, or can they join on foot (and then spawn or steal a car)?
6. **Who earns hit cash:** planned that only registered chasers earn it; the owner and the holder never do. Should the owner earn it too, for example only when they aren't in the same party or friends with the thief?
7. **When the reward is paid:**
   - Planned: held until the chase ends, then paid whatever the outcome, unless the chase was under 60 s or the car moved under 300 studs.
   - Or should chasers only be paid if their side "wins" (the car doesn't get delivered by the thief)?
8. **Abandoning mid-chase:** the holder gets out and leaves the car for 30 s. Planned: the same as the holder leaving (back to the owner, or a spawn car removed). Or should the chasers get a chance to take it (e.g. the top chaser)?
9. **Who sees the chase on the mini map:**
   - (a) Everyone in the server sees the chased car and zone.
   - (b) Only players inside the zone and the participants.
   - (c) Only the participants.
   - Should the zone also show in the world (a ring on the ground)?
10. **Mini map orientation:** north-up (simpler, easier to read on a phone), or turning with your car?
11. **Several chases at once:** allowed (each Super/Hyper steal gets its own), or only one chase in the server at a time? A second Super/Hyper steal would then not start a chase.
12. **Chasers who fall far behind:** stay in the chase until it ends (planned), or are dropped after some time outside the zone?
13. **Owner's car choice:** may the owner pick their beginner car (planned: yes)? If they have no other car out of the garage to choose, they stay on foot. Is that OK, or should they get a free loaner car for the chase?
14. **Leaving and rejoining:** the owner leaves during the chase and comes back while it's still on. Should they rejoin the chase (planned: no, it goes on without them)?

**Not in Phase 5:**
- **Fast travel:** Phase 11. This plan only adds the `InChase` attribute it will check.
- **Freeze button** (§10).
- **Police or NPCs.**
- **Damage to chasers' cars.**
- **Map icons for shops or races:** Phase 10 and later.

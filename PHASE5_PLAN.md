# Phase 5: police-free PvP chases + mini map (design doc §8, §17)
**Done when** (doc §17): a full chase works in a 3+ player test with every outcome:
- thief keeps, chaser takes, owner recovers (by hits and by Take back);
- holder leaves, abandon, timeout, and a chase that goes on after the owner leaves.

The mini map shows the player, every other player, roads, dealerships and, during a chase, the chased car and chasers, on PC and on mobile.

## Decisions (from the owner, round 1)
1. **Spawn cars:** stealing a world-spawn car of rarity **Super or Hyper** starts a chase. Stock, Street and Sport spawn steals work as in Phase 3, with no chase.
2. **Chase values:**
   - `ZoneRadius` 800 studs, at most 5 chasers (plus the owner), car HP 100.
   - Phase 2 at HP 50, `OwnerHitsToRecover` 5, `MaxDuration` ~~480~~ **120 s** (changed at Phase 5 approval).
3. **On-foot steals are still allowed during a chase** for players who aren't in it (Phase 4 rules).
4. **The owner keeps "Take back"** during a chase. A successful take-back ends the chase as "owner recovers".
5. **Hit cash:** about $50 per hit, at most $300 per chaser per chase. These are Config values, protected against farming (§5).
6. **Store lock stays 60 s** (`Steal.DealershipLockTime`). It restarts for every new holder.
7. **A mini map** in a screen corner (§7).
8. **The owner gets a cutscene and car-choice screen** (§3).

## Decisions (round 2)
1. **Player cars:** stealing ANY player's car (any rarity) starts a chase. Spawn cars: only Super and Hyper (unchanged).
2. **Cutscene** (player-car chases only):
   - Shown to the owner and the thief only. `CutsceneTime` = 7 s.
   - The owner picks their chase car during those 7 s, on a choice screen over the cutscene.
   - The thief's car is held still (park brake) during the cutscene, so neither side gets a head start.
   - The chase officially starts the moment the owner picks.
   - **Default if the 7 s run out:** their highest-value spawnable car is picked for them automatically.
   - Only then are other players in the zone invited, and the 30 s join window starts.
   - Beginner cars can't be stolen, so the owner always has at least their beginner car. No loaner.
3. **HP 0 in phase 1:**
   - The thief is ejected and the top chaser is put straight into the seat.
   - Everyone in the chase gets "<Name> took the car — owner's last chance!".
   - Then phase 2.
4. **Phase 2 ("owner's last chance")** applies to both player and spawn cars:
   - HP 50, and the new holder's 60 s lock starts.
   - The owner AND all remaining chasers keep chasing and keep earning hit cash. The owner's hit cash is their 10% share (decision 7).
   - **Ways it ends:**
     - Owner reaches `OwnerHitsToRecover` (5) → owner recovers.
     - Phase-2 HP 0 → the car goes to whoever has the most phase-2 hits (owner → recovers), and the chase ends.
     - New holder delivers → they keep it.
   - Spawn cars have no owner, so phase 2 is the remaining chasers only.
5. **Every chase end** tells all participants: "<Name> got the car — chase over", "Owner recovered the car", "Thief escaped", "Time's up — the car went back to its owner" (player car) or "Chase over — <Name> keeps the car (deliver it any time)" (spawn car).
6. **Joining:** you must be driving a car. Registered chasers can NOT steal the chased car on foot (refused). Players who aren't in the chase still can (Phase 4 rules).
7. **Hit cash is paid instantly per hit** (`DataService.AddCash`):
   - $50 per hit, at most $300 per chaser per chase.
   - The owner also gets 10% of every paid chaser hit (`Chase.OwnerHitShare` = 0.1), on top of the chaser's $50, capped per chase. The owner's own hits pay nothing.
   - The holder never earns.
   - Because the payment is instant, the anti-farming checks run BEFORE paying:
     - A hit only pays once the chased car has travelled `Chase.MinRewardDistance` (300 studs) since the chase started. Hits before that still do damage.
     - The `PairRewardCap` per hour applies.
     - `MinRewardChaseTime` is removed, so a fast legit win still pays.
8. **Abandon** (the holder leaves the car for 30 s): it goes back to the owner, and a spawn car is removed. Chasers keep the cash already paid.
9. **Map visibility:** participants and players inside the zone see the chase. The zone is also shown as a ring on the ground.
10. **Mini map:** fixed north-up (`Map.Rotate` removed). Every player is shown as a dot; positions of players outside your streaming range come from the server (§7).
11. **Several chases at once:** allowed.
12. **Chasers who fall behind:** they stay in.
13. **The OWNER leaves the game mid-chase:** the chase ends, and the current holder gets the car immediately (the record moves now, like a delivery). The holder leaving keeps the planned rule: back to the owner, or a spawn car is removed.
    - ~~Changed after approval point 2 (option b): `OwnerLeaveMinTime`, "Owner left — car returned".~~ Replaced.
    - **Owner's final decision (after approval point 3), replaces both (a) and (b):** the chase **goes on** without the owner. `OwnerLeaveMinTime` and the "Owner left — car returned" ending are removed.
      - Participants get "<Owner> left — the chase goes on". Chasers keep chasing and earning; phase 2 runs with the chasers only (like a spawn-car chase), and the owner's 10% share stops.
      - The thief delivers → the car moves to the thief through the Phase 4 offline path (`MessageAsync`); on rejoin the owner's record is gone. The same for a chaser who wins it in phase 2.
      - Any other end while the owner is away (timeout, holder leaves, abandon) → back to the owner's garage (nothing in their data changed, so it is offline-safe).
      - An owner who rejoins while the chase is on is not put back in (no invite, can't join, no share); the chase just finishes.

## Fix after approval point 2
- **Mouse clicks while driving:** the A-Chassis Tune's `ToggleMouseDrive` is `Enum.KeyCode.F15` (a key no keyboard sends), not `Unknown`. Every mouse click has KeyCode `Unknown`, so one click turned mouse steering on and W/S stopped working. The value is set in `tools/BuildCars.luau`. R is still Flip.

**Defaults I picked (not asked):**
- **Owner already driving:** if the owner is driving a car when the pick is made, they keep that car and nothing spawns.
- **During the 7 s hold, nobody can start a steal on the held car.** The owner is on the choice screen, and a bystander could otherwise jack the stopped thief.
- **The top chaser at HP 0** is ejected from their own car to take the chased one. Their own car stays parked where it was.
- **Hits counted in phase 1** don't carry over: phase 2 counts its own hits.

## Reused from Phases 1–4
- **`StealService`:**
  - `steal()`, which starts a chase.
  - `eject`, the `hotCars` abandon timer, holder-leaves rule, `returnToOwner`.
  - `deliverStolen` (online and offline `MessageAsync` paths), `IsStealable`, `TrustedSpeed`, re-steal and Take back.
- **`DealershipService`:** `CanStore` / `store` (delivery after the lock), `GarageHasRoom`.
- **`VehicleService`:** `SpawnCar`, `SeatDriver`, `ClaimWorldCar`, `IsProtected` (already protects `InChase` cars), the `ParkBrake` and `CarHull`.
- **`CarImpact`:** `Closing` for the hit check.
- **`DataService`:** `AddCash`, `AddCar`, `GetData`.
- **Client:**
  - The `Notify` toast (chase messages until the chase UI exists).
  - The Phase 4 Hot HUD and `StealAlertController`.
  - CrashController (hits already have sound, sparks and shake).
- **Test harness:** `tools/TestHarness.luau`, extended with 3-player helpers.

## 1. Server: `ChaseService` (new, `src/server/Services/ChaseService.luau`)
- **One chase object per chased car:**

  ```lua
  { id, model, kind = "spawn" | "player", ownerId?, phase = 0 (cutscene) | 1 | 2, hp, startedAt, joinUntil,
    chasers = { [Player] = { hits, hits2, earned, lastHit } }, ownerHits, ownerHits2, ownerEarned,
    travelled, lastPos, lastHitter }
  ```

  The holder is always the model's `OwnerUserId`, so a re-steal on foot changes it with no extra bookkeeping.
- **Starting a chase:** `StealService.steal()` calls `ChaseService.OnSteal(model, thief, kind)`.
  - A spawn car of rarity in `Chase.Rarities` → chase, straight to phase 1.
  - A player car (first steal) → chase, cutscene first.
  - A car that already has a chase → nothing new.
- **Attributes, so clients can draw without a remote per change:**
  - On the model: `ChaseId`, `ChaseHP`, `ChasePhase`, `ChaseHold` (during the cutscene). Not `InChase`: on the model it would make `IsProtected` block delivery into the garage.
  - On each participant: `InChase` (Phase 11 fast travel checks it).
- **Loops:**
  - Every Heartbeat: hit checks for chase pairs only (§5).
  - 10 Hz: zone and invites, timeout, owner-left notice.
- **Ownership in data changes only when the chase ends,** through the Phase 4 paths. A server shutdown mid-chase leaves the car with the owner, because nothing was written yet.
- **Ending a chase:**
  - **Delivery:** spawn: `AddCar`; player car: `deliverStolen`.
  - **Take back:** ChaseService sees the car's `State` change from Hot. `OwnerUserId` tells whether it was delivered (holder) or taken back (owner).
  - **Removal:** model destroyed by abandon, holder leaves, recovery or timeout.
  - The reason is recorded first, so the end message is right.
- **Several chases at once** are allowed. A player can be a chaser or holder in only one chase at a time.

## 2. Chase zone and joining
- **The zone:** a circle of `ZoneRadius` (800) around the chased car, read on the server at 10 Hz.
- **Invites:** from the official start, for `JoinWindow` (30 s). Every player whose character is inside the zone gets `ChaseInvite`; players who enter during the window get it then. These players get no invite:
  - The holder, the owner, and anyone already in a chase.
- **Joining (`JoinChase` C→S) checks:**
  - The chase exists and its window is open.
  - The player is in the zone (server distance) and driving a car (not the chased one).
  - They aren't the holder, the owner or in another chase, and fewer than `MaxChasers` (5) have joined.
  - Rate limited to 2 per second.
- **Registered chasers stay in** until the chase ends. They can't start an unlock on the chased car (StealService refuses it).

## 3. Owner cutscene and car choice (player-car chases only)
1. On the steal, phase 0 begins:
   - `ChaseHold` is set: the car's park brake is on and the server takes its physics, so the thief's throttle does nothing.
   - The owner and the thief get `ChaseCutscene { chaseId, cars, endsAt }`.
   - `cars` is the owner's spawnable cars: in their data, not stolen, beginner included.
2. **Choosing (`PickChaseCar` C→S `chaseId, uuid`) checks:**
   - They're that chase's owner, phase 0 is still on, the uuid is theirs and spawnable, and it's the first pick.
   - Rate limited to 2 per second.
3. **After 7 s with no pick:** the highest-`BaseValue` spawnable car is picked for them.
4. **On the pick:**
   - The car spawns beside the owner (or nothing spawns if they're already driving) with `CutsceneCar = true` (not stealable), and they're seated in it.
   - The hold is released and the thief gets their car's physics back.
   - Phase 1 starts, and so do the invites.
5. **At the end of the chase,** `CutsceneCar` is cleared. It's then a normal active car of the owner's.
6. **Spawn-car chases** have no owner and no cutscene: phase 1 and the invites start at the steal.

## 4. Chase phases and outcomes
- **Phase 1 (HP 100):** each valid hit from a registered chaser or the owner takes `DamagePerHit` (10).
  - **The thief delivers** (store after their 60 s lock) → **thief keeps** ("Thief escaped").
  - **HP 0:** the top hitter is whoever has the most phase-1 hits; on a tie, whoever of them hit last.
    - **The owner** → **owner recovers:** the thief is ejected, and the car goes back to the owner's garage.
    - **A chaser:**
      1. The thief is ejected, the chaser is taken out of their own car and seated in the chased car.
      2. Everyone gets "<Name> took the car — owner's last chance!".
      3. Phase 2 starts: HP 50, `StolenAt` resets (their lock starts), and the chaser leaves the chaser list.
- **Phase 2 (HP 50):** the owner and the remaining chasers hit.
  - The owner reaches 5 phase-2 hits → **owner recovers**.
  - **HP 0** → the most phase-2 hits wins:
    - The owner → **owner recovers**.
    - A chaser: they're seated in it, and the record moves to them now. A spawn car goes into their data with `AddCar`.
    - **Outcome: chaser takes.**
  - **The holder delivers** → **chaser takes** (they keep it).
- **On-foot re-steal by a non-participant:** they become the holder; HP and phase are kept, and their 60 s lock starts.
- **Owner Take back:** **owner recovers**, in any phase. It can't happen during the 7 s hold, when nobody can steal.
- **Leave rules:**
  - **The owner leaves** → the chase goes on (decision 13): "<Owner> left — the chase goes on", no owner share, a rejoined owner isn't put back in. It ends by the other rules; a delivery or a phase-2 win moves the record through the offline `MessageAsync` path, every other end leaves the car with the owner.
  - **The holder leaves** → player car: back to the owner; spawn car: removed. **Outcome: holder left.**
  - **A chaser leaves** → dropped from the list.
- **Abandon:** the holder leaves the car for `Steal.AbandonTime` (30 s) → the same as holder leaves. Cash already paid is kept.
- **Deadlines (owner's rules, 2026-12-12, Phase 7 feedback; replaces the Phase 5 timeout below):** all timers start with phase 1 (the owner's pick; at once for a spawn car).
  - **Stolen player car, Stock / Street / Sport:** deliver within `Steal.DeliverTime` (120 s) or it goes back to the owner's garage (offline-safe). The chase lasts the same 2 minutes for everyone.
  - **Stolen player car, Super / Hyper:** deliver within `Steal.DeliverTimeRare` (300 s), else back to the owner. Chasers may chase only for `MaxDuration` (120 s): then they're dropped (told "Time's up for chasers — only the owner chases now") and the chase goes on **owner-only** (hits, HP bar, phase 2, Take back all work) until 5:00 or delivery. HUD title "CHASE · OWNER ONLY".
  - **Stolen spawn car, any rarity:** never removed by a timer. A Super/Hyper spawn chase lasts 120 s; then it ends and the thief keeps the car and can deliver it whenever they like (the 60 s store lock and the 30 s abandon rule stay).
  - **Phase 2** keeps its own 60 s timer (below); at its end a player car goes back to the owner, a spawn car stays with its holder.
  - **HUD:** the thief of a player car sees "deliver in m:ss" (the deadline); the owner sees the time left (2:00 or 5:00); chasers see their own time.
- **Timeout (changed at Phase 5 approval, superseded above):** phase 1 ends at `MaxDuration` (120 s from the owner's pick; from the start for spawn-car chases). When the car changes hands at HP 0, phase 2 gets its own timer, `Phase2Duration` (60 s), which starts with the new holder's 60 s store lock, so a holder who survives can deliver right at the end (the phase-2 timeout waits 0.5 s for the dealership check, and never fires during a delivery in progress). Either timeout → player car back to the owner; spawn car removed. **"Timed out".** The HUD shows the current phase's time left.
- **Every end** sends `ChaseEnded` and a toast to all participants.

## 5. Hits: server-verified, with farm protection
CrashController (Phase 4) pushes the cars apart within about 0.1 s, so a 10 Hz check with the closing speed at that moment would miss most real rams.
- **The check runs every Heartbeat, for chase pairs only:** the chased car × each car driven by a registered chaser or the owner.
- **Speed history:** the server keeps about 0.3 s (`Chase.HitWindow`) of samples per car in a chase: position, reported velocity and time.
- **A hit counts when all of these hold:**
  1. **Contact:** the two `CarHull`s are within `Chase.HitRange` (1.5 studs) on the server. This is a flat box-gap test, the same separating-axis test as CrashController (`CarImpact.Gap`).
  2. **Peak closing speed** over the window is at least `HitMinRelSpeed` (20).
     - Each sample's closing speed is the smaller of two numbers: from the reported velocities, and from the measured movement over ≥ 0.08 s (TrustedSpeed-style).
     - So a faked velocity alone, or a car teleported next to the chased car, scores nothing.
  3. **Plausibility:** a sample where either car's measured speed is above its top speed × `MaxPlausibleSpeedFactor` (1.3) is ignored.
  4. **One hit per contact:** the pair must have separated (gap > `HitRange` + 1) since its last hit, and `HitCooldown` (1 s) must have passed.
  5. **The hitter** is driving and isn't the holder.
- **On a hit:**
  - HP − `DamagePerHit`.
  - The hit counts go up.
  - `ChaseHit` (S→C) goes to the participants.
- **Cash per hit, paid instantly, after these checks:**
  - **Hitter:** a registered chaser, never the holder; the owner's own hits pay nothing.
  - **Distance:** the chased car has travelled `MinRewardDistance` (300 studs) of real driving since the official start, counted on the server at 10 Hz.
  - **Per-chase cap:** the chaser has earned under `MaxRewardPerChase` ($300) this chase.
  - **Pair cap:** the (chaser, holder) pair has earned under `PairRewardCap` ($600) in the last `PairRewardWindow` (3600 s), kept in server memory. The (owner, holder) pair is capped the same way.
  - **Paid:** the hitter gets `HitReward` ($50). The owner (player cars, in this server) gets `HitReward × OwnerHitShare` ($5), up to `OwnerShareCap` ($150) per chase.
- **Logging:** every counted and refused contact goes to `ChaseService.Log` (last 50) with gap, peak closing and reason, for tuning `HitRange` and the window.

## 6. Client
- **`ChaseController` (new):**
  - Invite banner with a Join button (key J).
  - HP bar over the chased car and at the top of the screen for participants.
  - Phase label, time left, "−10 / +$50" pops, and the end banner.
  - Reads the model's `Chase*` attributes and the `ChaseHit` / `ChaseEnded` remotes.
- **`ChaseCutsceneController` (new):**
  - Shown to the owner and the thief: a 7 s camera sequence (Scriptable camera, then back to Custom).
  - For the owner, the car-choice screen sits over it, touch-friendly. A countdown shows "auto-pick in Ns".
- **Zone ring:** a flat circle on the ground around the chased car, drawn by each client only while the chase is visible to them (§7).

## 7. Mini map (new `MapController`; map data from `MapService`)
- **What it shows:**
  - Roads, expressway and touge as simple shapes.
  - The 20 dealership plots, with your own highlighted.
  - You, as an arrow pointing your way on a north-up map.
  - **Every other player** as a dot.
  - **During a chase:** the chased car (red, pulsing), chasers (orange), the owner (blue) and the zone circle.
  - The chase is shown to its participants and to players inside its zone.
- **Map data:** clients only have about 2,048 studs of the city loaded, but the city is about 5,700 × 7,200 studs. So:
  - At startup the server reads the roads, expressway, touge (merged into about 150 straight pieces) and plots from `workspace.City`.
  - It packs them into one JSON `StringValue` in `ReplicatedStorage`: about 15–25 KB, sent once on join.
- **Player dots:**
  - `PlayerDots` (S→C, `UnreliableRemoteEvent`, 1 Hz to everyone), one packed buffer: per player a 1-byte index and x/z as int16 (one-stud steps cover the ±3,760-stud city). That's 5 bytes per player, or 100 bytes per message with 20 players: about 0.1 KB/s per client, 2 KB/s for the server.
  - Clients use the live character position when it's loaded and the server dot otherwise, smoothed between updates.
- **Chase markers:**
  - `ChaseUpdate` (S→C, 2 Hz) to participants and players in the zone, with the car, chasers and owner positions.
  - The zone ring uses the same data.
- **Drawing:**
  - One `Frame` per road piece (about 380) inside a canvas that moves with you, inside a circular clip.
  - North-up, so only the canvas position and up to about 30 dots or markers change each frame.
- **PC:** bottom-left circle, 220 px; M toggles a large map (drag to pan, scroll to zoom).
- **Mobile and tablet:**
  - 140 px in the top-left, away from the A-Chassis touch controls and the drift button.
  - Tap opens the large map; tap or ✕ closes it.
- **Performance budget (measured in the tests):**
  - Under 0.3 ms of client frame time with the map open.
  - Under 3 MB of extra client memory.
  - JSON under 30 KB, and dots ≤ 0.2 KB/s per client.
  - Map building spread over a few frames at join.
  - A setting to hide the mini map.

## 7b. Network and rate limits (all C→S remotes validated on the server)

| Remote | Dir | Payload | Server checks | Rate limit |
|---|---|---|---|---|
| `ChaseCutscene` | S→C | chaseId, cars, endsAt | — (owner and thief only) | — |
| `PickChaseCar` | C→S | chaseId, uuid | is that chase's owner, phase 0, uuid owned + spawnable, first pick | 2/s |
| `ChaseInvite` | S→C | chaseId, carName, rarity, joinUntil | — | — |
| `JoinChase` | C→S | chaseId | chase exists, window open, in zone (server distance), driving a car, not holder/owner/in another chase, slots left | 2/s |
| `ChaseHit` | S→C | chaseId, hitterName, hp, paid | — | — |
| `ChaseEnded` | S→C | chaseId, outcome, text | — | — |
| `ChaseUpdate` | S→C | chaseId, positions, timeLeft | — (2 Hz, participants + in zone) | — |
| `PlayerDots` | S→C | packed buffer | — (1 Hz, unreliable) | — |

Wrong types, unknown ids and spam are ignored (`RateLimit`, as in Phases 3–4).

## 8. Config (all `[TUNE]`)
```lua
Chase = { ZoneRadius = 800, JoinWindow = 30, MaxChasers = 5, StolenCarHP = 100,
	DamagePerHit = 10, HitMinRelSpeed = 20, HitCooldown = 1,
	Phase2HP = 50, OwnerHitsToRecover = 5, MaxDuration = 120, CutsceneTime = 7,
	-- new in Phase 5:
	Phase2Duration = 60, -- phase 2's own timer, from the handover (added at Phase 5 approval)
	Rarities = { Super = true, Hyper = true }, -- spawn-car steals of these rarities start a chase
	HitRange = 1.5, -- studs between hulls (server) that count as contact
	HitWindow = 0.3, -- s of samples searched for the peak closing speed
	MaxPlausibleSpeedFactor = 1.3, -- x the car's top speed; faster samples are ignored
	HitReward = 50, MaxRewardPerChase = 300, -- $ per paid hit / cap per chaser per chase
	OwnerHitShare = 0.1, OwnerShareCap = 150, -- owner's share of each paid chaser hit / cap per chase
	MinRewardDistance = 300, -- studs the chased car must travel before hits pay
	PairRewardCap = 600, PairRewardWindow = 3600, -- $ one player can earn off one holder per window
	UpdateRate = 2 }, -- Hz of ChaseUpdate
Map = { SizePC = 220, SizeMobile = 140, StudsPerPixel = 6, BigMapKey = "M", DotRate = 1 },
```

## 9. Tests (3–4 player playtests; real driving where possible, setup in playtest evals; every test car removed at the end)
1. **What starts a chase:**
   - A Super and a Hyper spawn steal start one; Stock, Street and Sport steals don't.
   - Any player-car steal starts one.
2. **Cutscene:**
   - The thief's car moves < 0.5 studs during the 7 s hold, even with real throttle.
   - The pick spawns the car and starts phase 1. With no pick, the highest-value car is picked at 7 s.
   - Forged `PickChaseCar` calls are refused: wrong owner, someone else's uuid, after the pick, twice.
   - Hold timing is measured: release vs pick.
3. **Invites:**
   - In the zone and driving → invited and can join.
   - Outside the zone or on foot → refused.
   - After 30 s → refused; a 6th chaser → refused.
   - A chaser's unlock on the chased car → refused.
4. **Hits:**
   - At least 20 real rams at ≥ 20 closing: target ≥ 18 counted.
   - Gentle pushes: 0 counted.
   - Two rams within 1 s → one hit.
   - A non-chaser, a faked velocity or a teleported car → nothing.
5. **Cash:**
   - $50 per paid hit, plus $5 to the owner.
   - Nothing before 300 studs travelled.
   - Caps: $300 per chaser per chase, owner share cap, pair cap.
   - The holder earns nothing.
   - Checked in data.
6. **Outcomes:**
   - Thief keeps.
   - Chaser takes: by phase-2 HP 0, and by delivery in phase 2.
   - Owner recovers: phase-1 most hits, 5 phase-2 hits, Take back.
   - Owner leaves → the chase goes on → the thief delivers → the owner's record is gone on rejoin.
   - Owner leaves → timeout → the car is back with the owner on rejoin.
   - Holder leaves.
   - Abandon.
   - Timeout (shortened with a Studio-only override).
   - Each checked with the right data, and with the end messages.
7. **Mini map:**
   - Roads match the city.
   - Dots for all players, chase markers only for participants and players in the zone, zone ring.
   - PC and the device simulator (phone, tablet).
   - Budget measured.
8. **Regression:**
   - Phase 3 spawns and bids.
   - Phase 4 jack, steal, alarm, delivery, take-back.
   - Crashes still bounce.
   - 0–100 and the drift self-test.

## Build order (on branch `phase5-draft`)
1. **Server chase core:**
   - `ChaseService`: start on Super/Hyper spawn steals and any player-car steal.
   - Cutscene hold, server-side pick and auto-pick.
   - Zone, invites, join.
   - Attributes.
   - End rules: delivery, Take back, holder leaves, abandon, timeout; the owner leaving doesn't end it.
2. **Hits:** Heartbeat check with the 0.3 s peak window, HP, both phases, HP-0 transfers, instant rewards with anti-farming.
3. **Client chase UI:** `ChaseController`, `ChaseCutsceneController`, zone ring.
4. **Map:** `MapService` + `MapController` (PC, then mobile), with player dots.
5. **Tests, PROGRESS.md, push.** No merge until you approve.

## Approval points
1. ~~This plan~~ answered (round 2).
2. **After build steps 1–2:** a 3-player test with debug output and no UI. The report covers:
   - The ram hit rate.
   - The cash paid.
   - Both phases and every outcome.
   - The cutscene hold timing.
3. **After step 4:** screenshots of the chase HUD, cutscene and mini map on PC, phone and tablet.
4. **Final playtest → merge** when you approve.

**Not in Phase 5:**
- **Fast travel:** Phase 11. The plan only adds the `InChase` attribute it will check.
- **Freeze button** (§10).
- **Police or NPCs.**
- **Damage to chasers' cars.**
- **Map icons for shops or races:** Phase 10 and later.

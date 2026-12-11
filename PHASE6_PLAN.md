# Phase 6: core economy → MVP playtest (design doc §9 Selling, §14, §17)
**Done when** (doc §17, Car_Game_Phase_Plan.md Phase 6), in order:
1. Players can instant-sell cars.
2. Players see a net worth leaderboard.
3. Players have two early income sources: car earnings (§B) and contracts (§C).
4. The owner runs the MVP playtest of the steal → chase loop with 4–5 friends.

The owner answered the open questions on 2026-12-11; see **Decisions**. Build steps 1–3 (selling and net worth) are done. Approval point 2 passed on 2026-12-11 (see **Approval point 2 decisions**), so car earnings and contracts are being built.

> **Every money number is a placeholder.** Every price, payout and money amount in the game (car values, earnings, caps, contract pay, chase rewards, sell %) is a placeholder. The owner retunes all of them in the final polish (**Phase 12**). They live only in `Config` / `CarCatalog`, marked `[TUNE]`; services and UI text read them from there and never hard-code an amount.

## Decisions (owner, 2026-12-11)
**Selling and net worth**
1. **Instant sell** happens at the garage terminal and pays 50% of the car's value. Allowed for:
   - a stored car;
   - your active car parked on your own plot with nobody in it.
2. **Beginner cars can't be sold.**
3. **Stolen hold:** a car you got by stealing (a delivered stolen car) can't be sold for **10 minutes** after delivery (`Config.Economy.StolenSellHold = 600`). The Sell button shows the time left.
4. **Net worth** = cash + value of owned cars, **excluding the beginner car**. A car in an active chase keeps counting for its owner until the chase ends; its value moves only when the chase ends.
5. **Player list:** NetWorth and Cash as two separate columns, NetWorth first.
6. **During a chase,** you can still sell your stored cars while another of your cars is being chased. Only the chased car is refused.
7. **Leaderboard:** the in-server player list only, for now.
8. **Spawn rate:** unchanged. The owner will redesign the spawn system later, so it isn't touched in Phase 6.
9. **MVP playtest:** in the **published game**. **All player data is wiped before the real launch.** Before launch:
   - switch `DataService` to a new store name (e.g. `PlayerData_v2`), or clear `PlayerData_v1`;
   - write this in the launch checklist.
10. **Note for Phase 7 (not built in Phase 6):** a separate **marketplace building** where players list their cars and others browse them. One marketplace per server (not cross-server). Minimum listing price: 50% of value.

**New income sources**
- **B. Car earnings** (the owner's design): §B.
- **C. Contracts** (renamed from "courier jobs" everywhere): §C.
- **The numbers for both are proposed at approval point 2**, and the owner approves them before they're built.

## Approval point 2 decisions (owner, 2026-12-11)
1. **Car earnings numbers approved as proposed** (§B table): $ per 30 s Beginner 3, Stock 5, Street 12, Sport 30, Super 70, Hyper 160; a 2-hour cap; collect distances 3,000 / 4,000 / 6,000 / 9,000 / 13,000 / 18,000 studs.
2. **All money amounts are placeholders** until Phase 12 (see the note at the top).
3. **Courier jobs are renamed "Contracts"** in code, UI and this plan. There are two types on the contract board:
   - **Normal contract:**
     - Pays $300 / $450 / $600 by route length.
     - Can't be stolen.
     - Hourly cap of $2,400 per player.
   - **Hot contract:**
     - Pays 3× the normal amount.
     - **Can be stolen.** A marker above the car and on the mini map shows it to everyone.
     - If a thief steals it and finishes the delivery, the thief gets the pay and the courier gets nothing.
     - It has its own hourly cap per player: proposed **$1,800**, see §C.
     - The same server checks as a normal contract.
   - No speed bonus, fragile cargo or time limit for now. The owner will rework contracts later.
   - This answers C1.
4. **Fix:** on phones, the "car spotted" spawn alerts drew over the garage menu. They are now hidden while the garage menu (or the contract board) is open.

## Playtest feedback decisions (owner, 2026-12-12) — these replace the contract rules above
1. **Contracts use your own car; there is no job car.**
   - After picking an offer, you pick which of your cars does it from car cards (name, rarity, a picture slot), like the chase car cards.
   - Only cars that can be spawned are listed: not out stolen, not in a chase. Beginner cars count.
   - The car spawns at your garage (normal garage rules, plus point 4) and the contract starts once you're in it.
   - The HUD shows the car (name and rarity) for the whole contract.
   - The car is never removed when a contract ends, succeeds or fails. It stays your active car.
   - The car can't be stolen on foot during any contract, Normal or Hot.
2. **Hot contracts:**
   - Pay **5×** the Normal pay.
   - The car has **150 HP**. Other players' cars damage it by ramming, with the same server hit check as chases, the same damage per hit and the same HP bar.
   - At HP 0 the contract fails. The player with the most hits (ties: last hit) gets **50% of the pay**, counted on their own Hot hourly cap, so friends can't farm it.
   - Everyone sees the "HOT CONTRACT $X" marker, the HP bar and the yellow mini-map dot. Only the driver sees the checkpoints.
   - Hot contracts can no longer be stolen, so the "thief gets the pay" rule is gone.
3. **Bug fix:** getting out during a contract shows "Get back in: 0:59". Getting back in stops it. At 60 s the contract fails, and the car stays.
4. **You can always spawn your own car at your garage:**
   - Another player's empty car in your bay is moved aside to the nearest free spot.
   - If a car with a driver, or a player, is in the bay, your car spawns at the nearest free spot beside it.
   - Another player never blocks the spawn.
5. **Cash counter** in a screen corner on PC, phone and tablet, clear of the mini map, chase HUD and menus. The owner's message was cut off after "with a short…"; built as a short "+$X" / "−$X" pop when cash changes (assumption, to confirm).

## Hot contract feedback (owner, 2026-12-12, second round) — replaces the wreck rule in point 2 above
1. **Bug: fast rams didn't count.** Contracts and chases already share one hit check (`ChaseService` Heartbeat, `Targets`), so the bug was in that shared check; chases had only been tested at 23–35 studs/s.
   - The cause: on a fast ram the hitter's client bounces it off just before the bumpers meet, and the server's smoothed copy stops short. The faster the ram, the further short: 3.1 studs at 136 studs/s, outside `HitReach` (3).
   - Fix, for chases and contracts alike:
     - The reach grows with the closing speed: `max(HitReach, peak × HitReachTime 0.04 s)`, at most `HitReachMax` (8).
     - The bounce test also needs the hitter's own speed to drop (`HitBounceDrop`, and at least half the closing-speed drop), so a fast car passing close by can't count.
     - The plausibility cap for the car being hit is both cars' top speeds together (a knocked car can pass its own top speed).
2. **Wrecked Hot contract: the top rammer gets the car, not cash.**
   - At HP 0 the player with the most hits (ties: last hit) takes the car.
     - Its record moves to their garage at once (no chase), with its stored car earnings, under a new uuid and with the stolen-car sell hold (10 min).
     - The model is removed and the driver is left on foot.
     - Messages: "<Name> wrecked your car and took it" and "You took <car>!".
   - The 50% cash payout is removed (`WreckShare` is gone).
   - If the top rammer's garage is full, nobody gets the car. It stays with its owner and the contract still fails.
   - **No beginner cars on Hot contracts:** they're left out of the Hot car cards, and the server refuses them. Normal contracts still take them.
   - The Hot offer on the board warns: "Everyone can ram you. Wrecked = the top rammer takes your car".

## What the docs list for Phase 6
- **Instant sell** for `Economy.InstantSellPercent` (50%) of value, in the dealership (decision 1).
- **Net worth** = cash + owned car values (§14), on the leaderboard (decision 4 excludes the beginner car).
- **Phase plan:**
  - `EconomyService` with `InstantSell(player, carId)` and `GetNetWorth(player)`.
  - A `leaderstats` NetWorth value.
  - Remote `InstantSell`.
- **Design-doc note:** Heat 1 first place pays about $1,100. Racing is Phase 10, so the early income comes from §B and §C instead.
- **Not in Phase 6:**
  - The marketplace / showroom, sales tax and purchase protection (Phase 7).
  - The iPad Leaderboard app (Phase 8).
  - Value changes (Phase 9).
  - Racing (Phase 10).
  - Cash locks (Phase 11).
  - Spawn system changes (decision 8).

## Reused from Phases 0–5
- **`DataService`:**
  - `GetData`.
  - `AddCash`, the only way cash changes; it keeps `leaderstats.Cash` in sync.
  - `AddCar` / `AddRecord`.
  - The `CarStolen` message handler.
  - `leaderstats`.
- **`DealershipService`:**
  - The garage terminal → `openGarage` → `OpenGarage` list.
  - `stolenUuids`.
  - The `Garage.RequestRange` check.
  - `InDealership` (5 Hz, own plot only).
  - `GarageHasRoom`, `GetGarageZone`.
- **`VehicleService`:** `GetActiveCar`, `IsProtected` (Hot / InChase / BeingStolen), `Despawn`.
- **`StealService`:** `TrustedSpeed` (server-measured speed, used by §B and §C), `GiveCar`, `deliverStolen`.
- **`RateLimit.Allow(player, key, seconds)`.**
- **Client:** `GarageController` (menu and toasts).
- **Values:** each record's `BaseValue`. Nothing changes value until Phase 9.

## 1. Server: `EconomyService` (new, `src/server/Services/EconomyService.luau`)
- **`SellPrice(record)`:** `math.floor(record.BaseValue * Config.Economy.InstantSellPercent)`.
- **`GetNetWorth(player)`:** `data.Cash + Σ record.BaseValue` over `data.Cars` where `not record.IsBeginner` (decision 4).
  - **Chased car:** a car stolen from you (Hot, in a chase or not) is still a record in your data until delivery or a chase handover with `GiveCar`, so it keeps counting for you. It moves to the new owner only at that moment.
  - **Hot spawn car:** it's in nobody's data until delivered, so it counts for no one until then.
- **`SellInfo(player, uuid, record, ctx) → canSell, why, holdLeft`:** used by both the garage list and the sale, so the button and the server always agree.
- **`InstantSell(player, uuid)`:** only when every §2 check passes:
  1. If it's the active car, `VehicleService.Despawn` it (a protected car is refused).
  2. Remove the record.
  3. `DataService.AddCash(player, price)`.
  4. Refresh NetWorth.
  5. Re-send the garage list.
  6. Toast: "Sold <car> for $X".

  Steps 2–3 run with no yield between them, so a sale is all-or-nothing.

## 2. Instant-sell checks (all on the server; anything else is refused)
- `uuid` is a string and the record is in **this player's** data.
- **Rate limit:** `RateLimit.Allow(player, "InstantSell", Config.Economy.SellCooldown)` (1 s).
- **At your garage:** within `Garage.RequestRange` of your own `GarageZone`.
- **In the dealership** (decision 1):
  - **Allowed:**
    - Stored (not out in the world).
    - Your active car with `InDealership = true`, no driver, and not `IsProtected`.
  - **Refused:**
    - A car out in the city ("Out in the city").
    - A car with someone in it.
    - A car stolen from you ("Stolen").
    - The chased car ("In a chase"). Your other stored cars stay sellable (decision 6).
- **Beginner car:** refused ("Beginner car") (decision 2).
- **Stolen hold** (decision 3):
  - Refused while `os.time() - record.StolenDeliveredAt < StolenSellHold`. The server sends `holdLeft`, and the button shows "Sell in m:ss".
  - `StolenDeliveredAt` is set when a stolen car becomes yours:
    - `DataService.AddRecord`: a delivered stolen player car, including a chase handover through `GiveCar`.
    - The two HotSpawnCar delivery paths (garage delivery and `GiveCar`).
  - Not set for bid wins, or for cars given with the dev panel.
- **Phase 7 guard:** `record.ForSale == false`.

## 3. Net worth on the leaderboard
- `leaderstats` gets an `IntValue` **NetWorth**, created **before** `Cash`. The player list shows both columns, NetWorth first, and is ranked by it (decision 5).
- **Refresh:** every player at 1 Hz, plus immediately after a sale. A loop can't miss any of the many places cash and cars change.
- In-server only (decision 7).

## 4. Client
- **`GarageController`:** each row gets a **Sell** button on the right. It shows one of:
  - "Sell $X";
  - the refusal reason, greyed out;
  - "Sell in m:ss" during the stolen hold, counting down locally.
- **Confirm step:** "Sell <car> for $X? Yes / No".
- Same layout on PC, phone and tablet.
- §B adds each car's stored cash and collect distance to the row.

## 5. Remotes, network and rate limits
| Remote | Direction | Payload | Server checks |
|---|---|---|---|
| `InstantSell` | C→S | `uuid` | type, ownership, §2 checks, `SellCooldown` 1 s |
| `OpenGarage` (changed) | S→C | rows gain `sellPrice`, `canSell`, `why`, `holdLeft` (+ §B: `storedCash`, `collectDistance`) | — |
| `ContractBoard` | S→C | `{ offers = { { hot, length, pay, distance } }, cars = { { uuid, carId } }, capLeft, hotCapLeft, busy }` | — (opened by the terminal prompt, 1 s per player) |
| `TakeContract` | C→S | offer index, car uuid | rate limit 2 s, offer from this visit, the car is yours and not out stolen, not in a chase, at your garage, no running contract, cap left |
| `ContractState` | S→C | `{ pay, hot, carId, from, points, next, started, outUntil?, hp?, maxHp? }` or nil | — (to the driver only) |
| `HotContracts` (unreliable) | S→C all | `{ { x, z } }` | — (2 Hz, Hot contract cars for the mini map) |
| Car earnings | — | no remotes: bar is a server BillboardGui, garage rows carry `storedCash` / `collectDistance` | — |

## 6. Config (all `[TUNE]`)
```lua
Economy = { InstantSellPercent = 0.5, SellCooldown = 1, StolenSellHold = 600, -- new: SellCooldown, StolenSellHold
	SalesTax = 0.10, ProtectionDays = 3, ProtectionMinPricePercent = 0.5, ProtectionMinOwnedHours = 24,
	CashLockPercent = 0.30, LockDays = 7 },
CarEarnings = { Tick = 30, CapTicks = 240, -- 240 ticks = 2 h
	PerTick = { Beginner = 3, Stock = 5, Street = 12, Sport = 30, Super = 70, Hyper = 160 },
	CollectDistance = { Beginner = 3000, Stock = 4000, Street = 6000, Sport = 9000, Super = 13000, Hyper = 18000 },
	SpeedFactor = 1.3, MinUpright = 0.5, GroundRay = 10, BarDistance = 400 },
Contracts = { Pay = { Short = 300, Medium = 450, Long = 600 }, HotMultiplier = 5, HotHP = 150,
	HourlyCap = 2400, HotHourlyCap = 4500, CapWindow = 3600,
	Length = { Short = { 700, 1600 }, Medium = { 1600, 2800 }, Long = { 2800, 4500 } }, -- driven studs through the checkpoints
	Checkpoints = 3, CheckpointRadius = 45, SpeedFactor = 1.3, LegDistanceShare = 0.8, AbandonTime = 60,
	TakeCooldown = 2, MarkerDistance = 2000, MapRate = 2 },
```

## B. Car earnings (approved numbers; `EarningsService`)
| Car | $ per 30 s | $ per hour | Cap (2 h) | Collect distance |
|---|---|---|---|---|
| Beginner | 3 | 360 | 720 | 3,000 studs |
| Stock | 5 | 600 | 1,200 | 4,000 |
| Street | 12 | 1,440 | 2,880 | 6,000 |
| Sport | 30 | 3,600 | 7,200 | 9,000 |
| Super | 70 | 8,400 | 16,800 | 13,000 |
| Hyper | 160 | 19,200 | 38,400 | 18,000 |

All amounts are placeholders until Phase 12 (`Config.CarEarnings`).

- **Earning:**
  - Each player has their own 30 s clock, starting when their data loads. On every tick, each of their cars adds `PerTick` to `record.StoredCash`, up to `PerTick × CapTicks`.
  - There's no offline earning: the clock only runs while the player is in the server.
  - A car stolen from you (Hot, still in your data) earns for nobody until it's delivered or returned.
- **Collecting** (server, 5 Hz):
  - The run counts while the owner drives their own active car, it carries cash, and it isn't protected (Hot / in a chase / being broken into).
  - Each sample adds the distance moved, but only if all of these hold:
    - step speed ≤ top speed × 1.3 (a teleport or speed hack counts 0);
    - `UpVector.Y ≥ 0.5` (not upside down);
    - ground within 10 studs below (not flying).
  - At the collect distance, the whole `StoredCash` is paid with `AddCash` and the car is emptied, with no yield between the two.
  - **Getting out, swapping cars or the car being stolen resets the run.** The cash stays in the car.
- **Stolen cars:** `StoredCash` is on the record, so it moves to the thief on delivery (`AddRecord` copies the record) and they can collect it.
- **Highlight bar:** a server-made BillboardGui above the car (seen by every player within 400 studs, always on top) shows the cash and a progress bar while the owner is on a collection drive.
- **Garage list:**
  - Each row has a second line: "$X stored · drive N studs".
  - The sell confirm warns when the car's stored cash would be lost; selling doesn't pay out stored cash.
- **Exploit notes:**
  - Ticks run on the server clock.
  - Distance is measured on the server with the checks above.
  - A bot driving in circles is limited by the 2 h cap.
  - Hovering within 10 studs of the ground still counts (known limit).

## C. Contracts (`ContractService`, `ContractController`)
- **Contract board:** a second prompt on your garage terminal, "Contracts", key **G** (C is the A-Chassis clutch). Only your own plot's board works. It offers:
  - one Normal contract of each length (Short / Medium / Long);
  - one **Hot** contract of a random length;
  - your cap left for each type.
- **Route:**
  - Up to `Checkpoints` (3) car-spawn points in order. The last one is a random spawn point. The **driven length** (garage → each checkpoint) picks the band: Short 700–1,600, Medium 1,600–2,800, Long 2,800–4,500 studs.
  - The in-between checkpoints are the spawn points nearest to evenly spaced spots on the straight line, each further along than the last and not far off the line (no backtracking).
  - The city has only 31 spawn points, so some Short routes have just the destination. Every plot gets at least one route of each length (checked for all 20 plots; plots 6 and 13 have only one Short destination).
  - The destination is never the same as your last contract's (`data.LastContractRoute`).
- **Taking one:** tap an offer, then pick one of your cars from the car cards (best first; name, rarity, a picture slot for later thumbnails). The server checks:
  - rate limit (2 s);
  - the offer came from this board visit;
  - the car is in your data and not out stolen (a car in a chase is out stolen);
  - Hot only: not your beginner car (the Hot car cards leave it out too);
  - you're not in a chase;
  - you're within `Garage.RequestRange` of your garage;
  - you have no contract running;
  - you have cap left.

  The car spawns at your garage with the garage-menu rules (`DealershipService.SpawnOwnedCar`, which never refuses because of another player, see the spawn rules below) and seats you. The contract starts when you're in it.
- **During a contract** (attribute `ContractId` on the car):
  - It can't be stolen (`StealService.IsStealable`), stored in the garage, or sold.
  - The garage won't take out another car ("Finish your contract first"), so the contract car can't be swapped away.
  - It keeps earning car earnings (§B) as usual.
- **Driving:**
  - A checkpoint counts when you drive the car within 45 studs of it.
  - The minimum leg time uses the chosen car's own top speed.
  - A leg **fails the contract** if either is true:
    - it was done faster than its straight length ÷ (top speed × 1.3);
    - the job car really travelled less than 80% of that length on it (`LegDistanceShare`), counted from 5 Hz server samples where any step faster than top speed × 1.3 counts 0.

    So a teleport fails even after waiting out the minimum time; the playtest found that gap and it's now closed.
  - Checkpoints must be in order.
  - HUD (bottom centre): "HOT Contract $X · Kestrel GT (Sport) · HP 150/150 · checkpoint n/3 · N studs" (HP on Hot only).
  - A tall see-through column marks the next checkpoint, and a green square shows it on the mini map. Both are sent only to the driver.
  - **Out of the car:** "Get back in: 0:59" (or "Get in your car" before the start) counts down above the HUD. Getting back in stops it; at `AbandonTime` (60 s) the contract fails.
- **Hot contract:**
  - Pay = `Pay[length]` × `HotMultiplier` (5).
  - The car has `HotHP` (150). Every other player driving a car is checked against it with the chase hit check (`ChaseService.Targets`, same Heartbeat code as chases: hull contact, peak closing speed, `HitCooldown`, plausibility caps), `Chase.DamagePerHit` (10) a hit.
  - Every player sees one server billboard above the car: "HOT CONTRACT $X" with the chase-style HP bar under it (lifted by its own height, so it sits above the §B collect bar), plus a pulsing yellow dot on every mini map (2 Hz).
  - **At HP 0** the contract fails for the driver and the player with the most hits (ties: last hit) **takes the car**:
    - The record moves to their garage at once via `DataService.AddRecord`. It keeps its stored earnings, gets a new uuid, and `StolenDeliveredAt` starts the 10-minute sell hold.
    - The model is removed, so the driver is on foot. Nobody gets cash.
    - If their garage is full, nothing moves: the car stays with its owner.
- **Pay and caps:**
  - Each player has a separate rolling cap for Normal ($2,400/h) and Hot, stored in `data.ContractLog` (saved, so rejoining doesn't reset it).
  - A payout is limited to the cap left.
- **Ending:** the contract fails when the car is gone (destroyed), you leave, you're out of it for 60 s, a leg is too fast, or a Hot car reaches HP 0. **The car is never removed by a contract ending**; it stays your active car where it is.
- **Hot cap proposal: $4,500 per player per hour** (placeholder): one Hot Long ($3,000) plus a bit, or two Hot Shorts ($1,500 each) and a Medium.
  - With the Normal cap, contracts top out at $6,900/h for a player nobody rams.
  - Hot pays 5× but can be wrecked by anyone, and a wreck costs you the car itself (the top rammer takes it).
  - Raise or lower it in `Config.Contracts.HotHourlyCap`.
- **Spawning your car at your garage** (garage menu and contracts):
  - Other players' empty cars in your bay are moved to the nearest free spot (a car-sized box with nothing solid in it, on a grid around the bay).
  - A driven car, or a car being broken into / in a cutscene, or another player standing in the bay: your car spawns at the nearest free spot instead.
  - It never refuses because of another player.
- **Exploit notes:**
  - Teleport and speed hacks fail the minimum leg time.
  - Checkpoints count only in order.
  - Caps are per player and saved.
  - Offers live on the server, and the client only sends an index.
- **Not built (owner):** speed bonus, fragile cargo and time limits.

## 7. Tests (2–3 player playtests; setup in playtest evals; every test car removed at the end)
1. **Sell a stored car:** real key press on the garage terminal, Sell, Yes.
   - Cash rises by `floor(0.5 × BaseValue)`.
   - The record is gone.
   - It stays that way after a rejoin.
2. **Sell your parked active car on your own plot:** the model is removed and the cash is paid.
3. **Refusals** (each with a toast and no data change):
   - Out in the city.
   - Seated in it.
   - Stolen from you.
   - The chased car; another stored car still sells.
   - Beginner car.
   - From far away (forced remote call).
   - A fake or another player's uuid.
4. **Stolen hold:** deliver a stolen car → the button shows "Sell in 9:5x" and the server refuses. After 600 s (or with `StolenDeliveredAt` moved back in an eval) it sells. A bid-won car has no hold.
5. **Spam:** 20 forced calls in one second → at most one sale.
6. **Net worth:**
   - It excludes the beginner car.
   - Columns are NetWorth then Cash, ranked by NetWorth.
   - It updates within 1 s after a bid, a chase payout, a delivery, a sale or an offline `CarStolen` message.
   - A chased player car keeps counting for its owner until the chase ends.
7. **Phone and tablet:** the Sell button and confirm step work with a real tap. Screenshots for the owner.
8. **Phase 3–5 regression:** bid, spawn steal, player-car steal, a full chase with payouts, and the garage spawn.
9. **§B car earnings:**
   - Drive each rarity's collect distance and time it.
   - Cash builds only while online and stops at the cap.
   - Getting out resets the run.
   - Teleport, overspeed and flying samples count 0.
   - A stolen car's stored cash goes to the thief on delivery and they can collect it.
   - Another player sees the bar.
   - The garage row shows cash and distance.
10. **§C contracts:**
   - Normal pay per length.
   - Checkpoint order.
   - A too-fast leg fails (teleport).
   - Hourly caps, including after a rejoin.
   - No repeated destination.
   - The car picker lists only spawnable cars; the picked car spawns at your garage and the contract starts once you're in.
   - A contract car can't be stolen, stored or sold, and the garage won't swap it.
   - Hot: marker, HP bar and mini-map dot seen by others, checkpoints not; a real ram takes 10 HP.
   - Hot rams: 20 real high-speed rams (different cars, a fast car on a slow contract car) → at least 18 count; gentle pushes and fast close passes → 0.
   - Hot wreck: the car moves to the top rammer with its stored cash and the sell hold; the driver is on foot. A full garage → no transfer. A beginner car is refused for Hot.
   - Get out → countdown; get back in → it stops; 60 s out → fail, the car stays.
   - The car stays after success and after failure.
   - Spam `TakeContract`.
11. **Phones:** spawn-alert banners hidden while the garage menu or contract board is open.
12. **Garage spawn never blocked:** another player's empty car in your bay is moved aside; a driven car or a player in the bay → your car at the nearest free spot.
13. **Cash counter:** PC, phone and tablet, no overlap with the mini map, drift HUD, chase HUD or menus; a +/− pop on change.

## 8. What a new player can earn (racing doesn't exist until Phase 10)
**Before Phase 6** (current `Config`):
- $1,000 `StartingCash`.
- Chase hit cash: $50/hit, at most $300 per chase, $600/hour per pair.
- Realistically **$0–600/hour**, so a Street car (~$6,000) takes **8+ hours, or never**.

**With Phase 6 selling:**
- Steal-and-sell: about 40 spawns/hour per server, worth about $6,300 each when sold.
- In a 20-player server, about **1.5–3 h** to $6,000, with huge variance; nothing for a player who keeps losing the steal race.
- In a 4–5 player test, under 30 min.
- Spawns stay as they are (decision 8).

**With §B and §C:**
- A steady income that doesn't depend on winning steals. The target set by the owner:
  - A new player with only a beginner car plus contracts affords a Street car in about **1.5–2 hours of active play**.
  - Owning more, and rarer, cars clearly earns more.
- **Approved numbers (approval point 2):**
  - Beginner car $360/h plus Normal contracts $2,400/h = $2,760/h, so a Street car in about **1.8 h**.
  - Hot contracts (5× pay, cap $4,500/h proposed) can shorten that a lot for a player nobody wrecks; in a busy server a wreck costs the driver the car (never a beginner car, which can't go on Hot).

## Build order (on branch `phase6-draft`)
1. `EconomyService`: `SellPrice`, `GetNetWorth`, the NetWorth leaderstat (before Cash) and its 1 Hz refresh.
2. `InstantSell` with every §2 check (including the stolen hold); the garage list gains `sellPrice` / `canSell` / `why` / `holdLeft`.
3. `GarageController`: the Sell button, hold countdown and confirm step (PC, phone, tablet).
4. **Approval point 2:** the owner approves the §B and §C numbers.
5. Car earnings (§B).
6. Contracts (§C): Normal and Hot (C1 answered at approval point 2).
   - Also the phone fix: spawn alerts are hidden while the garage menu is open.
7. Tests §7, PROGRESS.md, push. No merge until the owner approves.

## Approval points
1. **This plan** (decisions recorded).
2. **After build steps 1–3:**
   - Sell refusal, hold and spam tests.
   - A net-worth check.
   - Phone and tablet screenshots.
   - **Proposed numbers for §B and §C.**
3. **After §B and §C:**
   - An income-rate check against the approved numbers.
   - Their exploit tests.
4. **Final playtest → merge and publish** when the owner approves. Then the owner's MVP playtest with 4–5 friends in the published game, and a data wipe before the real launch.

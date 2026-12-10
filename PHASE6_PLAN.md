# Phase 6: core economy → MVP playtest (design doc §9 Selling, §14, §17)
**Done when** (doc §17, Car_Game_Phase_Plan.md Phase 6), in order:
1. Players can instant-sell cars.
2. Players see a net worth leaderboard.
3. Players have two early income sources: car earnings (§B) and courier jobs (§C).
4. The owner runs the MVP playtest of the steal → chase loop with 4–5 friends.

The owner answered the open questions on 2026-12-11; see **Decisions**. Build steps 1–3 (selling and net worth) come first. Car earnings and courier jobs are built only after the owner approves their numbers (approval point 2).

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
- **C. Courier jobs:** §C.
- **The numbers for both are proposed at approval point 2**, and the owner approves them before they're built.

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
| §B / §C remotes | | listed in §B and §C | |

## 6. Config (all `[TUNE]`)
```lua
Economy = { InstantSellPercent = 0.5, SellCooldown = 1, StolenSellHold = 600, -- new: SellCooldown, StolenSellHold
	SalesTax = 0.10, ProtectionDays = 3, ProtectionMinPricePercent = 0.5, ProtectionMinOwnedHours = 24,
	CashLockPercent = 0.30, LockDays = 7 },
CarEarnings = { ... }, -- §B, values after approval point 2
Courier = { ... },     -- §C, values after approval point 2
```

## B. Car earnings (owner's design; built after the numbers are approved)
- **Earning:**
  - Every owned car earns money **every 30 s**, only while its owner is in the game. There's no offline earning.
  - Rarer cars earn more. The beginner car earns a very small amount.
- **Stored in the car:**
  - The money builds up on the car's record (`record.StoredCash`), up to a cap of about 2 hours' worth per car.
  - It's saved with the record.
- **Collecting:**
  1. Take the car out and drive it a set distance. Rarer cars need a longer drive.
  2. When the distance is reached, the car's whole amount is paid at once through `AddCash`.
- **Distance is measured on the server and cheat-proof:**
  - Samples use `TrustedSpeed` (the existing 5 Hz position samples).
  - A sample faster than the car's top speed × 1.3 is ignored.
  - A teleport (a jump between samples) counts 0.
  - No progress while airborne or upside down.
  - Getting out of the car, or the car being stolen, **resets the run's progress**. The money stays in the car.
- **Stolen cars:**
  - Uncollected money goes with the car: it's on the record, so whoever owns the car after delivery can collect it.
  - A stolen car doesn't earn for anyone while it's Hot (owner decision needed only if this should change).
- **Highlight bar:** while a car carrying money is out on a collection drive, a bar above it that **every player can see** shows the cash amount and the drive progress. It makes the driver a target.
- **Garage list:** shows each car's stored cash and its collect distance.
- **Exploit notes:**
  - Earnings tick on the server from the player's join time, so the client can't speed them up.
  - Alt accounts only earn on their own cars.
  - Server-side distance stops teleport and speed hacks. A bot driving loops is still possible; the cap limits it.
- **Tests:**
  - Earn rate per rarity.
  - The cap.
  - No earning while offline.
  - Collect distance per rarity.
  - The run resets on exit and on steal.
  - Teleport / overspeed / airborne samples count 0.
  - A stolen car's cash is collectable by the thief after delivery.
  - The bar is visible to other players.
  - The garage list shows cash and distance.

## C. Courier jobs (built after the numbers are approved)
- **Job board:** one at each dealership. Take a job to drive a job car from A to B for about $300–600.
- **Server checks:**
  - Checkpoints in order.
  - A minimum time per leg: leg length ÷ (job car top speed × 1.3).
  - A per-player hourly cap.
  - The same route is never given twice in a row.
- **Exploit notes:**
  - Teleport and speed hacks fail the checkpoint and minimum-time checks.
  - Auto-drive bots are limited by the hourly cap.
  - Alts are limited by the per-player cap.
- **Tests:**
  - Pay per route.
  - Checkpoint order.
  - Too-fast legs are refused.
  - Hourly cap.
  - No repeated route.
  - Job car cleanup when abandoned or the player leaves.
- **Open question C1 (owner):** can job cars be stolen?
  - (a) No, job cars are safe.
  - (b) Yes, and the thief can finish the delivery for the pay.
  - (c) Yes, and the thief keeps it as a normal Stock car.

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
9. **§B and §C** tests, once built.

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
  - A new player with only a beginner car plus courier jobs affords a Street car in about **1.5–2 hours of active play**.
  - Owning more, and rarer, cars clearly earns more.
- **The numbers are proposed at approval point 2.**

## Build order (on branch `phase6-draft`)
1. `EconomyService`: `SellPrice`, `GetNetWorth`, the NetWorth leaderstat (before Cash) and its 1 Hz refresh.
2. `InstantSell` with every §2 check (including the stolen hold); the garage list gains `sellPrice` / `canSell` / `why` / `holdLeft`.
3. `GarageController`: the Sell button, hold countdown and confirm step (PC, phone, tablet).
4. **Approval point 2:** the owner approves the §B and §C numbers.
5. Car earnings (§B).
6. Courier jobs (§C), once C1 is answered.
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

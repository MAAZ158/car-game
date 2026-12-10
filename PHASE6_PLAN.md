# Phase 6: core economy → MVP playtest (design doc §9 Selling, §14, §17)
**Done when** (doc §17, Car_Game_Phase_Plan.md Phase 6):
- players can instant-sell cars;
- players see a net worth leaderboard;
- then the owner runs the MVP playtest of the steal → chase loop with 4–5 friends.

Nothing in this plan is built until the owner answers the open questions (§9) and approves it.

## What the docs list for Phase 6
- **Instant sell:** any car for `Economy.InstantSellPercent` (50%) of its value. The owner's rule for this phase: **the car must be in the dealership**.
- **Net worth** = cash + the total value of owned cars (§14), shown on the leaderboard.
- **Phase plan:**
  - `EconomyService` with `InstantSell(player, carId)` and `GetNetWorth(player)`.
  - A `leaderstats` NetWorth value.
  - Remote `InstantSell`.
- **Design-doc note (2026-12-07, not built yet):** Heat 1 first place pays about $1,100, so 5–6 race wins buy a Street car. Racing is Phase 10, so this income doesn't exist yet. See §8 and open question 1.
- **Not in Phase 6:**
  - Showroom listings, the sales tax and purchase protection (Phase 7).
  - The iPad Leaderboard app (Phase 8).
  - Detailing or tuning that changes value (Phase 9).
  - Racing (Phase 10).
  - Cash locks (Phase 11).

## Reused from Phases 0–5
- **`DataService`:**
  - `GetData`.
  - `AddCash` is the only way cash changes, and it keeps `leaderstats.Cash` in sync.
  - `AddCar` / `AddRecord`, and the `CarStolen` message handler.
  - The `leaderstats` folder (created in `onPlayerAdded`).
- **`DealershipService`:**
  - The garage terminal prompt → `openGarage` → `OpenGarage` list `{ uuid, carId, out, stolen }`.
  - `stolenUuids`.
  - The `Garage.RequestRange` distance check, as `onSpawnOwnedCar` does it.
  - The `InDealership` attribute (5 Hz, own plot only).
  - `GarageHasRoom`.
- **`VehicleService`:** `GetActiveCar`, `IsProtected`.
- **`RateLimit.Allow(player, key, seconds)`:** the same pattern as `SpawnOwnedCar`.
- **Client:** the `GarageController` menu (one row per car) and its toasts.
- **Values:** `CarCatalog` `BaseValue`, copied into each record's `BaseValue`. A car's value in this phase is its record's `BaseValue`, since nothing changes value until Phase 9.

## 1. Server: `EconomyService` (new, `src/server/Services/EconomyService.luau`)
- **`EconomyService.SellPrice(record)`:** `math.floor(record.BaseValue * Config.Economy.InstantSellPercent)`. It's shared with the garage list, so the button and the payout always match.
- **`EconomyService.GetNetWorth(player)`:** `data.Cash + Σ record.BaseValue` over `data.Cars`. What it counts:
  - Every record in your data counts, including a car currently out stolen (it's still yours until delivery) and your beginner car (open question 6).
  - A stolen car counts for the thief only after delivery, when it moves into their data.
- **`InstantSell(player, uuid)`** handles the `InstantSell` remote. It only applies the sale when every check in §2 passes:
  1. Remove the record from `data.Cars`.
  2. `DataService.AddCash(player, price)`.
  3. If the car is your active car parked on your plot, destroy the model and clear the active slot.
  4. Refresh NetWorth.
  5. Re-send the `OpenGarage` list.
  6. Toast: "Sold <car> for $X".

  Steps 1–2 run with no yield in between. Profile data is in memory, so a sale is all-or-nothing within one frame.

## 2. Instant-sell checks (all on the server; anything else is refused)
- `uuid` is a string, and the record exists in **this player's** data.
- **Rate limit:** `RateLimit.Allow(player, "InstantSell", Config.Economy.SellCooldown)` (1 s).
- **The player is at their garage:** within `Garage.RequestRange` of their own `GarageZone`. You can't sell from across the map.
- **"In the dealership"** (open question 3 decides the exact meaning). Planned:
  - **Allowed:** the car is stored (not out in the world).
  - **Also allowed:** it's your active car with `InDealership = true` on your plot and no driver.
  - **Refused:**
    - A car out in the city.
    - A car you're sitting in.
    - A Hot car (stolen from you, in `stolenUuids`).
    - A car in a chase (`InChase` / `CutsceneCar`).
- **Beginner rule:** see open question 2.
- **Hold rule for freshly acquired cars:** see open question 4. If chosen, it uses `record.AcquiredAt`, which already exists.
- **Phase 7 guard:** `record.ForSale == false` (always false until Phase 7).

## 3. Net worth on the leaderboard
- `leaderstats` gets an `IntValue` **NetWorth**, created **before** `Cash`. Roblox sorts the player list by the first stat, so the list is ranked by net worth.
- **Refresh:** `EconomyService` recomputes every player's NetWorth at 1 Hz, plus immediately after a sale.
  - Why a loop: cash and cars change in many places (bids, chase cash, steals, deliveries, offline `CarStolen` messages). A 1 Hz loop can't miss one.
  - Cost: 20 players × a handful of cars, which is trivial.
- **Global (all-servers) leaderboard:** not planned unless the owner wants one for the MVP (open question 7).

## 4. Client
- **`GarageController`:** each row gets a **Sell $X** button.
  - The server sends `sellPrice` and `canSell` (plus a short `why` when it's refused: "Out in the city", "Beginner car", "Stolen").
  - Tapping Sell opens a **confirm step** ("Sell Vanta Coupe for $3,000? Yes / No"), so a misclick doesn't cost a car. The same layout works on PC, phone and tablet.
- The NetWorth column is in the Roblox player list (no new UI). Phase 8 adds the iPad Leaderboard app.

## 5. Remotes, network and rate limits
| Remote | Direction | Payload | Server checks |
|---|---|---|---|
| `InstantSell` | C→S | `uuid` | type, ownership, §2 checks, `SellCooldown` 1 s rate limit |
| `OpenGarage` (changed) | S→C | list rows gain `sellPrice`, `canSell`, `why` | — |

No new S→C traffic beyond that: NetWorth replicates through `leaderstats` like Cash.

## 6. Config (all `[TUNE]`)
```lua
Economy = { InstantSellPercent = 0.5, SellCooldown = 1, NetWorthRate = 1, -- new: SellCooldown, NetWorthRate (Hz)
	SalesTax = 0.10, ProtectionDays = 3, ProtectionMinPricePercent = 0.5, ProtectionMinOwnedHours = 24,
	CashLockPercent = 0.30, LockDays = 7 },
```
- Values for the early income source (open question 1) are added only once the owner picks one.
- The same goes for a sell hold time (open question 4).

## 7. Tests (2–3 player playtests; setup in playtest evals; every test car removed at the end)
1. **Sell a stored car:** open the garage terminal with a real key press and press Sell, then Yes.
   - Cash rises by exactly `floor(0.5 × BaseValue)`.
   - The record is gone, and NetWorth drops by the other half.
   - After a rejoin, it's still that way.
2. **Sell your parked active car on your own plot:** the model is removed and the cash is paid.
3. **Refusals**, each with a toast and no change to data:
   - A car out in the city.
   - Selling while seated in it.
   - A Hot car (stolen from you, during a chase).
   - Selling from far away (a forced remote call).
   - A beginner car, if question 2 says no.
   - A fake or another player's uuid.
4. **Spam:** 20 forced `InstantSell` calls in one second → at most one sale. The same uuid can't pay twice.
5. **Net worth:** P1, P2 and P3 have different cash and cars, and the player list is ordered by NetWorth. NetWorth updates within 1 s after each of these:
   - A bid.
   - A chase hit payout.
   - A spawn-car delivery.
   - A stolen player-car delivery: the owner's NetWorth drops and the thief's rises.
   - An offline `CarStolen` message applied on rejoin.
6. **Steal → deliver → sell:** steal a Street spawn car, deliver it after 60 s, then sell it for $3,000.
7. **Phone and tablet:** the Sell button and confirm step fit and work with a real tap. Screenshots for the owner.
8. **Phase 3–5 regression:** spawn bid and steal, player-car steal, a full chase and its payouts, and the garage spawn all still work.
9. **Early income source** (once chosen): its own tests, including its exploit checks.

## 8. What a new player can earn right now (racing doesn't exist until Phase 10)
All numbers come from the current `Config` and `CarCatalog`.

**Earning sources today**

| Source | Amount | Limits |
|---|---|---|
| `StartingCash` | **$1,000** once | — |
| Chase hit cash (chaser) | **$50/hit** | Pays only after the chased car has gone 300 studs. At most **$300 per chase**, and **$600/hour per chaser–holder pair**. Needs a car fast enough to catch the thief. |
| Chase owner share | 10% of chaser hits, at most $150/chase | Only when your car is the one stolen. |
| Bidding on spawns | **costs** money | Min bid = full car value. Buying then instant-selling loses 50%. |
| **Phase 6: instant-selling a stolen spawn car** | 50% of its value | Win the steal race, wait the 60 s lock, deliver, then sell. |
| Phase 6: selling your beginner car | $400 / $600 / $750 | Only if open question 2 allows it. Then you have no car. |

**What gets stolen.** Spawns come every 75–105 s, about **40 an hour per server**. Stealing is free. The roll:

| Rarity | Chance | Cars in the catalog | Value | Sell price |
|---|---|---|---|---|
| Stock | 50% | 3 models (non-beginner copies) | $800–1,500 | **$400–750** |
| Street | 28% | Vanta Coupe | $6,000 | **$3,000** |
| Sport | 14% | Kestrel GT | $22,000 | **$11,000** |
| Super | 6% (with a chase) | Nyx Spectre | $60,000 | $30,000 |
| Hyper | 2% (with a chase) | Aurex Zenith | $180,000 | $90,000 |

- On average a spawn is worth about **$12,500**, so about **$6,300** if sold. That's about **$250,000 an hour** entering a server's economy if every spawn is stolen and sold.
- There's **no car shop.** The only legal way to "buy" a Street car is to win a bid of at least **$6,000** on a Street spawn. Stealing one is free, so a new player's first Street car will usually be a stolen one, not a bought one.

**Time to $6,000 cash for a new player** (starting from $1,000, so $5,000 more):

| Situation | Estimate |
|---|---|
| **Today (no selling):** chase hit cash only | About 17 fully-paid chases. Chases need a player-car steal or a Super/Hyper spawn (about 3 an hour per server). A beginner car (110 km/h top speed) rarely catches a Street or better thief. Realistically **$0–600/hour, so 8+ hours, or never**. |
| **Phase 6, full 20-player server** | About 40 spawns/hour shared by 20 → roughly 1–2 steals/hour for a new player. Each steal is **$400–750** (50% of the time), **$3,000** (28%) or **$11,000** (14%). That's about 2 Street-equivalents. Typically **1.5–3 hours**, with huge variance: a player who only ever gets Stock cars needs about 9 steals. |
| **Phase 6, 4–5 player MVP playtest** | About 8–10 spawns/hour per player. Typically **under 30 minutes**. After an hour most players have $20,000+. **Money comes too easily in a small test.** |

**Conclusion.**
- With Phase 6 selling, steal-and-sell becomes the main income, and in small servers it's very generous.
- It has **no sink** except bids, and it gives nothing to a player who keeps losing the steal race. The steal race is won by whoever is closest and fastest, which favours players who already own fast cars.
- Chase hit cash is too small and too rare to be an early income.

## 9. Open questions (gameplay only; the owner decides)

1. **Early income source for the MVP playtest** (racing comes in Phase 10). Pick one, combine them, or none.
   - **(a) Dealership walk-in customers (passive pay):** every N minutes your dealership earns a small amount while you're in the game. Example: $100 every 2 min = $3,000/hour, so a Street car in about 1.7 hours of pure waiting. Temporary: switch it off or shrink it when racing arrives.
     - *Exploit risks:* AFK farming (Roblox kicks after 20 min idle, but anti-AFK macros exist), and alt accounts farming in parallel.
     - *Mitigations:* pay only if you moved or drove in the last N minutes; an hourly cap.
     - *Downside:* it teaches nothing about the core loop.
   - **(b) Courier jobs (deliver a car A → B):** a job board at each dealership. Drive a job car to a marked spot for about $300–600 per run. Example: $400 per ~3 min run ≈ $8,000/hour, so a Street car in about 40 min. The job car could be stealable, adding to the loop.
     - *Exploit risks:* teleport or speed hacks (the server must check checkpoints in order and a minimum time per leg, from the car's top speed), and auto-drive bots.
     - *Mitigations:* a per-player hourly cap; no repeat of the same route back to back.
     - *Cost:* more to build: routes, a job car and markers.
     - Could be permanent.
   - **(c) Early Heat 1 time trial (bring part of Phase 10 forward):** one checkpoint loop. Beat a target time with a Stock car for about $1,100, the amount the design doc already decided for Heat 1 first place, with a daily cap. Example: a ~2 min lap, 5 paid laps a day = $5,500/day.
     - *Exploit risks:* speed or teleport hacks (checkpoint order and minimum segment times, as for (b)), and alts.
     - *Mitigations:* the daily cap.
     - Becomes the real Phase 10 racing later.
   - **(d) No new source:** steal-and-sell only (§8). Optionally lower `InstantSellPercent` or the spawn rate for small servers.
     - *Exploit risks:* friends or alts stealing each other's cars at no risk and instant-selling.
     - *Downside:* players who never win a steal earn nothing.
   - **Recommendation:** **(a)** for the MVP. It's the smallest to build, easy to switch off, and keeps the playtest focused on steal → chase. **(b)** is the better long-term option if you want a permanent non-PvP income.
2. **Beginner cars:** can they be instant-sold ($400–750)?
   - If yes, the player may end up with no car. Can they pick a new beginner car?
   - Should they keep at least one car?
   - Planned: **beginner cars can't be sold.**
3. **"In the dealership" means:**
   - (a) stored in the garage only; or
   - (b) stored, **or** your active car parked inside your plot with nobody in it.
   - Planned: **(b)**.
4. **Hold time before selling a newly acquired car.** Without one, a thief can steal your car, deliver it after 60 s and dump it for 50% at once. You lose 100%, they get 50%, and the car leaves the game.
   - Options: no hold (planned); hold only for stolen-delivered cars (e.g. 10 min); or hold for every newly acquired car.
5. **InstantSellPercent:** keep 50% for every car? Or lower it for cars acquired by stealing (e.g. 30%) so stealing to sell pays less than stealing to keep or race?
6. **Net worth contents:**
   - Count the beginner car? Planned: yes, the doc says "all owned cars".
   - Count a car that's currently stolen from you, until the thief delivers it? Planned: yes.
7. **Leaderboard scope for the MVP:** only the in-server player list (planned), or also an all-servers top-10 board in the world, as a physical board or later in the iPad app?
8. **Player list columns:** NetWorth and Cash (planned, NetWorth first), or NetWorth only so cash stays private?
9. **Spawn rate in small servers:** about 40 spawns/hour is very generous for 4–5 players (§8). Keep it for the MVP playtest, or scale the interval with the player count?
10. **Selling during a chase:** may a player sell their own **stored** cars while one of their cars is being chased (it lowers what a chaser-thief takes, nothing else)? Planned: yes. Only the chased car itself is refused.
11. **MVP playtest setup:**
    - Where: the published game (live data, `PlayerData_v1`) or a Studio Team Test (`PlayerData_Studio`)?
    - Should the playtest's cash and cars be wiped before launch?
    - What counts as "the loop is fun": a short feedback list for the 4–5 friends?

## Build order (after approval, on branch `phase6-draft`)
1. `EconomyService`: `SellPrice`, `GetNetWorth`, the NetWorth leaderstat and its 1 Hz refresh.
2. `InstantSell` remote with every §2 check; the garage list gains `sellPrice` / `canSell` / `why`.
3. `GarageController`: the Sell button and confirm step (PC, phone, tablet).
4. The early income source from question 1, if one is chosen.
5. Tests §7, PROGRESS.md, push. No merge until you approve.

## Approval points
1. **This plan:** answers to the open questions.
2. **After build steps 1–3:** test results for the sell refusals and spam, a net-worth check, and phone/tablet screenshots of the Sell button.
3. **After step 4** (if built): an income-rate check against the numbers in question 1, plus its exploit tests.
4. **Final playtest → merge and publish** when you approve. Then the owner's MVP playtest with 4–5 friends.

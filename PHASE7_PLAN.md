# Phase 7: showroom trading (design doc §9 Selling + Purchase protection, §17 Phase 7)
**Done when** (doc §17, Car_Game_Phase_Plan.md Phase 7):
1. Players can list their cars for sale at their own price, parked on a display spot, either in the city's **marketplace building** or in **their own dealership's showroom**.
2. Other players walk up to a listed car and buy it there, at the listed price.
3. The money and the car move together. The seller pays the sales tax.

The owner approved this plan and answered the open questions on 2026-12-12 (see **Approval point 1 decisions** at the end). Build steps 1–6 are next, on `phase7-draft`.

> **Every money number is a placeholder.** Every price, payout and money amount in the game (car values, sales tax, minimum price) is a placeholder until the final polish (**Phase 12**). They live only in `Config` / `CarCatalog`, marked `[TUNE]`. Services and UI text read them from there and never hard-code an amount.

## Decisions (owner, 2026-12-12)
1. **Both ways to sell exist:**
   - (a) a new **marketplace building** in the city;
   - (b) the design doc's **display slots** in your own dealership's showroom.
2. **Listed cars are physically on display**, parked on a display spot in the marketplace or in the seller's showroom.
   - Buyers walk up to the car and buy it there: a ProximityPrompt, with a server distance check.
   - There are no menu-only listings.
3. **One marketplace building**, in the city. This plan picks its site, its number of display spots and what happens when they're all taken (§A).
4. **A listing ends when the seller leaves the game.** The car goes back to their garage.
5. **A listed car can't be driven or stolen.** Unlisting returns it to the garage.
6. **At most 3 listed cars per player** in total (marketplace and own showroom together).
7. **No offers:** buy at the listed price only.
8. **The bought car goes straight to the buyer's garage.** If their garage is full, the purchase is refused ("Garage full").
9. **The seller must be online for a sale.** Listings only exist while the seller is in the server.
10. **Sales tax 2.5%, paid by the seller** (`SalesTax = 0.025`): a $10,000 sale gives the seller $9,750 and costs the buyer $10,000.
11. **Prices and scope:**
    - Minimum listing price: **50% of the car's value**; no maximum.
    - One marketplace per server (not cross-server).
    - **Beginner cars can't be listed.**
12. **All money values are placeholders** until Phase 12 (in `Config`, `[TUNE]`).

## What the docs say, and what changes
- **Design doc §9 Selling:**
  - "Showroom: owner toggles For Sale on any car and sets their own price."
  - "Only real players buy, and only in person."
  - "10% sales tax on every showroom sale."
- **§9 Purchase protection:**
  - A car bought from a showroom is protected from theft for 3 days if the price is ≥ 50% of value and the seller has owned it for ≥ 1 day.
  - Every listing shows a badge: "🛡️ Protected on purchase" / "❌ Not protected".
- **Phase plan:**
  - `ForSale` / `SalePrice`, limited by the display slot count.
  - Buying in person (ProximityPrompt and a server distance check), `SalesTax`.
  - The protection rule sets `ProtectedUntil`, with badge text on the listing.
  - Remotes `SetForSale`, `BuyListedCar`.

**Changed by the owner's decisions:**

| | Design doc | Phase 7 |
|---|---|---|
| Where | Own showroom only | Marketplace building **and** own showroom |
| Sales tax | 10% | **2.5%**, paid by the seller |
| Listings per player | Display slots | **3 in total**; the showroom still limited by `Dealership.DisplaySlots` (2) |
| Price | Any | **≥ 50% of value**, no maximum |
| Beginner cars | — | **Can't be listed** |
| Listing life | — | **Only while the seller is in the server** |
| Purchase protection | ≥ 50% price, seller owned ≥ 1 day | **≥ 100% price**, seller owned ≥ 24 h, **once per car per 7 days** (approval point 1) |

`SetForSale` becomes two remotes, `ListCar` and `UnlistCar`, because listing needs a place and a price.

**Not in Phase 7:**
- The iPad **Market** app that lists every car for sale (Phase 8).
- Display-slot upgrades and staff that guide visitors to listed cars (Phase 9).
- Cross-server trading (never; decision 11).

## Reused from Phases 0–6
- **`DataService`:**
  - `GetData`.
  - `AddCash`, the only way cash changes (it refuses to go below 0).
  - `AddRecord` (a stolen delivery; it sets `StolenDeliveredAt`), so a sale gets its own function (§1).
  - Every record already has `ForSale`, `SalePrice`, `ProtectedUntil` and `AcquiredAt`. `Dealership.DisplaySlots = 2` is already in the data.
- **`DealershipService`:**
  - The garage terminal → `OpenGarage` list, with the `SellInfo` row hook (EconomyService sets it).
  - `GarageHasRoom`, `stolenUuids`, `GetGarageZone`, `Garage.RequestRange`.
  - `SpawnOwnedCar`.
  - The ProximityPrompt pattern on the terminal.
- **`EconomyService`:**
  - Its `sellInfo` refusal order, which listing reuses.
  - It already refuses a `ForSale` car ("Listed for sale").
  - The 1 Hz NetWorth refresh.
- **`StealService.IsStealable`:** it already honours `ProtectedUntil` (purchase protection only needs to set it) and refuses `ContractId` / `ChaseHold` / `CutsceneCar`.
- **`VehicleService`:** `build` (car model from `ServerStorage`), `IsProtected`, `Despawn`, `GetActiveCar`.
- **`ContractService.carsFor`:** the contract car list.
- **`EarningsService`:** a listed car is still in the seller's data, so it keeps earning until it's sold.
- **`RateLimit.Allow(player, key, seconds)`**, `Remotes.Notify`.
- **`GarageController`:** the row layout and the Sell confirm.

## A. The marketplace building
- **Site:** the empty parking lot south of downtown (`Workspace.City.Roads.ParkingLot`).
  - It's centred at (−500, −1500), 600 × 560 studs: x −800..−200, z −1780..−1220.
  - Read-only queries of the place show nothing on it but painted bay lines: no car spawn points, no dealership plots, no buildings.
  - It sits just off the downtown arterial at z −1000, about 1,200 studs from the city centre (the nearest plot, 1, is at (−158, −95)), so it's easy to reach from every district.
- **Built by a new tool, `tools/BuildMarketplace.luau`,** like `BuildDealerships.luau`.
  - It rebuilds only `workspace.Marketplace`, so it can be re-run.
  - Running it changes the saved place, so the owner is asked first (CLAUDE.md).
- **Greybox building** (art comes in Phase 12):
  - An open-front hall, roof on pillars, about 220 × 140 studs.
  - A wide drive-in entrance facing the arterial (north), and a lettered "CAR MARKET" sign (no real brands).
  - A walking aisle down the middle.
- **24 display spots** (`MarketSpot1`..`24`): two rows of 12, each 14 × 26 studs, with a floor pad and a painted number, facing the aisle.
  - **Why 24:** decision 6 caps a player at 3 listings, so 24 covers 8 sellers at the cap. In a 20-player server most players list one car or none, and showrooms add 2 spots each.
- **When all 24 are taken:**
  - "Marketplace" in the List dialog is greyed out with "Marketplace full (24/24)"; "My showroom" still works.
  - The dialog always shows the free count.
  - A spot frees the moment a listing ends (sold, unlisted, seller left).
  - No queue and no waiting list.
- The server places each listed car on its spot (§2). Players never drive cars onto spots.

## B. Display spots in your own showroom
- `BuildDealerships.luau` adds 4 markers, `DisplaySpot1`..`4`, on the showroom floor (plot-local x −50..0, z −50..−10, behind the glass front).
  - `Dealership.DisplaySlots` (2 now; raised by Phase 9 upgrades) decides how many are used.
  - Re-running the tool rebuilds `workspace.Dealerships` (edit mode: ask the owner first).
- Buyers walk into the showroom through its open back (the office side) to reach a car.
  - The Buy prompt has `RequiresLineOfSight = false`, so it also works through the glass from the pavement. That still counts as in person: the server distance check is what matters.

## 1. Data
- **On profile load:** set `ForSale = false` and `SalePrice = 0` on every record.
  - Listings only live while the seller is in the server (decisions 4 and 9).
  - A server crash can't leave a saved car marked for sale with no listing behind it.
- **New `DataService.TransferRecord(player, record) → uuid?`:** a sold car arriving in the buyer's data.
  - It copies the record under a new uuid like `AddRecord`, but **without** `StolenDeliveredAt` (no stolen sell hold for a bought car).
  - `AcquiredAt = now`, `ForSale = false`, `SalePrice = 0`, `LockedUntil = 0`.
  - `ProtectedUntil` and `LastProtectedAt` are set by the caller (§4, approval point 1). `LastProtectedAt` is copied, never reset.
  - `StoredCash` goes with the car (approval point 1).
- **After a sale,** both profiles are saved right away.
  - `shortcut:` two profiles can't be saved in one atomic step. A server crash between the two saves could leave the car in both garages or in neither. This is the same window as a stolen-car delivery today, and rare. Each sale also writes one line to a capped `data.TradeLog` on both sides (time, car, price, other player), so a report can be checked.

## 2. Server: `ListingService` (new, `src/server/Services/ListingService.luau`)
- **In-memory listings:** `{ id, seller, uuid, where = "Market" | "Showroom", spot, model, price, protected }`.
  - `id` is a new number for every listing, so a relisted car never matches an old buy request.
  - While a listing is live, `record.ForSale = true` and `record.SalePrice = price` mirror it, so every other service can check `ForSale`.
- **Display model:** a new `VehicleService.BuildDisplay(carId, cframe, record)`.
  - The car model with its customisation, in a separate `workspace.Listings` folder. StealService prompts, CrashController, parked-car upkeep and car earnings only look at `workspace.Cars`, so they never see it.
  - Every part anchored; the seat `Disabled` (nobody can sit or drive); attribute `Listed = listing id`; server-owned.
  - A BillboardGui: car name, rarity colour, price, "Seller: Name", the protection badge, and "+$X stored" when the car carries uncollected earnings.
  - A ProximityPrompt "Buy $X" (`Market.PromptRange` 12). The seller's own trigger opens "Unlist?" instead.
- **List** (§3 checks):
  - If the car is your active car parked in your dealership, `VehicleService.Despawn` it first; a refused despawn means no listing.
  - Then take the spot, build the display model, and set `ForSale` / `SalePrice`.
  - Toast "Listed <car> for $X at the Marketplace / in your showroom".
- **Unlist** (garage row or own prompt): destroy the model, free the spot, `ForSale = false`. The car is stored in your garage again (decision 5).
- **Seller leaves** (`PlayerRemoving`): remove all their listings (decision 4). The load-time clear (§1) covers a crash.
- **1 Hz check of every listing:** remove it at once if any of these is true:
  - the seller has left;
  - the record is gone (dev panel reset, an offline `CarStolen` message);
  - the record is no longer `ForSale`;
  - the model was destroyed.

  So nothing can be bought that the seller doesn't still have. The buy re-checks all of it anyway (§4).

## 3. Listing checks (all on the server; anything else is refused)
- **Rate limit:** `RateLimit.Allow(player, "ListCar", Market.ListCooldown)` (2 s).
- **Input:** `uuid` is a string and the record is in **this player's** data; `where` is "Market" or "Showroom".
- **At your garage terminal:** within `Garage.RequestRange` of your own `GarageZone`. You list from the garage menu.
- **Car:**
  - Not a beginner car ("Beginner cars can't be sold", decision 11).
  - Not stolen from you ("Stolen").
  - Not already listed.
  - **Not within the stolen sell hold** ("Just stolen, wait m:ss"). This is the same rule as instant sell; otherwise a fresh steal could be passed to a friend at once.
  - **Stored, or your active car parked in your dealership** (`InDealership`) with nobody in it and not `IsProtected` (Hot / InChase / BeingStolen) or on a contract (`ContractId`).
  - A car out in the city, in a chase or on a contract is refused, so **a listed car can never be in a chase or a contract.** While it's listed it can't be driven or stolen, so it can't get into one either.
- **Price:** an integer, ≥ `ceil(BaseValue × Market.ListingMinPercent)` ("Minimum $X") and < 1e9 (sanity only; no gameplay maximum, decision 11).
- **Limits:**
  - Your listings < `Market.MaxListings` (3) (decision 6).
  - Showroom: your showroom listings < `Dealership.DisplaySlots`.
  - Marketplace: a free spot ("Marketplace full (24/24)").

## 4. Buying (in person, at the listed price)
1. **Prompt:** the buyer triggers the car's "Buy $X" prompt.
   - The server (rate limit 0.5 s) sends `ListingOffer`: id, car, rarity, price, seller, the badge, and pre-check warnings ("Garage full", "Not enough cash").
   - The client shows a confirm panel: Buy / Cancel.
2. **Buy:** Buy fires `BuyListedCar(listingId, price)`.
3. **Checks, all before anything changes:**
   - `RateLimit.Allow(player, "BuyListedCar", Market.BuyCooldown)` (1 s).
   - The listing exists and `price` equals its price ("This listing changed").
   - **Buyer ≠ seller** ("That's your own car").
   - The seller is still in the server with data loaded, and the record is still in their data, `ForSale`, at the same price.
   - The buyer's character is within `Market.BuyRange` (15) of the display model, measured on the server.
   - `DealershipService.GarageHasRoom(buyer)`, else **"Garage full"** (decision 8).
   - Buyer cash ≥ price ("Not enough cash").
4. **The trade, in one block with no yield.** Luau runs one event handler at a time, so nothing else in the server can run in between:
   1. **Remove the listing from the table first.** This is the lock: a second buyer's request, even in the same frame, finds no listing and gets "Already sold".
   2. `AddCash(buyer, −price)`. If it fails, put the listing back and refuse.
   3. `TransferRecord(buyer, record)`. If the protection rule holds (price ≥ value, the seller owned it ≥ 24 h, no protection in the last 7 days), set `ProtectedUntil = now + ProtectionDays` and `LastProtectedAt = now`.
   4. `sellerData.Cars[uuid] = nil`.
   5. `AddCash(seller, price − floor(price × SalesTax))`.

   After the block: destroy the display model, free the spot, notify both ("You bought <car> for $X" / "<Name> bought your <car>: +$Y after 2.5% tax"), refresh NetWorth for both, and save both profiles (§1).
- **Cash and the car always move together:**
  - Every check that can fail runs before step 1.
  - Step 2 is the only step that can still fail, and it rolls back.
  - Steps 3–5 can't fail once the checks passed, since both players' data was checked as loaded and the record as present.
- **Self-check (test hook):** a playtest check asserts:
  - buyer cash before − price = after;
  - seller cash before + price × 0.975 = after;
  - one car fewer for the seller and one more for the buyer;
  - total cars across both unchanged.

## 5. Guards in other services
- **Garage spawn** (`onSpawnOwnedCar` / `SpawnOwnedCar`): refuse a `ForSale` record ("Listed for sale"). It's on display, not in the garage.
- **Contracts:** `carsFor` leaves out `ForSale` cars; `onTake` refuses them.
- **Instant sell:** already refused ("Listed for sale").
- **Store:** doesn't apply. The display model isn't your active car and isn't in `workspace.Cars`.
- **Stealing:** `IsStealable` returns false for a `Listed` model (belt and braces: display models have no Steal prompt).
- **Net worth:** unchanged. A listed car is the seller's until it's sold, then it counts for the buyer.
- **Chase:** a listed car can't be stolen, so it can't be chased. Being in a chase with another of your cars doesn't affect your listings.

## 6. Exploits and risks
- **Two buyers at once:** only the first request finds the listing (§4 step 1). The second gets "Already sold" and pays nothing.
- **Stale or changed listing:** a relisted car has a new id, and the price must match, so a buyer never pays a price they didn't see.
- **Remote buying:** a forced `BuyListedCar` from far away fails the server distance check (decision 2).
- **Buying your own listing:** refused.
- **The seller sells, stores, spawns or loses the car while it's listed:**
  - Instant sell, spawn, contract, steal and store are refused or don't apply (§5).
  - Losing the record any other way (dev reset, an offline steal message) ends the listing within 1 s (§2).
  - The buy re-checks the record anyway.
- **The seller leaves mid-purchase:** the listing is removed on `PlayerRemoving`; any later buy finds nothing.
- **Spam:** every remote is rate-limited; the prompt-to-offer step too.
- **Friend trading (passing a car to a friend cheaply):**
  - The 50% minimum stops a car going to a friend for $1. The friend pays at least half its value and the seller gets 48.75%, slightly worse than instant sell (50%). Giving a car away costs the pair half its value plus 2.5% tax.
  - **No maximum** means cash can be passed by overpricing a cheap car (an alt account farming capped income, then "buying" a Stock car from its main for $50,000). Every such transfer loses 2.5% to tax. It's a known risk under the owner's "no maximum" decision, not something this phase blocks. The TradeLog (§1) makes it visible.
- **Purchase protection and friends:**
  - With a 50% minimum, the doc's "price ≥ 50% of value" condition is **always** true, so protection depends only on the seller having owned the car ≥ 24 h.
  - Two friends can pass a car back and forth every 1–3 days. Each hop costs 2.5% tax on half the value, and gives the car near-permanent theft immunity.
  - That undercuts stealing (the core loop) and the Phase 11 paid car lock.
  - **Closed by approval point 1:** protection needs ≥ 100% of value, so a friend pays full price. A car gets it at most once per 7 days: `LastProtectedAt` travels with the record, so trading back and forth can't renew it.
- **Crash between two profile saves:** §1 shortcut; rare; TradeLog.

## 7. Client
- **`GarageController`:** each row gets **List…** next to Sell, or "Listed · Marketplace · $X · **Unlist**" when listed.
  - The List dialog:
    - where: "My showroom (n/2 free)" / "Marketplace (n/24 free)", greyed with the reason when not possible;
    - a price box with the minimum shown and checked as you type;
    - "Buyer pays $X, you get $Y (2.5% tax)";
    - the protection badge the listing will show;
    - Confirm.
  - A refused car shows the reason greyed out, like the Sell button.
- **New `ListingController`:** the Buy confirm panel (car, rarity colour, price, seller, badge, warnings, Buy / Cancel) and toasts.
- Same `TextScaled` and `UISizeConstraint` style as the garage and contract menus, so it works on PC, phone and tablet. Menus hide the spawn alerts, as in Phase 6.

## 8. Remotes, network and rate limits
| Remote | Direction | Payload | Server checks |
|---|---|---|---|
| `ListCar` | C→S | `uuid, where, price` | §3; `ListCooldown` 2 s |
| `UnlistCar` | C→S | `uuid` | the car is yours and listed; `UnlistCooldown` 1 s |
| `ListingOffer` | S→C | `{ id, carId, rarity, price, seller, protected, storedCash, warn }` | sent on the Buy prompt trigger; 0.5 s per player |
| `BuyListedCar` | C→S | `listingId, price` | §4; `BuyCooldown` 1 s |
| `OpenGarage` (changed) | S→C | rows gain `listed`, `where`, `listPrice`, `canList`, `listWhy`, `minPrice`; the list gains `showroomFree`, `marketFree` | — |

Display models and their billboards replicate like any part, so there's no listings remote. The Phase 8 iPad Market app adds `GetMarketListings`.

## 9. Config (all `[TUNE]`)
```lua
Economy = { InstantSellPercent = 0.5, SellCooldown = 1, StolenSellHold = 600,
	SalesTax = 0.025, -- was 0.10 (decision 10)
	ProtectionDays = 3, ProtectionMinPricePercent = 1.0, ProtectionMinOwnedHours = 24, ProtectionCooldownDays = 7, -- approval point 1
	CashLockPercent = 0.30, LockDays = 7 },
Market = { Spots = 24, MaxListings = 3, ListingMinPercent = 0.5, BuyRange = 15, PromptRange = 12,
	ListCooldown = 2, UnlistCooldown = 1, BuyCooldown = 1, OfferCooldown = 0.5, TradeLogSize = 20 },
```

## 10. Tests (2–3 player playtests; setup in playtest evals; real E / clicks where it matters; test cars removed at the end)
1. **List** from the garage menu (real clicks), at the Marketplace and in the showroom: the car appears on its spot, anchored, with the billboard and prompt.
2. **Listing refusals** (toast and no data change):
   - beginner car;
   - stolen from you;
   - within the stolen hold;
   - out in the city;
   - seated in it;
   - in a chase;
   - on a contract;
   - already listed;
   - under the 50% minimum;
   - a 4th listing;
   - a 3rd showroom listing;
   - Marketplace full (`Spots` lowered in an eval);
   - from far away (forced remote);
   - a fake uuid / another player's uuid.
3. **A listed car can't be driven or stolen:**
   - real E at the seat does nothing;
   - no Steal prompt;
   - a forced steal remote is refused;
   - spawn, contract and instant sell all refuse it.
4. **Unlist** (garage row and own prompt) → stored, spot free.
5. **The seller leaves** → their listings vanish within 1 s; on rejoin `ForSale` is false.
6. **Buy** (real E on the prompt, real click on Buy):
   - the buyer pays the price, the seller gets 97.5%, and the record moves under a new uuid with no stolen hold;
   - the display model is removed and NetWorth updates;
   - both sides persist after rejoining;
   - the §4 self-check holds.
7. **Two buyers in the same frame** (both clients fire `BuyListedCar` in one eval) → exactly one car, one payment.
8. **Buy refusals:**
   - your own listing;
   - garage full;
   - not enough cash;
   - from far away (forced);
   - stale id or wrong price;
   - the seller just left;
   - the record removed in an eval just before.
9. **Spam:** each remote 20 times in a second → limits hold, at most one sale.
10. **Protection:**
    - ≥ 100% price from a seller who has owned it ≥ 24 h → protected (the badge said so, `ProtectedUntil` set, not stealable).
    - Under 100% → not protected.
    - A second qualifying sale within 7 days → not protected.
11. **Phone and tablet:** the List dialog, Buy prompt and confirm with a real tap. Screenshots for the owner.
12. **Regression:** garage spawn, instant sell, spawn steal, player-car steal and chase, Normal and Hot contract, car earnings.

## Build order (on branch `phase7-draft`, after approval point 1)
1. Config, `DataService` (the load-time `ForSale` clear, `TransferRecord`, TradeLog).
2. `tools/BuildMarketplace.luau` and the showroom `DisplaySpot` markers in `BuildDealerships.luau`. **Run in edit mode only with the owner's OK.**
3. `ListingService`: list, unlist, display model, seller-leave cleanup, 1 Hz check; `VehicleService.BuildDisplay`.
4. Guards in DealershipService, ContractService, StealService.
5. Buying (§4).
6. Client: garage List dialog, `ListingController`.
7. Tests §10, PROGRESS.md, push. No merge until the owner approves.

## Approval points
1. **This plan**, plus answers to the open questions. **Passed 2026-12-12.**
2–3. **One combined stop (owner) once list, unlist and buy all work:**
   - screenshots (PC and phone) of the marketplace site and hall, a listed car with its billboard (price, seller, badge, "+$X stored"), the garage List dialog and the Buy confirm;
   - the security tests (§10 2, 3, 7, 8, 9) and the §4 self-check;
   - the protection-rule test (§10 10).
4. **Final playtest → merge and publish** when the owner approves.

## Approval point 1 decisions (owner, 2026-12-12)
1. **Purchase protection: option B.**
   - A bought car is protected from theft for `ProtectionDays` (3) only if:
     - the price is **≥ 100% of the car's value** (`ProtectionMinPricePercent = 1.0`), and
     - the seller has owned it **≥ 24 h** (`ProtectionMinOwnedHours`, from `AcquiredAt`), and
     - the car hasn't had purchase protection in the last **7 days** (`ProtectionCooldownDays = 7`).
   - `record.LastProtectedAt` is a new field that **travels with the car's record** through sales (and steals), so trading it back and forth can't renew it.
   - The listing badge follows this rule live: "🛡️ Protected for 3 days after purchase" or "❌ Not protected — <reason>" (feedback below).
2. **Uncollected car-earnings cash goes to the buyer with the car.** The listing shows it as **"+$X stored"**.
3. **No showroom-listings board in the marketplace.** That's the Phase 8 iPad Market app.

Approval points 2 and 3 are combined into one stop (owner): once list, unlist and buy all work, report screenshots, the security tests and the protection test.

## Owner's playtest feedback (2026-12-12)
1. **Stolen-car deadlines and chase length:** see PHASE5_PLAN.md "Deadlines" (player cars 120 s, Super/Hyper 300 s with an owner-only part after 2:00; spawn cars never time out).
2. **Stealing a car sends your previous active car back to your garage** (also when a chase hands you the car), so you never have two cars out.
3. **Purchase protection, always visible.** The owner's test car (a $22,000 Kestrel GT bought for $11,000) wasn't protected because the price was under full value; nothing said so. Now:
   - the listing board and the Buy panel show "🛡️ Protected for 3 days after purchase" or "❌ Not protected — price under full value / seller owned it less than 24 h / protected in the last 7 days";
   - the List dialog says why a car can't give protection;
   - after buying: "Your <car> is protected for 3 days";
   - the garage row shows "🛡️ 2d 23h left";
   - a protected car out in the city has a 🛡️ above it and no Steal prompt (a forced steal is refused);
   - Studio dev panel: "Age my cars 25 h" (for testing the 24 h rule).
4. **Simple driving controls** (tools/BuildCars.luau): W/Up accelerate, S/Down brake and reverse, A/D steer, Shift drift (gamepad: triggers, left stick, B drift; phone: tap buttons). Automatic gearbox only. Every other A-Chassis control is removed: gears (E/Q), clutch, handbrake, TCS/ABS/CS toggles, gearbox mode (M), mouse steering, the Ignition plugin (F / gamepad B), the key-rebinding panel (V), the gauges' clickable buttons and V hide toggles, and the phone's Tap/Tilt switch.

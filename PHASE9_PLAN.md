# Phase 9: Dealership upgrades (design doc §9 "Upgrades", §17 Phase 9)

Status: **plan only, waiting for the owner's answers (approval point 1).** Branch `phase9-plan`; nothing is built.

**Done when:**
1. Players can spend cash on dealership upgrades (garage size, display slots, staff, detailing and tuning bays) from SORA and see each one change the building.
2. Detailing and tuning change a car's look, stats and value, and stay within its heat class.
3. Every money action is server-checked and rate-limited, and the money and the change happen together.
4. It works on PC, phone and tablet.

> **Every money number is a placeholder** until Phase 12. Amounts live only in `Config`, marked `[TUNE]`.

> **Before any Phase 9 code:** the known issue at the top of PROGRESS.md (ram hits on moving cars don't register reliably) is fixed first, on its own branch, with its own playtest. Phase 9 step A starts only after that fix is merged.

## What the docs say, and what changes

| | Docs | Phase 9 plan |
|---|---|---|
| Upgrades (design doc §9) | Display slots, garage size, staff, detailing bay, tuning bay, repair bay, decor | All but **repair** (open question 5) and **decor** (Robux cosmetic, Phase 11) |
| Data (phase plan) | `Dealership.Upgrades`; `Customization` / `Tuning` / value on each car | Same, plus `ValueBonus` on a car (the base value stays the catalog's) |
| Limits | "Display slots and garage size are limits already checked" | True: `DealershipService` checks `GarageSize`, `ListingService` checks `DisplaySlots`. Phase 9 only raises them |
| Staff | NPCs that walk to listed cars | A receptionist and a guide that walks a visitor to the car they pick |
| Tuning | Within the car's heat class | A total cap (+10% per stat) keeps every car under the next rarity's stock car |
| Remotes | `BuyUpgrade`, `ApplyDetailing`, `ApplyTuning`, `RepairCar` | The first three; `RepairCar` only if open question 5 says keep repair |

## Reused
- `DataService` (profile, `AddCash`). `AddRecord` and `TransferRecord` already copy `Customization` and `Tuning` (stolen and sold cars).
- `DealershipService`: `GetPlotPart`, `GetGarageZone`, the garage-room check (`GarageSize`) and the plot ownership.
- `ListingService`: display spots (`DisplaySpot1..4` exist already; it uses the first `DisplaySlots` of them).
- `EconomyService.GetNetWorth` / the instant-sell price, `LeaderboardService` (it reads net worth).
- `CarStats.TuneValues` / `TopSpeedStuds`: they gain an optional `tuning` argument.
- `RateLimit.Allow`, `Remotes.Notify(text, kind)`, `Menus`, the SORA app style (`Pad/Ui.luau`), `ListDialog`.
- `VehicleService` spawn: it already sets the Tune attributes from `CarStats` on each spawn.

## §1 Upgrade list and levels (open question 1)

Levels live in `Dealership.Upgrades = { Garage = 0, Display = 0, Staff = 0, Detailing = 0, Tuning = 0 }`. The limits are read from Config by level, so the old `GarageSize` / `DisplaySlots` fields become derived values.

| Upgrade | Levels | Effect | Price placeholders [TUNE] |
|---|---|---|---|
| Garage size | 0 → 3 | 5 → 7 → 10 → 15 stored cars | $5,000 / $15,000 / $40,000 |
| Display slots | 0 → 2 | 2 → 3 → 4 showroom spots (4 are built) | $8,000 / $25,000 |
| Staff | 0 → 2 | 1: receptionist (greets, lists your cars for sale). 2: guide (walks a visitor to the car they pick) | $3,000 / $10,000 |
| Detailing bay | 0 → 1 | Opens the bay: paint and rim colour (§3) | $6,000 |
| Tuning bay | 0 → 3 | Unlocks tuning stage 1 / 2 / 3 (§4) | $10,000 / $30,000 / $75,000 |

- **Order:** upgrades can be bought in any order; each one needs the level before it in the same row.
- **Total:** about $227,000 for everything, a bit above one Hyper ($180,000), so it remains a goal for a long time (open question 9).
- **No refunds and no downgrades.** Upgrades stay when cars are sold or stolen.

## §2 Car value (applies to everything that uses value)
- **Value of a car** = `BaseValue + ValueBonus`. `ValueBonus` is new on the car record (default 0) and is raised by detailing and tuning (§3, §4).
- One helper, `EconomyService.CarValue(record)`, replaces every direct `record.BaseValue` read used as "value":
  - instant sell (`EconomyService` l.34);
  - net worth (l.47), so the leaderboards too;
  - the listing min price and the protection threshold (`ListingService` l.53, 60, 234);
  - garage, listing and market rows (`ListingService` l.237, 384);
  - the chase "best car" pick (`ChaseService` l.756).
- **Not changed:**
  - spawn bids and `StealService` l.350 use catalog cars (no record);
  - Car Collection shows catalog values and stats.
- **Rule that keeps it a money sink:** every detailing or tuning purchase costs at least **2 ×** the value it adds.
  - Net worth goes down after each purchase.
  - Instant sell (50% of value) can never return more than was spent.
  - Selling to another player can: that's trading, not a loop with the game.

## §3 Detailing bay (open question 2)
- **For players:** drive your car onto the bay pad next to the garage, then use the prompt "Detailing" to open the panel.
  - **Paint:** the body colour, from a palette of 16 colours (`Config.Detailing.Paints`).
  - **Rims:** the rim colour, from the same palette.
- No wraps, decals or custom textures. Those need uploaded images (asset approval), so maybe Phase 12.
- **Cost:** `Detailing.Cost` = 8% of BaseValue per change (min $100). The value bonus is +3% of BaseValue per **first** paint and first rim change only, so +6% at most. Repainting again costs, but adds no value.
- **Saved as** `Customization = { Paint = index, Rims = index }`, which keeps it small and is validated against the palette.
- **Applied:**
  - VehicleService colours the body and rim parts on every spawn: owner's car, display spot, marketplace spot, delivered stolen car;
  - the car in the bay is recoloured at once.
- The rarity neon strip (`NeonColor`) stays the rarity colour, so rarity can still be read at a glance.

## §4 Tuning bay (open question 3)
- **For players:** same bay flow, using the prompt "Tuning". There are four stats; each one has stages 1–3, limited by the bay level.

| Stat | Per stage | At stage 3 | A-Chassis value it changes |
|---|---|---|---|
| Engine | 0–100 time −3.3% | −10% | `TuneTorqueScale` |
| Top speed | +3.3% | +10% | `TuneSpeedLimit` |
| Handling | +0.33 | +1 | steer + grip |
| Brakes | +0.33 | +1 | `TuneBrakeForce` |

- **Heat class:** +10% top speed keeps every car under the next rarity's stock car (Stock 110 → 121 < Street 135; Street 148 < Sport 160; Sport 176 < Super 185; Super 203 < Hyper 210). Acceleration works the same way.
- `Config.Tuning.MaxBoost` = 0.10 is the cap. A test asserts the rule for every catalog car, so a new car can't break it.
- **Cost per stage:** 10% / 15% / 25% of BaseValue. **Value bonus:** +2% of BaseValue per stage bought, so +24% at most against 200% of BaseValue spent.
- **Saved as** `Tuning = { Engine = 0..3, Speed = 0..3, Handling = 0..3, Brakes = 0..3 }`.
- **Applied:** `CarStats.TuneValues(car, tuning)`. The patched A-Chassis reads its tune attributes when it starts, so a tuned car in the bay is respawned in place (step B checks this).
- **Every server speed check must use the tuned top speed**, or a tuned car's honest driving gets refused:
  - `CarStats.TopSpeedStuds(car, tuning)` in the EarningsService `TrustedStep` (car earnings, daily drive/drift);
  - ContractService leg time (l.395);
  - ChaseService `MaxPlausibleSpeedFactor` (l.479).
- **SORA Collection** keeps showing stock stats; the Garage app row shows "Tuned 2/3/1/0".

## §5 Staff NPCs (open question 4)
- **Level 1, receptionist:**
  - stands at the office door of your plot, only while you're in the server;
  - when a visitor gets near, she says "Welcome to <Name>'s dealership!" (a BillboardGui bubble);
  - her prompt "Cars for sale" opens a list of your showroom listings.
- **Level 2, guide:** picking a car in that list makes the guide walk the visitor there (PathfindingService on the server, the plot is flat), with a short floor beam from guide to car. Then the guide walks back.
  - **Purpose:** it makes the showroom feel alive and brings visitors to the buy prompt. It does **not** change prices or sell anything by itself.
- **Made from code:** `Players:CreateHumanoidModelFromDescription` with a plain `HumanoidDescription`. No marketplace or toolbox assets (no `insert_asset`).
- **Performance:** at most 2 NPCs per plot (40 in a full server). They're created only while a player is within `Staff.ActiveRange` (150 studs) of the plot, otherwise parked (removed). Each guide has one path at a time with a cooldown.
- Owners don't get guided (they know where their cars are). NPCs can't be pushed into the road (anchored HumanoidRootPart while idle).

## §6 What visibly changes on the plot
All geometry is built once in `tools/BuildDealerships.luau` (like Phase 7's 4 display spots). `DealershipService` shows or hides parts per the owner's levels whenever a plot is claimed, freed or upgraded.

| Upgrade | Visible change |
|---|---|
| Garage size | A number above the bay: "Garage 7"; the garage gets a second lit header stripe per level. No new walls: the garage is storage, and cars inside aren't shown |
| Display slots | Spots 3 and 4: dark pads with "🔒 Display slot" until bought, then lit like spots 1–2 |
| Staff | The receptionist (and guide) appear |
| Detailing / Tuning bay | Two bay pads beside the garage (step A checks the free space in the plot). Before purchase: a greyed pad and a sign "🔒 Detailing bay — open in SORA". After purchase: lit pad, sign, the prompt |
| Level | A small "★ Level n" sign on the showroom = number of upgrade levels bought (`Dealership.Level` already exists in data) |

## §7 SORA and other connections

| Already built | Phase 9 connection |
|---|---|
| **Car earnings** | **No change** (recommended, open question 6): earnings stay by rarity. Otherwise upgrades pay for themselves and stop being a money sink |
| **Instant sell / Marketplace / showroom** | Use `CarValue`: tuned or detailed cars sell for more, and their listing minimum and protection threshold rise with them |
| **Net worth / leaderboards** | Use `CarValue`; buying upgrades lowers net worth (cash spent > value gained). Dealership levels are **not** in net worth |
| **Stolen cars** | Keep paint, tuning and value bonus (already copied by `AddRecord`; open question 7) |
| **Car Collection** | Unchanged (catalog cars, stock stats) |
| **SORA My Dealership** | New **Upgrades** tab: each upgrade's level, effect, next price and a **Buy** button (works from anywhere, open question 8); "Bays: drive a car in at your dealership" |
| **SORA Garage app** | Rows show the paint swatch, "Tuned n/n/n/n" and the value with the bonus |
| **SORA Profile** | New stat "Spent on upgrades" |
| **SORA Alerts** | "Upgrade bought: Garage 7" (kind `upgrade`) |
| **Daily challenges** | No new challenges in Phase 9 (could be added later: "tune a car", "detail a car") |
| **Contracts / chases** | Tuned cars are a bit quicker; the heat-class cap keeps them within their class |

## §8 Data and DataStore budget
- `Dealership.Upgrades` is about 80 B; `Customization` + `Tuning` + `ValueBonus` about 80 B per car. All in the existing profile, with no extra DataStore calls.
- **Migration on load:**
  - missing `Upgrades` keys get 0;
  - `GarageSize` / `DisplaySlots` are recomputed from the levels;
  - a player who already has more cars than the garage limit keeps them all, the same as today when a garage is full: it only blocks adding more.

## §9 Remotes (RemoteEvents, request → result like every remote so far)

| Remote | Dir | Payload | Server checks / rate |
|---|---|---|---|
| `BuyUpgrade` | C→S | key | string in the upgrade list; not max level; cash ≥ price; 1 s |
| `ApplyDetailing` | C→S | uuid, {Paint?, Rims?} | your car; it's your active car, parked (no driver, speed < 1) inside your bay zone; bay owned; integers in the palette; cash ≥ cost; not Hot, being stolen, in a chase, on a contract, listed, or in the stolen hold; 1 s |
| `ApplyTuning` | C→S | uuid, stat, stage | same car checks; the stat is in the list; stage = current + 1; stage ≤ bay level and ≤ 3; cash ≥ cost; 1 s |
| `RepairCar` | C→S | uuid | only if repair is kept (open question 5) |
| `UpgradeResult` | S→C | {ok, why, kind, level/car} | — |
| `PadState` | S→C | adds `upgrades` | existing |

- **Money and change together:** each handler checks everything, then calls `AddCash(-cost)` and writes the level or car field in the same run, with no yield between them. So a disconnect or error can't take the money without the change, or give the change without the money.
- **Types:** every C→S argument is type-checked first (string length, integer, table size).
- **SORA rule:** upgrade buying is refused during a chase or a Hot contract (`PadService.Allowed`).

## §10 Config (all [TUNE])
```lua
Upgrades = {
	Garage    = { Sizes = { 5, 7, 10, 15 }, Prices = { 5000, 15000, 40000 } },
	Display   = { Slots = { 2, 3, 4 },      Prices = { 8000, 25000 } },
	Staff     = { Prices = { 3000, 10000 }, ActiveRange = 150, GuideCooldown = 5 },
	Detailing = { Prices = { 6000 } },
	Tuning    = { Prices = { 10000, 30000, 75000 } },
	Cooldown = 1,
},
Detailing = { CostPercent = 0.08, MinCost = 100, ValuePercent = 0.03, Paints = { --[[16 Color3]] } },
Tuning = { MaxBoost = 0.10, Stages = 3, CostPercent = { 0.10, 0.15, 0.25 }, ValuePercent = 0.02 },
```

## §11 Files
- **New server:** `UpgradeService.luau`, with `BuyUpgrade`, the bays (detailing/tuning handlers, bay zone check) and the plot visuals per level.
- **New server:** `StaffService.luau`, for the NPCs, the path and the active range.
- **New client:** `Pad/Upgrades.luau` (the tab in My Dealership), `Controllers/BayController.luau` (bay panel: palette, stat stages, prices), and the staff "Cars for sale" list (reuses `Pad/Ui`).
- **Changed:**
  - Config, Remotes;
  - DataService (fields, migration);
  - EconomyService (`CarValue`), ListingService / ChaseService (value);
  - CarStats (`tuning` arg), VehicleService (paint, tuning on spawn);
  - EarningsService / ContractService / ChaseService (tuned top speed);
  - DealershipService (derived limits);
  - ProgressService (Profile "spent on upgrades");
  - Pad Garage/Dealership apps;
  - `tools/BuildDealerships.luau` (bay pads, locked spot pads, signs);
  - DevPanel (Studio: set upgrade levels, give cash, reset a car's tuning).
- **Tests:** `tools/TestUpgrades.luau` for the heat-class cap on every catalog car, cost ≥ 2 × value added, and level/price tables having matching lengths.

## §12 Exploits and risks
- **Double-buy by spamming:** rate limit + no yield + a level check (only `current + 1`).
- **Forced remote from afar for the bays:** a server check that the car is in your bay zone, parked and yours.
- **Value farming** (detail → sell): cost ≥ 2 × value added, so instant sell loses money. Repainting adds no value.
- **Tuning past the class:** a server cap + stage check, and the test over the catalog.
- **Speed checks refusing tuned cars:** all three use the tuned top speed (§4).
- **Staff NPC griefing:** anchored while idle, guides only on request with a cooldown, and nothing is spawned when nobody is near.
- **Stolen-car value:** a thief gets the upgraded value. This is deliberate (open question 7) and is why car locks (Phase 11) matter.

## §13 Tests (2–3 player playtests, real keys/clicks/taps; device simulator for phone and tablet; test data removed)
1. **Buy each upgrade** from SORA:
   - cash goes down by exactly the price;
   - the level goes up;
   - the visual changes on the plot for all players;
   - it persists after rejoin.
2. **Refusals:** no cash, max level, skipped level, a forced bad key, spam (rate), during a chase / Hot contract.
3. **Garage size:** an 8th car fits at level 2 and is refused once full. A player above the limit (migration) keeps their cars.
4. **Display slots:** list on spot 3 and 4 after the upgrade; a 4th listing is still refused by `MaxListings` = 3 (open question 10).
5. **Detailing:**
   - paint and rims on the bay car;
   - they show on respawn, on a display spot, at the marketplace, and on a stolen-and-delivered car;
   - the value bonus is only on the first change;
   - each refusal (not in bay, driven, Hot, listed, forced from afar, bad palette index).
6. **Tuning:**
   - each stat and stage, with the 0–100 time and top speed measured on the drag strip (like Phase 2);
   - the class cap holds;
   - after tuning, car earnings, contract legs and chases don't refuse honest driving.
7. **Value everywhere:** instant sell, listing minimum, protection badge, net worth, leaderboard and Garage row all show the new value.
8. **Staff:** greeting, list, guide walks to the chosen car and back; NPCs vanish when nobody is near; 20-plot performance (micro-profiler).
9. **Regression:** steal, chase, contract, earnings, listing/buying, SORA apps, daily challenges.
10. **Layout:** the bay panel and Upgrades tab on PC 1080p, phone and tablet.

## Build steps and approval points
0. **Ram-hit fix** (the PROGRESS.md known issue), with its own branch and playtest, merged first.
1. **Approval point 1:** this plan + answers.
2. **Step A:** data + migration, `CarValue`, `BuyUpgrade`, garage size + display slots, plot visuals, SORA Upgrades tab → **approval point 2**.
3. **Step B:** detailing and tuning bays (bay pads, panel, VehicleService paint/tuning, tuned speed checks, drag-strip measurements) → **approval point 3**.
4. **Step C:** staff NPCs → **approval point 4**.
5. **Final playtest** → merge and publish → **approval point 5**.

## Open questions (each has a recommendation)
1. **Upgrade list and levels:** the §1 table (garage 3 levels, display 2, staff 2, detailing 1, tuning 3). *Recommended as listed.*
2. **What detailing is:**
   - **Recommended:** paint + rim colour from a 16-colour palette, with a small value bonus on the first change only.
   - Alternatives: a free colour picker; wraps/decals (need uploaded images, later).
3. **What tuning is:**
   - **Recommended:** 4 stats (engine, top speed, handling, brakes) × 3 stages, +10% at most, which stays under the next rarity.
   - Alternative: one "performance package" per stage, simpler but less choice.
4. **Staff:**
   - **Recommended:** a receptionist (greets, list of cars for sale) + a guide (walks visitors to a picked car), cosmetic and helpful only.
   - Alternative: drop staff, as they're the most work for the least gameplay.
5. **Repair bay:** cars have no lasting damage; chase HP resets after every chase.
   - **Recommended: drop repair in Phase 9** (no `RepairCar`), because adding damage only to sell repairs would punish players who were stolen from.
   - Alternative: a lasting "Condition" (falls with chase hits, lowers value up to 20%; repair restores it for money).
6. **Do tuned or detailed cars earn more?** *Recommended: no*, earnings stay by rarity, so upgrades stay a money sink. Alternative: +5% earnings at full tuning.
7. **A stolen car keeps its paint, tuning and value bonus?** *Recommended: yes* (already how `AddRecord` works; the thief gets what they took). Alternative: tuning is reset on delivery.
8. **Buying upgrades from anywhere in SORA?** *Recommended: yes* for the dealership upgrades; the bays are used in person with the car.
9. **Prices:** the §1 and §10 placeholders. They're flat for building upgrades, which totals about $227k. Detailing and tuning are a % of the car's BaseValue: 8% per colour, 10/15/25% per tuning stage. *Recommended as placeholders until Phase 12.*
10. **Display slot 4 vs `MaxListings` = 3:** with 4 showroom spots, the per-player listing cap (3, marketplace + showroom) makes spot 4 unusable. *Recommended:* `MaxListings` = 2 + showroom slots (so 4 → 6 at max), or keep 3 and stop display at 3 slots.
11. **Bay location:** *recommended:* two pads beside the garage bay, if step A's space check fits; otherwise one shared "Service bay" pad with both prompts.
12. **Level sign "★ Level n":** keep it (cheap, shows progress to visitors) or skip. *Recommended: keep.*

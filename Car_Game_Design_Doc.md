# Car Game — Design Doc & Development Plan

> **Working title:** Car Game (name TBD)
> **Platform:** Roblox (built in Roblox Studio with Claude Code + Roblox Studio MCP)
> **Server size:** ~20 players, large city map
> **Status:** Design locked → development starting at Phase 0

---

## 0. How to use this document (for the developer + Claude Code)

1. **Build one phase at a time, in order.** Don't start a phase until the previous phase's "Done when" checklist passes in a Studio playtest.
2. **Keep a progress log.** Create `PROGRESS.md` in the project folder. After every work session, Claude Code appends:
   - date, phase, what was built, which scripts/instances were created or changed, known bugs, next step
   This is how development is "remembered" between sessions. Start every Claude Code session with: *"Read Car_Game_Design_Doc.md and PROGRESS.md, then continue from the next step."*
3. **All tunable numbers live in one `Config` ModuleScript** (see section 12). Never hard-code prices, timers or HP values in other scripts.
4. **Server decides everything important.** Money, ownership, hits, HP, steals and timers are server-side only. The client only sends requests and shows UI.
5. Rules marked **[TUNE]** are starting values. Change them after playtesting.

---

## 1. Game summary

Players run car dealerships in a big city. Cars spawn randomly around the map. Players race to claim them by **bidding** or **stealing**. Stolen cars trigger **high-speed chases**. Players build their **net worth** (cash + value of owned cars) by collecting, trading and selling cars, upgrading their dealership and winning races.

### Core loop
```
Car spawns → reach it → bid or steal → (if stolen) survive the chase → deliver to dealership
→ keep / list for sale / instant-sell → upgrade dealership & cars → race for prizes → repeat
```

---

## 2. Player start

- Every player starts with **$1,000** and a **basic dealership** (assigned plot).
- Player picks **1 of 3 beginner cars** on first join.
- **Beginner cars can never be stolen.**
- Player can drive any owned car around the city.

---

## 3. Car rarities

Five tiers (names are working names; may change):

| Tier | Name | Example value range [TUNE] | Min bid | Race heat class |
|---|---|---|---|---|
| 1 | **Stock** | $500 – $2,500 | car value | Heat 1 |
| 2 | **Street** | $2,500 – $10,000 | car value | Heat 2 |
| 3 | **Sport** | $10,000 – $35,000 | car value | Heat 3 |
| 4 | **Super** | $35,000 – $100,000 | car value | Heat 4 |
| 5 | **Hyper** | $100,000 – $300,000 | car value | Heat 5 |

> Changed 2026-12-07 (Phase 3): the per-rarity **bid caps were removed**, replaced by **min bid = car value** (the car's `BaseValue`). Each new bid must beat the top bid by `Spawn.MinBidStep` and can't exceed the bidder's cash; there is no maximum.

> Changed 2026-12-25: **rarity is hidden from players.** It stays in the code (spawn odds, unlock bar, heat classes), but no menu, sign, alert or guide names or colours it; players see the car's **value** instead. Price limits in guides and challenges come from `CarCatalog` at runtime. `tools/TestRarityText.luau` checks this. Spawned cars have no glow.

- **Rarity** = car tier. **Heat** = race class. They are separate systems, linked only by: *a car's rarity decides which heat class it can race in.*
- ⚠️ Use **fictional car brands/models**. No real brand names or logos (Roblox IP takedown risk).

---

## 4. Random car spawns (bid-or-steal)

1. A car spawns at a random spawn point in the city every **2–3 minutes** [TUNE]. Rarity is weighted (Stock common, Hyper rare).
2. All players get an alert (iPad + on-screen) showing a **radius zone**, not the exact spot. It shows only the car's name; the entrance animation is bigger for rarer cars.
3. The **first player to reach the car** starts a **15-second countdown**.
4. During the countdown, players **standing at the car** (small interaction range, not the general radius) can:
   - **Bid:** highest bid when the countdown ends buys the car legally. The **minimum bid is the car's value**; each new bid must beat the top bid by at least `Spawn.MinBidStep`, up to the bidder's cash (no maximum). Bidding and stealing need the player **on foot**. Bid money is removed from the game (money sink).
   - **Steal:** complete the **unlock bar minigame** (section 6). Success → thief drives off immediately, the car becomes **hot**, and a chase starts (section 8).
5. If nobody bids or steals → car despawns after **60s** [TUNE].
6. Tie on bid → earliest bid wins.

---

## 5. Stealing rules (player-owned cars)

### What can be stolen
- **Safe:** cars stored in a dealership, beginner cars, Robux/cash-locked cars, cars inside purchase protection, the owner's cutscene car during an active chase.
- **Stealable:** any other owned car that is **out in the city**, whether being driven or left/abandoned in the city.

### Stealing a car that's being driven
1. **Slow it down:** thief blocks/boxes/rams the target. The target must stay below **10 studs/s** [TUNE] for **2 seconds** with the thief within **15 studs** [TUNE].
2. **Jack window opens:** thief can start the **unlock bar**.
3. **Owner is alerted** the moment the unlock bar starts. The owner cancels the steal by speeding above the threshold or getting out of range.
4. **Owner's freeze** (if they have one, section 10) can freeze the thief here.
5. **Success:** owner is ejected, thief takes the car, **chase begins**.

### Stealing a car left in the city
- No slow-down needed. Thief walks up and does the unlock bar. Owner still gets the alert.

---

## 6. Unlock bar minigame

- Casino-heist style: a marker moves across a bar; player must stop it inside a **target zone**.
- Needs **3 successful hits** in a row [TUNE]; a miss resets progress.
- Target zone gets **smaller with rarity** (Hyper is hardest).
- The owner is notified when the bar starts.

---

## 7. After a steal — the 1-minute rule

- The thief **cannot enter their dealership for 1 minute** after the steal.
- After 1 minute, they must **drive the car into their dealership** to keep it.

---

## 8. Chase system

### Start
1. **Cutscene (~5 seconds)** for the owner: they pick which of their owned cars spawns next to them. (Thief gets a 5s head start, intentional.)
2. A **chase zone** appears: a circle of **~400 studs** [TUNE] following the stolen car.
3. Every player inside the zone gets **"Join chase?"**. Joining is allowed in the **first 30 seconds** only.
4. **Max 5 chasers + the owner.**

### Phase 1 — thief escaping
- **Only the stolen car has HP: 100.** Chasers have no HP.
- Each valid hit from a **registered chaser** = **−10 HP**.
- **Hit definition [TUNE]:** chaser's vehicle touches the stolen car with relative speed ≥ 20 studs/s; **1-second cooldown per chaser**. Checked on the server.
- Thief reaches their dealership (after the 2-min lock) with HP > 0 → **thief keeps the car**.
- HP reaches 0 → **the chaser with the most hits takes the car** (ties → whoever landed the last hit). If that's the owner, the owner gets it back and the chase ends.

### Phase 2 — new holder delivering
- Car resets to **50 HP**; the new holder must drive it to their dealership.
- **Only the original owner** can still chase. If the owner lands **5 hits** → owner gets the car back.
- New holder reaches their dealership → **they keep it**.
- Phase 2 has its **own 60-second timer** [TUNE], starting at the handover together with the new holder's 1-minute store lock: a holder who survives it can deliver right at the end.

### Rules
- The owner's **cutscene car can't be stolen** during the chase.
- **Fast travel is disabled** for everyone involved in a chase.
- A thief/holder who **leaves the game** mid-chase → car returns to the original owner.
- **Time limit:** phase 1 lasts at most **2 minutes** [TUNE] (from the owner's car pick); phase 2 at most **60 seconds** [TUNE]. Time runs out with no result → car returns to the owner (a stolen spawn car is removed).

---

## 9. Dealerships

### Basics
- Each player gets a dealership plot (20 plots for 20 players).
- The dealership has a **spawn point** (also the fast-travel destination).
- Cars stored in the dealership **can't be stolen**.
- Other players **can visit** but **can't steal** anything there.

### Selling
- **Instant sell:** any car for **50%** of its value, anytime.
- **Showroom:** owner toggles **"For Sale"** on any car and sets **their own price**.
- **Only real players** buy, and **only in person** (must be at the dealership; no remote buying).
- **10% sales tax** on every showroom sale (money sink).

### Purchase protection
- A car bought from a showroom is **protected from theft for 3 days**, only if:
  - the sale price is **≥ 50% of the car's value**, and
  - the seller has owned the car for **at least 1 day**.
- Every listing shows a badge: **🛡️ Protected on purchase** / **❌ Not protected**.

### Upgrades
| Upgrade | Effect |
|---|---|
| Display slots | List more cars for sale at once |
| Garage size | Store more cars |
| Staff (receptionist / guides) | Greet visitors and guide them to cars for sale |
| Tuning bay | Performance upgrades within the car's heat class |
| Repair bay | Repairs cars after chases |
| Dealership decor | Cosmetic design (good Robux cosmetic) |

### Painting cars (changed 2026-12-25)
No shop building or upgrade: everyone paints in their **own garage**. Park your car inside and pick **Store** or **Customize**. The panel has Body, Rims, Underglow and Headlights (Wraps later) with a live preview. A colour is bought once per category and then works on all your cars. Underglow is off until you apply one. Looks only: value and speed don't change.

---

## 10. Freeze button

- Earned by winning the **Heat 5 race event every Friday**.
- Winner gets **1 use per day for 7 days** (resets every 24h).
- Used **while a thief is doing the unlock bar on your car**: freezes **the thief** for **5 seconds** [TUNE], so the owner can drive off or fight back.

---

## 11. Racing

### Race tracks & heat classes
- Races run in **Heat 1–5**. A car can only enter the heat matching its rarity.
- **No entry fees.** Prize pools are **funded by the game**, scaled by heat.
- **Top 3** get prizes (e.g. 50% / 30% / 20% of the pool) [TUNE].
- **Daily prize cap per player** so top players can't farm low heats.
- **Robux/cash-locked cars can't enter Heat 4–5.**

### Raceboard (player challenges)
- Players post challenges showing **their car** and **how much money they're racing for**.
- Others accept; winner takes the wager. Fully opt-in.
- ⚠️ Wagers must use in-game cash that **cannot be bought with Robux** (Roblox gambling policy). Research before launch.

### Special event
- **Friday Heat 5 race** → winner gets the freeze button (section 10).

---

## 12. Locks & monetisation

### Car lock
- Makes a specific car **impossible to steal** for **7 days**, then it must be renewed.
- Price is **variable, based on the car's value**.
- Buyable with **Robux**, or with **in-game cash at ~30% of the car's value** [TUNE].
- Locked cars **can't enter Heat 4–5 races**.

### Fast travel (iPad)
- Teleports **only to dealership spawn points**.
- **Robux only** (gamepass option to be discussed later).
- Disabled during chases, in a hot car, or while your car is being unlocked.

### Other Robux items (later)
- Cosmetics: paints, wraps, dealership decor.
- Gamepasses: TBD.

---

## 13. iPad (phone menu UI)

Own visual style: dark theme with neon/chrome accents (don't copy other games' visuals).

| App | Function |
|---|---|
| **Market** | All cars for sale on the server: price (filter by price range), value, protection badge, which dealership |
| **Travel** | Fast travel to dealership spawn points (Robux) |
| **Alerts** | Car spawn zones, "your car is being stolen", chase invites |
| **Garage** | Owned cars, lock status, buy locks, spawn a car |
| **My Dealership** | Toggle for-sale, set prices, upgrades |
| **Raceboard** | Post/accept challenges, event times |
| **Leaderboard** | Net worth ranking |
| **Texts** | Message players to negotiate deals |
| **Updates / Quests** | News, daily goals |

---

## 14. Leaderboard

- Ranked by **net worth = cash + total value of owned cars**.

---

## 15. Config values (put all of these in `ReplicatedStorage/Shared/Config`)

```lua
-- Starting values, all [TUNE]
Config = {
  StartingCash = 1000,
  MaxPlayers = 20,

  Spawn = { IntervalMin = 120, IntervalMax = 180, Countdown = 15, DespawnAfter = 60,
            RadiusSize = 300, InteractRange = 12 },
  RarityWeights = { Stock = 50, Street = 28, Sport = 14, Super = 6, Hyper = 2 },
  -- BidCaps removed (Phase 3): min bid = car value, see section 3.

  Steal = { JackSpeedThreshold = 10, JackHoldTime = 2, JackRange = 15, UnlockHitsNeeded = 3,
            DealershipLockTime = 60 },

  Chase = { ZoneRadius = 400, JoinWindow = 30, MaxChasers = 5, StolenCarHP = 100,
            DamagePerHit = 10, HitMinRelSpeed = 20, HitCooldown = 1,
            Phase2HP = 50, OwnerHitsToRecover = 5, MaxDuration = 120, Phase2Duration = 60, CutsceneTime = 5 },

  Economy = { InstantSellPercent = 0.5, SalesTax = 0.10,
              ProtectionDays = 3, ProtectionMinPricePercent = 0.5, ProtectionMinOwnedHours = 24,
              CashLockPercent = 0.30, LockDays = 7 },

  Freeze = { Duration = 5, UsesPerDay = 1, DurationDays = 7 },
}
```

---

## 16. Technical architecture

### Folder structure
```
ServerScriptService/
  Services/            -- one ModuleScript per system
    DataService        -- load/save player data
    DealershipService  -- plot assignment, storage, showroom, upgrades
    VehicleService     -- spawning/despawning owned cars, ownership
    CarSpawnService    -- random spawns, countdown, bidding
    StealService       -- jack window, unlock bar validation
    ChaseService       -- zones, hits, HP, phases, outcomes
    EconomyService     -- money, sales, tax, protection, net worth
    RaceService        -- tracks, heats, prizes, raceboard
    MonetizationService-- Robux locks, fast travel, gamepasses
  Main.server.lua      -- starts all services
ReplicatedStorage/
  Shared/Config, Shared/CarCatalog (all car models, rarity, base value, stats)
  Remotes/             -- RemoteEvents / RemoteFunctions
  CarModels/
StarterPlayer/StarterPlayerScripts/
  Controllers/         -- client UI + input (iPad, unlock bar, drift, alerts)
StarterGui/            -- iPad UI, HUD, chase HUD, countdown, bid UI
```

### Key technical rules
- **Server-authoritative:** client sends requests via Remotes; the server validates distance, ownership, cash, timers and cooldowns.
- **Rate-limit all Remotes** (anti-spam).
- **Data saving:** use **ProfileStore** (or DataStoreService with session locking) so data can't duplicate when servers swap.
- **Vehicles:** start from **A-Chassis** (or a similar proven chassis) and add a **drift button** (reduce rear tyre friction while held). Don't write vehicle physics from scratch.
- **Network ownership:** the driver owns their car's physics (smooth driving), but **hits are validated on the server** using positions/velocities and cooldowns.
- **Unlock bar:** client shows the minigame, server records start time and validates results are plausible (time taken, number of attempts).

### Player data schema (draft)
```lua
{
  Cash = 1000,
  Cars = {  -- keyed by unique car ID
    ["uuid"] = { ModelId = "...", Rarity = "Sport", BaseValue = 20000,
                 IsBeginner = false, Customization = {...}, Tuning = {...},
                 LockedUntil = 0, ProtectedUntil = 0, AcquiredAt = 0,
                 ForSale = false, SalePrice = 0 },
  },
  Dealership = { Level = 1, DisplaySlots = 2, GarageSize = 5, Upgrades = {...} },
  Freeze = { ExpiresAt = 0, LastUsed = 0 },
  RaceStats = { DailyPrizeEarned = 0, LastReset = 0, Wins = 0 },
  HasPickedBeginner = false,
}
```

---

## 17. Development phases

> **MVP = Phases 0–6.** After Phase 6, playtest with 4–5 friends. If the steal → chase loop is fun, continue. If not, fix the loop before adding anything else.

### Phase 0 — Foundations
- Folder structure, `Config`, `CarCatalog` (start with ~6 placeholder cars across rarities), Remotes folder.
- DataService with saving/loading and the schema above.
- **Done when:** joining gives $1,000, data saves and loads after rejoining.

### Phase 1 — City greybox + driving
- Greybox city (roads, blocks, intersections, open areas); big enough for 20 players.
- A-Chassis cars from CarCatalog; drift button; basic speedometer HUD.
- **Done when:** a player can spawn a test car, drive around the city and drift.

### Phase 2 — Dealerships + beginner cars
- 20 dealership plots, auto-assigned on join, freed on leave.
- Beginner car pick (3 choices) on first join.
- Garage: store cars, spawn a car from the dealership, drive out.
- Cars inside a dealership are flagged safe.
- **Done when:** a new player picks a beginner car, it saves, they can spawn it from their dealership.

### Phase 3 — Random spawns + bid-or-steal
- CarSpawnService: timer, weighted rarity, radius alert, first-arrival 15s countdown.
- Bid UI with rarity caps; unlock bar minigame for stealing the spawned car.
- **Done when:** spawned cars can be won by bid or stolen with the unlock bar; the winner owns it in their data.

### Phase 4 — Stealing player cars
- Jack window (speed threshold, hold time, range); unlock bar on player cars; owner alert; cancel conditions; ejection.
- Safe-car rules (beginner, in dealership, locked, protected).
- **Done when:** one player can steal another's car out in the city, and every safe rule blocks stealing correctly.

### Phase 5 — Chase system
- Owner cutscene + car choice; chase zone + join prompt; HP bar UI; server hit detection; phase 1 & 2; 1-minute dealership lock; leave/timeout rules.
- **Done when:** a full chase works in a 3+ player test with every outcome (thief keeps, chaser takes, owner recovers, leave, timeout).

### Phase 6 — Core economy
- Instant sell (50%), net worth calculation, leaderboard.
- **Note (decided 2026-12-07, not built yet):** Heat 1 first place pays about **Street car value / 5.5 (≈ $1,100)**, so 5–6 wins buy a Street car.
- **Done when:** players can sell cars and see a net worth leaderboard. → **MVP PLAYTEST**

### Phase 7 — Showroom trading
- For-sale toggle, custom prices, in-person buying, 10% tax, purchase protection rules + badges.

### Phase 8 — iPad UI
- All apps from section 13 (Travel can be UI-only until Phase 11).

### Phase 9 — Dealership upgrades
- Display slots, garage size, staff guides (NPCs), detailing, tuning, repair bays.

### Phase 10 — Racing
- Race tracks, heat classes, game-funded prize pools, daily cap, raceboard challenges, Friday Heat 5 event + freeze reward.

### Phase 11 — Monetisation
- Car lock (Robux + cash), fast travel (Robux) with all restrictions, cosmetics. Gamepasses later.

### Phase 12 — Polish & launch prep
- Real city art, car models, sounds, VFX, mobile controls, anti-exploit review, performance testing with 20 players.

---

## 18. Research list (owner: game designer)

- [ ] Roblox policy on **wagers/auctions** with in-game currency (raceboard, bidding)
- [ ] Roblox **monetisation rules** for locks/fast travel; gamepass vs developer product
- [ ] **A-Chassis** (or alternative) setup and drift tuning
- [ ] **ProfileStore** vs DataStoreService for saving
- [ ] What the **Roblox Studio MCP** can and can't do (building models vs scripts)
- [ ] Free/licensed **car models** with fictional branding
- [ ] Final rarity names, game name, and gamepass list

---

## 19. Open decisions (to discuss later)

- Gamepass options (e.g. fast travel pass)
- Final rarity names (working: Stock / Street / Sport / Super / Hyper)
- Game name
- Exact upgrade prices and car values after playtesting

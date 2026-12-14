# Phase 9: Dealership growth, staff, customization shop and the SORA Guide

Status: **plan with the owner's decisions and answers (2026-12-13), approved (approval point 1).** It replaces the
earlier upgrade design (tuning and detailing bays, repair, the "★ Level" sign). Built on `phase9-draft`: step A (the
Guide app); step B in progress.

**Done when:**
1. From SORA, players can buy garage space, displays, floors, staff and a customization shop, and each purchase changes
   their dealership for everyone.
2. Displays show off garage cars. Any displayed car can be put up for sale.
3. Visitors can pick a car at reception, and a staff member walks them to it, riding the glass escalators.
4. In the shop, players paint their cars (body, rims, underglow, headlights) with colours they bought once.
5. SORA has a Guide app that explains every mechanic simply, with numbers read live from Config.
6. All of it is server-checked, works on PC, phone and tablet, and runs fine with 20 full dealerships.

> **Every money number is a placeholder** until Phase 12. Amounts live only in `Config` (marked `[TUNE]`). The Guide
> reads them from there, so the retune updates the guides too.

## Owner's decisions (2026-12-13)

| | Decision |
|---|---|
| A | Garage size 5 → 7 → 9 → 11 → 13 → 16, each step bought with cash |
| B | **Floors and displays.** Displays show off garage cars: "For sale" (Phase 7 rules: 50% minimum, 2.5% tax, protection badge) or just shown. 4 displays per floor, at most 4 floors (16 displays = the 16-car garage). You start with floor 1 and 2 free displays. Displays are bought one at a time; a full floor unlocks buying the next floor, then its displays one by one. Floors are built on your dealership only once bought, and glass escalators link them, like a mall. Any displayed car can be for sale; the marketplace building keeps its own limit of 3 listings per player |
| C | **Staff**, one purchase: a reception desk on the ground floor + 6 staff. A visitor picks a displayed car at reception; a free staff member walks them to it (escalators included). One staff member per customer, 6 at once; otherwise "Please wait" |
| D | **Customization shop**, bought once: a small building next to your dealership. Body paint, rim colour, underglow, headlight colour. Every car starts with one default look. 16 colours per category, all available from the start, each bought once and then usable on all your cars. Wraps "Coming soon". Customizing is done in person at the shop, with the car |
| E | Everything is bought from SORA (an **Upgrades** page in My Dealership), with no buttons on the ground |
| F | No gameplay advantage: cars don't earn more and aren't faster, and customization doesn't raise a car's value |
| G | A stolen car reaches the thief as the base version (default look). The original owner keeps their bought colours |
| H | Dropped: tuning (later, "Coming soon"), the repair bay, the "★ Level" sign |
| I | All prices are placeholders (§8) |
| J | New SORA app: **Guide** (§1), built first |

## What changes against what's built

| Built (Phases 2–8) | Phase 9 |
|---|---|
| `Dealership = { Level, DisplaySlots = 2, GarageSize = 5, Upgrades = {} }` | `Upgrades = { Garage, Displays, Floors, Staff, Shop }`; `GarageSize` and `DisplaySlots` become values worked out from them (§7) |
| 4 display spots on one floor (`DisplaySpot1..4`, BuildDealerships); `ListingService` uses the first `DisplaySlots` | Floor 1 keeps those 4 spots. Floors 2–4 and their spots are built **at runtime** when bought (§3) |
| Only *listed* cars stand on a spot (anchored display model, session only) | Any garage car can stand on a display. The For-sale toggle is the Phase 7 listing on that spot |
| `Market.MaxListings = 3` counts marketplace + showroom | It counts **only the marketplace building**. Showroom for-sale cars have no separate limit (only the displays) |
| Underglow = rarity colour; headlights white; no rim parts | Look per car (§5); rim parts added to the 7 car models (BuildCars, edit-mode run) |
| SORA home: 11 apps + 2 "Coming soon" | + **Guide** (14 tiles of the 4 × 4 grid) |

## Reused
- `DataService` (profile, `AddCash`, `AddRecord` / `TransferRecord`), `RateLimit.Allow`, `Remotes.Notify(text, kind)`,
  `PadService.Allowed` (no buying during a chase or Hot contract).
- `DealershipService`: plot claim, `GetPlotPart`, `GetGarageZone`, the garage-room check.
- `ListingService`: list / unlist / buy, min price, tax, protection, the Buy panel and the board; `freeSpot` learns
  about the new floors.
- `VehicleService` spawn and display models; the `Headlight` tag + `NeonColor` attribute that `LightingService` already
  uses for night lights.
- SORA: `PadController` (tiles, badges, `ctx`), `Pad/Ui.luau`, the My Dealership app, `ListDialog`, the Updates app's
  "New" badge pattern (`LastSeenUpdate` → `GuideSeen`).

---

## §1 Guide app (step A, built first)

**For players:** a new SORA tile, **📖 Guide**. Category tabs across the top, then a list of topic cards; tapping one
opens its page. One topic per page:
- a big icon or a small picture made from UI shapes (no uploaded images);
- 3–5 short numbered steps in very simple English (short sentences, no technical words);
- a simple diagram where it helps.

**Look:** the game's neon night city, like the rest of SORA: dark cards, cyan accent, rarity colours, big readable text.
It uses the same scaling as the other apps (PC 1080p, phone landscape, tablet).

**Tabs and topics** (21 pages):

| Tab | Topics |
|---|---|
| ⭐ Start | Controls · SORA apps · Daily challenges · Car Collection |
| 🚗 Cars | Spawned cars & bidding · Stealing · Your car being stolen · Delivering · Purchase protection |
| 🚨 Chases | Chases · Contracts |
| 💰 Money | Car earnings & collection drives · Selling & net worth · Car Market, showroom & For sale |
| 🏢 Dealership | Garage, floors, displays & staff · Customization shop |
| 🔜 Soon | Racing · Travel · Tuning · Wraps · Robux features |

- **Diagrams** (from UI frames):
  - **Unlock bar:** one bar per rarity, with the green zone drawn at `Steal.UnlockZone[rarity]` of the bar's width, so
    Hyper's zone is visibly tiny;
  - **Chase timeline:** 0:00 → `Chase.MaxDuration` (chasers stop) → `Steal.DeliverTime` / `DeliverTimeRare`;
  - **Phase 1 → phase 2:** an HP bar `Chase.StolenCarHP` → 0 → the top rammer gets the car with `Phase2HP`;
  - **List → buy → tax:** price → buyer pays → `Economy.SalesTax` → you get.
- **Numbers are never typed into the text.** Steps contain tokens such as `{Steal.DeliverTime:time}` or
  `{Economy.SalesTax:pct}`, filled in from `Config` / `CarCatalog` when the page opens. Formats: `money`, `time`
  (s → "2 min"), `pct`, `n`.
  - A self-check (Studio, at start) resolves every token on every page. A missing or non-number path is an error in
    the output, so a Config rename can't leave a broken guide.
- **Topics not yet in the game** (the two Phase 9 dealership pages while those features are being built, and the 🔜
  pages): a "Coming soon" page with a one-line teaser. Each Phase 9 step fills its page and bumps its version.
- **"New" badge:** each topic has a `Version`. New data `GuideSeen = { [topicId] = version }` (~25 entries).
  - A topic shows "New" while its version > the seen one; the tile shows the count.
  - Opening a page fires `SeenGuide(id)`. The server keeps it only for known ids and clamps it to that topic's
    version (like `SeenUpdates`).
- **One-time hint for new players:** "New here? Open SORA → Guide 📖", a small card near the SORA button for 12 s
  or until tapped.
  - It shows only while `GuideSeen` is empty and the beginner car has been picked.
  - It shows once per player ever: `GuideHint = true` is saved with the same remote (`SeenGuide("hint")`).
- **Files:** `src/shared/Guides.luau` (topics, tokens and the token resolver + self-check), `src/client/Pad/Guide.luau`
  (tabs, cards, page, diagrams), `src/client/Controllers/GuideHintController.luau`. Changed: PadController (tile),
  DataService (`GuideSeen`, `GuideHint`), PadService (`SeenGuide`, PadState), Remotes, client Settings (state).

## §2 Garage size (A)
- Levels 0–5 → 5, 7, 9, 11, 13, 16 cars (`Config.Upgrades.Garage.Sizes`).
- Bought one step at a time. `GarageSize` is worked out from the level, and the existing garage-room checks use it
  unchanged.
- **Visible:** a lit number above the garage bay ("Garage 9 / 16").

## §3 Floors, displays and escalators (B)

**Rules:**
- `Displays` = displays bought (2–16) and `Floors` = floors built (1–4).
- **Buy display:** allowed while `Displays < 4 × Floors`.
- **Buy floor:** allowed when `Displays == 4 × Floors` and `Floors < 4`.
- SORA shows only the one next step for each ("Buy display 3", or "Build floor 2").

**Displays:**
- In SORA My Dealership → **Showroom**, each bought display has a slot. Pick a garage car to show on it, or "Empty".
- Each shown car has a **For sale** toggle: it opens the Phase 7 List dialog (price ≥ 50%, 2.5% tax, protection
  badge) and lists it on that display. Unlisting returns it to "shown only".
- The layout (which car is on which display) is saved. "For sale" ends when you leave, as in Phase 7: a buyer can't
  reach your showroom while you're offline.
- **Shown cars** are anchored static copies:
  - body, wheels and lights only, without the A-Chassis scripts and constraints;
  - nobody can drive or steal them;
  - each has a small billboard with the name and rarity, plus the price when for sale.
- **A shown car is locked** (owner, answer 1), like a listed car: it can't be spawned, driven, sold instantly or taken on
  a contract. To drive it, take it off its display first (it goes back to the garage list). Only cars stored in the
  garage can be put on a display.
- **Shown cars can't be stolen** (answer 3): they are anchored copies with no Steal prompt.
- If a shown car is sold, stolen while out, or lost, its display goes empty.

**Floors (built at runtime, only when bought):**
- Floor 1 is the existing showroom (x −50..0, z −50..−10, 18 tall).
- Floors 2–4 stack on the same footprint, 14 studs each, so the roof is at most 60 studs up:
  - a floor slab with an opening for the escalators;
  - a glass front and side walls;
  - 4 display pads at the same x as floor 1;
  - neon edge trim in the dealership's colours.
- Built by `DealershipService` from code (`src/server/Dealership/Floors.luau`) on the plot's CFrame. This happens when
  the plot is claimed (for every bought floor) and when a floor is bought (rising in over 1 s). A freed plot drops
  them again.
- **No edit-mode run is needed for floors.** (Edit-mode runs follow CLAUDE.md: a backup `.rbxm` in
  `G:\roblox games\car-game-backups\` before each batch, scope-only changes, one line to the owner after.)

**Space check** (plot-local; the showroom interior is 48 × 39):
- The display row uses z −41..−23, so the back strip z −22..−11 (11 deep) is free on every floor.
- **Up escalators only, with stairs in the middle for going down** (answer 7): an up escalator (5 wide) and a staircase
  (5 wide) side by side = 10 wide. At a 30° slope the escalator needs 18 / tan 30° ≈ 31 studs of run for 18 studs of
  rise; the stairs use the same run. It fits at x −47..−16 in that strip.
- On the ground floor, x −15..−1 of the strip (14 × 11) stays free for the entrance and the reception desk (§4). On
  upper floors the same area is the landing.
- Step C confirms this on a real plot with screenshots. **Fallback:** a 35° slope (26 run), or the reception moves to
  the office's showroom wall.

**Glass escalators** (smooth and safe):
- **No moving parts.** Each escalator is an anchored sloped part. Its `AssemblyLinearVelocity` is set along the slope
  (`Config.Escalator.Speed`, 6 studs/s), so the physics engine carries anyone standing on it, like a conveyor.
  - Nothing is simulated or welded, so nothing can fling.
  - Walking on it simply adds speed, and jumping is fine.
- Glass side walls 4 studs high (players can't fall off) and a glass handrail with a neon strip.
- Flat landing plates at both ends with zero velocity, so you step off onto still ground.
- **Steps look:** a step `Texture` whose offset the client scrolls. Only escalators within 150 studs are animated, so
  it costs almost nothing.
- Cars can't reach upper floors. The ground-floor entrance has bollards the width of a person (step C checks a car
  can't drive into the showroom).
- **Test:** 50 rides up and down by a walking character, plus jumping, standing still and walking against it. Every
  ride must arrive without a fling (HRP speed < 40) or getting stuck.

## §4 Staff (C)
- **One purchase, "Hire staff":**
  - a reception desk on the ground floor (§3 space);
  - 6 staff members, made from code with `Players:CreateHumanoidModelFromDescription` and a plain
    `HumanoidDescription` (no toolbox assets).
- **For visitors:** walk to the desk and use the prompt **"Pick a car"**. A list of the cars on show opens (name,
  rarity, price if for sale). Pick one:
  - a free staff member says "Follow me!" and walks to the car, riding the escalator;
  - a floor beam points from them to the car;
  - they wait there up to 45 s or until you're close, then walk back to the desk;
  - one staff member per customer, at most 6 at once. If all are busy: "Please wait — all our staff are busy".
- The owner doesn't use the desk (they know their cars), and no one gets more than one escort at a time.
- **Server:** `StaffService.luau`. Staff walk a fixed list of waypoints per floor (desk → escalator foot → top →
  display), with `Humanoid:MoveTo` and no pathfinding, because the layout is fixed.
  - Idle staff stand anchored at the desk.
  - Staff are in a collision group that doesn't collide with players or cars, so they can't be pushed or used to push.
- **Performance:**
  - Staff exist only while some non-owner player is within `Staff.ActiveRange` (150) of the plot; otherwise they're
    removed. That's at most 6 humanoids per plot.
  - At most 6 move at once per plot, and walking ones aren't animated beyond the default walk.

## §5 Customization shop (D)
- **One purchase, "Build customization shop":** a small glass-front garage next to the showroom, at the back right of
  the plot (about x 5..50, z 0..40).
  - It's reached by the lane between the showroom and the garage (x 1..18). Step E confirms a car fits through it,
    with screenshots.
  - It's built at runtime like the floors, and only once bought.
- **For players:**
  - Drive your car in and park on the lit pad. The prompt **"Customize"** opens the panel: 4 tabs (Body, Rims,
    Underglow, Headlights) × 16 swatches + "Default".
  - Tap a swatch to preview it on your car (client only). If you don't own the colour yet, a **Buy $X** button shows;
    once you own it, **Apply**. Colours are bought and applied **only here**, never from SORA (answer 6).
  - A greyed **Wraps — Coming soon** tab.
- **Rules:**
  - A colour is bought once per category and works on all your cars.
  - Applying is free (only buying a colour costs).
  - The look is saved on the car: `Look = { Paint?, Rims?, Underglow?, Headlight? }` (palette indexes; nil = default).
  - Value, earnings and speed are unchanged (F).
- **Shown everywhere the car appears:**
  - VehicleService paints it on every spawn;
  - on display copies;
  - on marketplace spots.
  - Headlight colour also sets the SpotLight colour (LightingService keeps switching it on at night). Taillights stay
    red.
  - Rims: BuildCars adds a rim part to each wheel of the 7 models (an edit-mode run, with a backup first).
- **A car changing hands arrives with the default look:** stolen (G) **and** bought from a showroom or the marketplace
  (answer 4). `TransferRecord` clears `Look` on every change of owner. Colours stay with the player who bought them.
- **Custom underglow may replace the rarity glow** (answer 5). Spawned cars keep their rarity glow, and each car will
  later get its own body model, so rarity stays recognisable.
- `Config.Customize.Palette`: 16 named colours (the same palette for all 4 categories, all neon-friendly).
- **Data:** `Colours = { Paint = { [i] = true }, Rims = ..., Underglow = ..., Headlight = ... }`.

## §6 SORA Upgrades page (E)
- In My Dealership: a new **Upgrades** tab. One card per upgrade, each with:
  - what you have ("Garage 9 / 16", "Displays 6 / 8 · Floors 2 / 4", "Staff: hired", "Shop: not built");
  - the next step and its price;
  - a **Buy** button (greyed with the reason if not allowed: no cash, max, chase).
- A **Showroom** tab: the display slots (§3).
- **Tuning — Coming soon** card (H).
- No colour buying in SORA (answer 6): the shop card only buys the building and says "Colours: in your shop".
- Buying shows a toast and an Alerts entry (kind `upgrade`).

## §7 Data (all in the existing profile; no extra DataStore calls)

```lua
Dealership = { Level = 1, DisplaySlots = 2, GarageSize = 5,      -- last two: worked out from Upgrades on load
	Upgrades = { Garage = 0, Displays = 2, Floors = 1, Staff = false, Shop = false },
	Showroom = { [slot] = uuid },                                    -- shown cars; "For sale" stays session-only
},
Colours = { Paint = {}, Rims = {}, Underglow = {}, Headlight = {} }, -- [index] = true
GuideSeen = {}, GuideHint = false,
-- per car record: Look = { Paint?, Rims?, Underglow?, Headlight? }
```
- **Migration on load:**
  - missing keys get their defaults;
  - `GarageSize` / `DisplaySlots` are recomputed;
  - `Showroom` entries for cars you no longer own are dropped;
  - `Look` indexes outside the palette are dropped.
- **Size:** ~1 KB worst case.

## §8 Prices (placeholders, [TUNE], open question 8)

| Upgrade | Prices |
|---|---|
| Garage 7 / 9 / 11 / 13 / 16 | $5,000 / $12,000 / $25,000 / $45,000 / $80,000 (= $167k) |
| Floor 1 displays 3–4 | $2,000 / $4,000 |
| Floor 2 / its displays 5–8 | $20,000 / $6,000, $7,000, $8,000, $9,000 |
| Floor 3 / displays 9–12 | $45,000 / $12,000, $14,000, $16,000, $18,000 |
| Floor 4 / displays 13–16 | $90,000 / $22,000, $25,000, $28,000, $31,000 (floors + displays = $357k) |
| Hire staff | $30,000 |
| Customization shop | $15,000 |
| Each colour | $500 (64 colours = $32,000) |

- **Total:** about $600k for everything, about 3 Hypers. It's a long-term goal; the early steps cost about one Street car.

```lua
Upgrades = {
	Garage = { Sizes = { 5, 7, 9, 11, 13, 16 }, Prices = { 5000, 12000, 25000, 45000, 80000 } },
	DisplayPrices = { 0, 0, 2000, 4000, 6000, 7000, 8000, 9000, 12000, 14000, 16000, 18000, 22000, 25000, 28000, 31000 },
	FloorPrices = { 0, 20000, 45000, 90000 }, MaxFloors = 4, DisplaysPerFloor = 4,
	StaffPrice = 30000, ShopPrice = 15000, Cooldown = 1,
},
Customize = { ColourPrice = 500, Palette = { --[[16 { Name, Color3 }]] } },
Staff = { Count = 6, ActiveRange = 150, WaitAtCar = 45 },
Escalator = { Speed = 6, Slope = 30, AnimateRange = 150 },
```

## §9 Remotes (RemoteEvents, request → result, like every remote so far)

| Remote | Dir | Payload | Server checks / rate |
|---|---|---|---|
| `SeenGuide` | C→S | id | string in Guides or "hint"; clamp to version; 1 s |
| `BuyUpgrade` | C→S | key | key ∈ Garage/Display/Floor/Staff/Shop; the order rules (§3); cash ≥ price; `PadService.Allowed`; 1 s |
| `SetShowroom` | C→S | slot, uuid? | slot ≤ Displays; your car, not on another display, not listed, not the stolen hold; 1 s |
| `ListCar` / `UnlistCar` | C→S | existing (+ showroom slot) | Phase 7 checks; the slot must hold that car |
| `BuyColour` | C→S | uuid, category, index | as `ApplyLook` (in your shop with the car), plus 1–16; not owned; cash ≥ price; 1 s |
| `ApplyLook` | C→S | uuid, category, index? | your active car, parked (no driver, speed < 1) in your shop zone; colour owned or nil; not Hot / being stolen / chase / contract / listed; 0.5 s |
| `PickCar` | C→S | ownerUserId, slot | not the owner; within 15 studs of that desk; the slot has a car; staff free; one escort per visitor; 2 s |
| `UpgradeResult` | S→C | {ok, why, kind} | — |
| `PadState` | S→C | adds upgrades, showroom, colours, guideSeen | existing |

- **Money and change together:** each handler checks everything, then calls `AddCash(−price)` and writes the change
  in the same run, with no yield between them.
- **Types:** every C→S argument is type-checked first.

## §10 Performance budget (20 plots, all maxed)
- **Buildings:** about 40 parts per upper floor + 12 per escalator pair + 30 for the shop + 10 for the desk. 20 plots ×
  (3 floors + shop + desk) ≈ 4,000 anchored parts.
- **Display copies:** about 20 parts each (body, wheels, lights; no scripts or constraints). 20 × 16 = 320 cars ≈
  6,400 anchored parts.
- **Staff:** ≤ 6 humanoids per plot, only near visitors.
- **Clients:** StreamingEnabled is on (target 2048, min 512), so a client loads only nearby plots. Escalator
  textures animate only within 150 studs. Display copies use `ModelStreamingMode.Atomic`.
- **Test (step C):** a Studio script maxes all 20 plots. Measure server heartbeat, memory (`get_memory_breakdown`),
  and client FPS on the phone simulator at the busiest plot. Target: no drop below 55 FPS on PC, and memory within
  +150 MB.

## §11 Exploits and risks
- **Double-buy by spam:** rate limit + no yield + order rules (only the next step).
- **Buying during a chase or Hot contract:** `PadService.Allowed`.
- **Applying a look from afar:** the server checks the car is parked in your own shop zone.
- **Using a colour you didn't buy:** the server checks ownership on Apply.
- **Showroom recall** (hide a car from a thief by displaying it): only cars stored in the garage can be shown; the active
  car out in the city must be driven home and stored first. A shown car is locked (answer 1), so showing it can't be a
  free teleport either.
- **Escort griefing:** one escort per visitor, 2 s rate, staff don't collide, and the owner can't trigger escorts.
- **Escalator flinging:** no moving or simulated parts (§3), plus a 50-ride test.
- **Look on a change of owner:** cleared on theft and on purchase (G, answer 4).

## §12 Tests (2–3 player playtests, real keys/clicks/taps; device simulator for phone and tablet; test data removed)
1. **Guide:**
   - every tab and page on PC, phone and tablet;
   - every token shows a number, and changing a Config value changes the text;
   - the "New" badge clears per topic and survives a rejoin;
   - the hint shows once for a new player only.
2. **Upgrades:** each buy from SORA. Check:
   - exact cash;
   - order rules (a floor before display 5, no skipping);
   - refusals (no cash, max, spam, chase);
   - it persists after rejoin and is rebuilt on a different plot.
3. **Showroom:**
   - show, hide and swap cars;
   - For sale → a buyer buys in person (tax, protection);
   - a shown car is refused for spawn, instant sell and contracts until taken off its display;
   - 4+ showroom listings allowed while the marketplace still refuses a 4th.
4. **Floors and escalators:**
   - a floor appears for all players;
   - 50 rides with no fling or stuck;
   - cars can't enter;
   - phone camera on the escalator.
5. **Staff:**
   - pick → escort up 3 floors → back;
   - 7 visitors (the 7th waits);
   - staff removed when nobody is near.
6. **Customization:**
   - buy and apply each category;
   - the look shows on respawn, display, marketplace and at night (headlights);
   - forced Apply from afar is refused;
   - a stolen car arrives default, and the victim's colours are kept.
7. **Performance:** §10.
8. **Regression:** steal, chase, contract, earnings, listing/buying, SORA apps, daily challenges.

## Build steps and approval points
1. **Approval point 1:** this plan + answers.
2. **Step A — Guide app** (§1): built on `phase9-draft` → **approval point 2** (screenshots PC / phone / tablet).
3. **Step B — Upgrades data, SORA Upgrades + Showroom tabs, garage sizes, floor-1 displays 3–4, show-off displays,
   marketplace-only listing limit** → **approval point 3**.
4. **Step C — Floors 2–4 and glass escalators** (runtime builder, 50-ride test, 20-plot performance test) →
   **approval point 4**.
5. **Step D — Staff** (desk, 6 staff, escort) → **approval point 5**.
6. **Step E — Customization shop** (building, rim parts via BuildCars: an edit-mode run, I'll ask first; palette,
   looks, stolen reset) → **approval point 6**.
7. **Final playtest**, then the Guide's dealership pages are filled → merge and publish → **approval point 7**.

## Owner's answers to the open questions (2026-12-13)

| # | Question | Decision |
|---|---|---|
| 1 | Driving a shown car | **No.** A car on a display is locked like a listed car; take it off the display (back to the garage) to drive it |
| 2 | "For sale" after you leave | Ends when the owner leaves; the display layout is kept |
| 3 | Stealing shown cars | **No**, shown cars can't be stolen |
| 4 | A car bought from a showroom or the marketplace | Arrives with the **default look**, like a stolen car; colours stay with the player who bought them |
| 5 | Custom underglow vs rarity glow | **Allowed** (it may replace the rarity glow). Later each car gets its own body model, so rarity is recognisable from the car. Spawned cars keep their rarity glow |
| 6 | Buying colours | **Only in the customization shop** (try it on your car, then buy). SORA handles the dealership upgrades only (garage, displays, floors, staff, buying the shop) |
| 7 | Escalators | **Up escalators only** between floors, with **stairs** in the middle for going down |
| 8 | Guide pages for Phase 9 features | "Coming soon" until each part is built, then filled with a "New" badge |
| 9 | Prices | All stay placeholders; the owner decides every money value later |

**Edit-mode rule (CLAUDE.md, 2026-12-13):** edit-mode `execute_luau` no longer needs asking each time.
- Back up the place before each batch (`.rbxm` in `G:\roblox games\car-game-backups\`).
- Change only the step's scope, and report each batch in one line.
- Still ask before anything destructive.

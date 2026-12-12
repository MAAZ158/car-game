# Phase 8: SORA, the in-game pad (design doc §13, §17 Phase 8)

Status: **approved by the owner (approval point 1, 2026-12-13)** with the answers under "Owner answers" at the end. Building step A on `phase8-draft`.

**Done when:**
1. The pad opens and closes with **I** (PC), an on-screen button (phone/tablet, also clickable on PC) and **gamepad Y**, on foot and while driving.
2. Every app below works on PC, phone and tablet without overlapping other menus.
3. It closes and refuses during a chase or a Hot contract.

> **Every money number is a placeholder** until Phase 12. Amounts live only in `Config` / `CarCatalog`, marked `[TUNE]`.

## Decisions (owner, 2026-12-13)
1. **Open and close:** I on PC; a pad button on screen for phone/tablet; a gamepad button. I must not clash with any existing key.
2. **When it works:** on foot and while driving, **except** during a chase or a Hot contract. Then it closes or refuses with a short message.
3. **Market app:** every car for sale (marketplace + showrooms), with car, rarity, price, seller, protection badge and stored cash. Buying stays in person only. Each listing has "Show on map" (a waypoint + a mini-map marker).
4. **Garage app:** your cars, stored cash, protection time, "Set waypoint home".
   - "Spawn here 💎 Coming soon", greyed (the purchase is Phase 11).
   - It must later be blocked during a chase, while your car is being stolen, in a Hot car or on a Hot contract.
5. **My Dealership app:** see and manage your listings, and **list any car from anywhere** (no garage-terminal distance check).
   - All other Phase 7 checks stay: a car being driven, in a chase, on a contract, stolen from you, in the stolen hold or Hot can't be listed.
   - Listing your parked active car moves it onto its display spot.
6. **Leaderboard app:** this server's ranking, plus an all-servers top 10 by net worth (OrderedDataStore, within DataStore limits).
7. **Texts app:** private messages to **friends only** in the same server.
   - Server-side friend check.
   - Every message filtered for the receiver (TextChatService; see §5).
   - Rate limited; players with chat disabled are respected.
8. **Alerts app:** a history of your recent alerts (car spotted, your car being stolen, chase invites, chase/contract results, sales).
9. **Updates app:** the owner's patch notes in one easy-to-edit module, with a "New" badge after an update.
10. **Daily Challenges app:**
    - Every 24 h per player (counted from when their set was given, with a countdown), 3 challenges picked at random from **one pool of 22**. Any mix of difficulties is possible.
    - Saved in player data and tracked on the **server** only, from real game events.
    - Reward by difficulty (placeholders: easy ~$300, medium ~$1,000, hard ~$3,000), shown on the card.
    - **Easy:**
      - steal 2 cars;
      - complete 1 contract;
      - collect car earnings once;
      - drive 10,000 studs;
      - drift 30 s in total;
      - join a chase;
      - visit the Car Market.
    - **Medium:**
      - steal a Sport or better;
      - land 5 chase hits;
      - deliver 3 stolen cars;
      - complete 3 contracts;
      - collect $2,000 in car earnings;
      - sell or list a car;
      - win back your stolen car;
      - buy a car at the Car Market.
    - **Hard:**
      - steal a Super or Hyper;
      - finish a Hot contract without being wrecked;
      - escape a chase and deliver the car;
      - be the top rammer at HP 0;
      - wreck someone's Hot contract car;
      - earn $10,000 in one session;
      - steal 5 cars in one day.
    - **Anti-farming:** steals from the same player count once per challenge; driving and drift use the trusted-speed checks of car earnings.
11. **Car Collection app:** every CarCatalog car with rarity, stats and value. Cars you've ever owned are shown in full, the rest as silhouettes, with "x / N collected" (an "ever owned" list in data).
12. **Settings app**, saved per player:
    - music, sound effects and engine volume;
    - crash camera shake;
    - field of view;
    - mini map on/off and size;
    - key hints;
    - km/h or mph;
    - spawn alerts;
    - chase invites;
    - phone button size;
    - left-handed layout;
    - Low effects.
13. **Profile app:** your stats, tracked on the server:
    - cars stolen;
    - chases won/lost;
    - chase hits;
    - contracts done;
    - cars sold/bought;
    - biggest steal;
    - net worth;
    - time played.
14. **Camera app:** a photo mode (a free camera around your car, the HUD hidden, a few filters; players take the screenshot themselves).
15. **Coming soon:** Raceboard (Phase 10) and Travel (Phase 11) as greyed tiles. Radio (future Robux) and Bounties are **not** in Phase 8; they're future ideas.

## What the docs say, and what changes
- Design doc §13 apps: Market, Travel, Alerts, Garage, My Dealership, Raceboard, Leaderboard, Texts, Updates/Quests.
- Phase plan: `IPadController`, one module per app, `GetMarketListings` (RemoteFunction), `SendText` (filtered).

| | Docs | Phase 8 |
|---|---|---|
| New apps | — | Daily Challenges, Car Collection, Settings, Profile, Camera |
| Travel, Raceboard | Apps | "Coming soon" tiles (Phase 11 / Phase 10) |
| Garage app | Includes buying locks | No lock buying (Phase 11); "Spawn here 💎 Coming soon" shown greyed |
| Listing | Phase 7: only at your garage terminal | From anywhere via the pad |
| Leaderboard | — | Plus an all-servers top 10 |
| Remotes | RemoteFunction | RemoteEvents only: request/response pairs, like every remote so far; a RemoteFunction can hang the server on a client that never answers |

- **Not in Phase 8 (future ideas):** Radio (Robux), Bounties, fast travel and car-lock buying (Phase 11), races (Phase 10).

## Reused
- `RateLimit.Allow` and `Remotes.Notify` (gains an optional `kind` for the Alerts app).
- `ListingService` (list/unlist and the checks; a new `Snapshot()` for Market).
- `DealershipService.OpenGarage`'s row builder (split out so the pad gets the same rows), `GetPlotPart` / `GetGarageZone` for home.
- `EconomyService.SellCheck` (the refusal texts) and `GetNetWorth`.
- The EarningsService 5 Hz trusted-step check: speed ≤ top speed × SpeedFactor, upright, ground ray. Factored into `EarningsService.TrustedStep` for the driving/drift challenges.
- `DriftLogic.SlipAngle`.
- The `InChase` player attribute, `VehicleService.IsProtected` / `GetActiveCar` / `Despawn`.
- `MapController` (adds a waypoint).
- `SpawnAlertController.menuOpen` (becomes the shared menu module).
- DataService/ProfileStore (new fields only).
- The card style of ContractController / BeginnerPick.

## §A Opening, look and scaling
- **Name in the game:** **SORA** (answer 1): title, button label, home screen and every player-visible text. Never "iPad" anywhere a player can see. Code uses `PadController`, `src/client/Pad/<App>.luau`.
- **Keys:**
  - **I** on PC. Roblox's default camera uses I/O to zoom. Bind with `ContextActionService:BindActionAtPriority` above the camera and Sink, so I opens the pad and doesn't zoom (wheel and O still zoom).
  - **Gamepad ButtonY**, which is free: Y was tapped while driving in the Phase 7 test and did nothing. Taken already: B drift, X prompts, A jump, R2/L2/stick driving.
  - CAS doesn't fire while a TextBox is focused, so typing "i" in Texts is safe (tested).
  - No clash with our keys: R, F, J, G, M, E, F4, Shift, Space.
- **On-screen button "📱":** PC (clickable) and touch. It sits on the right edge, mid-height, clear of A-Chassis's Jump (top right), the drive buttons (bottom corners), the mini map, cash and drift button (top/left). The left-handed setting mirrors it. Size × the ButtonSize setting.
- **Look:** dark theme, neon accents.
  - **Home:** a 4×4 icon grid; "New" / unread badges; a top bar (clock, cash, close ✕).
  - **Apps:** a back arrow and a title; scrolling lists.
- **Size:**
  - One frame with `UIAspectRatioConstraint` 4:3 and `UISizeConstraint`; `TextScaled` + max text size, like the other menus.
  - PC: 70% height (max 900×675 px), centred.
  - Tablet: 75%.
  - Phone: 92% height on foot. While driving on touch, 50% width centred (`Pad.DriveWidth`; 62% still covered the steer and brake buttons on an iPhone 13), so the drive buttons at both edges stay usable.
  - Gamepad: `GuiService.SelectedObject` set on open; Y / B close.
- **Menus never overlap:**
  - New client module `src/client/Menus.luau`: `Menus.Open(name, closeFn)` closes the menu already open; `Menus.Close(name)`; `Menus.Current()`.
  - Garage, Contracts, Listing panel, big map, Pad and photo mode all use it.
  - `SpawnAlertController.menuOpen()` becomes `Menus.Current() ~= nil`.
- **DisplayOrder:** the pad is 7, like the other menus. Unlock bar 8, steal alert 9, cutscene 20 and dev 30 stay above it, so a steal alert still shows over the pad.
- **HUDs:**
  - On phone the pad covers the mini map and cash; on PC it's centred and they stay visible.
  - The chase HUD can't coexist (the pad closes in a chase).
  - The bid panel (bottom right) closes the pad when a bid opens on touch.

## §B When it's allowed (decision 2)
- **Closes and refuses** while `player.InChase` is set (chase), or the new player attribute `HotContract` is set (ContractService sets and clears it).
  - Messages: "Pad closed — you're in a chase" / "No pad during a Hot contract".
  - The client closes the pad on the attribute change.
- **Server:** every pad remote checks `PadService.Allowed(player)` (the same two attributes) and is refused otherwise. So a modded client gains nothing, and each app's actions are also checked on their own.

## §1 Market app (decision 3)
- `GetMarketListings` → `MarketListings`, from `ListingService.Snapshot()`. Each row: id, carId, rarity, price, seller display name, where (Marketplace spot n / "Name's showroom"), spot position, protection text, storedCash, yours.
- Sort and filter by rarity and price; refresh on open and every 5 s while open.
- **No Buy button** (in person only). "📍 Show on map" sets a waypoint (§W).
- `BuyListedCar` keeps its server distance check, so a forced buy from the pad is refused (tested).

## §W Waypoint (client)
- `MapController.SetWaypoint(pos, label)`: a marker on the mini and big map, plus a world BillboardGui (AlwaysOnTop) with the distance.
- Cleared within 25 studs, by ✕, or when a new one is set. One at a time.
- Market and "Set waypoint home" use it.

## §2 Garage app (decision 4)
- `GetPadGarage` → `PadGarage`: the same rows as the terminal (shared builder), plus `home` (garage zone position).
- Shows cars, rarity, value, stored cash and collect distance, protection time ("🛡️ 2d 23h"), listed state, and stolen/hold texts.
- **Read-only:** Spawn and instant Sell stay at the terminal.
- "🏠 Set waypoint home".
- **"Spawn here 💎 Coming soon"**, greyed, no remote (Phase 11). Note for Phase 11: refuse during a chase, while your car is being stolen (`BeingStolen`), in a Hot car, or on a Hot contract (same list as fast travel, §12).

## §3 My Dealership app (decision 5)
- Your listings: Unlist (existing `UnlistCar`), "Show on map". A **List…** dialog like the garage one (where, price, tax, badge).
- **Server change in ListingService:**
  - Remove the `atGarage` terminal check for listing (it's pointless once the pad lists from anywhere).
  - Every other Phase 7 check stays:
    - beginner;
    - stolen from you;
    - stolen hold;
    - listed already;
    - price ≥ 50%;
    - max 3;
    - free spot / DisplaySlots;
    - rate limit.
- **The active car:**
  - Refused if driven ("Get out first"), in a chase, `IsProtected` (Hot / being stolen), or on a contract.
  - If parked with no driver, `Despawn` → display spot.
  - `EconomyService.sellInfo`'s "Out in the city" refusal applies to instant sell only. A new `forListing` flag drops it, with the 100-stud rule (answer 2).
- Unlisting still puts the car in your garage (stored).

## §4 Leaderboard app (decision 6)
- **This server:** every player's NetWorth (leaderstats), sorted; you highlighted.
- **All servers top 10:**
  - OrderedDataStore `NetWorth_v1` (Studio: `NetWorth_Studio`), key = UserId, value = floor(net worth).
  - **Writes:** a player's value at most every `Leaderboard.WriteEvery` (300 s) and only if it changed, plus on leave.
  - **Reads:** `GetSortedAsync(false, 10)` once per `Leaderboard.ReadEvery` (300 s) per server, cached; names via `UserService:GetUserInfosByUserIdsAsync` (cached).
  - Every call is pcall-ed. On failure the app keeps the last list and shows "Updated n min ago" / "Unavailable right now".
- `GetLeaderboard` → `Leaderboard` (rate 2 s).

## §5 Texts app (decision 7)
- Contacts: your friends in this server only. The server's check is `player:IsFriendsWith(id)`, cached per pair for the session, with pcall.
- **Built differently (step B):** `GetChatForUserAsync` is deprecated and returns "". Texts go through TextChatService
  instead: a private TextChannel per pair of friends who may chat (`CanUsersDirectChatAsync`). Roblox filters each
  message for its receiver. The channel's server `ShouldDeliverCallback` checks Allowed, ≤ 150 characters, the 2 s
  rate and friendship, and sends refusals as `TextResult`. `SendText` and `TextReceived` were dropped. The original
  design follows for reference.
- `SendText(toUserId, text)` (rate 2 s; ≤ 150 chars; trimmed; no empty text):
  - the target is in the server, a friend, and `PadService.Allowed`;
  - `TextService:CanUsersDirectChatAsync(from, {to})` must include the target. It respects chat-disabled and privacy settings; if it's not included, refuse "<Name> can't receive texts";
  - `TextService:FilterStringAsync(text, from, Enum.TextFilterContext.PrivateChat)`, then `GetChatForUserAsync(to)` for the receiver;
  - if the filter errors, nothing is sent ("Couldn't send");
  - the sender's echo is the filtered result;
  - `TextReceived` S→C {from, name, text}.
- The receiver's client drops texts from players they blocked (`StarterGui:GetCore("GetBlockedUserIds")`).
- History lives in client memory for the session only. Nothing is saved, so no chat logs are kept.
- An unread badge, and an Alerts entry "Text from Name".

## §6 Alerts app (decision 8)
- A client history of the last `Alerts.Keep` (50) entries this session, with time and icon:
  - car spotted (`CarSpawned`);
  - your car is being stolen (`StealAlert`);
  - chase invites;
  - chase results (`ChaseEnded`);
  - contract results;
  - sales;
  - challenge done;
  - texts.
- The server marks such `Notify` calls with a kind (`Notify(text, kind)`). Plain toasts like "Bid at least $X" stay out.
- Spawn alerts / chase invites switched off in Settings are still logged here.

## §7 Updates app (decision 9)
- `src/shared/PatchNotes.luau`, a list the owner edits, newest first: `{ Id = 3, Date = "2026-12-20", Title = "...", Lines = { "..." } }`.
- New data `LastSeenUpdate`. The "New" badge shows while `notes[1].Id > LastSeenUpdate`.
- Opening the app fires `SeenUpdates(id)` (rate 2 s; the server clamps to the newest id).

## §8 Daily Challenges app (decision 10)
- **Pool:** `src/shared/Challenges.luau`, 22 defs `{ Id, Text, Difficulty, Event, Goal, Filter? }`:
  - Easy 7, Medium 8, Hard 7, exactly the owner's list.
  - Rewards in `Config.Daily.Reward = { Easy = 300, Medium = 1000, Hard = 3000 }` [TUNE].
- **Data:** `Daily = { GivenAt = 0, Set = { { Id, Progress, Done } }, Seen = { [slot] = { [key] = true } } }`.
- **New set** (server, on load and at 1 Hz):
  - when `os.time() ≥ GivenAt + 86400`, pick 3 different challenges uniformly from 22 (any mix), set `GivenAt = now`, and drop the old set.
  - Offline time counts: a player back after 3 days gets a new set at once, counted from then.
  - Countdown = GivenAt + 86400 − now.
- **Done:** auto-paid via `AddCash` with a toast and an Alerts entry (answer 3: "Challenge complete! +$X"). Done can't repeat; the reward is paid exactly once.
- **Tracking, on the server only:** a new `ProgressService.Event(player, name, info)`, called from existing services at the real moment:

| Event | Called from | Challenges |
|---|---|---|
| `steal` {rarity, victim} | StealService (car becomes yours/Hot) | steal 2; Sport+; Super/Hyper; steal 5 |
| `deliver` {escaped} | StealService delivery (`StolenDeliveredAt`) | deliver 3; escape + deliver (chase `thief keeps` marks the model `EscapedBy`) |
| `contract` {hot} | ContractService complete | 1 contract; 3 contracts; Hot without being wrecked |
| `contractWreck` | ContractService Hot HP 0 (each player who hit it) | wreck someone's Hot contract car |
| `collect` {amount} | EarningsService payout | collect once; collect $2,000 |
| `chaseJoin` / `chaseHit` | ChaseService join / counted hit | join a chase; land 5 hits |
| `topRammer` | ChaseService award at HP 0 | top rammer at HP 0 |
| `recover` | ChaseService owner recovers / Take back | win back your car |
| `sell` / `list` / `buy` | EconomyService instant sell, ListingService list and sale | sell or list; buy at the Car Market |
| `income` {amount} | earnings, contract pay, chase rewards (answer 4) | $10,000 in a session (in-memory session total) |
| `drive` {studs} / `drift` {s} | ProgressService 5 Hz sampler | 10,000 studs; drift 30 s |
| `visitMarket` | ProgressService 1 Hz: character inside `workspace.Marketplace`'s box | visit the Car Market |

- **Anti-farming:**
  - Steal challenges count each victim once per challenge (`Seen[slot][userId]`). A spawn car's key is its spawn id.
  - Drive and drift use `EarningsService.TrustedStep` on any car you drive (own or Hot). Drift = slip angle within `Drift.MinSlipAngle..MaxSlipAngle` at ≥ `Drift.MinSpeed`, from the server's view of the car.
  - "Sell or list" counts a listing only once it has stayed listed 5 min or sold (answer 5).
  - Rewards only from these server events. No client remote touches progress.
- **App:** 3 cards (text, difficulty colour + label, progress bar n/goal, reward), the countdown, done ✓.

## §9 Car Collection app (decision 11)
- New data `EverOwned = { [ModelId] = firstTime }`.
  - Set in `AddCar` / `AddRecord` / `TransferRecord`.
  - Back-filled on load from `Cars`, so existing players get their current cars.
- Grid of every CarCatalog car with rarity, stats (top speed, 0–100, handling, braking, weight, drift) and value.
- Never owned: black silhouette (a ViewportFrame of `ReplicatedStorage.CarModels[Id]` with black lighting) and "???" stats.
- "x / N collected". Sent in `PadState`.

## §10 Settings app (decision 12)
- New data `Settings` (defaults in `Config.Settings` [TUNE]). `SaveSettings(tbl)` (rate 2 s): the server keeps only known keys, clamps numbers to their range and checks enums; saved with the profile (no extra DataStore calls).

| Setting | Values | Applied by |
|---|---|---|
| Music / Effects / Engine volume | 0–1 | client SoundGroups "Music", "Effects", "Engine" in SoundService. Car sounds → Engine, crash/alarm/UI → Effects. No music yet: Music is ready for later |
| Crash camera shake | on/off | CrashController |
| Field of view | 60–90 | Camera.FieldOfView (photo mode restores it) |
| Mini map | on/off; Small/Normal/Large | MapController |
| Key hints | on/off | FlipController "[R]", drift hint, pad button "[I]" |
| Speed unit | km/h / mph | DriftController speed label |
| Spawn alerts / Chase invites | on/off | SpawnAlertController / ChaseController (still logged in Alerts; J still joins) |
| Phone button size | 0.8–1.4 | our touch buttons (pad, drift, flip) |
| Left-handed | on/off | mirrors our buttons and A-Chassis MobileUI (X → 1 − X) |
| Low effects | on/off | crash sparks, drift-boost particles off |

## §11 Profile app (decision 13)
- New data `Stats = { Stolen, ChasesWon, ChasesLost, ChaseHits, Contracts, Sold, Bought, BiggestSteal, BiggestStealCar, TimePlayed }`, updated by the same `ProgressService.Event` calls. Net worth is live.
- `TimePlayed` is added from session time at every profile save and on leave.
- **Won/lost:**
  - thief: escaped = won; caught or timed out = lost;
  - owner: recovered = won; the thief kept it = lost;
  - chaser who takes the car = won.

  (answer 8: OK)

## §12 Camera app (decision 14)
- Client only. Allowed on foot or in a car below 5 studs/s.
- Scriptable orbit camera around your car (or character). Drag / right-drag / touch-drag to orbit; wheel / pinch to zoom; at most `Photo.MaxDistance` (40) studs from the target, so you can't scout spawns.
- Hides every ScreenGui and the CoreGui while on; tap or Esc shows the controls again.
- Filters: none, warm, cool, black & white, vivid (local `ColorCorrectionEffect`).
- "Take your screenshot with your device's screenshot key."
- Exit restores the camera, FOV, GUIs and lighting. A chase or Hot contract starting exits it.

## §13 Coming soon
Raceboard (Phase 10) and Travel (Phase 11) show as greyed tiles.

## §14 Data and DataStore budget
- **New fields** (all in the existing profile): `Settings` (~300 B), `Stats` (~200 B), `Daily` (~300 B; the Seen lists are capped at the goal size), `EverOwned` (~30 B per car), `LastSeenUpdate`.
  - About 1–2 KB in total, far under ProfileStore's 4 MB.
  - **No extra profile requests:** ProfileStore autosaves and saves on leave, as now.
- **New store:** the OrderedDataStore.
  - Writes ≤ 1 per player per 5 min + on leave. At 20 players that's ≤ 4/min + leaves, against the server's write budget of 60 + 10 × players per min (260); the per-key limit is 1 per 6 s.
  - Reads: 1 `GetSortedAsync` per 5 min per server, against 5 + 2 × players per min.
  - All of it logged in Studio as a budget check (`DataStoreService:GetRequestBudgetForRequestType`).
- **Texts and alerts:** nothing saved.

## §15 Remotes (RemoteEvents)

| Remote | Dir | Payload | Server checks / rate |
|---|---|---|---|
| `GetMarketListings` | C→S | — | Allowed; 1 s |
| `MarketListings` | S→C | rows | — |
| `GetPadGarage` | C→S | — | Allowed; 1 s |
| `PadGarage` | S→C | rows, home | — |
| `ListCar` / `UnlistCar` | C→S | existing | Phase 7 checks minus the terminal range; plus Allowed |
| `GetLeaderboard` | C→S | — | Allowed; 2 s |
| `Leaderboard` | S→C | {server, global, updatedAt} | — |
| `SendText` | C→S | toUserId, text | Allowed; 2 s; ≤150 chars; in server; friend; CanUsersDirectChat; filter |
| `TextReceived` | S→C | {from, name, text} | — |
| `TextResult` | S→C | {ok, why, to, text} | — |
| `SaveSettings` | C→S | table | Allowed not needed (harmless); 2 s; schema clamp |
| `SeenUpdates` | C→S | id | 2 s; clamp |
| `PadState` | S→C | {daily, stats, everOwned, settings, lastSeenUpdate} | pushed on load and on change, at most 2 Hz |
| `Notify` | S→C | text, kind? | changed |

- Every C→S validates its types (number/string/table sizes) before anything else.

## §16 Config (all [TUNE])
```lua
Pad = { Key = "I", GamepadKey = "ButtonY", MarketRefresh = 5, DriveWidth = 0.62 },
Leaderboard = { Top = 10, WriteEvery = 300, ReadEvery = 300 },
Texts = { MaxLength = 150, Cooldown = 2 },
Alerts = { Keep = 50 },
Daily = { Length = 86400, Count = 3, Reward = { Easy = 300, Medium = 1000, Hard = 3000 }, ListMinTime = 300 },
Photo = { MaxDistance = 40, MaxSpeed = 5 },
Settings = { defaults + ranges },
```

## §17 Files
- **New server:** `PadService.luau` (Allowed, Market/Garage requests), `LeaderboardService.luau`, `TextService` (named `TextsService.luau`), `ProgressService.luau` (stats, daily, collection, drive/drift sampler, visit market, settings, PadState).
- **New client:** `PadController.luau`, `src/client/Pad/{Home,Market,Garage,Dealership,Leaderboard,Texts,Alerts,Updates,Daily,Collection,Settings,Profile,Camera}.luau`, `src/client/Menus.luau`.
- **New shared:** `Challenges.luau`, `PatchNotes.luau`.
- **Changed:** Config, Remotes, DataService (fields, EverOwned), ListingService (Snapshot, no terminal check, list event), EconomyService (forListing), DealershipService (row builder), EarningsService (TrustedStep, collect event), StealService/ChaseService/ContractService (events, `HotContract` attribute), MapController (waypoint, size), Garage/Contract/Listing/SpawnAlert/Chase/Crash/Drift/Flip controllers (Menus + settings), DevPanel (Studio: give daily set, complete slot, age set 24 h, reset stats).

## §18 Exploits and risks
- Pad remotes in a chase (Allowed).
- Forced buy from afar (distance check).
- **Listing as a recall:** a car out in the city lists only with no other player within 100 studs and no break-in, steal alert or chase on it (answer 2).
- **Text abuse:**
  - friends only, filter, privacy, rate, length, blocked;
  - messages from the filter only;
  - no storage.
- **Challenge farming:** server events only, victim dedupe, trusted steps, list time, one reward per slot.
- **Settings spoof:** clamped, cosmetic.
- **ODS:** the server writes its own value; pcall; budget.
- Photo mode scouting is capped at 40 studs.
- Leaderboard names are cached.

## §19 Tests (2–3 player playtests, real keys/clicks/taps; device simulator for phone and tablet; test data removed)
1. **Open/close:**
   - I / button / gamepad Y / ✕ / B;
   - I doesn't zoom the camera;
   - I in the Texts box types "i";
   - on foot and driving.
2. **Chase / Hot:** the pad closes on a chase start and on taking a Hot contract; forced pad remotes are refused.
3. **Layout and overlap:**
   - screenshots PC 1080p, phone (iPhone landscape), tablet (iPad), and phone while driving (drive buttons usable);
   - Menus: opening the garage, contracts, big map or the Buy panel closes the pad, and the reverse.
4. **Market:**
   - the list matches the listings in both places;
   - Show on map → marker and distance, cleared on arrival;
   - a forced buy from afar is refused.
5. **Garage app:** rows match the terminal; waypoint home; Spawn here greyed.
6. **Dealership app:**
   - list a stored car from across the city;
   - list the parked active car → on the spot;
   - each refusal: driven, chase, contract, stolen from you, stolen hold, Hot, beginner, 4th listing, under 50%, spots full;
   - unlist.
7. **Leaderboard:** this-server order; ODS write and read in the Studio store; failure path (pcall) shows the cache; budget logged.
8. **Texts:**
   - Studio-only bypass of the friend check for test players (userId ≤ 0, `RunService:IsStudio()`);
   - filter applied, rate limit, 151 chars refused, non-friend refused (live);
   - the real friend and privacy check runs in the owner's live test with a friend (approval point 5).
9. **Alerts:** each kind logged; plain toasts not.
10. **Updates:** the New badge clears and comes back after adding a note.
11. **Daily:**
    - a set is given;
    - every one of the 22 done by real play, or a real event with set-up help in an eval;
    - dedupe;
    - reward paid once;
    - the countdown;
    - a new set after aging `GivenAt` by 24 h;
    - persists after rejoin.
12. **Collection:** back-fill; a new car is revealed; silhouettes.
13. **Settings:** each applies live and after rejoin; a forced bad value is clamped.
14. **Profile:** the counters after the tests above.
15. **Camera:** orbit limit, HUD hidden and restored, filters, exit on a chase.
16. **Regression:** garage, sell, list/buy in person, steal, chase, contract, earnings, drift, map.

## Build steps and approval points
1. **Approval point 1:** this plan + answers.
2. **Step A:** Menus, pad shell (keys, button, scaling, Allowed/close), Market + waypoint, Garage, My Dealership (list from anywhere) → **approval point 2** (screenshots PC/phone/tablet, security tests 1–6).
3. **Step B:** Settings, Alerts (Notify kinds), Updates, Leaderboard (ODS), Texts → **approval point 3**.
4. **Step C:** ProgressService (stats, Profile, Collection, Daily Challenges), Camera, Coming-soon tiles → **approval point 4**.
5. **Final playtest** (incl. live texts with a friend) → merge and publish → **approval point 5**.

## Owner answers (approval point 1, 2026-12-13)
1. **Name:** the pad is called **"SORA"** in the game (title, button label, home screen, all texts). Never "iPad" anywhere a player can see.
2. **Listing a car parked out in the city from SORA:** allowed only if no other player is within 100 studs and no break-in, steal alert or chase involves the car; otherwise "Drive it to your dealership first".
3. **Challenge rewards** are paid automatically on completion, with a "Challenge complete! +$X" notification.
4. **"Earn $10,000 in one session"** counts car earnings, contract pay and chase rewards only (not car sales or listings).
5. **"Sell or list a car"** counts only once the listing has stayed 5 minutes or sold.
6. **Alerts and texts history:** this session only (nothing saved).
7. **"Buy a car at the Car Market"** counts for the marketplace building or a showroom.
8. **Chases won/lost:** the plan's definitions are OK.
9. **Unfinished challenges** disappear when the new set arrives.
10. **Steal challenges** count the moment the steal succeeds.

Task: garage-paint-1
Branch: garage-paint (new from origin/map-v2, after map-v2 is pushed)
Status: READY

# Paint in the garage + hide rarities from players

Two owner design changes. Build on map-v2 and test in CarGame_MapV2 with the NEW garages and dealerships (switch on), not the old place. If the local map-v2 has unpushed commits (the main merge), push map-v2 first. Make sure Rojo is connected to CarGame_MapV2. Follow karpathy-guidelines (smallest change that works). Rarity stays in the code; only players stop seeing it.

## 1) Paint in the garage (remove the customization shop)
- Remove the customization shop building, ShopService's building code and the "Customization shop" upgrade in SORA (nobody owns it; no refunds). Leave that plot area empty.
- When the player's own car is parked inside their new garage (the one-car dark concrete garage) (stopped, owner within range), the garage prompt offers "Store" (as now) and "Customize". Customize opens the same panel as the old shop: Body / Rims / Underglow / Headlights (+ greyed "Wraps · Soon"), live preview on the car, "Buy $X" or "Apply". Leaving, driving off or storing restores the real look.
- Open to everyone (no purchase to unlock painting); each colour is still bought once per category and works on all your cars. Keep every server check (own non-stolen car, inside your own garage zone, stopped, rate limits, money + unlock together).
- Underglow now starts OFF on every car (default = no glow); glow colours are bought in the Underglow tab like any colour.
- Keep the panel easy to extend: an "open doors" button (parked in garage only) will be added later.

## 2) Hide rarities from players
- No player-facing text or colour may reveal rarity: no Stock/Street/Sport/Super/Hyper words, rarity colours, badges or rarity sorting anywhere a player can see (garage, SORA Market / Garage / Collection, listings, billboards, spawn alerts, Guide, challenges, notifications, HUDs). Show the car's value/price instead. The Studio-only dev panel may still show rarity.
- Remove the rarity-coloured glow from spawned cars (and anywhere else); cars only glow if a player bought underglow.
- Spawn alerts: only the car's name, with an entrance animation whose style/intensity is chosen by rarity in code (simple slide-in for common cars, building up to a bigger flash/shine for the rarest). No rarity text or colours.
- Guide and Daily Challenges: reword with value instead of rarity, using thresholds computed at runtime from CarCatalog (e.g. "Steal a car worth $X+", "Expensive cars give the owner 5 minutes to chase"). Never type rarity names or fixed numbers into text.
- SORA Market filter: by price range instead of rarity. Collection: no rarity labels, sorted by value.
- Add a small check script (run in tests) that scans client/shared UI strings and fails if a rarity name appears in player-facing text.

## Test (Studio, solo + 2 players)
Store vs Customize in the garage; preview/buy/apply in all 4 tabs; a second car using bought colours for free; refused outside the garage / moving / another player's car; spawned cars have no glow; spawn alert animations for a cheap and a rare car; Guide, challenges, Market and Collection show no rarity; the rarity-text check passes. Update the design doc. 3–4 key screenshots at most.

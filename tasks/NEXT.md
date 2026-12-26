Task: spawn-distance-1
Branch: garage-paint (exists on origin), then merge into cars-in-game
Status: READY

# Spawn alerts: show how far away the car is again

Owner's test (CarGame_MapV2, Ginmon + the imported cars): the spawn alert shows the car's name but no longer how far away it is. The garage-paint-1 rewrite of `src/client/Controllers/SpawnAlertController.luau` dropped the distance line that map-v2 had (`· %d studs`, measured to the alert zone, updated live).

Fix (smallest change, keep everything garage-paint added: no rarity text/colours, the rarity-driven entrance animation, countdown and top bid):
- Put the live distance back on every spawn banner, measured from the player's character to the alert zone (not the exact car spot), refreshed as you move, e.g. "Kuro Ryū · 420 studs". Show it whether on foot or driving.
- Run the rarity-text check script; it must still pass.

Then merge `garage-paint` into `cars-in-game` (the branch being tested with the imported cars), resolve conflicts keeping both sides' features, and push both branches.

Test in CarGame_MapV2: force a spawn (dev panel), check the distance shows and counts down as you drive towards it, on a cheap and a rare car; banner animation and bid panel still work. One screenshot.

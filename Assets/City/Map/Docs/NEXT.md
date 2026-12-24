# NEXT: D3: neon outside for the test dealership, and the D2 fixes. About 15 minutes

Written by the owner's map Claude, 24 Dec 2026, after D2 (`695aaaa`). Excellent work, and thank you for the lantern colours. Plot 28 stands in Shinbaya, so it now gets its real style: `Deal_Ext_Neon` from `props`. The Japanese one comes back in Kirigaoka.

**First:** the owner walks through the Japanese one on his phone. Ask whether he has, and whether D2 is saved; only then start.

## What changes in `BuildDealRoom.luau` (done, please run it as it is)
- `STYLE = "Neon"`. `Neon_A` magenta, `Neon_B` cyan, both tagged `NeonSign`.
- Lanterns 200, 120, 70 (your best one; seen when `STYLE` is a style with lamps).
- Ring at the reception: 48 short bronze pieces on the plain floor, no disc.
- Old street sign **and its two poles** wait in `ServerStorage.DealRoomPlot.StreetSign`; `RESTORE` puts them back.
- Ceiling 212, 192, 162: at night the old one came out nearly white.
- `CanQuery` off on `Trim`, `Sign`, `Lamps` and the neon lines, so nothing blocks rays in the doorway.

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; Rojo with `servePlaceIds`; branch `map-v2`, **pull first**; `src/` untouched; don't publish. Back up `DealRoom`, `City.Signs` and the poles of plot 28: `G:\roblox games\car-game-backups\2026-12-24_D3_before.rbxm`.

## Steps
1. Add the three `Deal_Ext_Neon` pieces to `ImportDealKit.luau` and import them. They use the Shinbaya sheet: **take its picture ids from `ImportShinKit.luau`, no new upload**. `Sign` plain dark, neon parts white.
2. Run `BuildDealRoom.luau`. Expected: 41 models, 8 show cars, missing: nothing.

## Checks (only these)
- Compare with `Assets/Previews/2026-12-24_deal-neon-plan/`. No gaps, no flicker, no floating post; the street sign and poles are gone.
- Neon lines magenta and cyan at night, dimmed by day. If they bleach to white, darken both by 0.8, once.
- Door: in and out; one ray through the open doorway hits nothing.
- Ceiling warm, not white; ring round.
- `RESTORE = true` once: old dealership, tag, sign and poles are back. Then build the room again.
- Frame rate at night, level 3 and 21, 5 s, from the street.

## Finish
- Screenshots in `Assets/Previews/2026-12-24_deal-room-4/`: street by night and day, three-quarter view, entrance, ring from close.
- File → Save (ask the owner). Entry in `Assets/PROGRESS_ASSETS.md`, commit, push to `map-v2`.

## For later, not now
- Outsides City and Harbour, garage in the same styles, plants.
- The game code for all dealerships: a plan first, then its own branch.

# NEXT: D2: the first complete dealership. About 15–20 minutes

Written by the owner's map Claude, 24 Dec 2026, after D1b. Very good: the calm floor, the plain ceilings and the big statue stay. This puts the finished Japanese outside round the test room and does three small touches.

## What changes in `BuildDealRoom.luau` (done, please run it as it is)
- `STYLE = "Japanese"`: `Deal_Ext_Japanese_V1`, `_V2`, `_V3` stacked round the room, paving under the posts, no `Cover`, the thin bronze frames of the bare room left out. The roof sign says "YOUR DEALERSHIP" for the test.
- Right-hand sofas 92, 64, 42: brown in the warm night light.
- The round floor at the reception: plain pale stone, the bronze ring rounder. The narrow wall strips between the panels: plain stone too.

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; Rojo with `servePlaceIds`; branch `map-v2`, **pull first**; `src/` untouched; don't publish. Ask whether D1b was saved, then back up `DealRoom`: `G:\roblox games\car-game-backups\2026-12-24_D2_before.rbxm`.

## Steps
1. Add the three pieces to `ImportDealKit.luau` and import them. They use the Kirigaoka sheet: **take its picture ids from `ImportKiriKit.luau`, no new upload**. `Sign` plain dark, no pictures. Values from `Export/studio.json` on `props`.
2. Run `BuildDealRoom.luau`. Expected: 41 models, 8 show cars, missing: nothing.

## Checks (only these)
- Compare with `Assets/Previews/2026-12-24_deal-japanese-plan/`.
- Outside, all round: the pieces meet without gaps, no post floats, nothing flickers, no wall of the room shows through.
- Door: a player walks in and out without touching anything; the glass is where it was.
- The text on the roof sign: on the front, readable, not mirrored. If it is on another side, change `gui.Face`.
- Sofas brown, ring round, lamps on at night and off by day.
- The driveway beside it (18 wide) stays free for a car: eaves are above 14.
- Frame rate at night, level 3 and 21, 5 s: from the street 80 away and in the entrance.

## Finish
- Screenshots in `Assets/Previews/2026-12-24_deal-room-3/`: street by night and day, three-quarter view, entrance, reception, back.
- File → Save (ask the owner). Entry in `Assets/PROGRESS_ASSETS.md`, commit, push to `map-v2`.

## For later, not now
- The other styles in the same way: change `STYLE`. Garden, plants and garage in the same style.
- The game code for all dealerships, after the owner's phone test.

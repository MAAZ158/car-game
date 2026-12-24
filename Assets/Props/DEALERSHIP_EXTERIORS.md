# Dealership exteriors: six styles for one building

Written by the owner's map Claude, 24 Dec 2026. The interior is the same everywhere (`DEALERSHIP_INTERIOR.md`); the outside follows the district. **A player buys the floors one by one, so every style is three pieces that stack:** ground floor, one upper floor (used up to three times) and the roof, which moves up.

One prop per style with `"variants": 3`: **V1** ground floor, **V2** upper floor, **V3** roof. Metres, front −Y (street), pivot foot in the middle of the building. One model per run, as usual.

| # | Name | Style | Districts | Buildings |
|---|---|---|---|---|
| 1 | `Deal_Ext_Japanese` | Dark timber, lattice, tiled eaves on every floor, curved tiled roof | Kirigaoka 5, Bamboo 2, Hanazono 1, Hanamori 1 | 9 |
| 2 | `Deal_Ext_Lodge` | Natural stone corners, warm timber beams, steep dark roof | Forest | 7 |
| 3 | `Deal_Ext_Barn` | Light vertical boards, dark metal gable roof | Farmland 4, Outskirts 3 | 7 |
| 4 | `Deal_Ext_Neon` | Black metal, thin cyan and magenta lines, flat roof | Shinbaya | 6 |
| 5 | `Deal_Ext_City` | Cream stone, bronze edges, one warm line per floor, flat roof | Midtown 2, Ginmon 1, Kita 1 | 4 |
| 6 | `Deal_Ext_Harbour` | Dark brick, riveted steel, sawtooth roof, orange lamps | Tekko Yard 2, Docks 1 | 3 |

## Sizes
- **The room it goes round:** 14.56 wide (x), 22.40 deep (y). Heights: ground floor 5.32, each upper floor 3.92 (floor top to floor top).
- **Every frame is a hollow shell round that room:** nothing inside 14.60 × 22.44. Outside at most 0.55 more on each side and at the front, 0.30 at the back. Eaves, only above 3.90: up to 1.10 at the front and sides.
- V1 is exactly 5.32 high, V2 exactly 3.92, both flat at top and bottom so that they stack without a gap. V3 sits on top, 1.5 to 5.0 high, closed from below except where the room's own roof covers it.
- **Stay open, the glass is made by the game:** the whole front between the corner posts (12.9 wide), and the front 10.6 m of both sides. Slim posts are fine at x ±2.6 and ±1.3 on the front. **Door:** 2.52 wide, 3.36 high, in the middle of the front of V1, with its portal.
- Closed walls: the back, and the back 11.8 m of the sides.
- Sign: a blank panel about 6 × 1.3 on V3, its own part `Sign` (the game writes the player's name on it).

## Triangles at most
V1 2,000, V2 1,200, V3 2,500. Up to 4 of these stand on a plot.

## Parts
`Body` (box or precise only where needed, never closing the door), `Trim`, `Sign`, `Neon_A` / `Neon_B` for lines that change with day and night, `Lamps` for warm lamps. Plants, stones, fences and paving are **not** part of the model: the script places props we already have.

Shared sheets where they fit: the Shinbaya sheet for Neon, the Kirigaoka sheet for Japanese, `Deal_Sheet` for City. New small sheets only for Lodge, Barn and Harbour.

Reference pictures stay in `_Inbox/`, not in git. No brands, no lettering. No import yet: first the test room.

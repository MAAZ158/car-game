# Midtown: towers for the business district

Written by the owner's map Claude, 26 Dec 2026. The owner approved the style with his own picture. **One picture per model; the picture decides the look, this list decides size, parts and limits. Where they differ, the list wins.** Pictures stay in `_Inbox/`. One model per run.

## Style, the same for all
- Dark blue glass, slim silver lines at every floor, rounded corners, pale stone and high clear glass at street level, thin silver edge at the roof.
- Windows: about a third lit, most warm cream, some soft silver-blue. Thin hidden light lines in soft silver-blue. No neon colours, no plain white, no lettering, logos or copies of real buildings.
- Bridges, balconies and roof edges use the owner's glass railing: thin curved pale deck, clear glass, slim steel rail, small lights underneath.
- One shared `Mid_Sheet` for all (glass dark, glass lit warm, glass lit cool, silver, stone, roof), with emissive. Reuse `Room_Sheet` from Ginmon for the lobbies.

## Rooms: only the lobby
**Only the ground floor (6 m high) is a furnished room** behind real clear glass: reception desk, sofas, plants, lifts, lamps. Above it the lit windows are a picture on the glass, no rooms. That is different from Ginmon: the towers are too tall to see in, and it keeps phones smooth.

## Models. Metres, front -Y (street), pivot foot in the middle of the footprint, flat foot

| # | Name | Wide x deep x high | Triangles at most | Used |
|---|---|---|---|---|
| 1 ✔ | `Mid_Round` | 15.68 x 15.68 x 50.4, rounded corners, a silver ring at every fourth floor | 3,500 | 26 |
| 2 ✔ | `Mid_Slab` | 21.28 x 12.88 x 58.8, tall and slim, vertical silver fins | 3,500 | 26 |
| 3 ✔ | `Mid_Office` | 16.80 x 12.88 x 30.8, more pale stone | 3,000 | 23 |
| 4 ✔ | `Mid_Step` | 16.80 x 16.80 x 70.0, three steps getting narrower, glass railing on each terrace | 4,000 | 11 |
| 5 ✔ | `Mid_Twin` | 53.20 x 16.80 x 64.4: two towers, each 16.80 wide, 19.60 free between them; two curved glass bridges, undersides at 24 and 46 | 7,000 | 2 |
| 6 ✔ | `Mid_Gate` | 33.60 x 16.80 x 42.0; passage in the middle for a road, 11.20 wide and 11.20 high, straight through | 5,000 | 1 |
| 7 ✔ | `Mid_Exchange` | 33.60 x 23.52 x 19.6, rounded, a light band all round | 5,000 | 1 |
| 8 ✔ | `Mid_SkyTower` | round, 24.08 across, 100.8 high; glass viewing deck near the top, helipad on the roof, no helicopter | 7,000 | 1 |

- The sizes are the largest footprint, canopies included.
- **All four sides are seen** (the towers stand free, 2.8 m apart or more): windows all round, lobby glass on the front and both sides, stone at the back.
- 1 to 3: `_B` version with paler glass if it costs only another colour cell.

## Parts
`Body` (box collision; precise for 5 and 6, a car drives through), `Rooms` (lobby, no collision), `Trim_Light` (thin lines, Neon 120, 165, 200), `Helipad_Light` for 8. Front door in the middle.

The ring over the plaza, its ramp, the glass walkway, the sculpture, trees and planters are built by the map script.

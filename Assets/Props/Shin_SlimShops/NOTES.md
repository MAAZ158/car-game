# Shin_SlimShops

Narrow dark five-storey shop building, Shinbaya downtown (building 1 of the list, used about 578 times). Walls exactly 7.28 x 10.64 m,
20.16 m tall; front -Y, pivot at the foot (middle of the walls, ground z = 0). Shop floor 4.20, 4 floors of 3.50, a plain edge; flat roof
at 19.10 inside the parapet. Upper walls in the sheet's big stone panels, ground floor in small tiles. Front: a 4.6 x 1.9 window band on
floors 2-5 (5 panes, 2 lit, different per floor), four glowing square signs on the right (from the top Neon_A flower, Neon_B waves,
Neon_A diamond, Neon_B four-leaf), a dark ledge with a neon line (left half A, right half B), shop window and glass door with shelves and
a dim glow behind, grey shutter, drainpipe. Sides: one window a floor (left also a door). Back: 4 small windows (one lit), zigzag fire
stair. Roof: water tank on legs, 2 AC boxes, thin railing.

| Part | Material | Collision | Triangles |
|---|---|---|---|
| `Body` | shared `Shinbaya_Sheet.png` (versions B warm brown, C dark blue) | Box | 707 |
| `Windows` | Neon (255, 214, 160) | none | 43 |
| `Shops` | Neon, dim (150, 98, 56) | none | 13 |
| `Neon_A` | Neon, white (the map script colours it) | none | 21 |
| `Neon_B` | Neon, white (the map script colours it) | none | 21 |

Total 805 of 900. Size 26.2 x 40.4 x 80.4 studs. Past the walls: sides 0.03, back 0.38 (stair), front 0.29 (signs) at every height; roof
things up to 2.34 above the walls (asserted in `build.py`). Each glowing part is one piece (Hub slivers to the middle axis, from 5.0 m up,
so none crosses the open shop).

- **Sheet:** made by `_Pipeline/shinbaya.py` (cell notes at its top), byte-identical for every Shinbaya building.
- **Studio:** apply `Export/studio.json`; colour Neon_A and Neon_B per building.

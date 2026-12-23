# Shin_NeonShops

Dark eight-storey shop building, Shinbaya downtown, started from Shin_SlimShops (same parts, materials, sheet and limits). Walls exactly
9.52 x 12.88 m, 28.00 m tall; front -Y, pivot at the foot. Shop floor 4.20, 6 floors of 3.50 to 25.20, a plain top band of 2.80; flat roof
at 26.90 inside the parapet. Upper walls in the sheet's big stone panels, ground floor in tiles. Front: seven glowing square signs on the
left (from the top Neon_A, Neon_B, ...; circle, triangle, diamond, square, circle, triangle, diamond), window bands on floors 2-7 (6 panes,
2-3 lit, floor 5 dark), a picture board (Neon_B) with round dots (Neon_A and dark) in the top band, Neon_A along the roof edge on the
front and right, a Neon_B square bar down the front right corner, a ledge with a two-colour line, shop window (shelves low, dim glow
above), open stair entrance 0.8 m deep with 6 steps into the dim glow, grey shutter. Sides: one small window a floor (right 3 lit, left
2 lit). Back: 5 small windows (2 lit), two pipes, zigzag fire stair with flat steps on a side beam. Roof: tank, 2 AC boxes, railing.

| Part | Material | Collision | Triangles |
|---|---|---|---|
| `Body` | shared `Shinbaya_Sheet.png` (versions B, C) | Box | 964 |
| `Windows` | Neon (255, 214, 160) | none | 66 |
| `Shops` | Neon, dim (150, 98, 56) | none | 18 |
| `Neon_A` | Neon, white (the map script colours it) | none | 81 |
| `Neon_B` | Neon, white (the map script colours it) | none | 40 |

Total 1,169 of 1,300. Size 34.4 x 48.4 x 108.2 studs. Past the walls: sides 0.10 (roof line), back 0.39 (stair), front 0.29 (signs) at
every height; roof things up to 2.30 above the walls (asserted in `build.py`).

- **Studio:** apply `Export/studio.json`; colour Neon_A and Neon_B per building.

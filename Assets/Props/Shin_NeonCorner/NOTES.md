# Shin_NeonCorner

Square nine-storey corner building, Shinbaya downtown, started from Shin_NeonShops (same parts, materials, sheet and limits). Walls exactly
12.32 x 12.32 m, 35.00 m tall; front -Y, pivot at the foot. Shop floor 4.20, 8 floors of 3.50 to 32.20, a plain top band of 2.80; flat roof
at 33.90 inside the parapet. The front (-Y) and the right side (+X) face streets; the street corner is x 6.16, y -6.16.
Both street sides: seven glowing square signs (front: far left, 0.28 deep; right side: next to the corner, 0.10 deep; from the top Neon_A,
Neon_B, ...), window bands on floors 2-9 (6 panes with thin bars, 2-3 lit, one floor dark per side), a dark ledge with a line (Neon_A
front, Neon_B right). A 0.12 square neon bar up the street corner (Neon_B lower half, Neon_A upper half) and Neon_A along the roof edge
of both street sides. Ground floor: one lit shop round the corner (6.5 m on each street side, 1.2 m deep, slim corner post, shelves low
and dim glow above on both inner walls, glass door on the front), a grey shutter on the rest of each side. Left side and back: one small
window a floor (3 lit each), two pipes on the back. Roof: tank, 2 AC boxes, railing.

| Part | Material | Collision | Triangles |
|---|---|---|---|
| `Body` | shared `Shinbaya_Sheet.png` (versions B, C) | Box | 1,102 |
| `Windows` | Neon (255, 214, 160) | none | 101 |
| `Shops` | Neon, dim (150, 98, 56) | none | 26 |
| `Neon_A` | Neon, white (the map script colours it) | none | 88 |
| `Neon_B` | Neon, white (the map script colours it) | none | 60 |

Total 1,377 of 1,600. Size 44.4 x 45.4 x 133.2 studs. Past the walls: right side 0.105 (ledge line), left 0.01, back 0.12 (pipes),
front 0.28 (signs) at every height; roof things up to 2.30 above the walls (asserted in `build.py`).

- **Studio:** apply `Export/studio.json`; colour Neon_A and Neon_B per building. Place it with the right side on the side street.

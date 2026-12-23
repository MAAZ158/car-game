# Shin_Office

Plain dark fourteen-storey office block, number 8 of the Shinbaya list, the quiet building between the neon ones; started from Shin_NeonShops
(same parts, materials and sheet). Walls exactly 16.80 x 15.68 m, 53.20 m tall; front -Y, pivot at the foot. Lobby 4.20, 13 floors of 3.50,
a plain top band of 3.50; flat roof at 52.10. Front and both sides: two flat window bands a floor (glass cell, no modelled frames), 27 of 78 lit
with 5 thin bars, never two lit on top of each other (asserted); slim ribs at the corners and side middles. Neon_A round the roof edge. Lobby:
warm glass front 1.0 m deep with double door and desk, grey shutter on the right third, dark canopy, small square Neon_B sign with a dark
triangle above the door on plain wall. Back: two window columns (4 lit), four pipes, metal door, two vents. Roof: machine room, two AC blocks, railing.

| Part | Material | Collision | Triangles |
|---|---|---|---|
| `Body` | shared `Shinbaya_Sheet.png` (versions B, C) | Box | 1,084 |
| `Windows` | Neon (255, 214, 160) | none | 106 |
| `Shops` | Neon, dim (150, 98, 56) | none | 16 |
| `Neon_A` | Neon, white (the map script colours it) | none | 53 |
| `Neon_B` | Neon, white (the map script colours it) | none | 20 |

Total 1,279 of 1,500. Size 60.7 x 57.5 x 194.6 studs. Limits past the walls (asserted in `build.py`): sides 0.12, back 0.40, front 0.30, up 3.0 m.

- **Studio:** apply `Export/studio.json`; colour Neon_A and Neon_B per building.

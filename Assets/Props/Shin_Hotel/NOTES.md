# Shin_Hotel

Calm dark eleven-storey city hotel, number 7 of the Shinbaya list, started from Shin_NeonShops (same parts, materials and sheet). Walls
exactly 12.88 x 12.88 m, 42.00 m tall; front -Y, pivot at the foot. Lobby 4.20, 10 floors of 3.50, a plain top band of 2.80; flat roof at 40.90.
Front: three windows a floor (10 of 30 lit), one upright sign at the right edge with five glowing panels (from the top Neon_A, Neon_B, ...) and
dark symbols, lobby 1.0 m deep with desk and two plants, dark canopy with a Neon_B line. Neon_A round the roof edge. Sides and back: one small
window a floor (3 lit each); back also one pipe and the zigzag fire stair. Roof: tank, 2 AC boxes, stair house, railing.

| Part | Material | Collision | Triangles |
|---|---|---|---|
| `Body` | shared `Shinbaya_Sheet.png` (versions B, C) | Box | 1,094 |
| `Windows` | Neon (255, 214, 160) | none | 67 |
| `Shops` | Neon, dim (150, 98, 56) | none | 19 |
| `Neon_A` | Neon, white (the map script colours it) | none | 71 |
| `Neon_B` | Neon, white (the map script colours it) | none | 27 |

Total 1,278 of 1,300. Size 46.7 x 48.4 x 158.2 studs. Limits past the walls (asserted in `build.py`): sides 0.12, back 0.40, front 0.30, up 3.0 m.
Left out for triangles: centre bars of the dark windows, the second pipe, the stair's side beams.

- **Studio:** apply `Export/studio.json`; colour Neon_A and Neon_B per building.

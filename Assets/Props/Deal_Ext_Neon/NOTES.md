# Deal_Ext_Neon

Neon dealership outside for Shinbaya (style 4 of `DEALERSHIP_EXTERIORS.md`): a hollow black metal shell round the game's room (14.56 x 22.40 m)
in three stacking pieces. Origin in the middle of the building, front -Y, pivot at the foot. The game makes floor, ceiling, glass and the name.
- **V1 ground floor** (exactly 5.32 high): four corner posts (two strips each), closed back and rear sides with ribs, plinth (open at the door),
  door portal 2.52 x 3.36 with a header, slim front posts at x +-1.3 and +-2.6, top beam. Nothing in the door.
- **V2 upper floor** (exactly 3.92 high): floor band with a neon line, corner posts, closed walls, front posts at +-2.6, top beam.
- **V3 roof** (2.47 high): floor band with neon, set-back parapet with a neon line, flat roof at 0.60, sign panel, two AC units, a duct.

| Part | Material | Collision | V1 / V2 / V3 triangles |
|---|---|---|---|
| `Body` | shared `Shinbaya_Sheet.png` (versions B, C) | Precise | 202 / 218 / 128 |
| `Trim` | shared sheet: beams, ribs, V3 parapet | none | 196 / 196 / 40 |
| `Sign` | own near-black (19, 17, 16), blank | none | 8 / 10 / 28 |
| `Neon_A` | Neon, white (magenta in the picture) | none | 95 / 91 / 66 |
| `Neon_B` | Neon, white (cyan in the picture) | none | 71 / 35 / 53 |

Totals 572 / 550 / 315. Sizes 55.7 x 83.0 x 19.0 / 55.9 x 83.0 x 14.0 / 55.9 x 83.0 x 8.8 studs.
Neon_B: right 60 % of the front (x > -1.55), front half of the right side, front right corner post, door portal, parapet line. Neon_A: the rest, sign frame.
Hollow, open sides and front, door, limits and stacking heights are asserted in `build.py`.

- **Sign:** V1 the header over the door (x -1.70..1.70, z 3.48..4.82); V2 a plate 1.20 x 0.24 on the top beam (x -0.60..0.60, z 3.625..3.865);
  **V3 the big panel 6.00 x 1.30: x -3.00..3.00, y -11.60..-11.25 (front face at y -11.60, facing -Y), z 1.05..2.35** above the V3 foot, with a 0.12 Neon_A frame.
- **Collision:** only V1 needs it (cars hit its walls and posts); V2 and V3 sit above the ground, so their `Body` may be set to none.
- **Studio:** apply `Export/studio.json`; colour Neon_A and Neon_B; the game writes the name on `Sign`.

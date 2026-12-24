# Deal_Ext_City

Elegant city dealership outside (style 5 of `DEALERSHIP_EXTERIORS.md`), started from `Deal_Ext_Neon` (same variants, stacking heights,
hollow room, open sides, door, limits and asserts). A hollow shell round the game's room (14.56 x 22.40 m) in three stacking pieces; origin
in the middle of the building, front -Y, pivot at the foot. Cream marble piers, slim bronze edges, warm light lines; the game makes floor,
ceiling, glass and the name.
- **V1 ground floor** (exactly 5.32 high): four L-shaped marble piers on bronze feet, two light lines on every outer face, framed marble walls
  at the back and the back of the sides, bronze sill (open at the door) and beam, door portal 2.52 x 3.36 with a light line, posts at x +-2.6.
- **V2 upper floor** (exactly 3.92 high): bronze ledge, marble band with a light line, piers, walls and lines in line with V1, beam.
- **V3 roof** (2.15 high): ledge, marble parapet with a light line and a bronze cap, taupe roof at 0.60, sign panel, two AC units, a duct.

| Part | Material | Collision | V1 / V2 / V3 triangles |
|---|---|---|---|
| `Body` | shared `Deal_Sheet.png` (metal map, normal 0.35), tint (255, 237, 209) | Precise | 194 / 236 / 260 |
| `Trim` | same sheet: beams, frames, portal; V1 front sill and posts | none | 244 / 184 / 32 |
| `Sign` | own near-black (19, 17, 16), blank | none | 12 / 10 / 12 |
| `Neon_A` | Neon, white; suggested colour **255, 190, 110** | none | 205 / 217 / 32 |

Totals 655 / 647 / 336. Sizes 55.7 x 83.0 x 19.0 / 55.9 x 83.0 x 14.0 / 55.9 x 83.0 x 7.7 studs. No Body piece above the door; hollow,
open sides and front, door, limits and stacking heights are asserted in `build.py`.

- **Sign:** V1 the small header over the door (x -1.60..1.60, z 3.48..3.95); V2 a plate 1.20 x 0.24 on the top beam (z 3.65..3.89);
  **V3 the big panel 6.00 x 1.30: x -3.00..3.00, y -11.72..-11.63 (front face at y -11.72, facing -Y), z 0.75..2.05** above the V3 foot, in a bronze frame (x +-3.10, z 0.65..2.15).
- **Collision:** only V1 needs it (cars hit its piers and walls); V2 and V3 sit above the ground, so their `Body` may be set to none.
- **Studio:** apply `Export/studio.json`; set Neon_A to 255, 190, 110; the game writes the name on `Sign`.

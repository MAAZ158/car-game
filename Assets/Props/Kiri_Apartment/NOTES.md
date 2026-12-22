# Kiri_Apartment

Small old Japanese apartment block, three floors, for the Kirigaoka wide avenues. Lot exactly 12.88 x 8.96 m, about 9.3 m tall; front -Y,
pivot at the foot (centre of the lot, ground z = 0). House x -6.44..4.84, y -2.0..4.48; open walkways (y -3.2..-2.0) on floors 2 and 3;
outside staircase in the right strip; a 1.3 m block wall at the street with a low metal gate, and a low block wall along the right side.
Aged beige plaster with dark joints at the floors; four flats a floor, each with a dark brown door and a framed window with curtains
(3 of the 12 front windows dark); walkway slabs with dark edges, light undersides, posts and railings; dark brown metal staircase with
two half flights and a landing per floor; almost flat concrete roof with a thick dark edge that covers the walkways and the staircase.
Small things: 2 AC units, a wall lamp beside every second door, 2 meter boxes, 4 letterboxes, a drainpipe, a bush.

| Part | Material | Collision | Triangles |
|---|---|---|---|
| `Body` | Kirigaoka sheet | Box | 1,606 |
| `Windows` | Neon, one warm colour [1.0, 0.8, 0.5] (windows and wall lamps; one connected mesh) | none | 111 |

Total 1,717 of 1,850. Size 46.6 x 33.1 x 33.0 studs. **Triangle limit raised from 1,600 to 1,850 by the owner** for this building (stronger
railings, floor-3 bars and letterboxes back). Only the house walls and the block walls touch z = 0; the roof passes the right side by
0.06 m (limit 0.10).

- **Textures:** the shared Kirigaoka sheet (`lib.kirigaoka_sheet()`, unchanged), with the B and C tones as `ColorMapVersions` on Body.
- **Studio:** apply `Export/studio.json`. Windows is Neon with no SurfaceAppearance. Tag `KiriBuilding`. Used about 65 times.
- The back windows are flat sliding-door quads with no frames (cut for the budget in the draft).

Test import: confirm the scale (1 stud = 0.28 m), that the front faces the right way, and that the texture and glow arrive. With a box
collider the walkways and stairs are not walkable; that is fine for a background building. Reuse the Kirigaoka_Sheet asset IDs already
uploaded for Kiri_Shop.

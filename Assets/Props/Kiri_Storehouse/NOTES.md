# Kiri_Storehouse

White plaster storehouse (kura), two storeys, for the Kirigaoka back lanes and temple quarter. Walls exactly 5.04 x 6.72 m (x -2.52..2.52,
y -3.36..3.36), 6.20 m tall; front -Y, pivot at the foot (centre of the walls, ground z = 0). Gable roof with the ridge front to back.
Grey stone foot, dark base with big white diagonal tile joints (two rows of 0.7 m diamonds, the sheet's "storehouse" strip) on all four
walls, white plaster above, a thin tiled band between the floors. Front: dark wooden double door with posts, centre line and ring plates,
a tiled door roof with 3D tile rolls on two dark brackets, two stone steps with a low stone block each side, a small lamp each side of the
door; upstairs two barred windows in heavy white surrounds (0.15 wide, 0.08 proud) under small tiled roofs. Sides: flat barred windows
(no roofs, to stay within 0.10 m). Roof: thick white verges, white soffits, tile-end fascia at the eaves, a two-step ridge with a solid
round end tile at the front. Drainpipe on the front left corner. The back is plain.

| Part | Material | Collision | Triangles |
|---|---|---|---|
| `Body` | Kirigaoka sheet | Box | 488 |
| `Windows` | Neon, one warm colour [1.0, 0.8, 0.5] (window slits and the two door lamps; one connected mesh) | none | 24 |

Total 512 of 800. Size 18.7 x 28.6 x 22.1 studs. Only the walls touch z = 0; the eaves and drainpipe stay within 0.10 m of the sides,
the back verge 0.35 m. The door roof starts at 2.34 m and reaches 0.90 m out; steps and stone blocks 0.40 m out, from z = 0.02.

- **Textures:** the shared Kirigaoka sheet (`lib.kirigaoka_sheet()`, unchanged), with the B and C tones as `ColorMapVersions` on Body.
- **Studio:** apply `Export/studio.json`. Windows is Neon with no SurfaceAppearance. Tag `KiriBuilding`. Box collider: cars hit it.

Test import: confirm the scale (1 stud = 0.28 m), that the front faces the right way, and that the texture and glow arrive. Reuse the
Kirigaoka_Sheet asset IDs already uploaded for Kiri_Shop.

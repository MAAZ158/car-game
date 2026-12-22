# Kiri_OldHouse

Old two-storey wooden house set back behind a garden wall with a small roofed gate, for the Kirigaoka back lanes and temple quarter.
Lot exactly 8.40 x 8.40 m, about 6.15 m tall; front -Y, pivot at the foot (centre of the lot, ground z = 0). The house (6.6 x 5.6 m) stands in
the back right corner. Cream plaster garden wall with a concrete foot and a small tiled top (mitred at the corners) round the front, both
sides and the back of the left strip. Gate right of the centre: opening 1.40 x 2.00 m, dark posts, thin beam, small gabled tiled roof with a
cream plaster gable and a short post, two lattice doors folded open into the garden. House: dark planks with corner posts, cream plaster on
the upper left side and the gables, hip-and-gable roof with its ridge front to back (tile rolls on the front eave), a short tiled roof
between the floors, paper-screen windows (thin bars, paper curtains upstairs), railing with balusters, lit lattice sliding door in line with
the gate, a lantern, a dark plank panel. Garden: round tree, mossy ground, 4 stepping stones, a pot outside the gate.

| Part | Material | Collision | Triangles |
|---|---|---|---|
| `Body` | Kirigaoka sheet | Precise | 1,318 |
| `Windows` | Neon, one warm colour (windows, door lattice, lantern; one connected mesh) | none | 29 |

Total 1,347 of 1,400. Size 30.6 x 32.1 x 22.0 studs. Only the garden and house walls touch z = 0; past the lot at most 0.10 m on the sides,
0.40 m front and back. Cut for the budget: the back door, the second pot, the tile rolls on the short roof.

- **Textures:** the shared Kirigaoka sheet (`lib.kirigaoka_sheet()`, unchanged), with the B and C tones as `ColorMapVersions`.
- **Studio:** apply `Export/studio.json`. Windows is Neon with no SurfaceAppearance. Tag `KiriBuilding`. Used about 170 times.

Test import: a player must be able to walk through the open gate into the garden. If the precise collider closes the opening, turn off collision on Body and add simple invisible blocks for the walls and house instead.

Test import: confirm the scale (1 stud = 0.28 m), that the front faces the right way, and that the texture and glow arrive. Reuse the Kirigaoka_Sheet asset IDs already uploaded for Kiri_Shop.

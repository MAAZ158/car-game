# Kiri_RowHouse

Two-storey wooden row house (machiya) for the Kirigaoka back lanes and shopping street. Walls 5.60 x 9.52 m, about 6.7 m tall; front -Y,
pivot at the foot (centre of the wall footprint, ground z = 0). Dark plank walls on a concrete foot with corner posts. Tiled roof with its
ridge along the street, small wooden side gables, round tile rolls on the front slope, low ridge cap with round end tiles. A 0.40 m pent roof
between the floors (rolls, tile ends, rafter ends). Upstairs: a 3.6 m lit window with two lowered bamboo blinds and a railing, lattice panels
either side. Ground floor: a 2.4 m lattice sliding door (solid wood panels in the bottom third, flat lit bars above, half wood, half light), a 1.1 m lattice window, a navy
door curtain in 5 panels with a round emblem, a wall lantern and a 1.2 m standing lantern, two plants, a bench, a dark brown drainpipe.
Back: a simple door and a small window.

| Part | Material | Collision | Triangles |
|---|---|---|---|
| `Body` | Kirigaoka sheet | Box | 1,133 |
| `Windows` | Neon, one warm colour (door, windows, both lanterns; one connected mesh) | none | 27 |

Total 1,160 of 1,200. Size 20.7 x 36.9 x 23.9 studs. Only the walls touch z = 0; past the walls at most 0.10 m on the sides, 0.40 m front and back.

- **Textures:** the shared Kirigaoka sheet (`lib.kirigaoka_sheet()`, unchanged), with the B and C tones as `ColorMapVersions`.
  The sheet has no bamboo strip, so the blinds use the flat beige swatch.
- **Studio:** apply `Export/studio.json`. Windows is Neon with no SurfaceAppearance. Tag `KiriBuilding`. Used about 420 times: keep it light.

Test import: confirm the scale (1 stud = 0.28 m), that the front faces the right way, and that the texture and glow arrive. Reuse the Kirigaoka_Sheet asset IDs already uploaded for Kiri_Shop.

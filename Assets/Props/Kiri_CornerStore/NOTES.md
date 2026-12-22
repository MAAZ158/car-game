# Kiri_CornerStore

Small two-storey Japanese corner store for Kirigaoka street corners and avenues. Walls 7.84 x 7.84 m, roof edge 5.3 m, roof sign to 6.2 m;
front -Y, pivot at the foot (centre of the wall footprint, ground z = 0). Cream plaster on a concrete foot, flat concrete roof with a raised edge
and metal cap, a deep green band between the floors (round the front and both sides), open shopfront with grey metal frames: a double door
(handles, centre split, low step) with a clear aisle, shelves of goods in four rows in a 0.8 m lit recess, light grey ceiling with two glowing
strips. Red and white vending machines in a 0.35 m niche, grey bin, two upstairs windows with paper curtains, side and back windows, a roof box
sign with a green diagonal stripe, AC units front and back, drainpipe, plain metal back door.

| Part | Material | Collision | Triangles |
|---|---|---|---|
| `Body` | Kirigaoka sheet | Box | 1,224 |
| `Windows` | Neon, warm white [1, 0.88, 0.66] (shop, windows, vending strips, sign faces; one connected mesh) | none | 44 |
| `Awning` | Kirigaoka sheet (flat white), tinted deep green [0.05, 0.34, 0.16] | none | 26 |

Total 1,294 of 2,000. Size 28.6 x 30.4 x 22.1 studs. Only the walls touch z = 0; past the walls at most 0.10 m on the sides, 0.40 m front and back.

- **Textures:** the shared Kirigaoka sheet (`lib.kirigaoka_sheet()`, unchanged), with the B and C tones as `ColorMapVersions`.
  The faint vertical streaks on the plaster are kept on purpose (weathering).
- **Studio:** apply `Export/studio.json`. Body and Awning get a SurfaceAppearance; the band's green comes from `SurfaceAppearance.Color`, so the
  game can recolour it. Windows is Neon with no SurfaceAppearance. Tag `KiriBuilding`. Used about 170 times.

Test import: confirm the scale (1 stud = 0.28 m), that the front faces the right way, and that the texture, glow and green band arrive. Reuse the Kirigaoka_Sheet asset IDs already uploaded for Kiri_Shop.

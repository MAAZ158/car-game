# Kiri_Shop

Small old Japanese shop with a home above, for the Kirigaoka shopping street. Walls 5.60 x 8.40 m, about 7.0 m tall; front -Y, pivot at the
foot (centre of the wall footprint, ground z = 0). Hip-and-gable tiled roof with its ridge along the street, round tile rolls on the front slope,
cream plaster upstairs with a framed lattice window, dark timber band with a big cream sign (pictures, no lettering), open shopfront: lit displays
with shelves of goods either side of a 1.2 m deep entrance with a door curtain, wooden counters, red banner, standing sign, two lanterns, pots.

| Part | Material | Collision | Triangles |
|---|---|---|---|
| `Body` | Kirigaoka sheet | Box | 1,566 |
| `Windows` | Neon, one warm colour (displays, windows, both lanterns; one connected mesh) | none | 43 |
| `Awning` | Kirigaoka sheet (light cloth), tinted navy | none | 18 |

Total 1,627 of 2,000. Size 20.7 x 36.8 x 25.0 studs (awning included).

- **Textures:** the shared Kirigaoka sheet (`lib.kirigaoka_sheet()`): `Kirigaoka_Sheet.png` with `_Normal` and `_Rough`, plus `_B` and `_C` tones (same normal and roughness).
- **Studio:** apply `Export/studio.json`. Body and Awning get a SurfaceAppearance; Body lists the B and C sheets under `ColorMapVersions`
  (swap one in for ColorMap); the Awning's navy comes from `SurfaceAppearance.Color`. Windows is Neon with no SurfaceAppearance. Tag `KiriBuilding`.

Test import: confirm the scale (1 stud = 0.28 m), that the front faces the right way, and that the texture, glow and navy awning arrive. Upload each Kirigaoka_Sheet file once and reuse the same asset IDs for every building.

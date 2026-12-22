# Kiri_ModernHouse

Modern two-storey Japanese house behind a low block wall, for the Kirigaoka avenues and lanes. Lot exactly 6.72 x 7.84 m, about 7.3 m tall;
front -Y, pivot at the foot (centre of the lot, ground z = 0). House full width (y -3.0..3.92); the 0.92 m front strip holds a 0.55 m block
wall with two 1.2 m posts, a mailbox, a thin dark fence, two grey steps, planters with a slim tree and 3 shrubs. Charcoal siding below,
off-white plaster above, dark corner trim; low hip roof (26 deg) with flat rows and plain caps; a lower roof across the front with a warm
wood underside; framed windows with paper curtains; a wood slat panel upstairs; a wooden door with 7 glowing slits and a long handle; a lantern.
Back: plain door, two windows, AC unit. Dark drainpipe on the front right.

This version replaces the handover's three-floor design (with a garage door) at the owner's request: two storeys, no garage.

| Part | Material | Collision | Triangles |
|---|---|---|---|
| `Body` | Kirigaoka sheet | Box | 663 |
| `Windows` | Neon, one warm colour (windows, door slits, lantern; one connected mesh) | none | 50 |
| `Siding` | Kirigaoka sheet (shutter strip), tinted charcoal [0.31, 0.29, 0.28] | none | 96 |

Total 809 of 900. Size 24.7 x 30.2 x 26.0 studs. Only the low wall and the house walls touch z = 0; past the lot at most 0.10 m on the
sides, 0.40 m front and back.

- **Textures:** the shared Kirigaoka sheet (`lib.kirigaoka_sheet()`, unchanged), with the B and C tones as `ColorMapVersions` on Body.
- **Studio:** apply `Export/studio.json`. Siding (ground floor walls and both roofs) can be recoloured per house through
  `SurfaceAppearance.Color`. Windows is Neon with no SurfaceAppearance. Tag `KiriBuilding`. Used about 230 times.
- From eye level the 26 deg roof shows only as a thin strip behind the eave (accepted by the owner); it reads from further away.

Test import: confirm the scale (1 stud = 0.28 m), that the front faces the right way, and that the texture, glow and siding tint arrive. Reuse the Kirigaoka_Sheet asset IDs already uploaded for Kiri_Shop.

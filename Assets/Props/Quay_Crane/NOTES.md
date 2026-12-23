# Quay_Crane

Red harbour container crane for Minato Docks, 2 at the water's edge. Front -Y = water side, X along the quay; pivot at the foot (centre of
the 4 wheel sets, ground z = 0). Legs 1.4 thick at x +-3.64, y +-8.26 on yellow-black wheel sets; **nothing between or beside the legs below
z 12.60** (lowest beam z 13.60), so cars drive through. Twin box-beam arm y -39.06..16.66, underside z 26.88, with cross pieces and a light
grey railing (post every 3 m); A mast over the front legs with 4 stays forward and 4 back; dark grey machine house at the back; cabin with
slanted glass at y -17; trolley, 4 cables and a yellow grab frame (side and end beams, upper block with 2 wheels, black feet; lowest z 14.0)
at y -28; zigzag stair on the back right leg from z 12.60.

| Part | Material | Collision | Triangles |
|---|---|---|---|
| `Body` | own 512 px sheet `Quay_Crane_Sheet.png` | Precise | 1,326 |
| `Lamps` | Neon, warm white [1.0, 0.92, 0.75] (cabin glass and 6 work lamps; one connected mesh) | none | 36 |
| `Beacons` | Neon, red [1.0, 0.1, 0.05] (arm tip, rear end, mast top, 0.7 m on black feet; one connected mesh) | none | 36 |

Total 1,398 of 4,000. Size 31.4 x 199.0 x 142.3 studs (8.78 x 55.72 x 39.85 m). Only the wheels touch z = 0.

- **Textures:** own sheet made in `build.py`: weathered orange-red steel with panel lines, rust and scratches, corrugated dark grey,
  yellow-black stripes, flat colours.
- **Studio:** apply `Export/studio.json`. Lamps and Beacons are Neon with no SurfaceAppearance.

Test import: confirm the scale (1 stud = 0.28 m), the water side facing -Y, and that cars pass between the legs with precise collision.

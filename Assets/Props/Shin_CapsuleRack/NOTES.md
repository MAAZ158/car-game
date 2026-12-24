# Shin_CapsuleRack
Six capsule toy machines, three over three, in a white rack, after Maaz's picture sheet. A second kind beside the owner's `Shin_Capsule`; both were made at the same time. Look approved by Maaz on 2026-12-25.
- 6.4 x 2.1 x 5.7 studs, front -Y, pivot at the foot, 599 of 600 triangles. Stand the back against a wall.
- **Parts:** `Body` (collision box), `Art` (windows with capsules, front panels), `Lamps` (neon, a warm line in each lid).
- **Words:** カプセル capsule, 1かい 300円 one turn 300 yen. No brand. `art.py` draws `art.png` (Pillow, Yu Gothic).
- **Glow at night** (not in `studio.json`): set `EmissiveMaskContent` of `Art`'s `SurfaceAppearance` to `Shin_CapsuleRack_Art_Emissive.png` in Studio; only the windows glow. A script can change `EmissiveStrength`: 0 by day, about 1 at night. Not tested, adjust by eye.

# Shin_DepartmentStore

Number 9 of `SHINBAYA_BUILDINGS.md`, the department store, after the owner's picture and `References/brief.txt`. Look approved by Maaz on 2026-12-24. Walls exactly 36.40 x 23.52 x 33.60 m (130 x 84 x 120 studs); front -Y, pivot at the foot.

- **Front:** shop floor to 5.0 m, set back 0.35 m between stone pillars (four doors, two display windows with shelves and boxes); flat roof 5.8 to 7.4 m with the `Neon_B` line; four pictures 5.6 x 16.9 m from 8.7 to 25.6 m; window band 28 to 31 m, 8 of 14 panes lit.
- **Sides:** one tall glass strip, 4 of 9 panes lit. **Back:** seven small windows, three lit, delivery shutter, three pipes. **Roof:** railing, bushes in planters, stair house, two cooling units.

| Part | Material | Collision | Triangles |
|---|---|---|---|
| `Body` | shared `Shinbaya_Sheet.png` (versions B, C) | Box | 1,578 |
| `Windows` | Neon (255, 214, 160) | none | 62 |
| `Shops` | Neon, dim (150, 98, 56) | none | 14 |
| `Neon_A` | Neon, white: line round the roof edge | none | 53 |
| `Neon_B` | Neon, white: line on the flat roof over the doors | none | 16 |
| `Screen` | `Shin_Store_Pictures.png`, a quarter for each picture from left to right | none | 17 |
| `Plants` | plain green, **extra part**, not on the list | none | 375 |

Total 2,115 of 2,500. Past the walls: sides 0.12, back 0.32 (pipe clamps), front 1.20 (above 5 m), up 2.80; checked in every build.

- **`Plants`:** the brief asks for green bushes, but the shared sheet has no green. If the owner wants no extra part, leave it out when importing: nothing else changes.
- **Studio:** apply `Export/studio.json`; colour `Neon_A` and `Neon_B` per building (pink and gold in the previews). `Screen` must glow at night the same way as on `Shin_ScreenBlock`.
- **Code:** `build.py`; the pictures are drawn there. Wall helpers from `_ShinTowers/walls.py`. Not tested in Roblox.

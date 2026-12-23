# Shin_GlassTower

Number 6 of `SHINBAYA_BUILDINGS.md`. **Look approved by Maaz on 2026-12-23, not exported yet:** it waits for the shared `Shinbaya_Sheet.png`. Until then it uses the stand-in sheet `Shin_Tower_Draft.png` from `_ShinTowers/tower.py`.

- **After Maaz's picture:** wide base with upright fins, glass shaft with a light line up the middle (front and back), smaller storeys on top with a light line right under the roof edge.
- **Walls:** 80 x 80 x 380 studs, pivot in the middle on the ground, front -Y. Base 56 studs high, shaft 61 studs wide, top 47 studs wide. **Triangles:** 2,224 of 2,500.
- **Parts:** `Body`, `Windows`, `Shops`, `Neon_A` (upright lines, edge of the door roof), `Neon_B` (line round the top). No `Screen`, as on the list. In the preview both neon parts are pale blue-white.
- **Windows:** the four panes beside the light line stay dark on purpose, so the line stands out.
- **Collision:** `box`, as the list asks. It is as wide as the base all the way up; only matters for something that lands on the base's roof.
- **Limits:** the build stops if anything goes past the owner's limits. The roof over the door is above 5 m.
- **Code:** `build.py`; wall helpers in `_ShinTowers/walls.py`, shared with `Shin_DiamondGlass`.
- **To finish:** change over to the shared sheet as described in `Shin_NeonTower/NOTES.md`, then set `approved` and build. Not tested in Roblox.

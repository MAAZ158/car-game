# Shin_DiamondGlass

**Extra building, not on the Shinbaya list.** **Finished 2026-12-23, look approved by Maaz.** Textures: the shared `Shinbaya_Sheet.png` (`_Pipeline/shinbaya.py`), with the versions `_B` warm brown and `_C` dark blue. **Don't place it before the owner's yes.**

- **After Maaz's picture:** six walls with a diamond grid, slanting glass roof, light line round the roof edge.
- **Walls:** 70 x 62 x 110 studs (highest corner at the back left; the front is about 86 to 89 high), pivot in the middle on the ground, front -Y. Its footprint fits a glass tower lot (80 x 80), but it is much lower, so it is not a second version of `Shin_GlassTower`. **Triangles:** 2,100, own limit 2,500.
- **Parts:** `Body`, `Windows`, `Shops`, `Neon_A` (roof edge, line over the door), `Neon_B` (a few coloured diamonds).
- **Collision:** `box`, like the list. With the cut corners this leaves invisible corners, up to 3.7 m wide at the front; `hull` would follow the walls (question in `ASK_BEFORE_IMPORT.md`).
- **Not a copy:** a well-known store in Tokyo also has a diamond glass front. Plan, roof, size, door and lights here are our own, but the owner should look at it (question in `ASK_BEFORE_IMPORT.md`).
- **Code:** `build.py`; the grid is cut to each wall there. Wall helpers in `_ShinTowers/walls.py`.
- **Studio:** apply `Export/studio.json`; colour `Neon_A` and `Neon_B` per building. Each diamond shows the inside of one glass window of the sheet. Not tested in Roblox.

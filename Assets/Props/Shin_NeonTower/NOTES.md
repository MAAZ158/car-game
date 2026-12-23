# Shin_NeonTower

Number 4 of `SHINBAYA_BUILDINGS.md`. **Finished 2026-12-23, look approved by Maaz.** Textures: the shared `Shinbaya_Sheet.png` (`_Pipeline/shinbaya.py`), with the versions `_B` warm brown and `_C` dark blue.

- **Two versions after Maaz's two pictures:** `_V1` glass front, two-floor shop base, 1,591 triangles; `_V2` single windows, one-floor shop base, water tank, 1,975 triangles (limit 2,200).
- **Walls:** 64 x 64 x 280 studs, pivot in the middle of the walls on the ground, front -Y. `check()` in `_ShinTowers/tower.py` stops the build if anything goes past the owner's limits.
- **Parts:** exactly those of the list. `Neon_A` and `Neon_B` are white and get their colours from the map script. A few windows belong to `Neon_A`, so every building also has some coloured windows.
- **Screen pictures:** `Shin_Screen_A.png` (light beams) and `_B` (soft colours), invented, mapped 0 to 1, each version can show either.
- **Studio:** apply `Export/studio.json`; colour `Neon_A` and `Neon_B` per building. The owner wants both versions, mixed.
- Signs are not part of the tower: see `Shin_Banner`. Not tested in Roblox.

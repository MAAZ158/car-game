# Shin_NeonTower

Number 4 of `SHINBAYA_BUILDINGS.md`. **Look approved by Maaz on 2026-12-23, not exported yet:** it waits for the shared `Shinbaya_Sheet.png` that comes with `Shin_SlimShops`. Until then it uses a stand-in sheet (`Shin_Tower_Draft.png`, made by the build script).

- **Two versions after Maaz's two pictures:** `_V1` glass front, two-floor shop base, 1,563 triangles; `_V2` single windows, one-floor shop base, water tank, 1,951 triangles (limit 2,200).
- **Walls:** 64 x 64 x 280 studs, pivot in the middle of the walls on the ground, front -Y. `check()` in `_ShinTowers/tower.py` stops the build if anything goes past the owner's limits.
- **Parts:** exactly those of the list. `Neon_A` and `Neon_B` are white and get their colours from the map script. A few windows belong to `Neon_A`, so every building also has some coloured windows.
- **Screen pictures:** `Shin_Screen_A.png` (light beams) and `_B` (soft colours), invented, mapped 0 to 1, each version can show either.
- **To finish:** put the regions of the shared sheet into `CELL` in `_ShinTowers/tower.py`, use its file name, line up the lit windows with its window pattern (now 12 panes or 6 windows across a side), then set `approved` and build.
- Signs are not part of the tower: see `Shin_Banner`. Not tested in Roblox.

# Gin_Cafe_B
First design of the cafe, brought back from commit a98ea53 on 26 Dec 2026 because the owner wants both. `Gin_Cafe` is the open one with glass on three sides.
Ginmon cafe after the owner's picture: one-storey glass pavilion with bronze frames and a glowing roof band. 11.20 x 7.84 x 5.00 m = 40 x 28 x 18 studs, front -Y, pivot at the foot. Kit `_Building/building.py`.
- **Two glass sides:** front -Y (glass, double door, glass) and **+x in Blender** (glass, then marble). Back and left side marble.
- **Inside, real furniture:** counter with a marble front and gold top, coffee machine, pastry case with a lit front, bottle shelf with a glowing line under it, two rows of round tables with armchairs, pendant lamps, two trees in pots.
- **Parts:** 2,602 of 3,000 triangles. `Body` 812 (box collision), `Panels` 2, `Rooms` 1,632, `Trim_Light` 156 (Neon 200, 120, 70). Only `Body` has collision.
- **Glow, by hand at import:** `EmissiveMaskContent` = `Gin_Sheet_Emissive`, `Room_Sheet_Emissive`, `Deal_LightPanel_Emissive`, strength 0.4 by day and 1 at night to start with.
- Checks passed, not tested in Roblox.

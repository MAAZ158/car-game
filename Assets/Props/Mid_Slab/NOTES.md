# Mid_Slab
Midtown slab tower after the owner's picture (`MIDTOWN_BUILDINGS.md` row 2). 21.28 x 12.88 x 58.8 m = 76 x 46 x 210 studs, front -Y, pivot at the foot. Kit `_Midtown/midtown.py` (shared `Mid_Sheet`). The lobby is written in `build.py`, because the kit's `lobby()` is for square towers.
- **Tall, slim, rounded tower** (corner radius 2.4 m). 42 vertical silver fins, 0.35 m deep, from the lobby up past the roof edge. A thin silver line at every floor.
- **Lobby, 6 m:** open bronze frames every 1.6 m, four marble piers on the front, double door in the middle, stone only behind the lifts at the back. A silver band with a light line over it. Real lobby inside: reception desk in front of wood slats, four lifts, two sofa groups, six plants, ring lamp, lit pier edges.
- **14 floors of 3.7 m:** dark blue glass with lit windows from `Mid_Sheet`.
- **Parts:** 3,068 of 3,500 triangles. `Body` 1,632 (box collision), `Rooms` 1,334, `Trim_Light` 102 (Neon 120, 165, 200). Only `Body` has collision.
- **Glow, by hand at import:** `EmissiveMaskContent` = `Mid_Sheet_Emissive` and `Room_Sheet_Emissive`, strength 0.4 by day and 1 at night to start with. `Rooms` may be left out far away.
- No `_B` version (paler glass) yet. Checks passed, not tested in Roblox.

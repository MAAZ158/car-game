# Mid_Exchange
Midtown exchange after the owner's picture (`MIDTOWN_BUILDINGS.md` row 7). 33.60 x 23.52 x 19.6 m = 120 x 84 x 70 studs, front -Y, pivot at the foot. Kit `_Midtown/midtown.py` (shared `Mid_Sheet`). The lobby is written in `build.py`, because the kit's `lobby()` is for square towers.
- **Rounded outline** (corner radius 9 m, straight front and back 15 m long). Glass all round, seen from every side.
- **Lobby, 7 m high:** open bronze-dark frames every 1.7 m, four marble piers on the front, double door in the middle, stone only behind the lifts at the back. Real lobby inside: reception desk in front of wood slats, four lifts, four sofa groups, eight plants, ring lamp, lit pier edges.
- **Light band all round** over the lobby (silver canopy band with a glow line under it).
- **Two floors of 5.9 m:** dark blue glass with lit windows from `Mid_Sheet`, window bars, a silver ring between the floors, a silver roof edge with a glow line.
- **Parts:** 3,546 of 5,000 triangles. `Body` 1,492 (box collision), `Rooms` 1,878, `Trim_Light` 176 (Neon 120, 165, 200, soft silver-blue as the list says; the picture's band is warm). Only `Body` has collision.
- **Glow, by hand at import:** `EmissiveMaskContent` = `Mid_Sheet_Emissive` and `Room_Sheet_Emissive`, strength 0.4 by day and 1 at night to start with. `Rooms` may be left out far away.
- Checks passed, not tested in Roblox.

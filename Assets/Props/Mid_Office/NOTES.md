# Mid_Office
Midtown office tower after the owner's picture (`MIDTOWN_BUILDINGS.md` row 3). 16.80 x 12.88 x 30.8 m = 60 x 46 x 110 studs, front -Y, pivot at the foot. Kit `_Building/building.py`.
- **Lobby, ground floor 6 m:** high clear glass on the front (double door in the middle) and both sides, wall at the back. Real lobby inside (reception, sofas, plants, lamps).
- **Seven office floors (3.4 m), no rooms, as the list says:** dark blue glass, silver mullions, a silver ring at every floor, pale stone pillars from the ground to the roof. Lit windows are panes on the glass: warm cream (`pane_lit`, glows) and a few soft silver-blue (`Trim_Light`). About a quarter are lit, not a third, to stay within the triangle limit.
- **All four sides have windows**, so it can stand free. The back has no mullions.
- **Parts:** 2,898 of 3,000 triangles. `Body` 2,028 (box collision), `Panels` 2, `Rooms` 688, `Trim_Light` 180 (Neon 120, 165, 200 as in the list). Only `Body` has collision.
- **Glow, by hand at import:** `EmissiveMaskContent` = `Mid_Office_Outside_Emissive`, `Room_Sheet_Emissive`, strength 0.4 by day and 1 at night to start with. `Rooms` may be left out far away.
- **Differs from the list and the picture:** square corners, not rounded (the kit builds boxes). Colours come from its own `Mid_Office_Outside` texture; the shared `Mid_Sheet` doesn't exist yet. No `_B` version.
- Checks passed, not tested in Roblox.

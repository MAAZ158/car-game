# Kita_FireTower
Old red wooden fire watch tower after Maaz's picture (`KITA_BUILDINGS.md` row 7). 7.28 x 7.28 x 26.04 m = 26 x 26 x 93 studs, front (door of the lantern room) -Y, pivot at the foot in the middle.
- **Parts:** `Body` 1,824 triangles, `Stairs` 1,166, both precise collision, same material. Total 2,990 of 3,000. The stairs are their own part so that their collision can be changed alone.
- **The climb:** starts at the right side (+X), under the lowest beam (2.55 m free). Six flights, 70 steps of 0.28 m, 1.41 to 1.42 m wide, five landings, platform at 19.60 m, rail 1.12 m. The last flight comes up through a hatch in the gallery behind the room; the gallery is free on the other three sides, not all round.
- `build.py` stops if a step, landing or the gallery gets blocked (rays at three heights and upward, at least 2.20 m free; lowest place now 2.80 m). This checks the mesh, **not** Roblox's collision.
- **To test in Roblox:** climb it once. If the precise collision of the stairs is bumpy: `Stairs` without collision and one invisible ramp per flight plus a flat box per landing.
- **Differs from the picture:** taller and slimmer, more flights (the list's sizes). The picture's stair ends under the closed room, so the hatch is new; for it the crossed brace at the top of the back side has only one and a half beams and the last flight reaches 0.9 m outside the leg line.
- **Glow, by hand at import** (not in `studio.json`): `EmissiveMaskContent` = `Kita_Sheet_Emissive` on `Body`, tint 255, 235, 214 (as `Kita_Salon`; the panes are amber already), strength 0.4 by day, 1 at night. The tint is from Blender: check it in Roblox.
- The bell hangs 1.86 m above the gallery floor, its clapper ends there.
- **Textures:** `Kita_Sheet` has three new cells (red window, red boards, bronze) and a row of weathered red paint (`oldred`); same file in `Kita_Inn` and `Kita_Salon`. Upload this newest copy once. 35 small cells are free. `Kita_FireTower_Palette` is not needed.
- Checks passed, not tested in Roblox or on a phone.

# Tekko_Crusher
Tekko Yard car crusher after Maaz's picture (`TEKKO_BUILDINGS.md` row 14). 9.52 x 6.16 x 10.64 m = 34 x 22 x 38 studs, front -Y, pivot at the foot in the middle, one variant.
- **Look:** yellow steel frame with cross braces, press head on four hydraulic cylinders, open dark press chamber to the front, hazard stripes, red operator cabin with lit windows on a platform with railings and a ladder, main pipe over the top, pressure tank, oil tank and pump. Warm lamps on the columns, red lamp on top.
- **Differs from the picture:** plain bars without flanges, square pipes, fewer hoses and railing posts, no railing on the back of the roof: the limit of 1,000 triangles is full. The yellow is the shared `ochre` strip, brighter than in the picture. Slightly taller in shape, because the list gives the height.
- **Parts:** `Body` 949 triangles (Box), `Lamps` 48 (Neon 255, 200, 125, no collision). Total 997 of 1,000. The red lamp belongs to `Body` and glows through the sheet: the list gives this model no `Beacon`.
- **Collision is one block** (Box, as listed): nobody can walk into the chamber or up the ladder.
- **Seen from one side only:** the lower side braces and the ribs of the back wall have no inner side; the press stands behind them.
- **Textures:** `Tekko_Sheet` is the same file as in the other Tekko models. Upload it once. `Tekko_Crusher_Palette` is not needed.
- **Glow, by hand at import** (not in `studio.json`): `EmissiveMaskContent` = `Tekko_Sheet_Emissive`, tint **255, 255, 255**. Start with strength 0.4 by day and 1 at night.
- Checks passed, not tested in Roblox or on a phone.

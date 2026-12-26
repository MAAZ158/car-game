# Mid_Gate
Midtown gate building after Maaz's picture. 33.60 x 16.80 x 42.00 m = 120 x 60 x 150 studs, front -Y, pivot at the foot in the middle of the passage, one variant.
- **Passage for the road:** 11.20 x 11.20 m = 40 x 40 studs free, straight through along Y. `build.py` stops if any face reaches into it. No floor in it: the map's road goes there.
- **Look:** two rounded wings of dark blue glass, the middle sits 2.4 m back and is a little lower, silver bands with a light line under each, seven floors over a 6 m lobby. Lit windows are where the picture has them, only light behind the glass, no furniture shapes (Maaz's wish).
- **Passage:** stone piers, bronze frames, marble, tall lit windows, ceiling with light lines and small lamps, four small plants behind the line of the frames.
- **Two lobbies, real furniture:** warm core with lifts, slat wall, reception desk, sofas, plants. Open frames without a pane on the street sides, the back and towards the passage.
- **Differs from the list, after the picture (owner, please decide):** the light lines are warm gold, not silver-blue: for silver-blue give `Trim_Light` 120, 165, 200. The back has lobby glass like the front, not stone, because the road comes out there.
- **Parts:** `Body` 3,032 triangles (PreciseConvexDecomposition), `Rooms` 1,214, `Trim_Light` 703 (Neon, warm gold 255, 189, 107). Total 4,949 of 5,000. Only `Body` has collision.
- **Test at import:** drive a car through the passage. The lobby frames have no panes, so players may get in between the bars; if that is not wanted, put invisible blocks behind them (each wing: x 6.4 to 16.4 m, y -8 to 8 m, 5.4 m high).
- **Textures:** `Mid_Sheet` is the same file as in `Mid_Round` and `Mid_Step`, `Room_Sheet` the same as in the Ginmon buildings. Upload each once. `Mid_Gate_Palette` is not needed.
- **Glow, by hand at import** (not in `studio.json`): `EmissiveMaskContent` = `Mid_Sheet_Emissive`, tint **255, 255, 255**, and `Room_Sheet_Emissive`, tint 255, 214, 158. Start with strength 0.4 by day and 1 at night.
- Checks passed, not tested in Roblox or on a phone.

# Mid_SkyTower
Midtown sky tower after Maaz's picture. 24.08 x 24.08 x 100.80 m = 86 x 86 x 360 studs, front -Y, pivot at the foot in the middle, one variant.
- **Look:** round shaft of dark blue glass, 20.2 m across, 18 floors of 4.55 m over a 6 m lobby, 40 windows round every floor, thin silver line at each floor, four pale columns where the sky shows in the glass. Lit windows after the picture's four side views, only light behind the glass, no furniture shapes (Maaz's wish).
- **Top:** wide viewing deck with warm light, open terrace with a glass railing, upper ring, helipad with ring, H (the usual helipad mark) and 18 lamps. No helicopter. Deck and railing glass is painted, not see-through; no rooms up there.
- **Lobby, real furniture:** warm core with lifts, marble and slats, reception desk, sofas, tables, eight plants, ring lamp; bronze frames without a pane, four stone piers with warm light strips, double door in the middle of the front. Stone and a service door at the back behind the lifts, frames on the rest.
- **Differs from the list (owner, please decide):** the light lines are warm gold after the picture, as in `Mid_Gate`: for silver-blue give `Trim_Light` 120, 165, 200. Collision of `Body` is **Hull, not Box**: a box would be an invisible wall up to 7 m in front of the round glass.
- **Parts:** `Body` 5,254 triangles (Hull), `Rooms` 1,188, `Trim_Light` 338 (Neon, warm gold 255, 189, 107), `Helipad_Light` 216 (Neon, 255, 209, 140). Total 6,996 of 7,000. Only `Body` has collision, so players can't walk in.
- **Textures:** `Mid_Sheet` is the same file as in the other Midtown towers, `Room_Sheet` the same as in the Ginmon buildings. Upload each once. `Mid_SkyTower_Palette` is not needed.
- **Glow, by hand at import** (not in `studio.json`): `EmissiveMaskContent` = `Mid_Sheet_Emissive`, tint **255, 255, 255**, and `Room_Sheet_Emissive`, tint 255, 214, 158. Start with strength 0.4 by day and 1 at night.
- Checks passed, not tested in Roblox or on a phone.

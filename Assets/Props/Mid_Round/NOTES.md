# Mid_Round
Midtown round tower after Maaz's picture. 15.68 x 15.68 x 50.40 m = 56 x 56 x 180 studs, front -Y, pivot at the foot in the middle of the footprint, one variant.
- **Look:** dark blue glass with round corners, thin silver lines at the floors, a silver ring with a hidden light line at every fourth floor, silver canopy band, lobby 6 m high, then 12 floors of 3.6 m.
- **Lit windows** are only light behind the glass, warm cream and some silver-blue, no furniture shapes (Maaz's wish). About a third are lit.
- **Lobby, real furniture:** reception desk, slat wall, four lift doors, sofas, tables, plants, ring lamp. Open frames on the front and both sides without a pane, like the Ginmon buildings; stone and a service door at the back. Players look in, they can't walk in.
- **Parts:** `Body` 2,090 triangles (box collision), `Rooms` 1,112, `Trim_Light` 214 (Neon 120, 165, 200). Total 3,416 of 3,500. Only `Body` has collision.
- **Textures:** `Mid_Sheet` is new and shared by all Midtown towers (`_Midtown/midtown.py`); `Room_Sheet` has the same pixels as in `Gin_Flagship`. Upload each once. `Mid_Round_Palette` is not needed.
- **Glow, by hand at import** (not in `studio.json`): `EmissiveMaskContent` = `Mid_Sheet_Emissive`, tint **255, 255, 255** (a warm tint would turn the blue windows yellow), and `Room_Sheet_Emissive`, tint 255, 214, 158. Start with strength 0.4 by day and 1 at night.
- `Mid_Round_B` with paler glass is not made; the pale glass strip (`floor_pale`) is already in `Mid_Sheet`.
- Checks passed, not tested in Roblox or on a phone.

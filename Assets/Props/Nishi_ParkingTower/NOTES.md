# Nishi_ParkingTower
Automatic parking tower after Maaz's picture (`NISHI_BUILDINGS.md` row 9). 9.52 x 9.52 x 30.80 m = 34 x 34 x 110 studs with its ground slab, front -Y, pivot at the foot in the middle.
- **Colour: use `Nishi_Sheet_Tower_Blue` as `ColorMap` on `Body`.** That is the approved blue-grey look. With the plain `Nishi_Sheet` the tower is grey (the factory's own preview shows that); fine as a second look. Normal and roughness maps stay the same.
- **Window strip:** eight platforms, seven invented cars (real shapes), one lamp each, warm walls. No glass pane, only bars.
- **Writing on the sign:** the list wants blank signs. Maaz asked for "parking" in katakana. A general word, no name. For a blank sign set `WORD = ()` in `build.py`. All copies show the same sign.
- **Differs from the picture:** much slimmer and taller (the list's size), window strip a little wider, so that the cars fit.
- **Parts:** `Body` 2,307 triangles, `Lamps` 136 (Neon 255, 200, 125, no collision). Total 2,443 of 2,500.
- **Collision is one box** (the list's rule), as wide as the ground slab: players and cars stop 1.26 m in front of the walls.
- **Glow, by hand at import** (not in `studio.json`): `EmissiveMaskContent` = `Nishi_Sheet_Emissive`, tint 255, 255, 255 on `Body`. Start with strength 0.4 by day and 1 at night.
- **Textures:** `Nishi_Sheet` has three new cells (cars); same file in `Nishi_Garage_B`, `Nishi_House`, `Nishi_CarWash`, `Nishi_TyreShop`. Upload this newest copy once. `Nishi_ParkingTower_Palette` is not needed.
- Checks passed, not tested in Roblox or on a phone.

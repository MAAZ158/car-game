# Nishi_House
Narrow three-floor Tokyo house after Maaz's picture (`NISHI_BUILDINGS.md` row 3). 6.16 x 8.96 x 9.24 m = 22 x 32 x 33 studs with its ground slab, front -Y, pivot at the foot in the middle.
- **V1:** the picture: garage space on the left, entrance on the right, balcony on the first upper floor. **V2:** other front, same size: mirrored, balcony on the top floor, wide window below it. Sides, back and roof are nearly the same.
- **Three colours for each front:** `Nishi_Sheet` (cream), `Nishi_Sheet_House_Grey`, `Nishi_Sheet_House_Brown` as `ColorMap` on `Body`. So six looks for about 45 houses.
- **Windows:** only light and curtains, no furniture.
- **Collision is one box** (the list's rule): the garage space looks open, but cars and players stop at the front. **For the owner:** should a car be able to park inside? Then `Body` needs a precise shape.
- **Differs from the picture:** fewer railing bars and pipes, eight-sided fans, because of the triangle limit.
- **Parts:** `Body` 1,187 / 1,189 triangles, `Lamps` 8 (the lamp at the door, Neon 255, 200, 125). Total 1,195 / 1,197 of 1,200, nothing can be added. The balcony lamp is a glowing colour of the sheet in `Body`.
- **Glow, by hand at import** (not in `studio.json`): `EmissiveMaskContent` = `Nishi_Sheet_Emissive`, tint 255, 255, 255 on `Body`. Start with strength 0.4 by day and 1 at night.
- **Textures:** `Nishi_Sheet` is the same file as in `Nishi_Garage_B`. Upload it once. `Nishi_House_Palette` is not needed.
- Checks passed, not tested in Roblox or on a phone.

# Nishi_FoodTruck
Food truck after Maaz's picture (`NISHI_BUILDINGS.md` row 11), then made more colourful with neon at Maaz's wish. 5.88 x 2.24 x 3.08 m = 21 x 8 x 11 studs, front (serving side) -Y, cab at +X, pivot at the foot in the middle. Invented model.
- **Colour: use `Nishi_Sheet_Truck_Red`, `_Yellow` or `_Blue` as `ColorMap` on `Body`.** With the plain `Nishi_Sheet` the truck is off-white (the factory's own preview shows that). Normal, roughness and metal maps stay the same.
- **Differs from the list, all Maaz's wish:** neon colours, and writing: "food truck" in katakana as graffiti. General words, no name.
- **Calmer truck:** leave out `Neon_Pink`, `Neon_Cyan`, `Neon_Yellow` and `Graffiti`; nothing is missing behind them. (The awning bar and the front edge of the counter are neon parts too: instead of leaving those two out, give them a plain material.) Windscreen frames, grille and coloured bulbs are glowing cells of the sheet in `Body`.
- **`Graffiti` = all painted art** (letters, stripes, cab, rear, hood), one picture with alpha: `AlphaMode` Transparency, no collision. Switch `CastShadow` off on it. It lies 6 to 8 mm in front of the walls: look from far away whether it flickers.
- **Glow, by hand at import** (not in `studio.json`): `EmissiveMaskContent` = `Nishi_Sheet_Emissive` on `Body` and `Nishi_FoodTruck_Graffiti_Emissive` on `Graffiti`, tint 255, 255, 255. Start with strength 0.4 by day and 1 at night.
- **Real light:** neon does not light the street. If wanted: one warm PointLight in the hatch, one weak cyan one under the truck; few of them, for phones.
- **Differs from the picture:** the list's width of 2.24 m includes the awning, so the van is slimmer and the mirrors sit closer; two support legs at the rear keep the pivot in the middle; simpler kitchen.
- **Parts:** `Body` 1,782 triangles, `Graffiti` 16, `Lamps` 64, `Neon_Pink` 54, `Neon_Cyan` 70, `Neon_Yellow` 12. Total 1,998 of 2,000, nothing can be added. Only `Body` has collision: one box (the list's rule), it includes the awning.
- **Textures:** `Nishi_Sheet` has five new cells; same file in `Nishi_Garage_B`, `Nishi_House`, `Nishi_CarWash`, `Nishi_TyreShop`, `Nishi_ParkingTower`. Upload this newest copy once. The art is drawn by `graffiti.py`. `Nishi_FoodTruck_Palette` is not needed.
- Checks passed, not tested in Roblox or on a phone.

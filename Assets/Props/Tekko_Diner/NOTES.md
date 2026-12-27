# Tekko_Diner
Tekko Yard truckers' diner after Maaz's picture (`TEKKO_BUILDINGS.md` row 16). 19.60 x 8.40 x 11.80 m = 70 x 30 x 42 studs with the sign, front -Y (glass front, door), pivot at the foot in the middle, one variant.
- **Look:** cream walls with red stripes, faded red metal roof with raised seams, glass front with warm light under the roof edge, two fan units and a chimney on the roof, rain pipes, back door with a lamp, two small back windows. Lit sign on a pole at the left end, turned 45 degrees to the street, red lamp on top.
- **Room:** four window booths, a fifth table at the right side window, chequered floor, counter with seven stools, kitchen with two stoves, steel hood, fridge, shelves, door to the store.
- **Differs from the list, for the owner to know:**
  - **Writing on the sign:** the list wants a blank sign and no lettering. Maaz asked for the Japanese word for "diner" in katakana, on both sides. A general word, no name. To take it out, delete the block "diner in katakana" in `build.py`.
  - **Height:** the roof ridge is at 5.32 m. The two fan units (6.12 m) and the chimney (6.36 m) stand above it, as in the picture.
- **Differs from the picture:** less deep (the list's size), walls and roof cleaner.
- **Door:** the two leaves are in `Rooms`, so they look closed but players walk through. `build.py` stops if anything solid stands in the door.
- **Windows:** open frames without glass, the list has no glass part. Players could jump in over the sill.
- **Parts:** `Body` 1,826 triangles (Precise), `Rooms` 3,067 (no collision), `Lamps` 102 (Neon 255, 200, 125). Total 4,995 of 5,000, nothing can be added. The red lamp, the sign lamps and the back lamp are glowing colours of the sheet in `Body`.
- **Collision:** walls, floor, steps, roof and sign are solid; furniture is not. **Test at import:** walk through the door. If the Precise shape closes it, turn off the collision of `Body` and use invisible blocks for the walls.
- **Glow, by hand at import** (not in `studio.json`): `EmissiveMaskContent` = `Tekko_Sheet_Emissive`, tint 255, 255, 255 on `Body`; `Room_Sheet_Emissive`, tint 255, 214, 158 on `Rooms`. Start with strength 0.4 by day and 1 at night.
- **Textures:** `Tekko_Sheet` and `Room_Sheet` are the same files as in the other models. Upload them once. `Tekko_Diner_Palette` is not needed.
- Checks passed, not tested in Roblox or on a phone.

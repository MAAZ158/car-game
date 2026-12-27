# Kita_Salon
Hair salon in an old wooden house after Maaz's picture (`KITA_BUILDINGS.md` row 6). 9.52 x 7.84 x 6.16 m = 34 x 28 x 22 studs, front (shop window) -Y, pivot at the foot in the middle.
- **Differs from the list, Maaz's wish:** the hanging sign says "Nasreen parlour" in katakana. The list wants blank signs. **Blank again:** in `build.py` leave out the line with `KANA` and the strokes that follow it, then rebuild; nothing is missing behind the letters.
- **Parts:** `Body` 2,268 triangles (precise collision), `Rooms` 1,874 and `Lamps` 354 (Neon) without collision. Total 4,496 of 4,500, nothing can be added.
- **Glow, by hand at import** (not in `studio.json`): `EmissiveMaskContent` = `Kita_Sheet_Emissive` on `Body`, **tint 255, 235, 214, not the amber one of `Kita_Inn`:** it would turn the pink walls orange; the lit windows of this house are amber already. `Room_Sheet_Emissive` on `Rooms`, tint 255, 214, 158. Strength 0.4 by day, 1 at night. The tints are from Blender: check them in Roblox.
- **Real light:** the glow does not light the street. If wanted: one warm PointLight in the room.
- **Room:** doorway 1.46 m wide between the posts, 2.52 m high, floor 0.14 m above the foot; the open door leaf stands beside it. The furniture has no collision (the list's rule), so players walk through it.
- **Shop window without glass:** open frames over a 0.6 m high sill, players can jump in there too.
- **Differs from the picture:** flatter (the list's height), the upper floor most of all; wider doorway (the list's 1.40 m); fewer small things in the room.
- **Textures:** `Kita_Sheet` has 15 new cells and a row of upright boards (`siding`); same file in `Kita_Inn`. Upload this newest copy once. `Kita_Salon_Palette` is not needed.
- Checks passed, not tested in Roblox or on a phone.

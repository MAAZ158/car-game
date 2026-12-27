# Kita_TeaHouse
Low tea house after Maaz's picture (`KITA_BUILDINGS.md` row 10). 11.76 x 8.40 x 5.04 m = 42 x 30 x 18 studs, front (steps) -Y, pivot at the foot in the middle.
- **Parts:** `Body` 2,031 triangles (precise collision), `Rooms` 1,326 (none), `Lamps` 86 (Neon, none). Total 3,443 of 3,500.
- **Room:** 8.0 x 4.6 m, floor 0.28 m above the foot. Front opening 2.80 m wide, side door on the right 1.42 m wide, both 2.52 m high. The front lantern hangs over the veranda, its lowest point is 2.07 m above the deck (a player is 1.46 m).
- **Collision:** walls, veranda, railing, steps, and hidden cores in the tables, the alcove and the cabinet. Cushions, kettles, shelves and lamp can be walked through. The hearth is flat, a player walks over it.
- **Night:** six paper lanterns in `Body` (front, back, four corners), the round lamp in `Rooms`.
  - **Glow, by hand at import** (not in `studio.json`): `EmissiveMaskContent` = `Kita_Sheet_Emissive` on `Body`, strength 0.35 by day, 1.3 at night; `Kita_Tea_Sheet_Emissive` on `Rooms`, strength 0.75 by day, 1.1 at night; tint 255, 230, 194 on both.
  - **Real lights, by hand at import:** the pictures use point lights that are not in the FBX; without them the walls and the ground stay dark. Places in metres (x, y, z) of the Blender file, colour 255, 215, 162 outside, 255, 231, 197 inside, no shadows:
    - front: (-0.1, -3.3, 2.15), (-0.1, -4.9, 2.3), (+-2.9, -3.4, 2.5)
    - corners: (+-4.95, -3.02, 2.25), (+-4.95, 3.42, 2.25); back (0.05, 3.5, 2.2); sides (+-5.2, 0.2, 2.4)
    - room: (-0.1, 0.2, 1.95), (+-2.4, 0, 2.5) with the right one at y 0.6
  - That is 14 lights. For phones start with three: (-0.1, -3.3, 2.15), (0.05, 3.5, 2.2) and (-0.1, 0.2, 1.95), with a larger range. Range and brightness have to be set in Roblox.
- **Differs from the picture:** the deck is lower and the steps are flatter (floor limit 0.28 m); the steps stick out less (8.40 m depth with everything); higher walls (doors 2.52 m); the two openings at the back only look open, the alcove and the shelves stand behind them; small lanterns at the corners and the back, for the night; no pond.
- **Textures:** `Kita_Sheet` is unchanged, the same file as in `Kita_BathHouse`, upload it once. The room has its own `Kita_Tea_Sheet` (`tea_sheet.py`): one more sheet to upload. `Kita_TeaHouse_Palette` is not needed.
- Checks passed, not tested in Roblox or on a phone.

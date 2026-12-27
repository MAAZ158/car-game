# Kita_BathHouse
Old public bath after Maaz's picture (`KITA_BUILDINGS.md` row 8). 16.24 x 16.80 x 21.00 m = 58 x 60 x 75 studs, house 9.52 m high without the chimney, front (entrance) -Y, pivot at the foot in the middle.
- **Parts:** `Body` 2,997 triangles (precise collision), `Rooms` 3,822 (none), `Lamps` 168 (Neon, none). Total 6,987 of 7,000.
- **Room:** open entrance 2.84 m wide, 2.55 m high, floor 0.24 m above the foot. Shoe lockers on both sides, clothes lockers with four open doors and a bench, nine washing places (sunk basin, hot and cold tap, mirror, shelf, shower, stool), a big tiled bath, a second bath under the painted hill. Maaz asked for detailed sinks, lockers and tub.
- **Collision:** walls, floor and the rims of both baths. Sinks, lockers, stools and the posts in the room can be walked through; the water too, a player stands on the floor in it.
- **Night (Maaz wants it well lit):** 12 paper lanterns, in `Body`: 2 at the entrance, 4 on the front eaves, 2 on each side, 2 at the back.
  - **Glow, by hand at import** (not in `studio.json`): `EmissiveMaskContent` = `Kita_Sheet_Emissive` on `Body`, tint 255, 235, 214, strength 0.4 by day, 1.5 at night; `Kita_Bath_Sheet_Emissive` on `Rooms`, tint 255, 230, 194, strength 0.4 by day, 1 at night.
  - **Real lights, by hand at import:** the pictures use point lights that are not in the FBX; without them the walls and the ground stay dark. Places in metres (x, y, z) of the Blender file, colour 255, 215, 162 outside, 255, 236, 209 inside, no shadows:
    - entrance: (+-2.96, -7.68, 2.7), (0, -8.9, 3.2), (0, -6.1, 2.7)
    - eaves: (+-4.75, -6.5, 4.5), (+-6.4, -6.5, 4.5), (+-8.0, -2.96, 4.5), (+-8.0, 1.76, 4.5)
    - back: (-0.68, 8.6, 2.8), (-5.02, 7.8, 2.5)
    - room: (0, -2.5, 4.6), (0, 1.6, 4.6), (+-4.6, -3, 3.3), (+-4.6, 1.5, 3.3)
  - That is 20 lights. For phones start with five: (0, -8.9, 3.2), one in the middle of each side, (-0.68, 8.6, 2.8) and (0, -0.5, 4.6), with a larger range. Range and brightness have to be set in Roblox.
- **Differs from the picture:** taller chimney and the list's sizes; a clearer painted hill; more blue-green tiles; lanterns (not in the picture, for the night); no steam or light rays.
- **Textures:** `Kita_Sheet` has two new cells (`frost` = lit amber pane, `verdigris`), same file in `Kita_Inn`, `Kita_Salon` and `Kita_FireTower`; upload this newest copy once, 33 small cells are free. The room has its own `Kita_Bath_Sheet` (`bath_sheet.py`: tiles, water, painted hill, lockers), as the shared sheet has no space for it: one more sheet to upload. `Kita_BathHouse_Palette` is not needed.
- Checks passed, not tested in Roblox or on a phone.

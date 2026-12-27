# Kita_MusicHall
Live music hall in an old storehouse after Maaz's picture (`KITA_BUILDINGS.md` row 9). 23.52 x 21.28 x 10.08 m = 84 x 76 x 36 studs, front (entrance) -Y, pivot at the foot in the middle.
- **Parts:** `Body` 2,496 triangles (precise collision), `Rooms` 4,046 (none), `Lamps` 1,166 (Neon, none). Total 7,708 of 8,000.
- **Room:** open steel doors, 3.30 m wide and 2.81 m high, floor 0.25 m above the foot. Stage 0.84 m high with steps at the left (0.21 m each), drums, amps, speakers, microphone, guitar, light truss; open floor; mixing desk; bar with five stools, taps and bottle shelves.
- **Collision:** walls, floor, stage, steps, bar counter and back counter. Stools, desk, cases, speakers and drums can be walked through.
- **Posters, sign, lit windows and the pools of lamp light on the outer bricks are in `Rooms`,** because they glow strongly and `Body` only weakly. Don't leave `Rooms` out when the hall is seen from far away.
- **Night (Maaz wants the Kita buildings well lit):**
  - **Glow, by hand at import** (not in `studio.json`): `EmissiveMaskContent` = `Kita_Hall_Sheet_Emissive` on both parts, tint 255, 243, 225. `Body` strength 0.08 by day, 0.18 at night; `Rooms` 0.9 by day, 1.25 at night.
  - **Real lights, by hand at import:** the pictures use point lights that are not in the FBX. Places in metres (x, y, z) of the Blender file, colour 255, 215, 162 outside, 255, 231, 196 inside, no shadows:
    - front: (+-5.875, -8.1, 2.9), (+-8.125, -8.1, 2.9), (0, -10.6, 3.5), (+-3.2, -10.6, 3.5), (0, -8.6, 3.3), (0, -9.6, 7.2) for the sign
    - left: (-10.95, -4.55 / 1.7 / 6.45, 2.9); right: (10.95, -4.55 / 1.7, 2.9); back: (+-2.625, 9.75, 2.9), (+-8.125, 9.75, 2.9)
    - room: (0, -3.6, 5.2), (0, 1.4, 5.0), (7.0, +-1.6, 2.5) bar, (+-3.0, 5.0, 4.4) stage, (-7.2, -1.5, 3.6) desk
  - That is 25 lights. For phones start with five: (0, -10.6, 3.5), one in the middle of each side, (0, 9.75, 2.9) and (0, 0, 5.0), with a larger range. Range and brightness have to be set in Roblox.
- **Differs from the picture:** wider and lower (the list's size), doors and things at player size; extra lamps on the sides and the back, lit back windows, six lamps over the bar; a microphone and a guitar added; the light rays are painted on the curtain only.
- **Differs from the list:** red and green stage lights next to the warm ones, as in the picture. For warm ones only: change the colours of the light cones and `spot_red`, `spot_green` in `hall_sheet.py`.
- **Textures:** own `Kita_Hall_Sheet` for both parts (`hall_sheet.py`: corrugated metal, boards, dark brick, concrete, stage gear), because the shared `Kita_Sheet` has no space for these; it does not use `Kita_Sheet` at all. `Kita_MusicHall_Palette` is not needed.
- Checks passed, not tested in Roblox or on a phone.

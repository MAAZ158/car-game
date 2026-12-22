# Kiri_GrandTemple

Large three-storey red temple with black tiled roofs, after Maaz's photos.

- **Size:** 108.9 x 82.2 x 74.6 studs, front -Y. **Triangles:** 14,969 of 15,000.
- **Spot (picked by Maaz):** the biggest temple court, `temples[0]` in `kirigaoka_buildings.json`: middle at (2601.5, -1901), 124 studs free all round, so no house has to move. It is a third model beside `Kiri_TempleHall` and `Kiri_Pagoda`; on this court it would stand in place of the white hall.
- **Ground:** the court falls about 24 studs from the houses in the north to those in the south, so roughly 7 studs under the temple. It needs a level terrace of about 115 x 90 studs. Suggested front: south, towards the lower street.
- **Parts:** `Body` (precise: platform, stairs, veranda, ground floor; players can walk up the front and both side stairs and all the way round), `Roofs` (hull: everything from the lowest eave up), `Windows` (neon). No rooms inside, the doors don't open.
- The left side is not in the photos; it mirrors the right side. No lettering, no crest: the round emblem on the gable is a plain board.
- **Night:** tag `Windows` with `StreetLight` and set the Color3 attribute `NeonColor` to 255, 214, 148. Real lights, warm (255, 184, 107), shadows off (metres from the middle, x to the side, y negative = front, height):

| Light | Where | Settings |
|---|---|---|
| 5 under the front and back eaves | x -6 and 6, y -9.2 and 9.2; and 0, -9.9; height 5.3 | PointLight, Range 30 |
| 4 under the side roofs | x -11.3 and 11.3, y -4.5 and 4.5, height 5.3 | PointLight, Range 24 |
| 8 on the ground, aimed at the middle roof | x -9 and 9, y -17 and 17; x -20 and 20, y -6 and 6; height 0.4 | SpotLight, Angle 75, Range 60 |
| 4 on the lowest roof, aimed at the top roof | x -6.2 and 6.2, y -7.2 and 7.2, height 9.2 | SpotLight, Angle 75, Range 40 |

- Not tested in Roblox yet (scale, walking up the stairs, SurfaceAppearance, glow).
- **Before importing:** ask the open questions in `Assets/Props/ASK_BEFORE_IMPORT.md`.

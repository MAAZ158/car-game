# Gin_Theatre
Ginmon theatre after Maaz's picture, made with the kit `_Building/building.py`. 36.40 x 25.20 x 16.80 m = 130 x 90 x 60 studs, front -Y, pivot at the foot in the middle of the footprint.
- **Look:** eight marble steps to a podium 1.8 m high, porch with eight marble columns with bronze bands under a deep roof edge, glowing panels at both front corners. The picture has six columns; the list size is wider, so there are eight.
- **Rooms, real furniture:** three open floors over the whole width: cream and cognac sofas, blue armchairs, plants, wood slats, art, a chandelier in the middle and small ones beside it; reception desk on the ground floor. The room theme `foyer` is in this `build.py`, the kit is unchanged.
- **Sides and back:** plain marble, one variant.
- **Parts:** `Body` 3,006 triangles (box collision), `Panels` 24, `Rooms` 3,900, `Trim_Light` 376 (Neon 200, 120, 70). Total 7,306 of 8,000. Only `Body` has collision.
- **Collision, for the owner to decide:** the box from the list covers the porch and the steps too, so players stop at the lowest step. To let them walk up, set `Body` to precise collision at import (it stands only once on the map).
- `Rooms` may be left out or streamed out far away.
- **Glow, by hand at import** (not in `studio.json`): `EmissiveMaskContent` = `Gin_Sheet_Emissive`, `Room_Sheet_Emissive`, `Deal_LightPanel_Emissive`. Start with strength 0.4 by day and 1 at night, tint 255, 214, 158.
- **Textures** have the same pixels as in `Gin_Flagship`, upload once. `Gin_Theatre_Palette` is not needed.
- The columns stay dark at night without map lamps; a few warm lamps under the porch would help.
- Checks passed, not tested in Roblox or on a phone.

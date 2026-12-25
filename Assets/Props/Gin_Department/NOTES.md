# Gin_Department
Ginmon department store after Maaz's picture. 36.40 x 19.60 x 22.40 m = 130 x 70 x 80 studs, front -Y, pivot at the foot in the middle of the footprint, one variant.
- **Look:** three tall glowing panels with cream marble between them, rounded glass corners on both sides over the whole height with a small stepped top, bronze canopy band with a light line.
- **Own shell:** the kit's walls are straight, so this `build.py` makes the outside itself, the same way as `Gin_Hotel`; sheets, furniture and export come from `_Building/building.py`, which is unchanged.
- **Rooms, real furniture:** one shop hall over the whole width with bag tables, shelves, plants, reception desk and ring lamp; in the round corners upstairs bag shop, dining room, bag shop, lounge. Windows are open frames without a pane. Players look in, they can't walk in.
- **Sides and back:** marble with bronze joints; the front part of both sides has glass and a glowing strip.
- **Parts:** `Body` 1,988 triangles (box collision), `Panels` 38, `Rooms` 5,112, `Trim_Light` 782 (Neon 200, 120, 70). Total 7,920 of 10,000. Only `Body` has collision.
- `Rooms` may be left out or streamed out far away; it is almost two thirds of the triangles.
- **Glow, by hand at import** (not in `studio.json`): `EmissiveMaskContent` = `Gin_Sheet_Emissive`, `Room_Sheet_Emissive`, `Deal_LightPanel_Emissive`. Start with strength 0.4 by day and 1 at night, tint 255, 214, 158.
- **Textures** have the same pixels as in `Gin_Flagship`, upload once. `Gin_Department_Palette` is not needed.
- Checks passed, not tested in Roblox or on a phone.

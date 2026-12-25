# Gin_Hotel
Ginmon hotel after Maaz's picture. 56.00 x 22.40 x 29.10 m = 200 x 80 x 104 studs, front -Y, pivot at the foot in the middle of the footprint, one variant.
- **Look:** two glass wings with rounded corners and five balcony floors, tall glowing panel in the middle with a narrow one on each side, small rounded top, curved bronze canopy that swings out over the entrance, light line on every floor.
- **Own shell:** the kit's walls are straight, so this `build.py` makes the outside itself; sheets, furniture and export come from `_Building/building.py`, which is unchanged.
- **Rooms, real furniture:** lobby with reception desk, ring lamp, sofas and plants; two lounge groups in each ground floor wing; upstairs a lounge and a bedroom in each wing on every floor, swapped from floor to floor. Windows are open frames without a pane. Players look in, they can't walk in.
- **Sides and back:** marble with bronze joints; the front part of both sides has glass and a glowing strip.
- **Parts:** `Body` 3,360 triangles (box collision), `Panels` 56, `Rooms` 7,422, `Trim_Light` 774 (Neon 200, 120, 70). Total 11,612 of 12,000. Only `Body` has collision.
- `Rooms` may be left out or streamed out far away; it is almost two thirds of the triangles.
- **Glow, by hand at import** (not in `studio.json`): `EmissiveMaskContent` = `Gin_Sheet_Emissive`, `Room_Sheet_Emissive`, `Deal_LightPanel_Emissive`. Start with strength 0.4 by day and 1 at night, tint 255, 214, 158.
- **Textures** have the same pixels as in `Gin_Flagship`, upload once. `Gin_Hotel_Palette` is not needed.
- Checks passed, not tested in Roblox or on a phone.

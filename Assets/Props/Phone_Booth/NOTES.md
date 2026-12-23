# Phone_Booth

Classic phone booth after Maaz's five pictures, in red, black and brown: clear glass on three sides, closed back with a pay phone on it, curved roof, a lit "TELEPHONE" sign on every side.

- **Size:** 3.6 x 3.6 x 8.9 studs, door (front) -Y, pivot in the middle of the foot. Put the closed back to a wall. **Triangles:** 607 of 800.
- **Colours:** one mesh. `Phone_Booth.png` is red; for the others swap `Body`'s ColorMap for `Phone_Booth_Black.png` or `Phone_Booth_Brown.png` (`ColorMapVersions` in studio.json). Normal and roughness maps stay the same.
- **Parts:** `Body` (box collision: scenery, the door does not open), `Glass` (the panes and the letters of the signs), `Light` (warm Neon: the four signs and the ceiling lamp, with a PointLight, range 16).
- **Glass must stay clear (Maaz's wish: the phone inside has to be seen):** the see-through part is in the alpha of `Phone_Booth_Glass.png`, so `Glass` needs its SurfaceAppearance with AlphaMode `Transparency`, and DoubleSided on. Leave the part's own Transparency at 0, or the letters fade too. Turn `CastShadow` **off** on `Glass` (studio.json says on), so it does not darken the inside. Check it in the game from all three sides.
- **Night:** for the day/night switch tag `Light` `StreetLight` and set the Color3 attribute `NeonColor` (255, 230, 184).
- **Emblem:** a plain cherry blossom, not the royal crown of the pictures (no real emblems).
- `lettering.png` is only for the build; `*_Palette*.png` is not needed in Roblox.
- Not tested in Roblox yet (scale, see-through glass, glow, light).
- **Before importing:** ask the open questions in `Assets/Props/ASK_BEFORE_IMPORT.md`.

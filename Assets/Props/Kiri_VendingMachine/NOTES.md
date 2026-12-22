# Kiri_VendingMachine

Snack vending machine with a lit sign, in yellow, light blue and pink. Plain sides and back, detailed front.

- **Size:** 4.5 x 2.6 x 7.8 studs (scale: 1 stud = 0.28 m; import with `ScaleTo(1/0.28)` if it arrives as 1 m = 1 stud).
- **Triangles:** 496 of 800. **Parts:** Body, Light, Mark (the sign's writing and pictures, see-through, 8 mm in front of the glowing face).
- **Colours:** one mesh. `Kiri_Vending.png` is yellow; for the others swap `Body`'s ColorMap for `Kiri_Vending_Blue.png` or `Kiri_Vending_Pink.png` (`ColorMapVersions` in studio.json). Normal and roughness maps stay the same.
- **Glow:** `Light` stays untextured (Neon) and carries a PointLight, range 14. On day and night: no `StreetLight` tag. To switch it with the street lamps, add that tag and a Color3 attribute `NeonColor` on `Light`.
- **Writing:** the sign says "vending machine" in Japanese, a general word, not a brand (Maaz's request). It comes from `lettering.png`. The snacks are made up.
- `*_Palette*.png` is not needed in Roblox. Uses the `Faces` helpers in `../_KiriLamps/kit.py`.
- Not tested in Roblox yet (scale, facing, glow, SurfaceAppearance).
- **Before importing:** ask the open questions in `Assets/Props/ASK_BEFORE_IMPORT.md`.

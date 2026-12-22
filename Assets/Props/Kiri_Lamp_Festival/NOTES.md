# Kiri_Lamp_Festival

Tall red festival pole with strings of paper lanterns and a glowing foot, a few special spots.

- **Size:** 5.5 x 1.6 x 17.9 studs (scale: 1 stud = 0.28 m; import with `ScaleTo(1/0.28)` if it arrives as 1 m = 1 stud).
- **Triangles:** 753 of 800. **Parts:** Body, Light.
- **Files:** `Export/*.fbx`, textures, `Export/studio.json` (per-part setup). `Kiri_Lamp_Sheet.png` and its normal and roughness maps are identical for all Kiri lamps: upload once, reuse the ids. `*_Palette*.png` is not needed in Roblox.
- **Glow:** `Light` stays untextured. For the day/night switch the game's `LightingController` needs the tag `StreetLight` and a Color3 attribute `NeonColor` on the `Light` part itself.
- Shared helpers and the texture generator: `../_KiriLamps/kit.py`.
- Not tested in Roblox yet (scale, facing, glow, SurfaceAppearance).

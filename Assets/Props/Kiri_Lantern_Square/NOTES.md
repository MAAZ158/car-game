# Kiri_Lantern_Square

Square wooden lantern with paper panes and a rope handle, shop fronts and gates; hangs or stands.

- **Size:** 2.0 x 2.0 x 2.9 studs (scale: 1 stud = 0.28 m; import with `ScaleTo(1/0.28)` if it arrives as 1 m = 1 stud).
- **Triangles:** 253 of 300. **Parts:** Body, Light.
- **Files:** `Export/*.fbx`, textures, `Export/studio.json` (per-part setup). `Kiri_Lamp_Sheet.png` and its normal and roughness maps are identical for all Kiri lamps: upload once, reuse the ids. `*_Palette*.png` is not needed in Roblox.
- **Glow:** `Light` stays untextured. For the day/night switch the game's `LightingController` needs the tag `StreetLight` and a Color3 attribute `NeonColor` on the `Light` part itself.
- **Origin** is at the bottom centre: to hang it, place it its full height below the hook.
- Shared helpers and the texture generator: `../_KiriLamps/kit.py`.
- Not tested in Roblox yet (scale, facing, glow, SurfaceAppearance).

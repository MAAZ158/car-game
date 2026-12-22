# Kiri_Lamp_Shrine

Worn red post lamp with a small curved gable roof, temple quarter and park paths; the _Brown sheet is the brown wood version.

- **Size:** 5.0 x 4.3 x 10.4 studs (scale: 1 stud = 0.28 m; import with `ScaleTo(1/0.28)` if it arrives as 1 m = 1 stud).
- **Triangles:** 545 of 600. **Parts:** Body, Light.
- **Files:** `Export/*.fbx`, textures, `Export/studio.json` (per-part setup). `Kiri_Lamp_Sheet.png` and its normal and roughness maps are identical for all Kiri lamps: upload once, reuse the ids. `*_Palette*.png` is not needed in Roblox.
- **Glow:** `Light` stays untextured. For the day/night switch the game's `LightingController` needs the tag `StreetLight` and a Color3 attribute `NeonColor` on the `Light` part itself.
- **Brown version:** swap the ColorMap for `Kiri_Lamp_Sheet_Brown.png`.
- Shared helpers and the texture generator: `../_KiriLamps/kit.py`.
- Not tested in Roblox yet (scale, facing, glow, SurfaceAppearance).

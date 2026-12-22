# Kiri_Lantern_Chochin

Round paper lantern, V1 tall, V2 large round; recolour Light: cream [1, 0.8, 0.52], white [1, 0.95, 0.86], red [0.85, 0.1, 0.06]; hang from the top of the handle.

- **Size:** 1.8 x 1.8 x 3.4 / 2.9 x 2.9 x 4.1 studs (scale: 1 stud = 0.28 m; import with `ScaleTo(1/0.28)` if it arrives as 1 m = 1 stud).
- **Triangles:** 300 of 300 per version. **Parts:** Body, Light, Mark.
- **Files:** `Export/*.fbx`, textures, `Export/studio.json` (per-part setup). `Kiri_Lamp_Sheet.png` and its normal and roughness maps are identical for all Kiri lamps: upload once, reuse the ids. `*_Palette*.png` is not needed in Roblox.
- **Glow:** `Light` stays untextured. For the day/night switch the game's `LightingController` needs the tag `StreetLight` and a Color3 attribute `NeonColor` on the `Light` part itself.
- **Colours (Light part, RGB):** cream 255, 204, 133; white 255, 242, 219; red 217, 26, 15.
- `Mark` is the see-through skin with rib lines and pictures: AlphaMode Transparency, CastShadow off.
- **Origin** is at the bottom centre: to hang it, place it its full height below the hook.
- Shared helpers and the texture generator: `../_KiriLamps/kit.py`.
- Not tested in Roblox yet (scale, facing, glow, SurfaceAppearance).

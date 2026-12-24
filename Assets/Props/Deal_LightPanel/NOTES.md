# Deal_LightPanel

Tall bronze wall panel lit from behind (`DEALERSHIP_INTERIOR.md`, model 5), after Maaz's picture. V1 is 4.90 m high (ground floor), V2 3.80 m (upper floors). Look approved by Maaz on 2026-12-24.

- **Size (studs):** V1 11.4 x 0.4 x 17.5, V2 11.4 x 0.4 x 13.6. Pivot at the bottom in the middle. Panels can stand side by side. **Triangles:** 28 each.
- **One part:** `Panel` (`box` collision). The holes are painted, not geometry.
- **The glow must be set by hand at import.** The importer does not know the glow picture: upload `Deal_LightPanel_Emissive.png` and set it as `EmissiveMaskContent` of the panel's SurfaceAppearance. Start with `EmissiveTint` 255, 214, 158 and `EmissiveStrength` about 1, then adjust it in the room: warm, not white. Without the glow the holes still look warm.
- The panel does not light the room: that needs lamps in the game.
- Textures: `Deal_LightPanel.png` with `_Normal`, `_Rough`, `_Metal` and `_Emissive` (1024). It does not use the shared `Deal_Sheet`. `Deal_LightPanel_Palette.png` is not needed.
- The pattern repeats every 2.395 m upwards (twice on V1).
- Not tested in Roblox or on a phone. The glow in the pictures is made in Blender.

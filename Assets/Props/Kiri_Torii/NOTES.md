# Kiri_Torii

Red torii gate with a curved tiled roof, after Maaz's photos, for the island of roundabout RB5.

- 34.0 x 8.2 x 24.5 studs, front -Y. Same width, height and leg positions (22 studs apart) as the four plain `Torii` parts `BuildJunctions.luau` puts there; only the roof is deeper (8.2 studs, was 4).
- **Placing (map Claude):** take out the four `Torii` parts and put this at the same spot, foot on the island top (the code's `base`), name plate towards Kagero Pass.
- **Parts:** `Body`, `precise` collider so players can walk through. Free opening 17.9 studs wide between the stone feet, 16.2 high under the crossbar.
- The name plate is blank: the photo has Japanese writing, but the handover asks for no readable words.
- Not the "temple gate" on the later list; that one still needs its size from the map Claude.
- **Triangles:** 2,056 of 2,500. **Files:** `Export/*.fbx`, three textures, `Export/studio.json`.
- Not tested in Roblox yet (scale, facing, SurfaceAppearance, walking through).
- **Before importing:** ask the open questions in `Assets/Props/ASK_BEFORE_IMPORT.md`.

## Night lighting (chosen by Maaz)
Positions in studs from the middle of the gate at ground level. Everything is the same left and right, so mirroring doesn't matter. "Front" is the name plate side.

| What | Left / right | Front / back | Height | Settings |
|---|---|---|---|---|
| 2 x `Kiri_Lantern_Chochin` V2, cream | 5.5 each side | on the centre line | bottom at 12.2 (handle touches the crossbar) | its own PointLight |
| 2 x `Kiri_Lamp_Shrine`, red | 20 each side | on the centre line, facing front | on the grass | its own PointLight |
| 4 x small spotlight part, sunk in the grass | 12 each side | 14 in front and 14 behind | 0.2 | SpotLight, aimed at the leg 10 studs up; colour 255, 200, 140; Angle 75, Range 40, Brightness about 3 |

- Spotlight parts: 1 x 0.4 x 1, dark, anchored, no collision. Tag them `StreetLight`: `LightingController` then switches the light on at night. No `NeonColor` attribute on them.
- `Shadows` off on all eight lights, for phones.
- The brightness values are a starting point; set them by eye in the game against `night.jpg`.
- Pictures: `Assets/Previews/2026-12-22_kiri-torii/night.jpg` and `night_from_behind.jpg`.

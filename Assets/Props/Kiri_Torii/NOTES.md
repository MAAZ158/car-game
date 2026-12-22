# Kiri_Torii

Red torii gate with a blue shingle roof, gold trim, four pillars and stone steps, after Maaz's second set of photos, for the island of roundabout RB5. It replaces the first gate (black tiled roof, two legs), which stays in the git history (commit `2423b26`).

- 34.3 x 16.1 x 33.7 studs, front -Y (the steps and the name board). As wide as the four plain `Torii` parts `BuildJunctions.luau` puts there, but about 9 studs taller, and the pillars stand 12.9 studs apart instead of 22.
- **Placing (map Claude):** take out the four `Torii` parts and put this at the same spot, foot on the island top (the code's `base`), front towards Kagero Pass. Then add the two lanterns from the table below.
- **Parts:** `Body`, `precise` collider so players can walk up the steps and through. Four steps of 0.85 studs; opening about 10 studs wide between the pillars and 13 high under the lower beam.
- **Lanterns:** the two on the plinths are their own prop, `Kiri_Lamp_Torii`, so they switch on at night like the other lamps and the gate stays under the 2,500 limit for gates. Both use the same sheet: upload it once.
- **Different from the photos:** the two back pillars reach the roof (in the photo they stop short of it); the small clouds and curls are painted on instead of carved; fewer plants; a painted tree on the name board as in the photo, so no readable words.
- **Triangles:** 2,472 of 2,500, plus 2 x 537 for the lanterns.
- Not tested in Roblox yet (scale, facing, SurfaceAppearance, walking up the steps).
- **Before importing:** ask the open questions in `Assets/Props/ASK_BEFORE_IMPORT.md`.

## Lanterns and night lighting
Positions in studs from the middle of the gate at ground level, the same left and right. "Front" is the side with the steps.

| What | Left / right | Front / back | Height | Settings |
|---|---|---|---|---|
| 2 x `Kiri_Lamp_Torii` | 11.36 each side | 3.21 in front, facing front | foot at 3.36, on the plinth | its own PointLight |
| 4 x small spotlight part, sunk in the grass | 10.4 each side | 13.9 in front and 13.9 behind | 0.2 | SpotLight aimed at 5.4 each side, 1.8 in front / behind, 20 up; colour 255, 200, 140; Angle 75, Range 40, Brightness about 4 |
| 1 x invisible part under the roof | middle | middle | 13.9 | PointLight, colour 255, 190, 120, Range 24, Brightness about 1 |

- Spotlight parts: 1 x 0.4 x 1, dark, anchored, no collision. Tag them and the invisible part `StreetLight`: `LightingController` then switches the light on at night. No `NeonColor` attribute on them.
- `Shadows` off on all seven lights, for phones. The brightness values are a starting point; set them by eye in the game.

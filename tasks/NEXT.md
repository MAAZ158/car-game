Task: driving-6
Branch: driving (exists on origin)
Status: READY

# Glossy paint, metallic sparkle, a soft shadow under the cars, and the brake lights

For the friend's PC, because it uploads 3 small pictures from his account. `driving-5` was very good, thank you, also for the reverse fix. The code is on `origin/driving-paint` (made from `driving` and the tail lights), compiled, never run in Studio. The owner approved the tail lights on his laptop: red only while braking or reversing. The look he wants: a dark night city, glossy paint with clear highlights, cars that sit firmly on the road.

**The owner's 11 keywords are the measure for everything here** (`Assets/Look/KEYWORDS.md` on `origin/driving-paint`); he calls them really important. This task covers 1 PBR textures, 2 emissive bloom, 5 clearcoat flake, 6 reflections and 8 shadows.

## Steps
1. Ask whether map work is running and the place is saved. Pull `driving`. If `CarLightsController` isn't in it, the owner hasn't pushed his lamp fix yet: go on anyway and say so in the report. Merge `origin/driving-paint` into `driving`. Backup of `ReplicatedStorage.CarModels` first.
2. CarGame_MapV2 (101347881120570) only, Rojo for that place. Ask your user before uploading `Assets/Look/Paint_Rough.png`, `Paint_Flake.png` and `Car_Shadow.png` (pictures, use the image ids). Fill them into `src/shared/LookAssets.luau`.
3. Edit mode: run `tools/GlossPaint.luau`. It must list 18 cars, none with 0 painted parts (Raiden 8 and Kitsune have a black tailgate that stays black).
4. `TestSave = true` locally, never committed. Playtest, same camera, before and after, day and night, with the Kaze RS, Oni R, Kitsune and Shiden; one dark and one white paint colour from the garage:

| Check | Target |
|---|---|
| Paint | Clear highlights that move with the car, colour still the one chosen in the garage, lines and black areas still there |
| Sparkle | Only from Sport up; fine, no visible squares or seams near the camera, no flicker while driving |
| Shadow under the car | Soft, no hard edge, stays under the car at top speed, follows a slope, fades in a jump, doesn't show on walls or flicker on the road |
| City with `EnvironmentSpecularScale` 1 | Glass and metal not too bright, no white glare (the owner is sensitive to harsh light) |
| Lamps | Dark while driving, red when braking, red and white when reversing |
| Frame rate at the Scramble with 8 cars near | At most 3 fps less than before |

5. Tune at most 2 rounds: the roughness in `Paint_Rough.png` (44 of 255; more = duller), leave out the sparkle map if it looks dirty, `DARK` in `CarShadowController`, `EnvironmentSpecularScale` (0.6 to 1). Fix plain bugs.
6. Pictures into `Assets/Previews/<date>_paint/`: 4 cars, before and after, day and night.
7. Ask your user whether to publish the place with the test save on, so the owner can look. Only on his yes, as in `driving-5`. Afterwards `TestSave` off, save, and **publish once more with it off** if he wants to end the test: the version online since `driving-5` still has the test save on.

## Limits
Don't touch the handling or drift numbers, car stats or the map. Don't merge into other branches. Stop after 40 minutes with what you have.

## Report
For each of the five keywords: visible in the picture, yes or no, and what is still missing. The table, the ids, what you changed; short entry in `PROGRESS.md`, commit with `[task driving-6]`, push `driving`.

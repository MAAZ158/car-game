Task: driving-6
Branch: driving (exists on origin)
Status: OWNER (the owner does this one on his own laptop; on any other PC there is no new task)


> **Update 30 Dec, after the first try:** local `rbxasset://` pictures don't load in Play, so skip that part. The 7 pictures are now uploaded from the owner's account. Take `src/shared/LookAssets.luau` from `origin/driving-motion` as it is (real image ids, may be committed). The merge, the backup and the reverse fix are already done on the laptop. Left to do: check in Play that `PaintRough`, `PaintFlake` and `CarShadow` load, run `tools/GlossPaint.luau`, then the before/after test with a fair frame rate check (same spot, 30 seconds, no errors in the Output). `EnvironmentSpecularScale` was already 1. Upload nothing.

# Glossy paint, metallic sparkle, reflections, a soft shadow under the cars

The code is on `origin/driving-paint`, compiled, never run in Studio. **The owner's 11 keywords are the measure for everything here** (`Assets/Look/KEYWORDS.md` on that branch); he calls them really important. This task covers 1 PBR textures, 2 emissive bloom, 5 clearcoat flake, 6 reflections and 8 shadows. The look he wants: a dark night city, glossy paint with clear highlights, cars that sit firmly on the road.

## Steps
1. Fetch, merge `origin/driving-paint` into `driving`. Local copy of the place (`game file.rbxl`), Rojo for that file only, never publish. Keep a copy of the file first.
2. **Pictures without an upload.** The owner's account may not upload: never try it. For the test, copy `Assets/Look/*.png` into a folder `carlook` inside Studio's own `content/textures` folder (under `%LOCALAPPDATA%\Roblox\Versions\`, the version that is running) and use `rbxasset://textures/carlook/<file>.png` as ids in `src/shared/LookAssets.luau`. **These ids are local: never commit them.** Check first with one part and one `SurfaceAppearance` that such a picture shows. If it doesn't, stop and tell the owner: his friend then uploads the pictures and sends the ids.
3. The local cars still lack the friend's reverse fix: in each car's `A-Chassis Interface.Drive` replace `_CGear==1 and _InBrake > 0 and _Velocity.Magnitude < 5` by `_InBrake > 0 and _Velocity.Magnitude < 5` (`PROGRESS.md`, driving-5).
4. Edit mode: run `tools/GlossPaint.luau`. It must list 18 cars, none with 0 painted parts.
5. Playtest, same camera, before and after, day and night, Kaze RS, Kitsune and Shiden, one dark and one white paint colour:

| Check | Target |
|---|---|
| Paint | Clear highlights that move with the car, colour still the one chosen in the garage, lines and black areas still there |
| Sparkle | Only from Sport up; fine, no visible squares or seams, no flicker while driving |
| Shadow under the car | Soft, stays under the car at top speed, follows a slope, fades in a jump, no flicker on the road |
| City with `EnvironmentSpecularScale` 1 | Glass and metal not too bright, no white glare (the owner is sensitive to harsh light) |
| Frame rate | At most 3 fps less than before |

6. Then show the owner, and tune with him: roughness (44 of 255 in `Paint_Rough.png`; more = duller), sparkle strength, `DARK` in `CarShadowController`, `EnvironmentSpecularScale` (0.6 to 1). Changed pictures go back into `Assets/Look/`.

## Limits
Don't touch the handling or drift numbers, car stats or the map. Before the owner looks, stop after 25 minutes with what you have.

## Report
For each of the five keywords: visible, yes or no, and what is still missing. What you changed. After the owner's approval: `PROGRESS.md`, commit with `[task driving-6]` (ids in `LookAssets` empty again), push `driving`.

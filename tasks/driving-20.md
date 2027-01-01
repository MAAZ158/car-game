Task: driving-20
Branch: night-sky (exists on origin)
Status: WAITING (9 pictures must be uploaded first; the image ids come into the table below)

# Day and night sky in a playing game

The owner saw no change after driving-19: a playing game shows only uploaded pictures. **This task is judged in Play, not in edit mode.** Night look approved: don't change `cinema.night`.

## New since driving-19
- Day sky repainted: big clouds painted in, all four top edges join (checked on the pictures: average difference under 1 of 255). Normal layout, the same as the night: Side1 = Ft/Bk, Side2 = Lf/Rt. `Day_Up` is already turned like `Up90`.
- Below the horizon the haze goes on, and `cinema.day` Decay is pale: no blue band expected from the highest road.
- Roblox's clouds are off while the painted day sky is there (`ROBLOX_CLOUDS`); the sky drifts 0.05 degrees/s instead.
- Black paint at night: floor 0.27, hardly any blue (`DARK_GREY` 0.3).

## Picture ids (owner's account: local only, never commit)
| Key in `LookAssets` | Picture | Id |
|---|---|---|
| DaySkySide / DaySkySide2 / DaySkyUp / DaySkyDown | Day_Side1 / Side2 / Up / Down | - |
| NightSkySide / NightSkySide2 / NightSkyUp / NightSkyDown | Midnight_Side1_B / Side2_B / Up90_B / Down_B | - |
| Petal | Petal.png | - |

## Do
1. `game file.rbxl`, backup, Rojo for the local file only. Merge `origin/night-sky`. Fill in the ids locally. Never publish.
2. Press Play. Wait until the pictures are loaded, then day (`LightingService.SetClock(13)` on the server), evening 17:30, night 23.
3. Check in Play: all edges of both skies; horizon from the highest road and at the sea; drift without jumps; sun dimming, rays and flare hardly noticed; petals outdoors only; change at 18:30 and 6:00 without a flash; fps against before.
4. **Black Midnight car, driven at night:** side, front, behind, standing and at 100, near a lamp and far from one. It must be clearly readable and look charcoal black, not blue or grey. Tune `DARK_FLOOR` (0.22 to 0.32) yourself. Paint it another colour and back, then day: always the right colour.
5. **Leave Play in a state the owner can look at himself:** tell him in one line how to start Play and how to switch between day and night (dev panel, F4).

## Report
Screenshots from Play in `Assets/Previews/<date>_sky_play/`, changed numbers, fps. `PROGRESS.md`, commit with `[task driving-20]`, push `night-sky`, ids left out.

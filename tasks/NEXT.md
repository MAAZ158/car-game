Task: driving-11
Branch: driving-look-wip (exists on origin)
Status: OWNER (the owner does this one on his own laptop; on any other PC there is no new task)

# The owner's findings of 31 Dec, plus what is still open on the look

He tested and likes it. His four findings are written on `origin/driving-feel` (contains the night sky code of `driving-sky`): compiled, rolling out simulated, **nothing run in Studio**.

## Steps
1. Laptop, local copy, backup. Commit and push local work first (also `driving-10`, if it was done: its report and pictures). Merge `origin/driving-feel` into `driving-look-wip`. Never publish, upload nothing. Graphics quality fixed at 10 for pictures.
2. Run `GlossPaint` again. Empty ids in `LookAssets` (`PaintMetal`, `NightSky...`) only switch that part off. Fetch once more before step 4: the ids may have arrived by then.
3. His findings:

| Finding | What changed | Check |
|---|---|---|
| **Camera jumps back** after the showcase | `CarBeautyController`: the normal camera runs underneath, the view swings round the car back to where it was before, 0.8 to 1.6 s | End it with a key, mouse and W, from the front, side and back: no jump at the start or the end, never through the car or a wall, steering and driving work at once, field of view and blur fade. Also: get out, open the pad, change car during the swing |
| **Rolls on too long** when the throttle is let go | `Config.Handling.Coast`, `CoastSpeed`, only in normal driving, not in a drift, its exit or a boost | Measure the time to standing from 60, 120 and 200 studs/s before and after (simulated: about 2.5, 4 to 5, 6 s). Eases out, no jerk, no creeping backwards, stays standing. Reverse and a slope still work. Drift and exit exactly as approved |
| | `CarLightsController`: threshold for other players' brake lights raised | With 2 players: rolling out shows **no** brake light, real braking does |
| **Colours too bright** | `CarLook.PaintTone`: deeper, calmer paint; `Paint_Metal` and an uneven `Paint_Rough` | All 16 colours and white, by day and at night: rich, not glowing, still told apart; shop preview, displays and spawned cars match |
| **Headlights** the player's choice | `HeadlightController`: L, D-pad down or the button LIGHTS; off when a car comes out; seen by everyone | Button, L, gamepad (D-pad down must not do something else in A-Chassis), phone emulator: nothing overlaps. Lamps, light, beams, glow all follow it. Other cars stay dark. L in the chat box does nothing |

4. **Night sky:** if the ids are filled, judge it in Play: black car from the side, the sky itself, day and night change. If not, do `driving-10` step 3 and 4 in edit mode.
5. Still open from `driving-9`: lights gliding over the body, boost flames at the exhausts (other 15 cars), smoke at 60, rim blur, shadow, Low effects, chase and menu.
6. Frame rate at night in the city, 30 s each: standing, driving, 4 cars drifting; Soft and Realistic; quality 3 as a stand-in for a phone.

Tune small numbers yourself. Order: step 3 completely, then 4, 5, 6. Stop after 60 minutes.

## Report
A line per row and step with yes or no and the measured numbers, pictures in `Assets/Previews/<date>_feel/`, `PROGRESS.md`, commit with `[task driving-11]`, push `driving-look-wip`. Then show the owner: camera return, rolling out, headlight button, three paint colours.

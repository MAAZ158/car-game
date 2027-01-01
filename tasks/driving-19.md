Task: driving-19
Branch: night-sky (exists on origin)
Status: OWNER (on the owner's laptop)

# The day sky, and black cars you can see at night

Owner, 1 Jan, after driving-18: "The night sky looks amazing. The sky is dark enough." **So the night look is approved: don't change `cinema.night`.** New wishes: a realistic day sky (`Assets/Look/KEYWORDS_DAY.md`, target `Assets/Look/SkyTest/Target_Day.jpg`), and "the black cars aren't properly visible at night". Written in chat, compiled, never run.

## Set up
1. Results of driving-18 that are only on this laptop (chosen A or B, changed numbers, `Assets/Previews`, report): commit them first, then merge `origin/night-sky`. On a conflict the tuned night numbers of this laptop win.
2. `game file.rbxl`, backup, Rojo for the local file only. Never publish, upload nothing. Keep the local-only changes (LookAssets ids that load here, TestSave, DataService).
3. Copy `Assets/Look/SkyTest/*.png` into `content/textures/carlook`.

## Part 1, edit mode: pictures
1. **Night, repair:** the top and bottom pictures of the midnight sky were mirrored, so they could not join the sides. They are replaced. Set the night sky again and look at all four upper edges (`Up` or `Up90`). Colour and brightness must be the same as approved.
2. **Day:** `ClockTime` 13, `cinema.day` values, `Clouds` Cover 0.56, Density 0.12. Day_Side1 = Ft and Bk, Day_Side2 = Lf and Rt, Day_Down, and the same one of `Up` / `Up90` as at night. Edges, then A against B (B is deeper blue) next to `Target_Day.jpg`.
3. The pale strip and the grey below the horizon must not show from the highest road or at the sea.
4. A white, a red and a black car by day: the sky shows in the paint, white is not blown out.

## Part 2, Play
| Check | Target |
|---|---|
| Near clouds | White and soft, flat grey undersides at most; drift with the wind; clear to broken cloud, never a lid. Look at both ends (cover 0.34 / density 0.04 and 0.77 / 0.24) by setting them by hand |
| Near and painted clouds | Look like one sky, no hard line between them |
| Sun behind a cloud | Light sinks and returns over seconds, never a jump or flicker |
| Flare and rays | Hardly noticed while driving; gone behind a building, at night, with Low effects |
| Streets by day | Sunny, shade still readable, nothing glares; one street picture before and after |
| 16:54, 18:30, 6:00, 7:18 | Golden light comes over 20 s; no flash at the change to night |
| **Black car at night** | Midnight Kitsune from the side, front and behind, standing and at 100, under a lamp and far from one: shape, doors and wheels readable, still clearly black. By day, and the colour in the shop: unchanged |
| Paint a car black at night, then another colour, then day | Always the right colour after at most 0.25 s |
| fps | Day with everything against before, at the spot with the most buildings |

If the side of the black car is still too dark: first `DARK_FLOOR` up to 0.18, then the key lamp lower (`updateStudio`, height 8 to 4: a door mirrors what is low, not what is high). Tune the numbers at the top of `SkyController`, `cinema.day` and `cinema.golden` yourself. At most 60 minutes.

## Show the owner
Day: wide view next to the target, street view, car. Golden light: one picture. Night: black Midnight car before and after, side and front. Ask: blue right? clouds right? black car readable enough?

## Report
Keyword rows yes or no, A or B (day **and** night), `Up` or `Up90`, changed numbers, fps, pictures in `Assets/Previews/<date>_daysky/`. Nothing `rbxasset://` stays. `PROGRESS.md`, commit with `[task driving-19]`, push `night-sky`. After his yes 9 pictures are uploaded (4 day, 4 night, petal).

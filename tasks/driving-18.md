Task: driving-18
Branch: night-sky (exists on origin)
Status: OWNER (on the owner's laptop; replaces the picture test `driving-17`)

# The midnight sky: first look

Owner, 1 Jan: "Make it midnight black with aesthetic color and not too bright." Measure: `Assets/Look/SkyTest/Target.jpg` and his 10 keywords in `Assets/Look/KEYWORDS_SKY.md`. New: `SkyController`, darker cinema night in `LookController`, sky pictures in two strengths (**A** x2.3, **B** x5, because Roblox dims sky pictures at night by an amount we only know roughly). Compiled, never run. `night-sky` contains the newest online version.

## Set up
`game file.rbxl`, backup, Rojo for the local file only. Never publish, upload nothing. Keep the local-only changes (LookAssets ids that load here, TestSave, DataService). Graphics quality 10. Copy `Assets/Look/SkyTest/*.png` and `Assets/Look/Petal.png` into Studio's `content/textures/carlook`.

## Part 1, edit mode (local pictures load only there): the painted sky
1. Set by hand: `ClockTime` 0, `cinema.night` values, `LightingStyle` Realistic, `StarCount` 4500, `MoonAngularSize` 14, and `Clouds` with Cover 0.42, Density 0.09, Color (38,32,58). Sky faces: Side1 = Ft and Bk, Side2 = Lf and Rt, Up, Down.
2. Look straight up and at the four upper edges. If the colours break at the edge to the top face, use `Up90` instead of `Up`; if left and right don't join, swap Side1 and Side2. Note what is right.
3. A or B, whichever comes closer to `Target.jpg`: black stays black, colours soft, nothing glares. If neither: say how much brighter or darker (estimate from pixel values: same spot in the picture and on the screen, clouds off).
4. **Black car:** glossy Kitsune in Midnight (18,18,24) and in blue-black (30,32,42), side and front, today's sky against the new one, one labelled sheet. The light under the horizon must not show: check from the highest mountain road and at the sea.

## Part 2, Play: the living parts (no pictures needed, except the petal)
| Check | Target |
|---|---|
| Dusk and dawn | Clouds fade in and out over 6 s, day looks as before, day clouds of the place come back |
| Clouds | Thin, dark, holes with stars; wander slowly; never a grey lid. fps with and without |
| Streets at night | As readable as before (compare one street picture with `wall-crash`), distance darker, neon stands out |
| Turning sky | No jump, no flicker in the reflections on a parked car; else `TURN = 0` |
| Petals | In edit mode as a still emitter with the local picture; in Play only that they stop in tunnels, under decks and indoors |
| Low effects; "Cinematic colours" off | No clouds and petals; classic night unchanged |

At most 45 minutes. Tune the numbers at the top of `SkyController` and `cinema.night` yourself.

## Show the owner
In edit mode: looking up from a street, a wide skyline, the car sheet. Ask: dark enough? colours right? more or fewer clouds? And: Midnight as it is, or the blue-black?

## Report
Each keyword yes or no, A or B, `Up` or `Up90`, changed numbers, fps, pictures in `Assets/Previews/<date>_sky/`. Nothing `rbxasset://` stays. `PROGRESS.md`, commit with `[task driving-18]`, push `night-sky`. After his yes the 4 chosen pictures and the petal are uploaded.

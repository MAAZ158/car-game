Task: driving-7
Branch: driving (exists on origin)
Status: WAITING (the planner copies this to tasks/NEXT.md on main when driving-6 is done)

# Tyre smoke, skid marks, blurred rims, speed view

The owner's 11 keywords (`Assets/Look/KEYWORDS.md`) are the measure. This covers 10 volumetric smoke, 11 per-object motion blur and the skid marks of 4. The code is on `origin/driving-motion`, compiled, never run in Studio.

## Steps
1. Ask whether map work is running and the place is saved. Pull `driving`, merge `origin/driving-motion`. CarGame_MapV2 (101347881120570) only, Rojo for that place.
2. Ask your user before uploading `Tyre_Smoke`, `Skid_Mark`, `Rim_Blur`, `Speed_Streaks` (`Assets/Look/*.png`). Ids into `src/shared/LookAssets.luau`.
3. `TestSave = true` locally, never committed. Playtest with the Kaze RS, Raikou and Shiden, day and night:

| Check | Target |
|---|---|
| Smoke in a drift | Thick, soft, starts within 0.2 s, stops with the slide, no visible squares; dark at night, coloured by lamps nearby; you can still see where you drive |
| No smoke | Driving straight, braking, reversing, in the air |
| Skid marks | On the road behind both rear tyres, follow slopes, no flicker, fade after about 9 s, no line across a gap between two drifts |
| Rims | Smeared from about 60 km/h up, in the colour chosen in the garage, spokes back when slow; the disc sits flush, on the outside of all 4 wheels |
| View | Widens smoothly, back after braking and after getting out; photo mode, garage and collection cameras unchanged |
| Streaks | Only above 110 studs/s, at the edges, under all menus, not distracting |
| "Speed effects" off, "Low effects" on | View and streaks gone; thin smoke only |
| Frame rate | 4 cars drifting close by: at most 5 fps less than without |

4. Tune only the numbers at the top of `MotionController`, at most 2 rounds. Fix plain bugs.
5. Pictures into `Assets/Previews/<date>_motion/`: drift from behind and from the side, day and night; a rim standing and at speed.
6. Ask your user whether to publish with the test save on for the owner; `TestSave` off and published again afterwards.

## Limits
No handling or drift numbers, no car stats, no map. Stop after 40 minutes with what you have.

## Report
Keywords 4, 10, 11: visible, yes or no, and what is missing. The table, the ids, what you changed; `PROGRESS.md`, commit with `[task driving-7]`, push `driving`.

Task: driving-17
Branch: night-sky (exists on origin)
Status: OWNER (on the owner's laptop; `tasks/NEXT.md` on main belongs to the friend's `driving-16` meanwhile)

# Black cars at night: which sky, which black (a picture test, 30 minutes)

Black cars are still dark from the side at night: paint mirrors the skybox, and Roblox shows night sky pictures at about 15 % (measured in `driving-12`). `Assets/Look/SkyTest/` has two brighter sets: **A** (x4) and **B** (x9), each `Sky_Side` (all four sides), `Sky_Up`, `Sky_Down`. No game code changes in this task. Not uploaded: local pictures only load in **edit mode**, so test there.

## Steps
1. `game file.rbxl`, backup, Rojo for the local file only. Never publish, upload nothing. Graphics quality 10. Copy the pictures (and today's `Assets/Look/Sky_*.png`) into Studio's `content/textures/carlook`.
2. Edit mode, a lit Midtown street, `ClockTime` 0, the `cinema.night` values of `LookController` set by hand, `LightingStyle` Realistic, no studio lamps. Glossy Kitsune, colour through `CarLook.PaintTone`.
3. Same camera each time, side and front three-quarter, for **today / A / B** x **Midnight (18,18,24) / blue-black (30,32,42)**: 12 pictures, put into one sheet with labels. Plus one wide street picture per sky, and a white and a red car once with A and B (must not glow or turn blue).
4. One question for later: is the sky's brightness at night tied to `ClockTime` (compare 18.5, 21, 0, 5), `Lighting.Brightness` or `ExposureCompensation`? One line each.
5. Put everything back: no `rbxasset://` id stays in the place or in git.

Open the sheet for the owner and ask him two things: which sky, and whether the shop colour Midnight may become the blue-black (it changes that colour for every player who uses it; asked twice before, never answered).

## Report
His two answers, your own strict verdict (is the car's side readable, yes or no, per picture), the sheet in `Assets/Previews/<date>_night-sky/`. `PROGRESS.md`, commit with `[task driving-17]`, push `night-sky`.

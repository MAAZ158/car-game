# Progress Log

> **Ram hits on moving cars: FIXED (owner's live test with real players, 2026-12-13). Merged into main.**
> **Fix (2026-12-13, see the entry below):** the server now asks "would they have hit?". When either car is suddenly
> knocked on its own screen, it moves both cars on from just before that and counts a hit if they would have met.
> Measured with the same rams as before:
> - **~90 ms ping: 18 of 20** (was 9), plus 2 of 2 new curving swipes.
> - **~200 ms ping: 15 of 20**. The other 5 never crashed on either screen, or only as a nudge below the hit speed.
> - Near misses and gentle bumps: **0 of 3** at both pings.
>
> Separate *feel* issue, not fixed: on high ping the rammer's screen sometimes shows its car driving through the target while the target's screen shows the crash (6 of 20 rams in the first measurement). Hits now count either way.
>
> Found in the owner's real 2-player test after 4e0c099 (that fix was tested against parked cars only).
> Diagnostics: `ChaseService.HitLog` keeps the last 50 close approaches (hulls within 20 studs, closing speed ≥
> `HitMinRelSpeed`). Each line has both speeds, the closest server gap, the peak closing speed, every "would they have
> hit" check, and how it counted or why not. It runs in Studio and live, server-side and read-only; the Studio dev panel's
> **Hit log** button prints it to the output.
> **First data point** (2-player Studio test, real W, target parked):
> - The target's own client crashed its car on a predicted contact: closing 121, knocked to 89 studs/s.
> - The rammer's client saw no contact and drove on.
> - The server's closest gap was 8.68 studs, so nothing counted.
> - Likely lead: each screen predicts the other car ahead by its lag (`CrashController.presentFrame`), and the two
>   screens can disagree about whether the cars met at all. Moving cars make that guess bigger.
> - Checked in the same test: the log prints from the dev panel button (real F4 + click), and a counted ram logs as "HIT".
> **Measured 2026-12-13 (branch `hitfix`, see the entry below):**
> - At ~90 ms ping, only **9 of 20** real rams on moving cars counted, and **0 of 3** near misses / gentle bumps.
> - Cause: the hit car's own screen reacts to a *predicted* rammer 0.05–0.3 s early, so the real cars stop 4–13 studs apart. The server's reach is at most 8, so it never sees contact.
> - Fix options and a recommendation are in that entry. The owner chose option 1 (built, entry below).

## 2027-01-02 — Neon on the wet road (branch `rain`, driving Claude). Choice tested outside Studio, not run
- **Owner approved the rain and the street lamp reflections:** "the game is mad smooth", "fantastic job". Don't change them.
- **Neon street:** the 8 nearest signs stood in one spot and big windows were left out. Now 12, chosen by direction, size and colour; wide signs reflect wide and soft; the rebuilt Shinbaya's shopfronts (`TokyoShop`) count.
- **Open:** `driving-26` on the owner's laptop, then online.

## 2027-01-02 — driving-25: reflections tested in Studio, wet road readable, neon reflections fixed (branch `rain`, driving Claude)
Run on the owner's laptop, local place only. Ids stay in the local LookAssets (not committed); nothing published or uploaded.
Previews, each next to `Target_Shine.jpg`: `Assets/Previews/2027-01-02_rain2/` (lamps, neon, car, day).

**Weakest points found and fixed (WeatherController only):**
1. **Wet road black at night.** The wet pictures are multiplied by the part colour, and the roads are `#1c1c20` (11 %).
   Measured in Edit at night: wet 11 vs dry 61 brightness (target 55–67). A blank variant was equally dark, so the cause
   is the colour, not the pictures. Fix: while wet, asphalt parts of that colour become `ROAD_WET = #545456` on this
   screen only, `ROAD_BATCH = 2500` parts per frame (all at once was 350 ms for 30 000 parts). The road list is built
   incrementally; new streamed parts are added. Now dark grey and readable.
2. **No neon reflections on the neon street** (Expressway, 1725, 15, 915). Three causes:
   - the nearest signs were behind the camera → `SHINE_AHEAD = 0.2`: only lamps and signs ahead (or within 12 studs);
   - the street there is the Expressway's concrete `Deck` parts, which the road test refused → `Deck` counts as road;
   - the 8 sign slots went to warm awning lights and black letters (`#080809`) → dark signs are skipped, and
     `SIGN_VIVID = 0.5` makes a fully coloured sign count half as far. Now cyan, blue and green streaks show.

**Checklist**
- One reflection per light, soft sides, broken along the streak, pointing at you: yes. Picture direction correct (not on its side).
- Colour: cream-warm under lamps (matches the target), cyan/blue/green under signs: yes. No white bar seen.
- Puddles: yes, varied sizes. Wet road readable at night: yes (after fix 1).
- Wet switch: no frame over 100 ms (first switch, logged). Second switch: not measured separately.
- Night to day during a shower: rain continues, shines switch off, road stays grey-wet: yes.
- RainSkyUp loads now: yes (checked with a test decal).
- Day view: yes. Behind the car: yes, **parked** car (not driving). Driving at 60/200, spray while driving: **not checked**.
- Tunnel, garage, bridge; setting "Rain" off/on; Low effects; spawn circle; side/above views: **not checked** (time box).

**fps** (same spot, Studio client): dry vs rain three times: 44/38, 42/39, 38/31 → rain costs about 13 % (target 10 %).
Each part off in turn (reflections, particles, wet material) changes less than 1 ms, within the noise: no single part
to cut. Over the target; not solved.

**Note for testing:** a minimized Studio window stops 3D rendering (captures come back blank), and the window kept
being minimized during this run.

## 2027-01-02 — Reflections and wet road rebuilt (branch `rain`, driving Claude). Compiled and drawn as a preview, not run in Studio
- **Owner:** "Reflection look weird" (hard white bars on a pitch black road). New standard for all effects: `Assets/Look/VFX_STANDARD.md`.
- **Bars:** plain beams, wider towards the viewer. Now a soft picture with ripples (`Rain_Shine`), the same width for the eye at any distance, brightest at the mirror point, plus a wide faint glow; neon signs are reflected too, white lamps in a warm tone. Preview: `Rain/Target_Shine.jpg`.
- **Black road:** the wet picture was dark and Roblox multiplies it by the road colour (about 62). New light pictures `Road_Wet`, `Pave_Wet`, `Road_Gloss`.
- **Stall at each wet step:** one step only (`WetAsphalt`, `WetPavement`), pictures loaded at the start.
- Night rain air darker again. Spawn circle 2.5 -> 0.8 studs wide and lower: it was a broad blue band close by.
- **Open:** `driving-25` on the owner's laptop. The 4 pictures are uploaded to his account (ids in the task).

## 2027-01-02 — [task driving-24] Rain tested in Studio on the owner's laptop (branch `rain`). Not published, nothing uploaded
Picture ids only in the local LookAssets (not committed). Wet roads made with `tools/MakeWetRoads.luau` in Edit mode.
Pictures (Play, next to `Target_Rain.jpg`): `Assets/Previews/2027-01-02_rain/`.

**Fixed while testing**
- Streaks lay on their side: `Rotation = 90` for VelocityParallel. Finer and fainter: fields 7 -> 5.5 studs, clear 0.5 -> 0.6; near layer 2.4 -> 1.7, clear 0.45 -> 0.65, box starts ~5 studs ahead (closer drops were white sticks).
- Lamp reflections never showed: a Beam with 1 segment reads its transparency only at both ends (both clear). Now 10 segments, plain (a soft picture shrank to puffs or dots), Brightness `SHINE_LIGHT` 0.3, `SHINE_CLEAR` 0.45 -> 0, narrower, far end lifted with distance. Only lamps with a real Light count.
- Night road was pitch black: smooth wet steps mirror only the dark night sky. New `WET_NIGHT = 1`: at night the road goes up to step 1 only (slate grey, small puddles). Day uses all three.
- Night air rgb(36,41,54) -> rgb(118,126,144), density 0.37 -> 0.40, haze 2 -> 2.6 (grey lit air like the target).
- Throttle compared with a fixed 42 fps: Studio runs below that even dry, so rain was thinned to 35 %. Now it compares with this screen's own dry frame time (+10 %).
- Ripples smaller (0.1 -> 0.8 studs, fainter).
- For fps: FAR_RATE 26 -> 16, SPLASHES 70 -> 45, MIST_RATE 5 -> 3.
- RainSound: Roblox's own "Rain Effect" (in the local LookAssets; the committed line stays empty).

**Pictures that stayed blank**
- RainSkyUp never loaded (RainSkySide did): probably still in Roblox's check.
- Rough2: step 2 renders as a black mirror, like an empty map.
- This Studio session also failed to load Rough1 from the saved material until it was set again. After a Studio restart it should load by itself: check once.

**Keyword rows** (visible: yes / no)
- Fine streaks in depths, slightly slanting: yes. Still too bright near the camera compared with the target.
- Wet materials in steps, drying slowly: yes. Dried ~97 s after rain ended.
- Wet air, mist, wider lamp glow: yes.
- Lamp reflections on the road: yes, but plain grey bars, far from the target's soft colour smears.
- Tyre spray, road mist, distant curtains, clouds: curtains, mist and clouds yes; spray not checked (car stood still).
- Start and end sequence: yes (day rain to dry checked).
- Not checked: tunnel, garage, dealership, bridge inside; 60/240 km/h; setting off/on, Low effects, Classic colours; day/night swap during a shower; graphics levels 21 and 3.

**fps** (Studio, Midtown, night, standing): dry 57, rain 45 (-21 %); earlier run dry 46, rain 37. Over the 10 % limit. Studio noise is about +-15 %, and turning all rain particles and beams off changed little (40 vs 37 fps), so the cost is probably the wet materials and the look, not the particles. Each wet step switch (`SetBaseMaterialOverride`) stalls ~6 s the first time.

**Still wide of the target:** near streaks too bright; lamp reflections are hard-edged bars; no coloured light pools on the road (the street lamps light it weakly).

## 2027-01-02 — Rain and wet roads (branch `rain`, driving Claude). Compiled, not run in Studio
- **Owner:** rain for 30 % of every night and 30 % of every day, photorealistic (`Assets/Look/KEYWORDS_RAIN.md`); the road does not get slippery.
- **New:** `Raining` attribute from `LightingService` (one shower per night and day, about 3 min, random time), `WeatherController`, rain version of the looks in `LookController`, `tools/MakeWetRoads.luau`, setting "Rain", dev panel row "Rain".
- **Checked outside Studio:** schedule gives 30.0 % and 30.0 %; the sky pictures join.
- **Not in Roblox:** real reflections of lamps (replaced by light streaks), global illumination. Later: drops on paint and glass.
- **Open:** `driving-24` on the owner's laptop. The 12 pictures are uploaded to his account (ids in the task).

## 2027-01-01 - driving-22: stops in reverse, holds on slopes (task driving-22)

**Done**
- Merged origin/driving-hold into the local `game file.rbxl` through Rojo (local project file only). Backup:
  `D:\Claude\projects\backups\2027-01-01_driving-22_game-file_before.rbxl`. Local ids, TestSave and DataService kept, not committed.
- All 18 car templates in `CarModels` have `_Tune.CoastBrake` in their Drive script (the 4 without are the chassis
  source, two asset tests and a retired car, not used). No patch needed.
- Reverse was braking, but only ~11 studs/s^2 at reverse speeds (CoastBrake 0.32 gives the same forwards; from 143 the
  drag does most of it). New `Config.Handling.ReverseBrake = 0.7`, used by `HandlingLogic.Rest` when rolling backwards.
  The chassis already brakes in gear R: no `BuildCars` swap needed. HoldAccel stays 45.

**Tested in Play, real keys** (Kaze RS, Shiden, Ryujin 1750 kg; test slopes 10/20/30 degrees made in the playtest only)
| Check | Before | After |
|---|---|---|
| Reverse 38-42 studs/s, let S go, flat | still 16 after 6 s, 7.7 after 14 s | Kaze 1.2-1.3 s (even, ~30 studs/s^2), Shiden 0.9 s, Ryujin 0.9 s |
| Reverse down 20 degrees, let S go | 4.2 s (0.32) | 2.0 s |
| At rest 10/20/30, nose up/down/across, 20 s | - | all 0.001-0.09 studs (Kaze, Shiden, Ryujin) |
| Drive up / down, reverse up / down, let go (20, 30) | - | stop 0.7-3.4 s, then 0.04-0.15 studs in 20+ s |
| Touge road (~12 degrees): rest, W up, S down | - | 0.001-0.02 studs |
| Pull away after 5+ s standing, 30 degrees | - | rollback Kaze 0.1, Shiden 0.04, Ryujin 0.26; reverse up 0.2 |
| Get out on the Touge, Shiden passes at 10.5 studs | - | empty car moved 0.005 (brake 17155 -> light 1501 while near) |
| Shiden 143 -> standing, flat | 3.5 s | 3.5 s (160 -> 0 in 3.8 s) |
| Ryujin rams empty Shiden at 78 | - | pushed 22 studs, rose 0.05, nobody stuck; slow push moves it too |
| Wall at 57 | - | bounced to -20, stood in < 1 s, upright, WallCrash logged once |
| W -> S -> W | - | brakes, reverses, drives forward again |
| Free cam (F7) on 20 degrees, W/S fly the camera | - | car moved 0.015; pulls away normally after |

**Not tested**
- Hitting a *held* car (needs a second player) and a chase ram counting once.
- Drift and let Shift go: the drift ran, but the car spun off the 120-stud test strip on exit; no fair comparison.
  The change only acts with no pedal pressed and not in a drift, its exit or a boost (code unchanged there).
- R flip on a slope: the car rights itself within 0.5 s when put on its roof, so the flip never showed; R on the slope
  left the hold alone (0.009 studs).
- `tools/SimHandling.luau` (no Luau runner on this laptop); its ReverseBrake value is updated.

**Next**
- Owner tries it: Touge mountain road, the steep part near (3460, 705, -3790).

## 2027-01-01 — Stops in reverse, stays on slopes (branch `driving-hold`, driving Claude). Simulated, not run in Studio
- **Owner:** black approved. In reverse the car keeps its speed when S is let go; on a slope it keeps rolling.
- **Cause:** the automatic braking only worked forwards and above 0.5 studs/s.
- **New:** `HandlingLogic.Rest` (both directions, then held on the spot), `HillHold` on the driver's client. Empty cars keep a light parking brake when a driver is near (it was off within 60 studs).
- **Simulated:** stands after 3.7 s from 143, 1.2 s from -45; no movement in 22 s at 35 degrees up and down.
- **Open:** `driving-22` on the owner's laptop.

## 2027-01-01 - driving-21: black looks black again (task driving-21)

**Done**
- Merged origin/night-sky (127d8ae) into the local `game file.rbxl` through Rojo (local project file only). Backup:
  `D:\Claude\projects\backups\2027-01-01_driving-21_game-file_before.rbxl`. Local ids, TestSave and DataService kept,
  not committed. Skies not touched.
- `CarBeautyController`: `DARK_FLOOR` 0.14 -> **0.06**, `STUDIO_KEY_DARK` 22 -> **8**. `DARK_KNEE` 0.35 and
  `DARK_GREY` 0.3 unchanged. At night Midnight (18,18,24) now shows as about (30,30,35); Graphite about (72,74,82).

**Tested (Play, local file, night 22-23 and day 12)**
- Sheet `01_floor_compare`: Midnight beside Graphite, on foot, at a street lamp and on a dark road, floors 0.06 / 0.10 /
  0.14 / 0.18. 0.18 grey (fails), 0.14 charcoal with a blue hint, 0.10 and 0.06 black at a glance, clearly darker than Graphite.
- Seated (studio lamps on), sheet `02_seated_key`: with key dark 22 the three-quarter front turned warm grey-brown, so the
  key was lowered first: 8 keeps it neutral black with a fender highlight. Under the bright warm lamp at the Kitsune spawn
  point, 0.10 and 0.08 still looked bronze from the side, even with the key off; 0.06 stayed black with the door line visible.
- Sheet `03_seated_chosen` (0.06 / 8): side, three-quarter front and behind, lamp-lit and dark: black, with the door line,
  arches and bonnet vents just visible. In the dark three-quarter view the shape is faint (almost a silhouette): black
  first, as asked.
- Day: the same car is (18,18,24), true black, as in the shop.
- Spawn ring: thin cyan circle, 1.1-1.2 studs above the ground at all 48 points (measured), hidden behind buildings, not
  over roofs; each new spawn gets its own ring at its zone (the zone is placed near the spawn point on purpose and does not follow a
  moved car). No tint on street or cars by day or night. SORA Settings "Car spawn alerts" OFF: 0 of 96 beams on;
  ON again: all back.
- Output: no errors from the game's scripts during the test. The errors listed came from my own test scripts, from the Leaderboard
  (no DataStore in the local file, known) and from the sounds remote of my anchored test clone.

**Not tested**
- Driving at 100 at night: not done (the test cars were anchored or despawned by the spawn timer). Owner to check.
- Seated views used an anchored clone of the Kitsune in `workspace.Cars` (same lift and studio lamps as a real car).

**Next**: owner presses Play and checks black at night by eye, including at speed.

Previews: `Assets/Previews/2027-01-01_black/`.

## 2027-01-01 — Cyan view found, black is black again (branch `night-sky`, driving Claude). Compiled, not run in Studio
- **Owner:** sky approved ("you did great with the sky"); the black car looks grey.
- **Cyan view (open in driving-20):** not from sitting in a car. It is the alert zone of a world spawn: a filled see-through disc, 600 studs wide, at roof height (the black roof stays untinted in `03_black_car_night.jpg`, everything below is tinted; each tinted picture has a Kitsune spawn within 130 studs). Online too. Now only a thin circle on the ground (`makeRing`, `fitRing` in `SpawnAlertController`).
- **Black paint at night:** `DARK_FLOOR` 0.27 -> 0.14, `DARK_KNEE` 0.45 -> 0.35.
- **Open:** `driving-21` on the owner's laptop, then online.

## 2027-01-01 — driving-20: day and night sky in Play (branch `night-sky`, owner's laptop). Sky done; black car NOT solved

Tested in Play on the local `game file.rbxl` (backup first, Rojo `servePlaceIds` [0]), with the 9 uploaded ids in the local `LookAssets` only (not committed). Nothing published or uploaded.

**Sky: works**
- All 8 sky pictures load in Play (`ContentProvider` status Success for every id).
- Day: big clouds, cirrus, sun glow; no seam looking up east, north or at the corner with the sun.
- Highest road towards the city: no flat blue band any more; the horizon reads as a hazy sea with a soft line.
- Night (22:00): pictures load, moon and stars show, no seam seen (the night sky is too dark to judge its edges closely).
- fps in Studio Play (with the MCP tools attached): 26 by day, 21 at night. Not compared against before.

**Black Midnight Kitsune at night: not solved, no number changed**
- Whenever the player sits in a car, the whole view turns cyan-blue, by day too; on foot the same streets look normal.
- Under that cast:
  - Midnight with no lift is teal-dark and readable.
  - origin's lift (DARK_FLOOR 0.27) is silver-grey.
  - 0.22 with no blue is steel-blue.
- I could not find the cause. It is not any of these:
  - EnvironmentDiffuseScale or EnvironmentSpecularScale (set to 0).
  - OutdoorAmbient.
  - the car's studio lamps (forced off every frame).
  - a translucent part.
  - a full-screen UI.
  - Brightness: SkyController rewrites it every frame, so that test doesn't count.
- So the floor can't be tuned honestly yet: **DARK_FLOOR stays 0.27, DARK_GREY 0.3**.
- Paint switching at night: red shows unlifted within 0.25 s; back to black is lifted within 0.25 s; by day the true (18,18,24) returns.

**Not done:**
- Driving at 100.
- Lamp vs no lamp.
- Sea horizon.
- Drift of the sky over time.
- Sun dimming, rays and flare.
- 18:30 and 6:00 changes.
- Petals indoors.
- Shop.

**Also found:**
- A world-spawned car that nobody drives is auctioned and removed after a few seconds.
- Rojo 7.7.1 crashes when `git checkout` rewrites a watched file (restart it after a checkout).

Previews: `Assets/Previews/2027-01-01_sky_play/` (3 sheets).

## 2027-01-01 — Day sky repainted after driving-19 (branch `night-sky`, driving Claude). Compiled, not run in Studio
- **Top edges:** the shift in the cirrus didn't repeat after half a turn, so no layout could join. Repainted; all four edges differ by under 1 on average.
- **Big clouds** are painted in now; Roblox's own are off with the painted day sky. Haze goes on below the horizon; day `Decay` pale instead of blue.
- **Black paint at night:** 0.18 looked navy and still dark in the pictures: floor 0.27, almost no blue.
- **Open:** `driving-20`, judged in Play. The 9 pictures are uploaded to the owner's account (ids in the task); the friend uploads his own for the online place.

## 2027-01-01 — driving-19: day sky pictures, night repair, black car at night (branch `night-sky`, owner's laptop, edit mode). Waiting for the owner

Tested in Studio edit mode on the local `game file.rbxl` (backup first, Rojo `servePlaceIds` [0], pictures in `content/textures/carlook`). Place restored afterwards; no `rbxasset://` id left.

**Choices**
- Night: **B**, normal layout (Side1 = Ft/Bk, Side2 = Lf/Rt), top = **Up90**. Joins on all four top edges (checked at exposure 4). With `Up`, two edges break. Approved look unchanged (`cinema.night` not touched).
- Day: **A**. Clear-sky RGB vs Target_Day: top 62,131,185 vs 98,142,188; mid 110,171,205 vs 112,164,210; low 145,193,212 vs 140,190,225. B's top is far too deep (31,101,171).
- Day top picture: **no layout joins**. Tried normal (Up, Up90, rotated 90 cw, flipped) and sides swapped (Up, Up90, cw, flipped, transposed). Best is sides swapped + Up: the vertical corners join, but the cirrus is cut on the top edges. Day_Up's opposite edges cannot both match one side picture (edge error 0.4–0.6 on one edge, 2.4–3.8 on the other), so **Day_Up needs repainting** (or four different side pictures).

**Checks (edit mode)**
- Below the horizon: from the highest road looking toward the city, a pale strip at the horizon and a flat blue band beyond the map edge show: **fail**. Looking outward, terrain hides it. Not checked at the sea.
- Cars by day (Kitsune, day A): white 0.70 not blown out, red reads well, black stays black; the sky shows faintly in the paint.
- Golden 17:30 (`cinema.golden`): warm horizon, long shadows, but the sky above is still the blue day picture.
- Black Midnight Kitsune at night: before = flat black slab; DARK_FLOOR 0.14 = front readable, side still a slab; **0.18** = side crease, door line and hood read, still black.

**Changed numbers**
- `CarBeautyController` DARK_FLOOR 0.14 → **0.18** (DARK_KNEE 0.35 unchanged).
- Key lamp (`updateStudio`) not changed. Nothing in SkyController, `cinema.day` or `cinema.golden`.

**Keyword rows (KEYWORDS_DAY.md), judged in edit mode**
- Yes:
  - Scattering and HDR skybox (picture A).
  - Cirrus (painted, but cut at the top edges).
  - Haze.
  - Grading.
  - Soft shadows 0.25.
  - Ambient.
- Not seen or not tested:
  - Volumetric near cumulus: not distinct in edit; the target's big near clouds are missing.
  - Cloud shadows.
  - Weather.
  - Sun rays, glare and lens flare: Play only.
  - Sunrise/sunset: the golden sky stays blue.

**Not done (time limit):** all Part 2 Play checks. That covers:
- Cloud extremes.
- Sun behind a cloud.
- Flare and rays.
- Streets before and after.
- Golden at 16:54, 18:30, 6:00 and 7:18.
- Black car at 100, lamp and no lamp, behind, shop.
- Paint switching in 0.25 s.
- fps.

Previews: `Assets/Previews/2027-01-01_daysky/` (4 sheets).

## 2027-01-01 — Day sky, and black cars at night (branch `night-sky`, driving Claude). Compiled, not run in Studio
- **Owner:** night sky approved ("looks amazing", "dark enough"); wants a realistic day sky (`Assets/Look/KEYWORDS_DAY.md`) and black cars that show at night.
- **Day:** 4 painted pictures (`SkyTest/Day_*`), new `cinema.day`, new `cinema.golden` for morning and evening, sun rays; `SkyController`: weather shared by all players, wind, sun dims behind clouds (Roblox clouds cast no shadows), faint lens flare.
- **Black cars:** very dark paint is drawn a little lighter at night, on each screen only (`updateDark` in `CarBeautyController`). Saved colour, shop and day unchanged.
- **Fixed:** top and bottom pictures of the midnight sky were mirrored and could not join the sides (average difference at the edge 14-27 before, under 1 now).
- **Open:** everything in Studio (task `driving-19`), 9 pictures not uploaded.

## 2027-01-01 — driving-18: midnight sky in Studio, edit mode (branch `night-sky`, owner's laptop)
- `game file.rbxl`, backup `2027-01-01_driving-18_game-file_before.rbxl`, Rojo for the local file only. Nothing published or uploaded; place restored, no `rbxasset://` left.
- **A or B:** B (closer), but both far darker than `Target.jpg`: sky B averages RGB 0,0,1 on screen against 19,17,35; B needs about 2.3 stops (~5x) more, A about 11x. B's bright parts are near full already, so more can't come from the pictures.
- **Up / Up90:** neither joins; `Up` transposed (mirrored on its diagonal) joins all four edges. Side1 = Ft/Bk, Side2 = Lf/Rt is right (the corners join).
- Black Kitsune (Midnight and blue-black): side black under today's sky and sky B. No light under the horizon from the highest road (196, 467, -4003); the sea not checked.
- Horizon reads royal blue, the target violet (air 40,42,70, haze 0.9). Volumetric clouds not visible at night.
- Keywords: 1 no (blue), 2 yes, 3 not tested, 4 moon yes / light on car sides no, 5 no, 6 yes, 7 no, 8 not tested, 9 applied, 10 no.
- **Numbers changed:** none. **Not done:** Part 2 (Play) — over the 45 minutes.
- Pictures: `Assets/Previews/2027-01-01_sky/` (target vs screen, street and skyline, black car, top-face seam).

## 2027-01-01 — Midnight sky (branch `night-sky`, driving Claude). Compiled, not run in Studio
- **Owner:** midnight black, aesthetic colour, not too bright; second word: darker, clouds by day only, shop colour Midnight stays; 10 keywords in `Assets/Look/KEYWORDS_SKY.md`. The two brighter skies of 31 Dec are dropped.
- New `SkyController` (volumetric clouds that wander, by day only, engine stars, larger moon, slow turn, petals), `LookController`: darker violet-blue air, cool moonlight, a little more contrast, only in the cinema night. Four painted sky pictures in two strengths; light below the horizon for the sides of cars.
- **Open:** everything in Studio (task `driving-18`), 5 pictures not uploaded. The petal and sky keys are empty or still the old sky until then.

## 2026-12-31 — driving-16: the owner's speeds and wall crashes in CarGame_MapV2, tested on the friend's PC (branch `wall-crash`)
- Backups `2026-12-31_driving-16_scripts_before.rbxm`, `..._CarModels_before.rbxm`. Rojo for 101347881120570 only, `TestSave` on (local, not committed).
- 4 pictures uploaded, ids in `LookAssets` (`Spark`, `ImpactColor`, `ImpactNormal`, `ImpactRough`).
- **Fixed, three faults:**
  1. Sparks flew sideways (the streak stands upright in the picture): `Rotation` 90 in `sparkEmitter`. `SPARK_SIZE` stays 0.3.
  2. A ram also counted as a wall crash, against the other driver's body (`UpperTorso`): players' characters are left out now.
  3. Puroton 0-100 2.76 to 2.81 s for 2.6: `CarStats.LAUNCH_K` 8 -> 10.

| Speeds (real W, flat plate, 55 to 60 fps) | 0-100 s (target) | Top km/h (target) |
|---|---|---|
| Rengoku V12 | 2.40 to 2.43 (2.5) | 248.3 (250) |
| Puroton | 2.50 to 2.55 (2.6) | 243.3 (245) |
| Fujin | 2.88 (2.85) | 218.3 (220) |
| Kaze RS | 5.50 to 5.52 (5.4) | 143.4 (145) |

Top speeds were measured with `LAUNCH_K` 8; the push ends at 100 km/h.

| Check | Result |
|---|---|
| Fujin, Rengoku V12: drift out of the start, on a 13 % slope, start in a curve | No jerk (speed step per frame at most 2.2 km/h), no spin (biggest slip 43 degrees, straight again afterwards) |
| Wall at top speed (Rengoku V12, Puroton, Fujin) | Not through, not over (rise at most 1.0); one hit. Fujin: a second small one (33) with W held |
| City rail at 45 degrees, 250 km/h (Rengoku V12) | One hit (164 into it), slides along, not through or over (rise 2.1). Then it really hit the rail across the roundabout |
| False hits | None: kerb, 13 % slope, tunnel at 100 and 200, parked car at 100, own garage out over the floor. Kerb and garage ran at 40 to 42 fps. A closed shutter of an empty plot counts, it is a real hit |
| Frame of a hit at 200, city wall | With effects 18 to 19 ms, twice 35; without 18 to 20 (laptop: 75 to 92). First crash after joining: 82 ms, with Studio at 33 fps |
| Settings | Shake off: camera roll 0.00 (on: 1.1 to 1.6 degrees). Speed effects off: blur 0 (on: 8 to 10) |
| Wall mark | Flat, right way out, gone after 40 s. No flicker close up; from 60 studs on it was not drawn at low graphics |
| Second player | Sees 8 of 8 crashes (60 to 200), with chips and mark. In the first run, before the fix, one of four was missed |
| Chase | Ram at about 200 counts once (100 -> 90). Wall crash, launch and drift exit beside the car: no ram |

- **iPad test online: the owner says it went well** (asked for: Kaze RS and Rengoku V12, one hard wall crash, one scrape along a rail). `TestSave` off again in the branch.
- Not tested on the PC: dealership showroom floor, scrape along a rail in the city, sparks seen from the second screen as a picture.
- Pictures: `Assets/Previews/2026-12-31_crash/06` and `07`.
- **Next:** publish on the owner's yes, iPad test.

## 2026-12-31 — driving-15: wall crashes tested in Studio on the owner's laptop and approved as driven (branch `wall-crash`) [task driving-15]
- Local file `game file.rbxl`, Rojo for it only, owned cars on a flat test plate with concrete walls and a metal rail made in the
  playtest. Local only, not committed: LookAssets ids that load here (new crash keys empty), TestSave, DataService.
- **Fixed:** a 30-degree wall spun the car 62 degrees in 0.4 s (the corner's contact). Now the turn rate stays within
  `SPIN_MOST` for `CALM_TIME = 0.45` s after a hit on your own car: 24 degrees. Sparks were thin white-grey streaks:
  `SPARK_BRIGHT` 3 -> 1.6, `SPARK_SIZE` 0.22 -> 0.3 (still read whitish in daylight). Studio-only print of each hit (`[WallCrash]`).

| Check | Result |
|---|---|
| Head-on 40 / 100 / 200 | 1 hit each (into 47, 99, 198), bounce 7.5 / 15.8 / 16.0, lift at most 2.5, never through, S backs off. A second small hit (20-29) when W stays held and the car rolls back in |
| 30 and 60 degrees at 100 | 1 hit each (into 50 / 87), slides on, turns 24 / 35 degrees (30 degrees was 62 before the fix) |
| Rail scrape 89-142 | Sparks on the touching side for the whole scrape, no hit counted; **hard to see from the chase camera** |
| No false hits | Hard braking from ~150, drift with a big slide, fall off the plate and landing: 0 hits. Not tested: kerb, slope, tunnel, other car, garage door |
| Sparks, dust, bits | Dust and wall chips clearly seen; dust light grey (wall colour mixed in); bits fade after ~5 s |
| Shake, blur | After 10 crashes the camera is where it was (pitch -17.99 vs -18.00, roll ~0); blur off afterwards. Settings switches read in code, not clicked |
| Car | 10 crashes: no part, size, colour or material changed |
| Second player, chase | Not tested (one window) |
| Frame rate | This laptop runs ~32 ms per frame in Studio anyway; at 200 the contact frame is 75-92 ms even with Low effects (engine collision), effects add ~1 slow frame. 40 and 100: no hitch |

- Keywords: 1 yes, 2 left out (owner), 3 yes (bounce, turn), 4 yes, 5 yes head-on/glancing, scrape sparks weak to see, 6 yes,
  7 no (pictures not uploaded: no mark), 8 yes, 9 yes, 10 yes on hard hits.
- Pictures: `Assets/Previews/2026-12-31_crash/`.
- Changed numbers (top of `WallCrashController.luau`): new `CALM_TIME = 0.45`; new `SPARK_BRIGHT = 1.6` (was 3), `SPARK_SIZE = 0.3`
  (was 0.22). Everything else as written.
- Not tested: false hits on a kerb, 13 % slope, tunnel, another car, garage door; second player; chase (wall crash next to
  another car); frame rate in the city at night; clicking the shake/blur settings; the wall mark (pictures not uploaded).
- Owner drove it and approved (31 Dec): "the wall crash looks beautiful", kept exactly as driven.
- Next, on the friend's PC: upload Spark.png and the 3 Impact pictures, fill in `LookAssets`, publish.

## 2026-12-31 — Crashes into walls (branch `wall-crash`, driving Claude). Compiled, not run in Studio
- **Owner's 10 keywords:** `Assets/Look/KEYWORDS_CRASH.md`. New `WallCrashController` (detects hits on every screen by itself, nothing over the network).
- Bounce and turn, directional sparks, scraping sparks, dust, chips of the wall, wall mark, shake, short blur. **The car itself never changes** (owner: "No need to change the car visually"): dents and scratches were written and taken out again.
- **Open:** everything in Studio (task `driving-15`), 4 pictures without ids.

## 2026-12-31 — driving-13: the owner drove his car speeds on his laptop and approved them (branch `car-speeds`) [task driving-13]
- Set up in the local file `game file.rbxl` (PlaceId 0), Rojo for that file only. Local only, not committed: `LookAssets` from
  `driving-look-wip`, `TestSave = true` (plus the place check, no Puroton/Rengoku and no locked displays in `DataService`),
  and the `BuildCars` rolling-out brake line patched into the 18 cars of that file (reverse from any gear was already in them).
- Measured on a 10,000-stud flat plate made in the playtest, real W held, own car (not a world spawn). 0-100 = 0 to 99.2 studs/s
  from the key press (includes A-Chassis's 0.4 s throttle build-up).
- **Calibrated:** Shiden with the Rengoku V12's numbers did 2.73-2.82 s for 2.5 (+9 %; TCS active 0.9-1.3 s, ~0.3 s per gear
  change). Rear grip 2 did not help (2.82). Added a launch push: `CarStats.TuneLaunchPush = 8 x (2.9 - Acceleration)` studs/s²
  (Rengoku 3.2, Puroton 2.4, Fujin 0.4, all others 0), applied in `DriftController` only with throttle, on the ground, in grip
  mode, not drifting/boosting, below 99.2 studs/s. With it: 2.44 s. `ACCEL_K`, gearing and redline unchanged.
- Rolling out from 140 studs/s to standing: 3.4-3.8 s (target ~3.5).
- Open point asked, no change wished: Shiden stays 3.0 s (slower off the line than Kitsune, Kurokami, Fujin).

| Car | Class | Top speed km/h (measured) | 0-100 s (measured) |
|---|---|---|---|
| Kaze RS | Stock | 145 (143.3) | 5.4 (5.67, +5 %) |
| Shinobi | Stock | 140 | 5.8 |
| Kuro | Stock | 135 | 6.5 |
| Kuro Ryū | Street | 160 | 5.0 |
| Kaminari GT | Street | 165 | 4.3 |
| Oni R | Street | 170 (168.3) | 3.4 (3.39) |
| Shogin | Street | 160 | 5.2 |
| Raikou | Sport | 180 | 4.8 |
| Oni V8 | Sport | 185 | 3.8 |
| Ryūjin | Sport | 185 | 3.9 |
| Raiden 8 | Sport | 180 | 4.6 |
| Hayate | Sport | 190 (188.6) | 3.0 (3.03) |
| Kitsune | Super | 225 (223.2) | 2.9 (2.92) |
| Arashikage | Super | 200 | 3.2 |
| Kurotora | Super | 210 | 3.1 |
| Kurokami | Super | 215 | 2.9 |
| Fujin | Super | 220 | 2.85 |
| Shiden | Hyper | 240 (238.1) | 3.0 (3.05) |
| Puroton | Hyper | 245 (243.3, Shiden with its numbers) | 2.6 (2.56, with push) |
| Rengoku V12 | Hyper | 250 (248.3, Shiden with its numbers) | 2.5 (2.44, with push) |

- Distance to top speed: Kaze RS 1,049 studs (12.5 s), Oni R 1,027 (9.6 s), Hayate 1,232 (10.2 s), Kitsune 3,315 (17.6 s),
  Shiden 4,002 (23 s), Rengoku numbers 2,874-2,917 (17 s).
- Problems seen: a car spawned far from the player (streaming) gets a broken A-Chassis interface (car does not drive); only with
  the test rig's remote spawns, not in normal play. Fujin's 0.4 push and drifting with the push on were not measured.
- Next: the friend's part (`tasks/driving-14.md`).

## 2026-12-31 — The owner's speeds for all 20 cars (branch `car-speeds`, driving Claude). Simulated, not run in Studio
- `CarCatalog`: top speed 135 to 250 km/h (was 110 to 210), 0-100 in 6.5 to 2.5 s (was 7.5 to 3.2). Chases, contracts and driving income read the same numbers.
- `SimHandling` now runs six cars up to 245 studs/s: all checks pass; highest ram measure 7.7 (limit 10).
- **Open:** whether engine, grip and gearing reach them; crashes and loading at 250 km/h. Task `driving-13`.

## 2026-12-31 — Free cam also online, for chosen accounts only (branch `driving-release`; the user's wish, changes the task's "Studio only")
- F7 works in live servers for the place's owner and the ids in `Config.FreeCamUsers` (empty); nobody else. The panel's Cam row (smoothness, glide time) stays Studio only.
- Tested in Studio: loads without errors, on and off, the owner is recognised. Online in CarGame_MapV2: F7 works (user).
- **Background blurred all the time (user, online): fixed.** `SettingsController` switched on every DepthOfField whenever settings arrived, so also the showcase camera's blur and the map's own (set to off). Blur is now only on while the showcase camera runs. Checked: joining, changing a setting, showcase, free cam.
- **Your car moved with W/A/S/D in the free cam (user, online): fixed.** A-Chassis's own `ControlsOpen` switch and `DriftController` ignore the keys while it is on; a moving car rolls out. Keys held one by one and Shift+W+A: car stands still; drives again after F7.
- **New key C (user's wish): cinematic view.** The showcase camera's circle with blur, round the followed car, else yours, else the nearest. C or any moving key ends it. The idle showcase camera works as before.
- **Published in CarGame_MapV2 and good (user).** Test save off again in Studio; the online version keeps it on.

## 2026-12-31 — freecam-pc: free cam checked in CarGame_MapV2 on the friend's PC (branch `driving-release`, Studio only)
- **F7, F4 > Cam > Free cam:** on and off; normal camera and walking (or driving) back afterwards. F7 pressed by hand, the rest with real keys.
- **W A S D, Q, right mouse button, Shift, Ctrl:** work. **E did nothing** while your character stood beside a "press E" prompt (it spawns at the garage terminal): prompts are off while the free cam is on. Fixed.
- **F, G:** follows a car driving 50 studs/s at a steady 31 studs; G stops.
- **1, 2, P:** smooth 6 s glide between the two spots (by hand).
- **H:** hides every menu and brings exactly the same ones back, on foot and in a car.
- **Z, X, R, Space:** work.
- **12 s without input, sitting in a car:** the showcase camera stays away, and still starts after the free cam is off.
- **Also fixed:** F7 while the showcase camera was already circling left the camera stuck after switching off (`FreeCam.luau`).
- Test save off again, nothing published. Not tested: filming from a second window in a two-player test (memory is tight on this PC).

## 2026-12-31 — driving-12: new driving and look in CarGame_MapV2, tested in Studio and on the iPad (branch `driving-release`). Done
- **Pictures:** all 14 uploaded, ids in `LookAssets`, all load. `GlossPaint` run on 20 cars (4 to 6 painted parts each). `LightingStyle` Realistic (was Soft).
- **Rolling out:** goes through the chassis brakes now (`Handling.CoastBrake` 0.32, built up over 0.3 s; Drive patch in `BuildCars` and in the 20 cars of the place). Shiden, real W let go: **143 → standing in 3.5 s, about 1.8 s from 70** (old way here: still 33 studs/s after 8 s from 145; on the laptop 4.8 s from 139). No locked wheels, no jerk, 0 while DRIFT is held.
- **Brake lamps, two players:** dark while rolling out, on both screens. Rolling out slows a car nearly as hard as braking, so others could no longer work it out from the speed: the driver's client now sends the pedal (new remote `SetBraking`, driver only, attribute `Braking`). The other player sees red 0.1 to 0.2 s after the pedal (at 15 fps).
- **Headlights:** off at spawn; L, button click, D-pad down and phone tap work; the other player sees them. Button moved clear of the spawn messages (PC) and SORA (phone).
- **Ram in a chase, two players:** counts once (100 → 90 HP).
- **Drift, boost, reverse, smoke, skid marks, garage out, repaint, showcase camera:** work.
- **Spawn zone:** disc was still flooding streets (Neon glows whatever its transparency); SmoothPlastic now, no flood.
- **Night and day:** readable, nothing blinding. The new night sky is nearly black, because Roblox dims sky pictures to about 15 % at night: needs brighter pictures. Black cars stay dark from the side at night.
- **Frame rate, night, city, driving at 60:** graphics level 21: Realistic 39/41/36, Soft 35/40/44; level 3: Realistic 63 and 37, Soft 50 to 76 (PC in use meanwhile). No clear cost, Realistic stays.
- **World cars vanish here too, on purpose:** `CarSpawnService` `update()` removes a spawn after `Spawn.DespawnAfter` = 120 s without bids. Not changed.
- **Switched off:** nothing.
- **Not tested:** the brake pedals on a real touch screen (the emulator hides them; same brake value as the keys), more than two players.
- **Test save:** stays ON when publishing, against the task's text (owner's decision): the place shares the real player data.
- **iPad test in the online CarGame_MapV2:** good (owner). Test save off again in Studio afterwards; the online version keeps it on.

## 2026-12-31 — Everything for the online test place in one branch (`driving-release`, driving Claude). Compiled, not run
- Merged: `driving-look-wip` (approved driving, lights, look, the owner's four findings) and `cars-hyper` (Puroton, Rengoku V12).
- **Spawn zone disc:** nearly clear now; with Realistic lighting it flooded whole streets cyan (seen on the laptop, 31 Dec).
- **Not solved:** rolling out is as long as before above 20 studs/s; A-Chassis's wheel motors cancel a push on the body. Task `driving-12` has the way to fix it.
## 2026-12-31 — Free cam for reels (Studio only) [branch freecam]
- New `src/client/FreeCam.luau` + a "Cam" row in the dev panel (F4) and F7 to toggle. Studio-only (RunService:IsStudio()).
- WASD/EQ move, right mouse look, Shift/Ctrl/wheel speed, Z/X zoom, R level, Space freeze, H hides all UI,
  F follows the next car (G stops, wheel/W/S distance), 1/2 save points and P glides between them (time in the panel),
  smoothness Snappy/Smooth/Drone.
- Written in chat, not yet run in Studio: first playtest is the test.
- **Studio check (2026-12-31, merged into `driving-look-wip`):** F4 shows the Cam row; the Free cam button reads ON/off.
  F7 did nothing at first: Roblox's core scripts mark F7 as already handled, so the `not processed` check dropped it.
  Fixed (F7 can't type into a text box). After the fix: F7 on → Scriptable camera, W/E fly; F7 off → normal camera,
  walk speed back. No free-cam errors in the output. Tested in the local place file: this laptop's Studio account
  can't open CarGame_MapV2 (only CarGame_LaptopTest is shared with it), so Rojo could not sync to MapV2 here.

## 2026-12-31 — The owner's findings: camera, rolling out, paint, headlights (branch `driving-feel`, driving Claude). Compiled, not run in Studio
- **Showcase camera** swings back round the car to the view from before; driving works at once.
- **Rolling out:** with the throttle let go the car slows by 14 + 0.16 x speed studs/s². Simulated from 120 studs/s: 4 to 5 s instead of 15 to 39 s (depends on A-Chassis's own drag, not measured). Drift checks (`SimHandling`) all pass.
- **Paint:** deeper colours on the car (`CarLook.PaintTone`), a little metal in the paint and an uneven gloss (pictures not uploaded yet).
- **Headlights:** off by default, L / D-pad down / button; new remote `SetHeadlights`, driver only.
- **Open:** everything in Studio, task `driving-11`.

## 2026-12-31 — driving-11: the owner's four findings checked in Studio (branch `driving-look-wip`, owner's laptop). 60 minutes, partly done
- **Before:** round 3 pushed; `origin/driving-feel` merged cleanly; backup `D:\Claude\projects\backups\2026-12-31_driving-11_game-file_before.rbxl`; Rojo (place 0 only) connected; `GlossPaint` run again (18 cars; `PaintMetal` and the night sky ids still empty, so those parts stay off). Place saved locally, never published.

| Check | Result |
|---|---|
| Rolling out, Shiden on the test plate, real W let go | **After** (Coast 14, CoastSpeed 0.16): 65 -> 3.8 s, 136 -> 4.8 s, 190 -> 6.1 s; eases out, stays standing, no creeping back (lowest -0.01). **Before** (Coast 0, set live): 73 -> about 4 s, 139 -> 4.8 s. |
| Does Coast act? | **No, above ~20 studs/s.** Speed every 0.5 s from 73 is the same with and without it for 2 s (73, 55, 40, 26); it only shortens the last metres (15.5 -> 7.5 vs 17.3 -> 15.9). Likely A-Chassis's wheel motors set the speed and cancel a force on the body. Not tuned further: a fix belongs in the A-Chassis gearing/brake, not in the push force. |
| Headlights: L key | **Yes.** Off when the car comes out; L turns lamps, light and 2 beams on; "LIGHTS ON [L]" shows; the server gets `Headlights=true`; other cars stay dark; L again turns them off. |
| Headlights: button, gamepad, phone, chat box | Not tested |
| Showcase camera way back | Not tested (the car despawned during the test) |
| Brake lights with 2 players | Not tested |
| 16 colours + white | Only the Shiden's default purple seen at night: rich, not glowing (`01`) |
| Night sky, open driving-9 items, frame rates | Not done |

- **Blocker found:** world-spawned cars (DevCommand Spawn) disappear after 1 to 5 minutes, also with `DespawnAfter`, `Countdown` and every `AbandonTime` set to 1e9 in the playtest. Not found which service removes them (not `CarSpawnService` despawn, not the abandon timers). Every long test here lost its car.
- **Test artefact, maybe a real problem:** while a world spawn counts down, a 600-stud `SpawnZone` disc (ForceField, 30 % see-through) at road height floods the whole street cyan with Realistic (`02`). Hidden on my client for the pictures. Worth checking whether players see it like this.
- **Next:** find what removes world cars (or test with an owned car), then the showcase camera, colours, the rest of the headlight inputs, sky, frame rates.

## 2026-12-30 — driving-9 round 3 of the car look: the real city at night, Realistic (branch `driving-look-wip`, owner's laptop). 45 minutes, not finished
- **Where:** Midtown street south of the turnaround pad (car at 16, 22.5, 2635 facing south, street lamps on both sides), night, `LightingStyle` Realistic in the local copy only. Previews in `Assets/Previews/2026-12-30_beauty-city/`.
- **Black car:** with the same lamps, the test colour (30,32,42) makes the front and side readable (`02`, `03`); Midnight (18,18,24) stays a silhouette from the side (`04`). Only reflections show on near-black paint, so I added light where its reflection reaches the camera: the key lamp now sits 7 studs toward the camera and 8 up. In the live prototype that made Midnight readable from the side and front (`05`, `06`).
- **White car:** the glow came mostly from the night light itself, not the lamps (`08`, lamps off). White now gets almost no studio light: lines visible, nothing glows (`00_white_before_after`).
- **Blue pools:** rim lamps 5.5 behind, 4.5 to the side, 6.5 up, range 9.5: the pool is mostly hidden under the car.
- **Numbers (`CarBeautyController`):** `STUDIO_RIM` 0.7 -> 0.2, `STUDIO_DARK` 2.5 -> 9, `STUDIO_KEY` 0.3 -> 0.05 with new `STUDIO_KEY_DARK` 22. Light per lamp = base x (1 + dark x darkness of the paint): Midnight gets rim 1.9 and key 1.1 (as before), white rim 0.3 and key 0.1.
- **Open problem:** with the final code in a fresh playtest, Midnight's front is readable (`10`), but its side is still dark (`12`). The lamps were at the prototype's positions and brightness; the cause is not found yet. The key lamp also lights a small patch of road in front of a black car.
- **Test problems, not game bugs:** world cars disappeared after 1 to 3 minutes; this playtest also set the Steal and Contracts `AbandonTime` high, and then the cars stayed. The Studio MCP tool resets a Scriptable camera after each command; a camera bound before `CarBeauty` (Camera + 1) fixed it.
- **Not done:** lights gliding over the body, flames, smoke, rim blur, shadow, Low effects, chase and menu, all frame rates. City brightness with Realistic: the street looks good, the shop fronts are bright (note only).
- **Place:** saved (local file, never published).

## 2026-12-30 — driving-9 round 2 of the car look: Soft against Realistic, studio lamps tuned (branch `driving-look-wip`, owner's laptop). Not finished: 45 minutes ran out
- **Owner:** keep the lamp numbers, push this to `driving-look-wip` (not `driving`), next round in the real city with Realistic.
- **Done:** round 1 committed, `origin/driving-beauty` merged (its `LookAssets`; studio constants taken from it), backup `D:\Claude\projects\backups\2026-12-30_driving-9_game-file_before.rbxl`, `GlossPaint` run again (18 cars, new flake, `Metal` on rims, discs and chrome), `LightingStyle` Realistic in the local copy only. Pictures on the test plate at night: black Kitsune, white Kaze RS, red Shiden. Previews in `Assets/Previews/2026-12-30_beauty-wip/`.

| Picture | Soft | Realistic |
|---|---|---|
| Red Shiden | flat paint, no highlights | highlights on bonnet, roof and doors: clearly better |
| White Kaze RS | glows white all round (old numbers) | lines visible after the tune, bonnet still a bit hot |
| Black Kitsune | silhouette | roofline and windscreen catch light in one picture; front and side still dark |
| Ground | big teal pool from the studio lamps | smaller, a teal ring still shows |

- **Changed (`CarBeautyController`):**
  - `STUDIO_KEY` 0.7 -> 0.3; the key no longer gets the dark-paint gain (on black paint it only lit the road).
  - `STUDIO_RIM` 1.5 -> 0.7, `STUDIO_DARK` 1 -> 2.5 (rim light only).
  - Rim lamps 11 -> 7 behind the car as the camera sees it, 8 -> 5.5 to the side, 6 -> 7 up, range 20 -> 12: the car hides most of their pool.
  - Key lamp 9 -> 6 back, 7 -> 6 to the side, 7 -> 11 up, range 18 -> 15.
  - `EXHAUST` for Kitsune, Kaze RS and Shiden, measured from rear pictures (the `Exhaust` part is only a sound emitter at the same spot in every car). The other 15 cars still use the body-size guess.
- **Problems:**
  - The lamps follow the game camera. My first test camera ran after it, so they lit the car for a view behind it; some tuning pictures were wrong. Fixed with a Scriptable camera for the last run.
  - Light-shaft picture 70723832126186 (and 94553745090105, not ours to name) fail with "No asset content representation found".
  - World test cars despawned twice (fixed per playtest by raising `DespawnAfter`).
  - Exhaust parts can't be measured by raycast (hull collisions) or EditableMesh (no permission to load the asset).
- **Not done:** side at speed, passing lamps on the body, beams, glow, flames, rim blur, smoke at 60, shadow from the side, Low effects, chase and menu, all frame rates. Next: the owner's round 3 list.

## 2026-12-30 — The complete look of the cars (branch `driving-beauty`, driving Claude). Compiled, not run in Studio
- **Owner:** cars must be breathtaking to look at, standing and driving.
- **New `CarBeautyController` (client only):** lamps that glide over your car at night, two studio lamps at a standing car, headlight beams and glow, boost flames, showcase camera after 8 s without input (setting "Showcase camera"). No physics, nothing over the network, Low effects switches all but the camera off.
- **`GlossPaint`** also does rims, chrome, brake discs (polished metal), tyres (rubber) and glass.
- **Simulated:** passing lamps at 15 to 220 studs/s: at most 1.5 slow waves per second, total light never below 80 % of its peak.
- **Open:** three pictures without ids (`Metal`, `Light_Shaft`, `Glow`); exhaust positions per car; everything in Studio. Task `driving-8`.

## 2026-12-30 — Tyre smoke, skid marks, blurred rims, speed view (branch `driving-motion`, driving Claude). Not run in Studio yet
- **Owner:** his 11 keywords (`Assets/Look/KEYWORDS.md`) are the measure for all visual work. This covers 10 volumetric smoke, 11 per-object motion blur, and the skid marks of 4 (drawn to look like rubber, not a real scan yet).
- **New:** `MotionController` (client only, works from how each car moves), 4 pictures in `Assets/Look/`, ids in `LookAssets`, setting "Speed effects". Without the ids: Roblox's own smoke, plain dark marks, no rim blur, no streaks.

## 2026-12-30 — Glossy paint, metallic sparkle, soft shadow under the cars (branch `driving-paint`, driving Claude). Not run in Studio yet
- **Owner:** tail lights approved (17:44). Next step of his reference (clearcoat, ambient occlusion, reflections). Chosen for him, he can still change it: the same gloss on every car, a fine sparkle from Sport up.
- **New:** `Assets/Look/` (3 pictures), ids in `shared/LookAssets`, `tools/GlossPaint.luau` (edit mode, after every `BuildCars`), `CarShadowController`, `EnvironmentSpecularScale` 1 in `LookController`. Roblox has no real clear coat in published games yet; this imitates it.

## 2026-12-30 — Tail, brake and reverse lights with a red shine on the road (branch `driving-lights`, driving Claude). Not run in Studio yet
- **Owner:** approved the handling and drift (16:41). Next step of his reference: glowing red tail lights that shine on the road. No indicators, no hazards.
- **New:** `CarLightsController` (client only): red only while braking or reversing, day and night (owner, 16:45), dark otherwise; the white lamps light when reversing. Cars on display stay dark too (`LightingController`). Other cars' braking is worked out from how they slow down. One spot light per car, for the nearest 6 (Low effects: 1).
- Car templates unchanged, nothing to rebuild.
## 2026-12-30 — Two new Hyper cars: Puroton and Rengoku V12 (branch `cars-hyper`, task cars-hyper)
**Done** (CarGame_MapV2 only, nothing published)
- Uploaded 2 models and 8 paint maps (same owner as before); ids in `tools/CarAssets.luau`. `ImportCar` passed all checks on the first run (37 and 38 parts); no check changed.
- `BuildCars` built only these two: 20 cars. Backups: `2026-12-30_cars-hyper_before.rbxm` and `_after.rbxm`.
- **Seat, one round:** the Puroton driver's hand and sleeve came through the door. `SEAT_X` Puroton = -0.97 (was the usual -1.32); both are inside now. Rengoku V12 stays at -1.1.
- Rojo now sends this branch to CarGame_MapV2, so the place also has the brake and reverse lights from `driving-lights`.

**Tested** (solo, test save local only; off again, not committed)
- **Real keys, flat plate, 60 fps:** spawn, drive (to about 186), steer, brake, reverse, one drift each. No part moves out of place, no grey or untextured part.
- **Paint:** body and doors change, on the Puroton the wing too; glass and trim stay; the engine cover stays black. Goes back.
- **Night:** headlights on. Tail lamps dark while standing and on the gas, red while braking; white reverse lamps only in reverse.
- **Puroton driver:** on the seat, behind the windscreen frame, no leg or shoe below the car, hat visible.
- **Rengoku V12 driver:** head and hair under the roof and inside the side windows, hat hidden, back after getting out.
- **Test save:** 20 different cars.

**Seen, not changed**
- **Tail lamps are also red in reverse**, not only while braking. That is how `CarLightsController` is written.
- **Rengoku V12, lowest black trim:** about 0.01 above the ground at rest and up to 0.1 below it in a hard start or stop (measured by bounding boxes, which read a little low). Puroton: never below.
- **Hands** lie in the lap below the wheel, the usual pose. The red suspension springs show through the Rengoku's windscreen, as in other cars.

**Not tested by me:** phones, driving in the city, other avatars.

**iPad test (2026-12-31), published together with the sakura polish of the map:** "done and good", no details per car. `TestSave` off again in the open place.

**Next:** the owner saves the place and doesn't publish. Previews: `Assets/Previews/2026-12-30_cars-hyper/` 01–05.

## 2026-12-30 — driving-5: new driving in CarGame_MapV2, short playtest good, reverse bug fixed, published and driven (branch `driving`)
- **Before:** Hanamori streets saved, their iPad test good, `TestSave` was off. Backups `2026-12-30_driving-5_scripts_before.rbxm` and `_CarModels_before.rbxm`. `driving-exit` was already merged.
- **Arrived by Rojo (this place only):** `HandlingLogic`, `LookController`, `Config.Stability`; the map (`City`, `MapV2Client`) is unchanged. `TestSave` on locally, true in the playtest.
- **Bug fixed, no reverse after a wall:** after a head-on at 60 the Shiden stood in 2nd gear and S did nothing. A-Chassis reverses only from 1st and shifts down only above 5 studs/s; it showed here after a wall at 60, where the car stops dead (probably the new bumper box, not compared with the old scripts). `BuildCars` now lets it reverse from any gear; the same line is changed in the 18 cars of this place.
- **Every other place needs this too** (normal place, the laptop copy): the line sits in the cars, not in `src`. Run `BuildCars` there, or replace `_CGear==1 and _InBrake > 0 and _Velocity.Magnitude < 5` by `_InBrake > 0 and _Velocity.Magnitude < 5` in each car's `A-Chassis Interface.Drive`.

| Test (Shiden, real keys; W held) | Result |
|---|---|
| Spawn | `CarBumper` there, group `CarBumper` |
| Drift from 100, released | straight after 0.25 to 0.27 s (48 to 52 fps) |
| Rail 3 high at 45 degrees, 60 and 100 | slides along, never over, upright 0.96 or more, 70 and 77 studs/s a second later (38 to 48 fps) |
| Kerb 0.8 high | over it, upright 0.98 (45 fps) |
| Kita tunnel from 60 | 4 of 4 clean, up to 110 (46 to 60 fps) |
| Own garage in and out (also Kaze) | good |
| Wall at 60 and 100, then S (also Kaze) | backs out every time after the fix |
| "Cinematic colours" on and off, day and night | changes and comes back |

- **Frame rate:** some runs were below 50 fps, so their times are only a guide. Straight after a teleport the car twice stopped dead in the tunnel with nothing there; with the area loaded it never did.
- **Errors:** none from the new scripts. `PlayerDots` drops up to 4 events while the client starts.
- **Not tested here:** crashes between players, chases, rams, phone. See the next line.
- **Published and driven:** the user published CarGame_MapV2 with the test save on and tested it: "it went rlly good". No details on the single points (roof after crashes, rams on a drifting car, close passes, phone). `TestSave` is off again in the open place; the online version still has it on.

## 2026-12-30 — driving-4b: drift exit approved by the owner (branch `driving`, owner's laptop)
- **Merged** `driving-exit` (fast-forward): after a drift the nose stays where it points and the path turns to it (`ExitTurn` 3.5, `ExitForce` 500, new `ExitRamp` 0.1).
- **Checked:** Rojo synced it into the local `.rbxl` copy; a playtest starts with every service up and no new errors.
- **Owner drove it in Studio and approved it.** No numbers tuned in this round. Nothing published.

## 2026-12-30 — After a drift the car goes where its nose points (branch `driving-exit`, driving Claude). Not run in Studio yet
- **Owner, after driving driving-4:** when DRIFT is let go, "the direction where facing right now should become the direction the car continues in".
- **Changed:** the nose no longer swings back (`ExitAlign` removed); the way it travels turns to the nose, `ExitTurn` 1.5 -> 3.5 rad/s, `ExitForce` 500, building up over `ExitRamp` 0.1 s. The crash check in `DriftController` leaves out what our own forces changed.
- **Rams:** `ChaseService.isDriftExit`: a path that turns to the car's own nose at the same speed is no knock.
- **Simulated only:** half a second after the release the car travels within 5 degrees of where the nose pointed.

## 2026-12-30 — driving-4 first measurements: drift exit, wall, guard rail, drop (branch `driving`, owner's laptop). Partly done
- **Setup:** merged `driving-stable` into `driving` (after pushing the LeaderboardService fix). Local `.rbxl` copy, Rojo serving PlaceId 0 only, nothing published. Measured on a flat plate made inside the playtest, real keys, Kaze RS at top speed (107 studs/s). No numbers changed.
- **Note:** world-spawn test cars despawn on their timer mid-run; one run was lost to that and repeated.

| Test (target) | Kaze RS [107] |
|---|---|
| Release Shift, W held: slip under 5 degrees (0.45 s) | 0.28 s, no wobble (0 sign flips, back to 3.4 at most), speed 121 % |
| Drift path after 2 s (driving-3: at least 100) | 117 degrees |
| Building wall, 90 degrees (never over, never on roof) | stops flat, rises 0.1, upright (0.99) |
| Guard rail 3 studs high, 20 degrees (slides along) | slides along, 96 studs/s after 1 s, rises 0.2, not over |
| Drop 40 studs (lands on wheels, bounce at most 3) | air 0.76 s, lands upright (tilt at most 0.93), **bounce 3.9** |

- **Not done yet:** Shiden; 60 and 100 studs/s; rail and wall at 45; kerb; 15-stud drop; slope; R on the roof; garage and tunnel; two-player crashes. Next: the owner drives, then these.

## 2026-12-30 — Cars stay on their wheels; shorter slide after a drift (branch `driving-stable`, driving Claude). Not run in Studio yet
- **Owner, after driving driving-3:** the drift is "really better", he is "really happy". Two things left: after releasing DRIFT the car goes on that way for a bit; "ragdolling is a huge problem".
- **Slide:** `ExitTurn` 0.8 -> 1.5 rad/s, own cap `ExitForce` 190. Simulated: straight after 0.28 to 0.43 s (before 0.35 to 0.52).
- **Tumbling** (`Config.Stability`, `DriftController`): cars weigh 35 instead of 196 (A-Chassis), so they floated: 85 more in the air. Roll and pitch are turned back to the road, and cut right after a hit.
- **Rails and walls** (`VehicleService`): new invisible box `CarBumper` from 1.5 above the ground, for the world only. Next: task `driving-4`.

## 2026-12-30 — Drift: tyres first, then the body, and it goes round the corner at speed (branch `driving-drift`, driving Claude). Not run in Studio yet
- **Owner, after driving:** handling "really nice and responsive". Drift: the whole car changes direction at once, he wants only the tyres to turn on the key; at high speed the car keeps going in one direction.
- **Changed:** nose and curve build up over `DriftBuild` 0.5 s; the front wheels keep a wide lock in a drift (`WheelDriftSteer`); the path turns by `DriftTurn` instead of the car's grip; after the drift the car goes where the nose points (`ExitTurn`).
- **Ram check:** `ChaseService` takes off what the same time just before had, so an even swerve of any strength is no knock.
- **Simulated only** (`tools/SimHandling.luau`): path at 200 studs/s 84 degrees in 2 s (before 43), at 100 118 (before 77 to 88); nose after 0.25 s 16 to 21 degrees (before 35 to 44). Next: task `driving-3`.

## 2026-12-30 — Swerves no longer look like rams; cinematic colours merged (branch `driving`, driving Claude). Not run in Studio yet
- **Ram check:** `ChaseService` looks for a change of `HitJumpSpeed` within the new `HitJumpSpan` 0.07 s (was 0.1 s). A knock takes about 3 frames; the hardest swerve measured (117 studs/s^2) reaches 8.2 in that time. Cars keep their grip. Checked on made-up speed records at 30, 40 and 60 fps only.
- **Merged** `driving-look` (LookController, setting "Cinematic colours"). Next: task `driving-2`.

## 2026-12-30 — New handling and drifting: tested in Studio and tuned (branch `driving`, task driving-1). NOT finished: the ram check still fails
**Done** (private copy CarGame_DrivingTest only, nothing published)
- **Bug fixed, wrong tyres after changing cars:** A-Chassis keeps the old car's interface for 10 s, and `DriftController` could take its tyre table and steer values from there. The new car then kept its full grip in a drift. It now takes the interface that belongs to the car.
- **Touch steering** reads `SteerT` (the button) instead of `SteerC`, which adds A-Chassis's own countersteer: up to -0.49 after letting go in a drift, close to the -0.5 that swaps sides.
- **`Config.Handling`** (3 rounds, the last one kept): `TurnSnap` 14 → 24, `SideGrip` 7 → 3.5, `ExitForce` 48 → 22, `ExitAccel` 30 → 10, `WheelSpeed` 0.25 → 0.32, `WheelMinSteer` 40 → 12. Same values in `tools/SimHandling.luau`; its checks pass (run inside Studio).
- **Why round 3 and not round 2** (18 / 5 / 28 / 15 / 0.32 / 15): with round 2 the Kuro Ryu needs 0.20 to 0.40 s for its turn at 100 and top speed, and the Kaze's drift exit reaches 9.6.

**A-Chassis's source (step 2)**
- `SteerSpeed`, `ReturnSpeed`, `MinSteer` are read every tick: `startSession` is early enough, no car rebuilt.
- ESC brakes single wheels and cuts throttle in a slide, TCS cuts power. Both are off while the mode is not `grip` (`ESCThreshold` infinite, `TCSLimit` 100) and come back after it.
- `SteerC` is -1..1 at every speed, but late and with countersteer in it (see above).

**Measured** (real keys, flat test plate, final values; km/h, start speed in brackets)

| Test (target) | Kaze RS | Kuro Ryu | Shiden |
|---|---|---|---|
| Turn at 90 %, s (0.2) | 0.08 [51], 0.12 [97], 0.13 [108] | 0.08 [58], 0.13 [98], 0.15 [133] | 0.07 [67], 0.07 [100], 0.09-0.12 [206-208] |
| Straight again, s (0.25) | 0.12-0.13 | 0.11-0.14 | 0.11-0.14 |
| Front wheels at lock, s (0.12) | 0.08-0.12 | 0.08-0.11 | 0.08, **0.13 at top speed** |
| Slip over 15°, s (0.35) | 0.25 [54], 0.20 [97] | 0.23 [61], 0.20 [101] | 0.22 [67], 0.20 [102-105] |
| Slip from 0.5 s on (35-50°) | 35-39 | 42-45 | 40-43 |
| Boost, s after the key | 1.2 | 1.2 | 1.2 |
| Exit under 5°, s (0.6) | 0.35-0.40 | 0.36-0.46 | 0.43-0.46 |
| Lowest speed after it (90 %) | 99 % | 99 % | 100 % |
| Swap to left, s (0.8) | 0.35 [88-101] | 0.33-0.35 [93-95] | 0.33-0.35 [107-120] |
| Shift tapped 10 times | 10 of 10 | 10 of 10 | 10 of 10 |
| Ram, turning (< 9.5) | 8.5-8.7 | 8.5-9.3 | **9.8-10.8** |
| Ram, drift and exit (< 9.5) | 8.4-9.0 | 8.4-8.7 | 8.6-9.1 |
| Ram, swapping sides (< 9.5) | 8.5-8.9 | **9.2-10.6** | **9.5-9.6** |
| Ram, tapping Shift (< 9.5) | **9.6-9.9** | **10.6** | **11.6-11.7** |
| Frames per second, mean | 53-60 | 52-60 | 52-59 |

- **fps:** every result here has a mean of 50 or more. Several runs dipped to 40-49 for a quarter of a second, also when repeated, mostly drifts, swaps and taps.
- **Good on all three:** W + D from standstill, S + D backwards, Shift before the turn (slip over 15° 0.2 s after D), full lock at top speed (no flip), 13 % slope turning and drifting, crest at 103-138 straight and with D held (no pull in the air, lands upright). Shift never locks the camera.
- **Ram on the slope:** 8.8 / 9.4 / **9.8** turning. Drifting **9.5 / 10.5 / 11.4** (the faster cars reached the top of the hill in it).
- **Wall** head-on at 63 / 70 / 82 and at 105 / 114 / 136, and steering into it: stays a crash. Reverse worked every time.
- **Two players, T-bone** at 72 (Kaze) and 94 (Shiden) into a standing Kaze with a driver, also steering into it: the hitting car loses 40-53 studs/s, the hit car is thrown.
- **Phone simulator** (Kaze): steer button and DRIFT button work the same; letting the steer button go in a drift keeps the side. One touch at a time only, throttle by key.
- `TestDriftLogic` and `CarImpact.Check()` pass.

**Seen, not changed**
- **Reverse in 2nd gear:** a car set to a standstill by script while in 2nd gear can't reverse (A-Chassis shifts down only above 5 studs/s). No wall crash caused it.
- **`TestSave`** works only in CarGame_MapV2 (`DataService`), so in the copy the cars were spawned by script.

**Not tested:** city roads, a real phone, gamepad, other cars, a T-bone into a moving car, false rams counted by ChaseService itself.

**Next:** the owner decides about the ram check. The Shiden's sideways grip (91.5) plus its engine is over the limit by itself, so `Config.Handling` can't fix it: a lower cap on `TuneTurnGrip` in `CarStats` would. Then the owner drives.

## 2026-12-30 — New handling and drifting: code (branch `driving`, driving Claude). Not run in Studio yet
- **Owner:** the car must follow the key at once, DRIFT must respond, and after a drift the car must not hang sideways without speed.
- **New:** `shared/HandlingLogic` (turn, drift, exit), used by `DriftController`: keys read before every physics step, tyre grip faded, speed kept while straightening. `Config.Handling`, `CarStats` `TuneTurnGrip` / `TuneDriftAngle`. Shift lock off (`default.project.json`).
- **Simulated only** (`tools/SimHandling.luau`, a simple car model, 20 to 144 fps, tyres x0.7 to x1.3): all checks pass. Next: task `driving-1`.

## 2026-12-26 — Two new cars: Fujin (Super) and Shiden (Hyper) (branch `cars-in-game`, task cars-fujin-shiden)
**Done** (CarGame_MapV2 only, nothing published)
- Uploaded 2 models and 8 paint maps (same owner as before); ids in `tools/CarAssets.luau`. `ImportCar` passed all checks on the first run for both (40 parts each); no check changed.
- `BuildCars` built only these two. The Aurex Zenith template is removed: 18 cars. Backups: `2026-12-26_cars-fujin-shiden_before.rbxm` and `_after.rbxm`.
- No tuning needed, `SEAT_X` stays as it was.

**Tested** (solo, test save in memory only; off again and not committed)
- **Real keys, flat plate:** spawn, drive, steer, brake, reverse. No body part moves out of place, tyres on the ground, no grey or untextured part. Lowest trim of the Shiden 0.16 above the ground; on the Fujin nothing hangs lower than its rims.
- **Paint:** changes body, both doors and tailgate, nothing else, and goes back.
- **Night:** head and tail lamps glow on both.
- **Driver in the Shiden:** head and hair under the roof and inside the side windows, hat and shoulder pet hidden, no leg or shoe below the car. After getting out both are back.
- **Driver in the Fujin:** hat visible and inside the roof.
- **Road edge in Ginmon** (`ginmon_back`, 1.1 high), with the Kaze as comparison: off it and back on at 35 (scripted steering), and up it from a standstill with the real W key. None got stuck.
- **Test save:** 18 different cars, no Aurex Zenith.

**Seen, not changed**
- **A car standing with its nose right against the 1.4 high edge of `ginmon_dori`** (about (-885, 1583)) can't climb it from a standstill. All three do this, the Kaze too. Backing out works (tried with Kaze and Shiden).
- **Red suspension springs** show through windscreen and rear window from above, in the new cars and in Kurokami and Kitsune.
- **Fujin:** the flag on the test avatar's hat pokes through the roof and the shoulder pet through the door, as in the other low cars.

**Not tested:** phones, driving in the city by hand, other avatars.

**Next:** the owner saves the place and doesn't publish. Previews: `Assets/Previews/2026-12-26_cars-fujin-shiden/` 01–05.

## 2026-12-26 — Phone test with all 17 cars (branch `cars-in-game`, task cars-phone-test): good
**Result (owner):** "test over and it was good". No problems named; no details per car and no frame rate given.

**Before the test**
- `BuildCars` rebuilt Kitsune, Arashikage, Kurotora, Kurokami, Shogin, Ryūjin and Raiden 8. Backup: `2026-12-26_cars-phone-test_before.rbxm`.
- Playtest with `TestSave` on: `DataService.TestSave` true, $10,000,000, 17 different cars (16 on displays, one in the garage).
- The hat is inside the Kitsune (only the flag on top still shows). Rims of Arashikage, Kurotora and Kurokami are light silver, less white than before.

**After the test:** `TestSave` off again in the open place. The owner published CarGame_MapV2 himself; the version online still has the test save on, so real saves are not touched.

**Next:** the owner saves the place and doesn't publish.

## 2026-12-26 — The four Super cars, the driver's seat in every car (branch `cars-in-game`, task cars-super)
**Done** (CarGame_MapV2 only, nothing published)
- Uploaded 4 models and 16 paint maps (same owner as before); ids in `tools/CarAssets.luau`. `ImportCar` passed all checks on the first run for Kitsune, Arashikage, Kurotora and Kurokami; no check changed.
- `BuildCars` rebuilt all 17 cars; the Nyx Spectre is gone. Backups: `2026-12-26_cars-super_before.rbxm` and `_after.rbxm`.
- `SEAT_Z` stays **-0.1**, no tuning.

**Tested** (solo, test save in memory only; off again and not committed)
- **The four cars, real keys, flat plate:** spawn, drive, steer, brake, reverse. No body part moves out of place, tyres on the ground, no grey or untextured part.
- **Paint:** changes body, both doors and tailgate, nothing else, and goes back.
- **Night:** head and tail lamps glow on all four.
- **Driver in Oni V8, Kurokami, Kitsune, Kuro, Kaze RS:** against the seat back, behind the steering wheel and not in it, no shoe or leg below the car. Head and hat inside in four of them; **not in the Kitsune**, see below.
- **Rims by day:** Oni V8 dark grey; Hayate medium grey, clearly darker than before.
- **Getting out** (Kitsune): the player stands 6.7 beside the car.

**Seen, not changed**
- **Kitsune: an ordinary hat sticks out through the side of the roof,** which narrows a lot there. Tried live: the seat 0.35 further inward (X -0.97 instead of -1.32) puts the hat inside; 0.2 lower or 0.5 further forward doesn't. Only this car needs it, so `SEAT_Z` can't fix it.
- **Kurokami and Oni V8:** a corner of the test avatar's long coat comes through the door, in the Kurokami also a fingertip. A shoulder pet pokes through in the low cars, and the flag on top of the hat in most.
- **Kitsune's lowest trim** is 0.01 above the ground (bounding box, flat plate), as low as the Oni V8. Not driven in the city in this task.
- **Light rims** of Arashikage, Kurotora and Kurokami look nearly white by day; light silver in the previews.

**Not tested:** phones, the city, 2 players.

**Next:** the owner saves the place.

## 2026-12-26 — Spawn alerts show the distance again (branch `garage-paint`, merged into `cars-in-game`, task spawn-distance-1)
**Done:** every spawn banner shows the live distance from your character to the alert zone (not the exact spot), on foot and driving, e.g. "Kuro · 671 studs". One change in `SpawnAlertController.luau`. The merge had no conflicts.

**Tested** (CarGame_MapV2, solo, test save in memory only, off again)
- **Distance:** spawned through the dev panel's command. Driving towards a Kuro it went 671 -> 37 studs; an Aurex Zenith showed its distance in the same drive. Always the real distance to the zone, a few studs behind at 60 because it refreshes 10 times a second.
- **Entrance:** the Kuro slides in; the Aurex Zenith also pops, flashes and shines three times.
- **Bid panel:** opens on foot next to the car; a real click on BID counted. The longest text (distance, time, top bid, name) fits.
- `TestRarityText`: OK, 78 scripts.

**Not tested:** phone screens.

**Next:** the owner saves the place.

## 2026-12-26 — Phone test of the new cars and Ginmon (branch `cars-in-game`): good, nothing to fix
- **Result (owner):** "all good", as the answer to four questions: $10 million and 16 cars there, Ginmon smooth and right, Oni V8 and Hayate not scraping or getting stuck, nothing else wrong.
- **How:** published CarGame_MapV2 with `TestSave` on, checked in a playtest before publishing (`DataService.TestSave` true, $10,000,000, 16 cars). Real saves not touched. Afterwards `TestSave` off again in the open place; the version online still has it on.
- **Still open from cars-sport, known before the test:** the hat through the Oni V8's windscreen, and the light rims.

## 2026-12-26 — The five Sport cars, silver paint, credits page (branch `cars-in-game`, task cars-sport)
**Done** (CarGame_MapV2 only, nothing published)
- Uploaded 5 models and 20 paint maps (same owner as before); ids in `tools/CarAssets.luau`. `ImportCar` passed all checks on the first run for Raikou, Ryūjin, Oni V8, Raiden 8 and Hayate; no check changed.
- `BuildCars` built the five and rebuilt Oni R and Shogin in the darker silver. The `KestrelGT` template is removed. Backups: `2026-12-26_cars-sport_before.rbxm` and `_after.rbxm`.
- `SILVER` stays **0.65**, no tuning needed.

**Tested** (solo, test save in memory only; off again and not committed)
- **The five cars, real keys, flat plate:** spawn, drive, steer, brake, reverse. No body part moves out of place, tyres on the ground, no grey or untextured part.
- **Paint:** changes body, both doors and tailgate, nothing else, and goes back.
- **Night:** head and tail lamps glow on all five.
- **Driver in the Oni V8 and Raiden 8:** head under the roof line, no shoe below, nothing through the bonnet.
- **Silver by day:** Oni R, Shogin, Ryūjin and Oni V8 are clearly silver next to the white Kaminari GT.
- **Credits page:** opens from SORA, Guide, Start with a real click; all text fits. `Guides.Check()` and `TestRarityText` find nothing.

**Seen, not changed**
- **Oni V8:** an ordinary hat comes out through the windscreen. The driver sits ahead of the modelled seat, because every car uses the same seat Z (-1). Tried live: 0.9 further back (Z -0.1) puts the hat inside; only the flag on top still shows. Needs a seat Z per car in `CarSpecs`.
- **Very low trim:** Oni V8 0.02 and Hayate 0.05 above the ground (bounding box, flat plate; the Kuro has 0.12). They may touch on bumps; not driven in the city in this task.
- **Rims** of the Hayate and Oni V8 look lighter by day than in the previews: the same daylight effect as the silver paint.

**Not tested:** phones, the city, 2 players.

**Next:** the owner saves the place.

## 2026-12-26 — The four Street cars and the low driving pose (branch `cars-in-game`, task cars-street)
**Done** (CarGame_MapV2 only, nothing published)
- Uploaded 4 models and 16 paint maps (same owner as the Stock cars); ids in `tools/CarAssets.luau`. `ImportCar` passed all checks on the first run for Kuro Ryū, Kaminari GT, Oni R and Shogin; no check changed.
- `BuildCars` built the four and rebuilt the Kuro. The `VantaCoupe` template is removed. Backups: `2026-12-26_cars-street_before.rbxm` and `_after.rbxm`.
- `HEAD_TOP` = **2.9** (measured 2.91 in the Kaze RS with the seat not lowered; was 3.0). Seats: Kuro 0.24 lower, Oni R 0.02 lower, the others not lowered.
- Pose: hips 105 (was 95), knees -20 (was -40), one round of tuning. No joint bent the wrong way.

**Tested** (test save in memory only; off again and not committed)
- **The four cars, real keys, flat plate:** spawn, drive, steer, brake, reverse. No body part moves out of place, tyres on the ground, no grey or untextured part. Lowest part 0.20 / 0.28 / 0.21 / 0.21 above the ground (Kuro Ryū / Kaminari GT / Oni R / Shogin).
- **Paint:** changes body, both doors and tailgate, nothing else, and goes back.
- **Night:** head and tail lamps glow on all four.
- **Pose in the Kuro:** no shoe under the sill, head under the roof, nothing through the bonnet. Gone after getting out. The other player's screen shows the same joint angles (2 players).
- **City, scripted steering, five roads per car, about 90 s each:** Shinbaya kerbs at 28, the Ginmon road edge at 35, the sharpest bump in the road data (torii_lane) at 45, a 13% slope and the ring road ramp at 60. Neither car got stuck. Measured on the real underside of the mesh:
  - Kuro: 0.27 into the road at most, only for a moment at the Ginmon road edge; nothing on the other four.
  - Oni R: 0.57 at most, front lip, when driving off and back onto the road edge in Ginmon (about 1 stud high). 0.18 on a kerb, 0.27 on the bump, 0.15 on the slope, nothing on the ramp.
- **2 players, 3 rams on a moving stolen Kuro (40), set up again each time:** 3 of 3 counted (HP 100 -> 70), two by projection and one by touch.

**Seen**
- The test avatar's long coat still hangs a little under the Kuro's sill, and the flag on its hat comes through the roof.
- Oni R and Shogin are silver but look nearly white in the game's daylight; the Kaminari GT is white.

**Not tested:** phones, driving in the city by hand.

**Next:** the owner saves the place.

## 2026-12-26 — The three Stock cars: Kaze RS (new body), Shinobi, Kuro (branch `cars-in-game`, task cars-stock)
**Done** (CarGame_MapV2 only, nothing published)
- Uploaded 3 models and 14 paint maps (same owner as the old Kaze body); ids in `tools/CarAssets.luau`. `ImportCar` passed all its checks on the first run for all three, no check changed.
- `BuildCars` rebuilt the three. The `PacerHatch` and `RookWagon` templates are removed. Backups: `2026-12-26_cars-stock_before.rbxm` and `_after.rbxm`.
- `DRIVER_TOP` = **3.15** (was 4.0). Measured on an R15 avatar with the seat not lowered: head top 3.05, feet -1.01, ground -1.2. Only the Kuro lowers its seat (0.09): head 2.96 under a roof of 3.09-3.15, feet -1.10.

**Tested** (test save in memory only; off again and not committed)
- **Driving, real keys:** straight, steering, brake, reverse. Wheels turn, no part moves out of place (0.001 at most), lowest trim 0.51 / 0.28 / 0.12 above the ground (Kaze / Shinobi / Kuro).
- **Paint shop in the garage:** all paint parts change and keep their lines; glass, trim and tyres don't change. Rims, underglow and headlight colour work.
- **Night / day:** lamps glow at night; no grey or untextured part by day.
- **Showroom:** tyres exactly on the floor, cars level.
- **New player:** the pick shows the three cars; a real click on Kuro gave a Kuro.
- **RemapRetired:** painted Pacer Hatch -> Shinobi, Rook Wagon -> Kuro, colours kept; a second run changes nothing.
- **2 players:** Kuro stolen through the prompt and unlock bar, chase started, the first of 3 scripted rams counted (100 -> 90 HP). The other two didn't count; the target had moved and it wasn't looked into.
- **Cost, 16 Kuro against 16 old Kaze RS** (body meshes only, measured with 160 and divided by 10): about +0.2 ms against +0.5 ms CPU per frame, about +3 MB against +5 MB memory; 464k against 866k triangles. GPU time and fps say nothing here: Studio was in the background at 15 fps. The Kuro's five textures come on top once (2.75 million pixels) and were not in the memory figure.

**Seen**
- Tall hats go through the Kuro's roof, and the driver's shoe shows under the sill: the avatar is taller than the cabin. Needs a lower sitting pose, not a seat height.
- The Kuro's trim is only 0.12 above the ground, so it may touch on bumps; only tested on a flat plate.

**Not tested:** phones, driving in the city, the other placeholder cars.

**Next:** the owner saves the place.

## 2026-12-25 — Paint in the garage, rarities hidden (branch `garage-paint`, task garage-paint-1)
**Done**
- **Paint in the garage:** the customization shop building and its SORA upgrade are gone (no refunds). Your own car parked in your garage now shows two buttons, **Store** and **Customize**. Own cars no longer store themselves when you drive in; stolen cars still do. Underglow is off until you apply one.
- **Rarities hidden:** menus, signs, alerts, guide and challenges show value or price instead. No glow on spawned cars. Spawn alerts show the car's name, with a bigger entrance for rarer cars. Market filters by price range, Collection sorts by value.
- New check `tools/TestRarityText.luau`; it fails on a planted rarity word.
- Fixed on the way: the Collection app broke when opened a second time.

**Tested** (CarGame_MapV2, solo and 2 players)
- Preview, buy and apply in all 4 tabs (4 × $500, exactly); a second car used a bought colour for free; closing or driving off restores the real look.
- Refused outside the garage, while moving, and for another player's car. The other player sees no buttons.
- A stolen car still stores on delivery. No rarity word in SORA, the new-player pick or the market boards on either screen.

**Not tested:** real phones (button positions only measured in the simulator).

**Next:** the owner saves the place and tries it on a phone.

## 2026-12-25 — New dealerships merged into `map-v2` and switched on
**Done**
- The owner's big test on phones (STOP 2) was good. `dealership-v2` is merged into `map-v2`, with no conflicts.
- On `map-v2`, `Config.Dealership.New` is now `true`: the new map only uses the new dealerships. `TestSave` is `false`, on GitHub and in the open CarGame_MapV2. Only D19 stays blocked.
- `dealership-v2` itself keeps `New = false`. The normal place wasn't touched, and nothing was published.

**Tested** (CarGame_MapV2, solo, normal Studio save; all 81 scripts in the place are the same as on this branch)
- **Start:** no new errors.
- **Dealership:** new Barn building on plot D21, with its upper floors and reception; the 2 displayed cars are there.
- **Garage:** a car drives out and is stored on the way back in; the garage and contract menus open.
- **Sale:** Aurex Zenith sold for $90,000. Cash went up by exactly that, and the save has one car less.

**Next:** the owner saves the place. Publishing and the normal place only when the owner says so.

## 2026-12-25 — Staff menu: close button shows an X on phones (branch `dealership-v2`)
**Done**
- The close button used the sign ✕, which Roblox's font doesn't have, so it showed an empty box. It is now a plain letter X, like in the pad.
- **Other menus:** ✕ was used nowhere else. 58 other signs and emoji used in the menus were drawn in both menu fonts, and all of them show.

**Tested** (CarGame_MapV2, solo, simulated Galaxy A06): the X shows and a click on it closes the menu. Picture: `Assets/Previews/2026-12-25_staff-menu-close/`.
- **Not tested:** a real phone.

**Next:** the owner's big test on phones (STOP 2). `New` and `TestSave` stay `false` here; they are on only in the open CarGame_MapV2.

## 2026-12-25 — New dealerships, step 7 of 7: 30 full dealerships, guide text, update note (branch `dealership-v2`, pipeline line E)
**Done**
- **Guide "Floors & staff":** with the new dealerships it says that one escalator goes up and the one next to it down, and that staff works at your reception.
- **Update note** "Brand-new dealerships!" in SORA. Both show only while `Config.Dealership.New` is on, because the old dealerships still have stairs.
- `Config.Dealership.New` and `TestSave` are pushed as `false`; only D19 is blocked.

**Tested** (CarGame_MapV2; 30 dealerships in all six styles, each with four floors, 16 slim cars and the colour shop; 29 were built by script, one belonged to a real test player)

| Check | 1 dealership | 30 dealerships |
|---|---|---|
| Joining, until floors and all 16 cars stand | 0.2 s | 1.1 s |
| Joining, until the player's menus are ready | 0.9 s | 1.0 s |
| Memory of a player's game | 2,321 MB | 2,339 MB |
| Graphics / processor time per frame, street | 18.9 / 6.5 ms | 18.4 / 6.6 ms |
| The same on floor 1 | 18.6 / 6.7 ms | 20.7 / 6.7 ms |
| The same on floor 4 | 20.5 / 6.7 ms | 20.8 / 6.8 ms |
| Server tick | not measured | 17 ms (60 per second) |

- **Neon city with all six plots full:** 20 to 23 ms graphics, 8 to 10 ms processor per frame, day and night.
- **Building one full dealership** takes the server 36 to 58 ms on average, 105 ms at worst.
- **Frame rate itself not measured:** Studio holds a window that isn't in front at 15 frames per second. The times per frame are the comparison.

| Regression with all 30 standing, two real test players | Result |
|---|---|
| Steal a parked car (real prompt, break-in) | PASS |
| Chase: cutscene, owner's car, hits down to 0, car back to its owner | PASS |
| Thief drives the stolen car into their own new garage | PASS: "Delivered! The car is yours." |
| Contract from the new terminal | PASS: +$300 |
| Instant sale | PASS: +$600 |
| Showroom sale on floor 2 | PASS: buyer -$9,000, seller +$8,775 (2.5 % tax) |
| Phone simulator (Galaxy A06): staff menu | PASS: fits the screen |
| New and old with the normal save | PASS: saves identical, car out and stored, garage list and contracts open |
| Start | PASS: no new errors |

Cars were moved by script in the chase and the contract. Two false alarms came from the test script (it aimed a car into the garage and into a slope), not from the game.
**Not tested:** a real phone with 30 dealerships, 30 real players, the published place.

**Pictures:** `Assets/Previews/2026-12-25_dealerships-step7/`. The names on the roofs are made up.
**Next:** STOP 2, the owner's big test.

## 2026-12-25 — New dealerships, step 6 of 7: reception and staff, and two light fixes (branch `dealership-v2`, pipeline line D)
**Done**
- **STOP 1:** the phone test was good.
- **Light strips** along the floor, under the platforms and at the reception: soft warm orange (150, 86, 56) instead of lemon yellow.
- **Upper floors:** every lamp 25 % darker, so floors 2 to 4 look like the ground floor.
- **Staff:** six in the new dealerships, once bought: four inside the round desk, two at the entrance. "Pick a car" is on the front of the desk.
  They leave by the open back of the desk, ride the escalators up beside the visitor, and come back down with the other one.
- `StaffService` now has one table of places and trails for the old and one for the new dealerships; the rules are the same.
- Backup before: `car-game-backups/2026-12-25_steps6-7_before.rbxm`. `Config.Dealership.New` is pushed as `false`.

**Tested** (playtests in CarGame_MapV2)

| Check | Result |
|---|---|
| Staff to every one of the 16 displays and back | PASS: right floor, next to the car, facing it, no jumps, all home again |
| Seven visitors | PASS: six are served at once, the seventh reads "All staff are busy, please wait" |
| Real second player | PASS: prompt, menu with 16 cars, followed on foot up to floor 4, never more than 18 studs behind |
| Visitor leaves the game on the way | PASS: staff turns round on floor 2 and goes home; all staff disappear when nobody is near |
| Visitor gone on the escalator and on floor 2 | PASS (simulated visitors) |
| Owner leaves during a walk | PASS: visitor on the pavement, told "The dealership closed.", nothing left behind |
| Old dealerships, staff to all 16 displays | PASS |
| New and old | PASS: saves identical, car out and stored on both, garage list and contracts open on both |
| Start | PASS: no new errors |

For the 16 displays and the seven visitors the visitors were simulated on the server (this PC can't run eight games at once). **Not tested:** staff on a phone.

**Pictures:** `Assets/Previews/2026-12-25_dealerships-step6/`.
**Next:** step 7.

## 2026-12-24 — STOP 1 prepared: a test save for the phone test (branch `dealership-v2`)
**Done:** `Config.Dealership.TestSave` (pushed as `false`). With `true`, and only in CarGame_MapV2, every player gets four floors, 16 cars on display and
$10,000,000 in a save that lives in the server's memory and is gone when the server closes. Real saves and the real leaderboard are not read or written.

**Tested:** on: 16 of 16 cars at the right place, four floors, leaderboard on the Studio board. Off again: the normal Studio save identical (fingerprint compared), no new errors.
In the open place only, for this test: `New` and `TestSave` true, plots limited to the six in the neon city (so at most six players).

**Not tested:** the published place itself; that is the phone test.

## 2026-12-24 — New dealerships, steps 4 and 5 of 7, and three small fixes (branch `dealership-v2`, pipeline lines A, B, C)
**Done**
- **Small fixes:** lamp colour 160, 84, 50. Garage sign: dark bronze plate, warm cream letters, no glow. `Config.BlockedPlots = { "D19" }`: never given to a player,
  with old or new dealerships.
- **Cars on the platforms (step 4):** 16 displays, wheels exactly on the platform. Locked ones carry a small "🔒 Locked / Display n" plate, readable from the middle of the room.
- **Slim show cars:** a car on display (Showroom and Car Market, old dealerships too) is a light copy: visible and solid parts only, no seats, scripts or headlight beams.
  28 to 79 objects per car instead of 382 to 433.
- **Entrance:** an invisible wall stops cars only; people walk through.
- **Upper floors (step 5):** floors 2 to 4 with glass, lounge, ceiling ring, four platforms each, and escalators up and down with moving steps. The roof rises with every floor.
  Floors go when the owner leaves; the statue stands under the escalators, a stone bed fills their place while there is only one floor.
- Staff is off in the new dealerships until step 6 (one guard in `StaffService`).
- `Config.Dealership.New` is pushed as `false`. Backup before: `car-game-backups/2026-12-24_pipeline_steps4-7_before.rbxm`.

**Tested** (playtests in CarGame_MapV2)

| Check | Result |
|---|---|
| D19 blocked | PASS: with every other plot blocked the player got D19; with D19 on the list the player got the one plot left. D19 stays closed, no lights |
| 16 displays | PASS: every car 0.00 studs from the platform, right heading, inside the platform; 422 parts in all; the same after joining again |
| Slim car against the full car | PASS: pictures from four sides identical (Aurex Zenith, Kaze RS), before the headlight beams were taken off on purpose |
| Buy displays 3 to 16, floors 2 to 4 and the shop | PASS, one after the other, wrong order refused |
| Take a car off a display | PASS |
| Second player buys | PASS on displays 1, 7 and 15, cash exact on both sides |
| Lock signs, price labels | PASS: labels show through glass, not through floors and walls. The signs were sideways or upside down at first, turned |
| Car against the entrance | PASS at 15, 30, 60 and 90 studs/s; people get through on every lane |
| Escalators | PASS: 50 of 50 rides (standing, walking, against the direction, all floors) |
| Owner leaves | PASS with a visitor sitting on floor 3, riding, and standing on floor 4: on the pavement with full health, building dark again |
| New, old, new | PASS: saves identical, car out and stored on both, garage list and contracts open on both |
| Start | PASS: no new errors |

The driving was scripted. Cars were moved to the test positions by script; purchases went through the real remotes. **Not tested:** phone (STOP 1), more than two players (step 7).

**Pictures:** `Assets/Previews/2026-12-24_dealerships-step4-5/`. The name on the roof is made up.
**Next:** STOP 1, the phone test.

## 2026-12-24 — New dealerships, step 3 of 7: buildings and garages on all 36 plots, with the switch (branch `dealership-v2`)
**Done**
- New `DealershipKit.luau`: at server start it builds a dealership on each of the 36 plots from `ServerStorage.DealKit`, in the style of its district
  (about 3 s, one plot per frame). A plot is given out only when its building is finished.
- **Switch:** `Config.Dealership.New`. Pushed as `false` (= old dealerships). With `true` the old ones, the 36 street signs and 72 poles
  move to `ServerStorage.OldDealerships` while the server runs; nothing in the place is changed. No `DealKit`: warning, old ones stay.
- **Free plot:** no lamps, empty name sign, dark glass, closed doors. **Claimed:** doors open, lamps, name on the roof, ground floor interior.
  **Owner leaves:** everyone in the room stands up and is put on the pavement, then it goes dark. The garage door closes once no car and no player is inside.
- `DealershipService`: `GetPlotBase`, four fixed spots for moved cars, plot ids as numbers or texts. `ShopService`: new origin.
  `DevPanelService`: teleport takes text ids. `UpgradeService`: the garage sign's text was squeezed flat (the old sign too), fixed.
- Test room and light beam removed with `RESTORE = true`; plot 28 has its old dealership, tag and sign back.
- Lamps and City light lines: 170, 95, 60 is still golden yellow close up. Second try **150, 70, 38** is warm orange: kept (`Config.Dealership.LampColor`).
- Backup before: `car-game-backups/2026-12-24_D5_step3_before.rbxm`.

**Tested** (playtests in CarGame_MapV2)

| Check | Result |
|---|---|
| 36 plots | PASS: right style everywhere (Neon 6, Japanese 9, Lodge 7, Barn 7, City 4, Harbour 3), 39 parts each when free, nothing of the map inside the rooms |
| Join, own dealership, terminal | PASS: garage list and contract board open at the new terminal, 8 studs from the start point |
| Car out and stored again | PASS with the Aurex Zenith (longest, 16.9) |
| Colour shop, in and out | PASS with the Aurex Zenith, twice in, once out, nothing touched, turning circle limited to the car's own; Customize opens |
| Spots for moved cars | PASS: free on all 36 plots, cars stand level. Two first-choice spots were inside the colour shop and were replaced |
| Leave | PASS: room emptied and dark; garage door waits for a stranger's car inside; a sitting visitor ends up on the pavement (first try failed, fixed) |
| Join again; old, new, old, new | PASS: cars, upgrades and displays identical in every session |
| Old dealerships | PASS: 36 with signs and poles, shop in the same place, car out and stored |
| Studio closed and opened again | PASS: one plot of each of the six styles, marble, garage and art wall not grey |

The driving was scripted (the car was steered by a test script, not by keys). The leave test used a kick with one player.

**Problem in the map, not in this step: plot D19 (Hanamori).** Its street climbs along the plot and lies 2 to 4 studs above the ground in front of the
garage; the only ramp is in front of the lane (x 0 to 15). A car leaving the garage got stuck at the kerb. Same with the old dealership. For the map Claude.

**Not there yet with the switch on:** show cars and lock signs (step 4), upper floors and escalators (step 5), staff (step 6). What a player bought stays saved.

**Not tested:** phone, two real players, frame rate with many claimed plots.

**Next:** a short phone look, then step 4. Pictures: `Assets/Previews/2026-12-24_dealerships-step3/`.

## 2026-12-24 — New dealerships, step 2 of 7: the missing outsides and the second escalator (branch `dealership-v2`)
**Done**
- The 13 missing models are uploaded (private) and in `ServerStorage.DealKit` of CarGame_MapV2: Lodge, Barn, City and Harbour (ground floor,
  upper floor, roof each) and `Deal_Escalator_V2` (rise 14). The kit now has 29 models. Nothing else in the place changed.
- `ImportDealKit.luau`: the 13 models and three new picture sets (Lodge, Barn, Harbour: the ids that came with the FBX). City and the escalator
  use the shared `Sheet`. `japanese()` became `lamps()`, which also serves the three new lamp styles. The import takes about a minute.
- Backup before: `car-game-backups/2026-12-24_D5_step2_before.rbxm` (`DealKit`, `DealRoom`).

**Tested:** all six styles with one and with four floors, on a temporary stage

| Check | Result |
|---|---|
| Heights | PASS: 19.0 / 14.0 for every ground / upper floor, every foot at 0.00 |
| Seams | PASS by eye. The ray test on `Body` alone finds openings at City, Neon and Japanese where a `Trim` beam or eave covers it, and a 0.02 hairline at the Barn's back wall |
| Doorway | PASS: 12 rays per building, none hits `Body` |
| Room | PASS: nothing of `Body` reaches inside, closest 0.07 outside the room |
| Escalator V2 | PASS: foot on the floor, head at the next floor, same lanes as V1. Not ridden (step 5) |
| Roof sign | PASS: "ALEX" and names of 20 letters stay in the frame |
| Day and night | PASS for all six |

**For step 3**
- **Sign text** (label size; position): Neon 0.94 x 0.66; 0.03, 0.035. All others 0.94 x 0.8; 0.03, 0.1.
- **Names with spaces** wrap into two lines on some signs. Replacing the space with a no-break space (`\194\160`) keeps one line.
- **City light lines:** the suggested 255, 190, 110 turns white at night, 200, 120, 70 turns yellow. Pick it in the real game light.

**Seen: grey pictures in the open Studio.** The marble (`Sheet`), the art wall picture and the garage showed grey in the test room, too, though
they were fine earlier. The same models with the same ids showed correctly in a fresh Studio, so the files are good and no id was changed.
Probably some pictures failed to load while this Studio was opening; a restart should fix it (not tried in the owner's Studio). Watch for it in
the phone test and for real players.

**How it was tested:** measurements in a playtest of CarGame_MapV2. Pictures in a second, throwaway Studio with the map's light values copied over,
so colours can differ slightly from the game. **Not tested:** phone, frame rate, the models on real plots.

`Deal_Ext_Harbour` still has an open "is the look OK for you?" in `ASK_BEFORE_IMPORT.md` on `props`; it was imported because the accepted plan lists it.

**Previews:** `Assets/Previews/2026-12-24_deal-outsides-in-studio/` 01–08.

**Next:** step 3, new buildings and garages on all 36 plots, with the switch.

## 2026-12-24 — New dealerships, step 1 of 7: the code brought together (branch `dealership-v2`)
Plan: `DEALERSHIP_V2_PLAN.md`; the owner said yes to all five decisions. Task: `Assets/City/Map/Docs/NEXT.md` (D5).

**Done**
- New branch `dealership-v2` from `map-v2` (`b44d78c`). Merged `controllers-startup` (no conflict), then `car-kaze-rs` (conflict only in this
  file; both sides kept). No new code written.
- Scripts synced into CarGame_MapV2 (101347881120570) only; all 83 scripts match the branch. Backup of the scripts before:
  `car-game-backups/2026-12-24_D5_step1_scripts_before.rbxm`. No models, map or terrain changed.

**Tested** (solo, CarGame_MapV2, Studio test store)
- **Start:** two starts; all 17 screens there, no start-up script errors.
- **Starter cars:** Kaze RS, Pacer Hatch and Rook Wagon each picked by a click on the real screen, spawned in the garage and driven out with the
  W key (44, 50 and 42 studs in 2.5 s). Kaze also reversed and steered.
- **Kaze paint:** body, doors and tailgate take the colour. The place holds a newer Kaze model (63 mesh parts) than the one `car-kaze-rs` was
  tested with; it works with this code.
- **Old save:** a Bolt Mini with orange paint left in the test save came back after rejoining as an orange Kaze RS ("1 retired car(s) remapped"),
  and the Collection date moved with it.
- The test save was put back to its two cars.

**Seen, not changed**
- `PlayerDots` "event discarded" twice at join, and the A-Chassis `Sounds` messages (all three cars, when a car appears or is removed).
- Many "No asset content representation" picture warnings in Studio.

**Not tested:** phone, a second player, `Kaze RS` on a display. The live game's saves are untouched.

**Next:** the owner drives the Kaze, then step 2 (missing outsides and the second escalator).

## 2026-12-24 — Changing lights for the two towers (branch `tower-lights`, not merged)
**What's built** (game code only, no map, model or place edits):
- **`Config.TowerLights`:** `ChangeEvery = { 120, 180 }` s, `FadeTime = 3` s, and the colour sets of Shin_SkyTower (6 + day) and
  Shin_LatticeTower (7 + day), copied from their NOTES.md on branch `props`.
- **`TowerLightService`** (server): stores each tower's current set name in the workspace attributes `SkyTowerLights` and
  `LatticeTowerLights`. Day set by day. At nightfall a random set at once, then a new one after each random wait, never the same twice in a row.
- **`TowerLightController`** (client): fades the parts to the new set. Parts that load later, and players who join later, get the current colours at once.

**Import step: what the tower parts need.** Set the attributes first, then add the tag. (Also in both towers' NOTES.md on `props`.)

| Parts | Tag | Attribute `Tower` | Attribute `Zone` |
|---|---|---|---|
| Shin_SkyTower `Neon_A`, `Neon_B` | `TowerLight` | `SkyTower` | `A`, `B` |
| Shin_LatticeTower `Neon_A`, `Neon_B`, `Neon_C` | `TowerLight` | `LatticeTower` | `A`, `B`, `C` |

No `NeonSign` or `StreetLight` tag and no `NeonColor` on these parts. `Windows`, `Shops` and `Beacon` get nothing.

**Tested** in a throwaway place with tagged blocks and two players (the towers aren't imported yet). All passed:
- **Day and night:** the day set by day; at nightfall and dawn both towers fade in 3 s. Untagged Windows and Beacon blocks never changed, and a normal `NeonSign` part still switched as before.
- **Real waits:** the first changes came after 130 s and 153 s.
- **Never twice in a row:** 610 picks with a shortened wait, over 4 nights: 0 repeats, every set used, no night set by day.
- **Late join:** a second player who joined at night had the right colours on all 5 parts.
- **Streaming:** towers 3,000 studs away had the current colours when they loaded. A tower that changed while unloaded came back in the new set.

**Not tested:** the real tower models, a phone, and the whole game running together. The throwaway place had only the lighting and tower
modules, because `LeaderboardService` needs a published place (DataStores).

**Found, not changed:** `Main.client.luau` looks for its `Controllers` folder once. In the freshly built place it ran before the folder was
there and started nothing, without an error. `WaitForChild("Controllers")` instead of `FindFirstChild` fixed it in the test copy.

## 2026-12-14 — Kaze RS replaces the Bolt Mini (branch `car-kaze-rs`) — waiting for the owner's playtest
Owner's decision: the Civic test car (asset-pipeline Car 1, all branding removed) goes into the game as the
**Kaze RS** and replaces the Bolt Mini. It is Stock, a beginner car, worth $800, with the Stock handling from CarStats.
Model fixes, the re-upload and previews are logged on `asset-pipeline` (PROGRESS_ASSETS.md, previews
`Assets/Previews/2026-12-14_kaze-rs/`).

**Changes**
- **CarCatalog:** the BoltMini entry is replaced by
  `KazeRS` ("Kaze RS", Stock, BaseValue 800, IsBeginner, TopSpeed 110, Accel 7.5, Handling 5, Braking 5,
  Weight 1150, Drift 5).
- **tools/BuildCars.luau:**
  - Mesh cars: a style with `mesh = "<name>"` clones `ServerStorage.CarMeshes.<name>` into Body, positioned from the
    DriveSeat. The parts are anchored, massless, and don't collide or get hit by queries.
  - Per wheel, Tyre/Rim/BrakeDisc/Caliper go into `Wheels/<XX>/Parts`, and the A-Chassis wheel parts are hidden.
  - `HeadlightL/R` and `TaillightL/R` are the lamp meshes, with NeonColor + the Headlight tag and the SpotLight
    facing forward.
  - Floor and Shell stay as invisible collision; no box body parts.
  - `SeatOffset` attribute (−1.32, 0, −1).
  - `ONLY` lets it rebuild single cars without touching the others.
- **Studio** (backup `car-game-backups/2026-12-14_kaze-rs_before.rbxm`):
  - added `ServerStorage.CarMeshes.KazeRS` (asset 123101102300674, normalised) and `ReplicatedStorage.CarModels.KazeRS`
    (48 parts);
  - moved `CarModels.BoltMini` to `ServerStorage.RetiredCars.BoltMini` (kept, not deleted).
  - The 6 box cars weren't rebuilt.
- **VehicleService:** applies the model's `SeatOffset` to the SeatWeld when a driver sits (the mesh's driver seat is
  left of centre).
- **CarLook:**
  - Paint goes to `Body_Paint`, `Door_FL/FR/RL/RR` and `Tailgate` on mesh cars; box cars use the old part list.
  - The default rim colour is the mesh Rim's own colour; `AddRims` already skips wheels that have a Rim.
- **DataService:**
  - `RETIRED = { BoltMini = "KazeRS" }`. `RemapRetired(data)` runs on every profile load after Reconcile and remaps
    `Cars[].ModelId`, `EverOwned` (keeps the earliest time), `Stats.BiggestStealCar` and `TradeLog[].car`.
  - UUID, customization, value fields, AcquiredAt and the beginner flag are kept.
  - It is idempotent (a second run returns 0) and logs `"[DataService] n retired car(s) remapped for <userId>"`.
  - Offline steal messages carrying "BoltMini" are remapped too.
- **PatchNotes:** Id 3 "Meet the Kaze RS" ("The Bolt Mini has been replaced by the Kaze RS; if you owned one, it's
  now a Kaze RS."), so SORA Updates shows New.
- **References:** no "BoltMini"/"Bolt Mini" left in src or tools except the RETIRED map, a CarCatalog comment and the
  patch note. Guides, Challenges and Config had none.

**Tested** (Studio; the test data store only; real remotes unless noted)
- **Remap (Studio store):** 3 BoltMini records injected on a test profile (stored beginner car, on display slot 1
  with paint/rims, listed for sale) plus EverOwned, TradeLog and BiggestStealCar. After the rejoin:
  - the log said 3 remapped;
  - all three are KazeRS with the same uuid, value 800, look and dates;
  - the display still shows the car painted;
  - the old listing was cleared (sale state isn't kept across a rejoin, as before);
  - EverOwned/TradeLog/BiggestStealCar remapped;
  - a second run returns 0.
- **Beginner pick:** the screen shows Kaze RS / Pacer Hatch / Rook Wagon; Pick on Kaze RS gave the beginner record.
- **Garage:** SpawnOwnedCar through the remote. CarHull 7.2 × 3.1 × 16.7; seat weld C0 (−1.32, −0.5, −1); the driver
  view is correct.
- **Shop** (all 4 categories via BuyColour):
  - paint goes to body + 4 doors + tailgate only;
  - rims recolour the mesh rims (the tyre is untouched);
  - underglow and headlight NeonColor change.
- **Box-car regression:** PacerHatch display default and painted is the same as before (Shell/SideL/Roof/Floor
  painted, one generated rim).
- **Collection:** GetProgress lists KazeRS in EverOwned, catalog size 7. The Collection app wasn't opened visually.
- **2-player playtest:**
  - **World spawn + bidding:** `SpawnNow("KazeRS")`; both players bid 800/850 via PlaceBid; the 850 bidder won and
    paid $850; the car was claimed (Stock tune, Stealable, CarHull 7.2 × 3.1 × 16.7).
  - **Steal:** the Steal prompt showed for the other player; the unlock bar opened; real SubmitUnlock presses (times
    computed from the server's zones) → "Player2 stole Player1's Kaze RS!".
  - **Chase:** started on the steal; the owner auto-picked the PacerHatch; a 70 studs/s side ram on the Kaze RS
    counted (`HIT … peak 70.0 gap 9.14 -> HP 90`), so the Shell hull works. It ended on timeout and the car went
    back to its owner.
  - **Car Market:** ListCar Market $900 from SORA → listing model is a KazeRS; the other player bought it in person
    ($900 paid, seller got $878 after tax). No protection, correctly: the seller had owned it < 24 h.
  - **Flip:** a Kaze RS upside down; FlipCar put it upright with the driver still seated.
  - `H.Cleanup()` was run.
- **Solo:** stole a world-spawned Kaze RS and drove it.
- **FPS (not fixed, as asked):** 15 FPS on foot, 15 driving the Kaze RS and 15 driving the PacerHatch in the same
  solo playtest; Studio ran at ~15 FPS all session. **The Kaze RS doesn't change it.**
- No errors in the runtime logs. Only known noise: the PacerHatch A-Chassis "Sounds" remote warning, which isn't from
  this change.

**Not checked / limits**
- **No chase screenshot:** Studio can't capture windows in a multiplayer playtest, and a solo steal of a world car
  has no chase. The previews have a stolen Kaze RS being driven instead.
- **Crash effects** (CrashController sparks/shake) on the Kaze RS: not watched. The ram itself counted.
- **Guide:** no car names in the Guides (grep); not opened visually. The Collection app wasn't opened visually.
- **Night:** headlights at night weren't re-checked in this step (checked in the asset-pipeline step 4 test car;
  same light setup).
- **Old saves:** the live data remap runs only when a real player loads. Tested on the Studio store only.
- **Not in this step:** the door-open button, brake lights, reverse lights.

**Next:** the owner's playtest and approval, then merge and save/publish.

## 2026-12-14 — Phase 9 — APPROVED and merged
The owner approved Phase 9 after the final playtest. `phase9-draft` merged into main with a merge commit (`d04ff58`).
- **Guide fix before the merge:** the Dealership page had 9 steps ("[Guides] Dealership: needs 3-5 steps"). Split
  into "Garage & displays" (5 steps, Version 5, so it shows NEW again) and a new "Floors & staff" page (4 steps, NEW).
  `Guides.Check()` reports 0 problems.
- **Patch note:** Updates note Id 2 "Grow your dealership!" (upgrades, floors and escalators, staff, customization
  shop, Guide app), so SORA Updates shows "New".
- **Backup:** `G:\roblox games\car-game-backups\place-before-phase9-merge-2026-12-14.rbxm` (1.35 MB, 23 top-level
  objects: City, Dealerships, Marketplace, ReplicatedStorage, ServerStorage, ServerScriptService, Lighting,
  StarterPlayerScripts). Terrain and the camera can't go in an .rbxm.
- **Checks:** `rojo build` passes on main. Solo playtest: 21 server services and 24 client controllers load, no errors
  on server or client. The only warning is the old asset `203785492` one (also seen in edit mode).
- **Note for Phase 12:** display cars are ~46 parts each; make a lighter showroom version for low-end phones.

## 2026-12-14 — Phase 9 step E: customization shop (branch `phase9-draft`, not merged) — STOP at the final approval point

**What's built** (runtime only: no place edits, so no backup was needed):
- **Shop building:** `ShopService` (server), bought once in SORA Upgrades ($15,000 placeholder).
  - A neon garage at the back right of the plot (x 5..50, z 0..40), with a "CUSTOMS" sign, a lit pad and a kiosk.
  - The door (x 6..30) faces the lane between the showroom and the garage.
  - It's built only once bought, removed when the owner leaves and rebuilt on rejoin, on whatever plot they get.
- **Panel:** `ShopController` (client). The kiosk's **Customize** prompt (key C, gamepad D-pad right, only shown to the owner) opens it.
  - Tabs: Body / Rims / Underglow / Headlights, plus a greyed "Wraps · Soon".
  - Each tab has Default + 16 colours. Tapping one previews it on your car, on your screen only.
  - Then "Buy $500" or "Apply". Closing, driving off or walking away puts the real look back.
- **Looks:** `shared/CarLook` paints body, rims, underglow (NeonColor) and headlights (NeonColor + SpotLight).
  - Every car now gets a rim part per wheel at spawn, inside the wheel's Parts model (A-Chassis welds it). No CarModels edit.
  - The look is saved on the car record's existing `Customization = { [category] = palette index }`.
  - Colours are saved in new data `Colours = { Paint/Rims/Underglow/Headlight = { ["i"] = true } }`. String keys, because a DataStore can't hold arrays with holes.
  - On load, colour ids outside the palette are dropped.
- **Where the look shows:** spawned cars (`VehicleService.SpawnCar`), showroom displays and Car Market / showroom listings (`BuildDisplay`), and other players' screens.
  - `LightingController` now re-colours a light when its NeonColor changes (bright at night, dimmed by day).
- **Change of owner = default look:** `AddRecord` (stolen car delivered, contract wreck) and `TransferRecord` (bought) clear `Customization`.
  - A delivered stolen car that stays in the world is repainted to default (`deliverStolen`).
  - Colours stay with the player who bought them.
- **Server checks** (`BuyColour` / `ApplyLook`, rate limits 1 s / 0.5 s):
  - the category is real and the index is an integer 1–16;
  - it's your own active car (OwnerUserId + uuid), not Hot / in a chase / being stolen / on a contract / listed;
  - the car is inside your own shop zone and slower than 2 studs/s, and you're within 30 studs of it;
  - not during a chase or Hot contract;
  - you own the colour (Apply) or pay for it (Buy: money and unlock in one run, no yield).
- **No advantage:** nothing that reads stats, earnings or value reads the look.
- **Config:** `Customize` (ColourPrice 500, 16-colour Palette, DefaultRim, ranges, cooldowns) [TUNE].
- **Guide:** the "Customization shop" page is filled in (v2, NEW badge, 5 steps).

**Tests (Studio; solo as the owner, then a 2-player playtest; all test data restored):**
1. **Buying the shop:** exactly $15,000 taken; a second buy says "Already at the max". The building appears and is rebuilt on rejoin, on a different plot.
2. **Driving in:** a real W press from the street end of the lane (z −54) drives through the door to the back wall, upright.
   - The first door (x 12..30) overlapped the lane by only 6 studs and the 7.5-wide car clipped the glass. It was widened to x 6..30 (12-stud overlap) and retested.
3. **Preview → buy → apply, each category** (real mouse clicks on the panel):
   - A preview changes only the owner's screen (the server still had the default colour, no charge).
   - Buy: exactly $500 per colour (4 colours = $2,000), and the colour goes on the car.
   - Apply: re-applying an owned colour or the default is free.
   - Closing the panel restores the real look.
4. **Second car:** the bought colours show as "owned · Apply" on another car and apply with no charge (owner's Pacer Hatch, Player1's Vanta Coupe).
5. **Forced requests, all refused, nothing changed:**
   - unowned colour: "Buy this colour first.";
   - category "Wraps", index 17 / 0 / 1.5 / "2" / NaN, a table as the uuid: ignored;
   - a stored car or a made-up uuid: "That car isn't in your shop.";
   - car out in the lane: "Drive your car into your shop first.";
   - owner 30+ studs away: "Stay with your car.";
   - car still moving: "Stop the car first.";
   - 10 applies at once: 1 handled.
   - Player2 against Player1's car: with no shop, "Buy a customization shop…"; with a shop but no car out, "Drive one of your cars…"; with their own car in their own shop, "That car isn't in your shop."
   - Player1's Customize prompt is hidden on Player2's screen. Forced back on and triggered, it answers "This is Player1's customization shop."
6. **Look everywhere:** Player2's screen shows Player1's colours on the car.
   - The look also shows on a showroom display copy and on the Car Market listing (on Player2's screen too).
   - At night the underglow and headlights glow in the new colour (Neon, SpotLight on), on both screens; by day they dim like the default lights.
7. **Bought car arrives default:** Player2 bought the customized Kestrel GT at the Car Market. The new record's look is empty, and it spawns in the default colours on both screens. Player1 keeps all 4 colours; Player2 got none.
8. **Stolen car arrives default:** Player2 stole Player1's customized Vanta Coupe through the real steal path (unlock auto-solver; the server checks the presses) and, after the 60 s lock, delivered it to their garage.
   - It was delivered and stored; the record's look is empty and it spawns default on both screens.
   - Player1 keeps their colours; Player2 got none.
9. **Rejoin:** colours, both cars' looks and cash are unchanged; the shop is rebuilt.
10. **Spawn cars:** a world-spawn Vanta keeps its Street rarity glow (same as its model's default) and default rims. Spawn cars have no record, so no look can reach them.
11. **Phone:** the panel fits on iPhone 13 and Galaxy A06 (landscape), clear of the joystick, jump and SORA buttons.
12. **Performance:** at most 24 anchored parts per bought shop and 4 rims per car. The client checks the panel twice a second, only while it's open, plus one attribute listener per headlight/underglow part. No FPS measurement (Studio caps an unfocused window at 15 FPS).
13. **Restored:**
    - the owner's full save from the snapshot, checked after a rejoin: identical except TimePlayed +10 s;
    - Player1 (14,550, Pacer Hatch) and Player2 (11,000, Rook Wagon) from full snapshots.

**Not tested / notes:**
- The "stolen car kept in the world" path (`GiveCar`: chase won outright, or the owner leaves) uses the same reset but wasn't run.
- No in-play test of a gamepad or touch press on the kiosk (the prompt's tap and its keys are standard Roblox).
- Pre-existing warning: `[Guides] Dealership: needs 3-5 steps` (that page has 9 lines since steps C/D).

Screenshots (local, git-ignored): `screenshots/phase9-E/01–10`.

## 2026-12-14 — Phase 9 step D: staff + showroom label line-of-sight fix (branch `phase9-draft`, not merged) — STOP at approval point 5

**Label fix (approval point 4's one fix):** `LabelSightController` (client). Showroom labels (ShowBoard, showroom
ListingBoard) stay AlwaysOnTop, but 8×/s each label within its MaxDistance gets a camera→label ray. Only parts with the
`SeeThrough` attribute (all escalator/floor glass, railings, every plot's `ShowroomGlass`; set at runtime, no place
edit) or invisible parts let it through; display cars and characters are ignored. 0.15 s fade. Config `LabelSight` [TUNE].

**Staff:** `StaffService` + `StaffController`, Config `Staff` [TUNE], remotes `StaffMenu` / `PickCar`.
- "Hire staff" (SORA Upgrades, $30,000 placeholder) adds a reception desk on the ground floor (counter on the right
  wall, x −5..−3.5; the entrance walkway x −15..−5 stays free) and 6 staff (plain HumanoidDescription, navy uniform,
  "STAFF" tag; Roblox's default R15 idle/walk animations).
- Visitor: "Pick a car" prompt → menu (car · rarity, floor, "For sale $X" / "On show") → a free staff member says
  "Follow me!", walks to the escalator foot, waits for the customer at each landing, rides up, "Here it is!" by the
  car, stays 8 s, comes back down the stairs. One per customer, 6 at once, else "All staff are busy, please wait".
- Owner can't be escorted (my call): "This is your dealership: your staff help visitors find your cars."
- Safety: collision group `Staff` touches only the world (not players, cars, staff), so staff can't be pushed, push or
  block an escalator/door; server-owned physics; a waypoint not reached in time is jumped to; anyone outside the
  showroom is put back at the desk. NPCs exist only while a visitor is within 150 studs; idle ones are anchored.
- Guide Dealership page v4 (NEW badge) with two staff lines.

**Tests (Studio; 3-player then 2-player playtests; test data restored):**
1. **Labels** (11 cars on floors 1–3, camera placed at each spot): floor 1 inside → floor-1 labels only (floor 2
   hidden through the slab); street through the front glass → floor 1 visible; from floor-2 / floor-3 height outside →
   that floor's labels visible through its glass; floor 2 / floor 3 inside → own floor only; behind the right wall,
   behind the office, inside the garage building → all hidden; open back entrance → only the 2 labels in plain view.
   There is no city building within 1,000+ studs of any plot (labels draw ≤ 90 studs), so "inside another building" was
   tested with the plot's garage building.
2. **Hire staff:** owner bought it via the remote ($30,000 exact; second buy "Already at the max"); desk appears; 0 staff
   until a visitor comes; 6 appear in 0.3 s; all 6 removed 0.2 s after visitors leave; desk + floors rebuilt on rejoin
   (new plot).
3. **Escorts** (customer walking the staff member's trail with real MoveTo): floor 3 (2 escalators) ~17 s to the car,
   home by ~40 s; floor 4 (3 escalators) at the car in 24 s while a second customer had a second staff member at the same
   time. Max staff speed 18–20 studs/s (walk + escalator), never stuck, no teleports needed.
4. **Busy:** with the count cut to 1 at runtime (only 2 customer clients exist), the 2nd customer got "All staff are
   busy, please wait" at the desk (no menu) and on a forced pick. A real 6-staff saturation needs 7 clients: not run.
5. **Customer doesn't follow** → staff waits 30 s at the escalator foot, then goes home. **Walks away** (out the back) →
   staff turns back 3 s after the customer is 60+ studs away. **Customer leaves the game** while on floor 2 → staff
   turns back the next second, walks down to the desk.
6. **Owner leaves mid-escort** (customer on the floor 3→4 escalator): staff, desk and floors removed at once;
   customer put down at the back entrance; message "The dealership closed."
7. **Server checks:** bad types / NaN / 1.5 ignored; empty display and slot 99 → "That car isn't on show anymore.";
   unknown owner ignored; from the street → "Walk up to the reception desk first."; second escort → "already helping
   you"; rapid repeats rate-limited; owner's forced pick ignored.
8. **Performance:** 20 plots × 4 floors × 16 labelled cars (315 labels): one line-of-sight pass 0.47 ms, profiler
   0.16 % of client time (less than LightingController). Client fps couldn't be measured: Studio caps an unfocused play
   window at exactly 15 fps (same 15.0 with and without the copies). Server with 6 staff + an escort: 16.7 ms tick
   (worst 19.9), StaffService not in the profiler's top functions.

**Screenshots:** `screenshots/phase9-D/01_reception_desk.png` (local, git-ignored). Multiplayer client and server
windows capture at 24×24 on this PC (CaptureService fails; same as step C), so no escort screenshots; AlwaysOnTop
labels never appear in captures anyway.

**Also:** the robloxstudio MCP timed out at session start because it runs `npx …@latest` (an npm registry check each
launch). Pinned to `@3.6.0` in the user MCP config (backup in the scratchpad).

## 2026-12-13 — Phase 9 step C: dealership floors 2–4 + glass escalators (branch `phase9-draft`, not merged) — STOP at approval point 4

Approval point 3 (step B) passed: the owner approved it.

**Built (code only; floors are built at runtime, so there were no edit-mode changes and no backup was needed):**
- **Floors 2–4** (`FloorService.luau`):
  - built on the owner's plot only for floors they bought, when they buy one, or when they join (on whichever plot they get);
  - removed when they leave, and floor 1's roof comes back.
  - Each floor has: a slab with an opening over the escalator, side and back walls, a glass front, a neon edge, and 4 display pads and spots. The spots are named `DisplaySpot5..16`, so showroom displays, For sale and the lock signs work unchanged.
- **Escalators and stairs:** in the showroom's back strip, every floor gap has an up escalator and stairs beside it (answer 7).
  - The escalator is an anchored tread with a set velocity (like a conveyor): no moving or welded parts, so nothing can fling.
  - At the top, a short moving plate carries riders onto the landing, so nobody stops at the edge and blocks the next rider.
  - Glass sides with neon handrails, plus a glass railing around each floor opening.
  - On the ground floor, a solid body fills the space under the first escalator, so nobody can get stuck underneath.
  - Bollards at the back entrance: people pass between them, cars don't fit.
- **Step lines** (`EscalatorController.luau`, client):
  - cyan lines move up the escalator, grey still lines mark the stairs;
  - drawn only within `Escalator.AnimateRange` (150 studs).
- **When the owner leaves:** visitors still upstairs are put down at the back entrance first. Without that they fell onto floor 1's roof; found in testing.
- **Upgrades:** Floors can now be bought ("Fill floor N's displays first" until the floor below is full). New Config `Escalator = { Speed = 6, AnimateRange = 150 }`.
- **Guide:** the Dealership page is now Version 3 (NEW badge again), with 2 new steps (building floors; escalators up, stairs down). The chart title no longer says "more floors coming soon".

**Tests:**
- **Buying in order** (the floor-2 buy by real clicks, the rest through the same remote the buttons use):
  - floor 2, then displays 5–8, floor 3, displays 9–12, floor 4, displays 13–16, all bought in order;
  - every early floor buy was refused: "Fill floor N's displays first";
  - after the max: "Already at the max";
  - cash was exactly right: −$351,000.
- **Displays on every floor:** cars put on displays 5, 9, 13 and 16 stand on their spots (same offset as floor 1). Lock signs cover all 16 pads.
- **Rides (solo):**
  - 54 of 54 rides OK across all 3 escalators: standing, walking, walking against the belt (ends back at the bottom), stairs up, and stairs down from floor 4 to the ground;
  - top sideways speed 22 (walking 16 + belt 6); nobody stuck;
  - a rider who stands still is carried about 6 s and set down 3 studs onto the landing.
- **Real keys:**
  - W onto the escalator, then Space jumps while riding: a normal jump (up 32 studs/s), lands on the belt, arrives on floor 3;
  - W down the stairs from floor 2 to the ground.
- **2 players at once:**
  - both walked in through the bollard gaps and rode all 3 escalators side by side to floor 4, top sideways speed 22.
  - **Buying on floor 4:** Player2 pressed E (real key) on Player1's car for sale on display 13 and the confirm panel opened. The panel's Buy request was then sent through its remote, because Studio's client windows were minimized and couldn't be clicked.
  - Result: "You bought Vanta Coupe for $5,000". The buyer paid $5,000, the seller got $4,875 (after 2.5% tax), and the display emptied.
- **Leaving:** Player1 left with Player2 on their floor 4:
  - no parts left behind; floor 1's roof is back;
  - first run: Player2 dropped onto floor 1's roof, unhurt. Fixed;
  - second run: Player2 was put at the back entrance on the ground.
- **Rejoin:** after a restart, all 4 floors and 8 display cars were rebuilt on a different plot (twice: the owner on plot 20, Player1 on plot 6).
- **Phone** (iPhone 13 simulator): rode escalator 1→2 and arrived on floor 2; the camera follows the rider. The Guide page and chart fit.
- **Performance** (Studio, one PC; server and client share one process):
  - baseline (my 4-floor plot only): client 60 fps (1%-low 51); server tick 16.7 ms; 8,060 parts;
  - all 20 plots maxed (19 copies of a 4-floor build + 16 display cars each = 320 cars): 23,454 server parts, client sees 12,227 (streaming); client still 60 fps (1%-low 52); server tick 16.7 ms (worst 19 ms).
  - The floors themselves are small: about 78 parts per plot, about 1,400 for 19 plots. Display cars are the big cost: 46 parts each, not the plan's 20, about 14,000 for 304 cars.
  - Studio's memory figure rose about 420 MB with everything maxed, but it counts server and client together and doesn't free memory right away, so no reliable per-side number.
- **Logs:** no script errors.

**Not tested:**
- touch-thumbstick walking (rides on the phone simulator used the same walk-to-point helper as PC);
- a real low-end phone's frame rate.

**Known limits** (`shortcut:` candidates):
- The stairs are a smooth ramp with step lines, not real steps: safer (no snagging) and fewer parts.
- No 1-second "rise" animation when a floor is bought; it appears at once.
- The labels drawn on top (step B) show through the floor slabs, so from floor 1 you may see floor-2 labels through the ceiling.

**Test data restored:**
- the owner's save back to the exact snapshot taken first (cash $999,952,000, garage 3, 4 displays, floor 1, the same 11 cars and displays 1–4; Guide seen/hint reset);
- the test players Player1 and Player2 back to their starting data.

**Screenshots:** `screenshots/phase9-C/` (local, not in git).

## 2026-12-13 — Phase 9 step B: dealership upgrades + showroom (branch `phase9-draft`, not merged) — STOP at approval point 3

**Plan answers:** the owner's 9 answers are written into `PHASE9_PLAN.md` as decisions (pushed on `phase9-plan`).
CLAUDE.md has the new edit-mode rule (on main).

**Built (code only; no edit-mode changes to the place, so no backup was needed):**
- **Upgrades** (`Config.Upgrades`, every price a placeholder [TUNE]):
  - garage 5 → 16 cars in 5 steps;
  - 2 free displays, then buy displays one by one (4 per floor, up to 16);
  - floors, staff and the customization shop show **"Coming soon"** (steps C, D, E).
  - Order rules: "Build floor N first" and "Fill floor N's displays first".
- **SORA → My Dealership** now has three tabs:
  - **Showroom:** put a car on a display, take it off, For sale… / Stop sale;
  - **Sales:** the old listings page;
  - **Upgrades:** the buy buttons with the reason when you can't buy.
- **Cars on show** (`ShowroomService`):
  - anchored copies on the plot's displays, with a "Name · Rarity / On show" label;
  - can't be stolen, driven, instant-sold, listed at the Car Market or used for contracts (decisions 1 and 3);
  - **For sale** sells the car right on its display. It ends when the owner leaves; the layout is kept (decision 2);
  - the showroom has no listing limit; the Car Market keeps its limit of 3.
- **Signs on the plot:** "GARAGE · n CARS" on the garage header, and a 🔒 on each display not bought yet.
- **Data:**
  - `Dealership.Upgrades` and `Dealership.Showroom`;
  - old saves get the defaults;
  - `DataService.Derive` fixes sizes and drops showroom entries for cars that are gone.
- **Guide:**
  - the Dealership page is filled in, with a NEW badge and a floors × displays price chart;
  - the Market page says the showroom has no limit.

**Tests** (solo playtest; real clicks unless noted):
- **Old data:** an old save got the defaults (garage 5, 2 displays).
- **Showroom tab (real clicks):**
  - put a car on display 1;
  - For sale → "Listed Aurex Zenith for $180,000 in your showroom";
  - Stop sale → "on show again";
  - Take off → back in the garage, display empty.
- **Upgrades (real clicks):**
  - the garage buy took exactly $5,000;
  - displays 3 and 4 took $2,000 and $4,000;
  - display 5 shows "Build floor 2 first";
  - floor, staff and shop show "Coming soon".
- **Forced remotes:**
  - BuyUpgrade for Display 5, Floor, Staff, Shop, "Hack", 5 and {}: all refused;
  - 10 quick Garage buys: only 1 went through;
  - bad SetShowroom arguments are ignored.
- **A shown car is refused** for spawn, instant sell, a Car Market listing and the contract board, each with the right message.
- **Limits:** 4 cars for sale in the showroom at once (more than 3 allowed). The Car Market took 3, and the 4th was refused: "You can list at most 3 cars at the Car Market."
- **After a restart:**
  - the 4 cars were still on display;
  - every "For sale" had ended (no listings);
  - upgrades kept (garage 9, 4 displays);
  - cash kept.
- **Plot:** the garage sign reads "GARAGE · 9 CARS"; display models are anchored, marked Listed and not in `workspace.Cars`.
- **Phone and tablet:** Galaxy A06, iPhone 13 and iPad screenshots of the Showroom and Upgrades tabs fit.
- **Logs:** no errors (only old Rojo reconnect warnings).

**Found and fixed while testing:**
- From outside, the showroom glass hid the "On show" and price labels. Those two labels are now drawn on top (`AlwaysOnTop`).
- Studio's screenshot tool doesn't capture labels drawn on top, so the fix is **not proven by a screenshot**.
- To check in your live test: walk up to the glass from outside.
- Earlier: Dealership.luau failed to load because of a string-escape mistake; fixed before testing.

**Not tested:** a second player buying from your showroom in person (needs a 2-player test). The sale code is the
existing Phase 7 one, plus "the display empties after a sale".

**Test data removed:** 7 test cars, cash back to $1,000, upgrades and showroom back to defaults, Guide seen/hint reset.
**Screenshots:** `screenshots/phase9-B/` (local, not in git).

## 2026-12-13 — Phase 9 plan rewritten + step A: SORA Guide app (branch `phase9-draft`, not merged) — STOP at approval point 2

**Plan:** `PHASE9_PLAN.md` on `phase9-plan` (main merged in) is rewritten with the owner's decisions:
- garage 5 → 16;
- floors and displays with glass escalators;
- staff that walk visitors to cars;
- the customization shop;
- everything bought from SORA, with no gameplay advantage;
- stolen cars arrive with the default look;
- tuning, repair and the level sign dropped;
- the Guide app.

The plan includes the plot space check, a performance budget for 20 maxed plots, no-fling escalators (anchored
conveyor parts, nothing simulated), placeholder prices (about $600k for everything), build steps B–E with approval
points, and 9 gameplay open questions.

**Built (step A, the Guide):**
- **SORA tile 📖 Guide** (first tile):
  - 6 tabs (Start, Cars, Chases, Money, Dealer, Soon) and 21 topics: 14 with 4–5 steps, 2 dealership pages and 5 🔜
    pages as "Coming soon" teasers;
  - 9 diagrams drawn from frames (no images): keys, rarities, spawn chances, unlock bars (the real green zone per
    rarity), chase timeline + phase 1 → 2, Normal vs Hot, earnings table, sale → tax, daily rewards.
- **Numbers:** every number is a `{Config.Path:format}` token, filled when the page opens. `Guides.Check()` runs at
  server start in Studio and asserts the formats; it prints "[Guides] all 21 topics OK".
- **NEW pills:** per topic, with a red dot per tab and "New" on the tile, from data `GuideSeen` (topic → version). The
  server keeps only known ids, so junk ids are dropped.
- **One-time hint:** "New here? Open SORA → 📖 Guide" beside the SORA button after the beginner pick, for 12 s.
  Tapping it opens the Guide. It's saved as `GuideHint`, so it never shows again.
- **Files:**
  - new: `shared/Guides.luau`, `client/Pad/Guide.luau`, `client/Controllers/GuideHintController.luau`;
  - changed: Remotes (`SeenGuide`), DataService (`GuideSeen`, `GuideHint`), PadService (handler, PadState, self-check),
    client Settings, PadController (tile, `OpenApp(name, ...)`).

**Tested** (solo playtests; real I key, mouse clicks and phone taps in the simulator):
- the hint click opens the Guide;
- tabs, cards and pages work, and every topic renders its steps or teaser plus its diagram with no unfilled token
  (all 21 checked in a loop);
- seen state is saved per topic and survives a restart, and the hint shows only once;
- the server dropped `SeenGuide("NotATopic")`, `{}` and `12`;
- no script errors.
- **Fixed during the test:**
  - tabs were in alphabetical order;
  - `OpenApp` cleared the topic when the Guide was already open;
  - the NEW pill covered long titles on phones;
  - opening a page directly didn't clear its NEW.

**Screenshots** (local, `screenshots/phase9-guide/`, git-ignored): PC 1733×823 (hint, home, tabs, keys, unlock bars,
chase), iPhone 13 (list, steps, earnings), Galaxy A06 and iPad 9th gen.

- The test profile's guide data was reset, so the owner sees the hint and NEW pills.
- Not tested: gamepad navigation inside the Guide, and a brand-new real account (the hint was tested on the Studio
  profile after a data reset).

## 2026-12-13 — Ram-hit fix — APPROVED (owner's live test), merged

- The owner tested the fix live with real players and approved it.
- `hitfix` merged into main (merge commit, no squash) and pushed.
- `rojo build` passes. A quick solo playtest on main started clean: the services load, `CarImpact.Check()` passes and no script errors.
- The "rammer's screen drives through the target" feel issue is still open (noted above).
- **Owner: publish the place** so live servers get the fix.

## 2026-12-13 — Ram-hit fix built: server "would they have hit?" check (branch `hitfix`, merged 2026-12-13)

**What changed** (one check, shared by chases and Hot contracts, all server-side; no new remotes, no client changes):
- **Every server frame:** the server already keeps 0.5 s of both cars' positions and speeds. It now also keeps their direction (`frames`).
- **"Knocked" = the car's speed changes by ≥ `HitJumpSpeed` 10 studs/s within `HitJumpTime` 0.1 s.** That is `CrashController`'s crash response on that driver's screen; brakes and throttle are far slower. Each knock is checked once.
- **"Would they have hit":** the server takes both cars from just before the knock and moves them on with their speed and turn rate. A hit counts if the hulls would overlap while closing at ≥ `HitMinRelSpeed` 20.
  - **The hit car's own knock:** the server looks `HitProjectTime` 0.25 s + both players' pings ahead (at most 0.7 s).
  - **The rammer's own knock:** the server looks only `HitProjectSelf` 0.35 s ahead, whatever the pings.
- **Kept:**
  - the real-touch check (hulls within 1.5 studs on the server);
  - the speed caps (implausible speeds are ignored);
  - `HitCooldown` and one hit per contact.
- **Removed: the old "bounce" check** (within 3–8 studs + the rammer slowed down). In the re-test it counted near miss #21 as a hit, and the new check covers what it was for.
- **`HitLog`:** each line now shows every check, and whether a hit counted through the projection or a real touch.
- **Files:**
  - `ChaseService.luau` (`jumpFrom`, `turnRate`, `wouldHit`, `projectedHit`, `measuredVel`);
  - `CarImpact.GapAt` (`Gap` for given positions; `CarImpact.Check()` still passes);
  - `Config.Chase` (new `HitJump*`/`HitProject*`/`HitMaxTurn` values, old `HitReach*`/`HitBounce*` removed).

**Cheating:**
- A client can't send anything new.
- The hit car's knock happens on the hit player's own screen, so a rammer can't cause it.
- The rammer can fake a knock on its own car, but only within 0.35 s of a collision the server already sees coming at ≥ 20 studs/s. Its own lag doesn't widen that window.
- Projected speeds are capped at the movement the server measured (+10%), so a client can't report a lunge it didn't make.

**Re-test** (same method as the measurement entry below):
- 2-player Studio playtest, scripted drivers on each car's own client, same 23 rams, a Hot-contract-style target.
- Plus 2 **curving swipes** (24–25): the rammer keeps steering into the target all the way, instead of locking straight 25 studs out.
- Final code, run once at each ping:

| | ~90 ms ping (both 0.09 s) | ~200 ms ping (both 0.20 s) |
|---|---|---|
| Rams 1–20 counted | **18 / 20** (was 9 / 20) | **15 / 20** |
| Curving swipes 24–25 | 2 / 2 | 2 / 2 |
| Near misses 21–22, gentle bump 23 | 0 / 3 | 0 / 3 |
| Counted through | projection 18, real touch 2 (incl. 24–25) | projection 16, real touch 1 |

- **Misses at ~90 ms:** the straight 45° swipes 18 and 19.
  - Only the target's screen showed a crash (its early guess of the rammer).
  - The rammer's screen didn't.
  - The server projects the two cars passing 1.5–1.7 studs apart.
  - That is the same picture as near miss #21 (a 1.2-stud pass, phantom crash on both screens). Counting those would also count near misses, so they stay uncounted.
  - The curving swipes count.
- **Misses at ~200 ms:**
  - 02, 18, 19: no crash on either screen; the scripted driver aims at a 200 ms-old copy of the target and drives past it.
  - 03 and 17: only gentle nudges at closing speeds of 10 and 17 studs/s, measured on the target's own screen, below the hit speed of 20.
  - So every ram that crashed on a screen at ≥ 20 counted.
- **Earlier runs while tuning** (~90 ms):
  - 17 / 20: the "before" frame was taken mid-knock, because the server smooths a knock over ~3 frames. Fixed: the server now takes the oldest frame in the 0.1 s window.
  - 19 / 20 + near miss #21 counted: the old bounce check, now removed.

**Separate feel issue (not fixed, for later):**
- On high ping, each screen guesses the other car about `2 × ping + 0.22` s ahead.
- So the hit car's screen often shows the crash early, while the rammer's screen sometimes shows its car driving through the target with no crash (6 of 20 rams in the first measurement).
- Hits now count either way, but it can look wrong to the rammer.
- Fixing it would change how crashes feel, e.g. option 3 of the measurement entry: a smaller look-ahead, and letting the rammer's screen crash on the target as shown.

**Not tested:** real players with real keys, live servers, more than 2 cars in one chase, and packet loss. The owner's live test with real players is next. Test tools (drivers, recorders) stayed in the session scratchpad; the place has none (checked).

## 2026-12-13 — Ram-hit fix, steps 1–2: measurements and fix options (branch `hitfix`, no gameplay changes)

**How it was measured.**
- **Setup:**
  - a 2-player Studio playtest in the big parking lot at (700, −3100);
  - Player1 rammed in a Kestrel GT, and Player2's Rook Wagon was the target, registered as a Hot-contract-style target (`ChaseService.Targets`), so the real hit check and `HitLog` ran.
- **Driving:**
  - simulated keys don't reach A-Chassis in either window, so each car was driven by a test-only bot on its *own* client;
  - the bot works like throttle and steering: speed changes are limited to 35–70 studs/s², and turning is a yaw rate;
  - the A-Chassis parking brake and engine motor were released while the bot drove;
  - the rammer chases the target with lead, then locks steering 25 studs out, keeps the throttle 0.6 s, then brakes;
  - so the crashes are the game's own `CrashController` responses on each screen, and each car's physics belong to its driver as in real play.
- **Recording:**
  - each client recorded its own hull, the other car's hull as shown on its screen, and `CrashController.Log`, all on server time;
  - the server recorded `HitLog` and the counted hits;
  - "true gap" = the two cars' own-client positions at the same moment (where each car really was).
- **Two batches of 23**, 10 s each: 20 real rams (5 rear-end, 6 T-bone, 4 head-on, 3 glancing, 2 angled swipes, including fast-vs-slow), 2 near misses (passing 1–2 studs apart), 1 gentle bump (closing 10).
- **Network:**
  - batch 1 at Studio's ~0 ms;
  - batch 2 with simulated lag of 40 ms each way + 10 ms jitter (~90 ms ping, a normal live value).
- **Test-only code:** the bot, the recorders and a test upload remote existed only inside the playtest. Nothing was saved to the place or to `src/`, and the leaderboard store was stubbed before stopping.

**Results with ~90 ms ping (batch 2).** "Counted" = the server's hit check.

| # | Ram | Counted | Server min gap (reach) | True min gap | Rammer's screen crashed | Target's screen crashed | Why not counted |
|---|---|---|---|---|---|---|---|
| 1 | rear 80 vs 40 | ✅ | 1.40 (3.0) | 2.21 | no | yes | |
| 2 | rear 110 vs 60 | ❌ | 7.72 (3.0) | 7.97 | no | yes | never in reach |
| 3 | rear 140 vs 70 | ❌ | 5.92 (3.0) | 5.03 | no | yes | never in reach |
| 4 | rear 150 vs 20 | ❌ | 1.93 (3.0) | −0.62 | yes | yes | in reach + bounce, not in the same frame |
| 5 | rear 70 vs 10 | ✅ | 0.37 | 0.18 | yes | yes | |
| 6 | T-bone 90 vs 40 | ✅ | −5.50 | −5.86 | yes | yes | |
| 7 | T-bone 120 vs 60 | ✅ | −6.35 | −6.52 | yes | yes | |
| 8 | T-bone 70 vs 30 | ❌ | 6.54 (3.47) | 3.58 | yes | yes | never in reach |
| 9 | T-bone 100 vs 50 | ✅ | −6.60 | −6.76 | yes | yes | |
| 10 | T-bone 130 vs 15 | ✅ | 2.18 (5.61) | 1.43 | yes | yes | |
| 11 | T-bone 60 vs 60 | ✅ | −11.03 | −11.01 | yes | yes | |
| 12 | head-on 60 vs 40 | ⚠️ | 6.52 (3.99) | 2.09 | yes | yes | the ram itself missed; a slow follow-up bump counted |
| 13 | head-on 90 vs 50 | ❌ | 7.67 (5.59) | 1.81 | yes | yes | never in reach |
| 14 | head-on 50 vs 30 | ❌ | 3.63 (3.18) | 3.85 | yes | yes | never in reach |
| 15 | head-on 80 vs 60 | ⚠️ | 8.24 (3.0) | −0.12 | yes | yes | the ram itself missed; a follow-up bump counted |
| 16 | glancing rear, 4.5 off | ✅ | −0.11 | −0.19 | yes | yes | |
| 17 | glancing rear, −4.5 off | ✅ | 0.02 | 0.25 | no | yes | |
| 18 | swipe from left | ❌ | 2.93 (3.0) | 3.26 | no | yes | no bounce (the hitter's own speed didn't drop) |
| 19 | swipe from right | ❌ | 4.07 (3.0) | 4.23 | no | yes | never in reach |
| 20 | glancing head-on, 4 off | ❌ | 5.03 (4.38) | 3.66 | yes | yes | never in reach |
| 21 | near miss, head-on pass 9 off | 0 ✅ | 5.88 | 4.99 | **yes** | **yes** | (correct: no hit) |
| 22 | near miss, rear pass 8 off | 0 ✅ | 3.97 | 4.02 | no | no | (correct) |
| 23 | gentle bump 25 vs 15 | 0 ✅ | — | 6.01 | no | no | (correct) |

- **Hit rate at ~90 ms ping:** **9 / 20** rams counted on the ram itself (11 / 20 including follow-up bumps). Near misses and gentle bumps: 0 / 3 counted, which is correct.
- **Hit rate at ~0 ms ping (batch 1):** 17 / 19 (one head-on was a bot miss: the cars never came within 30 studs). So the problem grows with ping, which is why it showed up live and not in earlier Studio tests.

**Main reasons for misses (from the recordings):**
1. **The hit car's screen reacts too early.** Each screen predicts the other car ahead by `2 × ping + 0.22 s` (≈ 0.4 s at 90 ms; `CrashController.presentFrame`).
   - The target's screen saw the predicted rammer arrive first in 16 of 20 rams and knocked the target away while the real rammer was still **4–13 studs** behind (true gap at that moment).
   - The real cars then never touch: the true min gap was 2–8 studs in the missed rams.
2. **The server's "reach" is too short for that** (3 studs, up to 8 at high closing speed, `Config.Chase.HitReach*`). It isn't scaled by ping, so the misses are the "never in reach" lines.
3. **The two screens disagree.**
   - In 6 of 20 rams (all rear-ends and swipes) the rammer's screen showed **no crash** and drove through the late copy of the target, while the target's screen showed a crash.
   - This is the owner's first data point again.
   - On the near miss #21 both screens showed a crash that didn't happen (a "phantom crash"), so client crash reports alone can't be trusted as hits.
4. **The bounce check fails on swipes.** A side swipe barely slows the hitter, so "hitter's own speed didn't drop" (#18).

**Offline check of option 1 below on the same data** (true positions, no game change):
- When either car's speed jumped by ≥ 10 studs/s in one frame (a crash response; brakes and throttle can't do that), I took both cars just before the jump and projected them forward along their velocities for up to 0.6 s.
- The hulls would have overlapped in **18 of 20 rams**, 0.05–0.30 s later, with closing ≥ 21. Near misses and the gentle bump: **0 of 3**.
- The 2 it missed are the curved swipes (#18–19): the rammer was still turning, so a straight projection passes beside the target. Projecting with each car's turn rate should catch them (not yet tested).

**Fix options (step 2, not built):**

1. **Server "would they have hit" check — recommended.**
   - **How it works:** the server already keeps a short history of both cars (`frames`). When either car's speed suddenly jumps (a crash response on its screen), it looks at both cars just before that, and projects them forward along their speed and turn rate for up to about both pings + 0.2 s.
   - **When it counts:** the hulls would overlap in that time, with a closing speed ≥ `HitMinRelSpeed`.
   - **Reliability:** 18/20 measured with straight projection; it should reach 19–20/20 with the turn rate. Near misses and gentle bumps: 0/3.
   - **Cheating:**
     - it only uses motion the server sees; there are no new client messages or remotes;
     - a rammer can't make the target jump;
     - a modded rammer could fake a sudden stop of its own car just before reaching a target it was driving straight into, which earns only a hit it was about to make anyway;
     - when only the rammer's car jumped, the window is made shorter (≈ 0.15 s) to limit that;
     - the existing speed caps, cooldown and one-hit-per-contact stay.
   - **Feel:** none (crashes on screen stay exactly as now).
2. **The hit car's screen reports the crash, and the server confirms it.**
   - **How it works:** the target's client (which reacted first in 16/20) sends "hit by X at time t"; the server checks in its history that X was close and closing fast at that time.
   - **Reliability:** high when the target is honest. But the target in a chase is the thief, who *loses* HP from hits: a modded thief simply never reports, so the server check from option 1 is still needed as a fallback.
   - **Cheating:** phantom crashes on near misses (#21) would be reported too, so the server must also reject those.
   - **Overall:** more work (a new remote, rate limit) for no gain over option 1.
   - **Feel:** none.
3. **Make the two screens agree, and widen the server's reach by ping.**
   - **How it works:**
     - predict the other car by about the real one-way delay instead of `2 × ping + 0.22`, so the target's screen reacts later;
     - let the rammer's screen also crash on the shown copy, so it can't drive through it;
     - scale `HitReach` with both pings.
   - **Reliability:** depends on ping, likely still several misses at 90 ms+. Widening the reach risks counting near misses: the true gap on miss #21 was ~5 studs, the same as several real rams.
   - **Cheating:** hard to cheat (server only), but the least reliable.
   - **Feel:** fewer early bounces and fewer drive-throughs, so it changes how crashes feel.

**Recommendation:**
- **Option 1.** It fixes hits without changing how crashes feel, and adds nothing a client can send.
- The "rammer's screen drives through the target" look (reason 3, 6/20 rams) is a separate *feel* problem. Part of option 3 could fix it later if the owner wants.
- **Target for the build:** ≥ 18/20 real rams on moving cars counted at ~90 ms ping, near misses and gentle bumps 0, re-measured with the same 23-ram batch.

**Not changed:** no `src/` or place changes. The bot and recorder scripts are in the session scratchpad only (test tools, not game code).

## 2026-12-13 — Phase 8 — APPROVED, merged

- The owner approved Phase 8 (SORA) after the final playtest.
- Local backup before merging: `G:\roblox games\car-game-backups\place-before-phase8-merge-2026-12-13.rbxm` (Workspace City/Dealerships/Marketplace, ReplicatedStorage, ServerStorage, ServerScriptService, StarterPlayer, StarterGui, Lighting; MCP cannot run File → Save to File).
- `phase8-draft` was merged into `main` as a merge commit (no squash) and `main` was pushed. `rojo build` passes.
- Studio sync: the branch checkout during the merge left Studio half-synced (Rojo crashed; `Menus` missing). The owner reconnected Rojo; all 64 scripts then matched `src/` (no missing or extra; size differences are only CRLF on disk).
- Quick solo playtest on `main`: loads with leaderstats and all 13 SORA tiles; no errors (only the old A-Chassis sound warning, id 203785492).
- Publishing (File → Publish to Roblox) is done by the owner in Studio, so the live game gets SORA.

## 2026-12-13 — Phase 8 step C: Texts removed; Profile, Collection, Daily Challenges, Camera (branch `phase8-draft`, merged 2026-12-13)

**Texts removed (owner, approval point 3).** Deleted `Pad/Texts.luau` and `TextsService.luau` (with the `SORA_` TextChannels and friend checks), the remotes `SendText`/`TextReceived`/`GetContacts`/`Contacts`/`TextResult`, `Config.Texts`, the "Text from …" Alerts kind and the Texts badge. PHASE8_PLAN.md and the patch note were updated. Checked in a playtest: no tile, no remote, 0 `SORA_` channels; the home grid, Alerts and Menus still work.

**Built**
- `ProgressService` (server only): stats, the daily set, the Progress remote (`GetProgress` → `Progress`).
  - Hooks call `ProgressService.Event` at the real moment from Steal/Chase/Contract/Dealership/Earnings/Economy/Listing.
  - A 5 Hz sampler tracks drive studs and drift seconds through `Util/TrustedStep` (the earnings check, now shared: speed ≤ top speed × factor, upright, on the ground).
  - A 1 Hz tick handles time played, the Car Market visit (Marketplace box) and the 24 h set.
- Data: `Stats`, `Daily = { GivenAt, Set, Seen }`, `EverOwned` (set in AddCar/AddRecord/TransferRecord, and back-filled on load from the cars owned now).
- `shared/Challenges.luau`: the pool of 22 (7 Easy, 8 Medium, 7 Hard, the owner's list; the count is asserted). Rewards `Config.Daily.Reward` (Easy $300, Medium $1,000, Hard $3,000) [TUNE].
  - Paid automatically: "Challenge complete! +$X" toast and an Alerts entry (🏅).
  - Rules as approved: steals count at the steal, the same victim once per challenge, $10k counts only earnings/contract/chase pay, a listing counts after 5 min or when sold, Market buy = building or showroom, unfinished challenges vanish with the new set.
- Chase won/lost per the plan. Owner recovers = owner won, holders lost. Thief keeps / chaser takes = holder won, others lost. Timeout or leaving = holders lost.
- Apps:
  - **Profile** (👤): net worth, stats, biggest steal.
  - **Collection** (🚘): every CarCatalog car, owned-ever ones in full; the rest as black ViewportFrame silhouettes with "???"; "x / N collected".
  - **Daily Challenges** (🎯): 3 cards, a progress bar, the countdown.
  - **Camera** (📷), photo mode:
    - orbit around your car or character, at most 40 studs;
    - hides every ScreenGui, the CoreGui and the touch controls;
    - filters None/Warm/Cool/B&W/Vivid; Hide controls; a tap shows them again;
    - exit by button, gamepad B or another menu;
    - blocked in a chase, in a Hot contract, or above 5 studs/s, and ends if one starts.
- Raceboard 🏁 and Travel 🧭: greyed "Coming soon" tiles (toast on tap).
- Dev panel "Daily" row (Studio only): New set, Done 1–3, Age 24 h, Reset stats.

**Tests** (2-player playtest, real keys/clicks where possible; test positioning, giving a known set, and the unlock presses (computed from the zones and sent via `SubmitUnlock` like the client does) were scripted)

| Test | Result |
|---|---|
| Easy: Visit the Car Market (P1 walks in) | Done, +$300 once, toast + Alerts entry |
| Easy: Steal 2 cars | P2 steals P1's car (1/2), P1 steals it back, P2 steals it from P1 again → still 1/2 (Stolen stat 2); a spawn car → 2/2, +$300 |
| Medium: Sell or list | List + unlist right away → still 0 after the 5-min mark. A listing left up → counted at 5 min, +$1,000 |
| Medium: Buy at the Car Market | P2 real E at P1's listing + real click "Buy $1,500" → done, +$1,000 (cash 11,300 − 1,500 + 1,000) |
| Hard: Steal a Super or Hyper | Real F at a Nyx Spectre spawn → done, +$3,000; Biggest steal "Nyx Spectre $60,000"; the chase ran out → thief ChasesWon 1, EscapedBy set |
| Drive anti-farm | Real W counted 558 studs; teleport 3,000 studs and back, then 900 studs/s for 2 s → +0 |
| 24 h reset | Dev "Age 24 h" → new set within 1 s, countdown 24 h, the unfinished Drive 10k gone |
| Rejoin | Stats, set, done flags, GivenAt, EverOwned all the same after the playtest restart; no double pay |
| Collection | Back-fill: P1 PacerHatch, P2 RookWagon, owner PacerHatch + AurexZenith. Counter 2/7 after a test car was added; silhouettes for the rest |
| Photo mode | Wheel out capped at 40.0 studs; real drag orbits; filters; Hide + tap. A chase start or Hot contract exits it with 16/16 HUDs back; blocked at 70 studs/s; Exit button restores camera, CoreGui, touch controls |

**Fixes during testing:**
- The Profile icon 🪪 showed as an empty box, so it's now 👤.
- The photo drag now uses position changes (Studio's input simulator sends no Delta).
- The phone touch controls are hidden in photo mode (`GuiService.TouchControlsEnabled`, restored on exit), and so is any ScreenGui added while it's on.
- The hint was shortened for phones.

**Screenshots** (local, `screenshots/phase8-stepC/`, git-ignored): home, Daily, Profile, Collection and Camera on PC, iPhone 13 and iPad (landscape).

**Not tested:** gamepad (Thumbstick2 orbit, B exit) and real pinch zoom; the other 17 challenges by real play (each one's event hook is in place); drift (same trusted-step gate as drive).

**Test data removed:** P1 $13,950 + PacerHatch, P2 $11,000 + RookWagon. The test RookWagon and both trade-log entries are gone. Stats, Daily and EverOwned were reset (EverOwned back to the back-filled cars) for P1, P2 and the owner account; NetWorth_Studio is empty (writes stubbed before leaving).

## 2026-12-13 — Phase 8 step B: Settings, Alerts, Updates, Leaderboard, Texts (branch `phase8-draft`, merged 2026-12-13)

Step A approved (approval point 2). Waiting for **approval point 3**.

**Built:**
- **Settings** (`Config.Settings` [TUNE] holds the defaults and ranges; saved in the profile as `Settings`).
  - `SaveSettings`: rate 2 s. `PadService.CleanSettings` keeps known keys only, type-checks booleans, clamps numbers
    (NaN → default) and checks choices.
  - Client: `src/client/Settings.luau` (Get/Set/OnChanged; saves while there are unsaved changes) and
    `SettingsController`.
  - SettingsController handles:
    - the SoundGroups Engine (car sounds), Effects (SoundService sounds) and Music (no music yet);
    - field of view;
    - Low effects (Bloom/SunRays/DepthOfField off, no crash sparks);
    - left-handed A-Chassis drive buttons.
  - The existing controllers read the rest:
    - crash shake (CrashController);
    - mini map on/off and size (MapController; cash, drift hint and drift button follow the size);
    - key hints ("[R]", "(Shift / B)", "[I]");
    - km/h or mph (DriftController);
    - spawn alerts (banners and rings; still logged in Alerts);
    - chase invites (banner only; J still joins; still logged);
    - button size (SORA, DRIFT, Flip);
    - left-handed (SORA and DRIFT).
- **Alerts:** session-only, last 50 (`Config.Alerts.Keep`), with an unread badge.
  - `Notify(text, kind)`: contract fail/complete and sales (instant sell, a listing bought or sold) pass a kind; plain
    toasts don't.
  - Also logged: car spotted, steal alert, chase invite, chase result, "Text from …".
- **Updates:** `src/shared/PatchNotes.luau` (note 1: "Welcome to the city!", Phases 1–8). "New" badge until opened;
  `SeenUpdates` (rate 2 s, clamped) saves `LastSeenUpdate`.
- **Leaderboard:** "This server" (leaderstats NetWorth) and "All servers · top 10".
  - Store: OrderedDataStore `NetWorth_v1`; `NetWorth_Studio` in Studio.
  - Writes: at most every 5 min per player, only when the value changed, plus on leave.
  - Reads: every 5 min per server, cached, with names from UserService.
  - Every call is pcall-ed. The app shows "updated n min ago", or "unavailable right now" if nothing was ever read.
  - The Studio log prints the sorted-store request budget on every read and write.
- **Texts** (`TextsService` + `Pad/Texts.luau`): friends in this server only. Nothing is saved.
  - **Changed from the plan:** `TextFilterResult:GetChatForUserAsync` is deprecated and returns "" (live too; found in
    the first test). Texts now go through **TextChatService**, which filters each message for its receiver and applies
    chat privacy and blocking.
  - For each pair of friends here who may chat (`IsFriendsWith`, cached; `TextService:CanUsersDirectChatAsync`), the
    server makes a private TextChannel `SORA_<low>_<high>` with only those two in it.
  - The channel's server `ShouldDeliverCallback` refuses a text unless:
    - SORA is allowed;
    - it is ≤ 150 characters;
    - the sender keeps to one text every 2 s;
    - the two are still friends.
  - A refusal reaches the sender as `TextResult` ("Not sent: …"). The receiver also drops texts from blocked players.
    The channels are removed when either player leaves.

**Tested** (2-player multiplayer playtests + solo with the device simulator; real keys and clicks unless noted):
- **Settings take effect** (P2; set through the Settings module; FOV and mini map also by real clicks on the app's
  buttons):
  - Volumes: Music 0.2, Effects 0.3, Engine 0.4 on the groups. All 74 sounds of a spawned car were in Engine; the
    SoundService sounds were in Effects.
  - FOV 85 (and 70 → 75 with a real click on +).
  - Mini map hidden (also by a real click); Large = 286 px.
  - Speed label "0 mph". Key hints off: "hold DRIFT", "Flip car", "SORA".
  - Low effects: Bloom, SunRays and DepthOfField off.
  - Button size 1.2: DRIFT 91 px. Left-handed: SORA and DRIFT moved sides.
  - **Crash, a real ram into a parked car:**
    - with shake off and Low effects on: crash sound, no sparks, camera roll 0;
    - with both switched back: sparks, and camera roll 0.0205.
  - Spawn alerts off: a real spawn (SpawnNow) showed no banner and an invisible ring. Switching them on showed both.
  - Chase invites off: the invite banner stayed hidden.
  - Both were still logged in Alerts.
- **Forced bad SaveSettings:**
  - MusicVolume NaN → 0.5;
  - EffectsVolume 5 → 1;
  - EngineVolume "loud" → 1;
  - FieldOfView -20 → 60;
  - MapSize "Huge" → Normal;
  - CrashShake "yes" → default;
  - ButtonSize 99 → 1.4;
  - the unknown key "Hack" dropped.
- **Rejoin:**
  - P2: FOV 85, music 0.2, mph, mini map off, left-handed and Updates seen were all back after a new playtest.
  - Studio account: the left-handed phone layout came back after a restart.
- **Alerts:** a contract Notify with a kind was logged with badge 1 (SORA button and tile); a plain "Bid at least" toast
  was not. Spawn, chase invite and "Text from" entries were also logged (badge 4).
- **Updates:** "New" on the SORA button and the tile. Opening it with a real click cleared both and saved
  `LastSeenUpdate = 1`.
- **Leaderboard:**
  - Both lists showed (P1 $13,950, P2 $11,000).
  - Writes and reads were logged with the budget ("sorted writes 366, sorted reads 132").
  - A failing stub store: `ReadNow` didn't throw, logged "read top 10 (failed)", and the app kept the cached list
    ("updated 3 min ago").
  - With no list ever read, it shows "All servers · unavailable right now".
- **Texts:**
  - P1 typed "hi, meet me at the marketplace" in the app (real clicks, real typing, Enter). Typing "i" didn't toggle
    SORA. The server's callback passed it and the sender saw it.
  - Spam: the second text within 2 s → "Not sent: Slow down: one text every 2 s."
  - 151 characters → "Not sent: Too long (max 150 characters)."
  - The pair marked not-friends → "Not sent: You can only text friends."
  - Receiver side (P2): message-shaped input to `Texts.OnMessage` gave:
    - badge 1 on the Texts tile and SORA button;
    - an Alerts "Text from Player1" entry;
    - the bubble shown on opening the chat (real clicks);
    - unread cleared.
  - This test found a bug, now fixed: the friend id was lost for the player whose id comes first in the channel name.
- **Screenshots:** 18 shots in `screenshots/phase8-stepB/`, kept local (git-ignored: they show the account's display
  name):
  - PC, iPhone 13 and iPad of Leaderboard, Texts (chat; empty list on PC), Alerts, Updates and Settings;
  - phone driving, normal and left-handed.
  The Texts chat screenshot used a stand-in contact (solo has no friend in the server).
- **Logs:** no errors from the new code.
- **Test data removed:** Settings `{}` and `LastSeenUpdate` 0 for Player1, Player2 and the Studio account. The
  NetWorth_Studio entries were removed (store empty), with writes stubbed before leaving. Player1 $13,950 + Pacer
  Hatch, Player2 $11,000 + Rook Wagon, Studio account $1,000 + Pacer Hatch + Aurex Zenith, as before.

**Not tested (Studio can't):**
- **Real delivery between two players.** Studio test players get nothing back from Roblox's filter: even a plain
  message in the default general chat never reached the other test client, although the server's delivery callback
  approved it for both. Every server-side check was tested; the receiver's UI was tested by feeding its handler.
- **A filtered word being replaced:** same reason (no filtered text comes back for test players). TextChatService
  filters every message itself.
- **Real friendship, CanUsersDirectChatAsync and blocking:** test players can't be friends (a Studio-only rule counts
  them as friends).
- All of the above need the owner's live test with a friend (approval point 5).
- **Not checked:** whether SORA texts also show in the Roblox chat window as a separate channel.
- Gamepad buttons, and real devices (simulator only).

**Fixed during the tests:**
- Texts moved to TextChatService (above).
- The receiver bug (above).
- **Left-handed on phones:**
  - Mirroring swapped the steer arrows' order (now swapped back).
  - It moved A-Chassis's Jump (get out) behind the mini map; only the drive buttons are mirrored now.
  - SORA covered the cash label; on touch it now sits just right of the map column.
- **DRIFT overlapped the A-Chassis steer buttons on phones** (from Phase 5, worse with a bigger button size). It now stays
  above the drive row; on short phones it sits just right of the map and cash column.

## 2026-12-13 — Phase 8 step A: SORA shell, Market, Garage, My Dealership (branch `phase8-draft`, merged 2026-12-13)

Plan approved with the owner's 10 answers (PHASE8_PLAN.md, approval point 1; the pad is called **SORA** in the game).
Waiting for **approval point 2**.

**Built:**
- `src/client/Menus.luau`: one menu at a time. Garage, Contracts, the Buy panel, the big map and SORA register; opening one
  closes the other. Spawn-alert banners hide while any menu is open (replaces `menuOpen()`); a bid panel popping up
  closes SORA.
- `PadController` + `src/client/Pad/{Ui,Market,Garage,Dealership}.luau`:
  - Opens and closes with I (bound above the camera and sunk, so I no longer zooms), gamepad Y, and the SORA button on
    the right edge. Gamepad B goes back, then closes.
  - Size: a 4:3 device at 70% height on PC, 75% on tablets and 92% on phones. On a phone while driving it is 50%
    width (`Config.Pad.DriveWidth`; 62% from the plan still covered the ▶/▼ buttons).
  - Closes, and won't open, during a chase (`InChase`) or a Hot contract (new player attribute `HotContract`, set by
    ContractService).
- **Market:** every listing (marketplace and showrooms); sort by price, filter by rarity; "📍 Show on map". No Buy.
- **Waypoint:** `MapController.SetWaypoint`, shown on both maps, as a world marker and as a chip by the mini map
  (click to clear). It clears within 25 studs.
- **Garage:** read-only rows (same builder as the terminal: `DealershipService.GarageRows`), "🏠 Set waypoint home", and
  "Spawn here 💎 Coming soon" greyed.
- **My Dealership:** your listings (Map, Unlist) and List… for any car. The list dialog moved to
  `src/client/ListDialog.luau`, shared with the garage menu.
- **Server:**
  - `PadService` (`Allowed`, `GetMarketListings`/`MarketListings`, `GetPadGarage`/`PadGarage`, rate limit 1 s).
  - `ListCar`: the terminal range check is removed. Away from the garage it needs `PadService.Allowed`.
  - `EconomyService.SellCheck(..., forListing)`: a car parked out in the city can be listed only with no other player
    within `Pad.CityListRange` (100) studs. A break-in (`BeingStolen`), Hot car or chase on it refuses ("Not safe
    now" / "In a chase"), and otherwise the message is "Drive it to your dealership first".
  - List/Unlist from SORA (`fromPad`) refresh SORA instead of popping the garage menu open.

**Tested** (2-player multiplayer playtest + solo with the device simulator; real keys and clicks unless noted):
- **I key:** I opened SORA and the camera distance stayed 10.43. Control: with SORA's binding removed, the same I press
  zoomed 10.43 → 6.34.
- **Listing from far away:** P2 listed the Nyx from 1,473 studs away with real clicks (My Dealership → List… → List).
  SORA showed 1/3, and the garage menu stayed closed.
- **Market and waypoint:** P1 saw the listing and clicked Show on map (chip and world marker at 4,857 studs). The
  waypoint cleared on arrival.
- **Forced Buy from 4,857 studs:** "Walk up to the car to buy it."
- **No overlapping menus:**
  - SORA → M: big map opens, SORA closes. Map → I: the reverse.
  - SORA → E on a listed car: the Buy panel opens and SORA closes.
  - Garage terminal menu → SORA closes.
- **Chase:** `InChase` was set on the server (a chase sets only that attribute; no full chase was run).
  - SORA closed ("SORA closed — you're in a chase"), and I refused to open it.
  - Forced GetMarketListings and GetPadGarage got no reply; a forced ListCar got "Can't list a car right now."
- **Hot contract (real flow):** taking a Hot contract with SORA open closed it ("No SORA during a Hot contract").
  `HotContract` cleared when the contract ended.
- **100-stud rule** (Vanta parked out in the city):
  - P2 at 40 studs: "Drive it to your dealership first" (on the SORA row too).
  - P2 600 away, P1 still seated: "Get out first".
  - P1 out (real Space), break-in flag set: "Not safe now".
  - Flag cleared: listed at Marketplace spot 2; the parked car was removed and stood on the spot.
- **Other refusals:** beginner car ("Beginner car"); a price under 50% ("Price must be a whole number from $11,000.");
  the driven car on the tablet ("Get out first").
- **Unlist and Back:** Unlist from SORA (real click); the Back button works.
- **Regression:** the garage terminal menu and its List… dialog (now the shared module) listed the Kestrel with real
  clicks.
- **Screenshots:** 14 shots (PC 1733×823, iPhone 13 landscape, iPad 10th gen landscape; home, each app, list dialog,
  phone and tablet while driving) in `screenshots/phase8-stepA/`. They are kept local only (git-ignored: they show the
  account's display name).
- **Logs:** no errors from the new code. The old `rbxassetid://203785492` warning and A-Chassis "Sounds" remote drops
  appeared when a car was spawned and seated by script.
- **Test data removed:** the test cars and listings are gone. Player1 $13,950 + Pacer Hatch, Player2 $11,000 + Rook
  Wagon, and the Studio account $1,000 + Aurex Zenith + Pacer Hatch, as before.

**Not tested:**
- Gamepad Y/B (the MCP input tool can't send gamepad buttons).
- A real chase start (only the attribute).
- A real phone or tablet (simulator only).

**Polish found by the screenshots and fixed:**
- The ✕ glyph rendered as a box; it is now X.
- The tile and button icons were tiny.
- The list dialog's text was oversized on PC, and the page showed through the dialog.
- Rows were too small to read on a phone.
- The waypoint chip wrapped onto two lines.

## 2026-12-13 — Phase 7 — APPROVED, merged and published

- The owner approved Phase 7 after a full playtest.
- `phase7-draft` was merged into `main` as a merge commit (no squash) and `main` was pushed. `rojo build` passes.
- Checked in the open Studio place before saving:
  - the code is synced (`Steal.DeliverTimeRare` in Config and ChaseService);
  - all 7 car templates have the simple controls (no `ToggleTCS` in Tune, no Ignition plugin);
  - 24 `MarketSpot`s in `workspace.Marketplace`;
  - `DisplaySpot`s in all 20 showrooms.
- Quick solo playtest: the player loaded with leaderstats; no errors in the log (only the old A-Chassis sound
  asset warning, id 203785492). The place-built parts (car templates, marketplace, showroom spots) exist only in
  the place file, not in git.
- Saving (File → Save to File, local backup) and publishing (File → Publish to Roblox) are done by the owner in
  Studio after this log entry; MCP has no tool for either.

## 2026-12-12 — Phase 7: owner's playtest feedback (branch `phase7-draft`, merged 2026-12-13)

**1. Stolen-car deadlines** (Config `Steal.DeliverTime` 120 / `DeliverTimeRare` 300; `ChaseService`; PHASE5_PLAN.md "Deadlines"):
- Player car, Stock/Street/Sport: deliver within 120 s of the chase start or it goes back to the owner (unchanged rule, new texts).
- Player car, Super/Hyper: deadline 300 s. Chasers are dropped at 2:00 ("Time's up for chasers — only the owner chases
  now"); the chase goes on owner-only ("CHASE · OWNER ONLY") until 5:00 or delivery.
- Spawn car, any rarity: never removed by a timer. A Super/Hyper spawn chase ends at 2:00: "Chase over — <Name> keeps
  the car (deliver it any time)". The 60 s store lock and 30 s abandon rule stay.
- HUD: the thief of a player car sees "deliver in m:ss"; the owner the time left; chasers their own time.
- Timers count from the start of phase 1 (after the 7 s cutscene, when the car is held), as before.

**2. Stealing a car sends your previous car back to your garage** (`VehicleService.ReturnActive`, from `ClaimWorldCar`
and `StealService.Handover`), with "Your <car> went back to your garage." A car in a chase or being broken into stays;
a contract car is returned too (the contract then fails: "your car is gone").

**3. Purchase protection.** Why the owner's live test car wasn't protected (read-only check of the live DataStore): the
Kestrel GT is worth $22,000 and was bought for $11,000 (50%), so rule B gave no protection, correctly; nothing said why.
No code bug found in the rule, the record or `IsStealable`. Now always visible:
- listing board + Buy panel: "🛡️ Protected for 3 days after purchase" or "❌ Not protected — price under full value /
  seller owned it less than 24 h / protected in the last 7 days"; the List dialog says why too;
- after buying: "Your <car> is protected for 3 days"; garage row "🛡️ 2d 23h left";
- a protected car in the world has a 🛡️ above it (server BillboardGui, `StealService.updateShield`) and no Steal prompt;
- Studio dev panel → Skip → "Age my cars 25 h".

**4. Simple driving controls** (`tools/BuildCars.luau`): W/Up, S/Down, A/D, Shift drift only; automatic gearbox; every
other A-Chassis binding deleted from `Tune.Controls`; Ignition (F / gamepad B), Controls Module (V), MSteer Camera
plugins removed; the gauges' click buttons and V toggles cut; the phone Tap/Tilt switch hidden. Dry run on an unparented
chassis copy passed (only W/S/A/D, arrows, gamepad triggers + stick left). Backup before the rebuild (contents of
Workspace, ReplicatedStorage, ServerStorage, ServerScriptService, StarterPlayerScripts, Lighting effects; not a full
.rbxl): `g:\roblox games\backups\car-game-before-simple-controls-2026-12-12.rbxm`. **Templates rebuilt in edit mode
with the owner's OK** (`BuildCars`: 7 cars × 21 parts). Not saved/published by me.

Driving test (2-player playtest, real keys only: W ~2 s, Shift + A 1.5 s, D, release, S 6 s):
| Car | Top speed | Auto gears | Steer / drift | Reverse (S) |
|---|---|---|---|---|
| Bolt Mini (Stock) | 99 | 1→3 | yaw 114°, DRIFT shown, 32 sideways | −39, gear −1 |
| Vanta Coupe (Street) | 104–108 | 1→3 | DRIFT shown, 50 sideways | −30 |
| Kestrel GT (Sport) | 113 (first run hit a wall at 111) | 1→3 | DRIFT shown, 46 sideways | −42, gear −1 |
| Nyx Spectre (Super) | 125 | 1→3 | DRIFT shown, 76 sideways | −39, gear −1 |
| Aurex Zenith (Hyper) | 134 | 1→4 | DRIFT shown, 61 sideways | −39, gear −1 |

- Old keys, real taps while seated: E, Q, P, T, Y, U, C, X, V, F, gamepad Y, X, L1, DPadDown, L3 → nothing changed
  (gear, Auto mode, parking brake off, TCS/ABS/ESC on, engine on, gauges shown). DPadUp can't be simulated.
- Our keys while seated: M opens/closes the big map; R flips an upside-down car upright (up 0.99). F/J/E were used in
  the tests above.
- Interface: only Throttle/Brake/Steer (+ gamepad) left in Controls; no Ignition, Controls Module or MSteer.

**Tests** (3-player multiplayer playtest; steals by real F with the unlock solver, join by real J, ram by real W, buy
prompt by real E; the Buy press, List and dev panel button sent their remotes from the client):
| Test | Result |
|---|---|
| Street player car (Vanta) not delivered | Thief HUD "deliver in 1:53", owner "1:52 left"; at **120.1 s** "Time's up — the car went back to its owner", owner "Your Vanta Coupe was returned to your garage", record kept |
| Previous car returned on steal | P2's parked Pacer despawned at the steal, still in P2's data, "Your Pacer Hatch went back to your garage." |
| Super player car (Nyx) | Thief "deliver in 4:48", owner "4:47 left", chaser P3 (joined by J) "1:46 left". At 2:00 P3 dropped ("Time's up for chasers…", InChase cleared); owner + thief "CHASE · OWNER ONLY", 2:50 left. Owner's real ram counted (HP 100 → 90). At **300.0 s** back to the owner |
| Take back in the owner-only part | (chaser time shortened to 15 s, this playtest only) owner on foot, real F → "Owner recovered the car" |
| Spawn cars: Super (Nyx) + Stock (Bolt) | Super chase ended at 120.0 s "Chase over — Player2 keeps the car…"; both still Hot with their thieves at 2:26; delivered at 2:47 into each thief's garage |
| Protection reasons | Boards: "seller owned it less than 24 h" (before aging), "price under full value" (Vanta at $3,000), "protected in the last 7 days" (resale of the bought Kestrel) |
| Protected purchase end to end | After "Age my cars 25 h" the board turned "🛡️ Protected…" live; P2 real E → panel "🛡️ Protected for 3 days after purchase"; bought → "Your Kestrel GT is protected for 3 days", ProtectedUntil +3.00 d; garage row "🛡️ 2d 23h left"; driven in the city: 🛡️ shown, P3 at 6 studs has no Steal prompt; forced-on prompt + real F → "This car can't be stolen right now." |

Cleanup: 9 test cars removed; Player1/2/3 back to $13,950 / $11,000 / $1,000, their own cars, empty trade logs, the
25 h aging undone.
Driving test: its test cars removed, Player1/2 back to $13,950 / $11,000 with their own cars.
Not tested yet: tablet; phone layout of the new texts and of the driving buttons (Tap/Tilt switch hidden, Jump shown).

## 2026-12-12 — Phase 7: build tools run in edit mode (owner approved both)

- `tools/BuildMarketplace.luau` run in edit mode (owner's OK): `workspace.Marketplace` built on the empty ParkingLot at
  (−500, −1500): hall x −600..−400, z −1562..−1438, 24 spots, driveway to the z −1000 arterial, "CAR MARKET" signs.
- `tools/BuildDealerships.luau` run in edit mode (owner's OK): `workspace.Dealerships` rebuilt, 20 plots × 23 parts
  (was 15; +4 DisplayPad, +4 DisplaySpot). Checked first that the folder held only tool-made parts. No lamps removed. The
  "DealerSign in the driveway box" notes are the old road signs beside each bay (sign pole outside the 22-wide bay).
- Solo playtest: the server finds 24 market spots and 80 showroom spots; the "Marketplace missing" warning is gone.
  Screenshots: hall from the road, and a showroom's 4 display pads.
- The place edits are in the open Studio session; they go live with the final publish (approval point 4).

## 2026-12-12 — Phase 7 build steps 1–6: showroom trading (branch `phase7-draft`, not merged) — STOP at approval points 2+3

Built per PHASE7_PLAN.md (owner's answers: protection option B, stored cash goes with the car, no showroom board).

**What changed**
- Config: `Economy.SalesTax` 0.025, `ProtectionMinPricePercent` 1.0, new `ProtectionCooldownDays` 7, new `Market` table (all `[TUNE]`). Remotes `ListCar`, `UnlistCar`, `ListingOffer`, `BuyListedCar`.
- DataService:
  - `ForSale`/`SalePrice` are cleared on every load.
  - New `TransferRecord`: new uuid; no stolen hold; stored cash and `LastProtectedAt` go with the car; protection sets `ProtectedUntil` + `LastProtectedAt`.
  - Also new: a `TradeLog` (last 20 sales), `LogTrade` and `Save`.
- New `ListingService`:
  - Listing reuses instant sell's checks (`EconomyService.SellCheck`), plus at the garage, price ≥ 50% and a whole number, max 3 listings, and a free spot.
  - The display model is anchored with no scripts and all seats disabled, in `workspace.Listings`. It has a board (car · rarity, price, seller, "PROTECTED 3 DAYS", "+$X stored") and a Buy prompt.
  - The seller's own prompt says Unlist and opens the unlist panel.
  - Listings are removed when the seller leaves, plus a 1 Hz check.
  - A buy runs every check first, then one block with no yield: remove the listing (the lock) → take the buyer's cash (rolled back on fail) → `TransferRecord` → delete the seller's record → pay 97.5% → log both → save both.
- `VehicleService.BuildDisplay`; `DealershipService.GetPlotPart` + `ListInfo` hook (garage rows); guards: garage spawn and contracts refuse listed cars, `IsStealable` false for `Listed`.
- Client: garage rows have **List…** / **Unlist**; the List dialog has Showroom n/2 / Marketplace n/24, a price box, "you get $X after 2.5% tax", the protection line and the stored-cash line. New `ListingController`: the Buy confirm panel.
- Tools:
  - New `tools/BuildMarketplace.luau`, on the empty 600×560 ParkingLot at (−500, −1500): open hall with a roof on pillars, 24 numbered spots in 2 rows facing an aisle, a "CAR MARKET" sign, and a driveway plus road sign from the arterial at z −1000.
  - `tools/BuildDealerships.luau`: `DisplaySpot1..4` + pads in each showroom.
  - **Neither has been run in edit mode yet** (waiting for the owner's OK, CLAUDE.md). The tests ran the same code inside the playtest runtime.

**Tests** (3-player multiplayer playtest + solo; test cars and data restored afterwards)
- Listing refusals (§10 test 2), all with a toast and no data change: beginner car; just stolen (hold 9:57); out in the city; seated; in a chase; on a contract; stolen from you; already listed; under 50% ($2,999 on a $6,000 car); a decimal price; a 4th listing; a 3rd showroom listing ("Your showroom is full (2/2)"); Marketplace full (`Spots` set to 1: "Marketplace full (1/1)"); from far away; a bad `where`, a fake uuid and another player's uuid (silently ignored).
- A listed car (§10 test 3): no seat enabled, no scripts, everything anchored; the only prompt is BuyPrompt (no Drive, no Steal); a forced `SubmitUnlock` is ignored; garage spawn, `TakeContract` and instant sell all refuse it.
- Buy refusals (§10 test 8): own listing; wrong price; stale id; from far away (forced); not enough cash; garage full (the offer also warned); seller left; record removed 0.1 s before the buy ("That car isn't for sale any more").
- **Two buyers at once** (§10 test 7): Player2 and Player3 fired at the same scheduled server time; the requests arrived 18 ms apart. Exactly one got the car; the other got "Already sold" and paid nothing.
- **§4 self-check** (asserts, passed):
  - buyer −$22,000;
  - seller +$21,450 ($550 tax);
  - seller −1 car, buyer +1 car, total cars unchanged;
  - old uuid gone and the listing + model gone;
  - the new record has `ForSale` false, no `StolenDeliveredAt` and stored cash $810 carried over;
  - both TradeLogs written, NetWorth updated.
- Spam (§10 test 9): `BuyListedCar` ×20 → one sale and 19 × "Wait a moment"; `ListCar`/`UnlistCar` ×20 → rate-limited.
- **Protection rule** (option B):
  - 100% price from an owner of 2 days → protected (badge shown, `ProtectedUntil` = now + 3 d, `LastProtectedAt` set, `IsStealable` false in the city).
  - $3,000 for a $6,000 car (50%) → not protected, no badge.
  - The same Kestrel sold again at 100% within 7 days (ownership backdated past 24 h) → not protected: no badge, `ProtectedUntil` 0, and `LastProtectedAt` travelled with the car.
  - Control: with `LastProtectedAt` 8 days old → protected again.
- The seller leaves (§10 test 5): their listings vanish at once, and their record loaded back with `ForSale` false.
- Real input (solo): real clicks on List… and List, a real E on the listed car (own car → the Unlist panel), a real click on Unlist. Then the same on a phone simulator (iPhone 14 landscape).

**Bugs found and fixed while testing**
- A `"\n"` in the List dialog was written as a real line break, so `GarageController` failed to load and the whole client controller loader stopped. Fixed, and checked in a fresh playtest: no errors. The multiplayer remote tests ran before the fix; they used remotes, not the menus.
- The seller's own prompt still said "Buy $X" because the attributes could arrive after the prompt. `BuildDisplay` now returns an unparented model and is parented last.

**Not done / notes**
- The Buy confirm screenshot is the real panel fed with the real offer data, with `yours` set to false (a solo test has no second player). The real buy path was tested with 3 players through remotes.
- Not tested yet: tablet; §10 test 12 regression; a real-E buy by a second player.
- On a phone the board above a car is small from ~25 studs, and the Buy panel's detail lines are small but readable.

## 2026-12-12 — Phase 6 — APPROVED and merged (with known issue)

- The owner approved Phase 6. `phase6-draft` was merged into `main` as a merge commit (ce3e77c, no squash) and `main` was pushed. The branch stays on GitHub.
- Shipped: instant sell + stolen sell hold, NetWorth/Cash player-list columns, car earnings, Contracts (Normal + Hot, own car, wreck = top rammer takes the car), garage spawn never blocked, cash counter, hit-log diagnostics.
- Known issue carried over (see the note at the top): ram hits on moving cars don't register reliably (chases + Hot contracts).
- Checks after the merge: `rojo build` of `main` passes; a solo playtest loads with no errors (only the old `rbxassetid://203785492` asset-type warning).
- **Published:** File → Publish to Roblox (Alt+P) in the edit Studio. The Roblox games API shows the experience updated at 2026-12-11 21:43:19 UTC (UTC; 2026-12-12 local), right after the publish. The live game now has Phase 6.

## 2026-12-12 — Phase 6: Hot contract feedback, round 2 (branch `phase6-draft`, not merged) — built and playtested

PHASE6_PLAN.md has a new "Hot contract feedback (second round)" section, and §6, §C, §7 and §8 are updated.

**Fast rams didn't count: found and fixed**
- Contracts and chases already ran the same hit code (`ChaseService` Heartbeat over chases and `Targets`), so this was a bug in the shared check. The earlier chase test (20/22) only had rams at 23–35 studs/s; fast rams had never been tested.
- **Measured on the server with real W rams (AurexZenith into a parked BoltMini):**
  - At 117 studs/s the hulls got to 0.46 studs, and the ram counted.
  - At 136 studs/s the closest the server ever saw was **3.14 studs**. The rammer's client bounces it off just before contact and the server's smoothed copy stops short. That's outside `HitReach` 3, so the ram didn't count.
  - A 141 studs/s near-miss (5.9 studs to the side, no contact) also showed the risk of simply widening the reach: the closing speed is measured between car centres, so it drops as a car passes alongside.
- **Fix (`ChaseService` + `Config.Chase`; chases get it too):**
  - The reach grows with the closing speed: `clamp(peak × HitReachTime 0.04, HitReach 3, HitReachMax 8)`.
  - A bounce now also needs the **hitter's own speed** to drop (≥ `HitBounceDrop` and ≥ half the closing-speed drop). A pass-by doesn't change it.
  - The car being hit may move up to both cars' top speeds together before its samples are ignored (a knocked slow car goes faster than its own top speed). The hitter still uses its own cap.

**Wrecked Hot contract: the top rammer takes the car**
- At HP 0, the record moves at once to the top rammer (ties: last hit):
  - `AddRecord` gives it a new uuid, carries `StoredCash` over, and `StolenDeliveredAt` starts the 10-minute sell hold.
  - The model is removed (`Despawn`, before any data moves), and the driver is left on foot.
  - The messages are "<Name> wrecked your car and took it" and "You took <car>!".
  - No cash is paid (`WreckShare` removed).
- If the rammer's garage is full, nothing moves: the contract still fails and both players are told.
- Hot contracts refuse beginner cars: the Hot car cards leave them out, and the server refuses them ("Hot contracts need a car that isn't your beginner car."). Normal contracts are unchanged.
- The Hot offer on the board reads "Everyone can ram you. Wrecked = the top rammer takes your car".

**Tests (2-player playtest, real W rams from Player2 on the highway; car positions set on each owner's client in playtest evals)**

| Test | Result |
|---|---|
| 20 real high-speed rams into a Hot BoltMini (Stock), parked side-on, from behind, head-on and at 45° both ways. Rammers: AurexZenith (Hyper) ×10 at 97–148 studs/s, VantaCoupe (Street) ×5 at 89–124, RookWagon (Stock) ×5 at 72–108 | **20 / 20 counted.** Server gap at the hit 0.11–5.26. Two rams never came within the old 3-stud reach (closest 3.09 and 4.21) and count only with the new one |
| Gentle pushes at 14.4 and 13.9 studs/s | 0 hits |
| Fast close passes at 107.5 studs/s, 4.55 and 4.16 studs apart (the second inside the new 4.3-stud reach) | 0 hits |
| A light ram at 24 studs/s | 1 hit (above `HitMinRelSpeed` 20, as designed) |
| Hot car cards (real click on the Hot offer) | Kestrel GT and Bolt Mini listed, Pacer (beginner) left out |
| Forced `TakeContract` with the Pacer on the Hot offer | Refused with the message, no contract |
| Wreck (HP set to 10, $777 stored on the car, real ram by the RookWagon) | Player1's record gone, model removed, Player1 on foot; Player2 got a BoltMini (new uuid, not beginner) with $782 stored ($777 plus a 30 s tick). Its sell row showed "Just stolen, wait 9:53"; a forced `InstantSell` from Player2's garage was refused ("Just stolen, wait 9:43") with the record kept. No cash moved. Both messages arrived |
| Wreck with the rammer's garage full (5/5; Hot Kestrel GT) | No transfer: Player1 keeps the Kestrel and stays seated, the contract fails, the marker is removed; "…your garage is full: nobody gets it" / "Player2 wrecked your Kestrel GT. Contract failed." |

**Found, not fixed:** after the server swaps a seated player's active car (`SpawnOwnedCar` while they sit in another car), the new car's A-Chassis didn't drive until the player was seated again. That happened only in my test setup. Players spawn cars on foot at the garage terminal, but it's worth knowing.

**Not tested / limits:**
- **Every ram was against a parked contract car.** Real W input only reaches the focused window, so two players can't drive with real keys at the same time. Rams on a moving car weren't tested; the new reach and bounce rules don't depend on the target moving.
- No screenshot of the new board text (checked by reading the button text).

**Cleanup:** all test cars removed; Player1 back to Pacer Hatch and $13,950, Player2 to Rook Wagon and $11,000 (car earnings during the tests changed both); contract logs and last routes cleared.

## 2026-12-12 — Phase 6: owner's playtest feedback (branch `phase6-draft`, not merged) — built and playtested

The owner's five feedback points are done; PHASE6_PLAN.md has a new "Playtest feedback decisions" section, and §5, §6, §C, §7 and §8 are updated. All money stays a placeholder.

**Built:**
- **Contracts use your own car (no job car):**
  - After tapping an offer, the board shows car cards (best first: name, rarity colour, an empty picture slot for later thumbnails). Only cars that can be spawned are listed (not out stolen / in a chase); beginner cars count.
  - `TakeContract(index, uuid)`: the car spawns at your garage through the new `DealershipService.SpawnOwnedCar` (the same path as the garage menu) and seats you. The contract starts once you're in the car; the minimum leg time uses that car's top speed.
  - The car carries `ContractId`: `StealService.IsStealable` refuses it (Normal and Hot), `CanStore` refuses it, Sell shows "On a contract", and the garage menu answers "Finish your contract first" instead of swapping it away.
  - The car is never removed when a contract ends; it stays your active car (and is not auto-stored if it ended parked in the garage).
  - HUD: "HOT Contract $X · Kestrel GT (Sport) · HP n/150 · checkpoint n/N · d studs".
- **Hot contracts:** 5× pay; 150 HP. `ChaseService.Targets` (new): other cars to run the chase Heartbeat hit check against, sharing the same samples, closing-speed, bounce, cooldown and plausibility code; each hit is 10 HP. At HP 0 the contract fails and the top rammer (ties: last hit) gets 50% of the pay, capped by and logged on their own Hot cap. One server billboard shows "HOT CONTRACT $X" with a chase-style HP bar under it, lifted by its own height so it stays above the car-earnings bar. The mini-map dot is unchanged; checkpoints still go only to the driver. Hot cap proposal: **$4,500/h** (placeholder).
- **Get-out countdown:** out of the car, "Get back in: 0:59" (or "Get in your car" before the start) shows above the HUD; getting back in hides it; at 60 s the contract fails and the car stays. The step loop is now wrapped in `pcall`, so one bad contract can't stop every contract's checks. I couldn't reproduce why the old version didn't fail for the owner; the old code removed a job car, and the new code path is tested with a real exit below.
- **Garage spawn never blocked by another player:** other players' empty cars in your bay are moved (`VehicleService.MoveCar`, new) to the nearest free spot; a driven car, a car being broken into, or a player in the bay → your car spawns at the nearest free spot beside the bay. `BayBlocked` is gone.
- **Cash counter (`CashController`, new):** PC top left (the mini map is bottom left); phone and tablet under the mini map (the drift hint uses the spot to its right, so the touch Drift button moved down 32 px). A green "+$X" / red "−$X" pop floats out beside it on every change. Menus draw over it.

**Tests (2-player playtests, Studio):**
| Test | Result |
|---|---|
| Player2's empty car in Player1's bay, Player1 takes a car out | PASS: Player2's car moved 24 studs out, Player1's car in the bay, seated |
| Player2 driving in Player1's bay | PASS: Player1's car at the nearest free spot (24 studs), seated |
| Player2 standing in the bay / bay clear | PASS: beside the bay / in the bay |
| Board with real G | PASS: Hot pays 5× ($1,500 Short, $2,250 Medium, $3,000 Long) |
| Real click on an offer → car cards; real click on a card | PASS: Pacer (beginner), Kestrel GT, Vanta Coupe listed; Kestrel spawned, seated, contract started |
| Contract car stealable? | PASS: `IsStealable` false; `CanStore` false; Sell "On a contract"; garage spawn refused |
| Real exit (Space) | PASS: "Get back in: 0:56" shown, HUD names the car |
| Real E back in | PASS: countdown hidden |
| Real exit again, wait | PASS: failed at 60.25 s; the Kestrel stayed, still the active car, `ContractId` cleared |
| Normal contract driven through at 120 studs/s (car moved on the owning client) | PASS: +$300, the car stayed |
| Hot: Player2 sees marker, HP bar (150) and map dot; no checkpoint beacon | PASS |
| Hot: Player2 rams with real W | PASS: hit at peak 31.5 → HP 140; a soft push (peak 14.7) didn't count |
| Hot: wreck (HP set to 10 in an eval, then a real ram) | PASS: Player1's contract failed, Player2 +$1,125 (50% of $2,250) logged on Player2's Hot cap, car stayed, marker removed |
| Phone (iPhone 7) and tablet (iPad 6th gen) layout, driving | PASS: no overlap between the cash counter, mini map, drift hint and Drift button |
| Car cards order | PASS after a fix: best car first |

**Fixed during testing:** the cash counter didn't move when the device switched to touch (now follows the same signals as the mini map); on touch it collided with the drift hint (moved under the map); car cards were in name order (`SortOrder = LayoutOrder`); the Hot marker and HP bar overlapped the car-earnings bar (merged into one lifted billboard).

**Screenshots:** `G:\roblox games\car-game-backups\phase6-feedback-screens\` (PC cash counter, PC car picker, PC countdown, phone car picker, Player2's view of the Hot marker before the billboard merge).

**Not tested / limits:**
- A full real-driven contract route; completion was tested by moving the car on its owning client at a legal speed.
- 15 real rams to wreck from 150 HP (HP was lowered in an eval; damage per hit is checked).
- A phone screenshot of the moved cash counter: window focus failed, so it was checked by on-screen positions instead.
- The free-spot search is a fixed 7 × 7 grid around the bay (code comment); if all spots are full it spawns in the bay anyway.
- The owner's point 5 message was cut off after "with a short…"; the "+$X / −$X" pop is an assumption.

**Cleanup:** test cars removed, Player1 back to Pacer Hatch and $13,950, Player2 to $11,000, contract logs and last routes cleared.

## 2026-12-11 — Phase 6 steps 5–6: car earnings + Contracts (branch `phase6-draft`, not merged) — built and playtested

Approval point 2 passed. The owner approved the car earnings numbers, renamed courier jobs to **Contracts** (Normal + Hot), marked every money amount as a placeholder until Phase 12, and asked for the phone spawn-alert fix. PHASE6_PLAN.md has been updated with all of this (top note, approval point 2 decisions, §B, §C, §5, §6, §7 tests 9–11, §8, build order).

**Built:**
- **`EarningsService` (new):**
  - Each player has their own 30 s clock (from when their data loads). Every car adds `PerTick` to `record.StoredCash`, up to the 2 h cap.
  - Cars stolen from you (Hot) don't earn.
  - Collection drive measured on the server at 5 Hz. It counts only while:
    - the owner drives;
    - the car isn't protected;
    - step speed ≤ top speed × 1.3;
    - the car is upright;
    - there's ground within 10 studs below.
  - At the distance, the cash is paid with `AddCash` and the car is emptied, with no yield between them.
  - Getting out, swapping cars or being stolen resets the run.
  - A gold "$X" bar plus a progress bar above the car, seen by everyone.
- **`ContractService` (new) + `ContractController` (new):**
  - A "Contracts" prompt (key **G**; C is the A-Chassis clutch) on each garage terminal opens the board: Normal Short / Medium / Long plus one Hot.
  - Routes are up to 3 car-spawn points in order, always moving forward. The length band is set by the driven length, and the destination is never the same as last time.
  - Server checks:
    - checkpoint order;
    - a minimum leg time plus the distance really travelled on each leg (either check failing fails the contract);
    - rolling hourly caps per type, saved in `data.ContractLog`;
    - rate limit;
    - you're at your garage;
    - one contract at a time;
    - the bay is free.
  - The Hot job car is `State = "Hot"`, so it's stealable through the normal unlock bar.
    - A "HOT CONTRACT $X" marker above it, and a yellow dot on every mini map.
    - Whoever holds it at the last checkpoint is paid.
  - HUD line, a checkpoint column, and a green square on the mini map.
  - The job car is removed when it's abandoned (60 s), its holder leaves, or the contract ends.
- **Config:**
  - `CarEarnings` and `Contracts`, every value `[TUNE]`.
  - Header note: every money amount is a placeholder until Phase 12.
  - **Proposed `HotHourlyCap` = $1,800** (one long or two short Hot contracts), for the owner to confirm.
- **Garage rows** show "$X stored · drive N studs". The sell confirm warns that stored cash is lost.
- **Phone fix:** `SpawnAlertController` hides the alert banners while the garage menu or contract board is open.
- **Small changes:**
  - `DealershipService.GetGarageSpawn` / `BayBlocked` (the bay check moved out of `onSpawnOwnedCar`, unchanged).
  - `CarStats.TopSpeedStuds`.
  - Stealing a contract car doesn't need garage room.
  - The steal HUD ignores contract cars.

**Fixes found in playtest (included):**
1. **Teleport gap in contracts.** The minimum leg time ran from the start of the leg, so waiting it out and then teleporting to the checkpoint passed.
   - Now the server also adds up the distance the job car really travels at 5 Hz; steps faster than top speed × 1.3 count 0.
   - A leg with less than 80% of its straight length really travelled fails the contract (`LegDistanceShare`).
2. **Routes backtracked**, and a "Short" could be longer than a "Medium".
   - Checkpoints now always move forward toward the destination.
   - The band is chosen by **driven** length.
   - Short now starts at 700 studs (plot 5 had no Short at all).
   - Checked: all 20 plots get at least one Short / Medium / Long; plots 6 and 13 have only one Short destination.
3. **The phone mini map drew over the garage menu.** The garage menu and contract board now have display order 7, above the mini map (5) and spawn alerts (6).

**Tests** (2-player Studio playtests, Studio MCP; real key presses, clicks and driving where marked):

| Test | Result |
|---|---|
| Earning tick | Beginner car +$3 every 30 s (3 → 6) |
| Cap | Beginner set to $717, then stayed at **$720** over the next tick |
| Only online | Player1 left with $54; after a few minutes offline and a rejoin: $57 (at most one tick, not 4–6) |
| Stolen car earns nothing | While Hot the Aurex stayed at $1,300; Player1's Pacer ticked +3 |
| Collection, beginner (**real driving**, W held on the expressway deck) | 3,000 studs at 107 studs/s ≈ 30 s; cash +$720 exactly, car emptied, toast "Collected $720 from your Pacer Hatch!" |
| Collection speed, Hyper (**real driving**) | Reaches 206 studs/s (its top speed); every legal sample counted |
| Collect times on open road (measured speeds) | Beginner ~30 s, Stock ~40 s, Street ~50 s, Sport ~65 s, Super ~80 s, Hyper ~100 s. City driving with turns is slower (likely 1.5–2×). |
| Teleport 500 studs mid-run | +0 |
| 2× top speed for 1,236 studs | +7 (one boundary sample) |
| Flying 40 studs up for 300 studs | +0 |
| Upside down for 200 studs | +0 |
| Legal control move, 300 studs | +300 |
| Get out | Run and bar removed; re-entering starts at 0 |
| Bar seen by others | Player2's client sees the "$500" bar (BillboardGui, 400 studs) on Player1's car |
| Stolen car's cash goes to thief | Real F steal (correctly timed presses through the real remote), then the chase-win handover (`GiveCar`): Player2's record has the **$1,300**, Player1's record is gone, Player2 gets a run with a "$1,300" bar |
| Garage row | "Pacer Hatch (Stock) / $27 stored · drive 3,000 studs" |
| Contract board (**real G press**) | 3 Normal + 1 Hot, caps shown; takes with a real click |
| Normal contract payout | 3 checkpoints at a legal 120 studs/s (server-moved): +$600, logged, job car removed, HUD "Contract $600 · checkpoint 3/3 · 2,040 studs" |
| Checkpoint order | Reaching checkpoint 2 first: still on 1; then 1 → 2 → 3 |
| Teleport after waiting 10 s | Contract failed ("impossibly fast"), job car removed, HUD cleared |
| Spam `TakeContract` ×20 | 1 contract, 1 job car |
| No repeated destination | `LastContractRoute` saved; the next board offered other destinations |
| Hot contract | Marker "HOT CONTRACT $1,350" and 1 yellow mini-map dot seen by Player2; job car State Hot, stealable |
| Hot theft (**real F**, correctly timed presses) | Holder → Player2, HUD moved to them, no chase. Player2 drove the rest: **Player2 +$1,350**, Player1 +$0, toast "Player2 delivered your Hot contract and took the pay." |
| Normal job car can't be stolen | Stealable = false; a forced-on Steal prompt + real F started nothing |
| Cap reached | Board "Hourly cap left: $0", take refused ("You've hit the hourly contract cap") |
| Caps saved | After a server restart: Player1 Normal cap still $0, Player2 Hot cap still $450 |
| Abandoned job car | Removed about 60 s after the driver got out, "Contract failed: the job car was left behind." |
| Phone (iPhone 13 landscape) | Spawn-alert banners hidden while the garage menu is open, shown again after closing; two-line garage row fits (46 px); contract board fits all 4 offers |

**Screenshots:** `G:\roblox games\car-game-backups\phase6-step5-6-screens\`
- `phone-garage-earnings-row.jpg`
- `phone-contract-board.jpg`

**Not tested / known limits:**
- **Contract routes were driven by server moves at legal speed (120 studs/s), not by steering through the city.** The checks are the same server code, but how long a real city route takes isn't measured.
- **Collection times for Stock–Hyper are worked out from measured top speeds on the open highway.** City driving is slower.
- The display-order change was checked live by setting it on the client; the code is synced but hasn't run in a fresh playtest yet.
- A holder leaving mid-contract wasn't run (the code path is the same `fail` as abandonment).
- Hovering under 10 studs still counts toward a collection.
- Selling a car loses its stored cash (the confirm warns).

**Cleanup:**
- Removed the test cars (Player2's Aurex).
- Cash reset to $13,950 / $11,000.
- Stored cash, contract logs and last routes cleared.
- 0 owned or job cars in the world.
- Playtest ended, so the data is saved.

**Connection note:** the Studio MCP connection dropped at the start of this session. With the owner's permission I reconnected through a local bridge, and then the session's own Studio tools came back.

**Next:** the owner approves the Hot cap ($1,800/h) and reviews. Then the final playtest → merge and publish (approval point 4). Not merged.

## 2026-12-11 — Phase 6 steps 1–3: instant sell, net worth, garage Sell button (branch `phase6-draft`, not merged) — STOP at approval point 2

**Built** (PHASE6_PLAN.md build steps 1–3, following the owner's decisions):
- **`EconomyService` (new):**
  - `SellPrice`: `floor(BaseValue × InstantSellPercent)`.
  - `GetNetWorth`: cash + `BaseValue` of every owned car except beginner cars.
  - `InstantSell` handler.
  - 1 Hz NetWorth refresh, plus an immediate refresh after a sale.
- **Server checks on a sale:**
  - Rate limit (`SellCooldown` 1 s).
  - The uuid is a string and is in this player's data.
  - The player is within `Garage.RequestRange` of their own garage.
  - The car isn't a beginner car and isn't stolen from you (Hot).
  - Stored, or your active car parked on your own plot (`InDealership`) with nobody in it and not protected (`InChase` / Hot / BeingStolen).
  - Not `ForSale`.
  - Stolen hold (`StolenSellHold` 600 s).
  - Removing the record and paying happen with no yield between them.
- **Stolen hold:** new `record.StolenDeliveredAt`.
  - Set by `DataService.AddRecord` (a delivered stolen player car, including `GiveCar` at a chase's end) and by the new `DataService.MarkStolen` (both HotSpawnCar delivery paths).
  - Not set for bid wins or dev-panel cars.
- **Leaderboard:** `leaderstats.NetWorth` is created before `Cash`, so the list shows NetWorth then Cash, ranked by NetWorth.
- **`DealershipService`:**
  - `OpenGarage(player)` and `StolenUuids` are public.
  - The garage rows gain `sellPrice` / `canSell` / `why` / `holdLeft` through the `SellInfo` hook, set by EconomyService the same way as the `DeliverStolen` hook.
- **`GarageController`:**
  - Each row has the car button plus a Sell button: "Sell $X", the reason greyed out, or "Sell in m:ss" counting down during the hold.
  - The confirm step is "Sell <car> for $X? — Yes, sell / No".
  - Compact layout on short screens (under 500 px): before this, only 1.5 rows fit on a 360 px phone.
- **Config:** `Economy.SellCooldown = 1`, `Economy.StolenSellHold = 600`.
- **Remotes:** `InstantSell` (C→S uuid).
- `rojo build` passes.

**Tests** (2-player multiplayer playtest; garage opened by real E, sales by a real click or tap; setup by playtest evals):

| Test | Result |
|---|---|
| Sell a stored Vanta (real E, click Sell, click Yes) | cash 13,950 → 16,950 (+3,000); record gone; NetWorth 47,950 → 44,950 |
| Beginner car (forced call) | "Can't sell: Beginner car." |
| Stolen hold (forced call) | "Can't sell: Just stolen, wait 9:08." |
| Fake uuid, a number, Player2's uuid | ignored, no change |
| From 184 studs away | "Go to your garage to sell a car." |
| Spam: 20 calls in one burst, then 5 more, 1.1 s apart | 1 sale ("Sold Kestrel GT for $11,000") + 19 "Wait a moment…"; the 5 later calls paid nothing; cash +11,000 exactly |
| Active car, seated in it on the plot | "Can't sell: Get out first." |
| Active car empty, out in the city | "Can't sell: Out in the city." |
| Active car empty, parked on own plot (real click) | sold; model removed; active slot cleared; cash +3,000 |
| Player car stolen by real F (P2), during the chase | Kestrel: "Can't sell: Stolen."; a stored Bolt Mini still sold ($400) (decision 6) |
| Net worth during the chase | still counted the Kestrel for P1 (59,750 = 58,950 + 800 for the new Bolt Mini) |
| Chase timeout | Kestrel back in P1's data; NetWorth correct (59,350) |
| Steal again + `GiveCar` to P2 (the chase-win path) | NetWorth moved by exactly 22,000: P1 59,350 → 37,350, P2 17,000 → 39,000; hold set |
| P2 sells it parked on their own plot | refused "Just stolen, wait 9:47"; with the hold set to 5 s left, the button showed "Sell in 0:04", then "Sell $11,000"; real click + Yes sold it (cash 11,000 → 22,000, model removed, NetWorth 39,000 → 28,000) |
| Rejoin (new playtest) | every sold car still gone; cash 31,350 as expected |
| Phone (Galaxy A06, 800×360) | real tap on the Garage prompt opened the menu; 4 rows fit (compact layout); Sell → confirm fits; real tap on No sold nothing |
| Tablet (iPad 10th gen) | rows and confirm fit; real taps on Sell and Yes sold a Vanta (+3,000) and the list refreshed |

**Screenshots:** `G:\roblox games\car-game-backups\phase6-step1-3-screens\`: phone rows and confirm; tablet rows, confirm and after the sale.

**Cleanup:** all test cars removed (P1: Vanta and Kestrel, P2: Vanta). Cash reset to 13,950 / 11,000. 0 owned models in the world. Saved by ending the playtest.

**Not tested:** the HotSpawnCar delivery path with `MarkStolen` (one added line; the hold logic itself was tested through `AddRecord` and a direct `MarkStolen`). An offline `CarStolen` message updating NetWorth (the 1 Hz loop covers it).

**Known limit (from before Phase 6):** on the phone, spawn-alert banners draw over the garage panel's title area.

### Proposed numbers for the owner (approval point 2, not built)
Car earnings: 120 ticks an hour (one every 30 s, only while the owner is in the game). Drive times assume about 50–60 studs/s of city driving; they must be checked in a playtest.

| Rarity | $ per 30 s | $ per hour | Cap (2 h) | Collect distance | ≈ drive |
|---|---|---|---|---|---|
| Beginner | 3 | 360 | 720 | 3,000 studs | 1 min |
| Stock | 5 | 600 | 1,200 | 4,000 | 1.2 min |
| Street | 12 | 1,440 | 2,880 | 6,000 | 1.8 min |
| Sport | 30 | 3,600 | 7,200 | 9,000 | 2.5 min |
| Super | 70 | 8,400 | 16,800 | 13,000 | 3.5 min |
| Hyper | 160 | 19,200 | 38,400 | 18,000 | 5 min |

**Courier jobs:**
- Pay $300 (short route), $450 (medium), $600 (long).
- Cap **$2,400 per player per rolling hour**.
- Minimum leg time = leg length ÷ (job car top speed × 1.3).

**New player** (beginner car + courier, steal and chase income not counted): $360 + $2,400 = **$2,760/h**. The $5,000 still needed after the $1,000 start takes **about 1.8 h**.

**Example garages** (car earnings per hour; courier adds up to $2,400):

| Garage | Cars | + courier |
|---|---|---|
| Beginner only | $360 | $2,760 |
| Beginner + 2 Stock | $1,560 | $3,960 |
| Beginner + Street + 2 Stock | $3,000 | $5,400 |
| Beginner + Street + Sport | $5,400 | $7,800 |
| Full 5: Beginner, Street, Sport, Super, Hyper | $33,000 | $35,400 |

- **Rarer cars earn more per car**, but less as a share of their value: Stock earns 50% of its value an hour, Hyper about 11%. Filling the garage with cheap stolen Stock cars doesn't beat owning one Street + one Sport.
- The Hyper's $38,400 cap makes its collection drive the biggest target in the server.

**Still open for the owner:** C1, can job cars be stolen?

**Next:** the owner approves or changes the numbers and answers C1. Then build §B (car earnings) and §C (courier jobs). No merge until approved.

## 2026-12-11 — Phase 5 — APPROVED and merged

- The owner playtested all of Phase 5 and approved it, with one change: shorter chases (120 s; phase 2 has its own 60 s timer). That change was built and tested; see the entry below.
- `phase5-draft` was merged into `main` as a merge commit (e3a250a, no squash), and `main` is pushed. `main`'s files are identical to `phase5-draft` (53968c4).
- `rojo build` passes (423 KB .rbxlx). `rojo serve` is still connected.
- Quick solo playtest on `main`: data loaded, MapData built, and every GUI was created (ChaseHUD, MiniMap, DriftHUD, …). No script errors. The log only has Studio "Failed to load sound … SslConnectFail" network errors for sound assets, which aren't from our code.
- `phase5-draft` stays on GitHub; it won't be deleted without the owner's OK.
- **Published:** File → Publish to Roblox (Alt+P) in the edit Studio after the merge. Studio confirmed: "car game" was published to Roblox / "Published. Eligible players can play now." The live game now has Phase 5 and the F15-rebuilt cars.

## 2026-12-11 — Phase 5 approval change: shorter chases (branch `phase5-draft`)

The owner playtested all of Phase 5 and approved it, with one change: chases were too long.

- **`Chase.MaxDuration` 480 → 120 s.** Counted from the owner's pick, or from the start for spawn-car chases.
- **New `Chase.Phase2Duration` = 60 s.** At the HP-0 handover, phase 2 gets its own timer, starting with the new holder's 60 s store lock.
  - The phase-2 timeout waits 0.5 s more, so DealershipService (checked 5 times a second) can take a delivery right at the end.
  - It never fires while a delivery is in progress (`Storing`).
  - Either timeout uses the same rule: the car goes back to the owner, and a stolen spawn car is removed.
- **HUD:** the server sends the current phase's time left (`chase.endsAt`). The phase-2 title is "PHASE 2 · OWNER'S LAST CHANCE", or "PHASE 2 · LAST CHANCE" with no owner (spawn-car chases, or the owner has left).
- PHASE5_PLAN.md (decisions, timeout, config) and the design doc's §8 and §15 are updated.

**Tests** (3-player playtest; steals by real F and joins by real J; the HP-0 hit by a real ram with W held, peak 45–50 studs/s):

| Test | Result |
|---|---|
| Phase-1 timeout, real time | HUD 1:57 left after the pick; ended "Timed out" after 120.1 s; Kestrel back in the owner's data; owner told "returned to your garage" |
| HP 0 "at about 1:30" (HP set to 10 and the timer to 0:33 left by eval, then one real ram) | Phase 2: P3 seated as holder; timer and store lock both 53.68 s left; HUD "PHASE 2 · OWNER'S LAST CHANCE … 0:53 left" |
| ... holder delivers at the end (waiting in their garage zone) | Stored 60.15 s after the handover ("Wait 2s…" → "Delivered!"); ended "chaser takes"; P3 has the Kestrel and the owner doesn't |
| Phase-2 timeout | HUD 0:56 left; ended "Timed out" 60.5 s after the handover; Kestrel back in the owner's data; owner told |

**Cleanup:** 10 test cars removed, 0 owned models in the world. The $50 / $5 hit payouts were reverted. Cash is 13950 / 11000 / 1000.

**Test note:** a chaser car pivoted while seated, or aimed across the curb next to the test spot, spun its wheels without moving. Spawning a fresh car behind the target fixed it. This was a test-setup problem, not a game bug.

## 2026-12-11 — Phase 5: owner-leave final rule (chase goes on), phone drift hint/button moved (branch `phase5-draft`, not merged)

**Owner's final decision (replaces options (a) and (b)):** if the owner leaves mid-chase, the chase keeps going without them.
- `Chase.OwnerLeaveMinTime` and the "Owner left — car returned" ending are removed.
- Participants get "<Owner> left — the chase goes on".
- The owner's part is dropped, so there's no 10% share, and phase 2 runs with the chasers only.
- `ownerOf()` returns nil once the owner has left, even if they rejoin. A rejoined owner gets no invite and can't join.
- Endings use the Phase 4 paths, which work with the owner offline:
  - Delivery, or a chaser's phase-2 win: the record moves via `MessageAsync`.
  - Timeout, holder leaves or abandon: the model is removed, and the owner's data never changed.
- PHASE5_PLAN.md decision 13, §4 and the test list are updated.

**Tests** (multiplayer playtests; leaving and rejoining are real client leaves and playtest restarts):

| Test | Result |
|---|---|
| Owner leaves mid-chase (3 players) | Thief and chaser both got "Player1 left — the chase goes on"; the chase stayed in phase 1 with Player3 still a chaser |
| ... then the thief delivers (lock time skipped by eval; car moved into the thief's garage) | Ended "thief keeps"; Player2's data has the Kestrel GT |
| ... owner rejoins | Player1's data no longer has Kestrel `ddd75338` |
| Owner leaves → timeout (`MaxDuration` set to 25 s in the playtest) | Thief got the notice and then "Timed out"; model removed |
| ... owner rejoins | Player1's data has Kestrel `be9a8f7a` back, with the same uuid |

**Phone drift hint:**
- On touch screens the "hold DRIFT" hint is now right of the mini map (150 px wide).
- Re-measuring with no keyboard turned up a second overlap: the DRIFT button was under the mini map (top left on touch, since steps 3–5). It's moved below the map.
- DriftController now uses the map's touch rule, `TouchEnabled and not KeyboardEnabled`. With a keyboard, the PC layout is used and no DRIFT button is shown.
- Measured on the phone (749×388): the hint, chase HUD, mini map and DRIFT button don't overlap. The hint ends 9 px before the HUD. The DRIFT button ends 8 px above the steering arrows.
- Tablet: the same, with no overlaps.
- A real tap on the tablet's DRIFT button holds it, and releasing it lets go.
- Screenshots 12 and 13 are in `G:\roblox games\car-game-backups\phase5-step3-5-screens\`.

**Version history:** not checked. There's no tool for it, and the owner was using the PC, so taking over the screen to open Studio's File → Version History was skipped.

**Cleanup:**
- Test cars swept for all three players; 0 owned models left in the world.
- Cash is 13950 / 11000 / 1000, unchanged.
- No cash was paid out in these tests.

## 2026-12-11 — Phase 5 steps 3–5: chase UI, cutscene, zone ring, mini map; mouse-click fix; owner-leave rule (b) (branch `phase5-draft`, not merged) — STOP at approval point 3

**Approval point 2 passed.** Owner's follow-ups, all done:
1. **Mouse-click bug:**
   - `tools/BuildCars.luau` sets the Tune's `ToggleMouseDrive` to `Enum.KeyCode.F15`. It was `Unknown`, which every mouse click matches.
   - The 7 templates were rebuilt in edit mode (approved).
   - Backups before the rebuild:
     - **Save to Roblox:** a version-history restore point, not Publish, because Studio held the unmerged Phase 5 code. This save wasn't confirmed on screen.
     - **Local export:** `G:\roblox games\car-game-backups\CarModels-before-F15-2026-12-11.rbxm`.
2. **Owner leaves mid-chase:** option (b).
   - The holder gets the car only if the chase has run `Chase.OwnerLeaveMinTime` (60 s, counted from the pick).
   - If the owner leaves earlier, or during the cutscene, the car goes back to their garage and everyone in the chase sees "Owner left — car returned".
3. **Build steps 3–5.**

**Built**
- **`ChaseController`** (new):
  - **Invite:** a banner on the right with a Join button (J on PC, and a 44 px button for touch) and a join countdown.
  - **HUD (participants):** top right, 54 px tall. It shows the phase ("CHASE" / "OWNER'S LAST CHANCE"), who has the car, time left and an HP bar. On touch screens it moves left of A-Chassis's mobile Jump button.
  - **Over the chased car:** an HP bar (BillboardGui, 600 studs).
  - **Pops:** "−10" and "+$50".
  - **End:** a banner for 4 s. The server no longer sends an end toast as well.
  - **Zone ring:** 48 local neon segments on the ground, moved with `BulkMoveTo`.
- **`ChaseCutsceneController`** (new):
  - 7 s of letterbox and an orbiting camera around the stolen car, for the owner and the thief.
  - The owner gets a choice panel: scrolling cards about 110 px tall, best car first, marked AUTO-PICK, with an "auto-pick in Ns" countdown.
  - It ends when the server releases the hold. The headline sits to the right of the Roblox menu buttons.
- **`MapService`** (new):
  - Packs `workspace.City` Roads, Expressway and Touge into `ReplicatedStorage.MapData`: 405 pieces plus 20 plots, as JSON.
  - Sends `PlayerDots` (an `UnreliableRemoteEvent`, 1 Hz) with 5 bytes per player: u8 `MapIndex`, then i16 x and i16 z.
- **`MapController`** (new):
  - North-up rounded square: 220 px bottom-left on PC, 140 px top-left on touch. The layout updates when the input type changes.
  - Shows roads, plots (yours in gold), you as an arrow, other players as dots (live position when streamed in, else the server dot, smoothed), and chase markers plus the zone circle.
  - **Big map:** M or a tap opens it; drag pans, wheel or +/− zoom, X closes. It has a "Mini map: ON/OFF" switch and draws above the HUD while open.
  - The mini map is hidden during the cutscene.
- **`ChaseService`:** `ChaseUpdate` at 2 Hz to participants and players in the zone, for the markers, ring and HUD. Also the (b) owner-leave rule.
- **`SpawnAlertController`:** unchanged in the end. Its list was moved and then moved back.

**Round map → rounded square:** the CanvasGroup's circular clip didn't clip at all on the Studio test clients, so roads spilled across the screen. A Frame with `ClipsDescendants` clips everywhere. This was a correctness problem, not the budget.

**Tests** (3 Studio clients; client 1 as an iPhone 14 and client 3 as an iPad 10th gen in the device simulator; real key, click and tap input, with positioning in playtest evals)

| Check | Result |
|---|---|
| Mouse fix: W held + 6 left/right clicks | throttle 1, MouseSteerOn false, 79 studs/s, camera Custom |
| Mouse fix: S + a click | brake 1, MouseSteerOn false |
| Mouse fix: R on a car tipped to 95° | flipped upright; MouseSteerOn still false |
| Cutscene (PC owner / PC thief, then phone owner / PC thief) | both screens shown; real click / real tap picked the Nyx Spectre; hold moved 0.00 studs (auto-pick 7.03 s, manual 21.5 s / 24.1 s / 16.9 s with `CutsceneTime` raised to 40 live) |
| Invite + join | real J on PC and a real tap on the tablet's JOIN both joined |
| Hit pops | ram from the tablet chaser: server HIT (peak 43.4) and "−10" shown; after setting `travelled` to 400 live: "−10" and "+$50" both shown |
| Big map | M on PC, a tap on the mini map on phone and tablet; X closes on the phone (real tap) |
| Dots and markers (phone) | 2 other-player dots, 4 chase markers |
| Owner leaves after 66 s | Player2 got the Kestrel GT ("Player2 got the car — chase over"); after a playtest restart, Player1's data had no Kestrel |
| Owner leaves after 21.4 s | "Owner left — car returned" to the participants; model removed; thief got nothing; after the restart, Player3 still had the Nyx Spectre (same uuid) |
| End banner | "The car went back to its owner — chase over" (PC) |

**Map performance** (PC client; Studio clients are vsync-capped at 60 fps)

| Budget | Measured |
|---|---|
| < 0.3 ms client frame time | map script 0.046 ms average, 0.19 ms max (small map); 0.047 ms (big map); phone 0.044 / 0.067 ms. Frame time with the map on vs hidden: 16.67 vs 16.66 ms, no measurable difference |
| < 3 MB extra memory | 0.89 MB Gui memory, 1.27 MB total per map (average of 10 copies) |
| JSON < 30 KB | 10,258 bytes, built on the server in 1.4 ms |
| Dots ≤ 0.2 KB/s per client | 5 bytes per player per second: 0.1 KB/s at 20 players (computed, not measured) |
| Build spread over frames | 150 road frames per frame (3 frames for 405) |

**Screenshots:** `G:\roblox games\car-game-backups\phase5-step3-5-screens\`. These cover the cutscene and choice screen (phone, PC), the HUD with the mini map (PC, phone, tablet), the ring (tablet; the PC ring shot is from the earlier round-map build), the big map (PC, phone, tablet), the invite (tablet) and the end banner (PC).

**Known limits:**
- The thief's unlock bar stayed open during the cutscene. This only happens because the test solver submits presses directly instead of through the bar; real presses close it.
- On the phone, the "hold DRIFT" hint touches the bottom of the chase HUD.
- The DEV button (Studio only) sits next to the big map's X.
- A chased car that isn't streamed in on the owner's client gives an orbit around the owner instead of the car.

**Cleanup:**
- `H.Cleanup` removed every test car. Each player has only a beginner car, and there are 0 owned models in the world.
- The $50 and $5 test payouts were taken back; cash is 13950 / 11000 / 1000.
- The playtest ended. `CutsceneTime` and `travelled` were only changed live in the playtest; Config is unchanged.

## 2026-12-10 — Phase 5 steps 1–2: server chase core, hits, HP, phases, outcomes, rewards (branch `phase5-draft`, not merged) — STOP at approval point 2

**Built** (server only; no UI beyond the `[Chase]` debug log and notify toasts; no mini map)
- `ChaseService` (new):
  - **Start:** a stolen player car always starts a chase; a stolen spawn car only if its rarity is in `Chase.Rarities` (Super, Hyper).
  - **Cutscene hold (player cars):** the thief's car is held for `CutsceneTime` 7 s (`ChaseHold`, park brake on, server simulates it). The owner picks a car (`PickChaseCar`). When time runs out, the owner's highest-value spawnable car is auto-picked. The picked car spawns beside the owner. Invites and the 30 s join window start only after the pick.
  - **Joining:** `JoinChase` requires driving; registered chasers can't steal the chased car.
  - **Hits:** checked every Heartbeat for chase pairs only.
  - **Phase 1:** HP 0 → the top hitter gets the car, phase 2 at HP 50.
  - **Phase 2:** 5 owner hits → owner recovers; HP 0 → the top phase-2 hitter gets the car.
  - **Pay:** instant cash with the anti-farming checks.
  - **Endings:** abandon, timeout, the owner or holder leaving, Take back, delivery.
- `StealService`:
  - New hooks: `OnSteal` and `CanSteal`.
  - New functions: `ReturnCar`, `Handover`, `GiveCar`.
  - `ChaseHold` blocks stealing.
- `CarImpact.Gap`: a flat hull gap, with cases added to `CarImpact.Check`.
- `VehicleService`:
  - Parked-car upkeep skips `ChaseHold`.
  - **`ClaimWorldCar` fix:** when the winner is already seated it sets `Driven`, not `Parked`.
- `Config.Chase`, plus 6 remotes.

**Hit check (final):**
- Contact is hull gap ≤ `HitRange` 1.5, or ≤ `HitReach` 3 when the closing speed suddenly drops (≥ `HitBounceDrop` 10 within `HitBounceTime` 0.15 s). The bounce test catches rams where the hitter's prediction bounces it a little short.
- A hit needs peak closing speed ≥ 20 over the last 0.3 s. Each sample is the lower of the reported and measured speed, ignored if faster than top speed × 1.3.
- One hit per contact; `HitCooldown` 1 s.

**Tests** (3–4 Studio clients; real W/F input; positioning and setup through playtest evals)

| What | Result |
|---|---|
| Rams on screen (hitter ≥ 20 studs/s, actually reached the target) | **20 hits / 22 rams**. 14/16 by P1 (spawn chase #1), 6/6 by P2 (player chase #3). Server gap at hit 0.80–1.50, peak 22.8–34.5. |
| The 2 misses | Both against a sliding target: the hitter bounced 3.1 / 3.4 studs short on its own screen, and the server never saw contact, even at HitReach 6. That's a CrashController prediction limit, not the server check. |
| Not counted | 7 rams where the throttle didn't register (hitter < 15 studs/s), plus 2 that missed (client gap 6.6 / 10.8). |
| Gentle pushes 15.8–17.3 studs/s | 0 hits (first build; the speed rule is unchanged since) |
| Cash | $50 per chaser hit, owner +$5 (10%). P2 +$250 and P1 +$25 in chase #3. A hit before the car had travelled 300 studs paid $0. The $300 per-chase cap and the pair cap both stop payment. Owner hits and the holder earn nothing. |
| Cutscene hold | Auto-pick at 7.01–7.03 s (4 times). Manual pick at 3.77 s. A forged uuid is refused. The car moved **0.00 studs** with real W held each time; the thief hit 62 studs/s within 1.5 s of the pick. |
| Phase 1 → 2 | HP 0 → P2 (top hitter) seated, P3 ejected, HP 50, `StolenAt` reset |

**Outcomes** (all tested):
- **Chaser takes (spawn car, phase-2 HP 0):** P1 got the NyxSpectre.
- **Owner recovers by 5 phase-2 hits.**
- **Owner Take back:** P1 on foot, real F + solver → "Owner recovered the car".
- **Thief keeps:** P3 drove into their garage after the lock (StolenAt backdated in an eval). The record moved from P1's data to P3's, and the chase ended "Thief escaped".
- **Owner leaves:** the holder gets the car at once under a new uuid. On rejoin the owner's record is gone (removed with `MessageAsync`).
- **Holder leaves:** the car goes back to the owner.
- **Abandon (30 s):** the car went back to the owner's garage.
- **Timeout (480 s):** a spawn car is removed; a player car goes back to its owner.

**Bugs fixed:**
- A chaser who stole another car stayed a chaser in the first chase. Now removed.
- After a chase award, the car showed `Parked` while driven (so it could be stolen without the jack window). Now `Driven`; checked in a playtest.

**Found, not fixed (from before Phase 5, owner to decide):**
- **A-Chassis Tune** has `ToggleMouseDrive = Enum.KeyCode.Unknown`. Any mouse click while driving (KeyCode Unknown) turns mouse steering on. The camera switches to Scriptable and W/S stop working until you get out and back in.
- Reproduced with one left click. Clicking again did not turn it back off.
- The fix is one value per car model's Tune: an unused key. That's an edit to the place, not Rojo files.

**Known limits:**
- A ram against a sliding target can stop short on the hitter's screen and not count (above).
- A fast close pass within 3 studs with a sudden drop in closing speed could count as a hit.
- The end-of-chase log line leaves out a chaser who later became the holder. Log only; cash is unaffected.

**Cleanup:**
- All test cars removed (records and models).
- Cash reset: P1 13950, P2 11000, P3 1000.
- A Studio test profile for Player4 (id −4, 1000 cash, no cars) now exists from the leave/rejoin test.

## 2026-12-10 — Phase 4 — APPROVED and merged

- **Approved** by the owner after a full 2-player playtest. `phase4-draft` merged into `main` with a merge commit (bf649e8), pushed.
- **Checks on `main`:**
  - `rojo build` passes.
  - A 1-player playtest loads data with no script errors: cash, cars, garage size 5, plot assigned. The only warning is the known plugin asset (`203785492`).
- **Deferred known limit:** the first crash in the first minute or so after a client joins can still sink in, because the replication delay is about 0.34 s right after join instead of about 0.21 s. Fix only if it shows up on live servers.

## 2026-12-10 — Bumpers meet in crashes, crash and alarm sounds, test profiles cleaned, steal prompt on every side (branch `phase4-draft`, not merged)

**1. Head-on overlap** (`CrashController`, `VehicleService` hull, `Config.Crash.ContactMargin` / `MaxSnap`)
- **Why the cars sank in** (measured, 2 test clients):
  - **The check came too late.** It only reacted once the hulls already overlapped the other car's predicted position. A head-on closes 107 studs/s, so the overlap grew between checks, and Studio's test clients render at about 15 fps.
  - **The hull was short.** On every car the head- and taillights stick out 0.2 studs past the `Shell` the hull was copied from, so even a perfect meeting showed 0.4.
  - **The lag guess was right.** The other car's copy measured 200–217 ms behind, against the 226 ms the code assumes.
- **Fixes:**
  - **The hull reaches the visible body.** Its front and back come from the visible parts (wheels excluded), and it doesn't stick out past them. VantaCoupe: 15.0 → 15.4 studs. Built at spawn, so the templates weren't rebuilt.
  - **The response starts the frame before contact.** It triggers when the predicted gap is below closing speed × frame time + `ContactMargin` (0.3).
  - **The car moves the last bit to meet the other bumper.** It moves by its own speed × the time left until contact, capped at `MaxSnap` (3 studs), and both screens use the same numbers.
  - **Still overlapping the car you see** (lag, a bad guess): your car backs out by its share of the overlap (the other car's weight ÷ both cars' weight), flat, capped at `MaxSnap`. Only your own car moves.
  - **The hit direction comes from the car as shown on screen, not the guess.** After a slow frame the guess could already be past your car's middle. That flipped the direction in one test run: a car didn't respond and was pushed the wrong way, and on the server the cars sank in 14.7 studs.
- **Overlap of the visible bodies on each driver's screen, in studs** (greatest over the crash; negative = gap):

  | Test | Before | After |
  |---|---|---|
  | Head-on 55 + 55 (closing ~107) | 6.06 / 6.12 (server 5.2) | 0.30 / 0.12, 0.24 / 0.28, 0.25 / 0.24, 0.09 / −0.01 (server 0.03–1.2) |
  | T-bone at 55 into a stopped driven car | 10.2 / 10.2 | striker 0.43–0.60; struck car −0.01 (another run −2.0: it starts moving at the predicted hit, before the striker's late copy arrives) |
  | Light contact (~15) | 0.61 / −0.17 | 0.10 / −0.27, 0.11 / −0.63 |
  | Parked car at 55 | 0.22 | 0.01 (server 0.29) |

- **Known limit: the first crash after a test client joins can still sink in.** In 3 of 4 fresh playtests it did: 1.9 / 6.9 and 3.75 / 0.63 studs on the two screens, about 7 on the server. That's the other car's copy running about 0.34 s late instead of 0.21 s for a minute or so after joining. Every later crash in the same playtest met the target. Preloading the crash sound and spark texture didn't change it. A real fix would have each driver send their car's timestamped position, so the others don't have to guess the delay. That's a new remote and more network traffic, so it's for the owner to decide.
- **Bounce feel unchanged:**
  - Head-on response 60 → −8 to −11 (before: −7 / −8).
  - T-bone: striker 55 → 19, struck car knocked about 11 studs (before: 11.2).
  - Rise ≤ 0.05, except one T-bone at 0.54.
- **Driving feel unchanged:** 0–100 in 5.15 s; drift self-test and `CarImpact.Check()` pass.

**2. Sounds:** `Config.Sounds.Crash = "rbxassetid://7340406517"`, `StealAlarm = "rbxassetid://9073758730"`.
- **Crash sound:**
  - It plays only on hits above GentleSpeed (15): heard at 15.8, 53, 55 and 107; no sound at 4.8 and 14.
  - Volume is closing speed / 60, between 0.3 and 1.
  - The sound is loaded once at start and copied for each hit. The first hit of each playtest used to play it before it had loaded.
- **Alarm:** plays only on the owner's screen (volume 0.6, 10 s loop, loaded) when a steal starts, never on the thief's, and stops when the attempt is cancelled.

**3. Studio test profiles cleaned:**
- **Deleted:** 21 test cars from Player1 and 20 from Player2, all non-beginner and added on Dec 6–8. The list was printed first.
- **Kept:** each profile's beginner car. Both garages are size 5.
- **New harness, `tools/TestHarness.luau`** (ServerStorage.Tools):
  - `Pair`, `TBone`, `Place`, `GiveCar`.
  - Every car it adds is marked `TestCar = true`.
  - `Cleanup()` removes those records and models. It runs at the end of every test and also when the harness is loaded, to catch leftovers from a test that stopped early. After each test both profiles were back to 1 car.

**4. Steal prompt range** (new `src/shared/CarReach.luau`)
- **Cause:**
  - A ProximityPrompt only shows while the point it's attached to is on screen. The steal prompt sat on the seat, in the middle of the car, which was often off screen standing beside the car. At 12 studs on the right side the prompt was enabled and in range but its point was off-screen; turning the camera to it showed it.
  - The range was measured from that middle, so 12 studs off a bumper was about 20 from the middle: out of range.
  - Not the cause: `RequiresLineOfSight` (already off) or a client-side check (the prompt was enabled).
- **Fix:**
  - Each client moves the prompt's attachment, every frame and locally only, to the point of the car's body nearest the player.
  - Reach is measured from the car's body (`CarReach.Distance`) everywhere: the steal start, attempt and jack-window checks in StealService, the spawn bid range (CarSpawnService, SpawnAlertController) and the jack hint.
  - So world-spawn cars are also reachable from 12 studs off their body, not 12 from their middle.
- **Test, 12 studs from the body:** front (19.8 from the middle), back, left and right all show the prompt; 16 studs doesn't. A real F from the right side and from the front starts the steal on the server (the owner's alarm plays).
- **Also fixed:** in StealService's jack-window loop, a player in a car had `root = false`, not nil, so the next check could index `false`.

**Tooling:** Rojo 7.7.1 crashes on saves that write a temporary file and rename it (`sed -i`, editor-style atomic saves) under `src/` or `tools/`, and Studio then has to reconnect. Files there are now written in place.

## 2026-12-09 — Car templates rebuilt, crashes between driven cars, 1-minute store lock (branch `phase4-draft`, not merged)

**1. Car templates rebuilt** (`tools/BuildCars.luau` in edit mode, approved): all 7 cars, `Tune.AutoFlip = false`, `ToggleMouseDrive` unbound.
- Re-test: 5 s upside down, the car stays upside down (no auto-flip) and the "Flip car [R]" button shows.
- R flips it upright (seat up 1.00).
- `MouseSteerOn` stays false, so R no longer toggles mouse steering.

**2. Crashes between two driven cars** (`CrashController`, new; `CarImpact.Response`; `Config.Crash`)
- **Why:** each driven car is simulated by its own driver, and on your screen the other car is a late copy you can't push. The engine's result depended on lag.
- **Measured before:**
  - **Head-on, about 55 studs/s each (closing 116):** the cars swapped speeds. In 1.5 s one went back 61 studs, the other 78; one ended 127 studs behind its start and turned about 120°.
  - **T-bone at 45 into a stopped driven car:** the striker stopped dead (moved 0.5) and the hit car moved 1.3.
- **How it works now:**
  - On your screen, your hull (`CarHullMine`) ignores other driven cars' hulls (`CarHullDriven`). Local collision groups; seated characters are in `CharactersSeated`.
  - Each frame the controller tests hull overlap (flat separating-axis test) against where the other car really is. Its copy is moved forward along its velocity by twice your ping plus `Crash.Lookahead`.
  - On a new contact, **your own car only** gets the two-car result along the hit: `CarImpact.Response`, using the speeds from just before, CarCatalog weights (a heavier car moves less), and `Restitution` 0.3 above `GentleSpeed` (15). The other screen does the same with the same numbers.
    - Capped at `MaxKnock` 120 and flat, so it can't launch a car.
    - A yaw spin on hard hits (above 30).
  - The wheels' spin is set to the new speed. Otherwise their grip drove the car back up to the old speed and into the other car.
  - **Ongoing contact:**
    - Pushes start after one replication delay.
    - They can only slow a car moving into the other one, never speed one up. Otherwise one screen's early guess dragged the other car along.
    - The hit direction is fixed when contact starts.
    - An ongoing contact also counts on the shown copy, because a car knocked sideways loses that speed to its tyres faster than its copy shows.
  - **Below GentleSpeed:** restitution 0 and no feedback. The cars meet and stop together rather than passing through each other, since your hull no longer collides with theirs.
  - Parked cars: unchanged; the engine handles them. A hit just adds the feedback.
- **Lag measured:** another driver's car shows 0.19–0.25 s behind its owner, both ways, at 5 ms ping (Roblox interpolation buffer). So `Lookahead` is 0.22 s; at 0.1 s the cars still passed through each other.
- **Feedback above GentleSpeed:** sparks at the contact point (built-in `sparkles_main` texture, no asset), camera shake scaled by the impact (at most 1.2 studs, 0.4 s), and a crash sound. The sound is a placeholder: `Config.Sounds.Crash = ""` until an id is approved. **Suggested: 1694557134** ("Car Crash", 2 s, free, verified creator).
- **After (2-player playtest, server measurements):**
  - **Head-on**, closing 114: both cars bounce back within 0.1 s (to -9 and +15 along the hit), no yaw, rise 0, closest centre gap 13.0, no pass-through. Both screens measured closing 108.7 / 108.8. An earlier run: closing 115, gap 14.1.
  - **T-bone** at 55 into a stopped driven car, striker keeping the throttle on: striker 55 → 19.5, hit car knocked to 32 and moved 11.2 studs, rise 0, closest gap 8.0, no pass-through.
  - **Light contact** at 15.4 (just above GentleSpeed): 15 → 5 and 0 → 6, then both stop. No pass-through.
  - **Parked car hit at 55:** engine physics as before. The striker went to 24, the parked car moved 15.1, rise 0. The sparks fire.
- **Driving feel unchanged:** VantaCoupe 0–100 km/h in 5.15 s (5.12 before), drift self-test passes, `CarImpact.Check()` passes. `CrashController.Log` is kept as a test hook (last 10 hits).

**3. Store lock 120 s → 60 s** (`Steal.DealershipLockTime = 60`)
- The HUD and the server message already read the config.
- The design doc section 7 is now "the 1-minute rule"; the phase plan and `PHASE4_PLAN.md` are updated.
- **Re-test** with a real steal (Player2 stole Player1's parked car with F):
  - Driven into Player2's garage at about 14 s: "Wait 46s before you can store this car." repeated every 3 s down to "Wait 2s". The HUD read "STOLEN: wait 0:43 before storing".
  - At 60 s: "Delivered! The car is yours." The record left Player1's data and Player2 has it.

**Found while testing (not fixed)**
- The Steal prompt didn't show at 10.5 studs from the seat (range 15) but did at 5.3. Worth checking in a real playtest whether it shows at the full range.
- The Studio test profiles (UserId -1/-2) now hold about 20 test VantaCoupes each, because the test harness adds one per playtest. Player2's garage (size 5) counts as full, so stealing fails with "Your garage is full". They need a cleanup (not deleted without your OK).
## 2026-12-08 — Phase 4 playtest fixes: car physics, collisions, jack feedback, flip button (branch `phase4-draft`, not merged)

**Diagnosis (measured before changing anything)**
- **Launch cause: geometry, not bounce.** Cars touched each other with thin slabs at different heights (Floor, Shell) and exposed round tyres. A box edge or tyre meeting another car's edge pushes upward, like a ramp. With elasticity set to 0 the launch stayed the same (rise 4.6 studs), so bounciness wasn't the cause. The cars' low effective gravity (A-Chassis `GravComp` 35 instead of 196.2) makes any upward push float for a long time.
- **Walker push cause:**
  - A walking player near a parked car got its network ownership. Roblox gives a car with no driver to the nearest player, so the walker's own client simulated the car.
  - The low effective gravity means low tyre friction.
  - The stacked body slabs worked as stairs, so a character could walk right over a car.
- **Weight was already right:** all 7 cars weigh exactly their CarCatalog weight (1150–1500 kg). Nothing was anchored except Phase 3 world spawns.
- **Cars simulated on different machines:** with a parked car forced to server ownership, a driven car hit it like a wall (stopped dead, parked car moved 0.0 studs). So a parked car near a driver must be simulated by that driver.

**Fixes**
- **`VehicleService`**, applied when a car is built at runtime; templates unchanged, mass unchanged:
  - **`CarHull`:** an invisible, massless, flat box from 0.6 studs above the ground to the top of the Shell. Elasticity 0, friction 0.3.
  - **Collision groups:** cars hit each other only hull to hull (`CarHull` ↔ `CarHull`); the visible parts (`CarBody`) don't collide car to car. The hull also blocks characters (`Characters` group), so no more climbing. Characters still collide with all car parts as before.
  - **Parking brake:** a `ParkBrake` `LinearVelocity` (flat plane, target 0, force cap = assembly mass × `Vehicle.ParkBrakeAccel` 400).
  - **5 Hz ownership rule** for each car with no driver:
    - If a driven car is within `Vehicle.OwnerRange` (60 studs), that driver simulates it and the brake is off. The crash runs on one machine, so the parked car is pushed by mass and speed.
    - Otherwise the server simulates it and the brake is on.
    - A walker never gets ownership.
  - **World spawns are no longer anchored.** The brake and server ownership hold them instead.
- **`src/shared/CarImpact.luau`:**
  - `Speed(a, b)`: relative closing speed along the line between two cars, for Phase 5 damage.
  - `Closing`: the same calculation from positions and velocities.
  - `GentleSpeed = 15`.
  - Self-check: `CarImpact.Check()`.
  - No extra low-speed softening step was needed: with the hull, a 13 studs/s bump is a 0.7-stud nudge with no bounce.
- **Jack hint (`JackHintController`, new):** for a thief on foot within `JackRange` of someone's driven, stealable car, a billboard over that car shows:
  - "Too fast - make it slow down to steal" while the car is above the threshold.
  - A 2 s ring with "Stay close..." while it's slow.
  - Then the Steal prompt.
- **Flip button (`FlipController`, new; `FlipCar` remote; `Config.Flip`):**
  - Shown when tilted more than 60° and slower than 4 studs/s for 1 s. It reads "Flip car [R]"; on touch screens it's a bigger 240×96 button.
  - The server checks: driver only, the car isn't `BeingStolen`, 5 s cooldown, still tilted and slow.
  - It then rolls the car upright over 0.5 s (smoothstep, heading kept) and lifts it 3 studs, briefly anchored so physics can't fight it, then hands it back to the driver.
- **`tools/BuildCars.luau`** (needs a template rebuild in edit mode, not run yet):
  - A-Chassis's `ToggleMouseDrive` key is R, which is now the flip key, so it gets no key.
  - `Tune.AutoFlip` is set to false. A-Chassis's own client-side auto flip, after 3 s upside down, would right a car even while it's being stolen.

**Before → after** (2-player playtest, real W)
| Test | Before | After |
|---|---|---|
| Side hit into a parked car, 52–54 studs/s | driving car rose 3.9–6.2 studs, parked car rose 2.6–3.9 | both rise **0.0**; parked car shoved 26.3 studs |
| Rear-end, 53 studs/s (before: 36) | both rose 0.5; parked car pushed 69 | rise **0.0**; driver bounce-back 0.7 studs/s; parked car rolled 50 studs (pushed along its wheels) |
| Low-speed bump, 13 studs/s | (not measured) | rise 0.0; parked car nudged **0.7** studs |
| Head-on, both driven, closing 98 studs/s | (not measured) | rise **0.1** each, both upright |
| Heavy hits light (Aurex 1500 → Bolt 1150 kg, 63 studs/s) / light hits heavy (Bolt → Aurex, 67 studs/s) | — | light car shoved **21.2** studs / heavy car **9.2** studs |
| Walker pushes a parked car side-on | **2.8** studs in 3 s, still moving; walker took ownership | **0.45** studs in 4 s, then stops; server keeps ownership |
| Walker pushes a parked car head-on | 0.8 studs | **0.21** studs |
| Walking into a car | walks up and over the body | stopped at the side |
| VantaCoupe 0–100 on the same harness | 5.18 s (fix removed) | 5.12 s (fix on): same within noise. Drift self-test: all checks passed. |

**Jack window re-test with real driving (item 3a)**
- **It works.** With the car rolling at 7.5 studs/s and the thief walking alongside, the ring filled and the Steal prompt appeared after **1.92 s**, while the car rolled 13.8 studs. Real F opened the bar, and the owner got "!! Player2 is breaking into your Kestrel GT !!".
- **Why playtesters never saw it:**
  - A car coasting with no throttle stays above 10 studs/s for a long time (it loses only about 0.4 studs/s per second).
  - At 15 studs/s a walking thief (16 studs/s) falls out of the 15-stud range within about 4 s.
  - So the owner really has to brake. The new "Too fast" hint now says so. `JackSpeedThreshold` is unchanged at 10.
- **Flip tests:**
  - The button shows after 1 s upside down and stays hidden at a 45° tilt.
  - R flipped the car: upY −1.00 → 1.00 in 0.5 s, +3 studs.
  - A second flip 2 s later was refused with "Flip again in 3s".
  - `BeingStolen` was refused with "Can't flip while someone breaks in."
  - A request from a non-driver was ignored.
- **Test-data note:** P2's test profile has 8 cars, so a steal was first refused with "garage full" (correct). GarageSize was raised to 20 for that one test and restored to 5.

**Open**
- **Rebuild the car templates** with `tools/BuildCars.luau` (edit mode, waiting for approval). Until then, R also toggles A-Chassis mouse steering, and its auto-flip can still right a car during a steal after 3 s upside down.
- Two *driven* cars are each simulated by their own driver, so their crash is worked out on both screens separately. With the hull they no longer launch (head-on rise 0.1), but the push is approximate.
- A walker can still turn a parked car a little by pushing a corner. The brake holds position, not rotation.

## 2026-12-07 — Phase 4 build: stealing player cars (branch `phase4-draft`, not merged)

**Built** (plan: PHASE4_PLAN.md with your answers)
- **`StealService`** (rewritten):
  - **One Steal prompt (F) on every car.** It sits on a `StealPoint` attachment on the seat, and each client shows it only when it's usable. A car is a target of one of three kinds:
    - **spawn:** a world spawn (Phase 3).
    - **player:** another player's car.
    - **hot:** a stolen car. Anyone can steal it again; for its original owner the prompt says **"Take back"**.
  - **`IsStealable(model)`:** refuses beginner cars, cars `InDealership` on the owner's plot, `LockedUntil`/`ProtectedUntil` in the future, `CutsceneCar`, and cars being stored. A Hot car is always stealable. The server mirrors the result into a `Stealable` attribute.
  - **Trusted speed:** the smaller of the reported velocity and the measured position change over the last 0.2 s.
  - **Jack window:** per (thief on foot, driven car) pair. The car must stay at or below 10 studs/s for 2 s with the thief within 15 studs. Remote `JackWindow`.
  - **Alarm** (`StealAlert`) goes to the driver and the owner. On a Hot car, it goes to the thief and the original owner.
  - **Cancel at 5 Hz:** the car speeds up, the thief moves more than 17 studs away or sits down, the car becomes safe, or the car is gone. The bar closes (`UnlockEnded`), the 10 s cooldown starts, and the alarm stops.
  - **Success:** the driver is ejected and placed on the ground beside the car (left side). The car becomes Hot under the thief (`HotPlayerCar`, `OriginalOwnerUserId`, `StolenAt`), and the thief is seated. Owner recovery clears all of that and makes it their active car again.
  - **Abandon (30 s) and thief leaving:** the car is removed and the owner is told "returned to your garage". Their data never lost it.
  - **Delivery** (`DealershipService.DeliverStolen` hook):
    - Owner here: the record is removed from their data directly.
    - Owner away: a ProfileStore `CarStolen` message is sent **first**, then the thief gets a copy (new uuid, sale/lock/protection reset).
  - **Protection while being stolen:** a car being unlocked has `BeingStolen`, so `VehicleService` won't despawn it. The owner leaving or spawning another car doesn't save it.
- **`DataService`:**
  - `MessageHandler`, registered right after the profile loads and before it's usable, removes cars named in `CarStolen` messages, then shows "Your <car> was stolen by X".
  - New: `AddRecord`, `SendCarStolen`, `OnCarTaken`.
- **`DealershipService`:**
  - `HotPlayerCar` delivery (the same lock time and garage-room checks as Phase 3).
  - The garage list marks stolen cars (**STOLEN**, red), and spawning one is refused ("That car has been stolen.").
- **`VehicleService`:** `BeingStolen` protection, `ReleaseActive`, and the Drive prompt named `DrivePrompt`. Clients now hide it on cars that aren't theirs (the old Phase 1 shortcut is done).
- **`CarSpawnService`:** its own Steal prompt was removed (StealService makes it), and `EndSpawn` keeps the prompt.
- **Client:**
  - New **`StealAlertController`**: a red banner "!! X is breaking into your <car> !!", plus an alarm if `Config.Sounds.StealAlarm` is set. It's empty for now (Q8).
  - **`UnlockBarController`:** prompt visibility, jack window, server cancel, and the Hot HUD for any Hot car you hold.
  - **`GarageController`:** the STOLEN tag.
- **Remotes:** `UnlockEnded`, `JackWindow`, `StealAlert`. **Config:** `Sounds.StealAlarm = ""`.

**Bugs found while testing (fixed)**
- **A prompt parented directly to the car's VehicleSeat never showed for other clients.** A prompt on an attachment at the same spot did. The Steal prompt is now on a `StealPoint` attachment.
- **Weak tables keyed by Instances lost entries while the car still existed.** The client's jack-window table cleared itself, and the server's retry cooldown could have been skipped the same way. The cooldown is now keyed by the `CarKey` number; the client uses a normal table that is pruned.

**Tests** (multiplayer playtests with 2–3 players; real F presses; the bar was played by a script pressing when the drawn marker was inside the zone)
1. **Parked car: PASS.**
   - P2 gets the prompt and P1 doesn't. Real F opens the bar, and P1 gets the banner "Player2 is breaking into your Kestrel GT" (`BeingStolen` was set).
   - Steal → Hot, `OwnerUserId` −2, `OriginalOwnerUserId` −1, P2 seated, the car out of P1's active slot. The alarm turned off, and everyone got the toast.
   - P1's garage shows "Kestrel GT (Sport) - STOLEN", and spawning it says "That car has been stolen."
2. **Driven car (jack): PASS.**
   - The window closed when P2 left range and opened **2.13 s** after P2 came back.
   - P1 drove up to 92 studs/s with P2 kept beside the car by the server: the open window closed and never reopened.
   - Jack steal: P1 was ejected and standing on the road 5.4 studs from the seat; P2 was seated.
3. **Cancel: PASS.**
   - P1 drove off mid-unlock: P2's bar closed with "The owner got away. Try again in 10s." The prompt showed "Steal in 8s", and P1's alarm went off.
   - P2 moved 25 studs away mid-unlock: "You moved away from the car."
4. **Safe rules: PASS (all 5).** Beginner, `LockedUntil` +1 h, `ProtectedUntil` +1 h, `CutsceneCar`, and the car on P1's own plot (`InDealership`):
   - Each one: `Stealable` false and no prompt for P2.
   - With the prompt **forced on in P2's client** and a real F press, the server refused: "This car can't be stolen right now."
   - Each one switched back to stealable when the rule was removed.
5. **Re-steal and recovery: PASS.**
   - P3 jacked P2 in the Hot car: P1 and P2 both got the alarm, `StolenAt` reset, and `OriginalOwnerUserId` stayed −1. P3's first try missed ("Unlock failed. Try again in 10s"); the second worked.
   - P1 then used **"Take back"**: Hot cleared, it was P1's active car again with the same uuid, P1 seated. P3 was told "Player1 took their Kestrel GT back."
6. **Abandon: PASS.** P2 got out; `AbandonAt` set; the timer was ended (dev hook). The car was removed, P1 got "Your Kestrel GT was returned to your garage", and P1 spawned it from the garage again.
7. **Thief leaves the game: PASS.** P3 stole P1's parked car, then P3's client left. The car was removed, P1 still has the record, and P1 got "returned to your garage".
8. **Delivery: PASS.**
   - Early: "Wait 113s before you can store this car."
   - After the lock time:
     - P1's data no longer has the uuid, and P2 has a new Kestrel GT.
     - P1 got "Your Kestrel GT was stolen by Player2". P2 got "Delivered! The car is yours." and "Car stored in your garage."
   - **Owner offline: PASS.**
     - P2 stole P1's car, P1's client left, and P2 delivered after 1.1 s, with no warnings. P2 gained the car.
     - **New playtest session:** Player1 (−1) loaded again. The car's uuid is gone from their data, and the toast read **"Your Kestrel GT was stolen by Player2."**
   - **Speed spoof: PASS.** P1's client (which owns the car's physics) held the car still while reporting 60 studs/s. The server measured **60 reported / 0 trusted** for 3.5 s, and the jack window opened anyway.
9. **Abuse: PASS.** With the prompt forced on, F on a car driving at 40 studs/s (P2 kept beside it) was refused: "Wait for the car to slow down." The other abuse cases are covered by the same server checks as Phase 3: the owner's own car, while seated, too far away, a wrong car key in `SubmitUnlock`, and rate limits.
10. **Phase 3 regression: PASS.**
    - Stealing a world spawn via the shared prompt works: Hot spawn car, HUD "STOLEN: wait 1:52 before storing".
    - It keeps its prompt, so anyone can steal it again.
    - Delivery added it to the thief's data.
    - "Your garage is full." still blocks a full garage.
- No script errors in any server or client log.

**Test notes**
- A prompt only shows when it's on screen, so each test pointed the thief's camera at the car.
- The first simulated key press to a client window is sometimes dropped, so a second press was used.
- To steal a world spawn in test 10, P1's Studio test save had 6 cars against a garage size of 5. I raised `GarageSize` to 10 for that test and set it back to 5. Player1 and Player2's Studio test saves now hold extra Kestrel GTs from these tests.

**Q8: alarm sound candidates (played in the playtest, not inserted)**
- A: `rbxassetid://9073758730` "Car Alarm" by KadenZombie8, 10 s.
- B: `rbxassetid://5632794949` "toyota tundra car alarm" by xxxkodakxxx42, 9.5 s.
- C: `rbxassetid://104846954018987` "Car Alarm" by Calveyan, 6 s.
- All three are free and load in this place. Your pick goes into `Config.Sounds.StealAlarm` (looped while the alert is on).

**Not done / risks**
- **Delivery race:** if the thief leaves during the DataStore call of an offline delivery, the car is lost (not duplicated). If the server crashes between the message and the thief's save, it's also lost.
- **"Stolen" toast on join:** it waits a fixed 5 s, so it could be missed on a very slow load.
- **Not tested:** the owner playing in another server when the message arrives. That needs live servers; Studio can't run two.
- The dev panel's SkipStore and SkipAbandon now find any Hot car you hold. Not re-clicked in the panel.

## 2026-12-07 — Phase 3 playtest feedback: unlock bar timing, 5 tries, retry cooldown (branch `phase3-draft`, not merged)

**Changed**
- **Config:** `Steal.MinPressGap` 0.25 → **0.15**; `MaxUnlockPresses` 20 → **5** (all rarities); new **`RetryCooldown = 10`**. `UnlockZone.Hyper` stays 0.07.
- **`UnlockBarController`:**
  - A press is timed with the same clock sample that drew the marker now on screen (`drawT`, set when the marker is drawn), not the later time the input event arrives. Input is handled before the next frame is drawn, so the judged position is exactly the one on screen.
  - A press inside `MinPressGap` shows **"Too fast!"** with an orange flash, instead of being silently dropped.
  - "Tries left" counts down from 5.
  - Cancel (X) and the 30 s timeout now send the presses, so the server always ends the attempt.
  - The Steal prompt shows **"Steal in Ns"** during your cooldown on that car (local text; the server enforces it).
  - Test hook: `UnlockBarController.Press` (the same press as Space/STOP).
- **`StealService`:**
  - Every attempt that ends without a steal starts a 10 s cooldown for that player on that car: failed check, too slow, moved away, cancel, a timeout without a submission, or restarting mid-attempt.
  - Starting again during the cooldown is refused with "Wait Ns before trying this car again." The failure toast now says "Try again in 10s."
- **`CLAUDE.md`** (new): `execute_luau` runs freely inside playtests; ask before any edit-mode `execute_luau` that changes the saved place.

**Measurement: 20 presses that land visually inside the Hyper zone (0.07)**
- **Method:**
  - A solo playtest, 7 Hyper (Aurex Zenith) attempts.
  - After each frame was drawn, the test read the marker and zone positions from the on-screen GUI, then pressed (the same function as Space/STOP) on frames where the drawn marker was inside the drawn zone. Presses rotated between the first frame inside, the zone centre and the last frame inside (the hardest edge).
  - The judgement was read from the bar's own hit/miss flash.
  - Simulated keys arrive about 1 s late, so a human can't be imitated: this tests the timing fix, not screen or finger delay.
- **Result: 18 of 20 counted as hits, 0 were judged misses.**
  - The other 2 (#17, #20) were refused as "Too fast!". Each came about 67 ms after the previous hit, when the next zone happened to sit where the marker already was, so it fell inside the 0.15 s gap. That's the gap rule, not a timing error; a human can't react that quickly.
  - 6 of the 7 attempts stole the car with 3 presses. Attempt 6 was cut short by its "Too fast" press.
- **Old timing, same presses:**
  - This Studio window **drew only 15 frames/s** (physics ran at 60/s), so the marker jumped about 0.067 per drawn frame, almost the whole Hyper zone.
  - Judged one frame later (the old input-time clock), **only 1 of 20** would have counted; at about 100 ms delay, 0 of 20.
  - That's likely the "clicks feel unregistered" effect: the zone is about one frame wide, so any gap between the drawn and the judged marker turns a visible hit into a miss.

**Other tests** (same playtest, real F / Space / mouse where possible)
- A real F opens the bar at "Hits 0 / 3 · tries left 5"; a real Space press gives "tries left 4".
- 5 presses end the attempt (the bar closes) with "Unlock failed. Try again in 10s."
- **Cancel (real click on X)** counts as a fail: same toast, and the prompt shows "Steal in 10s".
- A real F during the cooldown is refused ("Wait 5s before trying this car again.") while the prompt counts down. After 10 s the prompt is back to "Steal", and F opens a new attempt with 5 tries.
- The 30 s timeout without a press also submitted, failed, and started the cooldown.
- **Server:** a modified client sending 6 presses, with the last 3 perfect hits, was refused; the car stayed unstolen.
- **Logs:** no errors from this code. A-Chassis "Tune is not a valid member" errors came from the test harness, which deleted each stolen car 0.3 s after un-seating the player, before the driver screen cleaned up.

**How hard Hyper is now (estimate, real `UnlockBar.Check`, modelled human timing error)**
- Average attempts for Hyper: **1.5** at 30 ms error, **3.4** at 50 ms, **9** at 80 ms, **22** at 120 ms. Each failure adds the 10 s wait.
- Sport is 1–2.9, and Stock/Street 1–2.1.
- The old 20-press estimate for Hyper was 1.2–4.9.

**Next step:** the owner retests the Hyper unlock by hand (PC and phone).

## 2026-12-07 — Studio dev panel (branch `phase3-draft`, not merged)

**Built.** It replaces the "+$10,000" button: `StudioTestService` and `StudioCashController` were removed, and the `StudioAddCash` remote is now `DevCommand`.
- **`DevPanelService`** (server):
  - It returns early outside Studio, and `Remotes` creates `DevCommand` only in Studio.
  - Each request is checked again: `IsStudio`, a 0.3 s rate limit, and the type of each value.
  - `shortcut:` comment: upgrade to a live admin whitelist later.
- **`DevPanelController`** (client):
  - Studio only. **F4** (`Config.Studio.DevPanelKey`) or the **DEV** button opens it.
  - The tools: give a car; force a spawn (random, any car of a rarity, or a chosen car) at the nearest free `CarSpawnPoint`; fly + noclip with a speed slider (client-side); teleport (my plot, plot #, nearest spawn car, a player); cash (+$10,000, set exact); skip timers (store wait, countdown, abandon); day/night; reset data with a confirm dialog.
- **Small hooks in existing code:**
  - `CarSpawnService`: `GetSpawns`, `RandomCar` and `FreePoints`; `SpawnNow` also accepts a point part.
  - `DealershipService.GetPlotSpawn`, `StealService.ExpireAbandon`, `DataService.ResetData`.
  - `Config.Studio`: key and fly speeds.
  - `BeginnerPickController` loops, so the pick shows again after a reset.

**Tests** (two-player playtest with real F4, clicks, typing and keys; then a solo playtest on PC and the Galaxy A06 simulator)
1. **Give car:** chose Nyx Spectre in the dropdown and clicked Give. It was added to the garage (3 → 4 cars), with the toast.
2. **Spawn:** "Any Sport" spawned a Kestrel GT at the nearest `CarSpawnPoint`, 747 studs away (the nearest of all points).
3. **Fly + noclip:**
   - On: `PlatformStand`, and collisions off.
   - W: 113 studs in 1.5 s at speed 80 (it follows the camera pitch, so it dove through the ground).
   - Space: up 123 studs. Ctrl: down. No input: no drift.
   - Slider dragged to 300.
   - Off: landed on concrete with collisions back on.
   - Phone: tapping DEV and the Fly toggle works. **The thumbstick isn't verified:** the simulator can't drag it (taps only). The code reads `Humanoid.MoveDirection`, the same value WASD drove.
4. **Teleport:** nearest spawn car (8 studs away), Player1 (5 studs), plot #1 typed in the box (3 studs from its spawn), my plot (3 studs).
5. **Cash:** +$10,000 took 5,600 → 15,600. Typed 50000 + Set gave exactly 50,000, and the leaderboard matched.
6. **Skip timers:**
   - Countdown: with a real $22,000 bid, the skip resolved at once; won and paid $22,000.
   - Store wait: on a stolen Bolt Mini, the HUD switched to "drive it into your garage" and `CanStore` = true.
   - Abandon: refused while seated ("Get out of the stolen car first."). Once out, the car was removed within 0.5 s.
7. **Time:** Night set the clock to 22:00 (`IsNight` true); Day set 12:00.
8. **Reset:**
   - Cancel closed the dialog and changed nothing.
   - Yes reset to $1,000 (leaderboard too), 0 cars, garage 5 and `HasPickedBeginner` false.
   - Picked a beginner car, then reset again: the pick screen came back without rejoining.
- **Server checks:** ignored all of these — bad cash ("abc", −5, 1.5, NaN), a fake or numeric car id, a bad rarity, a bad teleport value, a bad time value and an unknown action. Plot 999 gave "No such plot." 20 +cash spams added $10,000 once.
- **Logs:** no errors from the dev panel.

**Bugs found and fixed while testing**
- The fly code waited forever for `PlayerScripts.PlayerModule`, which this place doesn't have, so the panel never appeared. Fly now reads `Humanoid.MoveDirection`.
- Row controls were out of order, because the row layouts sorted by Name (e.g. the box before +$10000, and Cancel before Yes). They now sort by LayoutOrder.
- The dropdown arrow "▾" showed as a missing-glyph box in Gotham; it's now "v".
- The panel was much taller than its rows; it's now capped at 300 px, and scrolls on phones.

**Known:** on the phone the open panel covers the jump button. Close it with DEV. Once, a first Space press didn't get the player out of a stolen car; the second press did. That's not panel code (the panel ignores Space unless flying), so it's noted only.

## 2026-12-07 — Phase 3 (random spawns + bid-or-steal) — PASSED (branch `phase3-draft`, not merged)

**Done-test passed:** spawned cars can be won by bidding or stolen with the unlock bar, and the winner owns the car in their data (checked again in a new session).

**Plan:** `PHASE3_PLAN.md` v2 on `phase3-plan`. Approved changes:
- Minimum bid = BaseValue (`BidCaps` removed).
- Studio test cash.
- Abandon timer of 30 s.
- Unlock tuning.
- Bid or steal on foot only.
- Phase 6 prize note.

**Built**
- `Config`: `BidCaps` removed. Added `Spawn.ZoneJitter`, `Spawn.MinBidStep`, `Spawn.BidRateLimit`, the `Steal.UnlockZone` widths, `Steal.MarkerSpeed = 1.0`, `MinPressGap`, `UnlockTimeout`, `MaxUnlockPresses` and `AbandonTime = 30`, and `Studio.TestCashAmount`.
- `Remotes`: `CarSpawned`, `SpawnEnded`, `CountdownUpdate`, `PlaceBid`, `UnlockStarted` and `SubmitUnlock`. `StudioAddCash` is created only when `RunService:IsStudio()`.
- `VehicleService`:
  - One shared `build()`.
  - `SpawnWorldCar`: no owner, no Drive prompt, anchored.
  - `ClaimWorldCar`: a won car becomes the active car under the replace rule; a stolen car becomes Hot.
- `CarSpawnService` (new):
  - Weighted rarity, a free spawn point, and a zone alert with jitter.
  - The countdown starts on the first player who is on foot and in range.
  - Bids are checked for: integer, countdown running, on foot, in range, at least the minimum or top + `MinBidStep`, at most your cash, and garage room.
  - When the countdown ends, the highest bidder who can still pay gets the car. Nobody else pays.
  - Despawn after 120 s.
  - `SpawnNow` is a server-only test hook.
- `StealService` (new):
  - A Steal prompt (F / tap) starts an attempt. The server picks the zones and replays the press times with `shared/UnlockBar`, so the client can't claim hits.
  - A steal cancels all bids, makes the car Hot (no data change) and seats the thief.
  - Abandon: the car is removed 30 s after the thief left it, and the timer resets when they get back in.
  - If the thief leaves the game, the car is removed.
- `DealershipService`: a Hot spawn car can be stored 120 s after the steal, if the garage has room. Only then is it added to data.
- `StudioTestService` + `StudioCashController`: the "+$10000 (Studio)" button. Both return early outside Studio.
- Client: `SpawnAlertController` (banner, ring, bid panel) and `UnlockBarController` (bar, STOP button, Space, and the Hot HUD).
- `tools/TestUnlockBar.luau`: self-check, passes.

**Deviations from the plan**
- `DataService.AddCar(player, carId, isBeginner)`: won and stolen cars are saved with `IsBeginner = false`. Stock spawns are allowed, because every Stock catalog car is a beginner model.
- No `StartUnlock` remote: the server-side Steal prompt starts the attempt.
- The server decides hits from the press times (stricter than the plan's timing-only check).
- There are 31 `CarSpawnPoint` markers, not 36.

**Test results** (two-player `multiplayer_playtest` and solo, with real clicks and keys where timing allows)
- **Rarity:** 200 rolls gave Stock 57.5% (about 2σ of noise). 20,000 rolls were within 0.52% of the weights.
- **Spawning:**
  - The banner and ring are correct, and the ring contains the car (zone 125 studs from the car).
  - Despawn at 120 s works, and the natural spawn loop works.
- **Studio cash button:** 1,000 → 11,000.
- **Bids:**
  - Refused: below the minimum, not a step of $50, over your cash, a non-integer, a fake id, and while seated.
  - A seated player does not start the countdown.
  - A single bidder paid exactly BaseValue ($22,000).
  - Outbid P2 → P1 → P2. P2 couldn't pay at the end, so P1 got the car at $6,050 and P2 paid nothing.
  - Spam: 1 of 30 back-to-back bids was accepted.
- **Steal:**
  - A second thief is blocked.
  - Space and tap presses count, and Space doesn't make you jump.
  - Submitting after the car was sold → "Too late".
  - A perfectly timed steal → Hot, the thief is seated, and the spawn ends.
  - Steal during the countdown with P2's valid $800 bid → bids cancelled, nobody paid.
- **Unlock abuse, all refused:** a fake id, presses closer than `MinPressGap`, press times later than the server's elapsed time, only 2 hits, a second submission, and 30 spammed submissions.
- **Delivery:**
  - The HUD shows "STOLEN: wait 1:49".
  - Driving in early → "Wait 101s before you can store this car."
  - After 120 s the drive-in stored the car: it's in data with `IsBeginner = false`, the player is back at `PlayerSpawn`, and the HUD and gauges are cleared.
- **Abandon:**
  - The HUD shows "Get back in the stolen car! Gone in 27s".
  - Getting back in (real E) clears the timer.
  - Leaving the car removed it after about 30 s, with the toast "You left the stolen car too long…".
- **Thief leaves the game:** the Hot car is removed immediately.
- **Rejoin (new solo session):** the won KestrelGT and $9,000 are still in data, and it spawns from the garage with the driver seated.
- **Phone (Galaxy A06 landscape):**
  - The banner, bid panel and unlock bar all fit.
  - Taps on STOP count.
  - The bid panel sits behind the unlock bar while unlocking. It's cosmetic; the bar is on top.
- **Hyper attempts:** **not measured with a human.** Simulated input lags about 1 s and the Hyper window is only ±35 ms, so the automated taps can't aim.
  - Estimate from the real `UnlockBar.Check`, with a player aiming at every pass and Gaussian timing error, inside the 30 s limit: average attempts for Hyper are about **1.2 at 50 ms error, 2.4 at 80 ms, and 4.9 at 120 ms**. Every other rarity is 1.0–1.4.
  - So Hyper is the only hard rarity, and maybe not "really hard" yet. The main lever is the number of presses that fit in 30 s, about 15. Owner to tap-test on a phone.
- **Logs:** no script errors. The only red lines are A-Chassis `…Sounds … discarded event` after a stolen car was destroyed (the car's own sound script). Harmless.

**Next step:** the owner tests the Hyper unlock on a real phone (and retunes `UnlockZone.Hyper` / `MaxUnlockPresses` / `UnlockTimeout` if needed). Then approve the merge into `main`.

## 2026-12-07 — Phase 2 (dealerships, garage, beginner pick) — PASSED (branch `phase2-draft`, not merged)

**Done-test passed** (real input): a fresh player joins at their own dealership, picks a beginner car (saved), takes it out of their garage, drives into the city, drives back in to store it, and it is all still there after rejoining.

**Background**
- The first attempt was started without approval: the test picker was removed before any garage existed, so no cars could load.
- Recovery:
  - The draft was saved on `phase2-draft`.
  - `main` was restored to `a1b42e5`, and Rojo was resynced.
  - The leftover `ServerScriptService.RateLimit` was deleted; it's now in `src/server/Util/`.
- The plan is in `PHASE2_PLAN.md` on the `phase2-plan` branch.
- The owner approved the plan with these changes:
  - Safe zone only on the owner's own plot.
  - Driveway lamps may be removed.
  - Geometry first.
  - Test picker removed only once the garage works.

**Built**
- `tools/BuildDealerships.luau`, run in edit mode with the owner's OK, built `workspace.Dealerships.<PlotId>` on all 20 plots:
  - Showroom, office, and a mini garage (22 × 30 bay, open to the road).
  - Invisible markers: `GarageZone`, `GarageSpawn`, `GarageTerminal`, `PlayerSpawn`.
  - **Lamps removed: none.** No lamp stood in any garage driveway (still 1047).
  - Each plot's `DealerSign` overlaps the driveway edge by 1 stud, but 15–21 studs up (above the 11-stud bay), so nothing blocks a car.
- `DealershipService` (new):
  - Plot assignment and spawning at `PlayerSpawn`.
  - "Garage" prompt; other players' prompts are hidden.
  - `SpawnOwnedCar`: rate limit, ownership, range 40, bay must be clear. The driver is seated automatically.
  - `PickBeginnerCar`: once only, beginner cars only.
  - Drive-in store loop at 5 Hz.
  - `InDealership` is true **only on the car owner's own plot**. Another player's plot gives no cover.
  - Hooks for later phases: `CanStore`, `GetGarageZone`, `GarageHasRoom`.
- `DataService.AddCar` (GUID record, §16 schema) and the `HasPickedBeginner` attribute.
- `VehicleService`: `SeatDriver`, and `SpawnCar(..., carUuid)`.
- `src/server/Util/RateLimit.luau`.
- Remotes: `PickBeginnerCar`, `SpawnOwnedCar`, `OpenGarage`, `Notify`.
- Client: `BeginnerPickController` and `GarageController`.
- **Removed:** `TestCarPicker`, `RequestTestCar`, `Vehicle.TestCarCooldown`. This happened only after the garage worked.

**Bugs fixed**
- **Auto-seat after spawn ejected the driver.** A-Chassis `Initialize` disables the DriveSeat on start; `SeatDriver` had already seated the player, so the disable kicked them out. `SpawnCar` now disables the seat before parenting, so `SeatDriver` waits for A-Chassis to enable it.
- **Drive-in store left the A-Chassis gauges on screen** and didn't move the player to `PlayerSpawn`. Two causes:
  - The car was destroyed while occupied.
  - The client's own seat exit overwrote the server's move.

  Now the `SeatWeld` is removed first (A-Chassis's normal exit removes the gauges), then after 0.5 s the car despawns and the player is moved.

**Tests** (real E / clicks / W unless noted; positioning the player at the terminal and lining the car up at the bay is scripted)
1. **Fresh player** (Studio profile reset with the owner's OK; old data was 1 Bolt Mini):
   - The player spawns at their own `PlayerSpawn` (0 studs off).
   - The pick screen shows on PC and on a Samsung Galaxy A06 in landscape (800×360). Everything fits.
2. **Pick Pacer Hatch** (real tap on the phone): data has 1 car (`PacerHatch`, `IsBeginner`), `HasPickedBeginner` is true, and the screen closes. A second pick (Rook Wagon) is ignored.
3. **Garage menu** with E lists the car. Clicking it spawns the car in the bay with the driver seated (gauges on).
4. **Drive out:** `LeftGarage` turns true, and `InDealership` turns false on the road.
5. **Drive in:** the car is stored, "Car stored in your garage." is shown, the player is at `PlayerSpawn` (0–0.1 studs), the gauges are gone, and the car is still in the data.
6. **Rejoin:** no pick screen, no test picker, the car is listed in the menu and drives.
7. **Abuse checks** (sent from the client like an exploiter):
   - Ignored: a fake uuid, a number or table as uuid, a second pick, and picking a Hyper car.
   - Refused when far from the garage ("Go to your garage...").
   - Five spawns in a row → 1 car.
   - Driving fully into plot 13's garage → not stored, and `InDealership` false.
- **Output:** no script errors. The only warning is the old `rbxassetid://203785492` one from a plugin.

**Known / open**
- Teleporting a test character next to the terminal doesn't show the prompt until the character moves. Real players walk up, so this only affects the test harness.
- `store()` waits a fixed 0.5 s before moving the driver. It's marked `shortcut:` in the code; upgrade it if high-ping players report landing in the bay.
- The dealership geometry is in the place file, not in git. **Save the place.**

**Next step:** the owner reviews `phase2-draft`. It is merged into `main` only after approval.

## 2026-12-06 — Drift keeps its speed (Drift.SpeedRetention)

**Problem:** a long drift bled about 100 → 35 km/h, so drifting made you slower even with the +10% boost.

**Diagnosis** (Bolt Mini, real W + Shift + D from 103 km/h, per-frame log): 105 → 47 km/h over 3 s at a steady 38–43° slip.
- **Braking:** none (brake 0 throughout).
- **Drift assist:** a pure yaw torque, so it doesn't slow the car directly.
- **Main cause, front-tyre scrub:**
  - The car slides about 40° nose-in, and the player holds D, so the front wheels point a further 21° into the turn (no countersteer).
  - Measured front-left tyre surface speed was 14–23 while the wheel moved over the ground at 46–80. Its rolling direction was 60–76° off the direction of travel.
  - Both front tyres (grip 1.75) drag sideways like brakes: about 20–30 km/h lost per second.
- **Also contributing:**
  - TCS cut 20–88% of the power while the tyres slipped.
  - The automatic gearbox downshifted mid-drift (3 → 2 → 1), with clutch slip at each shift.
- **Rear tyres:** roughly rolling, so the rear is not the problem.

**Fix** (`Config.Drift.SpeedRetention = 0.9`, `RetentionMaxAccel = 40`):
- In a real drift under throttle (held, speed ≥ MinSpeed, slip 15–70°, applied throttle > 0.5), the speed may fall by at most 10% per second.
- `DriftLogic:SpeedFloor` keeps a floor that starts at the current speed and decays by 0.9 per second.
- DriftController pushes along the direction of travel (up to 40 studs/s²) only when the car drops below that floor.
- Spins (slip > 70°), lifting off the throttle and slow speeds get no help, so they still lose speed normally.
- Steering, grip and TCS are unchanged.

**Tests**
- `tools/TestDriftLogic.luau`: new retention checks (the floor follows the speed up, about 81% after 2 s, no floor for spin / no throttle / not held) — all checks passed.

Real input, W + Shift + D at 100 km/h:

| Car | Drift start | After 2 s drifting | After 3 s | Before the fix |
|---|---|---|---|---|
| Bolt Mini (Stock) | 104 | 82 | 74 | 47 after 3 s |
| Aurex Zenith (Hyper) | 113 | 92 | 83 | — |

- Slip held at 42–46°, and the boost still fires.
- Spin check: a hard flick from D to A while drifting didn't spin (slip peaked at 37°; the assist holds slip under about 46°). The "no help in a spin" rule is covered by the self-check only.

## 2026-12-06 — Drift boost after 1 s (was 1.5 s)

- `Config.Drift.MinDriftTime` 1.5 → 1.
- `tools/TestDriftLogic.luau`: no change needed. It already reads every timing from `Config.Drift` (no hard-coded 1.5).
- Self-check, run in a playtest (fresh VM): `DriftLogic: all checks passed` with MinDriftTime = 1.
  - In edit mode it first failed on `cfg.MaxSlipAngle` (nil), most likely an old Config still cached by Studio's edit-mode `require`; the current file defines it.
- Real-input test, Kestrel GT at about 100 km/h, W + LeftShift + D:
  - The counter showed "DRIFT x / 1.0s" and slip reached 46°.
  - The boost fired 1.00 s after the drift counter started (+10% for 2.0 s), then the 5 s cooldown ran.

## 2026-12-06 — Bug: W + steer = car stuck, then launches on release — FIXED

**Reproduced** (real W/D keys, per-frame log of throttle, gear, RPM, clutch, TCS, ESC, brake, steer, speed, each wheel's tyre speed vs ground speed):
- Bolt Mini (Stock), W + D from a standstill:
  - throttle 1.00, gear 1, clutch engaged (0.65–0.93), RPM 1300–2300, TCS 0–0.10, ESC off, brake 0.
  - The car crept at 2.5–14 km/h.
  - The front-left wheel's tyre turned at about 1 stud/s while it moved over the ground at 3–16, so the wheel was jammed.
- Aurex Zenith (Hyper, AWD), same test: both front wheels jammed (1/12 and 1/11), RPM bogged to about 1150 with the clutch slipping (0.70), and the car was stuck at about 12 km/h.
- Releasing D straightens the wheels and frees them while the throttle is still pinned, which is the "launch".

**Cause:** the car body's collision floor (`Body.Floor`, 4.4 studs wide) sat only 0.1 stud inside the front tyres.
- At full lock (21–30°) a tyre's edge swings about 0.4 stud inward and digs into the floor. Wheel and floor are allowed to collide (default group, no NoCollisionConstraint), so the floor jammed the wheel.
- It appeared after the steering fix because the old BodyGyro steering never reached full lock (it stalled at 7.7°).
- Ruled out:
  - TCS: at most 0.10 while stuck.
  - Clutch: stayed engaged.
  - ESC and brake: both 0.
  - Drift assist: only active while Shift is held.

**Fix** (tools/BuildCars.luau): Floor narrowed to 3.2 studs.
- The worst case is a Handling 10 car (inner wheel at 30.8°), where the tyre reaches 1.77 studs from the centre line. A half-width of 1.6 clears it.
- All 7 CarModels rebuilt.

**Retest after the fix** (real input):

| Test | Result |
|---|---|
| Bolt, W + D from standstill, 3 s, release | 0 → 59 km/h smoothly; coasts on release, no launch |
| Bolt, W + A from standstill | 0 → 55 km/h; 5 of 1008 wheel-frames slipped (brief, inner wheel at full lock) |
| Aurex, W + D from standstill | 0 → 98 km/h; 0 of 1054 jammed wheel-frames |
| Aurex, W + D at 65 km/h, release D then W | holds 67–71 then climbs to 85 in the turn; TCS trims power by at most 0.29 (gentle, not a cut); straightens and keeps accelerating, no launch |
| 0–100 | Aurex 3.23 s (target 3.2); Bolt 7.52 s (target 7.5; the key-press simulator dropped W for part of that run, so the real time is at most this) |
| Steering | full lock about 0.3 s after pressing, back to centre about 0.3 s after release (unchanged) |
| Drift (Kestrel, 100 km/h, W + Shift + D) | slip up to 44°, 1.5 s drift → BOOST +10% for 2 s → 5 s cooldown; grip returns on release |

TCS was not the cause, so its tuning is unchanged.

**Publish the place:** the CarModels live in the place file.

## 2026-12-06 — Phase 1 designer feedback (7 items) — fixed, waiting for retest

**1. Cars drift on their own**
- Cause: A-Chassis `PowerSteeringType "Old"` steers with a world-space BodyGyro. It twists the whole car with no reaction, so W + D at 5–8 km/h spun the car at 300°/s and swung the tail out. Cold tyres (Tires plugin, 22 °C) also cost about 0.29 friction. The road surface doesn't matter (wheel FrictionWeight is 100).
- Fix: `"New"` power steering (AlignOrientation). Tyre wear and temperature are off. Front and rear grip come from Handling, with the rear grippier than the front. Rear grip is lowered (× TuneDriftGrip) only while DRIFT is held.
- Test: full lock at about 90 km/h without drift gave at most 5.4° of slip; at 145 km/h, at most 3°. Holding Shift drops rear grip from 1.85 to 1.11, and it comes back on release.

**2. Steering slippery, too sensitive, delayed**
- Network ownership is fine: all 71 unanchored parts belong to the driver.
- Cause:
  - The BodyGyro (as above) stalled the wheels at 7.7° instead of 26° and overshot to −7° on return.
  - "Auto" steering used a lock of 26° / 28.6°.
- Fix:
  - Manual steering at `16 + 1.2 × Handling` degrees (22–27°).
  - SteerSpeed 0.05 → 0.09 and ReturnSpeed 0.1 → 0.15.
- Test (measured):
  - Input reaches the steering the next frame.
  - Full lock in about 0.3 s.
  - Back to centre in about 0.2 s with no overshoot.
- Drift was rebuilt on top of this. The old BodyGyro was what rotated cars into slides, so DriftController now adds a PD yaw assist while DRIFT is held and you steer (`Config.Drift.DriftTargetSlip/Kp/Kd/MaxYawAccel`).
  - Test, Kestrel at 100 km/h with real W + Shift + D: slip went 5 → 30°, the 1.5 s drift fired the boost (limit 160 → 176 for 2 s), then the cooldown ran.

**3. Spawn float and late entry**
- Cause: A-Chassis `LoadDelay 3` kept the car anchored for 3 s. The spawn sat 3.9 studs up. Initialize waited another 1 s before enabling the seat.
- Fix:
  - LoadDelay 0 and the extra wait removed.
  - VehicleService raycasts down and places the tyres on the ground.
  - The prompt is always shown; if the seat isn't ready yet, the server waits up to 5 s and then seats you.
  - It also ignores a stale SeatPart left over from an interrupted sit.
- Test: the car drops 0.04 studs, unanchors at 0.085 s, and the seat is enabled at 0.10 s. E works at once.

**4. Night look**
- Night lighting:
  - Ambient (125, 122, 150), OutdoorAmbient (135, 132, 165), Brightness 2, ExposureCompensation 1. Roblox dims ambient heavily at night, so exposure does the lifting.
  - Bloom 0.45 / size 20 / threshold 1.4, and Atmosphere density 0.28.
- Signs:
  - Softer 8-colour palette.
  - Dark panels with SurfaceGui words in varied fonts, plus a neon frame.
  - Shapes: panel 50% (a quarter of them big), vertical blade 32%, round 18%.
  - Rooftop billboards on 35% of buildings taller than 110 studs.
  - 8% of signs flicker and 12% slowly cycle colour (LightingController, 20 Hz, at night only).
- Day and night downtown screenshots were taken for approval.

**5. Wider roads** (all widths in `ROAD_WIDTH` in tools/BuildCity.luau)
- Alleys 28, downtown streets 48, residential 48, touge 36, docks 60 (lanes between containers 28), highway 80.
- Kept as before: avenues 90/60, arterials 50, local roads 40, runway 60.
- The city was regenerated with the same layout: 6884 parts, 128 roads, 1410 buildings.
- Runway lights no longer collide.
- Marker check:
  - All 20 DealershipPlots and 31 CarSpawnPoints are on the ground with nothing inside them.
  - Distance from each plot to its nearest neighbour: 1128 min / 1347 average / 1688 max.

**6. Mobile:** the DRIFT button is on the left (x 24, 42% down). A-Chassis steers with the dynamic thumbstick, so there's no fixed control for it to overlap. Checked with the iPhone 13 simulator in landscape.

**7. Per-car stats** (`CarCatalog`: TopSpeed km/h, Acceleration s 0–100, Handling, Braking, Weight kg, DriftAbility)
- `src/shared/CarStats.luau` turns them into tune values.
- VehicleService sets them as attributes, and the patched A-Chassis Tune reads them (tools/BuildCars.luau).
- Cause of all cars feeling the same: turbo torque wasn't scaled, so every car did 0–100 in about 3 s.
- Fix: torque scale = `0.00143 × Weight / Acceleration`.

Measured with real W:

| Car | 0–100 target | measured | top target | measured |
|---|---|---|---|---|
| Bolt Mini | 7.5 | 7.40 | 110 | 108 |
| Pacer Hatch | 7.0 | 6.85 | 110 | 108 |
| Rook Wagon | 8.0 | 7.77 | 110 | 108 |
| Vanta Coupe | 5.5 | 5.38 | 135 | 133 |
| Kestrel GT | 4.5 | 4.48 | 160 | 158 |
| Nyx Spectre | 3.8 | 3.63 | 185 | 182 |
| Aurex Zenith | 3.2 | 3.12 | 210 | 208 |

**Known / open**
- A drift bleeds a lot of speed (about 100 → 35 km/h over a long slide); this may need feel tuning on retest.
- Test harness only: the first E after a server-side teleport is sometimes ignored. Real play (walk up, press E) works.
- The city and CarModels live in the place file, so **publish the place** for these to reach the live game.

**Next step:** designer retest of Phase 1.

## 2026-12-06 — Fix: couldn't get into a spawned car

**Bug (reported by you):** walking into a spawned car never seated you. The driver's seat sits inside the car body's solid floor block, so your character could never touch it. My Phase 1 tests seated the player by script, so they missed it.

**Fixes (VehicleService + Config):**
- Spawned cars get a **"Drive" prompt** at the driver's door (press E on PC, tap on mobile, `Config.Vehicle.EnterRange = 16` studs, no line-of-sight needed). Only the car's owner can use it for now; others will take cars through the steal flow (Phase 3–4). The prompt turns off while the seat is taken or the chassis is still loading.
- **Getting out** (Space / jump) now puts you beside the car's left side, upright, instead of inside the body.
- **Test car placement:** the picker used to spawn the car at your side facing where you look, which could put its nose against a building (it then couldn't drive). It now tries right, left, behind and ahead of you, each facing 4 ways, and uses the first spot with a clear 9 × 34-stud box (car plus room to drive off). If none is clear, it falls back to the old spot.

**Tested with real input** (picker request → real E key → real W/S → real Space): seated on E; drove forward to 42 studs/s and braked/reversed; on exit, landed 6.7 studs to the car's left and the prompt came back.

**Also:** the Rojo server crashed (file-watcher error, `change_processor.rs`). It's restarted, but the Studio plugin must be reconnected (Plugins → Rojo → Connect). This fix was pushed into Studio directly and matches the file in git.

## 2026-12-06 — Phase 1 build + tests — PASSED (tests 1–6); test 7 (human drive) pending

**Verdict:** every automated test (1–6) passed. Test 7 (a human drives and judges the feel) and the two approval points (day/night look, driving/drift feel) are waiting for you.

### What was built
- **City** (`tools/BuildCity.luau`, run in Studio → `Workspace.City`, lives in the place file): 5,808 parts, 138 roads, 1,596 buildings/containers, 1,087 lamps (133 real lights). Land 6,100 × 7,500 studs. Districts: Downtown, Docks, Hills/touge, Residential, Open Lots, Airfield, Highway ring + elevated expressway.
- **A-Chassis 1.7.2** (asset 13999609938, approved) in `ServerStorage.ChassisSource` (scripts there don't run). Loaded with `game:GetObjects`.
- **7 car templates** (`tools/BuildCars.luau` → `ReplicatedStorage.CarModels`, place file): greybox body per car, neon head/tail lights and a rarity-coloured underglow (tagged `Headlight`). The builder patches each car's A-Chassis Tune:
  - reads `TuneSpeedLimit`, `TuneWeight`, `TuneTorqueScale` attributes, which VehicleService sets from CarCatalog on spawn (CarCatalog stays the only source of car numbers);
  - clutch key moved off LeftShift (drift key) to C, mouse-mode handbrake to X;
  - `AutoShiftVers = "Old"`: W/S shift into Drive/Reverse from a stop (stock "New" needs an E press first);
  - `Stall = false` (stock tune stalls and players have no ignition key);
  - speed-sensitive steering: `SteerDecay` 260 → 160 km/h, `MinSteer` 25 → 20% (stock is twitchy at speed).
- **CarCatalog weights** changed to kg (A-Chassis units): 1,150–1,500.
- **DriftController** (`src/client/Controllers/DriftController.luau`): LeftShift / gamepad B / own on-screen DRIFT button on touch screens. Holding drift lowers rear grip (Tires plugin `RMaxFriction`). DriftLogic times the boost: raises the A-Chassis speed limit +10% and pushes the car forward (`BoostAccel`) for 2 s, then 5 s cooldown. Drift assist: past 40° slip a yaw torque pulls the slide back and damps spinning (forgiving on PC and mobile). HUD label shows drift time / boost / cooldown. On touch screens it hides A-Chassis's big gauges and shows a small km/h readout.
- **Config.Drift** additions: `MaxSlipAngle = 70` (above it is a spin, not a drift), `RearGripMultiplier` 0.45 → 0.6, `BoostAccel = 30`, `AssistSlipAngle = 40`, `AssistStrength = 1`.
- **Night look** retuned in playtest (darker, less haze, more bloom) so the neon carries the scene.
- **TestCarPicker** hides while you're driving (it covered the touch steering buttons).
- `tools/TestDriftLogic.luau`: self-check for the boost timing rules.
- Streaming settings applied in Studio too (target 2,048, min 512, Opportunistic, PauseOutsideLoadedArea).

### Test results
1. **Build and map: PASS.** `rojo build` OK. 20 plots (Airfield 3, Docks 3, Downtown 2, Hills 2, OpenLots 5, Residential 5), nearest-neighbour distance min 1,155 / avg 1,383 / max 1,836 studs. 31 spawn points, at least 4 per district (Downtown 6 incl. 2 alleys, Docks 5 incl. 2 container lanes, Airfield 4, Highway 4, Hills 4, OpenLots 4, Residential 4).
2. **Cars: PASS.** All 7 spawn with correct `CarId`, `OwnerUserId`, `Rarity`, `State=Parked`, `InChase=false`, Atomic streaming, Tune values. Top speed on the airfield straight (holding W):

| Car | Rarity | Target (studs/s) | Measured | 0–100 |
|---|---|---|---|---|
| Bolt Mini | Stock | 110 | 109.0 | 3.0 s |
| Pacer Hatch | Stock | 110 | 109.0 | 3.0 s |
| Rook Wagon | Stock | 110 | 109.0 | 4.0 s |
| Vanta Coupe | Street | 135 | 133.9 | 3.0 s |
| Kestrel GT | Sport | 160 | 158.8 | 3.0 s |
| Nyx Spectre | Super | 185 | 183.7 | 3.0 s |
| Aurex Zenith | Hyper | 210 | 208.6 | ~2.5 s (0–200 in 9 s) |

   Hyper crossing time at the measured 208.6 studs/s: ~41 s long axis, ~33 s short axis (unchanged from the plan). Note: 0–100 is about the same for every car (grip-limited), so rarity shows in top speed, not launch. Can be revisited in Phase 9 (tuning).
3. **Drift: PASS.**
   - LeftShift via real Studio key input: rear grip 2.0 → 1.2 while held, back to 2.0 on release. Real-key drift (W, Shift + D at ~125 studs/s): drift time counted, boost started at 1.5 s, lasted 2.0 s, cooldown 5 s.
   - Boost at top speed (Kestrel GT): 158.8 → 175.9 studs/s within 0.6 s (+10% target 176), held for 2 s, back to 159 after.
   - Touch DRIFT button on a simulated Samsung Galaxy A06: press → grip 1.2 and label responds; release → grip 2.0.
   - `TestDriftLogic`: all checks passed (no boost before 1.5 s, boost lasts 2 s, nothing during cooldown, spin above 70° doesn't count, releasing resets).
   - Tuning history: at first (0.45 grip, stock steering) a steering input at speed spun the car past 150°; fixed with gentler high-speed steering, 0.6 grip and the drift assist. With full lock held the car now holds a steady 55–64° drift.
4. **Day/night: PASS.** Shortened cycle crosses into night on its own (18.4 → 18.5 in 5.5 s with the 20-minute day). At night all 660 neon signs, 758 streetlights and 40 car lights (in streaming range) turn Neon, all 149 real lights enable; by day all off. Screenshots taken downtown day and night. **Your approval needed on the look.**
5. **Mobile: PASS (simulated).** Samsung Galaxy A06 (800×360) in Studio's device simulator: A-Chassis's own touch controls (steer, throttle, brake) plus our DRIFT button; gauges hidden, speed readout shown. Hyper flat out on the highway: 57–61 FPS (on this PC's hardware, so a real low-end phone will be slower). Streaming: client had 1,590 parts loaded vs ~5,800 in the city. Memory readings in Studio include Studio itself, so they aren't phone numbers. **A real-phone test is still worth doing.**
6. **Replace rule: PASS.** Normal car replaced; Hot car kept when a new car spawns; InChase car kept; `Despawn()` refuses both; a normal active car despawns fine.
7. **Human drive: PENDING.** Please drive (PC and phone) and judge the feel. Known thing to check: on a phone the DRIFT button and throttle are both on the right thumb.

### Incidents
- The first generator run froze Studio (picker loop bug, fixed before this run). Studio restarted.
- The MCP `insert_asset` call failed ("Allow Loading Third Party Assets" is off) **and rolled back my previous edits** (the city and the streaming settings). Rebuilt the city (same seed, same layout) and reapplied the settings. A-Chassis was then loaded with `game:GetObjects` instead.

### For the friend
The city, car models and A-Chassis source live in the **place file** (Team Create), not in git. Git has the generators: `tools/BuildCity.luau` and `tools/BuildCars.luau` rebuild them (Rojo syncs `tools/` to `ServerStorage.Tools`; require a clone in edit mode).

### Next
Your drive test + approval of the night look and drift feel; then Phase 2 (dealerships + beginner cars, removes TestCarPicker).

## 2026-12-06 — Phase 1 plan (revised v2) — APPROVED, building

**Changes approved in v2 (these override the sections below where they differ):**
- **Map size: about 6,000 × 7,500 studs (X × Z), centred on (0, 0).** Car top speeds unchanged.
  - Neon Downtown about 2,000 × 2,000 in the centre, still with tight streets and alleys.
  - Docks, Hills/touge, Residential, Open Lots and the Highway ring all still present, scaled down.
  - Airfield Straight 3,000 studs.
  - 20 DealershipPlot spots spread across districts, roughly 1,500 studs apart.
  - About 30 CarSpawnPoint markers, at least 3 per district.
- **Crossing times** (long axis, Z = 7,500 studs; the road route is about 15% longer, so about 8,625 studs):

| Rarity | Top speed | Long axis (~8,625 road studs) | Short axis (~6,900 road studs) |
|---|---|---|---|
| Stock | 110 sps | ~78 s | ~63 s |
| Street | 135 sps | ~64 s | ~51 s |
| Sport | 160 sps | ~54 s | ~43 s |
| Super | 185 sps | ~47 s | ~37 s |
| Hyper | 210 sps | ~41 s | ~33 s |

- **Config changes:** `Spawn.DespawnAfter = 120`, `Spawn.IntervalMin = 75`, `Spawn.IntervalMax = 105`, new `Spawn.MaxActiveSpawns = 2` (up to two world spawns at once; Phase 3), `Chase.ZoneRadius = 800`.
- **Streaming review for the smaller map:** settings stay the same (target 2,048, min 512, Opportunistic, PauseOutsideLoadedArea, cars Atomic). They now live in `default.project.json`, so they're versioned. A 2,048 radius covers roughly a third of the map, which is fine on mobile. The one change: the 800-stud chase zone is now **bigger than the 512 min radius**, so a chaser at the edge of the zone may not have the stolen car loaded. That's what the Phase 5 note below covers.
- **Phase 5 note:** chasers must track the stolen car through **server-replicated position data** (an attribute or remote updated by the server), not by finding the car model on the client, because the model can stream out.
- **A-Chassis:** scanned before inserting; waiting for approval (see the build log below).
- Everything else (districts, neon, day-night, drift boost, replace rule, tests) stays as planned below.

### Original v1 plan (for reference; v2 changes above win)

**Done when:** a player can spawn any test car, drive across the city's districts, drift for a boost on PC and mobile, and see the city change from day to night. All of it streams smoothly on a simulated phone.

### 1. Map size
Top speeds per rarity (studs per second, stored in CarCatalog):

| Rarity | Top speed | Time to cross the map at top speed |
|---|---|---|
| Stock | 110 sps | ~2 min 50 s |
| Street | 135 sps | ~2 min 20 s |
| Sport | 160 sps | ~2 min |
| Super | 185 sps | ~1 min 45 s |
| Hyper | 210 sps | ~1 min 30 s |

- Hyper: 210 sps × 90 s = 18,900 studs of road. Roads are about 15% longer than a straight line, so the map is about **16,000 × 16,000 studs**, centred on (0, 0) (everything within ±8,000, so physics stays stable).
- Trade-off: that's big for 20 players (dealerships about 3,500 studs apart). If playtests feel empty, lower Hyper's top speed rather than rebuild the map. For example, 160 sps gives a map of about 12,500 × 12,500.

### 2. City layout: districts (neon night city, Tokyo street-racing vibe)

| District | Where | Feel | Roads |
|---|---|---|---|
| Neon Downtown | Centre, ~4,000 × 4,000 | Tall towers, the most neon and signs | Tight 30-stud streets, 14-stud alleys for losing chasers |
| Docks / Industrial | East coast | Warehouses, container rows, cranes, dim lights | Wide 50-stud roads, container mazes |
| Hills / Touge pass | North-west | Winding mountain road with switchbacks and drops, few lights | One 24-stud winding two-lane road |
| Residential | South-west | Low houses, quieter | 36-stud streets |
| Open Lots / Meet Spot | North | Big car parks for car meets and spawns | Open tarmac |
| Airfield Straight | South | A 4,000-stud dead-straight road for racing later | 60 studs wide |
| Highway | Ring around the city, plus an elevated expressway through downtown | Fast chases | 80 studs wide, on/off ramps into every district |

- **Neon signs** (tagged `NeonSign`) go on building fronts: densest downtown and in alleys, a few at the docks and lots, none in the hills.
- **Streetlights** (tagged `StreetLight`): about every 150 studs on main roads and the highway, every 80 studs downtown, sparse on the touge.
- Both are greybox parts for now; real art comes in Phase 12.

### 3. Dealerships and spawn points
- 20 `DealershipPlot` spots spread across districts, each 2,500–4,000 studs from its nearest neighbour: roughly 4 downtown, 3 docks, 2 hills, 4 residential, 3 lots, 2 airfield side, 2 along the highway. A distance report will show none is stuck far from everything.
- About 36 `CarSpawnPoint` markers, at least 4 per district, mixing alleys and wide roads.

### 4. StreamingEnabled (big map on mobile)

| Setting | Value | Why |
|---|---|---|
| StreamingEnabled | on | Required for this map size |
| StreamingTargetRadius | 2,048 studs | At 210 sps you cover about 2,000 studs in 10 s |
| StreamingMinRadius | 512 studs | The 400-stud chase zone always stays loaded |
| StreamOutBehavior | Opportunistic | Frees memory on phones |
| StreamingIntegrityMode | PauseOutsideLoadedArea | Brief pause instead of driving into the void |
| Car models | ModelStreamingMode = Atomic | A car always streams in whole |

Rule for all client code: use WaitForChild and CollectionService "added" signals; never assume a part already exists on the client. The server always has the whole map.

### 5. Day-night cycle
- **LightingService (server)** advances `Lighting.ClockTime` and sets an `IsNight` attribute.
- **LightingController (client)** switches the tagged lights on each device:
  - Night: neon signs, streetlights and car headlights on; purple-blue fog and more saturated colours.
  - Day: normal sun, lights off.
- For phone performance, signs and lamp heads use the glowing Neon material. Real light sources only downtown and on headlights, with shadows off.
- New Config values: `DayNight = { CycleMinutes = 20, NightStart = 18.5, NightEnd = 6.0 }`.

### 6. Driving feel (semi-realistic, forgiving)
- A-Chassis tuning per car: weight goes up with rarity, strong brakes, ABS and traction control on, speed-sensitive steering.
- Mobile: check what this A-Chassis version offers on touchscreens. If it's weak, add on-screen throttle, brake and steering controls.

### 7. Drift and boost
- `DriftController` uses ContextActionService: Left Shift on PC, an on-screen button on mobile, B on gamepad.
- Holding drift lowers rear tyre grip. It counts as drifting only while speed is at least `MinSpeed` and the slide angle is at least `MinSlipAngle`.
- After `MinDriftTime` (1.5 s) of drifting: top speed +`BoostPercent` (10%) for `BoostDuration` (2 s), then `BoostCooldown` (5 s). A small indicator shows boost and cooldown.
- New Config values: `Drift = { MinDriftTime = 1.5, BoostPercent = 0.10, BoostDuration = 2, BoostCooldown = 5, MinSlipAngle = 15, MinSpeed = 30 }`.
- The boost runs on the driver's device. Server-side speed checks against cheating come in the Phase 12 anti-exploit review.

### 8. VehicleService: replace rule
- Each player has at most one active, safe car. A new spawn despawns the old one only if its `State` isn't `Hot` and `InChase` isn't true; otherwise the old car stays.
- `Despawn()` itself refuses to remove a Hot or in-chase car.
- From Phase 4, a stolen car is taken off the owner's active-car slot entirely.

### 9. Build approach
- **A-Chassis:** search the Creator Store, show the asset, scan every script for `require(<number>)`, `loadstring`, `getfenv`/`setfenv`, obfuscated text and HttpService. Nothing is inserted without approval.
- **City generator:** `tools/build_city.luau` in the repo, run through the Studio MCP; output under `Workspace.City` in the place file (about 8,000–10,000 parts).
- **New code:**
  - `src/shared/Remotes.luau`
  - `src/server/Services/VehicleService.luau`, `LightingService.luau`
  - `src/client/Controllers/DriftController.luau`, `LightingController.luau`, a temporary `TestCarPicker`, mobile controls if needed
  - Config additions; car stats (top speed, weight) in CarCatalog

### 10. Tests
1. `rojo build` passes; map size, plot spacing and spawn-point counts check out.
2. All 7 cars spawn with the right attributes. Measure each car's top speed on the airfield straight against CarCatalog, and work out the Hyper crossing time.
3. Drift: grip drops, boost starts after 1.5 s, lasts 2 s, then 5 s cooldown. Test with PC keys and the mobile touch button.
4. Day-night: shortened cycle; day vs night screenshots downtown.
5. Mobile: phone device simulator, memory and frame rate at top speed on the highway.
6. Replace rule: set a car to Hot, spawn again, both cars exist.
7. A human drives it to judge the feel.

**Approval points:** the A-Chassis asset, the day/night look, and the driving/drift feel.

## 2026-12-06 — Review fixes before Phase 1 — DONE

- Added `src/client/Main.client.luau`: client controller loader (mirrors Main.server; loads ModuleScripts in a `Controllers` folder if it exists). Fresh clones now have `src/client`; verified a fresh clone builds with `rojo build`.
- CarCatalog: added Hyper placeholder `AurexZenith` (Aurex Zenith, $180,000). Every rarity in `Config.RarityWeights` now has at least one car (checked in playtest).
- DataService: Studio uses store `PlayerData_Studio`; live servers use `PlayerData_v1`. Studio tests never touch live data. (The Phase 0 1234 test wrote to `PlayerData_v1` from Studio, then reset to 1000.)
- DataService: comment that all cash changes must go through `AddCash` so leaderstats stays in sync.
- Removed the UTF-8 BOM from `.gitignore`.
- Deleted the leftover `StarterPlayer.StarterPlayerScripts.Client` LocalScript (source: `print("[car game] client synced via Rojo")`).
- `rbxassetid://203785492` is a Creator Store **sound**, "Pop Close Sound" by Zyleak. Nothing in the place references it (edit DataModel, server or client at runtime). The warning also fires in edit mode with no playtest running → most likely a Studio plugin loading the sound as an image. Not part of the game; left alone.
- Playtest: data loads (Cash 1000, leaderstats in sync), ProfileStore says data will be saved, no errors.

## 2026-12-06 — Phase 0 retest — PASSED

- Studio API access turned on. Log: `[ProfileStore]: Roblox API services available - data will be saved`.
- Start: Cash = 1000 → set to 1234 via `DataService.AddCash` → stopped playtest → started again → loaded Cash = 1234. No errors in logs.
- Test data reset back to 1000 afterwards.
- Project pushed to GitHub so a second developer can work on it.
- **Next step:** Phase 1 (city greybox + driving).

## 2026-12-06 — Phase 0 (Foundations) — FAILED (blocked: Studio API access off)

**Built**
- Rojo 7.7.1 pinned in `rokit.toml`; `default.project.json` maps `src/server` → ServerScriptService, `src/packages` → ServerScriptService.Packages, `src/shared` → ReplicatedStorage.Shared, `src/client` → StarterPlayerScripts (all with `$ignoreUnknownInstances`, so Rojo won't delete place content it doesn't manage).
- `src/shared/Config.luau` — design doc §15 values.
- `src/shared/CarCatalog.luau` — 6 fictional placeholder cars (3 beginner Stock: BoltMini, PacerHatch, RookWagon; VantaCoupe Street; KestrelGT Sport; NyxSpectre Super).
- `src/packages/ProfileStore.luau` — MadStudioRoblox/ProfileStore @ 45c9847.
- `src/server/Services/DataService.luau` — ProfileStore session per player (store `PlayerData_v1`, §16 schema template), kick on load failure, `GetData`, `AddCash`, Cash in leaderstats.
- `src/server/Main.server.luau` — service loader (Init all, then Start all).
- `.gitignore`, `git init`, design doc copied in.

**Studio changes**
- Deleted leftover `ReplicatedStorage.Shared` ModuleScript (source: `return {}`) — it shadowed the Shared folder and broke requires.
- Deleted leftover `ServerScriptService.Server` Script (source: `print("[car game] server synced via Rojo")`).

**Test results**
- `rojo build` — OK.
- Playtest: player starts with Cash = 1000 (leaderstats and profile data) — OK.
- Save/rejoin test — NOT RUN. Log: `StudioAccessToApisNotAllowed ... [ProfileStore]: Roblox API services unavailable - data will not be saved`. ProfileStore fell back to mock data.

**Bugs fixed**
- ProfileStore first download (PowerShell redirect) added a UTF-8 BOM → parse error U+FEFF. Re-downloaded via bash; all source files verified BOM-free.

**Known / open**
- Leftover `StarterPlayer.StarterPlayerScripts.Client` LocalScript (prints "[car game] client synced via Rojo") still in the place; not deleted (not approved yet).
- Repeated warning `rbxassetid://203785492 ... Asset type does not match` comes from something already in the place, not from our code.

**Next step**
- Turn on Game Settings → Security → Enable Studio Access to API Services (place must be published), then rerun: start → Cash 1000 → set 1234 → stop → start → Cash 1234. Then Phase 1.

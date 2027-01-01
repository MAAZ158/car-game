Task: driving-23
Branch: driving-hold (exists on origin)
Status: READY

# Day and night sky, black cars, stopping on slopes: into the online game

For the friend's PC. The owner tested and approved all of it on his laptop (1 Jan): both skies ("great"), the black paint, the car that stops in reverse and stays on a slope ("perfect"). `driving-hold` = your version from driving-16 plus these. **Final: how the skies, the black paint, steering, drift and braking look and feel.** Fix faults only.

## 1. Before
Ask your user: is the map task finished and saved, and nothing running? Place CarGame_MapV2 (101347881120570) only; **STOP if `PlaceId == 118121598057756`**. Pull `driving-hold`, `servePlaceIds` for this place only, `TestSave` on (local, never committed). Backup `<date>_driving-23_before`. Rojo must bring only the changes in `src/`: check its list before you accept, the map and `MapV2Client` stay as they are.

## 2. Pictures (ask your user: 9, same account as always)
The owner's ids don't load here. Upload, then the **image** ids into `LookAssets` (replace the old night ids):

| Key | Picture in `Assets/Look/` |
|---|---|
| `DaySkySide`, `DaySkySide2`, `DaySkyUp`, `DaySkyDown` | `SkyTest/Day_Side1`, `Day_Side2`, `Day_Up`, `Day_Down` |
| `NightSkySide`, `NightSkySide2`, `NightSkyUp`, `NightSkyDown` | `SkyTest/Midnight_Side1_B`, `Midnight_Side2_B`, `Midnight_Up90_B`, `Midnight_Down_B` |
| `Petal` | `Petal.png` |

Only these files: `_A` and `Midnight_Up_B` without 90 are the wrong ones. All four day keys must be filled, or the old day sky stays.

## 3. Check in Play
| Check | Target |
|---|---|
| Both skies, all edges | No seam, nothing blank; like `SkyTest/Target_Day_Ingame.jpg` and `Target.jpg` |
| 16:54, 18:30, 6:00, 7:18 (`LightingService.SetClock`) | Golden light fades in, no flash |
| With the new map: far trees, mountain road, lake, by day and night | No black or white trees, nothing glares, haze fits the horizon |
| World spawn | Thin circle on the ground, **no blue tint** inside the zone. It was online until now |
| Midnight car at night | Black, shape visible; another paint and back: right colour |
| Reverse, let S go; stop on the Touge near (3460, 705, -3790), nose up and down | About 1 s; stays. All 20 car templates have `_Tune.CoastBrake` in their Drive script |
| fps | Day and night against before, levels 21 and 3, three times alternating. More than 5 % lost: say what costs it |

## 4. Two players (not tested by anyone yet)
- Hit a car whose driver stands still on the flat and on a slope: it is pushed away, nobody is stuck or launched.
- A chase ram at about 100 counts once, also against a car that stands; standing and pulling away on a slope counts as none.
- Drift, let Shift go: goes on where the nose points, as before.
- An empty car on a slope stays when the other drives past; a crash still pushes it.
- The other player sees the black paint and the circle the same way.

## 5. Publish
Tell your user the result. On his yes publish 101347881120570 (`TestSave` as he decided in `driving-12`), then close the old servers. iPad: day, evening, night, slope, reverse with the touch buttons (let go of the brake button: it must stop too), fps. If it's bad there, ask him, then go back to the version from before.

At most 75 minutes.

## Report
A line per check, fps, pictures of day, evening and night from the online place in `Assets/Previews/<date>_sky_online/`. `PROGRESS.md`, commit with `[task driving-23]`, push `driving-hold`. It is then the newest version.

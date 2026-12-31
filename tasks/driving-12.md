Task: driving-12
Branch: driving-release (exists on origin)
Status: READY

# The new driving and look into the online test place, then publish it

For the friend's PC. Owner, 31 Dec, after testing on his laptop: "make all these changes in the real game now", and asked which one: the map his friend is working on, with all the new cars. That is **CarGame_MapV2 (101347881120570)**. **STOP if `PlaceId == 118121598057756`:** the old live game is not part of this.

`driving-release` = the version now online (`cars-hyper`) plus the new look, headlight switch, showcase camera, deeper paint. Compiled; on the owner's laptop only partly run.

## 1. Before
Ask your user: is the bamboo forest saved, no map task running? Pull `driving-release`, `servePlaceIds` for this place only, `TestSave` on locally (never committed). Backup of scripts, `CarModels` and the `Lighting` settings as `<date>_driving-12_before`.

## 2. Pictures (ask your user: 14 small ones, same account as always)
The ids in `LookAssets` belong to the owner's own account and probably won't load in this place. Upload the PNGs of `Assets/Look/` again and fill in the **image** ids: `Paint_Rough` (new version), `Paint_Metal`, `Paint_Flake`, `Metal`, `Car_Shadow`, `Tyre_Smoke`, `Skid_Mark`, `Rim_Blur`, `Speed_Streaks`, `Light_Shaft`, `Glow`, `Sky_Side`, `Sky_Up`, `Sky_Down`. Commit `LookAssets`.

## 3. Place
- Serve the branch. Run `tools/GlossPaint.luau` in edit mode: **20** cars, none with 0 painted parts.
- `Lighting.LightingStyle` = Realistic (the owner tested his copy with it). Note the old value.

## 4. Fix: rolling out is too long (owner's finding)
Measured: `Config.Handling.Coast` pushes the body, but A-Chassis's wheel motors cancel it above 20 studs/s (139 to standing in 4.8 s with and without). So brake through the chassis: in `BuildCars`, patch the Drive script the way the reverse fix is done, so that with **no throttle, no brake, rolling forward** it brakes lightly by itself (start at 20 % of full brake), but not while DRIFT is held, in a drift, its exit or a boost (`DriftController` can set a flag on the car's tune, as it does with `ESCThreshold`).
**Target:** 140 studs/s to standing in 3 to 3.5 s, 70 in about 2 s, no jerk, no locked wheels, own and other players' brake lights stay dark. Make the same change in the 20 cars of the place instead of rebuilding them. Drift, exit and steering exactly as before. At most 20 minutes; if it doesn't work, leave it out and report why.

## 5. Playtest (20 minutes), only what could break the game
| Check | Target |
|---|---|
| Spawn, drive, brake, reverse, drift, boost, garage in and out, repaint | Works; Output clean |
| Headlights | Off at spawn; L, the button, gamepad, phone emulator; button overlaps nothing |
| Showcase camera | 8 s still, then W: swings back smoothly, no jump, driving at once |
| Night and day | New sky; streets readable, nothing blinding; colours rich, not glowing; day sky comes back |
| Smoke, skid marks, rims, flames, shadow | Visible, no error |
| Spawn zone of a world car | No blue flood, still faintly visible |
| Two players | Headlights seen by the other; a ram in a chase counts once |
| Frame rate at night in the city, driving | Realistic against Soft; and at graphics quality 3 |

World-spawned cars vanished after 1 to 5 minutes on the laptop: say whether that happens here too, and which script removes them. Don't fix it now.

**If something is broken, fix it or switch only that part off** (empty id, or setting default `false`). If Realistic costs more than 10 fps, go back to Soft and say so.

## 6. Publish
Tell your user the result and get his yes. Then `TestSave` off, save, publish 101347881120570 only. He drives on the iPad for 5 minutes: spawn, drive at night, drift, lights button. If it's bad there, ask him, then go back to the version from before (Version history) and report.

## Report
A line per check, old and new rolling-out times, fps, what is switched off, in `PROGRESS.md`; commit with `[task driving-12]`, push `driving-release`. **Then nothing else:** no merge into `main` or `driving`, no other place.

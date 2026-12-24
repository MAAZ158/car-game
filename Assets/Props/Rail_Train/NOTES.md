# Rail_Train
City train for `Rail_Track`, after Maaz's picture: silver, with our own artwork (cherry blossoms, waves, ribbons, sun, mountain), digital screens and light lines. Invented design, no brand or logo. Look approved by Maaz on 2026-12-25.
| Variant | What | Studs | Triangles |
|---|---|---|---|
| V1 | end car with cab, front -Y | 9.9 x 57.1 x 12.9 | 1,486 of 1,500 |
| V2 | middle car, the same at both ends | 9.9 x 57.1 x 12.9 | 1,326 of 1,500 |

- **Building a train:** cars stand 57.14 studs (16.0 m) apart, middle to middle: V1, any number of V2, then V1 turned half round.
- **On the track:** z 0 is the top of the rails. On a deck piece (`Rail_Track_V1`) that is 5.18 studs above its pivot, tracks at x -6.43 and 6.43 studs. The door sills are level with the platform, the overhead wires stay free. Checked in Blender only. Bends: the cars are stiff and 57 studs long, so check the gap to the walls and platform.
- **Parts:** `Body` (collision box), `Art` (the artwork), `Screen` (digital screens), `Windows` (neon, warm), `Lamps` (neon: headlights, door lamps), `TailLamps` (neon, red), `Neon_A` pink (roof edge, windscreen frame), `Neon_B` turquoise (foot of the walls, front), `Neon_C` purple (beside the doors).
- **Words on the screens,** ordinary words only: 各駅停車 local train, 次の駅 next station, 次は3番駅 到着 next station 3 arriving, 天気 晴れ / くもり weather sunny / cloudy, 駅番号 station number; 桜 on the artwork means cherry blossom. They are pictures and don't change. `art.py` draws them and the artwork (Pillow, Yu Gothic); `build.py` reads `screens.png` and `livery.png`.

## To set up in Roblox
- **Glow at night** (not in `studio.json`): in the `SurfaceAppearance` of `Art` and `Screen` set `EmissiveMaskContent` to `Rail_Train_Art_Emissive.png` and `Rail_Train_Screen_Emissive.png`. The mask has to be set in Studio; a script can change `EmissiveStrength`: 0 by day, about 1 at night for `Art`. `Screen` can stay on. Not tested, adjust the strength by eye.
- **RGB:** give `Neon_A`, `Neon_B` and `Neon_C` the tag `NeonSign` and the attributes `NeonColor` and `NeonEffect` = `"Cycle"` as in `Neon_Strip/NOTES.md`. Each part cycles by itself, also from car to car. Every one is updated 20 times a second, so for many trains leave out `NeonEffect` on some.
- **Headlights and tail lights** are on together in the model: hide `TailLamps` on the first car and make `Lamps` red or dark on the last one.
- **Moving:** the parts are separate meshes. Weld them to `Body` or move the whole model; the wheels don't turn.

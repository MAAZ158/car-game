# Asset pipeline progress (branch `asset-pipeline`)

Newest first. Routine (CLAUDE.md → "Asset pipeline"): after every step add an entry here, save previews to
`Assets/Previews/<date>_<step>/`, then commit and push to `asset-pipeline`.

## 2027-01-02 — Shinbaya overhaul part 3: street life (branch `map-v2`, place CarGame_MapV2). **For the map Claude: notes at the end.** Publish open
- The place was saved at 13:47 UTC, after part 2.
- **`ImportClutterKit`:** 40 of 40; wrong: nothing. 1 model and 4 pictures uploaded, image ids used, nothing blocked by the review.
- **`BuildShinbayaClutter`, whole line:** "Bags 127, Bikes 286, Bins 132, Board 343, Cabinet 124, Crates 261, Flag 201, House 203, Lantern 374, Lanterns 41, Plants 380, Pole 690, Railing 507, Sign 118, Signal 30, Steam 20, Wires 552; lamps made warmer 308; left out: Bags: no ground 2, Bags: uneven ground 10, Bikes: no ground 5, Bikes: uneven ground 32, Bins: no ground 1, Bins: uneven ground 4, Board: no ground 3, Board: uneven ground 14, Cabinet: uneven ground 8, Crates: no ground 4, Crates: uneven ground 11, Flag: no ground 1, Flag: uneven ground 11, House: no ground 2, Lantern: no ground 3, Plants: no ground 3, Plants: uneven ground 28, Pole: no ground 3, Pole: something in the way 5, Railing: something in the way 61, Railing: uneven ground 17, Signal: something in the way 2, Wires: a pole is missing 9".
- **`UNDO`** run once on the full build: folder gone, colour and brightness of all 312 lights give the same checksum as before; then built again.
- **Previews:** `Assets/Previews/2027-01-02_shinbaya-clutter/`, taken in the background; 01, 02, 04, 05 without (top) and with (bottom) the new layer.

| Changed | Why |
|---|---|
| A blocked pole goes half a stud back, away from the road | 145 of 698 poles (21 %) and with them 152 wires were missing: 141 stood 0.3 too close behind a guard rail. Now 8 poles and 9 wires are missing |
| Railings follow the slope | they are 23 long and hung up to 1.8 over the ground at one end |
| Small things step off a doorstep towards the road, or stay out if the ground differs by more than 0.5 | corners floated or sank in by up to 1.4 |
| `ImportClutterKit`: lanterns have `EmissiveTint` 205, 160, 112 | the white ones burnt out like lamps |
| `Data/shinbaya_clutter.json`: 3 lines taken out (4,633 → 4,630) | they went through the ring's ramps: `Wires` 1705, 993 to 1713, 920; `House` at 1705, 993 and at 1700, 1236 |

| Test | Result |
|---|---|
| Railway, ring, ramps, lanes | nothing in the train's way or through a deck; two signals (1758, 2092 and 1754, 2095) stand under a rail beam and were left out |
| Railings left out (61) | there is a guard rail already |
| Wires | end at the insulators, hang over the road side; 53 pass close to a street lamp (by their outline) |
| Lanterns, boards, flags | lanterns outside the wall, readable, backs to the wall |
| Signals, 45 s at 2003, 1320 | green 15, amber 3, all red 2, then the other street; front to the driver, arm over their own side |
| What collides | 690 pole shafts, 30 signal shafts, nothing else |
| 60 and 150: five streets, L20, six lit alleys, two crossings | 28 of 28 through, nothing catches, biggest jolt 1.1. Two starts had landed on the elevated railway and were repeated from road level. Driven in the middle of the road |
| Script time of `TokyoNight` | by day too small to show, dusk and night under 0.01 ms per frame, 60 fps in the background |

| Draw calls / triangles, without → with the layer, same playtest, full graphics | Night | Day |
|---|---|---|
| Lane 39 | 149 / 80k → 177 / 103k | 149 / 80k → 177 / 103k |
| `sb_006` | 314 / 275k → 321 / 276k | 311 / 275k → 318 / 276k |
| Scramble | 638 / 791k → 646 / 793k | 638 / 791k → 646 / 794k |
| Parts of the layer within 400 | Lane 39 429, `sb_006` 223, scramble 123 | same |
| Memory of pictures | 171 MB | 171 MB |

**28 more in Lane 39, the limit was 60:** `FAR` stays as it was. Measured by switching the layer off and on; the warmer lamps stayed in both.

- **The ten points:** 1 changed: 40 meshes, one surface. 2 changed: colour, roughness, metalness. 3 changed: dirt in the materials. 4 a little: things stand in front of walls and make depth. 5 to 8 unchanged, nothing of it in this task. 9 changed: thin steam. 10 changed: the travelling lights also stand at lantern rows and lamps on poles, lamps warmer and a quarter weaker.
- **Order for later:** part 1, part 2, then `BuildShinbayaClutter`.
- **For the map Claude:** (1) the lights of the lantern rows mirror as a bright spot in the glossy windows of the pubs, for example at 1419, 727 from the road; it is a reflection, no lamp in the wall. If the owner minds: lower that light, or a rougher glass in `Tokyo_Lit_Rough`. (2) The old signals at the scramble still show red, amber and green at once; the new ones work. (3) At the crossing 2003, 1320 a pillar of the ring hides a signal from some places.
- **Backups:** `2027-01-02_ShinbayaClutter_before.rbxm`, `_after.rbxm`.
- **Open: needs Studio in front:** fps, steam and flicker while moving. **Open:** save by hand, publish, iPad and laptop.
- **Next:** this was the last part of the overhaul.

## 2027-01-02: Shinbaya overhaul part 3 prepared, street life (map Claude, not built yet)
- **Done:** `Clutter_Kit` on `props` (40 meshes, one surface), `Data/shinbaya_clutter.json` (4,633 places), `ImportClutterKit`, `BuildShinbayaClutter` (TRIAL, UNDO), `TokyoNight`: signals that change, steam near the camera.
- **Tested outside Studio:** placement without overlaps; the script with all places against a mock: every wire ends at a pole, `UNDO` works. Signals and steam only compiled, not run.
- **Previews:** `Assets/Previews/2027-01-02_shinbaya-clutter-plan/`, Blender, not Roblox.
- **Next:** `Assets/City/Map/Docs/NEXT.md`.

## 2027-01-02 — Shinbaya overhaul part 2: roads and pavements (branch `map-v2`, place CarGame_MapV2). **For the map Claude: notes at the end.** Publish open
- **`ImportStreetKit`:** 25 of 25 sheets; wrong: nothing. 1 model and 10 pictures uploaded, image ids used, nothing blocked by the review.
- **`FinishShinbayaStreets`, whole line:** "Arrow 12, Dash 673, Edge 5612, Grate 467, Long 1384, Short 769, Speed 320, Tactile 2445, Tomare 114; pavement pieces 8660; calmer windows 28; left out: Arrow: not flat 1, Edge: not flat or no road 312, Long: no road 5, Long: not flat 117, Short: no road 2, Short: not flat 30, Speed: no road 1, Speed: not flat 4, Tomare: not flat 10".
- Left out of the 3,210 places: 170, about 5 %. Edge lines: 312 of 5,924, also 5 %.
- **`UNDO`** run once: a checksum over every colour, material and neon colour is the same as before; then built again.
- **Previews:** `Assets/Previews/2027-01-02_shinbaya-streets/`, taken in the background; 01 to 05 before (top) and after (bottom).

| Changed in the scripts | Why |
|---|---|
| `FinishShinbayaStreets`: `road()` also sees `City.Expressway`, asked only from 4 above the ground | at the junctions the road on top is a `RoadStrip` of that folder, up to 0.1 higher: the front half of every 止まれ near a junction lay under the road. The deck above isn't touched |
| `ImportStreetKit`: wear sheets have `Transparency` 0.02 | at exactly 0 Roblox cuts the picture off at half see-through: hard black tyre lanes, holes in the paint |
| `TokyoNight`: wet only if a variant with the override's name exists | without an override Roblox answers "Pavement", not "": the pavers thought it always rained and never showed |
| `bed`: 15 points, not 9; edge lines also checked at three points between | long sheets reached under lane mouths, a few lines hung up to 1.2 over a dip |
| `LINE` 152, 149, 141 (was 176, 173, 164); `PAVE` 0.78 (was 1) | nearly white under the shop lights |
| Windows of the screen blocks and department store: 104, 92, 76 | as neon at night every brown turned into loud orange again, your mix too. The 14 sign parts keep your formula |

| Test | Result |
|---|---|
| 止まれ, 30, 40 | upright for the driver on the left, not mirrored |
| Sheets against the road, 15 points each | Tomare, Speed, Arrow, Short: none covered. Long: 4 of 1,384 at a corner. Dash 10 and Edge 214 touch the road somewhere, most by 0.01 to 0.03. Grates tuck under the kerb's bevel |
| Flicker | none seen in still pictures, near and from about 100; moving: open |
| 60 and 150 on Suzume, Momiji, Nami, Hoshi, Kagami, Lane 39, L20 | 14 of 14 through, nothing catches, biggest jolt 1.3 (before 1.2); no sheet collides |
| Tyre marks | stay visible on top (09); tested with a trail of the same settings, not with a drifting car |
| Wet and dry by hand | 5,807 of 5,807 loaded pavers change and come back, about 1.5 s by count (80 a frame); fps 55 to 52, worst frame 57 ms |
| Script time of `TokyoNight` | day 0.02, dusk 0.04, night 0.04 ms per frame |
| Rain itself | not in this place, not tested |

| Numbers (level 21, in the background), before → after | Night | Day |
|---|---|---|
| Scramble: draw calls | 667 → 679 | 670 → 722 |
| Scramble: triangles | 821k → 838k | 821k → 836k |
| Lane 39: draw calls | 112 → 143 | 149 → 145 |
| Lane 39: triangles | 69k → 77k | 85k → 77k |
| Side street: draw calls | 159 → 183 | 184 → 183 |
| Parts within 400 of Lane 39 (houses and street layer) | 415 → 1,186 | same |
| Memory of pictures | 180 to 184 → 182 MB | 180 to 183 → 182 MB |

The values of two playtests differ by themselves. So the layer was also switched on and off in one playtest: **it costs 21 to 25 draw calls at the scramble, 7 in Lane 39, 13 in the side street.** Under 40, `FAR` stays as it was.

- **The ten points:** 1 changed: 25 meshes, two surfaces. 2 changed: patches, covers, paint and pavers with colour, normal, roughness, covers also metalness. 3 changed: cracks, patches, tyre wear, worn paint. 4 changed: dark seams and joints. 5 to 9 unchanged, nothing of it in this task. 10 changed a little: more ambient light, walls away from shops aren't black any more.
- **Order for later:** `BuildJunctions`, `BuildShinbayaLanes`, `FinishShinbayaStreets`.
- **Studio was closed once in the middle without saving.** All was built again from the scripts; the count is the same except drains (467, before 491: every second kerb gets one, and the order changed). Drives, draw calls and the wet test are from the first, otherwise equal build.
- **For the map Claude:** (1) the yellow strip also lies on pavement hidden under railway plinths (58 pieces), out of sight. (2) In full shade by day the tyre lanes look a little lighter than the road, not darker (09, top).
- **Backups:** `2027-01-02_ShinbayaStreets_before.rbxm`, `_after.rbxm`.
- **Open: needs Studio in front:** fps, flicker while moving. **Open:** save by hand, publish, iPad and laptop.
- **Next:** part 3 (poles, cables, clutter, signals) from the map Claude.

## 2027-01-02: Shinbaya overhaul part 2 prepared, roads and pavements (map Claude, not built yet)
- **Done:** `Street_Kit` on `props` (16 wear sheets, paint, drains, tactile strips, pavers), `Data/shinbaya_streets.json` (3,210 places), `ImportStreetKit`, `FinishShinbayaStreets` (TRIAL, UNDO), `TokyoNight`: brighter walls away from shops, pavers that follow the rain.
- **Tested outside Studio:** placement without overlaps, inside the streets; the script with all places against a mock, `UNDO` too. Real slopes and bends: only Studio can tell.
- **Previews:** `Assets/Previews/2027-01-02_shinbaya-streets-plan/`, Blender, not Roblox.
- **Next:** `Assets/City/Map/Docs/NEXT.md`.

## 2027-01-02 — Shinbaya overhaul part 1: new fronts and light (branch `map-v2`, place CarGame_MapV2). **For the map Claude: notes at the end.** Publish open
- **`ImportTokyoKit`:** 94 of 94 parts; wrong: nothing (your 78 and 16 new ones for houses beside the railway). 8 models and 8 pictures uploaded, image ids used, nothing blocked, `Tokyo_Lit_Rough` included.
- **`DressShinbaya`, whole line:** "1277 buildings dressed, 14549 parts before, 3831 now; Corner_V1 35, Corner_V2 32, Corner_V3 29, Corner_V4 31, HighT_V1 1, High_V1 15, High_V2 12, Hotel_V1 34, Hotel_V2 32, Hotel_V3 34, OfficeT_V2 2, Office_V1 23, Office_V2 18, Office_V3 25, ShopsT_V2 2, ShopsT_V5 2, Shops_V1 67, Shops_V2 64, Shops_V3 62, Shops_V4 65, Shops_V5 63, Slim_V1 96, Slim_V2 92, Slim_V3 98, Slim_V4 98, Slim_V5 98, Slim_V6 95, TowerT_V1 2, TowerT_V2 3, Tower_V1 14, Tower_V2 17, Tower_V3 16".
- 1,277 and not 1,280: the railway and the ring ramps had taken buildings out. Nearest two alike: 95 apart, as in your dry run.
- **`UNDO`** tested with all 1,277: part count and a checksum over places and sizes are the same as before.
- **Previews:** `Assets/Previews/2027-01-02_shinbaya-fronts/`, taken in the background; 01 to 03 show before (top) and after (bottom).

| Changed in the scripts | Why |
|---|---|
| `DressShinbaya`: list `ONLY`, 20 houses that may take only certain looks | at 13 houses signs reached into the train's way (at 12 of them in every look, up to the middle of the track), at 7 an awning or sign hung 7.4 to 9.0 over a lane or road |
| `trim_tokyo.py` (new), `Track` in `ImportTokyoKit`: looks `TowerT`, `ShopsT`, `OfficeT`, `HighT` | the same looks without pieces that stick out more than 3.6: only the big sign boxes. 12 houses use them, no house moved. The `.fbx` comes from that script and your exports; it isn't on `props` |
| Shop light 1.5 behind the glass, was 3 in front | at full graphics it was a white glare spot in the window and washed out the sign above |
| `NIGHT` 0.9, was 1.1 | white signs were close to burnt with the game's bloom |
| `TokyoNight`: steady pace at dusk | the pace fell with the queue; with 982 windows it would have taken about a minute |
| `DressShinbaya`: `UNDO` also takes the tag `TokyoShop` away | it stayed behind |

| Test | Result |
|---|---|
| Signs | readable, not mirrored; shop floors at street level; no surface missing where looked at |
| Every piece that sticks out, against the whole city | train's way 0 houses, under 9 over a road 0, deck of ring and expressway 0. No glowing sign inside a neighbour among the deepest cases |
| Left as it is | balconies of `Hotel_V1` end inside the next house (up to 1.8, out of sight); pipes touch about 70 wall boxes and posters |
| Roof sets, billboards, wall boxes | sit as evenly as before, none floats |
| 60 and 150 on Suzume, Momiji, Nami, Hoshi, Kagami, Lane 39, L20 | 14 of 14 through before and after, nothing catches, biggest jolt 1.2 (before 1.5) |
| Dusk | 38, 203, 407, 611, 816, 982 of 982 windows after 1, 5, 10, 15, 20, 25 s |
| Script time of `TokyoNight` | day under 0.01, dusk 0.1, night 0.05 ms per frame |
| Leaving the district | colours, haze and density exactly as without the script |
| Rain | not in this place, not tested |

| Numbers (level 21, in the background), before → after | Night | Day |
|---|---|---|
| Scramble: draw calls | 874 → 757 | **636 → 712** |
| Scramble: triangles | 657k → 970k | 590k → 854k |
| Lane 39: draw calls | **102 → 151** | 151 → 147 |
| Lane 39: triangles | 49k → 81k | 59k → 81k |
| Side street: draw calls | **107 → 185** | 123 → 184 |
| Parts within 400 of Lane 39 | 1,240 → 415 | same |
| Memory of pictures | about 155 → 175 MB | about 154 → 175 MB |

**Draw calls did not fall everywhere, as the task expected:** only the scramble at night is clearly lower. In the lanes they rose, triangles rose everywhere. Parts are down by 74 %. If the iPad needs it: lower `FarAt` first.

- **The ten points:** 1 changed: 26 looks (8 trimmed), one mesh each, three surfaces as clones. 2 changed: colour, normal, roughness. 3 changed: streaks, rust and dirt in the pictures. 4 changed: painted under edges and in corners. 5 to 8 unchanged, nothing of it in this task. 9 changed: a little more haze at night. 10 changed: 12 travelling shop lights (6 on touch).
- **Order for later:** `BuildShinbaya`, `BuildRailway`, `BuildRingRamps`, `DressShinbaya`, `KeepSkyline`. `ServerStorage.ShinbayaOld` stays until the owner has seen it.
- **For the map Claude:** (1) walls without a shop near them are almost black at night, also seen from above; if the owner finds it too dark: `Mood` in `TokyoNight`, or the two factors on `Ambient`. (2) The screen blocks with their orange windows now stand out strongly from everything else (04). (3) After a rerun of `DressShinbaya` in another order of buildings `ONLY` still holds, it goes by place.
- **Backups:** `2027-01-02_Shinbaya_before.rbxm`, `_after.rbxm`.
- **Open: needs Studio in front:** fps. **Open:** save by hand, publish, iPad and laptop.
- **Next:** part 2 (roads and pavements) from the map Claude.

## 2027-01-02: Shinbaya overhaul part 1 prepared (map Claude, not built yet)
- **Done:** 26 new fronts for the 7 common buildings (1,280 of 1,289 keep place and size), wall, room, shop and sign pictures, `ImportTokyoKit`, `DressShinbaya` (TRIAL, UNDO), `TokyoNight.client`. Kit on `props`, `Assets/Props/Tokyo_Kit`.
- **Tested outside Studio:** dry run with all real places: 1,280 dressed, nearest two alike 95 studs apart, undo puts everything back; glow, travelling lights and air tested with a mock.
- **Previews:** `Assets/Previews/2027-01-02_shinbaya-plan/`, Blender, not Roblox. Roads, kerbs, poles and machines in them are parts 2 and 3.
- **Next:** `Assets/City/Map/Docs/NEXT.md`.

## 2027-01-02 — Yuhi Beach: real sand (branch `map-v2`, place CarGame_MapV2). **For the map Claude: notes at the end.** Publish open
- **`SandBeach`:** 21,078 columns loose, 9,894 firm, 6,419 wet; 248 ruts; 0 cells of other ground replaced; the ground is 0.24 above the wheels' surface at most (-1692, 4434).
- **The pictures and models were not on `props`:** `.gitignore` holds back `.png` and `.fbx`, only the three scripts were pushed. Made here from those scripts (fixed seeds; `bits.py` in Blender 5.3 without the unused rock pictures). 18 pictures and 4 models uploaded, image ids used, **all passed the review.**
- **Base materials changed:** `Glacier` is in the tyre script's list "snow" (bumps, a little less grip, not slower). Counted on the whole map (all parts, and the top of the ground every 8 studs): only `Glacier`, `CrackedLava`, `Ice` and `Brick` are free as ground. `Brick` is Kita's tunnel (118 parts); a part can't be kept out of a base material override (tried). So: **loose = `Ice`, firm = `CrackedLava`, wet = `Glacier`**, where cars drive least. Nothing glows or shines through.

| Changed in the scripts | Why |
|---|---|
| `SandBeach`: the ground follows the wheels' surface under the way, runs out over 12 studs, measured and corrected twice | was 0.90 too high in places and pieces of it cut the ruts into dark rectangles |
| `SandBeach`: ruts 0.45 see-through, 0.21 to 0.28 above the way | were hard dark strips |
| `ImportCoastKit`: `Grass` and `Card` with `RenderFidelity` Precise (also set on the 1,500 tufts, 273 cards and the kits in the place) | **the grey boxes:** tufts turned into pale boxes far away. My "not loaded yet" of last night was wrong for the grass |
| `BeachLife`: night glow is the foam's own colour, the neon bars are gone | looked like neon tubes |

| Test | Result |
|---|---|
| 150 on the path, both ways, final ground | 25 s and 26 s, never stuck, 0 jolts |
| 60 on the path, west (before the last correction of the ground) | 58 s, 0 jolts |
| From a standstill, W only, after 5 s: path | 78 to 84 |
| firm beside the path | 51 to 58 |
| loose | 49 downhill, 39 uphill (about 20 with Roblox's `Sand`), 0 jolts: **slower than the path**, probably the mounds |
| wet | 62 after 3 s, then the water and the sea edge |
| Tracks | on all three kinds, above the old ruts |
| `BeachSand` | 64 pieces, 17 to 38 in use; script time about 0.4 % |
| `BeachLife` | script time 4.5 to 5 % standing at the beach |

- Tested in the background at 30 to 60 steps a second.

| Keywords | State |
|---|---|
| PBR, grains, ripples, blending, no boundaries | there, seen from six places |
| Pebbles, shells, weed | there |
| Compacted path, tracks, disturbed edges | there; grains inside the ruts are larger than those around them |
| Repetition | none noticed in the pictures |
| Parallax, displacement, light scattering | not possible in Roblox |

- **The ten points:** 1 instancing: 64 shell groups moved about, 248 ruts of one mesh. 2 PBR: three kinds of sand with normal and roughness. 3 weathering: ruts, cracks. 4 ambient occlusion: painted between the grains and ripples. 7 light in the sand: colour only. The others unchanged.
- **Pictures** were possible in the background most of the time (sometimes black, then left out). `Assets/Previews/2027-01-02_sand/`: driver's view, close, from above, passage, west bay, tracks, night, a wave by day and at night.
- **Open: needs Studio in front:** fps at levels 3 and 21. `UNDO` not tried.
- **For the map Claude:** 1. `git add -f` for the exports of `Coast_Kit/Sand`. 2. The sheet of water running up the sand has straight see-through edges on the wet sand. 3. Far tufts are quite pale and dense.
- **Not done:** save and publish (the owner's friend), then laptop and iPad. Backup `2027-01-02_Sand_before.rbxm`; the ground goes back with `UNDO` or `Beach_Terrain_before`.

## 2027-01-02 — Yuhi Beach: cars can't float away any more (branch `map-v2`, place CarGame_MapV2). Publish open
- **`FinishBeach`:** edge of 210 pieces, sea there -0.1 to 3.9 deep; boulder moved to -1816, 4455. Of 630 points along the edge 579 are 1.5 to 2.6 deep, 20 shallower, 31 deeper (beside rocks).
- **Changed in `FinishBeach.luau`:** `TOP` 1.2 -> 20 and the collision group `CarDoor` (the showroom entrances' group: stops cars, not people). At 1.2 a car at 150 got over it. At 3 it held in both bays, but not west of the middle rock, where the beach is steep: at 80 a car hung on top, at 150 it flew over. The group is made by `VehicleService` when a server starts; the saved edge picks it up (tested).

| Place (final edge) | 35 | 80 | 150 |
|---|---|---|---|
| East bay (-2242) | tested at height 3 only | holds | holds |
| Beside the middle rock, east (-2655) | not driven | holds | holds (straight) |
| Beside the middle rock, west (-3221) | holds | holds | holds |
| West bay (-3597) | holds (straight) | holds (straight) | holds |

- Straight and at 45 degrees unless noted. The car stops in 1.2 to 1.8 of water. Straight: S alone brings it out. At 45 degrees it lies along the edge: a moment of S, then W and steering to land, and it is out (every time).
- **No way round it:** a search over the ground from the sand way reaches no water deeper than 2.5.
- **People** swim out through the edge and come back (-2250).
- **Grey pines and grass: no fault found.** All six pictures are images, not decals. All meshes of `Needles`, `Trunk`, `Card` and `Grass` load with `Success`. `GetAssetFetchStatus` says `None` for most pictures in a `SurfaceAppearance`, but also for the rocks, the torii and the mountain pines, which look right. `MountainTrees`: `Ready`, store filled (30, 26 and 24 near trees), 17 near pines standing at the test place. No failed surface in the log. Most likely they had not loaded yet in those pictures. **Open: needs Studio in front** (or the laptop and iPad).
- **Boulder:** 26 from the middle of the way, whose edge is at 18. Free.
- **The ten points:** all unchanged.
- **Not done:** save and publish (the owner's friend), then laptop and iPad. 250 not driven. Backup `2027-01-02_SeaEdge_before.rbxm`.

## 2027-01-02 — Yuhi Beach, part 1: built and driven (branch `map-v2`, place CarGame_MapV2). **For the map Claude: three things below.** Publish open
- **In the place:** ground, sea, 273 pines, rocks, torii, driftwood, grass, sand way, `BeachLife`, `BeachMood`, new `MountainTrees`. `src/` untouched, no `SunRaysEffect`, nothing deleted.
- **`BuildBeach`:** 174,501 columns of ground, 336,190 cells of water; sand off the plan 0.04 on average, 2.44 at most at (-3030, 4326); all things placed, 0 pines left out; way 125 pieces; 0 old things moved; still standing on new ground: `TurnaroundPad` x5 (-1013, 4362); missing: nothing.
- **Found while driving, fixed:** on the sand way a car reached only about 20 studs/s (83 beside Market Street in the same 7 s). The cars' tyre script (A-Chassis, `Tires.Simulated`) counts the materials Sand, Sandstone and Limestone as soft ground. `FirmSand` is now `Concrete` in the same colour (`BuildBeach.luau` and the 125 pieces in the place).

| Drive (Kaze RS, speed held by a test script) | Result |
|---|---|
| 150 west / east (car at 143 to 145) | 25 s / 26 s, never stuck, no jolts, tilt at most 3 degrees, seat at most 1.3 above the ground |
| 60 west / east | 58 s / 60 s, never stuck, no jolts, tilt at most 7 degrees |
| Way itself | nothing overhead and nothing solid in the middle 22 studs; (-1815, 4448) a boulder reaches about 2 studs over the way's edge |
| Into the water, 1.9 deep, and out | drives out backwards by itself |
| Deeper than about 2.5 | **the car floats (seat at 0.2), the wheels lose the ground, neither W nor S moves it.** The driver stays seated with full health. Reached within a second at 35 studs/s |
| Tyre tracks | there, up to 28 marks at once in that test |

- Tested in the background; the test ran at about 60 steps a second, not 15. 250 is the owner's, in the published version.
- **Changed after the first look:** waves flatter (`Height` 2.3 -> 1.7), darker (`WATER` 40, 104, 112) and clearer; wet sand softer; way in the colour of the sand instead of orange.
- **`Coast_Leaf_Rough` was blocked by Roblox's review,** so pines, grass and torii roof stayed grey. Its place is taken by `Matt_75` (1,813 surfaces). No failed surfaces reported since.
- **Night:** up to 40 pieces of wave glow at once, least transparency 0.38. Whether it looks soft: open.
- **Script time:** `BeachLife` about 2 % of the time, standing at the water (one sample).
- **Edge of the area:** no step between old and new ground at the street or in the sea. In the north only the cutting of the coast highway, held by its wall; no ground on a roadway of the highway or the U3 ramps. Ground reaches over the outer top of `TunnelWall` (at most 2.8 at -986, 4042) and the foot of an `Abutment`. Tekko Yard was not looked at separately.
- **Rocks:** collision is `PreciseConvexDecomposition`, sizes as planned (cliffs 57 to 65 high, torii 32). Grass and driftwood have none.

| Keywords | State |
|---|---|
| Terrain, shoreline, erosion, cliffs, splatting | built, measured |
| Waves, foam, whitewater | running; flatter than planned; foam on the land side seen on the crests only. No FFT |
| Fresnel, reflection, refraction | Roblox's water over a pale bed |
| Caustics | running by day; look open |
| Wet sand, tracks, footprints, driftwood | tyre tracks tested; footprints and wet edges open |
| Black pines, grass, wind | 273 and 1,500 placed; look open |
| Torii | stands, seen |
| Atmosphere, clouds, golden hour, haze | running; colours to compare with the previews: open |
| Mist, spray, sand in the wind, gulls | running without errors; look open |
| LOD, instancing | pines through `MountainTrees`; frame rate open |

- **The ten points:** 1 instancing: yes. 2 PBR: rock, bark, torii, needles (the last with `Matt_75`). 3 weathering: rocks, torii, bark. 4 ambient occlusion: only painted into the rock picture. 5 refraction: Roblox's water. 6 caustics: a moving net of light by day. 7 light through needles and crests: colour only, not real. 8 wind: not checked. 9 volumetric: haze and mist, no sun rays. 10 global illumination: only Roblox's sky colour in the shade.
- **Open: needs Studio in front** (collected, never waited for; rule in `CLAUDE.md`): comparison with 02 and 03, **pines and far grass: still grey boxes in the last pictures, probably not loaded yet, please look first**, `Flip` for the sheet of foam, seams, line at `FarSea`, edges of the wet sand, night, cost at levels 3 and 21, all previews.
- **For the map Claude:** 1. floating cars in deep water: shallower bed, a barrier in the water, or game code that brings the car back? 2. The loose sand beside the way is terrain Sand, so cars are slow there (about 20 from a standstill). Wanted? 3. `Coast_Leaf_Rough` needs no new picture unless you want another grey.
- **Not done:** save and publish (the owner's friend), then laptop and iPad. Backups `2027-01-02_Beach_before.rbxm`, `2027-01-02_SandWay_before.rbxm`.

## 2027-01-02 — White leaves towards the sun: grey 75 (branch `map-v2`, place CarGame_MapV2). Publish open
- **Result:** `Matt_75` is in (`CalmLeaves`, 24 pictures in `TreeKit` and `MountainKit`). About half of the white is gone, no blue sheen at noon. Not all white: a sun right behind the crowns still gives small white spots.
- **Measured** in edit mode at level 21, same camera, near trees put there for the test and removed again. White = share of nearly white pixels in the crowns in front of the sun (the sun itself is in all of them). Blue = blue minus green at noon.

| Leaf picture | White | Blue at noon |
|---|---|---|
| none | 1.25 % | +3.4 |
| 65 | 1.55 % | +0.8 |
| **75** | **2.11 %** | **-0.4** |
| 85 | 2.65 % | -1.2 |
| `Matt` (before) | 3.13 % | -2.0 |

- **Places:** low sun on `skyline_mid` (7.1 h) and noon on `kagero_pass` (12.5 h), yesterday's two spots for white and for the sheen, instead of K2. K2 was looked at afterwards in a playtest (16.6 h), and the pass at night: near and far trees match.
- **The ids are those of the images.** An upload returns the id of a decal; in a `SurfaceAppearance` that shows nothing, without an error. 65 is 76606933682506, 75 is 125772314882694, 85 is 118226452786200.
- **The ten points:** 2 (materials): leaves a touch smoother, still matt to the eye. 7 (light through the leaves): crowns in front of the sun stay green instead of white; real light through leaves is not there. Others unchanged.
- **Part 1:** mini map and sun rays are committed: `wall-crash` `a3d2730`, `main` `5ba1ccd`, `rain` `12d526c` and `772cc35` (there `LookController` switched the sun rays on again).
- **Not done:** publish (the owner's friend), then laptop and iPad. Backup `2027-01-02_Leaves_before.rbxm`. Preview `2027-01-02_leaves/`.

## 2027-01-02 — No more white veil towards the sun (branch `map-v2`, place CarGame_MapV2)
- **Owner:** the sun rays cover the whole screen and block the view while driving (Kirigaoka, near K2).
- **Cause:** `FarmMood` made a `SunRaysEffect` for the fields, switched off elsewhere. The game's `SettingsController` switches every `SunRaysEffect` in Lighting on when a player joins, so it ran on the whole map with Roblox's default values (intensity 0.25, spread 1).
- **Change:** `FarmMood.client.luau` (script only, also set in the place) makes no sun rays any more, also not over the fields. In the game code `SettingsController` now keeps every `SunRaysEffect` off (in the working folder that Rojo serves, **not committed yet**).
- **Tested** in a playtest at level 21, old and new from the same spot near K2, and a look towards the sun in the corn. Preview `2027-01-02_sun-rays/`. At low graphics quality the veil was hardly there. Not checked on a phone or iPad.
- **Kept:** the soft shafts between the trees (`ForestLight`). **For the map Claude:** please no new `SunRaysEffect`.
- Backup: `2027-01-02_SunRays_before.rbxm`.

## 2027-01-01 — Bamboo Lane: the mini map was the largest single cost while driving (branch `map-v2`, log only). **For the map Claude: numbers for the bamboo below**
- **Found with the MicroProfiler** (Bamboo Lane, 200, level 21): `UI/Layout` 6.6 ms in every frame, only while moving. `MapController` moves a canvas with 5,544 road frames each frame, and Roblox lays all of them out again. So it cost fps in the whole city, not only here.
- **Change in the game code, asked for by the owner** (`src/client/Controllers/MapController.luau`, in the working folder that Rojo serves; **not committed yet**): the mini map keeps only the pieces near the player (about 600), the big map has all. One folder per road colour keeps the drawing order. Tunnels are drawn lowest now, expressway and mountain roads on top.
- **Six runs each, old and new alternating:** old 22.4, 20.6, 22.4, 23.0, 20.1, 21.0; new 26.4, 27.5, 25.0, 25.7, 26.1, 26.0. **Mean 21.6 -> 26.1 fps (+21 %), frames over 33 ms 98 % -> 58 %.** Mini map, big map (M) and closing it again looked at; not on a phone, and not with other players' dots or a waypoint.
- **Bamboo Lane is still not smooth.** Standing at (-285, -2153), 20 ms a frame; taking things away saves: rest of the city 3.2, mountains 2.9, shadows 2.9, bamboo clumps 2.4, all hidden parts 1.0, map scripts 1.0, fences and edges (`Sides`) 0.9, light clumps 0.4, `Lanes` 0.3, lights 0.4. At (587, -2039) the clumps 2.3, mountains 1.5, `Sides` 0.6. **So no single thing is left, and pooling the bamboo would bring 2 ms at most.**
- **While driving it is 35 ms:** terrain and meshes are built for the new view, and about 4.5 ms is `Part/Model Removals`, which is work of the server; in Studio both run on this PC, online it should not burden the player.
- **Open:** the laptop and the iPad, online.

## 2027-01-01 — Mountain trees at high speed: ready-made trees, far trees that face the player, loading screen (branch `map-v2`). **For the map Claude: white leaves come from `Matt`, please decide (below).** Laptop and iPad test open
**Short:** on K1 at 300 trees are complete 149 studs ahead instead of 71, nothing late, doubled or missing. No far tree has a white or dark half any more. It costs 8 % fps on this PC. `Near` 130, `Ahead` 60 and `STORE` stay as sent.
- **Before:** `TestSave` off. Backup `2027-01-01_TreesFast_before.rbxm` (`MountainW/M/E`, `MountainKit`, `TreeKit`, `MapV2Client`). No old `Near`/`Far` values stood on `MountainTrees`.
- **Uploads:** 12 sheets and `Forest_Far_D` (image id 86421868034493), ids in `FaceForest.luau`. **`FaceForest`: 10,957 of 10,957**, 0 unknown, 26 models in `TreeKit`, run time 27 s. `UNDO` was used three times for the comparison, it works.
- **`LoadFirst`:** `Took` 13.7 s in Studio. Afterwards floor under the player, mouse free, screen and its folder gone; it does not come again after a respawn. No script errors.

**K1, every 0.1 s**
| Run | | Cards nearer than 230 | First row under 75 not full | Doubled / holes | Becomes full ahead, middle | Card to tree ahead, middle |
|---|---|---|---|---|---|---|
| 300, day, level 21 | old | 422 (nearest 142) | 15 | 0 / 0 | 71 | 219 |
| | **new** | **0** | **0** | 0 / 0 | **149** | **319** |
| 250 (fastest car's `TopSpeed`), night, 21 | old | 90 | 6 | 0 / 0 | 75 | 224 |
| | **new** | **0** | **0** | 0 / 0 | **154** | **324** |
| 300, night, level 3 | old | 88 | 4 | 0 / 0 | 75 | 224 |
| | **new** | **0** | **0** | 0 / 0 | **152** | **321** |
| 300, day, 21, `Lock` 0.5 | old | 17,318 (nearest 93) | 911 | 0 / 0 | 39 | 100 |
| | **new** | **367** (nearest 200) | **6** | 0 / 0 | **114** | **251** |

Repeated twice with the final state: once 0 / 0; once the PC stalled at 18 fps: 3 cards (nearest 223), 6 of the first row (nearest 57). `Lock` 0.5 gives 0.8 of 300 = 240, so cards from 200 are expected there.

**fps in B** (K1, 300, night, level 21, `Lock` 1, alternating): old 31.0, 31.8, 31.5; new 29.1, 29.0, 28.4. **Middle 31.5 -> 29.0, -8 %.** Slowest 1 % 91 -> 95 ms, triangles 584k -> 686k. Frames over 33 ms 242 -> 435: the mean frame went from just under to just over 33 ms. The script itself takes 3.4 ms in the slow frames; moving the parts is the largest share (95 % under 2.0 ms, most 10.5), `turns` at most 1.0 ms.

**Looked at** (01 to 03): against the low sun at three places, noon, night, from above, standing; driving at 300 by night and towards evening. No change visible in the pictures, they are about half a second apart, **not a 0.25 s series and not a film**. Far trees match the near ones in colour by day and night, no sheet seen from its edge.
**Step 6:** jump from Tekko Yard: after 0.3 s the cards were still missing (665), after 1.8 s everything there. Three first-row trunks stop a block at 50. A crown 63 away turns up to 0.6 degrees in the wind. 9 light shafts on. Respawn: everything there after 5 s.

**White leaves, still there on the real trees (light and full), as before:** looking into a sun of about 15 degrees their leaves turn white. It is the `Matt` picture (121557467423193) as `RoughnessMap`: without it nearly all white is gone, `NormalMap` makes no difference. But without it nearby cedars have a blue sheen at noon (04). **Not changed.** A middle grey (about 0.6 to 0.8) instead of white, or leaf normals that point outwards, could give both.

**The ten points:** 1: trees are used again instead of being copied. 4: dark foot of the trees as before. 8: wind as before. 9: shafts as before. 2, 3, 5, 6, 7, 10: unchanged.
**Next:** the owner publishes CarGame_MapV2, closes the old servers and drives on the laptop and the iPad. Then Bamboo Lane.

## 2027-01-01 — Performance, part 2b: open checks closed, far roads and harbour bridge back, tree fix (branch `map-v2`). **For the map Claude: keep the correction in `MountainTrees`.** iPad test and Bamboo Lane costs open
- **Final setting** (1024, towers, bridge, road copies), level 21, 40 s:

| Run | A fps | A >33 ms | D fps | D >33 ms |
|---|---|---|---|---|
| 1 (towers only) | 40.0 | 21 | 26.9 | 598 |
| 2 | 40.3 | 28 | 26.3 | 623 |
| 3 | 39.2 | 21 | 26.7 | 594 |
| 4 (with the lake roads and the tree fix) | 38.2 | 44 | 25.7 | 671 |
| **2048 before, middle value** | 34.6 | 63 | 23.5 | 765 |

- **Top speed 300, final setting, one run each:** the road was there 150, 300 and 500 ahead in every sample. Houses 200 and 400 ahead: coast highway 421 of 421 parts, elevated ring 275 of 275 (K1 has none). Frames over 33 ms: K1 257, coast 200, ring 181 (2048: 337, 414, 467).
- **`KeepSkyline`** now also keeps the Kaiko bridge model loaded and makes `City.FarRoads`: 2,347 copies of the large roads, the lake roads and Hanazono's streets, 0.05 below the real ones, without collision or queries. No real road was touched. **Run it again after `BuildRoads` too.**
- **Bug from part 1, corrected in `MountainTrees.client.luau`:** after a jump from far away (join, respawn, teleport) cards between 240 and 320 stayed invisible: `FarHide` had hidden them and no longer felt responsible. Now 0 hidden of 1,452 between 245 and 900 (05). Before the fix 66 were missing in one view.
- **Drive E, old and new `CornField`, three times alternating, level 21:** on the hill 40.5 -> 41.7 fps, through the corn at 100 39.1 -> 40.7 fps. The new one is not slower. Level 3 not measured.
- **Skyline** from Tekko and the coast highway, day and night: whole, from the coast more complete than at 2048 (04; the coast by night has no picture at 2048).
- **Seen once, not explained:** in one playtest some towers were missing in the mountain view for the whole session; in the next one all 783 were there. Look for it on the iPad.
- **Still gone from the mountain:** the houses of Kirigaoka further than about 1,000, if the player comes from far away.

## 2027-01-01 — Performance, part 2: loading distance 1024, towers always loaded (branch `map-v2`). **For the map Claude: `SLIM` is not used, `KeepSkyline.luau` instead.** iPad test, drive E and Bamboo Lane costs open
**Short:** `StreamingTargetRadius` 2048 -> **1024** (`Min` 512 as before), and 783 towers are `Persistent`, so the skyline stays. Kirigaoka about 35 -> 40 fps, Bamboo Lane about 23.5 -> 27. **Bamboo Lane still isn't smooth:** more than half of its frames are over 33 ms. The owner asked for a quick finish, so some parts of the task are open (list below).
- **Before:** `TestSave` off. Backup `2027-01-01_Performance2_before.rbxm`. The owner has published the place after part 1. Values taken while a Blender render was running were thrown away.
- **`SetSlim`:** 7,268 buildings, 32,000 parts. Sky tower, cargo ships and Kaiko bridge were skipped as "quarters", corrected in the script; no tower had to be grouped. **Taken back (UNDO), 0 left:** in Studio it makes 3 to 4 times the draw calls and is slower. Online the real light versions could behave differently; not tested.
- **`trees_placed.json`:** 10,957 cards, 2,397 trees, 37 meshes, 6 kinds.

Level 21, 40 s, Studio in front, alternating
| Setting | Runs | A fps | A >33 ms | D fps | D >33 ms | Draw calls A / D |
|---|---|---|---|---|---|---|
| 2048 | 3 | 34.8, 34.6, 34.0 | 63, 63, 145 | 23.6, 23.3, 23.5 | 780, 758, 765 | 519 / 848 |
| 2048 + `SLIM` | 2 | 20.4, 21.9 | 817, 875 (all) | 17.7, 17.5 | 707, 699 (all) | 1,622 / 3,749 |
| 1536 | 3 | 38.7, 38.3, 39.0 | 39, 37, 34 | 25.5, 26.7, 25.6 | 716, 686, 730 | 411 / 683 |
| 1024 | 4 | 46.2, 43.2, 43.1, 44.1 | 15, 19, 12, 25 | 29.3, 25.0, 28.9, 27.1 | 385, 471, 443, 520 | 363 / 525 |
| **1024 + towers (chosen)** | **1** | 40.0 | 21 | 26.9 | 598 | 402 / 586 |

Memory is 9.2 to 10.1 GB everywhere, in Studio, without a clear difference. The chosen row is **one run only**.
- **Top speed 300**, one run each, without the towers: frames over 33 ms K1 337 -> 129, coast highway 414 -> 131, elevated ring 467 -> 192. The road 150, 300 and 500 ahead was there in every sample, at both radii. Houses were not measured.
- **Why not 1024 alone:** most of Shinbaya was missing from Kirigaoka, and the whole skyline from the harbour bridge and the mountain (02).
- **`KeepSkyline.luau` (new):** models higher than 110 in Shinbaya, Midtown, MidtownDistrict and Docks become `Persistent`: 783 towers, 7,789 parts. Nothing moves; `UNDO` inside. Run it again after a rebuild of these quarters. Same views as 2048 from Kirigaoka and the harbour bridge, day and night, and from the mountain by day (01).

**The ten points:** 1: fewer draw calls (table). 2 to 4: near houses unchanged, no light versions used. 5, 6: the lake is there from the mountain; some roads and trees beyond it are gone (03). 7, 8: nothing changed, not looked at. 9, 10: no hole in the skyline in the five pairs; the Kaiko bridge towers are no longer seen from the mountain.

**Open:** costs on Bamboo Lane (only valid with no render running); drive E with old and new `CornField`; more runs of the chosen setting; skyline from Tekko and the coast highway with the towers; **test on the iPad and a cheap phone** (the owner's own account, `TestSave` stays off by their wish).
**Next:** large pieces of forest from `trees_placed.json`: Bamboo Lane needs them most.

## 2027-01-01 — Performance: built and tested (branch `map-v2`). **For the map Claude: corrections in `MapCells`, `MountainTrees`, `TagSmall`, `FixEdgePits`, please keep.** **Frame rate of drive E still open;** iPad and phone test open
**Short:** trees are complete at 300 now, the pit is closed, 112,000 fewer instances for every player, our scripts cost a third. **The mean frame rate on this PC has hardly changed.**
- **Before:** `TestSave` off. Backup `2027-01-01_Performance_before.rbxm` (`City`, `MapV2Client`). Not published; **the place has not been saved by hand since the farmland.**
- **`SlimMountains`:** W 3,558 trees, 31,590 instances fewer; M 3,422 / 31,868; E 3,977 / 37,704; 0 without a card, 0 without a trunk. Workspace 633,952 -> 521,996.
- **`TagSmall`:** 25,666 small parts (Docks 97, DriftTrack 192, Expressway 856, Ginmon 153, JunctionProps 521, KiriBuildings 9,221, Kita 971, Markers 35, Midtown 205, MidtownDistrict 786, Nishi 860, Roads 2, Shinbaya 7,100, ShinbayaLanes 1,386, ShinbayaPlaces 1,242, Tekko 2,039); 2,547 without a shadow; 2,293 windows and awnings without a shadow; 0 meshes lighter.
- **`FixEdgePits`:** 159 pieces over pits up to 6.4 deep, between z -2404 and -1658; 3 places behind a rail; open drops without a rail: none.

**3b. Farmland** (your version of 13:40 arrived after the four drives)
- **Saved by hand? No.** The owner was away when it came. Second backup `2027-01-01_Performance_farmland_before.rbxm`.
- **Drive E: no valid table.** The owner was back at the PC and Studio was not in front (15 fps then). One half-valid value: hill, level 21, new script, 42.5 fps (front at the start, not at the end). To be measured with old and new `CornField`.
- **Wind in the new `CornField`:** largest turn in 4 s in front of the camera, by distance: 4.7 degrees at 0 to 30, 3 at 30 to 75, 1.7 at 75, 0.6 at 90, 0.2 at 105, 0 from 120. No edge in the numbers, `CALM_AT` stays 105; not judged by eye. No errors. Flat tracks were not tested again with this version.
- **t18 and t21:** new `FinishFarmland.luau` closes them with fence and two bales at (-3459, 2498) and (-2730, 2467); a car at 40 stops at the bales (18, 19). t21 is closed 21 before the silos, not 12: an asphalt lane runs there.
- **t6** clean in both directions. **t4:** its line goes through the barn's side wall, but a car gets out through the gate and onto the track at 30 (it brushed a bale at (-3431, 786)). So the data stays.
- **Lips at the west highway:** they were a groove right beside the road, up to 1.6 deep, z 2286 to 2462. Filled at 45 places, now 0.0 to 0.3 below the road (20).
- **Matt or old roughness** (17, left to right: tree now, tree old, card now, card old): towards the evening sun neither glows; the card is a little fresher green with `Matt`, the trees look the same. Seen over the farmland, so in `FarmMood`'s light. Nothing changed.

**The four drives** (40 s, second run, `DetailCare` locked at 1). "After" is the last version, Studio in front. 1 % = slowest 1 % of frames in ms; >33 = frames over 33 ms
| Drive | Level | fps before | after | 1 % before | after | >33 before | after | Draw calls | Triangles (k) | Memory (MB) |
|---|---|---|---|---|---|---|---|---|---|---|
| A Kirigaoka 80 | 21 | 34.6 | 37.3 (*) | 104 | 113 | 76 | 38 | 525 -> 469 | 717 -> 679 | 9,986 -> 10,766 |
| A | 3 | 57.3 | 58.5 | 61 | 42 | 13 | 7 | 135 -> 135 | 275 -> 276 | 10,033 -> 9,711 |
| B K1 night 300 | 21 | 33.8 | 33.3 (**) | 41 | 38 | 217 | 238 | 723 -> 665 | 732 -> 730 | 9,418 -> 9,790 |
| B | 3 | 52.8 | 52.2 (**) | 26 | 27 | 0 | 0 | 149 -> 169 | 156 -> 228 | 9,441 -> 9,637 |
| C Nishi 80 | 21 | 42.8 | 41.9 | 54 | 58 | 19 | 22 | 519 -> 520 | 771 -> 768 | 9,321 -> 9,788 |
| C | 3 | 59.6 | 59.4 (*) | 27 | 33 | 3 | 7 | 243 -> 242 | 531 -> 530 | 9,304 -> 10,684 |
| D Bamboo Lane 200 | 21 | 23.0 | 24.2 | 128 | 97 | 790 | 763 | 867 -> 814 | 2,125 -> 1,954 | 9,626 -> 9,720 |
| D | 3 | 36.4 | 39.3 | 121 | 84 | 227 | 227 | 198 -> 208 | 349 -> 384 | 9,629 -> 9,703 |

(*) From the run before the last change of `MountainTrees`: in the last run another window came in front of Studio (A 29.7, C level 3 56.7, not valid).
(**) **The same drive B with the same version gave 42.5 and 60.0 in another playtest shortly before.** So the PC itself moves the value by up to a quarter: differences of a few fps prove nothing. Only the jerks in D (1 %: -24 to -31 %) look real, and those too are few runs.
- **`DetailCare` left alone:** it does **not** stay at 1 on this PC at level 21: 0.6 in A (45.0 fps), 0.5 in D (28.8 fps). Single runs, so the gain is likely, not proven.
- **Our scripts in A, level 21, ms per second:** old ones about 50; yours as sent `MountainTrees` 41 + `FarHide` 35 + `TreeSwap` 7; corrected `FarHide` 12, `MountainTrees` 1.4, `TreeSwap` 1.
- **What costs in A** (before; fps with the thing hidden). At (1543, -2002) with all 48: houses 51, mountains 51, bamboo 51, small things 52, shadows 55. At (1386, -1561) with all 40: houses 46, **mountains 52**, bamboo 43, small 42, shadows 45. The graphics card needs 3 ms, the processor is the limit.
- **The slowest frames (50 to 110 ms) are streaming**, before and after: `Network/processPacket` 17 to 28 ms, `Voxel/write` and `generateGeometry` up to 30 ms. No script of ours stands in them. A is over 50 fps at level 3, so `StreamingTargetRadius` was not tried.

**Checks**
1. **B at 300, day and night, and at 60:** with your numbers on average 11 to 19 cards nearer than 200 were still cards (38 to 93 at most, nearest 34). Corrected: **0 in 442 samples**; doubled 0, holes 0, at most 147 trees standing. `Night` unchanged, cards and trees match (07). Whether a jump shows at 95 or 240 was not judged in motion, only in pictures.
2. **Trunks:** three first-row trees and one further back stop a car at 50. A small maple (trunk 5.2 high, so in the kit) was driven over from higher ground.
3. **Jump** from (300, 300) into the mountains: 94 trees right after 1.0 s, ground at once. (Not exactly from Tekko Yard.)
4. **Streets:** no small thing is longer than 6 px on a 1080 screen when it goes. Zoomed in by day and night in Kirigaoka, in Nishi by night: no lamp head without a pole, no sign without a wall (16). Shinbaya was not looked at.
5. **Pit:** over all four places at 20 and 60 in both directions without getting stuck (the first place only northwards at 20 after the last correction); parked on three of them, 0.00 moved. Three steps of 0.6 to 0.75 remain at (1345, -2166 to -2162), down into the wood. A gap 2 wide stays at z -1936 beside a guard rail end.
6. **`Lock` 0.5:** still looks good (08): tree shadows begin nearer, skyline complete.
7. **Weak phone** (Galaxy A06 in the emulator, level 1, `Lock` 0.5): whole and readable (09, 10). The emulator shows the picture, **not a phone's speed**.

**The owner's ten points** (pictures in `Assets/Previews/2027-01-01_performance/`)
| # | Point | Answer |
|---|---|---|
| 1 | Instancing | Yes: 10,957 trees from 18 models, 112,000 instances fewer |
| 2 | PBR | Same bark and needles (04, 05) |
| 3 | Weathering | Unchanged (04, 05) |
| 4 | Ambient occlusion | Yes: dark foot of the trees (05) |
| 5, 6 | Water, caustics | Yes: 87 tiles of light at the shore, reeds move 3.6 degrees (13, 14) |
| 7 | Subsurface scattering | Yes: petal glow in 3 crowns |
| 8 | Wind | Yes: mountain trees move up to 0.9 degrees in 5 s; not all, as before only the nearest |
| 9 | Volumetric light | Yes: shafts on the mountain road (15). Sakura road not looked at |
| 10 | Global illumination | Bounce lights are there; not compared before and after |

**Corrected**
- `MapCells`: `step` went through every square every frame, and every part that streamed in had its whole square looked at again. Now squares wait in a queue by travelled distance, and a new part is looked at alone. Same functions. Against brute force on 11,000 things at 80 and 300, with a jump: 0 wrong, 0.6 -> 0.01 to 0.03 ms per frame. Squares that are not ready: nearest first.
- `MountainTrees`: `NEW` 3 -> 6, `BUDGET` 1.5 -> 2 ms. At 300 about 95 trees a second come into reach; at 33 fps three per frame is just that, so it was always behind. One tree costs 0.3 ms.
- `TagSmall`: no longer catches ground, rails, trunks, crowns and the road fillings (47,126 -> 25,666); lights stay until 1,500.
- `FixEdgePits`: your version closed 31 pieces, but not the owner's pit at z -2314 to -2287. Now it looks behind a level strip of paving, 34 instead of 24 wide, every 2 studs, counts the hill's sideways fall, ignores lamps and posts (a ramp grew up to a lamp at -2382) and closes a single missed row.

**For you:** the frame rate is streaming plus the engine's own work on the mountain cards (+12 fps without the mountains at (1386, -1561)). That is where the next gain lies, not in the scripts.

## 2027-01-01 — Farmland: built and tested (branch `map-v2`). **For the map Claude: many corrections in `BuildFarmland`, please keep.** iPad test open
- **Why although it was parked:** it was already uploaded and built when `NEXT.md` changed to performance. The owner asked for both, this one first.
- **Before:** place saved (owner), `TestSave` off. Backup `2027-01-01_Farmland_before.rbxm` (`City`). 35 files uploaded, ids in `ImportFarmKit`. Hashes of the three texts right. Not published; **the place has not been saved since.**
- **Import:** corn 8.7 to 9.3 high (near), 10.4 (cards), foot at 0; barn 49.5 x 70.8 x 42.5; 27 corn pieces, 6 buildings.
- **Last run:** 497 rails opened, 296,161 columns (16.2 up, 10.9 down), ground 0.14 off on average, 0.33 at most; 18 bales, 5 silos, 5 wind pumps, 5 trees, barn, house, 3 sheds; nothing in the way, nothing missing, no rail opened within 20 of a dealership. First run with your script: 251 rails, 5 trees missing, 14 rails and a sign in the corn.

**The owner's ten points** (pictures in `Assets/Previews/2027-01-01_farmland/`)

| # | Point | Answer |
|---|---|---|
| 1 | Instancing | Yes: 126,900 cells (about 1.02 million stalks); `Pieces` 5,100 to 7,600 standing, at most 9,992 after long drives |
| 2 | PBR | Yes: boards, paint, tin (01 to 03) |
| 3 | Weathering | Yes: peeling paint, rust on the silos, crooked fence, leaning shed (03, 06) |
| 4 | Ambient occlusion | Yes, by the pictures and the near shadows: dark foot of the rows (08) |
| 5, 6 | Water, caustics | No, as planned |
| 7 | Subsurface scattering | No real one. The cards were white towards the sun (10), now warm (11) |
| 8 | Wind | Yes: 226 near plants turned 2.6 degrees on average in 2 s, 6.8 at most (12, 13) |
| 9 | Volumetric light | Yes: haze, rays, motes (11) |
| 10 | Global illumination | Yes: warm ambient, lit window and porch at night (06) |
| + | Steps, pattern | Leaves to cards not visible from the ground (04). From 280 above the cells round the camera are brighter than the blocks (05). `TONES` not changed |

**Checks**
1. **Track:** at 30, 60, 100 and 160 no gap (5.4 = one cell), also at 13 fps; stands again after 5.1 to 5.9 s. In the last two runs at 160 (13 to 14 fps) one gap of 49, in the second at a crest: probably in the air, not proven. Standing car: 15 cells stay down. 14 above: none. **Two players:** both directions, seen from 60 and 400 away: 128 to 131 squares, no gap.
2. **Road and field at 40:** nine places in, eight out (the last out and the tenth were not finished): nothing touched. In 0.7 to 1.4. Out first 2.9 to 5.4, after the correction 0.7 to 2.9 (four places again). The field does not slow the car. Crest at 160: jolt 11, at most 0.4 off its line.
3. **Tracks at 40:** 18 of 22 clean from end to end, through the barn too. t4 starts inside the barn towards its side wall; t6 hit a pole (moved, not driven again); **t18 and t21 end in factory halls of Tekko** at (-3457, 2504) and (-2729, 2482). Most of these ran below 50 fps; no step over 1.2 by raycast except at those ends.
4. Corn 1.34 in the ground at most, 0.49 in the air, 12 of 14,104 spots more than 0.5 off.
5. **Light:** noon to evening glides, at most 1.3 hours of sun per second at 60. Left again: every value exactly as before. There was no `Clouds`: the script adds one (Cover 0.5, Density 0.3). **That changes the sky of the whole map.**
6. **White cards: yes.** `rays` 0.05, 16.6 and specular 0 did not help. What helped: the leaf's roughness picture instead of `Matt` (fully rough leaves glow towards a low sun; perhaps the mountains' trees too), and `Brightness` 2.9 -> 1.5.
7. **D09, D10, D11, D25:** no corn inside, ground 1.3 to 2.6 below the floor. Entrances not driven.
8. **Places:** nothing floats in the pictures. The wind wheels' turning was not checked separately.
9. **Frame rate** (Studio in front, level 21, with corn / without): farmhouse 57 / 60, north field 47 / 54, **hill 41 / 56**. Level 3: 60 at all three. `Near`, `Mid`, `Far` changed it by 3 at most, so they stay. The script took 22 to 27 % of the time, most of it `BulkMoveTo`. At 100 through corn no valid value (Studio was not in front).
10. **Races and checkpoints:** not tested.

**Corrected**
- `BuildFarmland`: rails tested at 20, not 15, and opened where a track crosses; the roundabout's asphalt (tag `MapV2Junction`) counts as road; no corn on the roundabout, the turning pad, beside farm buildings or within 10 of a track (827 cells); ground filled up to and under the road's edge (there was a ditch of 1 to 2.8 along nearly all roads; 1,449 of 1,491 measured edges are below 0.5 now) and 24 further west and north; trees from `MidKit`; house, shed, two silos, four bales and one pole moved off the tracks (`MOVED`).
- `ImportFarmKit`: roughness and normal picture of the leaf for the cards. `FarmMood`: `Brightness` 1.5. `CornField`: fills the track up to 150 studs per frame (was 60).

**For you to look at:** lips of 1.3 to 2.7 along the west highway at (-4433, 2298 to 2444); the ends of t18 and t21; the bright patch from above.

## 2027-01-01 — iPad test of the mountain forests east (branch `map-v2`): good
- **Result (owner):** went good. No details on frame rate or places. `TestSave` is switched off again in the open place; the owner still has to save it. All three parts of the mountain forests are done.

## 2027-01-01 — Mountain forests east: built and tested (branch `map-v2`). **For the map Claude: corrections in `BuildMountain`, please keep.** iPad test open
- **Before:** place saved, `TestSave` off while building. Backup `2027-01-01_MountainE_before.rbxm` (`City`, `MountainKit`). Hashes of all seven texts right. The owner was asked to save at the end; not published.
- **Far picture:** `Forest_Far_C` = 73932459732785, 8,176 crowns and cards of kit and west. Same camera, plateau web: **trees 70/104/75, cards 74/114/77** (before 72/92/55 and 45/61/44, other spot). They match now (16).
- **Middle again:** 90 mouth corners (0 without a road), at most 0.32 off, 3,475 of 3,588 trees, 117 of 118 lanterns, nothing in the way, nothing missing.
- **East:** 3,192 triangles, 59 corners (0 without a road), at most 0.30 off; 37 old rails opened; 124,160 columns moved (22.6 up, 27.6 down); 2,239 fence, 305 stone wall; 205 steps; 139 lanterns; 309 rocks, 57 trunks, 650 bushes; **3,977 of 4,154 trees** (1,412 in the first rows; 105 too steep, wet or on snow, 151 moved, 13 left out, 59 where something stands, near z -2700 to -2820); 106 trees and cards of the middle cleared; nothing in the way, nothing missing.

**The owner's ten points** (pictures in `Assets/Previews/2027-01-01_mountain-east/`)

| # | Point | Answer |
|---|---|---|
| 1 | Instancing | Yes: 89 mesh ids in the three parts, 0 in the east that are not from the kits |
| 2 | PBR | Yes: rock of the pool's rim (04), bark (11) |
| 3 | Weathering | Yes: moss on the cabin roofs and on the stair's base (01, 03), snow above the car park (07, 10). No bare rock seen in the white. The lake stair (12) was only seen from far |
| 4 | Ambient occlusion | Weak: contact shadow and needles at the trunks (11). No close-up taken |
| 5 | Refraction | Yes: glass surface, the pebbles show through (04) |
| 6 | Caustics | No, as planned |
| 7 | Subsurface scattering | Not checked again in the east. Trees against the sky at 17:20 still have whitish leaves (05) |
| 8 | Wind | Steam over the pools (04, 05); drift not measured |
| 9 | Volumetric light | Yes: steam (05), pale shafts between the trunks |
| 10 | Global illumination | Yes: camp, pools, summit, car park at night (02, 06, 08, 09) |

**Checks, middle**
- Hairpin (-1418, -3244) at 40: jolt 1.2 and 1.4 at 41 and 55 fps (before 2.1 to 3.6). Runs below 40 fps gave 1.9 to 3.1 and don't count.
- K2 mouth at 40: 1.0 in (32 fps), 0.6 out (before 2.9 to 3.5). Paddock: turns in one loop (37 fps). Rest stop: only a few thin slivers left at the edge (14).

**Checks, east**
- **Drive at 40:** all 65 lanes, nothing touched, jolt 1.5 or less, except (2502, -4263): 2.3 and 2.2, later 1.0 to 1.3. The surface is smooth there, the climb goes from about 15 to 10 %. Nothing at (1622, -4096). Four of the 24 drives ran at 36 to 49 fps. Driven before the last corrections; the hot spring's lane was driven again after the terrace was changed (0.6).
- **Mouths at 30:** all 13 in and out, no old rail left in them. One direction is too tight: from the south-east on K2 into (1694, -3625) is nearly a U-turn, the car touches K2's own rail. From the other side good.
- **Walls:** rammed at 30 to 40 at the spring's south edge, both sides of the slope lane (two places), lane 1 and the car park's bollards: held. Camp and hot spring turn in one loop.
- **On foot:** down to the pools, into each and out, up again (4 s); from the car park to the summit and back (27 s each). Highest step 1.80.
- **Trees:** none on a road or on the snow. One branch at (2713, -2577) touches Kirigaoka's `GroundEdge`, four crowns are 10.9 to 13.6 over it; that is no road.
- **Far away:** the snow looks natural, no hard edge (10). No seam at x 1560 (15). The mini map shows the lanes (17).
- **Frame rate** (Studio in front): level 21 camp 60, spring 60, summit 37; level 3 camp 56, spring 60, summit 60. West plateau: 56 (21) and 60 (3) after 18 s of settling, 29 and 35 straight after arriving.
- **What costs the time,** (2300, -4270). At level 3 it runs at the limit of 60 with or without each group, so nothing can be seen there. Level 21:

| Off | fps | Before / after |
|---|---|---|
| (a) `Near` | 52.5 | 49.6 / 49.2 |
| **(b) `Far`** | **55.4** | 49.2 / 48.4 |
| (c) `Sides` | 51.6 | 48.4 / 49.3 |
| (d) `LeafDrift`, `Litter`, `ContactShadow` | 49.6 | 49.3 / 51.3 |
| (e) `PostLight` (by day) | 51.9 | 48.7 / 51.6 |
| (f) `LightShafts`, `ForestPetals`, `ForestLight` | 54.0 | 51.6 / 52.7 |
| (g) `GlobalShadows` | 57.6 | 52.7 / 52.8 |

  **Only `Far` gives more than 5 (about 6 to 7);** shadows just under 5. The rest is close to the noise (about 3). Nothing changed.

**Corrected in `BuildMountain` (all for the east)**
1. **Pools' terrace:** the lane's bank was laid over the level ground, up to 13 deep, and a cone of rock stood in the first pool. The terraces are levelled last now, and 0.9 lower, so no rock comes through the paving.
2. **Stair to the pools:** the planned way climbed 13 and then dropped 47, steps up to 5.5. New points in the script, with one wide turn; the timber screen starts further east.
3. **Car park:** the opening was 8 studs beside the real rail; now at (3409.5, -3935.4).
4. **Snow:** no trees (12 stood there), grass or boulders on it; flat boulders floated on the slope.
5. **`LEAVE`:** four more trees.

**For you to look at**
- The ground of the plateau web is mostly bare grey rock, hardly any needles or earth (11).
- A rerun of the middle needs a rerun of the east after it.

## 2026-12-31 — iPad test of the mountain forests middle (branch `map-v2`): good
- **Result (owner):** went good. No details on frame rate or places. `TestSave` is switched off again in the open place; the owner still has to save it.

## 2026-12-31 — Mountain forests middle: built and tested (branch `map-v2`). **For the map Claude: corrections in `BuildMountain`, please keep.** iPad test open
- **Before:** driving-16 finished, place saved, `TestSave` off while building. Backup `2026-12-31_MountainM_before.rbxm` (`City`, `MountainKit`, `MapV2Client`). Hashes of `MountainM1` to `3` right.
- **Report:** 2,603 triangles, 5,206 pieces of road; 72 mouth corners (0 without a road), at most 0.32 off; 44 old rails opened; 101,277 columns moved (27.8 up, 18.3 down); 1,769 fence, 277 stone wall, 385 needle drifts; 120 steps; 117 of 118 lanterns; 330 rocks, 59 trunks, 676 bushes; **3,480 of 3,593 trees** (1,154 in the first rows; 72 too steep or wet, 245 moved, 35 left out over a road, 6 where something stands); 10 trees and cards of the west cleared; in the way: nothing; missing: none.

**The owner's ten points** (pictures in `Assets/Previews/2026-12-31_mountain-middle/`)

| # | Point | Answer |
|---|---|---|
| 1 | Instancing | Yes: 83 mesh ids, 0 new in the city |
| 2 | PBR | Yes: planks, logs and bark (06) |
| 3 | Weathering | Partly: needles, bare rock and stone on the lake's wall (01, 06). The moss on the cabin roofs does not show in my pictures |
| 4 | Ambient occlusion | Weak: soft shadow and needles at the foot of a cedar (06) |
| 5 | Refraction | Yes: boat, piles and shallow edge from the jetty (06) |
| 6 | Caustics | No: the lake is about 116 deep beside the jetty, nothing on the bed to see |
| 7 | Subsurface scattering | Better: needles light green, most white leaves gone; a few pale ones and far cards right beside the sun stay whitish (07) |
| 8 | Wind | Yes: near crowns move 1.25 to 1.31 studs, measured on the parts, only the nearest 24 (10 on touch). My two pictures 2 s apart did not show it. The rocking of the boats was not measured |
| 9 | Volumetric light | Yes: shafts between the trunks (07), chimney smoke |
| 10 | Global illumination | Yes: cabin windows, tea house, tower lamp, west's camp at night (01 to 05, 09) |

**Corrections to the west (`PolishMountain`)**
- 8,193 crowns and cards, 410 darker, 1 camp fire, 4 trees and cards away from the shrine. Uploads: `Forest_Far_B` 138162277683781, `Matt` 121557467423193.
- **Cards are still too dark:** trees 72/92/55, cards 45/61/44 (same camera, day, 239 cards; other spot than last time). Pines above all (10). `SurfaceAppearance.Color` stops at 1, so a script can't lighten them: the picture itself must become about 1.5 times as bright.
- `Matt.png` is better, not worse: `MATT_ON` stays.

**Checks**
- **Order changed:** driven with the trees standing, not before. Studio was in the background for most drives (36 to 60 fps).
- **Drive at 40:** all 62 lanes, nothing touched. Jolt below 1.5 except: hairpin (-1418, -3244) 2.1 to 3.6 in three drives (the surface climbs in facets of 10 and 20 %), K2 mouth (1132, -3426) 2.9 to 3.5 at 40, 0.7 at 30 (flat to 8 %). (907, -3867), (-119, -3455) and (156, -3028) gave 1.9 to 2.2 once, 1.1 to 1.5 on the repeat. No gap, no step in the surface; 8 of about 9,600 close-up points have ground above a lane, single points at the edge (up to 1.2).
- **Steepest places:** all three start uphill from standing (car rolls back a little first). Down at 40 is not a separate test.
- **Mouths at 30:** all 15 in and out, no old rail in the way. Three routes of mine were wrong (U-turn on the old road, over the island) and were driven again.
- **Walls:** rails without a gap except mouths and stairs (21,366 points). Rammed at 30 to 60 at five places (paddock three sides, lane above it, cabins): held.
- **Turning:** cabins yes, in one loop (brushes the van). Paddock not in one loop: 30 deep between tents and fence, needs forward and back.
- **Races:** the place has only `RaceStart` markers, no race walls or checkpoints, so no race was driven. Nothing new stands on the circuit, the pass or the Skyline.
- **Trees:** none on a road, no roots in the air, one 13.4 over a `DeckWall` (-349, -3959), else none below 14.
- **On foot:** lake stair and jetty up and down; tower up in 14 s, down in 8 s (platform at 73). Stair to the tower: up got stuck at first, corrected (see 4); now up and down in 8 s each, highest step 1.81.
- **Jetty:** 1.9 above the water, both boats float.
- **Far away (08):** no bare patches from over the lake bridge, the tower and the bamboo. No pines in the bamboo. Mini map shows the lanes (11).
- **Frame rate:** level 3, in front: cabins 45.8, Skyline 46.8, pass web 43 to 44, plateau 42 to 44. Level 21: 36.4, 35.3, 41.9, 46.3.
- **`CARDS_TO` and `CARD_AT` stay:** compared at the same spot, level 3. Pass web 43.6 (3200), 43.1 (2400), 39.7 (180/2400), **41.9 without any card**, 43.1 (3200 again). Plateau 43.8, 46.5, 44.4, 44.7, 43.4. The cards are not what costs the time.

**Corrected in `BuildMountain`**
1. **Clearing the west's trees:** the loop also met the marks by foot and stopped with an error; `ipairs` now. Nothing after it was built before (leaves, mist).
2. **Roundabout on Kagero Pass:** its pieces have the tag `MapV2Junction`, which the script did not read. A guard rail stood across a lane mouth and ground came through the road. Now they count as road, and their rails open too.
3. **Cracks between two old road pieces:** a column fell through and made a lump on the island's kerb.
4. **Stairs:** 3,000 rounds instead of 200, limit 1.8 instead of 1.7. The way up to the tower had steps of 2.2.
5. **`LEAVE`:** five more trees with a branch over a lane.

**For you to look at**
- Rest stop: slivers of the old road show through the new surface at its edge (05). Flat, only looks.
- The hairpin at (-1418, -3244), the darker cards, and what costs the frame time (not the cards).

## 2026-12-31 — iPad test of the mountain forests west (branch `map-v2`): good
- **Result (owner):** went good. No details on frame rate or places. `TestSave` is off again in the open place; the owner still has to save it.

## 2026-12-31 — Mountain forests west: built and tested (branch `map-v2`). **For the map Claude: corrections in four scripts, please keep.** iPad test open
- **Before:** the owner had saved, no car work, `TestSave` off, uploads allowed. Backup `2026-12-31_MountainW_before.rbxm`.
- **Built:** 17 uploads (ids in `ImportMountainKit`), hashes of `MountainW1` to `3` right, first without, then with trees.
- **Report:** 1,798 triangles, 3,596 pieces of road; 42 mouth corners (0 without a road), at most 0.14 off; 24 old rails opened; 103,630 columns moved (20.7 up, 23.5 down); 1,221 fence, 333 stone wall, 295 needle drifts; 100 steps; 83 of 83 lanterns; 325 rocks, 59 trunks, 638 bushes; missing: none. **3,565 trees and 3,565 cards stand** (yours: 3,719).

**The owner's ten points** (pictures in `Assets/Previews/2026-12-31_mountain-west/`)

| # | Point | Answer |
|---|---|---|
| 1 | Instancing | Yes: 42 new mesh ids (your limit: 42) |
| 2 | PBR | Yes: bark and stones have relief (06) |
| 3 | Weathering | Yes: needle drifts on the lanes, bare rock on steep ground (05, 06) |
| 4 | Ambient occlusion | Yes: dark disc at the foot of a cedar (06, 07) |
| 5 | Refraction | Yes: pool seen from the platform; reeds hide part of it (06) |
| 6 | Caustics | Yes, weak: net of light on the pool (06). Still picture only, movement not checked |
| 7 | Subsurface scattering | Partly: light green needles seen from below (07). Towards a low sun some turn white, see below (08) |
| 8 | Wind | Barely: two pictures some seconds apart differ by 3 of 255 in the crown, 0.3 in the sky |
| 9 | Volumetric light | Yes: shafts between the trunks (05, 07) |
| 10 | Global illumination | Partly: shrine and lanterns glow at night; the camp fire lights little (01, 02). Night pictures only at low graphics |

**Checks**
- **Drive at 40:** all 34 lanes, nothing touched, jolt 0.6 to 1.3. Three first readings of 1.5 to 1.8 were Studio hiccups; repeats 0.6 to 0.8. Steepest places (28 %, 27 %): starts uphill from standing.
- **Mouths and lookout at 30:** all in and out, jolt 0.2 to 0.9.
- **Walls:** 16,211 points, no gap except the stairs (bollards); the car never left the lane at up to 60. **Camp:** turning works with forward, back, forward; no room for one smooth loop past tents, pole and fire (my tries hit things).
- **Trees:** none on a road, none lower than 14 over one, no roots in the air.
- **Tree to card:** 3,565 of 3,565 show exactly once. Conifer cards are too dark: trees 57/86/64, cards 37/59/56.
- **Far views (09):** misty forest at level 21, one bare patch near (-1700, -3450). At low graphics Roblox draws nothing beyond about 1,000 studs.
- **On foot:** all three stairs, up and down.
- **Old roads, mini map, brook:** nothing new stands on an old road, the mini map shows the lanes, the brook flows (07). Checked by script and pictures; no race was driven.
- **Frame rate, level 3, Studio in front, before the correction below:** plateau 43.6, lookout 44.2, Shrine Road 44.9 (a later run gave 38 to 40). Without the forest the same places give 46 to 50. `CARDS_TO` 2000 did not help at plateau and valley (37.8 and 35.2), so **`CARDS_TO` and `CARD_AT` stay as you set them**; 180 was not measured.
- **Open:** frame rate after the correction, and level 21: no valid numbers, Studio was not in front any more.

**Corrected in the scripts**
1. **`BuildMountain`, speed:** only roads near this part are in the ray list (84,000 pieces before): under 2 minutes instead of about 2 hours.
2. **`BuildMountain`, trees:** a tree whose crown would hang lower than 14 over a road moves up to 16 away, else it is left out; trunks sink to the lowest ground round them. 152 moved, 9 left out over a road. Four more are left out by name (`LEAVE`).
3. **`BuildMountain`, falls platform** 0.9 higher: the bank came through the planks. Grass under it is now ground.
4. **`BuildMountain`, `byStair`:** Shrine Road's `DeckWall` opens at the falls stair; it blocked the way.
5. **`TreeSwap` and `FarHide`:** tree and card change in the same step. Before, 42 trees vanished for up to 2.4 s and 53 stood there twice.
6. **`TreeSwap` and `FarHide`, faster:** they asked 35,000 parts for their fixed values on every round. Now read once, when a thing streams in: 17.4 % of the time before, 2.9 % after, at the same place. Good for the whole map. Checked: 27,254 parts, none hidden or shown wrongly. **If a script changes `FarAt`, `NearAt` or `SwapAt` while playing, they no longer notice.**
- `ImportMountainKit`: only the ids filled in.

**For you to fix**
- **Card picture about 45 % brighter** (`Color` can't go above 1).
- **White leaves and cards towards a low sun at level 21 (08).** The cards have no normal and no roughness picture. Another base material changed nothing; the cedar leaves' roughness picture made it worse (taken out again).
- **Wind** stronger, if it should be seen.
- **Next:** the owner saves and publishes only CarGame_MapV2 for the iPad test. `TestSave` is on in the open place (checked in a playtest), not committed.

## 2026-12-31 — iPad test of the bamboo forest (branch `map-v2`): good
- **Result (owner):** went good. No details on frame rate or places. `TestSave` is off again in the open place; the owner still has to save it.

## 2026-12-31 — Bamboo forest built and tested in one go (branch `map-v2`). **For the map Claude: five corrections in `BuildBamboo`, please keep.** iPad test open
- **Before:** the owner had saved, no car work, `TestSave` off. Backup `2026-12-31_Bamboo_before.rbxm` (`City`). The owner said yes to the uploads. Rojo serves `cars-hyper` (20 cars), not `map-v2`.
- **Built:** 17 uploads, ids in `ImportBambooKit`; hashes of `Bamboo1` to `Bamboo3` right. First without, then with bamboo.
- **Report of the last run:** 2,860 triangles, 5,720 pieces of road; 103 corners on old roads (0 without), at most 0.22 off; 48 old rails opened, 4 edges of Kirigaoka cut, 121 of Bamboo Lane now fence; 133,443 columns, 23.1 up, 22.7 down; pond 150.0, 1.4 deep; 2,127 fence, 501 stone wall, 436 leaf drifts; 248 steps; 176 of 177 lanterns; bamboo 3,134 of 3,164 (1,397 pairs); missing: none. 28 clumps didn't fit: the 15 the report names all stand beside Kirigaoka (x 1328 to 1347). "In the way: alley (1386, -1626)" is Kirigaoka's own street, a false alarm. A full run with bamboo takes about 6 minutes.

**Corrected in `BuildBamboo.luau`**
1. **Kirigaoka's streets count as roads for the mouths** (tag `MapV2Kirigaoka` with `RoadId`): 7 corners had no road, the lane was up to 0.4 too high.
2. **Kirigaoka's `GroundEdge` slabs** stood higher than the lane in the mouth: they are cut there, originals in `Bamboo_Removed`, copies tagged `BambooCut`.
3. **Ground under the expressway** came through five lanes (x 590 to 750): only a road at most 8 above the ground counts as an old road now, so the ground under the deck is shaped, too.
4. **The report** also counts the cut edges ("%d edges of Kirigaoka cut").
5. **Two clumps stood with a stalk on the lane,** at (981, -2068) and (-141, -2230), narrow wedges at two mouths. They are left out now (`ON_EDGE`). In the place they were taken out by hand, without another full run: **3,132 clumps, 1,395 pairs stand there.**
- `ImportBambooKit.luau`: only the ids filled in.

**The owner's ten points**

| # | Point | Answer |
|---|---|---|
| 1 | Instancing | Yes: 24 new mesh ids (your limit: 24) |
| 2 | PBR | Yes: rings and grain on the stalks, joints in the stone wall (02, 10) |
| 3 | Weathering | Yes: leaf drifts on the lanes, bare earth, moss on the rocks (07) |
| 4 | Ambient occlusion | Yes, soft: dark patches at the feet of the clumps; barely visible from the road (10) |
| 5 | Refraction | Yes: pond 1.4 deep, the bed shows at the edge (06) |
| 6 | Caustics | Yes: moving net of light on the pond (06) |
| 7 | Subsurface scattering | Yes: leaves towards the sun are light green, the others dark (07) |
| 8 | Wind | Yes: 19 of 21 crowns within 90 moved in 4 s, up to 0.41 (twice the cherry trees) |
| 9 | Volumetric light | Yes: shafts between the clumps (05, 07, 09), thin mist |
| 10 | Global illumination | Yes: greenish by day, warm lantern light at night (01 to 05); the bounce light was not compared on and off |

| Check | Result |
|---|---|
| 1 Lanes, Kaze at 40 | All 19 lanes, no gap, step or ground through, nothing touched. Jolt 0.3 to 1.1; **one place 1.6**: (-934, -1913), the crest at the west mouth of lane 0 (at 30: 0.5 to 1.0), and 1.4 at (820, -1910). Lanes 12, 15 and 9 again with bamboo: 0.6 to 0.8 |
| Steepest places | All five up from standing still to 40, and down at 40: jolt at most 1.0 |
| 2 Mouths at 30 | All 20, jolt 0.1 to 1.0, no old rail, no lamp in the way |
| 3 Walls | Fence and stone wall at 40 (shallow) and 30 (nearly straight), bollard at 30: car stays in, stays upright, reverses and drives on. Car meet: turns round in one go at 12; faster you touch a lantern pole or the vending machine |
| 4 Bamboo | Every corner of all first-row clumps measured, and of all clumps near the expressway: nothing lower than 14 over a road, none on a road (after correction 5), none through the expressway |
| 5 On foot | All eight stairs up and down from road to road, nowhere stuck, through the gates to the shrine. Highest step 2.5 on the stair at (-447, -2287), planned 1.7: walkable |
| 6 Places | Hall and tea house level, stalls face the road, lanterns lit (03 to 06). Honest words: the best looking region so far. The ground round the shrine is rather bare |
| 7 D03 and mini map | Plot and entrance unchanged; the slope round it differs by up to 1.8 at the far corner (noise of the new ground). The mini map shows all lanes (12) |
| 8 Look | A tunnel along the lanes, closed from the side in the first rows; between them you see through to the next lane. At night the leaves are rather bright. **From high in the air the bamboo stops at 700** and the slope behind looks bare (11); from the expressway you don't notice (08) |
| Old roads | No ground over any road between Kirigaoka and the west (8,123 points) |

| Frame rate, Studio in front, day | Level 21 | Level 3 |
|---|---|---|
| Lane (40, -2345) | 24 | 60 |
| Car meet | 23 | 60 |
| Bamboo Lane (300, -2190) | 24 | 60 |
| Expressway (680, -2200) | 39 | 60 |

- **Nothing reduced:** level 3 is far above 50. **Level 21 is not reliable:** somebody was using the PC. The sakura region measured 25 in the same minutes.
- **More triangles than you counted:** 3.2 to 3.4 million in the lanes at level 21 (everything in view, shadows included), 0.3 to 0.5 million at level 3. You counted at most 0.8 million of bamboo. The shadows of `Leaves` switched off changed almost nothing.
- **Not tested:** phone and iPad, two players, frame rate by night, the script with `ON_EDGE` in a full run.
- **Pictures:** `Previews/2026-12-31_bamboo/` (12). **Next:** the owner saves and publishes only CarGame_MapV2, closes old servers, iPad test (`TestSave` is on in the open place, checked in a playtest), afterwards off again.

## 2026-12-31 — iPad test of the sakura polish and the two new cars (branch `map-v2`): good
- **Result (owner):** done and good. No details on frame rate, places or cars. `TestSave` is off again in the open place (checked); the owner still has to save it.

## 2026-12-31 — Sakura polish built and tested in one go (branch `map-v2`). **For the map Claude: corrections in `SwapCrowns2`, `SakuraPolish` and `BlossomNight`, please keep.** iPad test open
- **Before:** the owner had saved the place, `TestSave` off. Just before it the two cars of `cars-hyper` were put in (finished first, not at the same time). Rojo serves the branch `cars-hyper` now (new driving, brake lights, 20 cars), not `map-v2`. Backup `2026-12-30_SakuraPolish_before.rbxm` (`City`, `ForestKit`). The owner said yes to the exchange.
- **Built:** 14 models uploaded, ids in `ImportCrowns2`. 9,210 trees exchanged, 1,008 of them beside a road. 29 crowns in the city (Shinbaya, Kita, Kirigaoka) are another model and stayed. 14 trees put aside at the lookout, 6 made smaller, 36 lanterns round, 238 columns of the basins raised, 766 new contact shadows, 2,145 tufts of 3,520 places, spray at 4 falls.
- **`SwapCrowns2` takes about 10 minutes**, most of it the lanes. Its message begins with `SwapCrowns:`.

**Corrected**
1. **`SwapCrowns2`, crowns came off the trunk (13):** in a widened tree the crown grew upwards from the ground, but its stem begins on top of the trunk: a gap you could look through. It grows from the top of the trunk now. The 8,066 trees standing there were lowered in place (at most 3.9), then the lanes checked again: 29 turned.
2. **`SakuraPolish`, basins 5 and 6 "DRY":** nothing was deleted. The water was there, but no surface is drawn where ground and water together fill more than the top cell. The bed stays below that now: basin 5 is 2.1 deep.
3. **`SakuraPolish`, spike of ground and water beside a fall (13):** basin 1's box also held the edge of basin 2. Only water at the basin's own level counts now. All eight basins were put back from `SakuraPolish_Terrain_before` first.
4. **`BlossomNight`, crowns stayed dark red by day after a night:** the weak table forgot the tints, then the darkened tint was darkened again. Each look keeps its own tint in the attribute `OwnTint`. 1,645 of 1,645 crowns right again at 13:00.
5. **`BlossomNight`, too dark and brown at night:** `Night` is (198, 168, 160) instead of (150, 122, 118).

**The owner's ten points**

| # | Point | Answer |
|---|---|---|
| 1 | Instancing | Yes: 585 different mesh ids before, 589 after (the two tufts have two parts each) |
| 2 | PBR | Yes: pale stone bed in the basins (06) |
| 3 | Weathering | Yes, but quiet: drifts of longer grass with small flowers (12) |
| 4 | Ambient occlusion | Yes: 766 new contact shadows, the old ones wider; still soft (08, 12) |
| 5 | Refraction | Yes: basins 1.2 to 2.1 deep, the bed shows in the middle, too (06) |
| 6 | Caustics | Yes: the net fades out, no hard squares; faint straight lines inside it only from close above (06, 11) |
| 7 | Subsurface scattering | Yes: with `Glow` the crowns towards the sun are warm pink, without it colder and violet (09) |
| 8 | Wind | Yes: 10 of 30 crowns within 110 moved in 4 s, up to 0.20 |
| 9 | Volumetric light | Yes: shafts between the trees are plain to see now (09), mist at the falls (07) |
| 10 | Global illumination | Yes: warm light under the crowns by day (08), lantern light on the blossom at night (05); the bounce light was not compared on and off |

| Check | Result |
|---|---|
| Crowns close up | Far fewer streaks (01, 02, 08). A few long bright strips are left in the widest crowns and flat sheets right in front of your eyes |
| Lanes | 2 trees a little under 14: (4263, 3946) 13.9 and (-3095, -1701) 13.7. (4354, 4354) is reported with 0.4: that is the giant tree's own island, its blossom hangs about 30 above the road |
| Kaze through the forest | 66 s: Hanazaka down at 45 (jolt 1.1), `hm_2` at 60 (jolt 0.6); nothing touched, no speed drops |
| Night | Softly pink-white, neither violet nor glaring (03, 05) |
| Clock 17 to 20 in 30 s | Six colour steps of 3 % each, no jump to see; 60 fps, 2 frames over 50 ms |
| Lookout | Free view over road, blossom and city, day and night (04, 05). One small tree stands in the middle, below the horizon |
| Basins, pond, lake | Falls end at the water, nothing beside a rim. Basin 6 has a dry strip about 2 wide at its south shore, hidden behind the wall and rocks |
| Lawns | 0 tufts floating; 5 of 2,145 stand on ground that isn't grass. Honest words: natural, rather too few and too fine than too many |
| Lanterns | Round, rings in place, lit at night (10, 11). At night they glow so strongly that they look square from afar |
| On foot | Both trails to the glade (565 and 139 long): free. Round the pond (533): free, but its east end at (1722, 3668) stops at the road's chain, there is no opening |

| Frame rate, Studio in front, day | Level 21 before | after | Level 3 before | after |
|---|---|---|---|---|
| Lowest bend | 49 | 41 | 48 | 55 |
| Lookout | 37 | 43 | 59 | 60 |
| Highway | 43 (test of Hanamori II) | 47 | 60 | 60 |
| Lake shore road | 34 | 35 | 60 | 60 |
| Hanamori forest | 24 | 34 | 60 | 60 |

- **Nothing reduced:** level 3 stays above 50 everywhere. Single measurements, they differ by some fps from run to run.
- **Not tested:** phone and iPad, the lake and Hanamori forest by night, two players.
- **Pictures:** `Previews/2026-12-30_sakura-polish/` (13, left before, right after). **Next:** the owner saves and publishes only CarGame_MapV2, iPad test together with the two new cars (`TestSave` is on in the open place, checked in a playtest), afterwards off again.

## 2026-12-30 — iPad test of "Hanamori II" (branch `map-v2`): good
- **Result (owner):** went good. No details on frame rate or places. `TestSave` is off again in the open place (checked); the owner still has to save it.

## 2026-12-30 — Hanamori II built and tested in one go (branch `map-v2`). **For the map Claude: two corrections in `BuildHanamori2.luau`, please keep. The lookout has no free view (list below).** iPad test open
- **Before:** the owner had saved the place, `TestSave` off, no car work running. Backup `2026-12-30_Hanamori2_before.rbxm` (`City`). 1 picture uploaded, id in `WATERFALL`.
- **Rojo:** keeps serving the branch `driving` (the owner's choice, so that the next publish keeps the new driving), not `cars-in-game`.
- **Built (twice, same numbers):** 185 rows, 82,444 columns shaped, 5 cells left flat, basins at 168.4 / 163.6 / 145.1 / 140.2 / 124.0 / 119.8 / 107.7 / 104.2, lookout at 176.26, 197 steps, 1,747 of 1,756 trees (2 where something stands, 7 on rock faces), 109 pairs, 178 rocks, 120 bushes, 62 lanterns, 523 rails to chains, missing: nothing.

**Corrected in `BuildHanamori2`**
1. **Upper mouth:** `h2_1`'s edge is up to 0.24 higher in the middle than a straight line between the two corners: a small step, jolt once 2.0 and at 60 1.5. The seam has ten pieces now, each at `h2_1`'s own height. No step above 0.1 left at either mouth.
2. **Falls:** the beams stood on edge, a thin line from the front. A beam is as wide as its attachment's Y, so Y points across the water now (09, 10, 11).

**The lookout's view:** the crowns right behind its south edge close it (07). Trees whose tops are over the eye of a standing player (181.5), with the angle: (4227, -2099) 41°, (4133, -2073) 27°, (4167, -2082) 25°, (4203, -2089) 23°, (4256, -2109) 22°, (4093, -2087) 20°, (4261, -2075) 18°, (4098, -2053) 13°, (4100, -2107) 9°; 3 to 4° only: (4234, -2061), (4194, -2060), (4242, -1982), (4195, -1969), (4151, -1964). Nothing removed.

**The owner's ten points**

| # | Point | Answer |
|---|---|---|
| 1 | Instancing | Yes: 585 different mesh ids in the place before and after, 0 new |
| 2 | PBR | Yes: rocks, trunk, slate wall (10, 11) |
| 3 | Weathering | Yes: mossy rocks, uneven steps, trodden trails (10, 14, 15) |
| 4 | Ambient occlusion | Yes, but weak: 200 contact shadows (17) |
| 5 | Refraction | Partly: basins 2.9 to 3.1 deep, the bed shows at the rim, the middle is only dark blue (12) |
| 6 | Caustics | Yes, by `LakeLife` itself; from above the net ends in straight edges, you see the squares (12) |
| 7 | Subsurface scattering | Pictures only (16, 17), not compared with and without |
| 8 | Wind | Yes: all 18 crown parts near the camera moved, up to 0.17 in 8 s, reeds up to 0.08 |
| 9 | Volumetric light | Yes, but very faint (14, 17); spray at the falls hardly visible |
| 10 | Global illumination | Lantern strings light the lookout warm at night (08); bounce weak |

| Check | Result |
|---|---|
| Surface | No hole, no ground or grass through it, no step between triangles, nothing beside the edge deeper than 1.2; no ground over other roads |
| Kaze, whole road | Down at 40: jolt 1.0, up at 60: 1.5, both at the upper mouth, before the correction; elsewhere lower. Nothing touched |
| Mouths at 30, all directions, after it | Upper: 1.3 / 0.8 / 0.9 / 0.6 / 0.7. Lower (not changed): 0.2 to 0.4 |
| All five bends, Shiden, keys, full throttle, without steering and steering into the wall | Never off the road (middle of the car at most 18.7 from the middle line), upright, comes free |
| Banks at (4390, -2110) and (4368, -1770) | End before the highway, no ground on it |
| Lookout | In and out at 25: jolt 0.1 and 0.2; at 42 the car can't get over the south (2 places), east or west edge |
| Stairs on foot, lookout to the last lane and back | 47 s each way, stuck nowhere beside the posts; a car is stopped at all 9 openings |
| Stream | All 8 basins full to the level, no wall of water, all 8 falls end at the water |
| Trees | 1,856 trunks (both models of a pair count), 0 above the ground, none lower than 14 over a lane; white above, pink below |
| D19, mini map | Driveways free; the new road is on it (19) |

| Frame rate, Studio in front | Level 21 | Level 3 |
|---|---|---|
| Lowest bend, day | 49 | 60 |
| Lookout, day / night | 40 / 41 | 60 / 60 |
| Highway, day | 43 | 60 |

- **Frame rate:** nothing reduced, level 3 is fine. Measured before the second build, which changes only the seam and the falls. Level 21 is lower than on the Hanamori streets (47 to 60): 1.3 to 2.4 million triangles.
- **Honest words:** the road through the blossom and the stream with its falls are very nice. Artificial: bright flat sheets in crowns close up, even lawns, square lanterns, the hard squares in the light net; the lookout looks at a wall of blossom.
- **Not tested:** the trails to the glade on foot; two cars side by side.
- **Pictures:** `Previews/2026-12-30_hanamori-2/` (19). **Next:** the owner saves, iPad test (`TestSave` is on in the open place, checked in a playtest), afterwards off again.

## 2026-12-30 — iPad test of "Hanamori streets" (branch `map-v2`): good
- **Result (owner):** done, it was good. No details on frame rate or places. The owner saved the place; `TestSave` is off again in the open place (checked).

## 2026-12-30 — Hanamori streets built and tested in one go (branch `map-v2`). **For the map Claude: changes in `BuildHanamoriStreets.luau` and `ForestLight.client.luau`, please keep.** iPad test open
- **Before:** the owner had saved after the crowns' iPad test, `TestSave` off. Backup `2026-12-30_Streets_before.rbxm` (`City`). 1 picture uploaded, id in `SHADOW`.
- **Built:** 105,955 columns shaped, 237 cells left flat, pond at 12.00, car meet at 17.10, 1,399 of 1,400 trees (one left out at (760, 3273)), 136 near/far pairs, 258 rails to chains, 170 contact shadows, 170 of 172 bushes, 73 lanterns, missing: nothing.

**Corrected in `ForestLight`**
1. **The sun shafts could never be seen:** with `Segments = 1` a beam reads its transparency only at its two ends, and both are 1. Now 10 segments.
2. Then they were bars with hard edges that stood in the open sky. Each shaft is three nested beams now (a third of the strength each), and it is full only below the crowns. `Strength` stays 1 (picture 15: first and now).

**Corrected in `BuildHanamoriStreets`**
1. **Edge of the area:** the mounds ended at the north and east edge (z 3200, x 4396) in steps up to 3.0. They fade out over 32 now: at most 1.7 there. The big steps at (262 to 270, 3921 to 3958) are old, there are no mounds.
2. **Grey ground:** the strips along the road edges had weight 0 and stayed. Everything grey that can be seen becomes short grass, except within 14 of a plot, a house or a tunnel: 22,900 cells.
3. **Doubled at the highway:** 89 posts, chains and edge pieces stood exactly inside those of the avenue. They are left out now.

**The owner's ten points**

| # | Point | Answer |
|---|---|---|
| 1 | Instancing | Yes: 5,065 mesh parts, 0 new mesh ids, 12 colour pictures in all |
| 2 | PBR | Yes: trunk and rock in low sun, pictures 10 and 16 |
| 3 | Weathering | Yes: mossy rocks, bare earth, trodden trails, dark line at the pond (06, 08, 10) |
| 4 | Ambient occlusion | Yes, but weak: 170 contact shadows; you only see them when you compare (13) |
| 5 | Refraction | Yes: the bed shows through the water at level 21 (11) |
| 6 | Caustics | Yes: `LakeLife` lays the net of light on the pond's shallow water by itself (11) |
| 7 | Subsurface scattering | Works on every tree tagged `TreeSwap`, so here too; not compared again here |
| 8 | Wind | The same: works by the tag, measured at the lake and the highway today, not measured again here |
| 9 | Volumetric light | Yes, after the correction: faint, soft, under the crowns only (09) |
| 10 | Global illumination | Yes, but weak: `Bounce` makes the trunk and the ground under a tree a little lighter (14); lantern strings warm at night (07) |

| Check | Result |
|---|---|
| Pond | Level 12.00 everywhere, no shore lower than the water |
| Trees | 0 feet above the ground, 0 in a wall or house; none lower than 14 over a lane |
| Tunnels A and B | No ground over the edge |
| Kaze at 60: `hm_1` / 2 / 3 / 4 / 5 / `r6_access` | Jolt 0.6 / 0.5 / 0.5 / 0.5 / 0.4 / 0.8, nothing touched. `hm_1` at its east end (3711, 3570) once 1.5, repeated 0.7 and 1.1 |
| Car meet | In and out at 25: jolt 0.2. At 40 against the south side (5 places, also the post), west and east: always stopped |
| Entrances of D15 to D18 and D23 | All 20 driveway pieces free |

| Frame rate, Studio in front | Level 21 | Level 3 |
|---|---|---|
| `hm_1`, day | 55 | 58 |
| Pond, day | 47 | 60 |
| Car meet, night | 48 | 60 |
| Lake lawn, day (`ForestLight` runs there too) | 60 | 60 |

- **Price of `Shafts` and `Bounce`:** none to measure (`hm_1` 55 and 55, pond 47 and 47 with and without). Nothing reduced. Readings with a hiccup of the PC (28 to 46) were repeated.
- **Honest words:** the best region so far. What still looks artificial: flat bright sheets in the wide crowns close up; violet blossom at night; the lawns between the groups are very even; the lantern strings' white light boxes are a bit square.
- **Not tested:** the trails and the pond on foot.
- **Pictures:** `Previews/2026-12-30_hanamori-streets/` (16; most of them from before the doubled posts were left out). **Next:** the owner saves, iPad test (`TestSave` is on in the open place, checked in a playtest), afterwards off again.

## 2026-12-30 — iPad test of "New cherry crowns, grass round the drift track" (branch `map-v2`): good
- **Result (owner):** went good. No details on frame rate or trees. `TestSave` is off again in the open place (checked); the owner still has to save it.

## 2026-12-30 — New cherry crowns in both forests, grass round the drift track (branch `map-v2`). **For the map Claude: change in `FixDriftGround.luau`, please keep.** iPad test open
- **Before:** the owner had saved the drift track (checked in the opened place: 105 wall cores, floodlight range 110) and calls its iPad test good, without details. `TestSave` off. The owner said yes to the exchange. Backups: `2026-12-30_Crowns_before.rbxm` (`City`), `2026-12-30_Crowns_ForestKit_before.rbxm`. 4 pictures and 12 models uploaded, ids in `ImportCrowns.luau`.
- **Grass:** 51,483 columns of paving changed, a second run changes nothing. **Corrected in `FixDriftGround`:** grey patches stayed along the road edges, they are `Asphalt`, not `Pavement`. Inside the two blocks they become short grass too (5,604 columns); after it 72 of 4,610 sampled grey points were left, under the road edges. High grass touches only the feet of masts, nothing else. No forecourt lost.
- **Crowns:** 6,126 trees exchanged (near and light ones and the stored ones), 30 turned; second run: 0. Sizes are the same as before to the stud. "Still lower than 14: 1 (4354, 4354)" is the giant tree on the circle itself, its blossom begins 24 above its foot: a false alarm.
- **Honest look:** much better. Round clouds instead of roof tiles, no black twigs. Close up some single bright sheets still show edge-on, most on the wide crowns of the Hanamori highway (layers, a little smeared). By day not too pink, not dark inside; at night quite strong pink to violet, as before.

| Check | Result |
|---|---|
| Near to light (switch at 288, seen 22 before and after, zoomed) | Hardly visible |
| Wind | Lake: crowns up to 0.45, boats 0.19. Highway: up to 0.31. Crowns stay on the trunk |
| Glow | Works towards and away from the sun, no pink spots |
| Kaze at 60 round the lake, both halves | Never touches anything; jolt 0.8 and 2.5 (the 2.5 at (-1847, -2220), at the end of my route; the road wasn't changed) |
| Kaze at 60, Hanamori highway x 700 to 4000, and the forest road north of it (x 514 to 3115) | Never touches anything, jolt 0.3 and 0.6 |

| Frame rate by day, Studio in front | Level 21 (before) | Level 3 (before) |
|---|---|---|
| Lake road | 57 (60) | 60 (60) |
| Lawn | 60 (60) | 60 (60) |
| Jetty | 52 (53) | 60 (60) |
| Hanamori highway | 54 (58) | 60 (60) |
| West bend of the drift track, with the grass | 51 (48) | 55 (60) |

- Nothing was reduced (`SwapAt`, inner limit as they were). Readings with another window in front or with a hiccup of the PC (15 to 48) were thrown out and repeated. Frame rate at night not measured (not asked).
- **Pictures:** `Previews/2026-12-30_new-crowns-built/`. **Next:** the owner saves; iPad test with `TestSave` on; afterwards off again.

## 2026-12-30 — Drift track between Kita and Nishi built and tested (branch `map-v2`). **For the map Claude: changes in `BuildDriftTrack.luau`, please keep; one question.** iPad test open, drifting still to be tested
- **Before:** the owner had saved the lake; `TestSave` off. Backup: `2026-12-30_Drift_before.rbxm` (`City`). 2 pictures and 1 model uploaded for the owner, ids in `ImportDriftKit.luau`.
- **Built:** as in your dry run: plane 0.60 over the plan, 105 tyre walls, 411 kerbs, 59 skid mark plates, 11 masts, 65 bushes, 394 of 396 trees (2 left out because something stands there). Nothing missing, nothing on the track. 51 pieces of the old turning pad are in `Drift_Removed`.
- **0 rails cut at `drift_lane`:** there is no rail within 90 studs of the opening, the way is free.
- **Changed in `BuildDriftTrack`:**
  1. **Gravel:** `Pebble` is no terrain material, Roblox silently made tall grass of it. Now `Limestone`.
  2. **Height of the ground:** measured on flat test pads, the surface lies **2 above the filled height** (cell base + 2 + 4 x occupancy). Your script filled up to the wanted height and corrected in six passes, which left bumps of up to 0.9 beside the tar (a car at 60 jumped by 7.5). It now fills 2 lower, exact at once. **Probably useful for your other ground scripts.**
  3. **Edge of the tar:** the ground beside it is almost level (0.35 lower right at the edge). Where earth still stands above the tar, up to three more passes lower only those columns.
  4. **Reruns** start from `Drift_Terrain_before`.
  5. **Tyre walls** have an invisible core, 14 high: a car at 90 rose 8.5 at the tyres alone, which are 4 high.
  6. **Floodlights:** range 110 instead of 60; from masts 52 high the light only reached their feet.
  7. **Gantry:** `LightingController` darkens labels by day, the name could not be read. The label sits in a frame now and keeps its colour.
- **Question for the map Claude:** much of the infield and the ground under the wood is grey paving (`Pavement`), there before this step; your plan shows green (pictures 07 and 08; hard straight edge to the grass in the west bend). Left as it is. Should it become grass, and how far out?

| Check | Result |
|---|---|
| Surface | 21,372 points on the tar: no hole; no earth above the tar on a grid of 1 stud |
| Skid marks | Along the track, bent the way of the bend; `TURN` stays 0 |
| Kaze, a lap each way at 60 | Jolt 0.6 and 0.6, no touch (60 fps) |
| Over the edge of the track at 60 (kerbs, one white line) | Seven of nine places: jolt 0.6 to 1.4 (56 to 60 fps). With the whole car off the track: 1.5 to 1.9 at the white line near (-1865, 693), 1.9 once in the gravel at (-2053, 1024) |
| In by `drift_access`, out to `drift_lane`, back in, out again, at 40 | Jolt 0.7, 0.5, 0.3, 0.5 (58 to 60 fps) |
| Tyre walls | Five hits, three at 60, one at 77, one slanting at 90: always stopped, bounced up 2.4 to 3.5, never over; reversed and drove away each time |
| **Drifting** | **Not tested. The car still has the old handling; repeat this check with the new driving** |
| Gantry | Readable from both sides, day and night; 18 clear by the numbers of the script. Start lights face the cars that come to the line |
| Night | Floodlights light the bends, shafts faint; 0.86 unchanged |
| Trees | None touches a road or building, nearest 218 from Dealership D05. 11 trees and bushes have up to 0.5 of air under one side. As a wood it looks thin on the paving |

| Frame rate, Studio in front | Level 21 | Level 3 |
|---|---|---|
| Start line, day / night | 49 / 51 | 60 / 60 |
| West bend, day / night | 48 / 46 | 60 / 60 |

- Your limit counts at level 3, so nothing was reduced. Level 21 draws up to 2.3 million triangles in the west bend.
- **Void readings:** 15 fps while another window was in front; repeated.
- **Pictures:** `Previews/2026-12-30_drift-track/`. **Next:** the owner saves; then the iPad test (`TestSave` is still off, nothing published), and drifting with the new driving. `NEXT_CROWNS.md` not started.

## 2026-12-30 — Phone test of "Sakura S2, step 3" (branch `map-v2`): good
- **Result (owner):** went good. No details on frame rate, trees or water. `TestSave` is off again in the open place (checked); the owner still has to save it.
- **Next:** the drift track (`NEXT_DRIFT.md`), which waited for the lake island.

## 2026-12-30 — Sakura S2, step 3: island, shore path, lawn, boats and pagoda built and tested (branch `map-v2`). **For the map Claude: changes in `BuildLakeShore.luau` and `LakeLife.client.luau`, please keep.** Phone test open
- **Before:** the owner had saved step 2; `TestSave` off. Backup: `2026-12-30_S2c_before.rbxm` (`City`). 1 model and 4 pictures uploaded for the owner, ids in `ImportLakeKit.luau`.
- **Built:** as in your dry run (70 steps, 12 gates, 9 benches, 43 lanterns, 26 blankets, 5 boats, 4 openings), nothing missing, nothing aground or closed.
- **Light on the lake bed:** `"Bed"` can't be seen through the water, neither at level 21 nor at 3. `"Water"` works, and the tiles join without breaks (`SignU`, `SignV` stay 1). It is the default now (picture 12).
- **Changed in `LakeLife`:** tiles only where all four corners are water (the net lay on the shore); strength on the water 0.27 instead of 0.35 (at level 3 it looked like a swimming pool).
- **Changed in `BuildLakeShore`:**
  1. **Heights:** a rerun measured the ground it had levelled itself, and the tea house rose by 0.7. The heights of the first run are kept now (attributes `car`, `tea`, `pagoda` on `LakeShore_Terrain_before`); three reruns gave the same.
  2. **Stone posts:** a car at 40 jumped over one. Each has an invisible core now, 10 high.
  3. **Boats** float 0.27 higher: when they rocked, water showed inside.
  4. **Red gates:** a tree stood in the first gate; trunks in the gates and their steps move away now. The black feet reach deeper, they hovered on the slope.
  5. One bunch of reeds that grew at a boat moves away.
- **Seen, left as it is:** from the lake road the trees hide the pagoda almost completely; it shows from higher up. Some crown sheets hang down to the lawn (your new crowns).

| Check | Result |
|---|---|
| Car park | In and out at 25: jolt 0.4 and 0.2, no step, no rail in the way |
| Stone posts, car at 40 | Stop the car at all three openings and at the lawn |
| Walk | All paths to the end, the steps down and up, jetty, bridge, tea house, pagoda: never stuck |
| Paths | Look like trodden earth, with ragged edges |
| Trees near the buildings | 0 feet above the ground, none cut by a building |
| Boats | Four afloat, dry inside, one on the shore |
| Wind | Crowns move up to 0.43, reeds 0.44, boats 0.18; also at the Hanamori highway. Numbers unchanged |
| Glow | Crowns a little warmer towards the sun, no pink spots. `Brightness` unchanged |

| Frame rate, Studio in front (effects on / off) | Level 21 | Level 3 |
|---|---|---|
| Lawn, day | 60 / 60 | 60 / 60 |
| Jetty, day | 53 / 56 | 60 / 59 |
| Lake road, day | 60 / 60 | 60 / 60 |
| Lawn, night | 60 / 43 (a hiccup of Studio, not repeated) | 60 / 60 |

- **Pictures:** `Previews/2026-12-30_lake-shore/`. The pagoda (05) and the car park (09) were taken before the small corrections. **Next:** the owner saves and publishes for the phone test (`TestSave` is on in the open place, checked in a playtest); afterwards off again.

## 2026-12-30 — Phone test of "Sakura S2, step 2" (branch `map-v2`): good
- **Result (owner):** went well. No details on frame rate, water or trees popping up. `TestSave` is off again in the open place (checked); the owner still has to save it.

## 2026-12-30 — Sakura S2, step 2: lake forest, roads, circles and shore built and tested (branch `map-v2`). **For the map Claude: changes in `BuildLakeForest.luau`, please keep.** Phone test open
- **Before:** step 1 was saved (the new lake was still there after a restart of Studio); `TestSave` off. Backup: `2026-12-30_S2b_before.rbxm` (`City`). 3 pictures and 12 models uploaded for the owner, ids in `ImportForestKit.luau`; nothing left "without id".
- **Built:** 2,804 of 2,827 trees (19 left out because something stands there, 4 on rock), 365 near/far pairs, 20,880 columns with petals, 140 rocks, 82 reeds, 70 lilies, 295 bushes, 93 lanterns, 739 rails into chains, 3,400 road pieces. Nothing missing.
- **Changed in the script:**
  1. **Shore line saved:** the petal painting used `ReadVoxels`/`WriteVoxels`. Where ground and water share a cell they lose the water (514 such cells in one tile of 128), so it would have broken the shore of step 1. It now uses `ReadVoxelChannels`/`WriteVoxelChannels`. **Please use these for all ground near water.**
  2. **Tree feet:** 14 trees on steep banks had more than 1 stud of air under one side (worst 2.5). A foot now goes down to the ground on its lower side: 0 left.
  3. **River bridge:** `lake_loop_br1` isn't in your road list, so a dark deck lay in the middle of the pale lake road. The deck has the warm colour now; the concrete parapets stay.
  4. **Pine circle:** blades of `Grass` stood through its edge; the ground round both circles is `LeafyGrass` now.
- **What looks artificial:**
  - The crowns of the `Sakura_Fractal` trees are large flat sheets. From below and from the road they are lovely; from crown height you see the sheets (picture 10).
  - Sheets seen exactly from the side show as thin white streaks (left and right in picture 01).
  - From 1,150 up most inner trees are hidden by `FarHide` (picture 08). Nobody sees that from the ground.

| Check | Result |
|---|---|
| One wood, day and night | Yes; night with the lanterns is the best view |
| Trees at the water | Lean out over the lake: 27 of 28 matched; the other one stands by the north brook. Turn unchanged |
| Lanes | Nothing below 14; 37 turned, 60 stepped back (your limit: more than 60) |
| Circles, two rounds at 40 | PASS, jolt 0.1 (lantern) and 0.2 (pine); no grass through, no ditch or black pad seen |
| Roads | No visible rail left on our roads; Dealership D01 is free |
| Shore | Rocks in the ground, reeds in the shallows, lilies float |
| Kaze at 60 | Lake road whole round 1.2 and 0.8, `lake_link` 1.3, `hz_w3` 1.4 and 0.5; 0 server errors |
| Frame rate, Studio in front | 60 at level 21 and 3 at (-3400, -1800), on the lake road and from the south shore; lake road at night 60 and 60. No limits reduced |

- **Void readings:** 15 to 44 fps while another window covered Studio; repeated.
- The drives and the night frame rates were done before the last small change (grass at the circles), except `hz_w3`, first half.
- **Pictures:** `Previews/2026-12-30_lake-forest/`. **Next:** the owner saves and publishes for the phone test (`TestSave` is on in the open place, checked in a playtest); afterwards off again. Then `NEXT_S2c.md`.

## 2026-12-30 — Sakura S2, step 2: forest, roads, rocks and reeds of the lake, data, scripts and task (branch `map-v2`, map Claude). Not built yet
- **Made:** `Data/lake_forest.json`, `Tools/BuildLakeForest.luau` (from the corrected `BuildForest.luau`), more models in `ImportForestKit.luau`, `Tools/lake/plant.py`. All corrections of step 1 kept.
- **Tested:** only outside Studio, with a stand-in for the place: nothing missing. At most about 1.47 million triangles in all directions within the hiding distances. Next: `Docs/NEXT.md`.

## 2026-12-30 — Sakura S2, step 1: ground and water of the lake built and tested (branch `map-v2`). **For the map Claude: changes in `BuildLakeGround.luau`, please keep**
- **Before:** the owner had saved; `TestSave` off. Backup: `2026-12-29_S2a_before.rbxm` (`City`); old ground in `ServerStorage.Lake_Terrain_before`. The owner went to sleep and left the choices to me.
- **Nothing in the way:** none of the 2,159 parts and attachments round the lake stands on the new ground.
- **Built:** 57,220 columns from the data, about 1,000 more from the corrections. A second run gives practically the same.
- **Changed in the script:**
  1. **Crash:** `ReadVoxelChannels` also returns a `Size` entry, which the write refuses. Only the three channels are written now.
  2. **Wall by the south-east road:** the data has the ground there at +45 to +60, the road stands at +110 (about x -1930, z -2180 to -1980). It cut a wall about 45 high beside the road. Now a rock bank with some grass goes up to it (895 columns). The south-east brook lay on that bank, so only its lowest end is left: **two real brooks and a stub, not three**. Your `terrain.py` probably takes the height near the road from the wrong ground there; please check before you plant this side.
  3. **River:** it isn't in the data, and its water stood up to 8 above the lake. Its last 195 studs now have a bed; the water is level with the lake for 91 studs, then rises evenly (0.085 per stud).
  4. **Specks:** 31 single columns of the old lake inside the new shore take the mean of their neighbours.
  5. **Bed:** sand next to mud showed as a hard white line in the water. Now sand in the shallows, `Ground` below, then mud, with ragged borders.
- **Water settings unchanged:** docks and sea are calmer and a little greyer than before, not worse (picture 08).

| Check | Result |
|---|---|
| Shape against `Lake_map.jpg` | Bays, big island and islets as planned; river without a step |
| Shore line, five places and more | Clean; dark wet band, sand in flat bays, rock on steep banks |
| Heights | 556 of 58,222 columns more than 1 off, mostly on steep rock; worst 28.1 at the river bank (-3242, -2618) |
| Level 3 | Water stays clear enough to see the shallows |
| Brooks | Water lies in them, not above the banks |
| Lake road | 348 points under and beside it: 0 changed. Drive at 60, whole round: PASS, jolt 1.4 and 1.0, 0 server errors |
| Swimming | Swims in and walks out on the south shore, at two places |
| Frame rate, south shore looking north | 60 at level 21, 60 at level 3 (no trees there yet) |

- **Void readings:** 15 to 36 fps while Studio was not in front; repeated with it in front.
- **Pictures:** `Previews/2026-12-29_lake-ground/`. No phone test yet, it comes with the forest. **Next:** the owner saves; step 2 from the map Claude.

## 2026-12-29 — Sakura S2, step 1: ground and water of the lake, data, script and task (branch `map-v2`, map Claude). Not built yet
- **New rule of the owner:** ten points of realism for all map work, `City/Map/Docs/REALISM.md`.
- **Made:** `Data/lake_ground_1.json`, `_2.json`, `Tools/BuildLakeGround.luau`, `Tools/lake/export.py`. On `props`: `Shore_Rocks` with baked weathering and occlusion, `Sakura_Fractal` with occlusion in the crowns (for step 2).
- **Tested:** only outside Studio: every column decoded, heights and water right. Next: `Docs/NEXT.md`.

## 2026-12-29 — Sakura S2, Lake Sakuya: plan for the owner (branch `map-v2`, map Claude). Waits for his yes, nothing to build yet
- Pictures: `Previews/2026-12-29_lake-plan/`; scripts `Tools/lake/`.
- Version 2 (owner: more realism by noise displacement, procedural modelling, fractal branching): shore, bed, banks and islets from noise (`terrain.py`), brooks and trees from fractal branching, rocks, reeds and lilies by rule. New models on `props`: `Sakura_Fractal`, `Shore_Rocks`, `Shore_Reeds`, `Water_Lilies` (checks passed, not in Roblox yet). Pictures are Blender renders with the real models, not the game. `Docs/NEXT.md` is still the finished S1b task.

## 2026-12-29 — Phone test of "Sakura S1b" (branch `map-v2`): good
- **Result (owner):** went well. No details on frame rate or trees popping up. `TestSave` is off again in the open place (checked); the owner still has to save it.

## 2026-12-29 — Sakura S1b: polish built and tested (branch `map-v2`). **For the map Claude: changes in `BuildForest.luau`, please keep**
- **Before:** `TestSave` off (checked). Backup: `2026-12-29_S1b_before.rbxm` (`City`). 3 petal pictures uploaded for the owner, ids in `ImportForestKit.luau`. `TreeSwap` installed again.
- **Built:** 2,865 of 2,873 trees (the same 8 left out), 401 near/far pairs, 397 petal pictures under trees, nothing missing.
- **Over your limit of 40, by one:** 136 trees turned, 60 stepped back; 41 of the 60 are highway trees (2 to 10 studs). The owner was asked and said go on. No gaps seen in the avenue.
- **Changed in `BuildForest.luau`:**
  1. **Crash:** the loop over `mats` also met its `Size` entry and stopped the build; now `ipairs`.
  2. **Road colour:** (186, 158, 134) still came out grey, blue in the shade. `WARM` is now (205, 160, 112), chosen by eye next to your drawing.
  3. **Rope:** the ray met the trunk's collision hull, which reaches round the roots, so the rope stood off the tree. It is now measured on the real mesh.
  4. **Petal pictures:** 17 of 399 on the banks of the highway were more than a third under or above the ground. A picture now shrinks until it fits, or is left out (2). 0 bad ones left.
- `widen` unchanged: the leaves look much as in S1.

| Check | Result |
|---|---|
| Look, day and night | One wood from above and on the highway; road warm beige; nothing burned white at night. On the trail you still see single trees |
| Petal pictures | Median 0.3 above the ground, 1% of the points under it; no flicker seen in the still pictures |
| Branches over the lanes | The script finds none under 14. My own check finds one at 9.8, at the edge of the turning place of `beach_rd` (210, 4403), not on the highway; left as it is |
| `sf_1` at 60 / `sf_2` at 50 / two rounds of the circle at 50 / highway at 120 | PASS: jolt 0.5 / 0.3 / 0.2 / 0.5, no touch |
| Server errors | 0 |

| Frame rate, Studio in front | Level 21 | Level 3 |
|---|---|---|
| `sf_1` by day | 58 | 60 |
| Middle of the forest by day | 60 | 60 |
| Highway (2020, 4004) by day | 58 | 60 |
| Highway by night | 60 | 60 |

- Readings of about 15 fps came while Studio was not in front; they were thrown away and repeated. Triangles up to 1,118k (level 21, forest) and 516k (level 3). No limits changed.
- **Pictures:** `Assets/Previews/2026-12-29_sakura-forest-2/`.
- **Next:** the owner saves, then the phone test. `TestSave` is on in the open place for it (checked in a playtest).

## 2026-12-29 — Phone test of "Sakura S1" (branch `map-v2`): good
- **Result (owner):** good. No frame rate numbers. `TestSave` is off again in the open place (checked); the owner still has to save it.

## 2026-12-29 — Sakura S1b: polish, scripts and task (branch `map-v2`, map Claude). Not built yet
- **Made:** wider crowns, petals that thin out, softer ground, warmer road, broader old tree, weaker lanterns (`BuildForest.luau`), petal pictures in `TreeSwap.client.luau`; 3 pictures on `props`. All corrections of S1 kept.
- **Tested:** only outside Studio, with a stand-in for the place. Next: `Docs/NEXT.md`, then the phone test.

## 2026-12-29 — Sakura S1: Hanamori cherry forest, cherry highway, circle (branch `map-v2`). **For the map Claude: changes in `BuildForest.luau`, please keep**
- **Before:** `TestSave` off (checked), the owner confirmed the save of K3. Backup: `2026-12-29_S1_before.rbxm` (`City`). `Salt` is used nowhere on the map.
- **Uploaded** from `props` for the owner: 13 pictures, 11 models; ids are in `ImportForestKit.luau`. Nothing without id, feet at 0, sizes as expected.
- **Built:** 2,865 of 2,873 trees (8 left out, something stands there: 7 near `beach_rd` between x 72 and 283, 1 at (4469, 4035)), 401 near/far pairs, 206 petal sources, 277 bushes, 69 lanterns, 361 rails turned into chains, 798 road pieces coloured, nothing missing. Circle: grade 0.0054. `ForestPetals`, `TreeSwap` and `FarHide` installed.
- **Changed in `BuildForest.luau`:**
  1. **Circle, ground:** it came through the disc everywhere, 0.8 above it. The visible surface of terrain lies up to 2 higher than the filled part of a cell says. The script now measures the ground and corrects it until it is right: nothing comes through, the ground meets the stone edge within 0.5.
  2. **Low branches:** 127 trees hung lower than 14 over the lanes, the lowest at 6. The script reads the real shape of each crown and turns such a tree on its foot; if that is not enough it steps it back up to 10 and takes some of its lean away. 77 turned, 50 stepped back, 0 left lower than 14. Your positions of all others are untouched.
  3. **Chains hold a car:** at 40 and a steep angle Kaze climbed over the invisible rail (3 high). It does the same at the old rails west of the avenue. Behind the chains there is now an invisible wall 9 high (`ChainWall`), also round the circle.

| Check | Result |
|---|---|
| Look, day and night | Reads as a forest; close to your drawings. Highway: crowns lean over the road, open sky in the middle as in your picture. At night the blossoms are bright, but nothing glows |
| Grey rails, black asphalt | None left in the region; the highway keeps its old look west of x 302 and east of x 4402 |
| `sf_1` at 60, whole length | PASS: jolt 0.7 |
| `sf_2` at 50, two rounds of the circle, out again | PASS: jolt 0.7 |
| Highway at 120, end to end | PASS: jolt 0.8 |
| Push against the chain at 40 | Held after change 3. In one of two pushes the car tipped over |
| Trunks | None on a road, rail or building, none floating; a trunk stops the car |
| At 60 and 120 | No missing tree and no visible change in six pictures taken while driving |
| Petals in the air | 7 on near the camera, on again after going away and back |
| D16, D17, D18, car spawn point at the circle | Free |
| Server errors | 0 |

- **Frame rate: open.** The owner needed the PC, so Studio was not in front and limits itself to 15 fps. Triangles by day at level 21 / 3: `sf_1` 886,000 / 511,000; middle of the forest 1,148,000 / 448,000; highway 800,000 / 521,000. That is about as much as Kita, which ran at 60. Limits are unchanged.
- **What looks artificial, honestly:** the petals painted on the ground are flat, evenly pink patches, like paint, most of all in shade; the grass between the trees is very clean; from above the crowns on the open ground stand apart like balls. The road looks more grey than beige in daylight.
- **Not tested:** phone, a person driving, several players, a sapling under the wheels, the highway's frame rate by night.
- Pictures: `Assets/Previews/2026-12-29_sakura-forest/`.
- **Next:** the owner saves, then the phone test with the test save.

## 2026-12-29 — Sakura S1, Hanamori cherry forest: data, scripts, task (branch `map-v2`, map Claude). Not built yet
- **Made:** `Data/hanamori_forest.json` (2,524 trees grown by `Tools/sakura/forest.py`, petals, trails, clearings, rocks), `Tools/ImportForestKit.luau`, `Tools/BuildForest.luau`, `Tools/ForestPetals.client.luau`. `TagFarHide.luau` now leaves the forest's own limits alone. On `props`: two paler blossom pictures and a petal.
- **Tested:** only outside Studio, with a stand-in for the place: all trees placed, names and lean right. Look, ground and frame rate are open: checks in `NEXT.md`.
- **Version 2 (evening, owner's wishes):** the highway x 302 to 4402 as a cherry avenue with posts and chains; the end of `sf_2` as a circle with an old tree; now 2,873 trees; new `Tools/TreeSwap.client.luau` (roadside trees: full detail near, light model far).
- **Version 3:** posts and chains, stone edge, warm road and petals on every road of the region (`sf_1`, `sf_2`, `beach_rd` too); hedges and lanterns along `sf_1` and `sf_2`. The owner wants the same in all later sakura regions.
- **Next:** `Docs/NEXT.md`. Plan: `Previews/2026-12-29_sakura-forest-plan/`.

## 2026-12-28 — Owner's test of "Kita K3" (branch `map-v2`): good
- **Result (owner):** good.

## 2026-12-28 — Kita K3: pavements, lines, crossings, lamps on the main streets (branch `map-v2`). **For the map Claude: changes in `FinishKitaStreets.luau` and `BuildKita.luau`, please keep**
- **Before:** `TestSave` off (checked), the owner confirmed the save. Backup: `2026-12-28_K3_before.rbxm` (`City`); terrain in `ServerStorage.Kita_K3_Terrain_before` (16 pieces, attribute `corner` in cells).
- **Built:** 2,084 plain parts, 658 of 658 lines, 77 of 77 lamps, nothing missing. `TagFarHide` run again (658 lines).
- **Changed in `FinishKitaStreets.luau`:**
  1. **Grass came through the pavement** at 1,191 of 14,250 measured points, up to 1.5 high: terrain is smooth, a lowered column beside a high one still slopes up. The ground is now measured and lowered again until nothing comes through. 2 points left, 0.01.
  2. **Ditches:** 408 of the measured points beside the pavement lay in a slot between it and a house's stone foot, 1 to 3 wide and up to 3 deep. New: 162 paving strips up to the houses, and ground filled up where nothing is built. 26 points left, the longest about 5 long at (-1033, -880).
  3. **Six lamps were missing** because old guard rails stand there (`drift_loop`, `hanazono_rd`). They now stand up to 4.5 further back, behind the rail. The rails stay.
  4. Two corners found no asphalt beside them and fell to the ground (a crack at (-1516, -108)): they take the nearest asphalt.
  5. Corner triangles take the height of the straight piece they start from.
- **Changed in `BuildKita.luau`:** bath house without the invisible slope: `Body` has no collision, invisible boxes stand for floor, walls, tubs, lockers, benches and posts (`BATH`). Set directly on the finished house; the script compiles, a full rebuild was not run. The little washing stools can now be walked through.

| Check | Result |
|---|---|
| Look by day and night | Big crossing, arcade corner, lantern stairs, lane mouths, tunnel: clean; lamps warm, not white |
| Door ways across the pavement | No step over 1.25, nothing blocked (the 4 porch fences as before); no lamp in a way, on a lane or on a crossing |
| `kita_3` and `kita_2` at 60, whole length | PASS: jolt 0.5 and 0.3 |
| Two wheels over the kerb at 45 | PASS: jolt 0.8 and 0.2. Closer than about 3.5 to a lamp post the car hits it, as it should |
| Into `garden_1`, `nw_1`, `temple_n` at 35, tunnel at 45 | PASS: jolt 1.4, 1.4, 1.2, 1.0 |
| Dealership D20 | Driveway and door free |
| On foot, in and out | PASS: bath house round the tub and along the lockers, inn, arcade, salon, all 14 bars |
| Server errors | 0 |

| Frame rate at night, Studio in front | Level 21 | Level 3 |
|---|---|---|
| Big crossing | 60 fps, 1,008,000 triangles | 60 fps, 603,000 |
| Lookout to the west | 60 fps, 875,000 | 60 fps, 697,000 |

- **Seen, not changed:** at the corners with the steep `drift_loop` steps of about 1 remain between two pavement pieces ((-1020, -648) 1.7, (-1044, -984) 1.3, (-1032, -792) 1.4, (-1032, -576) 1.0), and a pavement edge up to 2.2 beside the mouth of `ne_2` at (-1020, -816). That is more than the 0.6 of the plan; a player walks or jumps over it.
- **Not tested:** phone, a person driving, several players.
- `TestSave` is off again (checked). Pictures: `Assets/Previews/2026-12-28_kita-k3/`.
- **Next:** the owner saves (does not publish).

## 2026-12-28 — Phone test of "Kita K2" (branch `map-v2`): good
- **Result (owner):** good. `TestSave` is off again in the open place (checked); the owner still has to save it.

## 2026-12-28 — Kita K2: all buildings, the last district (branch `map-v2`). **For the map Claude: changes in `BuildKita.luau` and `ImportKitaKit.luau`, please keep**
- **Before:** `TestSave` off (checked), the owner confirmed the save of K1. Backup: `2026-12-28_K2_before.rbxm`.
- **Uploaded** from `props` for the owner; all 35 ids are in `ImportKitaKit.luau`.
- **Built:** 242 of 242 buildings, 167 trees, 37 poles, 32 ways with steps, 1,312 plain parts, nothing missing. `TagFarHide` run again (Kita 568 parts).
- **Changed in `ImportKitaKit.luau`:**
  1. `Kita_HillHouse`: the file's origin lies 13 studs beside the middle of the house; it is centred now (`centre`).
  2. **Glow was too bright** (windows, paper doors, salon and arcade walls white): amber 0.7 → 0.3, paler houses and rooms 0.7 → 0.2, music hall 0.15 → 0.05 and its room 1 → 0.3.
- **Changed in `BuildKita.luau`:**
  1. All lamps in and around the buildings at 40 % of the planned strength (`LIGHTS`), lantern strings 0.7 → 0.3.
  2. No floor lies lower than its street any more, and every way starts on the street's slab. Before, 106 door ways were blocked and 39 had a step over 1.25; now 4 (the houses' own porch fences) and 0.
  3. Walls and rails beside a street open where a way to a door crosses them (31 opened, originals in `Kita_Removed`). Paths to the arcade (front and south), bath house, bars and temple hall; a slab joins the stair to the inn and the salon.
  4. A red gate stood in the mouth of the third stair; gates move along the stairs to a free place.
  5. **Fire tower:** Roblox closed the hatch in the platform. The body has no collision now, invisible boxes stand for platform, rails, room and legs; the steps keep their own.
  6. Ground is dug finer and with a short wait between passes (no grass in open buildings). Trees stand at least 4 from streets, steps and paths.

| Check | Result |
|---|---|
| Buildings in each other, on a street, grass in open buildings | None found |
| Look by day and night | Windows amber or pale, not white; salon pink; signs and lanterns lit |
| Walk with a real character, in and out | PASS: inn, arcade (front and south), salon, bath house, music hall onto the stage, tea house, all 14 bars, playground |
| Fire tower | PASS: to the top in 16 s and back |
| Lantern stairs through the gates, red bridge, ten steep door ways | PASS |
| Hill road at 45, both ways | PASS: jolt 1.8 and 1.7; my test driver brushes the low wall |
| All 12 lanes at 45, alley at 20, tunnel at 60 | PASS: jolt at most 1.2, 0.7 and 1.5; nothing touched |
| Server errors | 0 |

| Frame rate at night, Studio in front | Level 21 | Level 3 |
|---|---|---|
| Lookout to the west | 60 fps, 1,221,000 triangles | 60 fps, 668,000 |
| Big crossing at the arcade | 60 fps, 700,000 | 60 fps, 499,000 |
| Alley | 60 fps, 271,000 | 60 fps, 215,000 |
| Foot of the lantern stairs | 60 fps, 150,000 | 60 fps, 141,000 |

- The light was lowered last. The new values were set directly on the finished houses and the kit, without running the two scripts again from the start; only numbers changed in them.
- **Seen, not changed:**
  - The two wide main streets have no lines, pavement or lamps of their own; next to the houses they look empty, and dark at night.
  - The ground in front of the arcade's corner is ragged: a grey ditch between street and forecourt.
  - Bath house: over the lockers and the bench at the left wall lies an invisible slope (collision), about 12 studs deep. The big tub's rim is 2.2 high: walk round it or jump.
  - The tea house's foot reaches 1.3 over the edge of `nw_3`, 0.5 high. The drive there was clean.
- **Not tested:** phone, a person driving, other cars than Kaze, several players.
- Pictures: `Assets/Previews/2026-12-28_kita-k2/`.
- **Next:** the owner saves, then the phone test with the test save.

## 2026-12-27 — Kita K1: hill, roads, stairs, tunnel (branch `map-v2`). **For the map Claude: changes in `BuildKitaGround.luau`, please keep**
- **Before:** `TestSave` off (checked), the owner confirmed the save. Backup: `2026-12-27_K1_before.rbxm` (`City`; the untouched terrain is in `ServerStorage.Kita_Terrain_before`, 16 regions).
- **Uploaded** from `props`: 3 models, 12 pictures; ids are in `ImportKitaKit.luau`. Sizes as expected.
- **First look:** only old streets, their kerbs and the dealership D20 stood in Kita's area, nothing inside the blocks that change.
- **Built:** 16 streets, 46,468 ground columns (up to 38.5 higher, 11.6 lower), 163 steps, 34 tunnel pieces, 81 lamps, 69 lantern posts, 2,141 plain parts, nothing missing. `TagFarHide` run again.
- **Changed in `BuildKitaGround.luau`:**
  1. **Lookout:** the hill road ended 0.9 (up) and 1.4 (down) below the yard, and the wall stood in both mouths. The road now runs flush into the yard; walls and rails leave the street free (`free`).
  2. **Lanes that join a sloping street of Kita** were flat and up to 2.0 too low. They now lie in that street's surface until they have left it, then go back to their own height over 60 (`start`, `near`, `lift`). Moved: `hill_east` 2.01, `nw_2` -1.56, `ne_2` -0.65, `nw_3` -0.63, `temple_s` 0.63, `hill_north` 0.47, `temple_w` 0.29. **Steepest place is now 15.3 % (before 11.8).**
  3. **Stairs:** grass lay on many steps, it is dug out. Three rises of 2.0 to 2.3 (foot of the lantern stairs, foot of the stair at (-1372, -110), where the third stair meets the lantern stairs) have half a step more. Stair walls stop at the streets.
  4. **Tunnel:** earth hung through the ceiling (63 of 5,009 points), lay at the road's edge and came through the bricks of the west cutting. Road bed dug clean, roof 1.5 thicker downwards (18 clear) and run on into the gates. 0 points now.
  5. **One lamp** of the data, (-1331, -368), stood in the hill road's mouth: lamps on a street move to the nearest free place, now (-1331, -347).
  6. **Hump** in `hill_north` at (-1028, -559) lowered by 0.64: the jolt there went from 2.3 to 1.1.
  7. Slopes (`LaneShoulder`) that would lie on another street go; ground is checked more closely and dug half a stud wider than the slab; lantern posts beside a slab have a stone foot.

| Check | Result |
|---|---|
| Ground on roads, yards, steps | None on steps and yards; 18 points up to 0.4 at the very edge of six lanes |
| Ends at old streets | Level within 0.3, one corner of `ne_1` 0.35; kerbs and rails open (15 originals in `Kita_Removed`) |
| Hill road over the lookout at 45, both ways | PASS: jolt 1.8 and 1.9. My test driver cuts a bend and brushes the low wall |
| Hill road faster | Crest of the lookout at 70: no take-off. At 70 to 100 my test driver leaves the road in the bends, so nothing certain about the bends at that speed |
| Tunnel at 60, both ways | PASS: jolt 1.2 |
| Tunnel at full speed (111 and 120) | Jolt 1.5 driving east, **2.1 at the seam to `market_st` when coming in from there, driving west; left as it is** |
| 12 lanes at 45, alley at 20 | PASS: highest jolt 1.6, no touch |
| Stairs on foot, all flights up and down | PASS after change 3 |
| Car at the lantern stairs, head on at 40 | Bollards stop it |
| Lamps | 0 on by day, all on at night. Tunnel warm, not white |

| Frame rate at night, Studio in front | Level 21 | Level 3 |
|---|---|---|
| Lookout to the west | 60 fps, 730,000 triangles | 60 |
| Lookout to the south | 60 fps, 368,000 triangles | 60 |
| Foot of the lantern stairs | 60 fps | 60 |
| In the tunnel | 60 fps | 60 |

- One first reading to the west at level 21 was 15 fps (Studio not in front for a moment); the repeat gave 60. Measured before changes 4, 6 and the last steps and stone feet (about 70 parts more).
- **Not tested:** phone (comes with the houses), a person driving, other cars than Kaze, several players.
- `TestSave` is off again (checked). Pictures: `Assets/Previews/2026-12-27_kita-k1/`.
- **Next:** the owner saves (does not publish); then the houses of Kita (K2).

## 2026-12-27 — Phone test of "Nishi N2" (branch `map-v2`): good
- **Result (owner):** good. `TestSave` is off again in the open place (checked); the owner still has to save it.

## 2026-12-27 — Nishi N2: all buildings (branch `map-v2`). **For the map Claude: changes in `BuildNishi.luau` and `BuildNishiGround.luau`, please keep**
- **Before:** `TestSave` off (checked), the owner confirmed the save. Backup: `2026-12-27_N2_before.rbxm` (`City`).
- **Uploaded** from `props`: 17 models and 46 pictures; ids are in `ImportNishiKit.luau`. All sizes as expected.
- **Built:** 172 of 172 buildings, 106 trees, 57 poles, 939 plain parts, nothing missing, no building on a street. `TagFarHide` run again (1,612 tree parts).
- **Changed in `BuildNishi.luau`:**
  1. **Yards reach the road.** Beside the old streets they started 2 to 3 before the front; up to 16 of grass and a ditch (1.3 to 2.6 deep) lay between. They now run on to the road.
  2. **Yards end level with the building's floor.** Tyre shops, `Nishi_Garage_B` and others have their floor 0.36 above the foot. Jolts went from 3.8 to 1.1 at most.
  3. **Ramp post at 135 degrees left out:** it stood in the middle of the ramp's lower straight and blocked it.
  4. **Poles and vending machines** move aside (`aside`) when they would stand on a street, walk or path: 3 poles, 1 machine.
  5. **Bowling hall:** room lights 0.15 instead of 0.4, it was nearly white inside.
- **Changed in `BuildNishiGround.luau`:**
  1. The river road's walk ends at the channel wall (17); no slope hangs over the river any more.
  2. The kerb at the car wash's north way in is open (8 pieces more in `Nishi_Removed`).
  3. It removes `City.Nishi.Buildings` first, they counted as ground. **After it always run `BuildNishi`, then `TagFarHide`.**

| Check | Result |
|---|---|
| Garages (V1, V2, V3, B in three colours, two each where there are two) and both bays of three tyre shops at 20 | PASS: 18 drives, all get in. Jolt 2.4 at the two pit garages of design B beside the strip (floor 0.36 above the lot, no yard) |
| Car wash end to end at 30, both ways | PASS: jolt 0.5 |
| Round ramp to the parking roof at 22, up and down | PASS: jolt 0.5; the wall was brushed once. The gap in the roof wall is on the west side |
| All lanes at 45, `nishi_lane_14` too, main lane, middle street, river road, lot entrances | PASS: highest jolt 1.6, no touch |
| Meet car park: west entrance, past the trucks, to the bays and the south | PASS at 30 |
| River railing at 45 (open from N1) | Holds |
| Lamps | 0 of 2,356 on by day, all on at night |
| Looking in: bowling hall, parts store, used car office, tyre shop | Good after change 5 |

**Frame rate at night, Studio in front (open from N1)**

| Place | Level 21 | Level 3 |
|---|---|---|
| Main lane north from the bridge | 56 fps, 1,255,000 triangles | 60 |
| Meet car park | 59 fps, 1,624,000 triangles | 60 |
| Park | 58 fps, 1,332,000 triangles | 60 |

- **Seen, not changed:** many sign boards are blank (bowling hall, parts store, used car office, car wash). One corner of a house foot at (-1783, 1482) has ground 1 above it, under the house.
- **Test save:** in the last playtest `TestSave` true, $10,000,000, 18 cars. It is on in the open place for the phone test.
- **Not tested:** a phone, a person driving, more than one player, other cars than the Kaze.
- **Pictures:** `Assets/Previews/2026-12-27_nishi-n2/`.
- **Next:** the owner's phone test (parking roof, car wash, chase through the lanes, meet car park at night), then `TestSave` off.

## 2026-12-27 — Phone test of "Nishi N1" (branch `map-v2`): good
- **Result (owner):** good. `TestSave` is off again in the open place (checked); the owner still has to save it.
- **Still open:** the frame rate at level 3 and 21 in the park and on the bridge, with Studio in front.

## 2026-12-27 — Nishi N1: streets, river, park, lots (branch `map-v2`). **For the map Claude: changes in `BuildNishiGround.luau`, please keep; the frame rate is still open**
- **Before:** phone test of Tekko Yard good, `TestSave` off (checked), the owner confirmed the save. Backup: `2026-12-27_N1_before.rbxm` (`City`).
- **Built:** 32 streets (steepest 2.5 %), 188 lot tiles, 46 river sections, 132 trees, 52 lamps, 3,508 plain parts, nothing missing. All street ends are between -0.03 and 0.14 from the planned height.
- **Moved to `ServerStorage.Nishi_Removed`:** 10 `StreetKerb`, 10 `KerbBevel`, 8 `GuardRail` (opened mouths) and one `Streetlight_Single` of Tekko part 4 at (-2269, 2582), which stood in the drag strip.
- **Changed in `BuildNishiGround.luau`:**
  1. **Green instead of concrete.** The pale Pavement lay under the whole district, not only beside the streets, so everything turned grey, the park too. It is `LeafyGrass` now, as in the approved plan. The old `Grass` is `LeafyGrass` as well (on the farmland side only around the strip): its blades stood up through the river road and the strip.
  2. **Pond, ramps, river, river walk:** dug wider and deeper. A 4-stud cell that is only partly dug keeps ground on top: the pond was filled 1 above the water, the ramps had up to 7 on them. `RampWall` is 3 thick instead of 1.6, outwards.
  3. **Slanted mouths:** `toRoad` looks 16 ahead instead of 10; `nishi_lane_9` needed 11 and ended 0.79 too low.
  4. **`LaneShoulder` over the river** is removed: the slopes of the river road hung up to 10 into the channel.
  5. **`RampLanding`:** a landing behind each ramp; its edge stood up to 0.9 above the ground (jolt 6, now 1.9).
  6. **Start and finish line 60 further north (`EARLY`).** From 105 the Kaze needs about 125 to stop, the street came 100 after the finish; now it is 160. **Put N2's start lights and pit garages to match.**
  7. **Floodlights:** range 110, brightness 2.5 instead of 60 and 2. They hang 53 high and hardly reached the ground.
  8. The bench in line with the park ramp is left out; a `Streetlight_Single` in the way of a street goes to `Nishi_Removed`.

| Check | Result |
|---|---|
| Kaze at 45: main lane, middle street, river road, all 15 numbered lanes except 14, five lot entrances | PASS: highest jolt 1.5, most below 0.5, no touch |
| River: park ramp, channel, all three bridges, east ramp, and back | PASS: jolt 1.9, no speed drop; the ramp walls were brushed in the turn |
| Railings from the river road | Hold. The car was slow there (8 and 19), not at 45 |
| Ginmon tunnel at 80 | PASS |
| Terrain through streets, lots, paths, channel | None, except up to 0.44 at the edge of `nishi_lane_11`'s mouth and 0.24 at the channel's edge |
| Drag strip | 105 to 110 at the finish; braking distance above |
| Night, level 21 | Street and park lamps warm; car park lit after change 7 |
| Farmland, Tekko's east side, Ginmon's first row | Look as before; the pale ground in front of Ginmon is green |
| **Frame rate at level 3 and 21** | **Not measured:** the owner needed the PC, Studio wasn't in front |

- **Seen, not changed:** the river road's walk reaches 2 over the channel wall, so the railing stands in the middle of it (walk edge 15 from the river's middle, wall 17, railing 19). One end of a slope still shows over the river's edge.
- **Test save:** in the last playtest `TestSave` true, $10,000,000, 18 cars. It is on in the open place for the phone test. After that playtest the script ran once more, only to remove slopes over the river.
- **Not tested:** `nishi_lane_14`, a phone, a person driving, more than one player.
- **Pictures:** `Assets/Previews/2026-12-27_nishi-n1/`.
- **Next:** frame rate, the owner's phone test (chase through the river, narrow lanes, drag strip), then `TestSave` off.

## 2026-12-27 — Phone test of "Scrap crane and diner, Tekko Yard complete" (branch `map-v2`): good
- **Result (owner):** good. `TestSave` is off again in the open place (checked); the owner still has to save it.

## 2026-12-27 — Scrap crane and diner: Tekko Yard complete (branch `map-v2`). **For the map Claude: weaker diner light in two scripts, please keep**
- **Before:** the phone test of the distance hiding was good, `TestSave` off (checked), the owner confirmed the save. Backup: `2026-12-27_last_before.rbxm` (`City.Tekko`).
- **Uploaded** from `props`: both models and the crane's four pictures; ids are in `ImportTekkoKit.luau`. Sizes 105.0 x 60.0 x 67.9 and 70.0 x 30.0 x 42.1, 3 parts each.
- **`AddTekkoLast.luau`:** both on their feet (12.64 and 12.60), nothing in their boxes. The district wasn't built again.
- **Changed, `AddTekkoLast.luau` and `BuildTekko.luau`:** the diner's two lights are 0.35 with (255, 180, 60) instead of 0.9 with (255, 214, 160). The walls are nearly white and burned out at high graphics. `light()` in `BuildTekko.luau` takes a colour for this; that script was only compiled, not run.

| Check | Result |
|---|---|
| Crane, through under it at 45, both ways | PASS: no touch, no speed drop |
| Crane, round and between the legs at 30 | PASS: no touch; probe blocks find only the legs, sills and ladder solid |
| Diner: door, counter, behind the counter, booths, out again | PASS on foot |
| Windows without glass | In and out of the front windows and in at the side: never stuck. A car at 45 into the front stops outside. **No glass put in** |
| Rooms | Furniture at 320 studs, warm block at 420; nothing sticks out |
| Lamps | Neon lamps and red crane lamps off by day, on at night. **On all day:** the diner's two room lights, and its sign and sign lamps, which are glowing colours of `Tekko_Sheet` |
| Night, level 21 | 60 fps in front of the diner (742,000 triangles), 60 in the scrapyard towards the crane (801,000) and west |

- **Test save:** in the last playtest `TestSave` true, $10,000,000, 18 cars. It is on in the open place for the phone test.
- **Not tested:** a phone, a person driving, more than one player.
- **Pictures:** `Assets/Previews/2026-12-27_tekko-last/`.
- **Next:** the owner's phone test (under the crane, into the diner, drift beside it at night), then `TestSave` off.

## 2026-12-27 — Phone test of "Hidden in the distance" (branch `map-v2`): good
- **Result (owner):** good. `TestSave` is off again in the open place (checked); the owner still has to save it.

## 2026-12-27 — Hidden in the distance: Ginmon and trees (branch `map-v2`). **For the map Claude: limits and one addition in `TagFarHide.luau`, please keep**
- **Before:** the owner's phone test of T4 was good, no stutter on the main street looking east. `TestSave` off (checked), the owner confirmed the save. Backup: `2026-12-27_far_before.rbxm` (`City`).
- **Done:** `FarHide` in `ReplicatedStorage.MapV2Client` (Script, RunContext Client). `TagFarHide.luau` prints: **trees 898, signs 270, Ginmon 1742; too tall, always shown: Gin_Clock 1**. Both `FuelRoof` in `City.Tekko` are (112, 106, 98).
- **Left out:** step 4; neither `Tekko_ScrapCrane` nor `Tekko_Diner` is on `props`.
- **`LocalTransparencyModifier` works:** it saves the triangles, and nothing else sets it on these parts (only the escalators and the driver's hat use it).
- **Changed in `TagFarHide.luau`:**
  1. **`HOUSE` 2,500 instead of 1,500.** At 1,500 half of Ginmon's front row was missing across the open fields north of Tekko, by day and by night (picture 05). At 2,250 some houses were still missing there; at 2,500 they are about 17 pixels high and by day nearly lost in the haze. At night gaps can still be seen from the far north-west corner of Tekko.
  2. **Wall signs:** `Panels` and `PanelFrame` are loose parts in `City.Ginmon` and hung in the air without their house. Tagged as well (270).
  3. `TREE` stays 900: 1,200 costs about 150,000 triangles more and made hardly any difference.

**Main street looking east, night, level 21, everything loaded, measured straight after each other:**

| Houses / trees | Triangles | Frames |
|---|---|---|
| all shown | 1,911,000 | 54 |
| 1,500 / 900 | 1,211,000 | 59 |
| 2,250 / 1,200 | 1,365,000 | 57 |
| 2,500 / 1,200 | 1,391,000 | 58 |
| 2,750 / 1,200 | 1,517,000 | 56 |

The total depends on how much of the city has streamed in, so only numbers from the same state can be compared.

| Check | Before | After |
|---|---|---|
| Main street east, level 21 | 45, 1,169,000 | **56, 775,000** (final limits, after driving to Ginmon and back) |
| Main street east, level 3 | 61 | 60 |
| Ginmon Dori east / west, level 21 | 55 / 60 | 57 / 60 (at 2,750 / 1,200) |
| Midtown's square west / east, level 21 | 58 / 45 | 57 / 46 (at 2,750 / 1,200) |
| Both, level 3 | 60 | 60 |

- **Goal:** 55 frames reached. Below 1.2 million reached in normal play; with everything loaded it is at or slightly above that (not measured with exactly 2,500 / 900).
- **For you to decide:** Midtown's square looking east has 45 at level 21, before and after. Its 1.3 million triangles aren't tagged.

| Check | Result |
|---|---|
| Drive to Ginmon at 45, day and night, script logs what switches in view | By day trees up to 29 pixels high at about 800 studs (screen 1080 high), at night up to 20. Houses didn't switch in view while driving. When the script puts the car somewhere else, it takes a moment until everything there shows |
| Away and back | PASS: hidden at 3,200, all back near by; 874 of 874 night windows on; rooms still switch between 345 and 420 |

- **Not tested:** phone, a person driving, more than one player.
- **Previews:** `Assets/Previews/2026-12-27_far/` 01–05.
- **Next:** phone test; `TestSave` is on in the open place for it, checked in a playtest after the last change ($10,000,000, 18 cars).

## 2026-12-27 — Phone test of Tekko T4 (branch `map-v2`): good
- **Result (owner):** good. `TestSave` is off again in the open place (checked); the owner has saved it.

## 2026-12-27 — Tekko Yard T4: north row, gas works, drift pad, east side; the district is complete (branch `map-v2`). **For the map Claude: changes in `BuildTekko.luau`, please keep; one frame rate to decide on**
- **Before:** `TestSave` off (checked), the owner confirmed the save. Backup: `2026-12-27_T4_before.rbxm` (`City`).
- **Data:** `MapV2Data.Tekko1` to `Tekko3` renewed.
- **Built (`PARTS = { 3, 4 }`):** 113 big pieces, 86 car stacks, 162 trees (4 stood on a new lane), 191 lamps, 135 fence pieces, 2,478 plain parts. Drift floor slope 0.2 % by 0.3 %. The two lamps at the ring road's slabs are blocked as in T3.
- **Missing:** `Tekko_ScrapCrane` and `Tekko_Diner` (neither on `props`). Their places are empty.
- **Opened**, originals in `Tekko_Removed`: guard rails on the coast highway at x -2813 (`tekko_gas_st`) and x -2600, on the road west of the gas works at (-3165, 3410); kerbs on the loop at (-2832, 3174) and (-2600, 3186).
- **Pale strips:** they are `Pavement` (checked beside the main street, the west road and the loop), so 1a stayed as it was.
- **Changed in `BuildTekko.luau`:**
  1. **Car stacks 0.55 deeper.** The model stands on a narrow dark underbody, so the lowest car hung about 0.6 over the floor. It lies on it now.
  2. **`tekko_gas_lane`** (12 wide): from `tekko_gas_st` through the gas works, between the spheres, to the road in the west. Without it a step of 2 in the middle jolts 6.6.
  3. **`tekko_east_lane`** (14 wide): between the two eastern halls, (-2380, 2879) to (-2297, 3062); jolt 3.6 before.
  4. **Trees** keep off the script's own lanes, as fences and lamps do.

| Check | Result |
|---|---|
| Weaving between the stacks at 30, Kaze steered by a script | PASS: six planned routes got through, two of them brushing a stack (jolt up to 2.4 there). Four earlier tries stopped or bumped because their routes were badly chosen |
| Gaps between stacks | As promised: 5.3 or less (no car tries), or 12.5 and more. Between pressed cars also 9.8 |
| Car stacks on the floor | PASS after the change |
| Drift pad at 45 | PASS on all four lanes: jolt 1.2 to 1.7. Circles inside the ring 0.1, outside 0.8, through an opening 0.8. Fuel stop 0.4 |
| `tekko_gas_st` at 45 | PASS: jolt 0.4, flush within 0.08 at both ends |
| Gas works and east side at 30 | PASS on the new lanes: 0.9 and 1.3 at most, nothing touched |
| North row at 30 | Good along the halls (jolt 0.8); the script ended against guard rails and a tree on badly chosen routes |
| South yards (z above 3690) | A guard rail runs along the whole coast highway there, so no car gets in. Inside one step jolts 4.9; no lane added |
| Pale strips | PASS: gone by day and by night |
| Around the district | Terrain north, south, east and west of it and at D12 is the same as before. **Beside D13 the data puts grass where Pavement was, up to the plot's edge**; the dealership itself is untouched |
| Frame rate at night, drift pad | 60 at level 3; 53 and 56 at level 21 |
| Frame rate at night, main street | **Looking east 45 at level 21, below 50.** Looking west 60. Level 3 not reliable: 50 once, then Studio slowed itself to 15 after losing focus |
| Lamps | PASS: all 777 lamp pieces off by day, on at night |

- **What costs most in that view** (each group hidden in turn; 1.9 million triangles): **Ginmon 565,000**, Zelkova trees 304,000, lorries 43,000, street lamps 21,000, columns, workshops and junction props 17,000 each. In T2 this street had 418,000 triangles, from another spot. Nothing changed, as the task says.
- **Not tested:** phone, a person driving, more than one player. The drift pad and scrapyard were driven before the last two rebuilds, which didn't change them.
- **Previews:** `Assets/Previews/2026-12-27_tekko-t4/` 01–08.
- **Next:** phone test; `TestSave` is on in the open place for it, checked in a playtest after the last build ($10,000,000, 18 cars).

## 2026-12-27 — Phone test of Tekko T3 (branch `map-v2`): good
- **Result (owner):** good. `TestSave` is off again in the open place (checked); the owner has saved it.

## 2026-12-27 — Tekko Yard T3: scrapyard, power station, west coast (branch `map-v2`). **For the map Claude: changes in `BuildTekko.luau`, please keep**
- **Before:** `TestSave` off (checked), the owner confirmed the save. Backup: `2026-12-27_T3_before.rbxm` (`City`).
- **Part 2:** the oil tank at (-3347.6, 3077.9) and its `Foot` are in `ServerStorage.Tekko_Removed`.
- **Data:** `MapV2Data.Tekko1` to `Tekko3` renewed.
- **Built (`PARTS = { 3 }`):** 58 big pieces, 86 car stacks, 42 trees, 88 lamps (3 fewer than in your test, they stood on the new lanes; 2 more blocked by the ring road's slabs at (-4413, 3684) and (-4475, 3626)), 110 fence pieces (4 left out at the new lanes), 1,237 plain parts.
- **Missing:** `Tekko_ScrapCrane` (not on `props` yet). Its place, (-3950, 3330), is empty.
- **Guard rails opened**, originals in `Tekko_Removed`: south road at x -4057, -3920 and at the end of `tekko_cross_s` (-3703), west road at z 3392.
- **Changed in `BuildTekko.luau`:**
  1. **Ground up to 1 high came through the slab** on a sixth of its area. The cut is 3.6 deep now instead of 1.6; the slab is 4 thick.
  2. **The scrapyard had no fences** (63 pieces instead of 114): `onLane()` took the slab for a street.
  3. **Ramps:** the ground outside steps by 2, so ramps 20 wide and 10 long ended up to 2 off it. Now 10 wide and 14 long, up to 24 where the rise is bigger, 11 % at most, laid after the cut and run on into the ground.
  4. **All openings led nowhere:** guard rails in the south and west, one of the data's own fences in the east. Six lanes `tekko_scrap_n1`, `n2`, `s1`, `s2`, `w`, `e` (24 wide) now join the slab to the streets, flush within 0.14. Ramps under them are left out.
  5. **`meet()`** also finds streets of the same run; the east lane ended 1.4 too low at `tekko_cross_s`.
  6. **`tekko_tower_lane`** (14 wide): from the new street round the north of the first cooling tower, over a step of 2 (jolt 7.2 before).
  7. **Grass** grew through the slab; the ground under it is Concrete now.

| Check | Result |
|---|---|
| Slab | PASS: no ground through it, no gap at the edges. **Away from the six openings some ramps still end up to about 1 off the ground, and ground shows on a few in the west by up to 0.6** |
| Lanes at 45, Kaze steered by a script | PASS, all three both ways, on and off at every opening: jolt 0.7 to 1.5, nothing touched. The west to east lane has bends the script slowed down for |
| Weaving between the stacks at 30 | Two of four routes went through, one brushing a stack. The other two ended against a stack where the script cut a corner in a narrow gap. No jolt from the floor; the yard is tight away from the lanes |
| Invisible walls | PASS: towers, tanks, silos, chimneys, spheres and furnace are as wide to a ray at car height as they look |
| Round the cooling towers at 30 | PASS: jolt 1.1 to 1.3 on the new lane, 0.8 round the second one (brushed a tower leg on a cut corner). Steam comes out of both |
| `tekko_cross_s` at 45 | PASS: jolt 0.3, flush at both ends |
| Oil tanks in part 2, east half at 30 | PASS both ways: jolt 0.2, nothing touched |
| Around part 3 | Terrain in a band of 100 on all sides is the same as before; outside Tekko only the opened rails changed. The spawn point (-4160, 3178) is free |
| Frame rate at night, Studio in front | 60 at level 3 and level 21, from the middle of the yard to the power station and to the west (up to 762,000 triangles) |
| Lamps | PASS: all 567 lamp pieces of the district off by day, on at night |

- **Not tested:** phone, a person driving, more than one player. The lanes north to south were driven before the last two rebuilds, which didn't change them.
- **Previews:** `Assets/Previews/2026-12-27_tekko-t3/` 01–08.
- **Next:** phone test; `TestSave` is on in the open place for it, checked in a playtest after the last build ($10,000,000, 18 cars).

## 2026-12-27 — Phone test of Tekko T2 (branch `map-v2`): good
- **Result (owner):** good, nothing to fix. `TestSave` was turned off again and the place saved before T3.

## 2026-12-27 — Tekko Yard T2: refinery, oil tanks, truck depot, lorry park (branch `map-v2`). **For the map Claude: changes in `BuildTekko.luau`, please keep**
- **Before:** the owner confirmed the save. Backup: `2026-12-27_T2_before.rbxm` (`City`). `TestSave` was off.
- **Built (`PARTS = { 1, 2 }`):** 41 big pieces, 10 trees, 119 lamps (1 left out, on the rails), 153 fence pieces, 2,158 plain parts; nothing missing, nothing blocked.
- **Kerbs opened** at the lorry lane's south end, around (-2750, 3112): 6 pieces, originals in `ServerStorage.Tekko_Removed`.
- **Ground colour:** `Concrete` is now (92, 86, 79), as in your script. Only 3 terrain cells outside Tekko use it: (3698, 198, -2354), (3714, 202, -2402), (3726, 198, -2350).
- **Changed in `BuildTekko.luau`:**
  1. **Pipelines didn't meet.** Each piece took its own height. Pieces that touch, also round a corner, now share one; V1 is raised by 5 (it is 40 high, V2 45). New `PipeCorner` with a roof where two lines meet at (-3621, 2830) and (-3300, 2990).
  2. **Lorries** stood up to 1.3 in the air or 0.7 in the ground. They now stand on their axles and move up to 4 along their length to find the flattest place.
  3. **Oil tank foundations** narrower (1 wider than the tank instead of 5): some gaps were about 5, less than a car. Now at least 9.8.
  4. **Two own lanes** (`YARD_LANES`), because Roblox makes flat ground in steps of 2, which jolt: `tekko_lorry_lane` (15 wide, x -2746, z 2893 to 3113) and `tekko_tank_lane` (10 wide, (-3466, 2979) to (-3459, 3167)). Fences and lamps keep off them; one fence piece at (-3468, 2993) is gone.
  5. **Lane ends:** the search for the street started at a fixed height and missed higher streets; it now starts from the local ground.
  6. **`FuelRamp`:** a concrete ramp over the 2-stud ledge north of the fuel stop.

| Check | Result |
|---|---|
| Part 1 again, Kaze at 45, steered by a script | PASS: hall lane jolt 0.4, crossing 0.3, no ground through any lane |
| Ground by day and night | Dark and worn, not black. **Steps of 2 remain in the yards away from the lanes** |
| Main street under both pipelines, at 45 | PASS: jolt 0.3, nothing touched |
| Lorry park, at 45 | PASS both ways: jolt 0.8 and 1.2. Round the fuel stop 1.6 (8.1 before the ramp) |
| Between the oil tanks | Lane at 45: jolt 2.0 and 1.9; once it brushed a tank and a fence end when the script cut the bend. Weaving at 30: west half jolt 2.2, nothing touched; east half jolt 4.5, brushed two tanks, not stopped. Tight there: gaps 9.8 to 11.2, the car is 7.15 wide |
| Invisible walls | None met on any of these drives |
| Level crossing | PASS: rails right across, 0.14 above the road |
| Workshop | PASS: in and out of all three doors at 20, jolt 1.0 to 4.5. Furniture shows at 300, the warm block at 420 |
| Lorries | PASS: wheels on the ground, none in another, none on a road |
| Pipelines | PASS: they meet, no leg on a road, at least 36.6 free over the street |
| Frame rate at night, Studio in front | 60 at level 3 and level 21: middle of the main street, lorry park, tank yard. The first look at the tank yard at level 21 gave 24 (worst 86 ms); three more right after gave 60 |
| Lamps | PASS: all 273 lamp pieces off by day, on at night. 12 lights stay on by day: 9 in the hall and at the furnace, 3 in the workshop |
| Spawn points | (-2419, 2927) is free. At (-3347, 2648) a street lamp stands 12 away, about 7 from the pad's edge; left |

- **Known:** the halls at (-2962, 2750) and (-2560, 2760) stand on a slope: foundation up to 4.7 high on one side, ground up to 3.8 higher on the other. Old city streets have edges up to 2.2 high beside the yards.
- **Not tested:** phone, a person driving, more than one player.
- **Previews:** `Assets/Previews/2026-12-27_tekko-t2/` 01–06.
- **Next:** phone test; `TestSave` is on in the open place for it, checked in a playtest after the last build ($10,000,000, 18 cars).

## 2026-12-27 — Phone test of Tekko T1 (branch `map-v2`): good
- **Result (owner):** good, nothing to fix. `TestSave` was off again and the place saved before T2.

## 2026-12-27 — Tekko Yard T1: steelworks, steel yard, main street (branch `map-v2`). **For the map Claude: changes in both scripts, please keep**
- **Before:** the owner confirmed the save. Backup: `2026-12-26_T1_before.rbxm` (`City`). `TestSave` was off.
- **Upload:** 23 models and 27 pictures (private, same account), also those for the later parts; ids in `ImportTekkoKit.luau`. Kit: 27 models, all sizes as in `SIZE`. Still without id: `Tekko_ScrapCrane`, `Tekko_Diner` (not on `props` yet).
- **Data:** `MapV2Data.Tekko1` to `Tekko3`; `MidtownDistrict` renewed.
- **Built (part 1):** 10 big pieces, engine with six wagons, 51 fence pieces, 35 lamps, 989 plain parts; nothing missing, nothing blocked, no kerb to open. Hall floor 18.15 (18.9 in your test), lane 3.2 %.
- **Midtown:** the two planters with their trees at (130, 2029) and (-120, 2673) are in `ServerStorage.MidtownDistrict_Removed`.
- **Changed in `BuildTekko.luau`:**
  1. **City roads weren't recognised.** The script looked for `Drive`, but the city's roads only carry `RoadId`. New `isRoad()`, used for the crossing, lamps, pipeline legs and lane slopes. **Midtown's script has the same `Drive` test; not changed, nothing seen there.**
  2. **Level crossing over `tekko_cross`:** gravel and sleepers lay on the street (jolt 6.2). The rails now lie flush in it, and the track climbs away from it with 3 % at most; higher ground beside it is cut.
  3. **Lane mouths:** both streets slope sideways there (0.9 over the lane's width in the east), so the level lane end stood 0.6 proud. The lane now tilts with the street and levels out within 96. About 0.1 high along the whole edge.
  4. **Ground through the asphalt** near the east mouth (up to 0.2): a terrain cell that the cut only just touches isn't lowered. A second cut, 2 deeper, runs only where ground still shows.
  5. **Grass on the track:** blades stood up through the rails; the strip under the track is Concrete now.
  6. **Lamp on the rails** at (-3749, 2890): left out.
  7. **Glowing metal** no longer goes off by day. Lights in the hall and at the furnace 0.8 instead of 2, range 44.
  8. **Smoke** bigger and denser (size 13, life 15); rate still 2 and 3.
- **Changed in `ImportTekkoKit.luau`:** ids; `Hot` is (255, 84, 16), because (255, 120, 40) looked yellow in the game.

| Check | Result |
|---|---|
| Through the hall at 45, Kaze steered by a script | PASS both ways, jolt 0.6 and 1.4 to 2.1 (the higher one entering from the east). 10 off the middle on either side: 1.0 and 1.4. Nothing touched, no invisible wall |
| Widest car | The Kaze itself is the widest of the 18 (7.15) |
| Hall floor | PASS: the foot lies 0.08 under the asphalt |
| Models | PASS: right way round, none sunk or floating, wagons within 0.03 of the rails, engine in the east looking east, pipes meet, no leg on a road |
| Level crossing | PASS after the change: 0.3 and 0.2. Part 1 only has the western half of the rails; the rest comes with part 2 |
| Smoke | PASS by day and by night: soft, grey, brownish at the furnace |
| Glow | PASS after the change: orange, not blinding |
| Ground colours | No hard steps. **`Concrete` (152, 152, 152) looks nearly white by day and pale lilac at night, very clean for a steelworks.** Not changed, because it counts for the whole map: please decide |
| Fences | PASS: none across a street, the lane or D12's drive |
| Frame rate at night, Studio in front | 60 at level 3 and at level 21: main street from both ends, and in the hall. Measured before the crossing was changed |
| Lamps | PASS: 89 lamp pieces go off by day and on at night; 9 lights of the hall and the furnace stay on |

- **Not tested:** phone, a person driving, more than one player.
- **Previews:** `Assets/Previews/2026-12-26_tekko-t1/` 01–05.
- **Next:** phone test; `TestSave` is on in the open place for it, checked in a playtest after the last build ($10,000,000, 18 cars).

## 2026-12-26 — Phone test of Midtown M2 (branch `map-v2`): good
- **Result (owner, through the map Claude's NEXT.md):** good, nothing to fix.
- `TestSave` is off in the open place (checked) and the owner has saved it.

## 2026-12-26 — Midtown M2: the rest of the district, four corrections in the city centre (branch `map-v2`). **For the map Claude: changes in both build scripts, please keep**
- **Phone test of M1 and the ring ramps:** smooth, nothing to fix (owner). `TestSave` was off again and the place saved before this step. Backups: `2026-12-26_M2_before.rbxm` (`City`), `2026-12-26_MidtownDistrict_Terrain_before.rbxm` (the untouched ground).
- **Upload:** `Mid_Slab` (private, same account), id in `ImportMidKit.luau`.
- **Built:** 81 of 81 buildings, 30 trees, 124 lamps, 1,442 plain parts; nothing missing, nothing left out, no clash with D22, the tunnel or a road. Tallest foundation 3.6. City centre: 11 of 11 towers.
- **Kerbs opened** at the three east mouths, (287, 1866), (286, 2014) and (277, 800): 18 pieces, originals in `ServerStorage.MidtownDistrict_Removed`.
- **Changed in `BuildMidtownDistrict.luau`:**
  1. **Rut at the doorsteps.** Clearing the strip in front of the doors also took about 1 off flat ground. It is now cleared only where the ground is more than 0.2 too high, and the doorstep then covers the cut. No floor is more than 0.55 off the ground in front (before: 9 above 1).
  2. **Lips of 0.48 at the three east mouths** (jolts 3.3 and 4.4): the height was measured at the lane's very edge, on the kerb left standing beside it. Now measured just inside.
  3. **Lanes 3 and 4** still ended 0.41 and 0.28 above the road because of the 10 % limit. The ends now stay level with the street and the lane cuts into the higher ground. All ends 0.08 to 0.13.
  4. **Stone slopes (`LaneShoulder`)** where the asphalt hung over lower ground, up to 2.6 at the start of lane 4.
- **Changed in `BuildMidtown.luau`:** the cut for the metro shaft is 4 wider; old earth bulged through its walls. Before that rebuild the untouched ground was pasted back and the copy then made anew, as the task says.

| Check | Result |
|---|---|
| Lanes, Kaze at 45, steered by a script | PASS: all six both ways, and through the gate tower; jolt 0.6 to 1.5, nothing touched. When it cut the corner at (150, 2014) or (-140, 2690) it brushed the planter there, (130, 2029) and (-120, 2673): they stand close to the bend |
| Car park | PASS at 13: in, up one floor, down and out, nothing touched. The turn on to the ramp is tight: at 18 it hits the wall. Driven before the last two rebuilds, which didn't change it |
| Ground | PASS: no trench or hole round the towers, nothing open into the Ginmon tunnel. The five biggest differences (2.0 to 2.6) are natural slopes. Terrain shows 0.2 above the very edge of lane 3 at (276, 2001) |
| Metro stairs | PASS after the change: a player walks down and up, no terrain in either shaft, two bollards stop the car |
| Lobbies | PASS: `GinRooms` handles all 86; the switch at 353 studs is hardly visible in still pictures. Not judged while driving |
| Frame rate at night, Studio in front | Level 3: 60 on the boulevard and in front of the gate tower. Level 21: **46 on the boulevard** (43 before), **49 at the gate tower**; limited by the CPU. Above the limits, so no shadows switched off |
| Pale stone at night | PASS: warm grey, no longer white |
| Light lines and lamps | PASS: 437 lines switch, all lights of the district too; 13 small lamps of the city centre stay on by day, as before |

- **Not tested:** phone, a person driving, more than one player.
- **Previews:** `Assets/Previews/2026-12-26_midtown-m2/` 01–05.
- **Next:** phone test. `TestSave` is on in the open place only; checked in a playtest after the last rebuild: `DataService.TestSave` true, $10,000,000, 17 cars.

## 2026-12-26 — Midtown M1: city centre with square, boulevard and 13 towers (branch `map-v2`). **For the map Claude: changes in `BuildMidtown.luau`, please keep**
- **Before:** the owner confirmed the save of the ring ramps. Backup: `2026-12-26_M1_before.rbxm` (`City`).
- **Uploads:** 8 models and 16 pictures, private, same account as the others; ids in `ImportMidKit.luau`. `Mid_Slab` isn't on `props` yet. The import takes about a minute: wait for its report before running the build.
- **Built:** 13 of 13 towers, 30 trees, 29 lamps, 462 plain parts, nothing missing. Square at 18.2, court at 18.1. No terrain change.
- **Changed in `BuildMidtown.luau`:**
  1. **Terrace.** Old earth, up to 20.3, lies under the north-west corner (x -290 to -254, z 1228 to 1300). It lifted the whole square to 20.4, with a drop of 1.4 at the east avenue. Now a stone terrace with steps carries `Mid_Step` (-235, 1264), and the rest of the square is level with the streets.
  2. **Mouths.** Three of four ended 1.5 to 3.5 short of the road, with a ditch 1.2 deep (jolts 7 to 11). They now run on to the road, straight, over their whole width.
  3. **Kerb in the east mouth:** 2 `StreetKerb` and 2 `KerbBevel` at x 284 (lengths 100 and 42) cut open; originals in `ServerStorage.Midtown_Removed`.
  4. **Fountains:** the jets looked like puffs of smoke; now long, narrow drops. Rate 28 instead of 16, 18 jets.
  5. **Small:** no post in the middle of the cafe doors; a ceiling under the metro roofs, so only the edge glows; feet under the two planters on the terrace steps; `Street_Bench_Wood`, because `Street_Bench_Stone` isn't in any kit in the place.

| Check | Result |
|---|---|
| Boulevard | PASS. Kaze both ways at 45 and 170, Kitsune (lowest trim) at 45: jolt 0.9 to 1.8, once 5.7 at 170 on the east avenue; nothing scraped. Biggest step in the road 0.16. Steered by a script |
| Square | PASS. Into a show bay and out; the rim stops a car at 45 and at 98, and it backs out; the lanes beside the pool can be driven all the way round at 18 |
| Fountains | PASS after the change, day and night; the drops end in the pool |
| Towers | PASS: doors to the boulevard or street, lobbies clear, windows lit. Two floors stand above the ground in front: `Mid_Round` (-52, 1128) 2.5, `Mid_Office` (-171, 1114) 1.0, both on their foundation |
| Footbridge | PASS: touches both towers, ends at dark glass, not in a room |
| Pavilions | A player walks into a cafe and to the counter. No flicker in still pictures. **The metro stairs look like a flat black mat with stripes**, also from close: picture 06 |
| Frame rate at night, Studio in front | Level 3: 60 on the square and the boulevard. Level 21: 57 on the square, **43 on the boulevard** (910 draw calls, 2.0 million triangles, limited by the CPU) |
| Light lines | PASS: all 104 go on and off with the others. 11 small lamps (pool, bays, cafes, metro) stay on by day; not visible |

- **Seen:** the pale stone is close to white under the boulevard's lamps at night.
- **Not tested:** phone, a person driving, more than one player.
- **Previews:** `Assets/Previews/2026-12-26_midtown-m1/` 01–06.
- **Next:** phone test with the ring ramps. `TestSave` is on in the open place only; checked in a playtest: `DataService.TestSave` true, $10,000,000, 17 cars.

## 2026-12-26 — Two spiral glass ramps at the Scramble Ring (branch `map-v2`). **For the map Claude: two faults in the script fixed, please keep**
- **Before:** the owner confirmed the save. Backup: `2026-12-26_ringramps_before.rbxm` (`City`).
- **Built:** `BuildRingRamps.luau`: 1,847 parts. Steepest 13.8 % up, 13.1 % down. `Shin_SlimShops` (1766, 932) and the ring's edge at the two mouths are in `ServerStorage.RingRamps_Removed`.
- **In the way:** only the ring's own railing right beside each mouth, (1787, 1249) and (1776, 985); it belongs there. Nothing moved by hand; no building, road or railway part is touched.
- **Changed in `BuildRingRamps.luau`:**
  1. **Invisible walls on the ring's road.** The safety wall of the first turn is 100 tall; one turn lower it came up through the ring's deck. 16 pieces; Kaze stopped dead at (1776, 1222). Under the ring the walls now end inside its deck.
  2. **Corner in the down mouth.** The ring's crash wall is 6 thick, and only its middle was tested: a corner stood about 3 inside the ramp's outer edge at (1798, 948). Its corners are now tested too.

| Check | Result |
|---|---|
| Drive at 30 (Kaze, steered by a script) | PASS up, along the ring and down, nothing scraped except the corner of point 2, before its fix. Biggest jolt 3.4, at the opposite kerb: my line ran straight on across the street |
| Drive at 45 (after both fixes) | PASS up, 1 lap and the piece between the mouths, down, and round the corner into `sb_106`. Biggest jolt 1.5, nothing touched, never slowed by anything |
| Up with real key taps | PASS: 24 on average, up to 35, jolt 1.2. Brushed the glass, because the test taps the keys about 0.25 s late |
| Mouths | PASS: no gap in the walls (720 directions from 5 points per mouth). 16 pushes past the mouths and into the corners at up to 170: nothing fell off, every car got free |
| Cars tip over when pushed | Yes, when a script keeps pressing them against the railing at speed. It happens the same on the ring far from the ramps, so it isn't the ramps |
| Streets | PASS: lowest `sb_106` 17.0, `sb_107` 17.8, `sb_112` 27.6, `sb_108` 16.3, `sb_098` 17.0. No spot under 14 but the down ramp's own street end |
| Camera | Calm: 22 to 26 behind the car, one small jump (25 to 23) per run, at (1780, 58, 1001) under the ring |
| Night | PASS: all 141 light pieces and 16 lamps go on and off with the others. Ramp glass and ring glass never lie in one plane, no flicker in still pictures |
| Ring lamps | PASS: 18 posts, none without its lamp, no lamp without a post |

- **Seen:** the down ramp meets `sb_106` head-on, with `Shin_NeonCorner` right across the street: brake and turn there.
- **Not tested:** phone, a person driving, frame rate, other cars than Kaze.
- **Previews:** `Assets/Previews/2026-12-26_ring-ramps/` 01–05.
- **Next:** the owner saves; phone test with the next one.

## 2026-12-26 — Phone test of Ginmon (G2 and G3, branch `map-v2`): good, nothing to fix
- **Result (owner):** "all good", as the answer to four questions: $10 million and 16 cars there, Ginmon smooth and right, nothing else wrong. The new cars were in the same test.
- **How:** published CarGame_MapV2 with `TestSave` on, checked in a playtest before publishing (`DataService.TestSave` true, $10,000,000, 16 cars). Real saves not touched. Afterwards `TestSave` off again in the open place; the version online still has it on.
- **No numbers:** the owner gave no frame rate; G3's was not measured in Studio either.

## 2026-12-26 — G3: last corrections for Ginmon (branch `map-v2`)
- **Before:** the owner confirmed the save of G2. Backup: `2026-12-26_G3_before.rbxm` (`City`, no terrain). `Ginmon_Terrain_before` kept.
- **Built:** new `ginmon.json` in `MapV2Data.Ginmon`; `BuildGinmon.luau`: 276 buildings, 157 lamps, 52 trees, 54 gold wall panels, 1,294 plain parts, nothing missing. Blocked: only two lamps on the road, (-818, 1042) and (-805, 1115), left out.
- **Changed in `BuildGinmon.luau`, please keep:**
  1. **Waits after terrain changes.** Raycasts see changed terrain only about 3 frames later. Without a wait, a rerun measured the heights on the ground of the run before, and the earth on the roundabout came back. Now 0.5 s after the paste and after every cutting pass; two runs in a row give the same heights.
  2. **Earth on the roundabout:** cut every 4 studs in four passes, each a little deeper into the thickness of the road. With 3 x 3 cuts per road piece strips up to 2.1 high stayed.
  3. **`GardenStep`:** there was a ditch 4 wide and 1.2 deep between the lawn and the east pavement; a marble strip at lawn height closes it.

| Check | Result |
|---|---|
| Wall panels | PASS, three looked at from close: they face outwards, pattern not visibly stretched. All 54 lie 0.3 in front of the wall, the frame covers that; nothing stands in front of them. No flicker seen in still pictures |
| Shop fronts | 15 of 276 still more than 1 above the ground 7 in front (47 before); five looked at, level with their strip. List below |
| Strip to pavement | No trench: dips of 0.6 to 1.2 at 18 shops, the deepest at the car park |
| Roundabout | PASS: no earth on it (0 of 3,564 points), no hole beside it. Kaze at 40: two laps, one each way, without a bump. An earlier lap had one jolt at (-864, 1198) after swerving 5.7 off the line; the road has no step there and it didn't come back. Both new buildings clear of the road |
| Garden's east edge | PASS after the marble strip: 0.2 |
| Hand changes | PASS: blue sign at (-948, 1384), the three guard rails are still out |
| Holes | PASS: none under a foundation, nothing into the tunnel. Ground beside buildings at most 2.6 lower than before |
| Frame rate at night | **Not measured:** Studio was in the background (held at 15). Ginmon Dori draws about the same as in G2 (517 draw calls, 704,000 triangles at level 21; G2: 501 and 699,000), which ran at 60 |

- **Fronts more than 1 above:** PanelTower (-431, 1610) 2.6; Flagship (-1334, 1262) 2.2; PanelTower (-1394, 1598) 2.2; Flagship (-1148, 2425) 2.2; Salon (-490, 2266) 1.6; PanelTower (-1043, 2415) 1.3; PanelTower (-441, 2262) 1.3; 1.1 to 1.2: Flagship (-394, 2522), PanelTower (-1439, 1266), Salon (-1338, 2290), Salon (-1390, 1258), Flagship (-400, 2409), car park (-1300, 2470), Flagship (-388, 2680), Flagship (-886, 1471).
- **Seen:** old earth still lies on the green island of the roundabout in three patches. Not asked for, left as it is.
- **Not tested:** phone, driving by hand.
- **Previews:** `Assets/Previews/2026-12-26_ginmon-g3/` 01–03.
- **Next:** the owner saves; phone test with `TestSave` on.

## 2026-12-26 — G2: the whole of Ginmon (branch `map-v2`). **For the map Claude: four buildings of the layout stood on the roundabout**
- **Before:** the owner confirmed the save. Backups: `2026-12-26_G2_before.rbxm` (`City`) and the terrain of the box in `ServerStorage.Ginmon_Terrain_before` (its corner in cells: -380, -3, 260).
- **Built:** 274 of 278 buildings, 160 lamps, 55 trees, 8 roof pieces, 2 fountains, 2 cafes, 795 plain parts, 2,205 pavement and kerb parts pale, nothing missing, tallest foundation 3.3.
- **Please decide:**
  1. **The roundabout `RB3_ring` (centre -950, 1108, radius about 120):** `Gin_PanelTower` (-1046, 1204) and (-850, 1159), `Gin_Flagship_V2` (-892, 1213) and `Gin_Flagship_V1` (-795, 1157) stood on its road and closed the south side. Three of them stood there in G1 already; I had missed it. The script now leaves out what stands on a part with the attribute `Drive` and lists it, also 5 lamps. The layout needs new places for them.
  2. **Old earth on the same ring:** terrain lies up to 2.3 above the road on its west side ((-1088, 1099) and (-1057, 1160)). It was there before G1. A car gets over it with a hard bump. Not changed.
  3. **Shop fronts:** 47 of 274 still more than 1 above the ground 2 in front (list below). The ground along one front jumps by 2 to 3, and the floor follows its highest point, now also at the clock corner (2.4; it was 0 in G1). Idea: use the middle value and level the strip in front.
- **Changed in `BuildGinmon.luau`, please keep:** Limestone instead of Concrete (Concrete has 3 cells beside the mountain road at 3714, -2400; Limestone is nowhere on the surface); its colour one step darker, 172, 156, 132, because it looked white in the sun; guard rails don't count as ground; no lamp in the mouths of the hotel forecourt (one stood in the west one); invisible `FrontWall` in the theatre; nothing on roads.
- **By hand:** blue sign moved to (-948, 1384), at the corner south of the department store. Three guard rails out: `JunctionProps` (-1021.4, 1258.3) length 41 and (-948.2, 1271.7) length 39, `Expressway` (-1020.8, 1278.5) length 9; the ground behind is about 1 lower. In the mouths of forecourt and car park there were no rails or kerbs.

| Check | Result |
|---|---|
| Holes | PASS: ground beside buildings at most 1.5 lower than before, none under a foundation, nothing into the tunnel (its roof is 7.6 or more below the floors) |
| Paving | PASS: pale and warm by day and night |
| Hotel forecourt | PASS: Kaze in, round the island, out, no hard edge; eight cars parked, nothing in their way |
| Car park | PASS: up to the roof and out again. Brushed a wall in a tight turn on the way up and once on the way down; the test line was tight there |
| Theatre | PASS with `FrontWall`: up the steps and along the columns. Without it players walked into the foyer through the window frames beside the door |
| Garden | Walked in all four directions without getting stuck. Biggest step 1.24, at the east pavement's edge (-559, 2237); north 1.03 |
| Cafes | `Gin_Cafe` looks at the fountain. `Gin_Cafe_B`: glass to Market Street and to Ginmon Back Street (about two thirds glass, the rest marble) |
| D07, D08 | PASS: nothing in front of them or on them |
| Roundabout | PASS: Kaze all the way round at 32, only the bump of point 2 |
| Frame rate, night, level 3 / 21 | Ginmon Dori 60 / 60, hotel forecourt with eight cars 60 / 60. Measured before the four buildings were taken out |

- **Seen:** from about 450 away the ground shows through the lawn (coarse far terrain, only 0.08 below it); from close it doesn't.
- **Not tested:** phone, driving by hand.
- **Previews:** `Assets/Previews/2026-12-26_ginmon/` 01–07.
- **Fronts more than 1 above:** Townhouse_B_V2 (-1144,2062) 3.2; Department (-899,1315) 3.0; Salon_V2 (-1185,2062) 2.9; Salon_V2 (-1435,2290) 2.8; Salon_V2 (-1345,1596) 2.7; Salon_V2 (-1158,1980) 2.6; Clock (-918,1640) 2.4; PanelTower (-742,1140) 2.4; PanelTower_B (-746,1615) 2.3; Flagship_V1 (-1227,1247) 2.3; Flagship_V1 (-1064,1258) 2.3; Flagship_V1 (-800,1621) 2.2; Boutique_V2 (-595,2123) 2.1; Salon_V2 (-458,1980) 2.1; Department (-822,2455) 2.1; Flagship_V1 (-400,2409) 2.1; PanelTower (-441,2262) 2.0; Salon_V1 (-490,2266) 2.0; Townhouse_V1 (-448,1792) 2.0; Townhouse_V2 (-417,1980) 1.9; Boutique_V1 (-710,1792) 1.9; Salon_V2 (-753,1792) 1.8; Salon_V1 (-1276,1935) 1.8; Salon_V1 (-729,1710) 1.7; Townhouse_V1 (-1447,2062) 1.7; Boutique_V2 (-1150,1935) 1.7; Boutique_V1 (-446,1853) 1.7; Flagship_V1 (-773,1473) 1.6; Flagship_V1 (-1148,2425) 1.6; Townhouse_V2 (-1323,1853) 1.6; PanelTower (-396,2263) 1.6; Townhouse_B_V1 (-1122,1853) 1.6; Boutique_V1 (-720,1935) 1.5; Salon_V2 (-403,1935) 1.5; Salon_V1 (-1163,1853) 1.4; Salon_V1 (-403,1853) 1.4; Salon_V2 (-1368,2205) 1.4; Boutique_V1 (-740,1853) 1.3; Boutique_V2 (-446,1935) 1.3; Salon_V1 (-1447,1792) 1.3; Flagship_V1 (-1447,1604) 1.2; Salon_V1 (-1360,1792) 1.2; Flagship_V1 (-1334,1262) 1.2; Salon_V2 (-407,1792) 1.1; Townhouse_B_V2 (-1318,1935) 1.1; Boutique_V2 (-415,2062) 1.1; Townhouse_V2 (-770,1710) 1.1
- **Next:** the owner saves; phone test with `TestSave` on.

## 2026-12-26 — Phone test of G1, Ginmon's test street (branch `map-v2`): good, nothing to fix
- **Result (owner):** the phone test was great.
- **Test save:** it was on in the published version: the owner had the $10 million and the 16 cars. So no real save was used. When the owner reported back, `TestSave` was already false again in the open place.
- **Next:** the owner saves; then `NEXT_G2.md`.

## 2026-12-26 — G1: Ginmon's test street (branch `map-v2`). **For the map Claude: some shop floors are high, see below**
- **Before:** the owner confirmed the save. Backup: `2026-12-26_G1_before.rbxm` (`City`, no terrain). Terrain, streets and other buildings not changed.
- **Built:** 23 models and 32 pictures uploaded (private), ids in `ImportGinKit.luau`; `MapV2Data.Ginmon`; `ReplicatedStorage.Ginmon.GinRooms`; `BuildGinmon.luau` with `RADIUS = 430`: 98 buildings, 55 lamps, 32 planters with trees, 8 roof pieces, 240 plain parts, nothing missing.
- **Changed in the scripts, please keep:**
  - `ImportGinKit.luau`: `Gin_Arcade_V1` comes out of its FBX 5.29 m (18.9 studs) too far back; it is now centred on its ring lamp. V2 was right.
  - `BuildGinmon.luau`, `RoomsFar`: 4 lower, because it came through the roofs of flagship (roof at 68.2) and panel tower (91.4). Colour 125, 110, 95 instead of 150, 98, 56, which glowed deep orange next to the pale rooms.
  - `BuildGinmon.luau`, planters: stand on the highest point of their spot with a stone foot (up to 2.7) down to the lowest. The verges slope, so one side hung in the air.
- **Please look at (left as built):**
  1. **Shop floors:** the foundation goes to the highest ground under the whole building, so where the ground rises at the back the shop front stands high. Ginmon Dori: 21 of 26 within about 1 stud, five higher: (-1080, 1471) 3.0, (-1345, 1596) 2.8, (-800, 1621) 2.4, (-746, 1615) 1.6, (-1129, 1469) 1.3. All 98: 48 more than 1 above the ground 2 in front; tallest foundation 3.65 (your test: 2.2).
  2. **Blocked:** the blue `SignBoard` at (-938, 1274) stands directly in front of the department store's window. Two planters left out because of guard rails: (-950, 1288), (-1025, 1275).
  3. Terrain grass grows through the floor of the department store.
  4. Red carpets are flat, the verge is not: a corner of the one at (-800, 1593) disappears in the ground.
  5. Flagships have a narrow bluish strip beside the light panels on the upper floors, visible from close.

| Check | Result |
|---|---|
| Sizes, feet at 0, fronts at -Z | PASS, all 23 |
| Clock corner | PASS: glass and clocks look at Ginmon Dori and Market Street |
| Rooms from close, night | PASS: furniture lit and easy to see, walls pale but not burnt out |
| Rooms / warm block | PASS after the two changes: never through a roof or in front of a frame; from about 400 hardly different. Compared with fixed cameras, not while driving away |
| Glow of the panels | PASS: gold, `GLOW` unchanged |
| Glass roof | PASS: Kaze at 45 both ways, nothing touched; columns 8 outside the lane, no gap between pieces, glass clear |
| Trees | PASS: gold from both sides at night; lowest leaves 7.8 above the road (8 asked), no collision |
| Frame rate, night, middle of the crossing along Ginmon Dori, level 3 / 21 | `GinRooms` on 60 / 53 to 56, off 60 / 54. One first run at level 3 gave 40 while the city was still loading. No gain from `GinRooms` at this spot: 62 to 72 of the 96 buildings are near enough to show their rooms |

- **Not tested:** phone, driving by hand.
- **Previews:** `Assets/Previews/2026-12-26_ginmon-test/` 01–06.
- **Next:** the owner saves; phone test with `TestSave` on; then `NEXT_G2.md`.

## 2026-12-25 — N4: the elevated railway and the train (branch `map-v2`). **For the map Claude: two pillars touch a building**
- **Before:** the owner confirmed the save; the phone test of N1 to N3 is logged below. Backup: `2026-12-25_N4_before.rbxm` (`City`, no terrain). Terrain not changed.
- **Built:** `MapV2Data.ShinbayaRail`, `Shinbaya1..2` updated; `ReplicatedStorage.Railway.RailTrain` (client script); `BuildRailway.luau`: 4 buildings out, 95 deck pieces to 3764, 324 plain parts, 47 supports, tallest pillar 27.0, 18 street lamps out (13 expected). `BuildShinbayaPlaces.luau` again: same result as before, nothing blocked.
- **Please look at (left as built):**
  1. The pillar at 1746 (2688, 1527) goes about 0.25 to 0.5 into `Shin_NeonTower_V1`. At 2268 (2388, 1785) only the pillar's foot touches `Shin_GlassTower`. You can hardly see either.
  2. On the bend the deck's dark side wall shows through the front of the platforms in a few places and covers bits of their neon line.
  3. On the sharpest part of the bend the cars are up to 2.5 closer together than their length, so their ends overlap a little.
- **Changed in `BuildRailway.luau`, please keep:**
  - Platforms 24.1 from the line instead of 22.35. The model is not centred, its floor ends 10.87 from the pivot, so the train cut up to 0.9 into the platforms on the bend.
  - Slabs in the three wedges between the platforms (up to 2.5 wide).
  - The closer deck spacing starts one piece before the bend; there was a slit of 1.1 in the outer wall at (2728, 1568).
- **Changed in `RailTrain.client.luau`:** the train is always put on the line once. Who joined far away would have had it standing where the model was made.

| Check | Result |
|---|---|
| Blocked list | Only the two pillars above. No sign, bracket lamp or ring road part in the way of deck or train |
| Station | PASS: open side to the track. A player walks up all four stairs and over the slabs to the next platform. Ground of the four buildings: paved, no hole, nothing left over |
| Train, whole trip there and back, every frame logged | PASS: middle at the station (1890.2), 12 s stop, 6 before the wall at both ends, no jump, red lamps only at the back, neon on at night |
| Train's space, every 10 along the line | PASS: at least 0.35 free at the sides, 3.6 above; also under the ring road |
| Two clients | PASS: same place within 2 studs (one frame) |
| Pillars | PASS: none of the 76 stands on a road |
| Kaze at 60, north street and south avenue, both sides | PASS: no pillar touched. One touch of `Shin_NeonShops` at (2502, 1792): the test line cut the corner there |
| Flicker on the bend | None seen in two frames with a tiny camera shift |
| Frame rate, night, level 3 / 21 | Station 60 / 60 (train not in it at that moment). North street 60 / 52 to 54; without railway and train 52, so it costs nothing. Shadows left on |

- **Good to know:** farther than 1,500 from the camera the train stands still and catches up when you come nearer, as the script is written.
- **Not tested:** phone, driving by hand.
- **Previews:** `Assets/Previews/2026-12-25_railway/` 01–05.
- **Next:** the owner saves; then the phone test with `TestSave` on.

## 2026-12-25 — Phone test of N1 to N3 (branch `map-v2`): good, nothing to fix
- **Setup:** `TestSave` on in CarGame_MapV2 (checked in a playtest: `DataService.TestSave` true, save in memory only), then the owner published it.
- **Result (owner):** the phone test was good, nothing to fix.
- **After:** `TestSave` is false again in the open place. It was never committed. The published version still has it on until the next publish.
- **Next:** N4, the railway and the train, when its task is there.

## 2026-12-25 — N3 fixes: store, two towers, kerbs at high lane edges (branch `map-v2`)
- **Before:** the owner confirmed that N1 to N3 are saved. Backup: `2026-12-25_N3fix_before.rbxm` (`City`, no terrain). Terrain not changed.
- **Done:** `Shinbaya2` and `ShinbayaPlaces` updated in `MapV2Data`; `FixShinbayaLaneSides.luau` (L64 first, then all): 2 towers moved, 146 kerbs, tallest 6.3; `BuildShinbayaPlaces.luau` again: 878 models, same counts as before, **nothing blocked**. Only the store and the wall pieces on the two towers changed place.
- **Changed in the scripts, please keep:**
  - `FixShinbayaLaneSides.luau`: kerbs go 0.5 deeper; two ends floated by 0.1 and 0.3 on a slope.
  - `BuildShinbayaPlaces.luau`: ignores the kerbs when it looks for free spots, otherwise lamps at a kerb would be left out. 4 lamps stand in a kerb.

| Check | Result |
|---|---|
| Store | PASS: nothing in front or inside. Walked in left, middle and right without a step. Door posts every 6; between them it is open |
| Towers | PASS: both gone from the list of what reaches into a lane. L44 and L14 at 45 both ways: nothing touched |
| Kerbs | PASS: none floating, none across a lane, mouth or courtyard. 253 of 275 edge points higher than 1.5 have one; the other 22 (drop 1.5 to 2.1) are at mouths and sharp bends |
| Kaze at 45 into the kerb, L64 and L66, at 20° and 45° | PASS: 6 tries, turned along the kerb, never over it. Three slid on past the end of a kerb, onto ground at most about 1 lower |
| L64, L66 both ways, L29 one way, at 45 | PASS: nothing touched |
| Frame rate L57, night, level 3 / 21 | 60 / 58 to 60 (46 in the first seconds, while the city was still loading) |

- **Left as is:** 10 other buildings reach 0.2 to 1.2 into a lane (most: 2389, 1376), as listed at N1. The step at L70 stays, as agreed.
- **Not tested:** phone, driving by hand.
- **Previews:** `Assets/Previews/2026-12-25_shinbaya-fixes/` 01–04.
- **Next:** the owner saves; then the phone test with `TestSave` on.

## 2026-12-25 — N3: Shinbaya's lanes and courtyards filled (branch `map-v2`). **Open: a pillar stands in front of the store**
- **Before:** N1 and N2 done and pushed. Backup: `2026-12-25_N3_before.rbxm` (`City`, no terrain). Terrain not changed.
- **For the map Claude, please move the store:** a pillar of the elevated road (6 x 6) stands about 3 in front of the store's window, 11 to the left of its middle when you look at the front. The script lists it twice, as `Apron at (2004, 550)` and `(2004, 553)`. The store (2004, 530) was left as the data has it; the middle door is free. Everything else is free of the elevated road.
- **Built:** 878 models, 110 plain parts, 11 lights, 95 wall spots, 165 roofs, nothing missing. A second run gives the same.
- **Changed in `BuildShinbayaPlaces.luau`:**
  - **Walls and roofs:** all buildings collide as plain boxes, so wall pieces floated 0.4 to 5 in front of the wall and most roof pieces stood up to 10 and more above the roof. One offset per building can't fix that (it differs per side and spot). The script now measures the building's mesh itself and moves a piece a little where a frame, ledge or tank is in the way. 24 wall spots and 7 roofs had no flat place and are left out.
  - **Drive:** ended with a kerb of 0.52 at the street, now a ramp.
- **Changed in `ImportCityKit.luau`:** cart lights 0.15 (0.5 still made white carts plain white at night); the store has precise collision, as a box nobody could walk in.

| Check | Result |
|---|---|
| Garage from the street, up, down and out, Kaze at 14 | PASS: no kerb at either end, the drive passes under the elevated road (deck at 70.9). One brush of a ramp wall at the test driver's turn |
| Drift yard, L90 at 80 both ways | PASS: nothing touched. Tyre walls stop the car at 80 (2 tried) |
| L57 and the night market lane L17 at 45, both ways | PASS: nothing touched |
| Courts | PASS: both walked in from the front, no step |
| Store | PASS: walked in left, right and far left, no step. The front's middle post and the pillar block the other two lines |
| Walls and roofs | PASS, all measured on the mesh: every roof piece at 0.00, wall pieces at their distance. One drain pipe on a SlimShops goes through a ledge |
| Plain white at night | None |
| Frame rate, night, 5 s, level 3 / 21 | City centre 60 / 55, L57 60 / 60, night market 60 / 48. The market has 50 without anything of N3 and the same 48 with all lights off, so no lamp was taken out |

- **Not tested:** phone (planned after this), driving by hand.
- **Saving:** the owner saves later; also in `2026-12-25_N3_after_ShinbayaPlaces.rbxm` and `2026-12-25_N3_after_CityKit.rbxm`.
- **Previews:** `Assets/Previews/2026-12-25_shinbaya-places/` 01–09.
- **Next:** the store's new place, a phone test, then N4.

## 2026-12-25 — N2: the 39 models for the neon city (branch `map-v2`)
- **Before:** N1 done and pushed. Only `ServerStorage.CityKit` was added, nothing in the city changed.
- **Upload:** all 39 models of `ImportCityKit.luau` (private, from `props` `9acf528`), no failures. The picture ids are the ones that came with the FBX, one set per picture for all models. The shared sheets (`Kiri_Lamp_Sheet`, `Kiri_Parking_Sheet`, `Street_Sheet`) had no id in any other kit. Only the train's two `Emissive` pictures were uploaded by themselves. All ids are filled in.
- **Changed in `ImportCityKit.luau`:** the light of the six carts is 0.5 instead of 1.5. At 1.5 the white carts were plain white, even by day.

| Check | Result |
|---|---|
| Sizes, feet, fronts | PASS: garage 149.9 x 99.8 x 44.6, court 103.9 x 60.0 x 21.4, store 55.8 x 40.9 x **18.5** (the list says 17.9); all feet at 0.00, fronts at -Z |
| Parts | No model has fewer parts than the list |
| Garage, Kaze, speed 12: entrance, all ramps, roof | PASS up and down: nothing caught, no sudden loss of speed. The hull brushed the wall of a ramp once each way at the test driver's tight turn. The mesh collision stays, the 95 boxes are not needed |
| Pictures | PASS: fence, glass and posters see-through, neon and train pictures glow |
| "Failed to upload TexturePack" | None |

- **Not tested:** phone. The garage is dark inside at night (its lamps have no real light, see its `NOTES.md`).
- **Saving:** the owner saves later; the kit is also in `2026-12-25_N2_after_CityKit.rbxm`.
- **Previews:** `Assets/Previews/2026-12-25_city-kit/` 01–07 (the carts still with the old, too bright light).
- **Next:** N3.

## 2026-12-25 — N1: lanes and courtyards of Shinbaya (branch `map-v2`)
- **Before:** the owner confirmed that the place was saved. Backup: `2026-12-25_N1_before.rbxm` (`City`, no terrain). Terrain not changed.
- **Built:** 30 lanes, 5 courtyards, 3,138 parts (the plan said about 2,300), 114 manholes, 2 street lamps taken out. No courtyard has more than 1.1 between its plane and the ground.
- **Changed in `BuildShinbayaLanes.luau`:**
  - **Mouths:** the lane ended as a block 0.45 high on the street. Each end now has a ramp (`Mouth`) down into the street, and the pavement just inside counts for the height.
  - **Steepness:** the ends are inside the grade limit too (L58 had 19%).
  - **Bends:** level at the sharp bends (`pads`) and no sudden change of grade; slabs stood up to 0.66 out of the lane there. This and the finer slab fit make the extra parts.
  - **Courtyards:** lanes lie in the slope of the paving; one edge stood 0.58 above it, now at most 0.32.

| Check | Result |
|---|---|
| Mouths, all 60 | PASS: no hard kerb, steepest ramp 13%. One step of 0.39 between slabs at the outermost edge of L70 (3205, 1378) |
| Steps along the lanes, every 0.5 | PASS in the middle: none above 0.15, no gap. 7 at 4 from the middle and 23 at 8 from the middle, at outer edges of bends, most 0.44 (L70 at 3313, 1206) |
| Kaze, both ways at 45: L13, L14, L57, L81, L29, L51, L58, L70 | PASS: nothing touched, no jolt. The test driver brakes to 18 at the sharpest bends of L13, L14, L70 and L81; at a steady 45 it slid up to 17 wide on L13 and L14, touched a shop on L13 and left the lane on L14 |
| L90 through the drift yard at 80, both ways | PASS: at most 3.0 off the middle |
| Box query 20 x 10 per lane piece | **Two glass towers stand in a lane:** by L34/L44 near (799, 940) 7.9 and by L14 near (2712, 2256) 7.7 are free from the middle instead of 10. 10 more building corners reach in by 0.2 to 1.2. No lamp, sign or pillar. The neon of the lattice tower is only its outer box |
| Flicker, lines, manholes | PASS: compared with the camera moved slightly |
| Frame rate (playtest, night, 5 s each) | L57: 60 at level 3, 54 at level 21. City centre courtyard: 60 and 56. Longest single frame 20 ms |

- **Edges more than 1.5 above the ground beside them:** 143 measured points (every 8), 17 of them 3 or more. Longest stretches: L66 (3000 to 3334, 190 to 247) up to 3.6; L64 (3280 to 3324, -188 to -232) up to 4.1, the highest; L00 (726 to 752, -195 to -229) 2.7; L29 (945 to 1052, -176 to -225) 3.1; L62 (2850 to 2866, -210 to -285) 3.3; L58 (2681 to 2689, 1092 to 1114) 3.1; L28 (1381 to 1472, -92 to -241) 2.7; L69 and L70 2.2; L90 beside the drift yard 2.3.
- **Not tested:** phone, driving by hand with the keys.
- **Saving:** the owner was asleep and saves the place later; the lanes are also in `2026-12-25_N1_after_ShinbayaLanes.rbxm`.
- **For the map Claude:** the two glass towers above, and whether the high edges need a kerb or a wall.
- **Previews:** `Assets/Previews/2026-12-25_shinbaya-lanes/` 01–05.
- **Next:** N2.

## 2026-12-24 — D4 part A: garage beside the test dealership (branch `map-v2`)
- **Before:** the owner confirmed that D3 was saved. Backup: `2026-12-24_D4_before.rbxm` (`DealRoom`, `DealKit`).
- **Import:** `Deal_Garage` (`906eca2`) is in `ImportDealKit.luau` and in `ServerStorage.DealKit`, values from `studio.json`, rays pass through `Interior`, `Metal`, `Lamps`, `Details`. The picture ids are the ones that came with the FBX; the seven pictures uploaded by themselves are not used (all uploads private). `PointLight` made in `Lamps`: 26, 0.5, colour 255, 196, 128, no shadows.
- **Built:** `BuildDealRoom.luau` run as it is: 42 models, 8 show cars, 233 plain parts, 15 lamps, missing: nothing. 750 parts in the room.

| Check | Result |
|---|---|
| Sides from the street | PASS: glass room left (x 42.3 to 48.4), workbench right (x 19.6 to 22.5) |
| Cars | Widest: **Kaze RS** 7.67 wide, 16.71 long. Longest: **Aurex Zenith** 7.20 wide, 16.90 long. Tallest: Rook Wagon 6.10 (not driven). Bolt Mini has no model |
| Both cars: in forwards, out backwards, in backwards, out forwards (speed 10), in and out at 40 | PASS: nothing touched, no sudden loss of speed, no jolt on slabs or sill (height changes by at most 0.1), 7.5 free above the roof |
| Edges of the lane | PASS: Kaze at x 27 keeps 0.9 to the bench, Aurex at x 37.5 keeps 1.2 to the glass |
| Parked at the old `GarageSpawn` (30, -34), Kaze | 3.7 to the bench, 8.5 to the glass, 5.5 to the back wall, 7.7 from its tail to the opening |
| On foot round the parked Kaze, the whole garage and past the terminal | PASS |
| Light | PASS: warm at night, no glare, so 0.5 stays; by day not black; glass see-through from both sides |
| Roof sign | PASS: one line inside its frame |
| Errors | None from the garage. One from the chassis sound script (`A-Chassis Interface.Sounds:293`) while the test swapped cars |

- **Frame rate** (PC, playtest, night, Studio in front, 5 s each, both buildings in view; Studio stops at 60): level 3 and level 21: 60 fps, longest single frame 18 and 25 ms.
- **How the cars were driven:** a script set speed and steering of the real cars with the player in the seat; not driven by hand with the keys. The Kaze is not in this branch's `CarCatalog`, so it got an entry in the running test only (with the Aurex values).
- **For the game code plan:** `VehicleService.onGround` looks for the ground from 10 above the spawn point. At `GarageSpawn` (0.2 high) that is about 1 below the garage ceiling, so it works. A spawn point more than about 1 higher would put the car up at the ceiling.
- **Not tested:** phone, second player, storing and collecting cars (the plot is out of the game while the room stands).
- **Previews:** `Assets/Previews/2026-12-24_deal-garage-room/` 01–08.
- **Next:** the owner saves the place and looks at the garage. Part B (plan for the game code) not started.

## 2026-12-24 — D3: neon outside for the test dealership, D2 fixes (branch `map-v2`)
- **Before:** the owner walked through the Japanese one ("looks good") and confirmed that D2 was saved. Backup: `2026-12-24_D3_before.rbxm` (`DealRoom`, `City.Signs`, all of `City.Plots` with the poles, `DealRoomPlot`).
- **Import:** the three pieces of `Deal_Ext_Neon` are in `ImportDealKit.luau` and in `ServerStorage.DealKit`: Shinbaya sheet with the picture ids from `ImportShinKit.luau`, no new pictures, `Sign` plain dark, neon parts white. Only the three models were uploaded (private).
- **Built:** `BuildDealRoom.luau` run as it is: 41 models, 8 show cars, 226 plain parts, 15 lamps, missing: nothing. 736 parts in the room.

| Check | Result |
|---|---|
| Like the plan pictures; no gaps, no floating post | PASS: pieces meet at 19 and 33, feet on the paving, nothing reaches into the room (measured on the real mesh) |
| Flicker | PASS: front and back compared with the camera moved slightly |
| Old street sign and poles | PASS: gone |
| Neon lines | PASS: magenta and cyan at night at low and high graphics, not bleached, so not darkened; dimmed by day |
| Door | PASS: in and out in the middle and at both edges. Nine rays through the opening hit nothing, the glass beside and above it is still hit |
| Walk all round the building | PASS |
| Ceiling | PASS: warm cream at night (about 230, 196, 168 to 235, 209, 184 on the screen) |
| Ring at the reception | PASS: round |
| `RESTORE = true` | PASS: old dealership, tag, sign (neon, old colour) and both poles are back, same counts as before (72 poles, 36 signs). Then the room was built again |
| **Roof sign** | **NOT RIGHT: the name wraps into two lines and the lower neon line crosses the second one** |
| Errors | None from the room |

- **Frame rate** (PC, playtest, night, Studio in front, 5 s each; Studio stops at 60): street from 80 away, level 3 and 21: 60 fps, longest single frame 19 ms. Two earlier runs did not count, another window was in front.
- **For the map Claude, the roof sign:** `Sign` of `Deal_Ext_Neon_V3` also holds the two struts behind the panel, so its box is 6.34 high and the panel only the upper 4.64. The text is centred on the whole box. Tried in the running test only: label size (0.94, 0.66), position (0.03, 0.035) gives one line inside the frame (picture 08). Not in the script, because it was to be run as it is. The values are for the neon piece, the Japanese sign was fine without them.
- **Not tested:** phone, second player, the new lantern colour (this style has no lamps).
- **Previews:** `Assets/Previews/2026-12-24_deal-room-4/` 01–08.

## 2026-12-24 — D2: Japanese outside round the dealership test room (branch `map-v2`)
- **Before:** the owner confirmed that D1b was saved. Backup: `2026-12-24_D2_before.rbxm` (`DealRoom`).
- **Import:** the three pieces of `Deal_Ext_Japanese` are in `ImportDealKit.luau` and in `ServerStorage.DealKit`: Kirigaoka sheet with the picture ids from `ImportKiriKit.luau`, no new pictures, `Sign` plain dark. Only the three models were uploaded (private).
- **Built:** `BuildDealRoom.luau` run as it is: 41 models, 8 show cars, 142 plain parts, 15 lamps, missing: nothing. 649 parts in the room, 173,858 in the whole map.

| Check | Result |
|---|---|
| Pieces meet without gaps, no post floats | PASS: they meet at 19 and 33; all feet stand inside the paving (measured on the real mesh). The slim door posts start 0.06 above it, not visible |
| Room walls showing through, flickering | PASS: nothing of the frame reaches into the room; front and back compared with the camera moved slightly |
| Door | PASS: walked in and out in the middle and at both edges; the glass is where it was |
| Walk all round the building | PASS |
| Roof sign | PASS: on the front, readable, not mirrored |
| Sofas | PASS: brown now |
| Ring at the reception | **Better, not smooth:** no corners any more, but the edge is slightly wavy, because the corners of the three turned copies stick out |
| Lamps | On at night, off by day: PASS. **Colour: lemon yellow at night instead of warm** |
| Driveway beside it | PASS: lowest part outside the posts is a lantern at 14.36 |
| Errors | None from the room; texture pack warnings as at every start |

- **Frame rate** (PC, playtest, night, Studio in front, 5 s each; Studio stops at 60): entrance and street from 80 away, level 3 and 21: 60 fps in all four, longest single frame 27 ms.
- **For the map Claude:**
  - Lantern colour: tried in the running test only, 255, 204, 128 turns white, 255, 130, 60 strong yellow, **200, 120, 70 looks warmest** (picture 09: top left as it is now, then in this order).
  - `Trim` of the ground floor doesn't collide, but its box covers the whole doorway for rays (`CanQuery` is on). Switch that off before game code uses rays there.
  - The plot's old dark street sign on its two poles now stands in front of the left half of the building. With the name on the roof it may not be needed.
- **Not tested:** phone, second player, `RESTORE`.
- **Previews:** `Assets/Previews/2026-12-24_deal-room-3/` 01–09.
- **Next:** the owner saves the place and walks through it on the phone.

## 2026-12-24 — D1b: changes to the dealership test room (branch `map-v2`)
- **Before:** the owner confirmed that D1 was saved. Backup: `2026-12-24_D1b_before.rbxm` (`DealRoom` and `City.Signs`).
- **Changed, all in `BuildDealRoom.luau`:**
  - One statue instead of two, 1.6 times as big, side-on between the two back cars, with its own weak lamp.
  - Plain warm white ceilings (236, 224, 204) 0.1 under the marble. The opening over the escalators is only downstairs: the roof above floor 2 has no opening, so its panel is closed.
  - Floors `SmoothPlastic`, same colour and `Reflectance`. The round design at the reception stays marble.
  - Right-hand sofas 120, 70, 38.
  - Street sign of plot 28: dark panel, taken off the `NeonSign` tag so the game does not light it at night. Skipped once the sign has a `SurfaceGui`; `RESTORE` puts the old sign back.
- **Built:** 38 models, 8 show cars, 154 plain parts, 15 lamps, missing: nothing. 649 parts in the room.

| Check | Result |
|---|---|
| Statue free of escalators, cars and wall | PASS: 6.5 studs under the escalators (measured on the real mesh), 5.1 and 5.9 to the car platforms, 1.4 to the back wall |
| Walk past it on both sides (playtest) | PASS, both sides in and out |
| Floor and ceiling at night | Warm, no glare, no veins |
| Street sign at night | Dark, no glow |
| Errors | None from the room |

- **To know:** the sofas have exactly the given colour, but under the warm night light they still look rust-red rather than brown.
- **Not tested:** phone, daylight, frame rate, `RESTORE`.
- **Previews:** `Assets/Previews/2026-12-24_deal-room-2/` 01–05 (entrance, statue from the front, statue from the side with both cars, right-hand lounge, street).
- **Next:** the owner saves the place and looks at the room.

## 2026-12-24 — D1: test room of the dealership interior on plot 28 (branch `map-v2`)
- **Before:** the owner confirmed that M4f was saved. Backup: `2026-12-24_D1_before.rbxm` (`Dealerships` and `City.Plots` with the marker).
- **Statue:** `"approved": true`, final build PASS (2,863 triangles), exported and pushed to `props` (`feccf53`).
- **Import:** `ImportDealKit.luau` (new) puts the nine models into `ServerStorage.DealKit`, sizes as in the notes, all surfaces with their texture pack.
  **The blossom picture uploaded by itself stayed blank and opaque** on the cards. The copy that came with the FBX works, so the script uses that one. Two unused private uploads are left in the account (that picture set, a second copy of the statue).
- **Built:** `BuildDealRoom.luau`: 39 models, 8 show cars, 148 plain parts, 14 lamps, missing: nothing. The room has 645 parts (411 of them in the show cars) and about 57,500 triangles: models 26,545, show cars about 29,300, plain parts about 1,700. Whole map: 173,854 parts.
- **Too bright at first:** with the given values the marble glared white at night, because the game's night has `ExposureCompensation` 1 and a bright ambient light. Final values after two tries, all at the top of `BuildDealRoom.luau` (the marble inside the round floor is further down):

  | Value | Before | Final |
  |---|---|---|
  | `CREAM` (floor, ceiling) | 226, 214, 194 | 218, 198, 166 |
  | `STONE` (walls) | 205, 188, 162 | 198, 176, 144 |
  | Marble inside the round floor | 240, 234, 224 | 232, 218, 194 |
  | `GLOW` (lines at the foot of the walls) | 255, 199, 117 | 255, 170, 80 |
  | `SPOT` (lamp colour) | 255, 224, 186 | 255, 196, 128 |
  | `CAR_LAMP` | 1.6 | 0.5 |
  | `ROOM_LAMP` | 0.7 | 0.2 |
  | `MODEL_LAMPS` (new: share of the lamps inside the models) | 1 | 0.35 |
  | `SHINE` (floor `Reflectance`) | 0.08 | 0.03 |

  Light panels: strength 1 and tint as given, they look right.

| Check | Result |
|---|---|
| Walk: door, round the reception, both lounges, desk opening, behind the art wall | PASS, no invisible walls. Between a sofa and the side glass there are only 2 studs, too narrow to walk through |
| Sofas | PASS on all four sofas, one seat each: the player sits, faces the table and gets up with a jump |
| Escalators | PASS: 6.2 s up and 6.2 s down standing still, floor 2 walked round, both lanes run and jumped on. Nobody flung, stuck or fallen |
| Show cars | PASS: wheels on the platforms, no prompts |
| One player joins | PASS: got plot D12; 35 plots are left in the game |
| Errors | None from the room. `PlayerDots` messages and the `203785492` picture warning as before; `[VehicleService] no model for car BoltMini` twice, from the player's saved data, not from the room |

- **Frame rate** (PC, playtest, night, Studio in front, 5 s each; Studio stops at 60):

  | View | Level 3 | Level 21 |
  |---|---|---|
  | Entrance, looking in | 60 fps, 7.2 ms | 60 fps, 11.9 ms |
  | Floor 2 | 60 fps, 7.4 ms | 60 fps, 13.6 ms |
  | Street, 80 away | 60 fps, 7.5 ms | 60 fps, 12.0 ms |

- **For the map Claude:**
  - Roblox's own marble on floor and ceiling has strong white veins, busier than in the plan.
  - At the very lowest graphics level, where Roblox draws no lamps, the room looks cold and purple. At level 3 it is warm (picture 09). Watch for it on the phone.
  - The plot's blank white street sign (`City.Signs.DealerSign`) glares at night and hides part of the front. Not touched.
- **Not tested:** phone, second player. `RESTORE = true` was not run.

**Previews:** `Previews/2026-12-24_deal-room/` 01–09. **Next:** the owner saves the place and walks through the room on the phone.

## 2026-12-24 — Map M4f: the whole of Shinbaya (branch `map-v2`)
- **Before:** the owner confirmed that the tower lights were saved. Backup: `2026-12-24_M4f_before.rbxm`.
- **Look first:** all 1,293 footprints, 329 lamps and the lattice tower's plot. Three spots were taken, so these are **left out** (list `SKIP` at the top of `BuildShinbaya.luau`):
  1. `Shin_NeonCorner` (770, 6): the start marker of a race lies almost wholly inside it.
  2. `Shin_NeonShops` (1290, 2477), with its 3 signs: the edge of a road junction reaches 4 into its front, 2.3 high.
  3. The street lamp (3491, 826): between the walls of an underpass.
- **Built:**

  | `RADIUS` | Buildings | Signs | Lamps | Parts in all |
  |---|---|---|---|---|
  | 600 (before) | 103 | 125 | 29 | 157,819 |
  | 1200 | 653 | 967 | 128 | 164,721 |
  | `math.huge` | 1,291 | 2,033 | 328, and the lattice tower | **173,232** |

  Missing: nothing. Texture packs 1,685 of 1,685.
- **"Ground not as planned": 47 buildings, 1.5 to 2.6 off,** not about 11, and all over the district, not only at the north edge. The script put them on the real ground.

| Check | Result |
|---|---|
| Standing right | PASS for the 40 random ones and the three steepest. I measured all 1,290 buildings with a foundation: none floats |
| Door side | **One FAIL:** the slim shops at (1259, 2481) have the edge of the same road junction about 2 high in front of their door. Not moved. In front of the office at (3135, −188) the ground is about 4 lower than its door, at (3139, −252) about 2 |
| Drives at 45 | PASS, nothing touched: sb_109 (north), sb_131 (east), sb_115 (south), sb_066 (west); between the legs of the lattice tower from the road and across |
| Wide street at 150 | PASS on sb_006, nothing touched. On sb_005 my test car left the road at 150 in a bend of radius 41 to 61 and hit buildings; at 70 it took the whole street without touching anything |
| Lights | PASS: at nightfall all 6,647 neon parts and signs and 2,911 windows, shops and lamps of the district went on; by day all off. The 4 others are the station hall's invisible lamp holders |
| Lattice tower | PASS: green at nightfall, cherry blossom about 2 minutes later; red and violet and pink seen too. Day colours in the morning |
| Screens | PASS: pictures on the towers in every view I looked at, none grey; all 59 have their picture |
| Errors | None from the map. `PlayerDots` messages in the first seconds as before, one `Sounds` message each from the test car and its dashboard |

- **Frame rate** (PC, playtest, night, Studio in front, 5 s each; Studio stops at 60):

  | View | Level 3, 1200 | Level 3, all | Level 21, 600 (M4e) | Level 21, 1200 | Level 21, all |
  |---|---|---|---|---|---|
  | Middle of the crossing | 60 fps, 7.7 ms | 60 fps, 7.7 ms | 57 fps, 16.7 ms | 59 fps, 16.3 ms | 60 fps, 14.3 ms |
  | On the ring | 60 fps, 7.7 ms | 60 fps, 7.7 ms | 56 fps, 17.0 ms | 55 fps, 17.3 ms | 60 fps, 14.7 ms |
  | New street (sb_066) | 60 fps, 7.4 ms | 60 fps, 7.9 ms | – | 60 fps, 11.8 ms | 60 fps, 13.3 ms |
  | From the elevated road (1870, 2708) | – | 60 fps, 8.1 ms | – | – | **46 fps, 21.0 ms** |

  Milliseconds are processor time. Draw calls at level 21 with everything: 636, 628, 410 and 757; from the elevated road 2.2 million triangles.
  The crossing and the ring did not really get faster with more buildings: the readings differ by a few ms from run to run. The view from the elevated road is the one to watch before more is added.
- **Windows:** colours left as given. From a distance warm orange; close up (pictures 03 and 04) still a very light cream.
- **Previews:** `Assets/Previews/2026-12-24_map-M4f/`. 06 is from a few minutes before morning.
- **Next:** the owner saves (File → Save), then a second phone test with the whole district. Not tested: phone, second player.

## 2026-12-24 — `tower-lights` merged into `map-v2`, one night tested
- **Merge:** only the branch's own change: `TowerLightService`, `TowerLightController`, `Config.TowerLights` and its entry in `PROGRESS.md`. In the place only those three scripts changed; all 87 match `map-v2`. No map change (157,819 parts).
- **One whole night in CarGame_MapV2** (playtest, nightfall to morning, about 9.5 minutes):

| Check | Result |
|---|---|
| Sky tower | PASS: grey by day → red at nightfall → violet and cyan → blue and white → pink, about 2¼ minutes apart, each with its fade; back to the day colours in the morning |
| All other neon, windows, shops and street lamps | PASS: 1,128 parts on at every reading in the night, 0 by day and in the morning. The 25 other tagged parts are invisible lamp holders; their lights were on |
| Errors | PASS: none from the tower scripts. Three `PlayerDots` messages in the first seconds, as in earlier playtests |

- **Not tested:** the lattice tower (not in this block), a second player, a phone.
- **Previews:** `Assets/Previews/2026-12-24_tower-lights/` (drawn at a low graphics level, so without the glow). Backup of the scripts: `2026-12-24_towerlights_before.rbxm`.

## 2026-12-24 — Map M4e: warm windows and small fixes in the Shinbaya block (branch `map-v2`)
- **Before:** M4d was saved (the place was closed and came back with all 157,819 parts). About 20 minutes in all.
- **Built (`BuildShinbaya.luau`, new data):** 103 buildings, 125 signs, 29 lamps, missing: nothing. **Parts 157,819, as before.** Texture packs 152 of 152.
- **Window colours:** with the task's values the windows looked like the shops, so 1.15 times brighter with more blue. Final, in `WINDOWS`: **(190, 136, 106), (173, 128, 94), (198, 124, 92)**. The middle one took a second try, it was nearly white up close.
- **`Shin_LatticeTower`:** its 5 surfaces have their texture packs now; 49 of 49 in `ShinKit`.
- **Tower screens:** in the first playtest and in edit mode the screens of all 14 neon towers were plain grey. The pictures were fine, only Roblox's packed version of them did not load.
  I made those two surfaces in the kit again; they got the same pack ids, and in the next playtests the pictures were there. So it may simply have been slow loading. Look at them on the phone.

| Check | Result |
|---|---|
| Windows at night | PASS: cream to soft orange, not like the shops, from the crossing, the narrow street and the ring. The middle tone is the palest, close up a very light cream (picture 04, right) |
| Glass tower (2238, 858), screen building (1834, 857) | PASS: the glass tower's and the slim shops' boxes still meet by 0.08 at one corner, nothing visible; no other pair touches |
| The square | PASS: no ground at 40,000 points. At the edge no hole: the ground outside is 1 lower, as further out, and up to 0.5 lower than that in a thin line along the south side |
| Across the square at 45 | PASS: west to east, north to south and diagonal, nothing touched |
| Station at 207 | PASS: both ways through the middle, nothing touched, the same small rise as in M4d |

- **Level 21, night** (PC, playtest, Studio in front, 5 s each):

  | View | Draw calls | Triangles | Processor time | Frames |
  |---|---|---|---|---|
  | Middle of the crossing | 570 → 590 | 1,398,247 → 1,088,973 (−22%) | about 16 → 16.7 ms | 61 → 57 fps |
  | On the ring | 551 → 576 | 1,744,079 → 1,268,019 (−27%) | about 16 → 17.0 ms | 59 → 56 fps |

  **So fewer triangles, but no time won.** My test car stood in the block this time, and the M4d readings were shorter (1.5 s); a few frames of difference are within that.
  One reading on the ring still showed 276 draw calls and about 301,000 triangles for shadows. What takes the rest of the processor time was not measured.
- **Previews:** `Assets/Previews/2026-12-24_map-M4e/`, numbered like M4d's. Backup with the terrain round the crossing: `2026-12-24_M4e_before.rbxm`.
- **Next:** the owner saves (File → Save), then the phone test of docks, bridge and this block. `tower-lights` is merged after this step, on its own.

## 2026-12-23 — Map M4d: Shinbaya test block (branch `map-v2`)
- **Before:** M6c was saved (Studio had been restarted and came back with all 156,615 parts). About 30 minutes in all (24 Dec, 01:55 to 02:25).
- **Look first:** no building or visible wall in the 103 footprints, only pavement edges about 1 high. One invisible wall of the ring (1757, 67, 1391) now sits inside the neon tower at (1783, 1388); nobody can reach it.
- **Kit (`ImportShinKit.luau`, new):** 26 models in `ServerStorage.ShinKit`: all 13 buildings, including `Shin_DepartmentStore` and `Shin_LatticeTower`, and the 13 signs. The screens glow through an emissive mask, strength 0.5 (at 0.9 and 1.5 the pictures looked washed out), day and night; no script switches them.
- **Built (`BuildShinbaya.luau`):** 103 buildings, 125 signs, 29 lamps, 1,204 parts; missing: nothing; ground not as planned: nowhere; station ramps drop 2.4 at most.
  **Parts 156,615 → 157,819.** Texture packs 152 of 152.
- **`TowerLight` tags:** the change of 24 Dec was pulled after the first build, so the block was built a second time with it: same positions and sizes, only the sky tower's two neon parts changed their tags. Checks and drives below are from the first build, lights and frame rates from the second.
- **Changed in `BuildShinbaya.luau`, please keep:**
  1. Lamps stand on the pavement. They stood on the terrain under it, 0.7 to 1.9 too low.
  2. Station: the pads outside are flush with the hall floor and cover its sloped edge, and the ramps are 80 long instead of 40. At 207 cars jumped up to 5.5 high there; now they rise about 1 at most.

| Check | Result |
|---|---|
| Standing right | PASS: no street, pillar or car spawn point touched (nearest spawn point 17 from a lamp), all bases reach the ground, lamps exactly on the pavement |
| Buildings against each other | **FAIL, small:** the glass tower (2238, 858) and the slim shops (2198, 908) overlap by about 3.7 at one corner; the screen building (1834, 857) and the neon tower (1912, 793) by 0.3. Not moved |
| Crossing | PASS: nearest building 248 from the middle |
| Station at 207 | PASS after change 2: middle and 23 to each side, both ways, nothing touched, no speed lost, clear of the sky tower |
| Lights | PASS: windows, shops, neon, signs, 29 lamps and the hall's 4 lights on at night, off by day. The sky tower glows turquoise day and night, as planned until `tower-lights` is merged |
| Shop light in the street | PASS: soft and warm |
| Windows | **Too white:** at night the lit windows come out nearly pure white instead of warm (pictures 01, 06, 11). Models not changed |

- **Drives at 45: PASS, nothing touched.** Round the crossing; three wide streets (sb_037, sb_018, sb_035) and four narrow ones (sb_106, sb_117, sb_102, sb_098) out and back; the ring one lap each way (radius 216 and 228).
  The first lap back at radius 233 brushed the ring's rail and a lamp, because my line ran too close to the edge.
- **Frame rate** (PC, playtest, 1.5 s each, graphics level set by hand; triangles include shadows and the city behind):

  | View | Level 3, day | Level 3, night | Level 21, day | Level 21, night |
  |---|---|---|---|---|
  | Middle of the crossing | 61 fps, 225 draw calls, 187,608 triangles | 61, 223, 186,270 | 60, 570, 1,398,247 | 61, 570, 1,398,247 |
  | On the ring | 61, 174, 144,133 | 61, 174, 144,349 | 58, 551, 1,744,079 | 59, 551, 1,744,079 |
  | Narrow street | 61, 77, 40,326 | 61, 77, 40,326 | 61, 179, 184,102 | 61, 179, 184,102 |

  At level 21 Studio reports about 16 ms of processor time a frame at the crossing and on the ring, and 60 fps allows 16.7. So there is little left there, with 103 of the 1,293 buildings standing.
- **For the map Claude:** a darker or more orange window colour in `BuildShinbaya`/the kit? Move the slim shops at (2198, 908)? Small spots of terrain exactly level with the crossing's plaza show through, e.g. (2026, 1058), (2032, 1086), (2030, 1174); they were there before.
  `Shin_LatticeTower` in the kit has no texture pack for its 5 surfaces yet (rate limit, two retries failed); repair it before it is used.
- **Private uploads:** all ids are in `ImportShinKit.luau`.
- **Previews:** `Assets/Previews/2026-12-23_map-M4d/`. Backups: `2026-12-23_M4d_before.rbxm`, `2026-12-24_M4d_towertags_before.rbxm` (the block before the second build).
- **Next:** the owner saves (File → Save), then drives the block on a phone, before the other 1,190 buildings.

## 2026-12-23 — Map M6c: the rest of Minato Docks, petrol station (branch `map-v2`)
- **Before:** M6b was saved (Studio had been restarted and came back with all 155,887 parts). About 30 minutes in all, about 7 of them lost: a check with far too many rays blocked Studio.
- **Look first:** only roads, kerbs, piers and rails in the strips. The walls of underpass U6 stand at the edge of the west strip from z 741; the paving ends at 738, the nearest warehouse at about 725, so nothing touches them.
- **Built (`BuildDocks.luau`, `docks.json` v3):** 474 containers, 15 warehouses, 4 cranes, 49 lamps, 2 ships, 1 petrol station; missing: nothing. 4 old rails or walls removed, 1 trimmed.
  **Parts 155,887 → 156,615.** Texture packs 20 of 20.
- **`MapKit.Petrol_Station`:** 71.4 × 92.9 × 24.3, front −Z, three neon parts that switch at night, the 6 lights of its notes in small unseen parts. The owner said yes to the Japanese writing (23 Dec; noted on `props`).
- **Changed in `BuildDocks.luau`, please keep:**
  1. A plate behind the quay wall from z 2664 to 2692: the cleared bank was a trench there, 6 deep and about 5 wide.
  2. A plate at the quay's northern end (z 201.5 to 206.5): a hole up to 2.4 deep, which grew a little with every run, because clearing part of a terrain cell adds up.
  3. Plates under the slits on both sides of Pier 4 (up to 2.9 deep).
  4. Slopes along the back and the ends of the new west strips, like the first strip has: steps up to 1.3 at the back and 2.4 at the ends.
  5. The hill taken down for 4 studs in front of the north edge (z 70): it bulged up to 0.7 over the paving.

| Check | Result |
|---|---|
| Paving | PASS for ground and gaps (78,548 points; after the fixes the edges again): no gap; two points of ground 0.3 high remain at the very edge at (3624, 2320). Steps between plates 0.26 at most |
| Step to Quay Road | **FAIL, small:** the road stands 0.2 to 0.41 over the paving between z 70 and about 160 (limit 0.2); elsewhere fine |
| Step to Docks Road | **FAIL, small:** the kerbs stand about 0.5, up to 0.64 at some places (limit 0.5), and 1.14 at one corner beside Pier 1 (3830, 330). The asphalt itself is within 0.5 |
| Pier 1 | as expected: 0.93 at most |
| Petrol station's ground | PASS: only its own ground and the forecourt on top (12,051 points), step at the edge 0.02 to 0.31, no gap under it |
| Flicker | PASS: none in six frames of a moving view of the forecourt from about 250 studs; the rest not filmed |
| Back edge of the west strips | PASS after change 4: biggest step 0.39 per stud; one dip of 1.0 at z 2457 |
| Quay | PASS: 52 pieces in one line from z 206 to 2692, no earth in front, no upright water, both ships touch nothing |
| Standing right | PASS: containers within 0.08, crane feet 0.11, lamps 0.24; warehouse bases reach at least 2.9 into the ground; nothing inside anything else |
| Night | PASS: all windows, lamps and the station's neon on at night, off by day |
| Car spawn point (3909, 2502) | PASS: free, on the paving |

- **Drives at 45 (Aurex Zenith): PASS, nothing touched.** North yard: four lanes, both ways. South yard: three lanes, both ways, two of them through both new cranes. The place north of Pier 1, the lane at crane 1600 both ways,
  the petrol station's four lanes from Docks Road and back out, and the way behind its shop. Three first tries touched a container or a crane leg because my lines ran too close to them; repeated with better lines.
  Along the water a car has to keep to x 3939 at the cranes; at x 3943 it hits the leg.
- **Falling in: PASS.** 12 of 12 crashes at top speed (207) at seven places from z 215 to 2690 stay dry; a few hit a container first. The highest car reached 58.5, the wall about 88.
- **Frame rate** (PC, playtest, Studio in front, 5 s each):

  | View | Day | Night |
  |---|---|---|
  | North yard | 60 fps, 359 draw calls, 423,158 triangles | 60 fps, 233, 233,472 |
  | South yard | 60 fps, 248, 174,363 | 60 fps, 231, 163,769 |
  | Whole dock from Pier 1 | 60 fps, 403, 469,306 | 60 fps, 366, 438,112 |

- **For the map Claude:** lower the kerbs along the docks? Raise the first north plates to Quay Road's height (z 70 to 160)?
- **Private uploads:** model Petrol_Station 106263985601780. Images (colour / normal / rough): Petrol_Sheet 129360027650488 / 123086448221025 / 99991881205170;
  Petrol_Signs 80107544886874 / 139581189204959 / 90253222008349; Petrol_Glass 111353197330154 / 92578957937603 / 119324719681922.
- **Previews:** `Assets/Previews/2026-12-23_map-M6c/` (01, 02 and 11 in edit mode, where windows always glow). Backups: `2026-12-23_M6c_before.rbxm`, `2026-12-23_M6c_before_terrain.rbxm`.
- **Next:** the owner saves (File → Save), then tests docks and bridge on a phone.

## 2026-12-23 — Map M6b: Minato Docks (branch `map-v2`)
- **Before:** the owner confirmed that M6a2 was saved. Parts 155,148. The warehouse strip held only Docks Road's own pieces and one car spawn point, no building. About 40 minutes in all.
- **Built (`BuildDocks.luau`):** yard with quay wall, 305 containers, 8 warehouses (3 to drive through), 2 cranes, 1 cargo ship, 27 lamps; 4 old rails or walls removed, 1 trimmed. Nothing missing.
  **Parts 155,148 → 155,887.** Kit sizes as expected, texture packs 16 of 16.
- **Changed in `BuildDocks.luau`, please keep:**
  1. The bank is cleared down to −32 and 4 studs behind the wall's face before the water goes in. Water only fills air, so earth stayed in front of the quay and a strip bulged through the wall.
  2. One more paving plate at x 3940–3956, z 1992–2002: there was a ditch up to 2.4 deep between the yard, Quay Road and Pier 4.
  3. The invisible wall at the edge is 80 high, not 18: one top-speed crash at an angle threw the car 28 up and over it into the bay.

| Check | Result |
|---|---|
| Paving | PASS: no ground through it at 25,038 points; the slopes reach the ground. No flicker seen, not filmed |
| Steps | PASS at Quay Road, Pier 3 and the north end (0.07 at most). **FAIL at Docks Road:** its old kerbs stand 0.39 to 0.48 high along both sides (limit 0.15). Cars cross them without trouble; not changed |
| Quay | PASS: no earth in front, no upright water, ship touches nothing |
| Containers, cranes, warehouses | PASS: none floating, none inside another |
| Halls at top speed (208) | PASS: all three, both ways, middle and both sides, nothing touched; the turn into the gap and back onto Docks Road at 45 too |
| Cranes at 45 | PASS through both, both ways; lowest beam 48.6 up |
| Lanes from Pier 2 to Pier 4 at 45 | PASS, with two tight spots below |
| Zigzag, Docks Road in and out, Pier 3 and back | PASS (zigzag at 30, about 13 in the turns) |
| Falling in | PASS with the higher wall: 21 of 21 crashes at top speed stay dry (highest car 42 up). The 11 at 45 were driven with the lower wall, all dry |
| Night | PASS: all windows, lamps and beacons on at night, all off by day |
| Mini map | PASS: Docks Road, Quay Road and the piers show (picture 11) |

- **Tight spots:** in the lane along the water, only about 10 studs are free between a container (x 3935) and the leg (x 3945) of the crane at z 1600. The Aurex is 7.4 wide; southbound it brushed both.
  The west lane (x 3841) is closed by a lamp near z 1872 (5.7 free), so cars leave onto Docks Road there.
- **Frame rate** (PC, playtest, Studio in front, 5 s each; the draw calls changed between readings in the same place):

  | Place | fps | Draw calls | Triangles |
  |---|---|---|---|
  | Lane, day | 60 | 212 | 205,383 |
  | Lane, night | 60 | 146 | 126,574 |
  | First hall, day | 60 | 249 to 261 | 184,477 to 191,133 |
  | First hall, night | 59 | 91 | 67,076 |

- **For the map Claude:** lower Docks Road's kerbs along the docks? Move the container at the crane, and the lamp at z 1872? The air pockets along the quay (M6a2) weren't measured again; the ones at the bridge ends are unchanged.
- **Private uploads:** models Cargo_Container 102989269048892, Dock_Warehouse 128382503171723, Dock_Warehouse_Drive 131691271984323, Cargo_Ship 124882444997054, Quay_Crane 86951045516764, Streetlight_Single 131075243763411.
  Images (colour / normal / rough): container Red 132488754230679, Blue 70745407235698, Yellow 119111035393838, Green 122475270686107, all with 139217329106783 / 100889675555118;
  Cargo_Sheet 110707252910138 / 100075529505186 / 97102977408919; Dock_Brick 126167178027861 / 80817017590242 / 122961128447360; Dock_Sheet 101380189028110 / 102622246895214 / 76743411506369;
  Dock_Warehouse_Sheet 79172923679022 / 122763144697460 / 81377111637143; Quay_Crane_Sheet 110095112930841 / 110931058336030 / 125451775343367;
  Streetlight palette 87530035172083, metal 93327272793296 / 121241702585839 / 114917249192855.
- **Previews:** `Assets/Previews/2026-12-23_map-M6b/` (01, 08 and 09 were taken in edit mode, where windows always glow). Backups: `2026-12-23_M6b_before.rbxm`, `2026-12-23_M6b_before_terrain.rbxm`.
- **Next:** the owner saves (File → Save), then tests docks and bridge on a phone.

## 2026-12-23 — Map M6a2: bars on the bridge's shore stretches, water at height 0 (branch `map-v2`)
- **Before:** the owner confirmed that M6a was saved. The place was closed and reopened just before the water script ran; it came back in the saved M6a state (155,096 parts), so nothing was lost.
  About 15 minutes in all.
- **Water (`RaiseSea.luau`, as it is): done, no STOP.** Bay 125,081 columns, sea 72,265 columns (1,112,032 and 629,963 cells filled). **Both surfaces at Y 0.00** (before: −32.55). It took 1.6 s.
- **Bridge (`BuildKaikoBridge.luau`, as it is):** 0 old parts removed, 90 deck parts hidden, **52 side bars**, 38 lights. Parts 155,096 → 155,148.
- **Water on roads: PASS.** 13,955 points on 28 roads near the bay and the sea, edges included: none wet. That covers the 415 points below height 0 on Sakura Coast and Beach Road (pictures 09 and 10).
- **Wall of water: PASS for everything you can see,** with one finding below. At the beach the water's edge is never more than 0.45 studs above the sand (365 places measured).
- **Finding: air pockets under the ground.** Along the quay (x 3958 to 3986, z 1042 to 1190 and 2334 to 2426) and under both bridge ends (z 158 to 166 and 2674 to 2690) the ground is a slab
  that ends near Y −4 with air below it. `RaiseSea` leaves out columns with ground on top, so the water stands upright there, between about Y −4 and −28 (676 cell sides).
  It doesn't show from above or from the water's surface; only a diver would see it. Not changed. None lies under the piers.
- **Bridge feet: PASS.** The towers and piers stand in the water; the model reaches Y −30 (picture 03).
- **Bars: PASS.** All 52 end in the middle of the cable and in the side of the deck, checked with rays (pictures 06 and 07). None hangs over the road; near the tower tops, over 180 up, they follow the cable to 38.8 from the middle.
- **Drive (Aurex Zenith, north, right-hand lane, top speed 207): PASS,** nothing touched, at least 1.3 from the barrier. Worst jolt 3.88 at the north joint, so it was driven again: 1.87, as in M6a.
- **Frame rate on the bridge's middle by day, looking along it** (PC, playtest, Studio in front): 60 fps, longest frame 21 ms, 407 draw calls, 273,292 triangles.
- **For the map Claude:** decide whether the pockets should be filled (columns with ground on top, next to the bay). `docks.json` lies on the same shore.
- **Previews:** `Assets/Previews/2026-12-23_map-M6a2/`. Backups: `2026-12-23_M6a2_before.rbxm`, `2026-12-23_M6a2_before_terrain.rbxm` (all terrain), `2026-12-23_SeaBackup.rbxm` (taken out of the place).
- **Next:** the owner saves (File → Save); then `Docs/NEXT_DOCKS.md`.

## 2026-12-23 — Map M6a: the Kaiko Bridge, night windows, small fixes, data v5.9 (branch `map-v2`)
- **Before:** the owner confirmed that M5b was saved. Parts 155,219. About 35 minutes in all.
- **Built:**
  - `MapKit.Kaiko_Bridge`: 8 parts, 124 × 2,533.4 × 267.4, south end towards −Z, as expected. Private uploads: model 96480185059249; image ids Road 106096344921533,
    115642082135418 (normal), 114963114594977 (rough); Steel 104354994582846, 93047939761425 (normal), 91144611255661 (rough).
  - `BuildKaikoBridge`: 145 old parts removed (6 tower, 2 abutment, 137 side wall), 90 deck parts hidden, 38 lights.
  - `ImportKiriKit` (tags only) and `BuildKiriBuildings` with v5.9: 1,333 finished buildings, 0 placeholders, 1,532 fence pieces, 506 lamps.
  - **Parts 155,219 → 155,096.** Texture packs: 3,551 of 3,551, bridge included.
- **Changed in `BuildKaikoBridge.luau`:** the highway meets the bridge at an angle of about 18°, so with the slabs hidden one corner of each end showed a hole
  (about 120 square studs in the south, 63 in the north). A road-coloured plate now lies under each end (`BridgeEnd`, only seen, no collision).
- **FAIL: the towers and piers don't reach a seabed, because there is none.** The bay is a layer of water with its surface at **Y −32.5**, not 0, and nothing under it.
  The feet stop at Y −30, so they hang about 2.5 studs above the water (picture 09). The sea has been this low since M1a (the picture of 17 December shows it too). No terrain was changed.
- **Bridge ends: PASS.** Biggest step per half stud 0.03 (south) and under 0.2 (north); road 8.1 in the south, 14.2 in the north.
  One step of 0.4 to 0.5 lies on the East Highway itself, on the outer 1 to 4 studs between z 131 and 151; it isn't part of the bridge.
- **Flicker: PASS by measurement, not filmed.** No visible slab lies in the model's road except the highway's last piece: it cuts through it at the south end, within 0.06 over about 3 studs.
- **Steel collision:** the barriers leave the full 80 studs free. Its shape fills the space under the deck up to 0.06 above the road line; the drives don't feel it.
- **Drives (Aurex Zenith, right-hand lane): PASS.**

  | Drive | Result | Worst jolt |
  |---|---|---|
  | North at 45 | arrived, 71 s, at least 5.4 from the steel | 0.69 |
  | South at 45 | arrived, 71 s, at least 5.0 from the steel | 0.50 |
  | North at top speed (207) | arrived, nothing touched, 0.4 from the barrier at (4468, 2628) while the bot straightened out after the bend | 1.99 |
  | South at top speed (207) | arrived, nothing touched | 1.97 |
  | Into the side barrier at 99 | tipped up on the truss, landed on its wheels, stayed on the bridge | – |

  The approaches were driven at 110, because of the bend at each end.
- **Mini map: PASS,** the bridge shows as before (picture 10).
- **Windows: PASS.** 1,338 of 1,338 dark at noon and glowing at night. Longest frame at the switch, with all of them loaded: **73 ms** (27 ms before it). One short hitch on this PC; phones not measured.
- **Fence ends: PASS.** None on a temple path. Both lamps and the lantern pole are gone.
- **Performance on the bridge's middle, looking along it** (PC, playtest): 60 fps by day and by night, 211 draw calls, 163,684 triangles, GPU 0.4 ms, CPU 6 ms.
  Studio was in front only for short moments, so its graphics level was probably still low; at a higher level there is more to draw.
- **At a low graphics level the far half of the bridge isn't drawn** until you come closer (pictures 03 and 04), and from the shore the whole bridge can be missing.
  Expect that on weak phones: each half is one large part.
- **For the map Claude:** the sea level (decide before the docks: the ship and the quay are planned for water at 0), and the bridge at low graphics levels.
- **Previews:** `Assets/Previews/2026-12-23_map-M6a/` (01 and 02 are taken in edit mode, where everything is drawn). Backup: `2026-12-23_M6a_before.rbxm`.
- **Next:** the owner saves (File → Save) and judges the dark windows (picture 07); then `Docs/NEXT_DOCKS.md`.

## 2026-12-23 — Map M5b part 2: all of Kirigaoka, areas B and C, data v5.8 (branch `map-v2`)
- **Before:** the owner confirmed that area A runs well on a phone, by day and at night. Parts 139,436.
- **Built:** `BuildKiriBuildings` as it is, 2.4 seconds: **1,333 finished buildings, 0 placeholders**, 5 terraces, 3 temple courts, 122 middles, 1,533 fence pieces,
  508 lamps, 36 vending machines, 695 trees. **Parts 139,436 → 155,219.** Texture packs: 3,509 of 3,509.
- **Houses (all 1,333): PASS.** None on a street, shortcut, parking lot or dealership pad (D32–D36), none inside another, no floating corner.
- **Lamps (472), lantern poles (110), vending machines (36): PASS except two spots.** None before a door, in a house or on a shortcut.
  - The lantern pole at (3032, −1669) stands with its edge on a `StreetCorner`.
  - The lamp at (3301, −1511) stands on a dealership's `Driveway`, 0.34 sunk into it.
- **Fences (35,976 studs): PASS except the spot from part 1** (the end on `M011`'s western way in). None in a house, on asphalt, on a bay or a pad; no gap; no tree or lamp in one.
- **`M050`: PASS with a remark.** The hall stands flat on its terrace (tilt 0). The way in from the southeast, near (3400, −2430), is open for a box 16 wide.
  From there round the terrace's northeast corner to the front steps only 2 to 4 studs stay free, near (3371, −2352): a player fits through, a car doesn't.
- **`M028`'s shortcut: PASS.** Open from end to end, nothing within about 11 studs of its middle line.
- **Drives at 45, right-hand lane, no braking on these streets:**
  - **`kg_012`, whole length: PASS,** worst jolt 0.22.
  - **`kg_000`, all the way round in two halves:** arrived, worst jolt 0.41. **It brushed one lamp** at (3665, −2394), 1.5 studs from the asphalt, where the bot ran 4.7 studs
    wide in the southeast bend.
  - **`M011` west to east (extra, because of the fence end): PASS,** nothing touched.
- **Performance** (PC, playtest, Studio's window in front, looking along the street):

  | View | Time | Frame rate | Draw calls | Triangles | GPU per frame | CPU per frame |
  |---|---|---|---|---|---|---|
  | (1812, −1763) | day | 60 | 292 | 387,124 | 1.2 ms | 10.6 ms |
  | | night | 60 | 165 | 321,318 | 0.6 ms | 7.9 ms |
  | (3097, −2207) | day | 60 | 459 | 1,040,450 | 2.8 ms | 13.7 ms |
  | | night | 60 | 139 | 487,486 | 0.5 ms | 7.2 ms |
  | (2300, −1450) | day | 58.5 | 347 | 512,772 | 2.8 ms | 14.1 ms |
  | | night | 60 | 246 | 448,173 | 1.1 ms | 8.8 ms |

  60 is Studio's limit. The night values were taken first, soon after the window came to the front, and Roblox raises the quality step by step, so day and night
  can't be compared directly. **M5a's numbers are too low:** with the window behind others Studio also draws less (111 calls and 119,631 triangles at (2300, −1450)).
  About 67,000 to 68,000 parts were streamed in.
- **For the map Claude:** the fence end at `M011`, the pole, the driveway lamp, the narrow corner at `M050`, and perhaps the lamp in `kg_000`'s bend.
  Nothing was changed in the script or the data.
- **Previews:** `Assets/Previews/2026-12-23_map-M5b/` 02–08. Backup: `2026-12-23_M5b_part2_before.rbxm`.
- **Next:** the owner saves (File → Save) and tries the whole district on a phone.

## 2026-12-23 — Map M5b part 1: lamps moved, back fences in area A, data v5.8 (branch `map-v2`)
- **Built:** `BuildKiriBuildings` with `AREAS = { "A" }` (changed only in the run): 493 finished buildings, 0 placeholders, 498 fence pieces (11,236 studs),
  198 lamps, 14 vending machines. Parts 137,302 → 139,436. Texture packs: 1,474 of 1,474.
- **Lamps (162), lantern poles (36), vending machines (14) of area A: PASS.** None on asphalt, before a door, in a house, on a shortcut or temple path.
- **Fences: PASS except one spot.** None in a house, on asphalt or on a parking bay; no gap (the stone foot is at least 0.96 in the ground everywhere);
  no tree or lamp in one, the nearest trunk 3.1 studs away.
  - **FAIL: one fence end stands on `M011`'s western way in.** The pieces (2594.6, −2250.6) to (2587.4, −2261.9) to (2586.2, −2261.5) reach about 2 studs over
    the northern edge of the 20 wide path; 18 studs stay free.
- **Shortcut drives at 45: PASS.** `M016` and `M026` from end to end, nothing touched. Closest: 2.75 studs to a fence foot at `M016`'s end (2645, −1322).
- **For the map Claude:** end that fence about 3 studs earlier. Nothing was changed in the script or the data.
- **Previews:** `Assets/Previews/2026-12-23_map-M5b/` 01. Backup: `2026-12-23_M5b_part1_before.rbxm`.
- **Next:** part 2 (areas B and C) only after the owner's clear yes that area A runs well on a phone, by day and at night.

## 2026-12-23 — Map M5a part 2: area A, the middle of Kirigaoka, data v5.6 (branch `map-v2`)
- **Before:** the owner confirmed that the test street and both courts run well on a phone. Parts 131,727; `StreamingEnabled` true, `StreamingMinRadius` 512,
  `StreamingTargetRadius` 2048 (not changed).
- **Built:** `BuildKiriBuildings` as it is (`AREAS = { "A" }`), under 1 second: **493 finished buildings, 0 placeholders**, 4 terraces, 3 temple courts, 34 middles,
  528 garden walls, 199 lamps, 15 vending machines, 283 trees. **Parts 131,727 → 137,302.** Texture packs: 1,477 of 1,477. Parts 1 and 2 together took about 20 min.
- **Houses: PASS** (all 493 checked, not only 20): none on a street, shortcut, temple path or parking lot, no floating corner, none inside another.
- **Lamps: FAIL** (all 163 street lamps of area A checked).
  - **31 stand on asphalt**, 28 of them on the rounded street corners (`StreetCorner`), which the data doesn't know about, 3 on the street itself:
    (2309, −2109), (2726, −1379), (2828, −1958). The 28: (2531, −2243), (2323, −1337), (2387, −1371), (2519, −1377), (2170, −2496), (2328, −1198), (2276, −1365),
    (2651, −1529), (2322, −1382), (2454, −1395), (2558, −1399), (2616, −1025), (2524, −735), (2181, −814), (2227, −735), (2322, −1120), (2863, −728), (2358, −1716),
    (2888, −1996), (2888, −1780), (2523, −2359), (2685, −2427), (2183, −2227), (2864, −957), (2406, −2481), (2310, −2055), (2223, −2032), (2305, −1681).
  - **About 10 stand before a door or gate:** `Kiri_ModernHouse` K0447, K0440, K0351, K0345, K1093; `Kiri_RowHouse` K0052, K1091 (edge); `Kiri_Shop` K0551;
    `Kiri_OldHouse` K0044, K0693. Read from pictures of the models, so the edges are approximate. Doors, seen from the street, as studs right of the house's
    middle: modern house 2 to 7, row house −4 to 5, shop −2 to 2, old house's gate 0 to 6.
- **Lantern poles: PASS** (all 36): on the pavement, none before a house's middle. **Vending machines:** all 15 on the pavement; the one at (2917, −729) stands
  before the windows of K0060.
- **Earlier parts: PASS.** 4 parking lots with 190 bays as before, `M001`'s walls and paths unchanged, `M011`'s path edges no longer lie on a street (M4c's leftover is gone).
- **`M022`: PASS.** All three ways in open, highest step on a path 0.08 (0.30 at the path edges).
- **Drives at 45:**
  - **`M022`, both ways: PASS,** nothing touched, braking to 22 for the sharp corners. Worst jolt 0.48 and 1.30.
  - **`kg_000`, both stretches through area A, in the right-hand lane: PASS,** nothing touched, worst jolt 0.07.
  - **`kg_098` (extra): touches.** At 45 without braking the car runs wide in the bend near (2690, −965) (radius about 42) and scrapes a `Kiri_OldHouse` and its garden wall.
- **Performance** (PC, playtest, looking along the street from the nearest one). **The frame rate couldn't be measured:** Studio holds it at 15 while its window isn't in front.

  | View | Time | Draw calls | Triangles | GPU per frame | CPU per frame |
  |---|---|---|---|---|---|
  | (2300, −1450), `kg_014` | day | 111 | 119,631 | 3.5 ms | 6.5 ms |
  | | night | 111 | 119,631 | 4.4 ms | 6.3 ms |
  | (2600, −1780), from `kg_100` | day | 100 | 98,650 | 2.9 ms | 6.4 ms |
  | | night | 100 | 98,650 | 3.2 ms | 6.3 ms |

  About 61,400 parts were streamed in at both.
- **For the map Claude:** move the 31 lamps off the corners and the 10 away from the doors. Nothing was changed in the script or the data.
- **Previews:** `Assets/Previews/2026-12-23_map-M5a/` 03–08. Backup: `2026-12-23_M5a_part2_before.rbxm`.
- **Next:** the owner saves (File → Save) and tries area A on a phone; then areas B and C.

## 2026-12-23 — Map M5a part 1: smooth pagoda path, data v5.6 (branch `map-v2`)
- **Built:** `BuildKiriBuildings` with `AREAS = {}` (changed only in the run): 72 finished buildings, 0 placeholders, 3 terraces, 2 temple courts,
  45 lamps, 73 trees. Parts 131,743 → 131,727. Texture packs: 481 of 481.
- **`M011` at 45, both ways: PASS.** The KestrelGT bot arrived west to east and east to west without touching anything on the whole route. It never fell below
  44 in front of the pagoda; at least 6 studs free beside the terrace, worst jolt 0.86. It didn't brake in front of the pagoda, only for the sharp bends further east.
- **West steps: PASS.** Walked up, down and up again without a jump.
- **Previews:** `Assets/Previews/2026-12-23_map-M5a/` 01–02. Backup: `2026-12-23_M5a_part1_before.rbxm`.
- **Next:** part 2 (area A, 421 more buildings) only after the owner's clear yes that the street and both courts run well on a phone.

## 2026-12-23 — Map M4c: temple paths moved off the court walls, data v5.5 (branch `map-v2`)
- **Time:** about 10 min. `BuildKiriBuildings` run as it is: 72 finished buildings, 0 placeholders, 3 terraces, 2 temple courts, 52 lamps.
  Parts 131,706 → 131,743. Texture packs: 488 of 488.
- **Check 1, walls, lamps and path edges:**
  - **Walls: PASS.** None on a path in `M001` or `M011`; nearest 9.5 studs from a path's middle line.
  - **Lamps: PASS.** One lamp's collision box reaches 0.23 over the edge of a path at (2604, −2266), its foot doesn't.
  - **Path edges: small FAIL.** At `M011`'s eastern way in both edges still end on the round end of the street (`BendDisc`), near (2866..2871, −2352..−2356)
    and (2878..2883, −2367..−2370). They are at most 0.3 high. All other edges stay off the streets.
- **Check 2, pagoda: PASS.** It stands fully on the shorter terrace (1.3 studs left in front), the steps reach the ground, the last one 0.3 high.
- **Check 3, drives:**
  - **On the exact middle line: PASS.** A car-sized box (8 x 17) moved along all four routes touches nothing; at least 4 studs of side room in `M011`, 6 in `M001`.
  - **`M011` west to east at 45: FAIL.** The KestrelGT bot slides wide in the S-bend in front of the pagoda and hits the pillar at (2690, −2245), as the path points
    at the pillar and then turns away within about 40 studs. By speed: **45 hits it, 40 scrapes it, 35 and 30 are clean** (worst jolt 0.55).
  - **`M011` east to west at 45,** braking to 22 for sharp bends: arrived, worst jolt 1.03; brushed the pillar at (2592, −2294) and a lamp near (2803, −2275).
    Without braking it hit that lamp hard.
  - **`M001` once round at 45,** braking for sharp corners: arrived; the new south-east corner is clean. It touched the wall only in the near U-turn from the ring
    to the northern way out (2681, −2001), and one lamp at a ring corner (2535, −1976).
- **For the map Claude:** a straighter line in front of the pagoda (or no pillar there) would make 45 work; the two edge ends above need about 6 studs more.
- **Previews:** `Assets/Previews/2026-12-23_map-M4c/` 01–02. Backup: `2026-12-23_M4c_before.rbxm`.
- **Next:** the owner saves (File → Save) and tries the test street and both courts on a phone.

## 2026-12-23 — Map M4b: two temple courts, M008's new end, data v5.4 (branch `map-v2`)
- **Time:** about 35 min. No terrain import, no full rebuild. M4a was saved: it was still there after a Studio restart.
- **Built:** 72 finished buildings (temples aren't counted), **0 placeholders**, 3 terraces, 2 temple courts, 73 trees, 39 lamps, 6 middles.
  **Parts 130,564 → 131,706.** The 10 new models add about 217,000 triangles; the M4a models have about 121,000.
- **The 10 imports:** all sizes match NEXT.md to 0.1 stud, fronts at −Z, wall lengths along X. `ImportKiriKit` now only adds what is missing; the first ten
  weren't touched. It also makes the `KiriFlagstone` material, so nothing had to be clicked.
- **Stairs (owner, 23 Dec: yes, walkable):** the white hall and the pagoda have the precise collision instead of box and hull. A character walked up the
  terrace steps and the temple's own stairs at all three.
- **Texture packs:** the rate limit hit again (6 surfaces). Fixed in the kit before building: 46 of 46 in the kit, 475 of 475 in the city.
- **Two changes in `BuildKiriBuildings`:**
  - Path pieces with the same `drop` lay at exactly the same height where they cross (282 square studs in `M011`, 11 in `M001`) and showed jagged edges.
    Each piece now gets up to 0.012 extra depth.
  - 10 corner pillars showed up to 0.37 of daylight on their low side. A pillar's foot now goes below its own lowest corner; 0 of 131 wall pieces show daylight.
- **FAILS, needs new data: the wall stands on the paths at two places.** `kirigaoka_courts.py` keeps the wall line clear of houses, temples and the three
  gates, but not of the paved areas (`PU2`). Not changed, because planned houses stand 1.1 and 1.4 studs behind `M011`'s wall (K0275, K0303).
  - **`M011`, in front of the pagoda:** pillar at (2690.5, −2245.3), 12.5 studs into the 26 wide path and 9.5 into the 20 wide one. 21 studs stay free
    there, partly over gravel. **A car on the path's middle line at 45 hits the pillar.** Picture 08.
  - **`M001`, south-east corner of the ring:** three wall sections up to 9.9 studs into the path near (2678, −1807). Fine when braking for the corner; at 45
    without braking the car hits the wall. Picture 09.
- **Other checks:**
  - **Temples:** flat on their terraces, front to the south, no gap. Ramps behind them: worst step 0.03.
  - **Walls:** worst gap 0.01, no built house touched.
  - **Paths:** flagstones on all 65 pieces, no gravel through them in 10,946 points.
  - **Ways in:** all six open, worst step 0.30. Path edges at most 0.29 high, bed edges 0.37, the sand garden's wooden edge 0.57.
  - **`M008`:** open from end to end, worst step 0.08. Picture 07.
  - **Lantern poles:** 24, none in front of a door. Picture 10.
- **Drives (KestrelGT bot, 45, braking to 22 for sharp corners):**

  | Route | Result | Worst jolt |
  |---|---|---|
  | `M001`: in from the east, once round, out north | arrived, touched something at the way out (2681, −2002) | 1.35 |
  | `M001`: north to west / west to east at 55 | arrived / arrived | 1.36 / 0.85 |
  | `M011`: west to east | arrived, **hit the pillar in front of the pagoda** | 7.37 |
  | `M011`: east to west, round the pillar | arrived | 0.96 |
  | `M008` both ways, into lot A | arrived | 0.31 |
  | Over a bed edge, through the sand garden, at 25 | arrived, not stuck | not measured |

- **Frame rate: not measured.** Studio held itself at 15 fps because its window wasn't in front (empty sky also gave 15.0). Work per frame in `M001`: GPU 5.4 ms
  and CPU 7.1 ms by day, 5.5 and 7.3 at night, 120 draw calls, 182,000 triangles. The M4a street in the same run: 3.1 and 6.5 ms.
- **Small things seen:** the path edges run a little way out onto the street at `M011`'s eastern way in (2880, −2357). Not tested on a phone or in the live game.
- **Previews:** `Assets/Previews/2026-12-23_map-M4b/` 01–10. Backups: `2026-12-23_M4b_before.rbxm`, `2026-12-23_M4b_KiriKit_and_flagstone.rbxm`.
- **Next:** the owner saves (File → Save) and tries the street and both courts on a phone; the map Claude moves the wall or the paths at the two places.

## 2026-12-23 — Map M4a: Kirigaoka test street and four parking lots, data v5.2 (branch `map-v2`)
- **Time:** about 25 min. No terrain import, no full rebuild. Not saved in Studio yet when this was written.
- **Built with `BuildKiriBuildings` as it is:** 72 finished buildings, **0 placeholders**, 43 garden walls, 20 lamps, 60 lanterns, 5 vending machines,
  4 middles, 53 trees, 4 parking lots (190 bays). **Parts 127,952 → 129,651** (+1,699).
- **The 10 imports:** all sizes match NEXT.md to 0.1 stud; textures, glow, awning colours and the vending sign arrive. New script
  `Tools/ImportKiriKit.luau` makes `ServerStorage.KiriKit` from the uploads. Different from what NEXT.md says:
  - **The front arrives at −Z, not +Z,** so no model is turned.
  - `CollisionFidelity` can't be changed on an imported MeshPart (ignored without an error); the script makes each part anew with the right one.
  - The `StreetLight` tag sits on the `Light` part, not on the model as in `studio.json`: `LightingController` switches the tagged part itself.
- **Texture packs (would have shown only in the live game):** Studio uploads one "texture pack" per SurfaceAppearance and hit Roblox's rate limit.
  65 of 261 surfaces (sheet A: 26 buildings, awnings, siding) had none and could have been untextured outside Studio. Fixed by copying one finished surface to
  all others: now 261 of 261 in the city and 29 of 29 in the kit. Rerunning `BuildKiriBuildings` is safe; after `ImportKiriKit` check again.
- **Checks:**
  - **On a street, shortcut or lot:** 0 of 16,268 points under buildings, walls, poles, lamps, machines and trunks.
  - **Foundations:** no gap; each goes at least 1.95 below the lowest ground. The floor is level with the highest ground corner, so on the steep parts
    **shop floors are up to 1.83 above the pavement in front** (K1304); the most is 2.93 (row house K0898).
  - **Shortcuts:** `M003` worst step 0.29, `M024` 0.18, `M026` 0.29, nothing in the way.
    **`M008` FAILS: its lane runs under the raised pad of dealership D36** (z −2031 to −2102, a wall up to 7.3 high), then meets lot walls near
    (3102–3126, −2124..−2145). Not changed, because the positions are locked. Lot A and both its entrances are south of it and work. Picture 08.
  - **Lots:** 9,801 rays each: no ground, grass or tree. Entrance steps at most 0.08. No flicker seen in two moving-camera series (A and C).
  - **Lanterns:** at least 16.3 clear.
  - **Mini map:** unchanged; it reads only the road folders.
- **Frame rate in Studio on this PC** (playtest, on the street): day 58.7, night 60.2 fps (Studio's limit is 60). GPU 3.3 ms, 250 draw calls, 224,000 triangles.
  Not tested on a phone.
- **Drives (KestrelGT bot), all arrived:**

  | Route | Time | Worst jolt |
  |---|---|---|
  | `kg_014` up / down at 45 | 31 / 30 s | 0.18 / 0.20 |
  | `kg_014` up / down at top speed (131 / 122, 50 in bends) | 26 / 26 s | 0.34 / 0.34 |
  | `M026` and lot C at 65, both ways | 7 / 7 s | 0.49 / 0.41 |
  | Into lot A and a bay / out again | 10 / 13 s | 0.16 / 0.20 |

- **Hits at about 30–40, then reverse:** storehouse stops the car 0.07 from its wall (not at the door roof); lamp, garden wall and vending machine
  stop it too. It never got stuck: reversed 16–19 studs in 2 s each time, upright 0.99 or better.
- **For the map Claude:** `M008`'s lane; some lantern poles stand right in front of a shop door (K0908, picture 03); windows glow by day too
  (`studio.json` has no day/night switch for them).
- **Previews:** `Assets/Previews/2026-12-22_map-M4a/` 01–11. Backups: `2026-12-22_M4a_before.rbxm`, `2026-12-23_KiriKit_with_texture_packs.rbxm`.
- **Next:** the owner saves (File → Save), drives the street and tries it on a phone.

## 2026-12-22 — Map M3h fixes: the "seen, not fixed" list (branch `map-v2`)
The owner asked for the leftovers of M3h to be fixed. All of it is in `BuildKirigaoka`; the data files are unchanged. Not saved in Studio yet when
this was written.
- **Open slot beside every ribbon (was: h2_2 mouth, link notch):** the data keeps the ground 2.5–3 away from all nine ribbons, on both sides.
  524 strip wedges close it. Now 0 open cells round the 18 ribbon corners, and 0 of 17,840 points have verge over a ribbon. What is left are
  the uneven tips where the verge ends (5 of 540 cross-sections).
- **Hakuren link, left edge:** 0.90 → **0.09**. The link's edges and centre now take the height of Hakuren's real slabs (`MEET`), faded in over 60.
  Largest step anywhere across it 0.19, at (3810, −2505); steepest 8.2%.
- **0.42 step on h2_2 at (3778, −639):** not real. The ray went into the seam between the ribbon's two halves. Finer rays: at most 0.03.
- **Grass through the link (new):** blades grew through the road from the ground close under it. Ground under Kirigaoka's parts is now painted
  from grass to earth (16,264 columns).
- **High ground beside ribbons:** the script skipped columns with one corner under paving; it now lowers those too. **32 columns still count as high,
  up to 2.9, left on purpose:** most are the slope that carries Hakuren Road, about 15 from the link. None is on paving.
- **Checks on the final build:** streets 17,139 samples, 0 holes, 0 terrain, at most 0.044 off. RB5: 0 of 4,212 rays hit ground above the slabs.
  **Parts 127,428 → 127,952** (Kirigaoka 6,115 → 6,639, the rest unchanged).
- **Drives (before the grass was painted, which changes no shape):** loop with bends at 90 arrived in 66 s, worst jolt **4.87** at (3588, −2435)
  (9.75 before), upright 0.96, still 46 off its line there. RB5–link–streets–h2_2 arrived in 168 s, worst jolt 1.01, upright 0.99.
- **Not done:** the 6 terrain spikes from M3h, and the 8 possible flicker points, were not on this list.
- **Previews:** 10–12 in `Assets/Previews/2026-12-22_map-M3h/` (09 is the mouth before the fix).
- **Next:** the owner saves the place (File → Save) and drives it.

## 2026-12-22 — Map M3h: data v4.23, Kirigaoka finished (branch `map-v2`)
- **Time:** about 21 min (13:44–14:05). No terrain import, no full rebuild. Not saved in Studio yet when this was written.
- **Built:** 2,093 corner wedges, 1,299 verge and ground-edge wedges, 121 lot walls, 498 street slabs, 427 discs, 1,856 ribbon wedges,
  189 ground tiles, 130 green wedges. Then markers, D32–D36, LevelPlots and 150 park trees.
- **Terrain patch v4.23:** 421,301 columns, worst check 0.44, **3,019 crumbs removed**. A second sweep in BuildKirigaoka removed 1,858 more.
- **Parts: 124,136 → 127,428** (about 128,000 expected).

  | | Expressway | JunctionProps | Roads | Kirigaoka | Touge | Plots | Park | Markers | SpawnPoints | Signs |
  |---|---|---|---|---|---|---|---|---|---|---|
  | Before | 70,748 | 32,514 | 13,944 | 2,865 | 2,905 | 680 | 300 | 85 | 59 | 36 |
  | After | 70,671 | 32,521 | 13,943 | 6,115 | 2,908 | 790 | 300 | 85 | 59 | 36 |

- **Checks:**
  - **Streets, every 8 studs, centre and both edges:** 17,139 samples, 0 holes, 0 terrain, at most 0.044 off the plane (kg_017).
    D36's driveway no longer sticks up over kg_027.
  - **Corner fills:** 22,029 sections, 0 gaps over 0.5. Possible flicker at 8 of 89,306 points: 4 where D36's driveway lies level with a
    bend disc near (3205–3219, −2108..−2115), and 4 single points at (1567, −2003), (1637, −1198), (1854, −1737), (3429, −1079).
  - **Spikes: 6 left, expected 0** (22 before the second sweep). They are 1.7–2.3 high, on steep banks and ridges, none on paving: (2582, −2678),
    (2602, −2750), (2882, −2742), (3134, −2730), (3478, −2590), (4094, −2862).
  - **Hakuren link onto Hakuren Road:** steps 0.13 at the centre, 0.04 at the right edge, **0.90 at the left edge** (3798, −2502). About 8% steep.
  - **Driveways D32–D36:** all reach their road, 0 holes. Steps 0.25, 0.33, 0.10, 0.33, 0.23; grades 2, 0, 8, 1, 1%.
  - **RB5:** 0 rays hit ground above the slabs on the ring and arms (907–944 before). One ray 0.07 high on an old road strip at (3288, −2642).
  - **Mini map data:** 96,939 characters (limit 200,000).
  - The streets and spikes were measured before the last rerun, which only touched h2_1 and h2_2.
- **Drives (KestrelGT bot):** both arrived.

  | Route | Time | Worst jolt | Least upright |
  |---|---|---|---|
  | Loop, bends at 90 (158 top) | 65 s | **9.75** at (3588, −2435) | 0.92 |
  | RB5 once round, Hakuren, link, streets, loop, h2_2 | 168 s | 1.01 | 0.99 |

  On the loop the car slid onto the verge and drove back, as intended. In the north-east corner it went 46 off its line, briefly past the verge
  onto the ground, which gave the hard jolt.
- **Causes found, and changed in the scripts (not in the task file):**
  - **RB5 (BuildJunctions):** the brown ground also came back from BuildRoads, which banks earth along `hakuren_rd` right up to the ring's centre.
    After it cuts a road again, BuildJunctions now lowers ground that shows over its own slabs (352 columns here).
  - **Rails at h2_1 / h2_2 (BuildRoads):** the crooked rail was at about (3952, −616), not (3780, −620). BuildRoads rounded off h2_1's end past h2_2's far
    edge, and the rail stepped round it. It is one straight line now. A 12-stud opening at x 3938–3950 stays, because a car spawn point is there.
  - **Crumbs (BuildKirigaoka):** a last sweep up to 400 round the district, because BuildRoads leaves new crumbs after the patch.
  - Because of these fixes, steps 3, 4 and 6 (for h2_1, h2_2 and hakuren_rd) and LevelPlots were run again after step 7.
- **Seen, not fixed (for the map Claude):**
  - **h2_2 mouth on the loop, about (3675, −740):** the verge stops just short of the ribbon on both sides, so a narrow wedge of lower ground shows
    beside the road (`09_h2_2_mouth.jpg`).
  - **Hakuren link at the loop, about (3536, −2422):** a notch a few studs wide and 6 deep between the verge and the link's left edge, beside the road.
  - The link's left edge is 0.90 off Hakuren Road.
  - 22 ground columns up to 2.9 above the bank limit beside the link and the loop's north side, not on paving.
  - One 0.42 step at the centre of h2_2 at (3778, −639), as in M3g.
- **Pale streaks:** gone in the shot from about 1,000 studs.
- **Previews:** `Assets/Previews/2026-12-22_map-M3h/`. Owner photos 1 and 2 have no coordinates; those shots show similar corners, maybe not the same ones.
- **Next:** the owner saves the place (File → Save) and drives it.

## 2026-12-22 — Map M3g: data v4.22, Kirigaoka as one even hillside (branch `map-v2`)
- **Time:** about 33 min (12:42–13:14). No terrain import, no full rebuild. Not saved in Studio yet when this was written.
- **Built:** 498 street slabs, 404 discs, 1,808 ribbon wedges, 451 ground tiles, 130 green wedges. Then markers, D32–D36, LevelPlots,
  150 park trees, and invisible map slabs under all nine ribbons.
- **Terrain patch v4.22:** 389,654 columns, worst check 0.36.
- **Parts: 159,507 → 124,136** (35,371 fewer).

  | | Expressway | JunctionProps | Roads | Touge | Kirigaoka | Plots | Park | Markers | SpawnPoints | Signs |
  |---|---|---|---|---|---|---|---|---|---|---|
  | Before | 106,473 | 32,697 | 16,361 | 2,909 | – | 587 | 300 | 85 | 59 | 36 |
  | After | 70,748 | 32,514 | 13,944 | 2,905 | 2,865 | 680 | 300 | 85 | 59 | 36 |

  Compared with the backup: outside the district no kind of part changed by more than 10.
- **Checks:**
  - **Flatness, every 8 studs, centre and both edges:** 17,139 samples, 0 holes, 0 terrain. Under 0.1 off the plane except 6 samples:
    3 where D36's driveway lies over kg_027 near (3206, −2106), up to 1.27; and 3 at bend corners, 0.30 low
    (kg_004 (1739, −1003), kg_015 (1866, −2037), kg_059 (2510, −2125)).
  - **Joins:** eight ribbons have steps up to 0.19 and are at most 15.1% steep. One centre sample on `kgc_h2_2` steps 0.42 at (3778, −639).
    A few single rays fell through hairline seams.
  - **`kgc_hakuren_link`:** centre and right lanes step 0.08 at most, 14.9% steep. **The left edge still meets Hakuren's kerb and slab:**
    5.3 at (3678, −2483), 1.2 halfway to the left at (3708, −2486). The link leaves Hakuren at too flat an angle.
  - **Terrain or grass through streets, ribbons and tiles:** 0.
  - **Driveways D32–D36:** all reach their road, 0 holes, steps up to 0.39. Grades 11, 10, **24 (D34)**, 7 and 9%.
  - **Pads against the hill:** D32's back edge stands about 12.5 above the ground, D35's back edge lies about 10.7 below it.
- **Drives (KestrelGT bot):** no car rolled.

  | Route | Speed (studs/s) | Worst jolt | Least upright |
  |---|---|---|---|
  | Loop, bends at 90 | 158 top | **9.91, ran off the road** | 0.73 |
  | Loop, bends at 50 | 158 top | 0.74 | 0.99 |
  | kirigaoka_e, bamboo_lane, kn_1, hanamori_rd, h2_2 | 45 | 0.48–0.86 | 0.99 |
  | kirigaoka_gate | 45 | 1.12 | 0.96 |
  | hakuren_link | 35 | 0.49 | 0.99 |
  | th_1 | 45, then 25 | **5.22**, then 0.23 | 0.97, then 0.99 |
  | kirigaoka_w | 45, then 25 | **9.13**, then 0.39 | 0.92, then 0.99 |
  | kg_012 and kg_014 uphill | 45 | 0.25 and 0.18 | 1.00 |

  In the three bad runs the bot took the bend too fast and slid off the loop's outer edge, where the ground is 0.7–1.5 lower. With slower
  bends it stayed on the paving. The loop has no kerb or rail on that side.
- **Changed from the task file, all in the scripts:**
  - **ApplyTerrainPatch:** also clears voxels that are 2% full or less. They were left hanging as cones through the tiles. (1,260 of them were
    cleared in the place directly, because the patch had already run.)
  - **BuildKirigaoka:** lowers ground that still shows after the build (Hakuren's bank buried its link by up to 15). The Hakuren link follows
    Hakuren's height until it is clear of its slab. Rails and kerbs open only where the street is less than 2 below them. Ribbons run 4 studs
    on into the older road.
  - **BuildScrambleRing:** trims the arms' DeckWalls at radius 261; it used to delete them whole, which is why they were missing. **This change
    has not been run.** The four walls of `ring_cross` and `ring_cross_s` were put back in the place directly.
- **Seen, not fixed:**
  - From roughly 700 studs away, pale streaks of ground show across the streets. Up close they are gone and the scan finds nothing: it is
    Roblox's low-detail distant terrain. The ground lies only 1–2 studs under the paving; lower ground would probably hide it.
  - Small terrain spikes up to 3.2 high on the banks outside the loop, for example (2734, −2558). None on paving.
- **Not measured:** the mini map data size (99 KB in M3f, limit 200 KB).
- **For the map Claude:** steeper angle for `kgc_hakuren_link` at Hakuren, D36's driveway over kg_027, D34's 24% driveway, D32 and D35 pad
  heights, a lower ground under the paving, a kerb or level verge outside the loop.
- **Previews:** `Assets/Previews/2026-12-22_map-M3g/`. The owner's four spots are matched by eye, because the photos have no coordinates.
- **Next:** the owner saves the place (File → Save) and drives it.

## 2026-12-22 — Map M3f: data v4.21, Kirigaoka cleanup (branch `map-v2`)
- **Time:** about 23 min (11:33–11:56). No terrain import, no full rebuild.
- **Terrain patch v4.21:** 65,973 columns, worst check 0.44.
- **Rebuilt:** `kirigaoka_e` and all `kg_` roads (92 s), Town_Kerbs, markers, dealerships, LevelPlots, park, mini map (99 KB, limit 200 KB).
- **Parts: 159,507. The aim of 145,000 was not met** (159,032 before M3f).

  | Expressway | JunctionProps | Roads | Touge | Plots | Park | Markers | SpawnPoints | Signs |
  |---|---|---|---|---|---|---|---|---|
  | 106,473 | 32,697 | 16,361 | 2,909 | 587 | 300 | 85 | 59 | 36 |

  8 most common names:

  | RoadStrip | JunctionPad | KerbBevel | StreetKerb | CornerPatch | Pavement | GuardRail | local |
  |---|---|---|---|---|---|---|---|
  | 60,301 | 23,203 | 10,811 | 10,811 | 9,244 | 9,197 | 7,519 | 5,673 |

  - `kg_` roads hold about 21,350 of the RoadStrip and 10,100 of the JunctionPad parts.
- **No cylinder pads were made.** None of the 7 round pads near Kirigaoka is flat: the streets still slope through the junctions
  (0.34–1.9 off level). About 15 sloping square pads of 720 wedges each make most of the `kg_` pad parts, and some junctions
  have two pads on top of each other (kg_005 + kg_006 at (1515, −1876)).
- **Checks:**
  - **Grade, every 16 studs:** 2,901 samples, 0 holes. Over 20% at two places: kg_000 (1386, −1261) 22% and kg_068 (1406, −1555) 24%.
  - **Terrain through rebuilt roads:** 0 of 129,669.
  - **D32–D36:** every driveway reaches its road, 0 holes, largest height change 0.22 per half stud (D34).
  - **Lips over 0.3:** 23 of 136,004 samples still read over 0.3; one is a false reading (kg_085 (3665, −2285)). Largest real ones:

    | Road | Where | Lip |
    |---|---|---|
    | kg_017, outer edge of the hairpin | (2727, −2179) | 3.28 |
    | kg_078 / kg_087 | (2563, −1374) | 1.32 |
    | kg_068 | (1414, −1564) | 1.16 |
    | kg_068 / kg_116 | (1410, −1523) | 1.04 |
    | kg_034 | (2221, −2222) | 0.80 |
    | kg_089 | (3451, −1690) | 0.79 |
    | kg_000 / th_1 | (1376, −1332) | 0.77 |

- **East entry:** no gaps, no terrain over the paving, worst step 0.27 per half stud.
- **Drives (KestrelGT bot), made before the last small fixes (5 spike parts, corner ground) and not repeated:**

  | Route | Time | Worst jolt | Result |
  |---|---|---|---|
  | in from kirigaoka_e, run 1 | 29.6 s | 4.40 | arrived, but **on its side** |
  | in from kirigaoka_e, runs 2 and 3 | 19.0 / 19.1 s | 1.15 / 1.33 | upright |
  | uphill on kg_014 | 33.5 s | 0.79 | upright |
  | Kirigaoka Loop, once round | 144.6 s | **4.81** | upright |

  - Run 1: the client saw no road or ground near (4186, −2349) just after the start, so map streaming is the likely cause. Not proven.
  - The loop's jolt is at (3673, −2386): kg_000 comes down at 13.4% and goes flat at 211.0 with no transition. There is no step.
- **Different from NEXT.md:**
  - **BuildRoads, terrain sweep:** it now reads a cylinder pad as flat. Before, it would have cut sideways slots.
  - **BuildRoads, tilted pads:** a pad whose rim is over 3 studs off its own plane is skipped (kg_093 / kg_108 stood 3 up).
  - **By hand, only in the place** (a rerun of those roads undoes it): both corners and a gap at the east entry paved, 48 bank
    columns lowered and 19 filled there, ramps at the larger lips, 55 steep kg_093 sliver parts removed near (3425, −1320).
- **Previews:** `Assets/Previews/2026-12-22_map-M3f/`.
- **Next (map Claude):**
  - level the streets through the junctions, so flat pads apply, and keep one pad per junction;
  - ease the end of the kg_000 slope at z −2388;
  - fix the heights behind the lips above;
  - the J3/U7 kerb position is still needed from the owner.

## 2026-12-22 — Map M3e: data v4.20, Kirigaoka roads, park, temples, D32–D36 (branch `map-v2`)
- **Time:** about 43 min (10:41–11:24). No terrain import, no full rebuild. Houses are not part of this step.
- **Terrain patch v4.20:** corner first (worst 0.46), then all 376,652 columns (worst 0.44).
- **Deleted:** 73 OsmBarrier/OsmSign parts at the old stubs.
- **Drives (KestrelGT bot):** all 6 arrived upright with no sudden speed loss.

  | Route | Speed | Time | Worst jolt |
  |---|---|---|---|
  | kurogane tunnel, west to east | 100 | 34.7 s | 1.40 |
  | in from kirigaoka_w | 40 | 16.9 s | 1.29 |
  | in from kirigaoka_e | 40 | 19.2 s | 1.06 |
  | uphill on kg_014 | 40 | 33.9 s | 0.35 |
  | uphill on kg_012 | 40 | 37.1 s | 0.61 |
  | Kirigaoka Loop, once round | 55 | 145.5 s | 1.91 |

- **Checks:**
  - **Grade, every 16 studs on kg_ roads:** 3,025 samples, 0 holes. Over 20% only on kg_054 near (3357, −2213): 21–23% (data 16%).
  - **Terrain through kg_ roads:** 0 of 119,987.
  - **D32–D36:** every driveway reaches its road, no holes, largest height change 0.20 per half stud; no road crosses a pad. Steepest is D34 at 17%.
  - **Tunnel:** no terrain inside; roof cover is under 3 studs only at the portal ends.
  - **Lips over 0.10:** about 66 of 200,704 samples, worst 0.68 at (3672, −731), kg_013. The three old sb_ lips are fixed.
  - **Mini map:** 96 KB (limit 200 KB).
- **kg_003 / kirigaoka_e join:** the data drops 5.4 over about 8 studs. It is now an even ramp of about 11% from x 3694 to 3756, up to 4.2 above the data height.
- **Different from NEXT.md:**
  - **kurogane's east end is higher** than before (up to +13.4 for x 610–1267), not lower, so the old bore under it was filled.
  - **35 kg_ links are not built** (list `INSIDE` in BuildRoads): 34 lie inside other streets or have no length, plus kg_135. Built, they left ledges up to 15 high.
  - **6 roads are cut short** (table `KEEP`): kg_006, 032, 061, 069, 079 and 092 run back over themselves or along another street. The folds left spikes up to 7 high.
  - **Hand-made ramps** (parts with the attribute `LipRamp`) exist only in the place. A BuildRoads rerun of those roads removes them.
- **Park and temples:** new `BuildKirigaokaPark.luau`; grass, cobblestone, 150 trees, nearest trunk 14.6 from a road edge.
- **Parts:** 120,328 before, 159,032 after.

  | | Before | After |
  |---|---|---|
  | Expressway | 70,643 | 106,256 |
  | Roads | 13,335 | 16,099 |
  | JunctionProps | 32,751 | 32,699 |
  | Touge | 2,910 | 2,909 |
  | Plots | 519 | 589 |
  | Park | 0 | 300 |
  | Signs / Markers / SpawnPoints | 31 / 85 / 54 | 36 / 85 / 59 |

- **Previews:** `Assets/Previews/2026-12-22_map-M3e/`. In the top view, pale patches over some roads are Studio's low-detail distant terrain.
- **Next (map Claude):**
  - drop the 35 links and the fold-backs from the data;
  - fix the heights at kg_003 / kirigaoka_e and the grade of kg_054;
  - the J3/U7 kerb position is still needed from the owner.

## 2026-12-21 — Map M3d: data v4.19, Scramble Ring, kerb wedge fix (branch `map-v2`)
- **Time:** about 44 min (15:51–16:35). No terrain import, no full rebuild.
- **Terrain patch v4.19:** 18,091 columns set, worst check 0.44.
  - sb_006/sb_046: 11.78 (wanted 11.78) and 11.63 (wanted 11.66).
  - sb_scr_sw: both 15.00 (wanted 14.74 / 14.79), from 4-stud voxel rounding.
- **Deleted:** sb_031 (168 parts), the old ring_cross deck and rails over the square, the M3c pillar and bent.
- **BuildRoads (ONLY, the 16 listed):** the M3c WELD block is gone (the data joins those ends now). scr_ring is skipped and built by
  the new `BuildScrambleRing.luau` instead.
- **Scramble Ring:**
  - deck at 75.0 in 36 segments, flatness 75.000–75.080, max step 0.08 at the south arm merge;
  - balcony r 165–189 with 92 bay lines; 3 lanes with dashed lines and 24 arrows;
  - glass railing on both edges, open only at the arms;
  - 14 pillars on their spots (ground 14–15), none on a street;
  - 19 street lights, 24 up-lights.
  - **Checks:** open sky 0 of 9 rays hit; headroom min 51.8.
- **Crash walls (deviation):** invisible, **100 high** (NEXT: 40), no bounce, plus invisible lids 40 above the deck and walls along the arms.
  - **Escalation:**
    - At 40 high, a car hitting a jump at top speed bounced over.
    - Still at 40, with no bounce, a 1.5×-speed jump went over.
    - At 100 high, two of three 1.5× jumps still got out.
    - With the lids: the car stayed on the deck in every run (table below).
  - The inner wall stands on the deck (r 165–171), because nothing may be inside r 165, so the bays are 18 deep.
  - Camera: no snap at the wall.
- **Crash tests** (AurexZenith; v208 = top speed, v312 = 1.5×; max centre height):

  | Run | v208 | v312 |
  |---|---|---|
  | inner 90° | stayed, 87.6 | stayed, 112.1 |
  | inner 30° | stayed, 83.1 | stayed, 92.6 |
  | outer 90° | stayed, 77.0 | stayed, 94.6 |
  | inner after a jump | stayed, 113.1 | 3 runs: the car stayed each time. One run shed 9 loose parts; 5 reruns shed 0 |

- **Ring drives (KestrelGT bot):**
  - at 50: lanes 1–3 arrived upright, jolt ≤ 0.80;
  - at top speed: lane 3 arrived (14.7 s); lanes 1–2 roll, because the car can't hold that radius at 158 studs/s.
  - Lane 3 left the deck at the south merge before the arm walls were added; after them it arrived.
- **Parking:** 30 cars head-in on the balcony, side gap ≥ 4.3. One car reversed out and drove away; none of the parked cars moved.
- **J3/U7 kerb wedge:** **not found.**
  - The J3/U7 markers are screen-sized labels, so they don't place the owner's camera, and the areas searched near them had no wedge.
  - **Map-wide bevel scan:** 10,854 bevels, 0 overhanging their kerb. 858 bevels that overlapped at an angle were trimmed by a new mitre pass in BuildJunctions; 564 small contacts remain.
  - No before/after screenshot. The owner needs to give the position.
- **Lips:** 3 old ones are still over 0.10 and were not fixed:
  - sb_021/sb_002 −0.30 at (954, 2448);
  - sb_002/sb_004 −0.18 at (1955, 2034);
  - 0.12 at (2057, 2007).

  The other old ones are now within 0.10.
- **The 0.92 drop at x 1738:** the gap behind the pavement was filled; the ground is now 15.75–16.0 against a pavement top of 15.9–16.07.
- **Other fixes:**
  - **Scramble signal poles:** they move off a road that runs past a corner (sb_029).
  - **Terrain over roads:** 0 (2 spots cleared by hand).
  - **Spawn 52:** moved by hand to (2137.9, 17.4, 1139.5).
  - **D28:** moved by hand by (+2.3, 0, −0.5). LevelPlots gives a driveway grade of 2%.
- **Paths:** 17 of 17 pass, worst step 0.10:
  - ring N–S, S–N and U-turn;
  - sb_scr_sw;
  - the 12 ways through the sb_006/007/037/046 junction.
- **Parts (all descendants):**

  | | Before M3d | After M3d |
  |---|---|---|
  | Roads | 13,312 | 13,335 |
  | Expressway | 68,490 | 70,643 (ScrambleRing 2,202) |
  | Touge | 2,910 | 2,910 |
  | JunctionProps | 32,803 | 32,751 |

- **Previews:** `Assets/Previews/2026-12-21_map-m3d/` (ring from above, night looking up, balcony with 30 cars, crash frame).
- **Next:**
  - the owner gives the J3/U7 kerb position;
  - decide on the 3 old lips;
  - File → Save in Studio.

## 2026-12-21 — Map M3c: data v4.18, Shinbaya Scramble at life size, M3b fixes (branch `map-v2`)
- **Time:** about 54 min (14:19–15:13). No terrain import, no full rebuild.
- **Terrain patch:** 2,433 columns set. 5 spots in the square all read 14.00: the 4-stud voxels round 14.49 down, and the slab hides it.
- **Deleted:** sb_011 (52 parts); sb_033 had none. Spawn 52 moved to the v4.18 markers position (2142.3, 15.8, 1140.5). NEXT gave (2219.6, 13.2, 1152.4), which is inside the square.
- **BuildRoads (ONLY):**
  - the 9 listed roads, plus sb_006/007/046 and sb_001/004 for the lip fixes;
  - `WELD` joins the sb_006/007/037/046 ends at (2588.6, 1091);
  - the mouth "held" rule now counts only roads within 17 (sb_003 had won at sb_001/004).
- **Square:**
  - **Slab:** one slab 200 × 200, top 15.00, RoadId `Scramble`.
  - **Markings:** 135 (side bands, 2 diagonals, stop lines 7 out). No kerb inside it.
  - **Furniture:** 4 corner signal poles, each with 2 car heads and a pedestrian head. 14 street lights, all outside.
  - **Object scan:** only the slab and the markings inside.
  - **Supports:** a ring_cross pillar at (1982, 999) and a bent at (1976, 1218), legs 149 apart. There was no clear single spot on the south side, because sb_031 hugs the edge. Span about 219.
  - **Headroom:** 55.9.
- **Lips:**
  - the sb_001/004 mouth (0.51) and the sb_006/007 pads (0.22–0.33) are both fixed;
  - 6 older spots remain over 0.10, max 0.30 (sb_002/sb_021 at (954, 2448)).
- **Kerbs:** every StreetKerb (Ginmon, Shinbaya, Town_Kerbs) has a 45° KerbBevel wedge on its road side, which adds about 10k parts.
- **D19:** grade 36% → 13% (steepest 4-stud piece 14%, max step 0.16). The pad was not moved. LevelPlots was rerun for all plots and only D19 changed.
- **Terrain above roads / square:** 0. Two spots at sb_031 (1926, 1221) were cleared by hand.
- **Paths:** 18 pass:
  - straight through and both turns from every arm;
  - sb_scr_s ↔ sb_031.

  Worst step 0.09.
- **Mini map (MapService merge):**
  - this place: 302,139 → 83,749 bytes, 2 → 1 chunk, 13,159 → 3,497 pieces;
  - OldMap: 10,564 → 6,968 bytes;
  - coverage check: nothing dropped.
- **Playtest:**
  - 20 cars parked in 4 rows: gap ≥ 27.3, ≥ 16.3 from the edges.
  - Square arms: W–E, E–W, N–S and S–N at 30 and 50 all arrived upright, jolt ≤ 0.38.
  - **Chase FAIL** at 30 and 50: the bot leaves the sb_108 S-bend line by 30–45 and stops (61–94 s).
    - The car now rides over the bevelled kerb (gap 0) instead of hanging on it.
    - No solid part was found in its way. There is a 0.92 drop off the pavement's back edge to the ground at x 1738.
    - The likely cause is the bot's turn limit.
- **Parts:** Roads 13,312, Expressway 68,490, Touge 2,910, JunctionProps 32,803.
- **Previews:** `Assets/Previews/2026-12-21_map-m3c/` (7 images).
- **Next:** the owner drives the chase by hand; decide on the pavement back-edge drop; the remaining 6 old lips.

## 2026-12-21 — Map M3b: data v4.17, Shinbaya Core from OpenStreetMap (branch `map-v2`)
- **Time:** about 1 h 40 min (02:29–04:08), no full rebuild.
- **Terrain patch:** 343,031 voxel columns set, in 512-stud tiles.
  - Shinbaya: 10 random spots, −0.32 to +0.30.
  - CentralAve: 3 spots, 0.12 / −0.50 / −0.50. The box is narrow, so few cells are calm.
- **Roads (BuildRoads ONLY):**
  - 154 sb_ roads, 152 with parts:
    - sb_011 duplicates sb_008's east part and folds back on itself in the data;
    - sb_033 is 33 long and lies inside a junction.
  - Also rebuilt: central_ave, circuit_rd, ring_frontage, kirigaoka_gate, dockside, then south_tun_a/b (v4.16 stub barriers at their mouths, and a tilted pad).
  - Terrain was written only inside the two patch boxes.
  - Square junction pads that are flat within 0.03 are now one slab, not 720 wedges: 49 of 96. Expressway would otherwise have reached 98,739 parts.
- **Pillars (ring, ring_cross):** nearest face 6.0 from a Shinbaya street (0 under 4). 9 moved, 1 added. Longest span 209, so no bent.
- **Rails:** none on samples inside `meta.street_zones` except ramps and highways.
  - New BuildRoads `RAILS_OF` rebuilt only the rails of affected roads.
  - 422 removed: bamboo_lane 1, central_ave 75, docks_rd 96, dockside 6, drift_loop 19, farm_rd 25, hakuren_rd 21, kirigaoka_w 28, market_st 70, ring_frontage 43, tekko_rd 38.
  - By hand: 3 hanazono_rd pieces removed and 2 trimmed.
  - Result: 0 inside zones (one farm_lane_x end 0.02 in). Nagamichi (highway) keeps its rails.
  - Town_Kerbs adds 19,573 studs of kerb where the rails went.
- **BuildJunctions:**
  - Shinbaya_Streets: 109,198 studs of pavement, 134 stop lines (toward wider roads), 0 spots of ground over a pavement.
  - Shinbaya Scramble: zebra on the arms and diagonals, stop lines. The data makes it a T (sb_027 W–E, sb_035 from the north, no south arm), so there are 3 signal poles, not 4.
  - Headroom under ring_cross: 55.8.
  - U6's walls no longer cross sb_dock: the underpass follows a ground road onward.
  - LevelBanks: 669 spots raised, 30 lowered; 132–136 of about 4,200 still off (was 192–199).
- **LevelPlots.luau (new, all 31 plots):**
  - Most ground above a pad, before: D01 2.45, D02 1.95, D03 1.49, D04 3.35, D08 1.55, D09 0.95, D10 1.65, D11 2.25, D12 1.35, D13 1.35, D14 1.95, D15 2.05, D16 1.95, D17 1.95, D18 1.35, D19 2.90, D20 1.65, D22 1.75, D24 0.14, D25 1.72, D26 2.45, D27 2.05, D31 1.78. The rest were 0.
  - After: 0.00 on every plot.
  - Driveway seams are all within 0.15, except D19 at the road (0.38, 36% grade). D24 is 28% and D03 19%.
  - BuildMarkers' D07-only driveway was replaced by this.
- **Markers:** new spawns, the signal, labels and core_nw. BuildDealerships was run for D26–D31 only.
- **Checks:**
  - **Lips:** 19 of 110k+ samples over 0.10, max 0.51.
    - sb_001/sb_004 mouth at (2109,1973) 0.51; sb_002 −0.30.
    - sb_006/sb_007: two overlapping flat pads near (2588,1091), 0.22–0.33.
    - sb_ring loop seam 0.20 (the data starts at y 22.9 and ends at 22.3).
    - The ring and tunnels after the fixes: 1 bad of 43,875 (that seam).
  - **Ground above a road:** 0 of 694,536.
  - **Paths:** 78, covering the gates both ways, the scramble, 20 street pairs and the D26–D31 driveways. 0 off-road; worst step 0.25 (sb_120/sb_006).
  - **Mini map: 302,525 bytes in 2 chunks, over the 200 KB limit. Not changed.** Proposed fix: in MapService, merge adjacent collinear pieces of the same road.
  - **Parts:** Roads 11,092 (was 7,187), Expressway 66,867, Touge 2,910, JunctionProps 22,024. Roads is under 20,000, so no merge.
- **Playtest** (KestrelGT):

| Route | Result | Worst jolt | Notes |
|---|---|---|---|
| Central Ave → sb_ring → Kirigaoka Gate, 50 | arrived 81 s, upright 1.00 | 0.44 | drifts 23 off line at the Kirigaoka turn |
| Chase west of the scramble, 30 | stuck | 2.46 | climbed the kerb at (1731,1216) after the sb_027 jink |
| Chase west of the scramble, 50 | crashed, upright 0.75 | 8.04 | same spot |
| Scramble W→E / E→W / N→W / N→E, 30 | all arrived | ≤ 0.28 | kerb clearance ≥ 5.75 |
| Winding sb_066, 30 / 50 | arrived | 0.21 / 0.33 | at 50 it touches the kerb at (1059,860) |

- **Problems:**
  - The chase route fails at one tight jink, where a 0.4 kerb can strand the car.
  - The sb_ mouths and the sb_006/007 pads still have lips.
  - The mini map is over its limit.
- **Previews:** `Assets/Previews/2026-12-21_map-m3b/`. There is no "before" shot of a plot. The viewport was narrow, so the shots are portrait.
- **Next:** data fixes for sb_011, the sb_ring seam, the scramble's missing south arm and the steep D19 driveway; a decision on the mini map.

## 2026-12-21 — Map M3a: data v4.16, Ginmon from OpenStreetMap (branch `map-v2`)
- **Time:** about 26 minutes (01:09–01:35), no terrain import, no full rebuild.
- **Terrain patch:** 40,125 cells (IC1, Ginmon, U3), 35,117 voxel columns set; 15 random spots within 0.34. ApplyTerrainPatch now works in 512-stud tiles (the Ginmon box was too big for one terrain read).
- **Deleted:** ginmon_x2, alley_g1, alley_g2 with their parts (302). midtown_3 was rebuilt shorter.
- **Rebuilt (BuildRoads ONLY):**
  - the list in NEXT.md: the six gm_ streets, ginmon_dori, ginmon_back, midtown_3, ic1_ramp, ic3_n, ic3_s, u3_nw, u3_ne;
  - plus the roads that meet them, whose mouths, rails or widths changed: market_st, ginmon_x1, midtown_n1, midtown_2, nishi_2, alley_m2.
  - Terrain was written only inside the three patch boxes. LevelBanks was run last.
- **Overrides:** u3_nw / u3_ne leads, the ic3_n tail and the ic1_ramp profile were removed (the data now matches). Kept: **ic3_s**, still about 1 above East Hwy at its edge.
- **Markers and D07:** D07 and car spawns 27, 29 and 30 were moved and the Ginmon_Crossing signal was added; nothing else changed. D07's old building was removed and a new one built. Its plot also got a paved driveway to Ginmon Back (new in BuildMarkers): a 1.2 dip lay between the pad and the road, as it still does at most other plots.
- **BuildJunctions:**
  - **Ginmon Crossing** has zebra stripes on all four arms and both diagonals, stop lines behind the stripes, and 4 signal poles.
  - The 28-wide streets have a kerb (0.4 high) and a 6-wide pavement on each side: 11,560 studs. The pavements open at every other road and stop 6 short of the streets Akane St crosses. Ground over the pavements is cleared (0 left).
  - **32 stop lines:** each street at the wider roads it enters, and Akane St at every street it crosses.
- **Checks:**
  - lips at most 0.070 on the rebuilt roads (79,804 samples);
  - terrain above a road 0 of 267,868;
  - 43 paths, 0 off-road. The largest step is 0.26 (IC1, as in M2d); in Ginmon at most 0.06. They cover each new street both ways, the crossing straight and turning, Akane St × each street, and D07's drive.
  - the Ginmon tunnel's roof parts are unchanged and nothing is open seen from above (the rebuilt Kiri St cleared the ground under its own slab, down to the roof);
  - mini map 216,007 bytes, 2 chunks, all six streets drawn.
- **Playtest** (KestrelGT, same driver; it now looks ahead along the line instead of chasing one point):

| Route | Result | Max jolt | p99 | Narrowest gap |
|---|---|---|---|---|
| Ginmon Dori through Ginmon Crossing, 50 | arrived, upright 1.00, no drops | 0.70 | 0.17 | nothing within 11 |
| Chase route, 30 | arrived, upright 1.00 | 0.43 | 0.11 | kerb 2.75 |
| Chase route, 50 | arrived, upright 0.99 | 3.18 (Kiri St corner) | 0.71 | 0: slides wide at the 90° corners onto the kerbs, and into Market St's rail turning off Kasumi St |

  The chase route runs Suzu Lane → Akane St → Hotaru Alley → Kiri St → Kasumi St → Market St. The car is 7.3 wide, so a 28-wide street leaves about 10 each side.
- **Parts:** Roads 7,187, Expressway 41,877, Touge 2,928, JunctionProps 2,594 (+1,197: pavements, kerbs, paint), TunnelShell 2,034.
- **Seen, not fixed:**
  - ground stands up to 3.4 over the pads of 19 other dealership plots (19 to 182 sample spots each);
  - Market St (connector) keeps its guard rails through Ginmon.

## 2026-12-20 — Map M2d2: wall banks, bent rail ends (branch `map-v2`)
- **Asked by the owner:** fix the three things M2d only wrote down. Same data (v4.15), no terrain import.
- **Ground behind the tunnel and underpass walls:** new tool `LevelBanks.luau`. It sets each 4-stud ground column behind an open wall to 0.3 under the wall top. Run it last, after BuildRoads and BuildJunctions; a second run on finished ground changes nothing.
  - The four tunnels (Kurogane, Ginmon, south a and b): the ground stood about 1.5 (at most 2.3) over the wall tops along nearly the whole open stretch; now it is level with them.
  - All walls, spots more than 0.3 over or 1.5 under the top: 2,876 of 4,208 before, 134 of 4,213 now. Most are 1.5–1.8 under; some beside tunnel mouths are up to 1.9 over, two there 7.7 and 8.0 (the hill beside the portal), and the U7 bridge corners up to 3.4 under.
  - U3 / U7 with the M2c wall check: 27 of 510 spots over the 1.5 limit, worst 1.8 (M2d: 81 of 493, worst 1.9).
- **Bent rail ends:** the one at Market St / hm_1 came from a map-wide bug. Where a side road leaves at a slant, the rail tried to follow that road's edge and ran off across the grass at 45°. BuildRoads now stops the rail at the mouth. The M2d roads were rebuilt with it, and theirs are gone; 15 angled ends are left there, at ramp flares and turnaround pads.
- **Wall rails:** runs under 16 studs are no longer built; two stubs at U3 (4 parts) removed by hand.
- **Checks:** lips at most 0.070; 26 paths, 0 off-road, largest step 0.26 (all as in M2d); terrain above a road 0 of 189,480 on the rebuilt roads, and 14 of 1,072,246 on the whole map (0.1 high, none in a tunnel); 0 wall intrusions; ramp rails 85.6%; 7,683 rails.
- **Parts:** Roads 6,982, Expressway 41,864, Touge 2,928, JunctionProps 1,397, TunnelShell 2,034.
- **Not done:** about 150 more bent rail ends on roads that weren't rebuilt. They need a full rail rebuild (`SURFACE_ONLY`), which replaces many parts: the owner decides. With the fix, rail coverage on arterials may then drop just under the 85% gate (85.1% in M2c).
- **Not checked:** no new playtest (the road surfaces didn't change); the 16-stud rule compiles but hasn't been run.

## 2026-12-20 — Map M2d: data v4.15 cleanup: U3 ramps, ramp profiles, ramp signs and rails, two lips (branch `map-v2`)
- **No terrain import, no full rebuild.** New tool `ApplyTerrainPatch.luau`; BuildRoads and BuildJunctions have an `ONLY` list (empty in the repo = the whole map). A partial run writes terrain only inside `GROUND_BOXES` (IC1, U3, U7).
- **Terrain patch:** 13,813 cells, 11,959 voxel columns set; 15 random raycasts within 0.06. Studio draws terrain 2 studs above its filled height; the tool allows for that.
- **Overrides removed:** ic2_n / ic2_s, minato_link, the start of ic3_n / ic3_s, and the softening of market_st and beach_rd.
- **Overrides kept** (v4.15 still misses these joins by more than 0.3; for the map Claude):
  - ic1_ramp: 1.4 under the spur at the spur's edge. Same curve as in M2c.
  - ic3_n / ic3_s, last part: they reach East Hwy's height at its centreline, but are 3.5 / 1.4 above it at its edge.
  - **u3_nw / u3_ne start (new, x/z):** the data starts them at (−958, 3689), but Market St bends there and its centreline is 40 studs west. The start lay outside the road. They now leave Market St's centreline at z 3685 and z 3605 and join their own line by z 3813 and 3798.
- **Checks** (rebuilt roads only):

| | M2c | M2d |
|---|---|---|
| Lips over 0.10 | 0.153 torii_lane, 0.121 kita_2 | none; largest 0.070 (73,733 samples, both spots included) |
| Rails on ramps | 80.5% | **85.6%** (3,900 of 4,556 studs); none in a lane |
| Terrain above a road | 0 | 0 of 189,480 |
| Clear height U3 / U7 | 16.4 / 16.8 | 16.4 / 16.9 |
| Mini map | 210,395 bytes | 211,714 bytes, 2 chunks |

- **Paths** (both ways, 0 off-road; largest step, M2c in brackets): IC1 0.26 (0.26), IC2 0.20 (0.14), IC3 0.19 (0.20), U3 0.16 (0.17), U7 0.20 (0.20). The IC3 south → link test line still cuts the corner at the deck wall (4409, 42), as in M2c.
- **Playtest,** 50 studs/s, all 10 arrived upright (≥ 0.99), no speed drops:

| Route | Max jolt | p99 | M2c max / p99 |
|---|---|---|---|
| U3 north-west | 0.31 | 0.17 | 0.31 / 0.19 |
| U3 north-east | 0.37 | 0.16 | 0.48 / 0.19 |
| U3 south-west | 0.37 | 0.20 | 0.55 / 0.21 |
| U3 south-east | **0.35** | 0.19 | **1.08** / 0.55 |
| IC2 north | 0.63 | 0.22 | 0.33 / 0.20 |
| IC3 north | 0.77 | 0.32 | 0.65 / 0.35 |
| IC3 south | 0.47 | 0.28 | 0.54 / 0.27 |
| IC1 east | 0.48 | 0.29 | 0.58 / 0.27 |
| Market St over U3 | 0.49 | 0.28 | 0.24 / 0.20 |
| Beach Rd under U7 | 0.30 | 0.16 | 0.33 / 0.18 |

- **Signs:** 18 boards, one at each end of each ramp. The arrows of the U3 north pair are swapped against NEXT.md (a driver going south has Tekko on the right), and "Ginmon / Yuhi Beach" is split: Ginmon on the north ramps, Yuhi Beach on the south ones.
- **Signals:** U3 north 4 poles, U3 south 3 (its fourth side is the beach turnaround, 40 studs away).
- **Parts:** Roads 6,983, Expressway 41,915, Touge 2,928, JunctionProps 1,397, TunnelShell 2,016 = 55,239 (M2c 54,400).
- **More than the list, and why:**
  - torii_lane and kita_2 were rebuilt for the two lips (strips of at most 4 studs within 40 of the spots), and hm_1, sakura_coast_2 and sakura_coast_br1 because they cross the reset ground. Their data is unchanged. The side walls of the ring and the spur were rebuilt too.
  - **The ground in the whole U3 and U7 boxes was reset from the v4.15 heightmap** and built up again. BuildRoads filled the banks behind the cut walls 2 studs too high and its last sweep dug beside sloped wall tops, so every rerun moved them. Both bugs date from M2b3/M2c and are fixed; the banks are now at most 1.9 under the wall top.
- **Written down, not fixed:** the two bugs above also shaped the banks of the other tunnels' open cuts; they were left as built.
  Also: a Market St guard rail end sticks out at the hm_1 corner, about (−953, 3600).
- **Not checked:** driving by hand, the ramps the other way by car, phone frame rate, and a full (non-`ONLY`) run of the changed tools.
- **Next:** the owner saves the place and drives U3.

## 2026-12-20 — Map M2c: interchanges IC1–IC3, coast underpasses U3 and U7, signals (branch `map-v2`)
- **Data v4.14, terrain re-imported by the owner.** Δ: RB3 −0.08, RB5 −0.10, K1 −0.19, SUMMIT +0.01, X1 −0.32. All six tools built once in order, BuildRoads and BuildJunctions with `SURFACE_ONLY = false`. Both are committed as `true`.
- **New in the tools:**
  - BuildRoads: ramps as their own class (they yield to every road they join), forks, gores with a 2-wide nose, retaining walls with rails on top in the U3 and U7 cuts, abutments. The Kurogane dip fix from M2b3 is now in the tool and held on this import.
  - BuildJunctions: signals from `markers.signals` (pole, head, stop line 6 before the junction), name and "16 studs" boards on both underpasses.
- **Per junction:**

| | Parts | Clear height | Largest step on its paths |
|---|---|---|---|
| IC1 | 379 | – | 0.26 |
| IC2 | 1,076 | ring over Central Ave 53 | 0.14 |
| IC3 | 496 | – | 0.20 |
| U3 | 1,513 | 17.0 north lanes, 16.4 south lanes | 0.17 |
| U7 | 34 (without the cut walls) | 16.9 / 16.8 | 0.20 |

  26 path runs (13 both ways): 0 off-road, 0 props, except the test line IC3 south → link, which cuts the corner at the ramp's deck wall (4409, 42). The car drove that route without touching it.
- **Heights changed in the tool, because v4.14's profile has breaks** (for the map Claude; only Y, `roads.json` untouched):
  - ic2_n / ic2_s climb about 6.5% instead of 6, so they are level before they overlap the ring deck.
  - ic3_n / ic3_s: the data breaks by 14.5% in one step at the split; now a smooth curve from the link's −8.5%.
  - ic1_ramp: 3.6 below the spur where it leaves it; now follows the spur.
  - market_st z 3780–3900 and beach_rd z 3930–4010: one-step breaks of about 8% softened.
- **Gates that FAIL:**
  - **Surface lips:** 692,815 samples, two over 0.10: 0.153 at torii_lane/shrine_rd_2 (−2364, −3067), as in M2b3, and **0.121 at kita_2 (−1020, −590), new**. Not fixed.
  - **Smooth ride:** D2 **3.16** (limit 3, as M2b3). A5 2.41, I3 2.63, J3 2.61 pass. Elsewhere 239 of 49,592 samples over 4%; the ten worst are the same as in M2b3 and no ramp is among them.
  - **Rails on ramps:** 80.5% (3,699 of 4,593 studs, 150 parts), under the 85% target.
- **Other gates, PASS:**
  - Rails overall 89.7% (7,681 parts, 273,075 of 304,477 studs): hill climb 99.4, exit 98.0, skyline 97.4, pass 95.0, circuit 93.3, highway 89.5, local 89.5, connector 86.6, arterial 85.1. Plus 66 rails on the cut walls. 0 in a lane, at a spawn or across a plot.
  - Old junctions: 97 pairs, 0 off-road, 0 props. Open ends: the 4 pier ends. Curve joints 0.02. Terrain above a road 0 of 169,139.
  - Walls: top jump 0.04, offset 0.17, gaps behind 0. Headroom U1 23.7, U6 7.0 (has its barrier sign).
  - Pillars: 134, the nearest 6.3 from a ground road.
  - Mini map 210,395 bytes in 2 chunks; all 9 ramps have slabs it draws.
- **Playtest** (same car and script, 50 studs/s; largest vertical jolt / 99th percentile). All 31 arrived, upright ≥ 0.98:

| New route | Jolt | M2b3 route | M2b3 | Now |
|---|---|---|---|---|
| IC1 onto Kagero Pass / back | 0.58 / 0.27, 0.69 / 0.33 | RB4 east | 0.50 / 0.37 | 0.65 / 0.40 |
| IC2 north / back | 0.33 / 0.20, 0.32 / 0.17 | RB4 west | 0.89 / 0.30 | 0.73 / 0.33 |
| IC2 south | 0.37 / 0.20 | RB5 | 0.59 / 0.34 | 0.63 / 0.37 |
| IC3 north | 0.65 / 0.35 | RB1 | 0.59 / 0.36 | 0.50 / 0.30 |
| IC3 south / back | 0.54 / 0.27, 0.69 / 0.30 | Hakuren Rd through HC | 0.77 / 0.55 | 1.19 / 0.43 |
| U3 ramp nw | 0.31 / 0.19 | Hill climb start | 0.85 / 0.51 | 0.94 / 0.40 |
| U3 ramp ne | 0.48 / 0.19 | J1 | 0.42 / 0.32 | 0.41 / 0.23 |
| U3 ramp sw | 0.55 / 0.21 | U1 | 0.38 / 0.16 | 0.22 / 0.15 |
| U3 ramp se * | 1.08 / 0.55 | U6 | 0.22 / 0.17 | 0.48 / 0.26 |
| Highway through U3 | 0.28 / 0.19 | Market St into RB4 | 0.63 / 0.42 | 0.55 / 0.42 |
| Market St over U3 | 0.24 / 0.20 | K4 onto Kagero Pass | 0.79 / 0.41 | 0.72 / 0.36 |
| Highway over U7 | 0.29 / 0.15 | Lake Loop | 0.29 / 0.16 | 0.17 / 0.13 |
| Beach Rd under U7 | 0.33 / 0.18 | Hanazono West Lane | 0.35 / 0.20 | 0.24 / 0.15 |
| Sakura Coast, west → east (175 s) | 0.36 / 0.17 | Route 6 tunnel A | 1.53 / 0.41 | 1.25 / 0.32 |

  * At a steady 50 the car ran wide in the right-angle turn off Market St and brushed the outer rail (50 → 40). Nothing stands in the lane.
- **Not done as written:** IC2's gore is paved only for the last 33 studs, because higher up the ramp is still below the ring. In the cuts the wall is the barrier instead of a separate edge rail. The new ramps have no direction signs.
- **Parts:** Roads 6,976, Expressway 41,203 (was 38,155), Touge 2,928, JunctionProps 1,368, TunnelShell 1,925: 54,400 against about 51,000 in M2b3.
- **`src/`:** nothing uses `sakura_coast` or the old junction ids. `outer_loop` in `markers.json` still lists only `sakura_coast`, which is now three pieces (`sakura_coast`, `sakura_coast_br1`, `sakura_coast_2`): whoever builds races must chain them.
- **Not checked:** driving by hand, the back runs of the U3 ramps and IC3 north with a car, frame rate on a phone. Beside roads there are 796 low earth bumps, none on a road.
- **Previews:** `Assets/Previews/2026-12-20_map-m2c/`. From above, Studio's low-detail terrain still covers bits of road in the IC3 and U7 shots; in the place the road is clear.
- **Next:** owner saves the place (File > Save) and drives the new junctions.

## 2026-12-20 — Map M2b3: eased grades, rails on rural roads and roundabouts, smooth underpass walls (branch `map-v2`)
- **Data v4.13, terrain re-imported by the owner.** Δ: RB3 −0.08, RB5 −0.10, K1 −0.19, SUMMIT +0.01, X1 −0.32. All six tools built in order, then BuildRoads and BuildJunctions again with `SURFACE_ONLY = true` (a hole at farm_rd; the inner edge of Central Circuit had no rail, because a closed loop counted as too short to build). Both are committed as `true`, the safe rerun; BuildRoads needs `false` once after each terrain import.
- **The owner's shots:**
  - 1 = K4's hairpin at (−2420, −3350).
  - 2 = hm_1 at about (1286, 3575), worked out from the mini map.
  - 3 = **Route 6 tunnel A (south_tun_a) where it leaves Sakura Coast, (1267, 3998)**, not U1 or U6.
  - 4 = Hanazono West Lane (hz_w1) leaving Nagamichi at (−4397, −2369), not Lake Loop.
- **Rails:** 7,511 parts (was 4,475), 270,028 studs: local 84,010, connector 50,045, highway 38,163, arterial 33,300, skyline 18,338, exit 13,910, pass 12,880, hill climb 8,170, junction rims 6,169, circuit 5,042.
  - Coverage **90.6%**: hill climb 99.4, exit 98.0, skyline 97.4, pass 95.5, circuit 93.3, highway 92.6, local 89.5, connector 88.1, arterial 85.1.
  - J1 hairpin: both edges railed without a gap (K4 98.6%). Lake Loop 88.7% and 92.0%. RB4's rim 376 of 629, everything except its three mouths.
  - 0 in a drive corridor, at a car spawn or across a plot front. 236 stretches over 40 are open, all for a mouth, plot or turnaround: `City/Map/Docs/m2b3-unrailed.md`.
- **Rim rails, % of the circumference** (openings): RB1 52 (107/85/107), RB2 46 (84/85/85/85), RB3 62 (84 × 4), RB4 60 (85/84/85), RB5 76 (85/85), RB6 63 (64/85/84), RB7 46 (84 × 4), HC 54 (83/83/54), X1 46 (92/84/84/83). **70% FAILS except at RB5.** Openings of arm width + 16 plus the flare use the rest, so it can't be reached; outside the openings the rim is complete.
- **Tunnel walls:** one line per side, wedge tops, tapered ends, ground filled behind. Largest top jump 0.04, largest offset from width/2 + 3 0.17, gaps behind 0.
  - Fixed on the fresh terrain: ground left standing at the foot of the walls (2,453 spots to 1). In the tool.
  - A dip behind the Kurogane wall at (−1899, −1155) was filled by hand. **Not in the tool:** it can come back at the next import.
- **Grass through the road** (seen on hz_w1): grass voxels right under road slabs changed to plain ground, 8,609 voxels in 413 places. In the tool.
- **Smooth ride:** D2 **3.16% (limit 3, FAIL by 0.16**: the inside of K4's bend at (−1435, −3180)), A5 2.41, I3 2.63, J3 2.61. **Elsewhere FAIL: 241 of 48,154 samples over 4%.** The ten worst: ridge_link 15.2 (200, −3926), torii_lane 14.4 (−2163, −2767) and 14.3 (−2387, −3062), skyline_mid 12.5 (2621, −3568), skyline_w 12.0 (−3140, −3926), skyline_summit 11.8 (3374, −3883), lake_loop_2 11.7 (−1846, −2281), ridge_circuit 11.7 (229, −3895), skyline_summit 11.1 (2681, −3591), th_2 10.7 (307, −1371).
- **Other gates:**
  - **Surface lips: FAIL at one spot.** 674,864 samples, 0.153 at torii_lane/shrine_rd_2 (−2364, −3067), on the data's own crest there (16% up, then 9% down). Next 0.100 (ginmon_back, as before). The old pinholes at alley_k1 and tekko_cross are gone.
  - **PASS:** junction paths (97 pairs, 0 off-road, 0 props), open ends (4 pier ends), curve joints 0.02, terrain above a road 0 of 166,640, headroom U1 23.7, pillars within 4 of a ground road 0, mini map 202,911 bytes in 2 chunks.
- **Playtest** (same car and script, 50 studs/s; largest vertical jolt / 99th percentile). "Before" is the M2b2 build measured again in this session, because the numbers depend on the frame rate:

| Route | Before | After |
|---|---|---|
| Kagero Pass through RB4, east | 0.70 / 0.43 | 0.50 / 0.37 |
| Kagero Pass through RB4, west | 0.53 / 0.40 | 0.89 / 0.30 |
| Kagero Pass through RB5 | 1.41 / 0.61 | 0.59 / 0.34 |
| Nagamichi through RB1 | 0.56 / 0.39 | 0.59 / 0.36 |
| Hakuren Rd through HC | 0.65 / 0.51 | 0.77 / 0.55 |
| HC, first 400 of the hill climb | 2.58 / 0.77 | 0.85 / 0.51 * |
| J1 | 0.97 / 0.48 | 0.42 / 0.32 (first run 1.56 / 0.71) |
| U1 | 0.20 / 0.20 | 0.38 / 0.16 |
| U6 | 0.17 / 0.14 | 0.22 / 0.17 |
| Market St north into RB4 | 2.97 / 0.78 | 0.63 / 0.42 |
| K4 onto Kagero Pass | 3.49 / 0.48 | 0.79 / 0.41 * |
| Lake Loop | 0.26 / 0.16 | 0.29 / 0.16 |
| Hanazono West Lane | 0.24 / 0.16 | 0.35 / 0.20 |
| Route 6 tunnel A (shot 3) | 3.97 / 1.00 | 1.53 / 0.41 |

  The inner Central Circuit rail was added after this playtest; no route uses that road. All arrived, upright ≥ 0.98. * The old test path cut across the corner off the road and now hit the new corner rails (3.98 and 4.67), so these two were driven again along the lane; their "before" is the old path. Against yesterday's M2b2 table: hill climb 2.81 → 0.85, Hakuren Rd 1.90 → 0.77.
- **Not done as written:** deck walls stay at the deck's edge. U1 and U6's free-standing walls (33 and 60 high, under the ring) have no ground filled to their tops. Wall tops rise at most 0.12 per stud, gentler than the 0.25 asked. The rail stops round a mouth are a little wider on Nagamichi (its flare).
- **Parts:** Roads 6,958, Expressway 38,155 (was 27,078), Touge 2,927, JunctionProps 1,272, TunnelShell 1,728.
- **For the map Claude:** the grade breaks over 4% are in v4.13 itself, mostly two samples from a road's end.
- **Not checked:** driving by hand, and frame rate on a phone (11,000 more parts than M2b2). From about 100 studs away, Studio's low-detail terrain still shows through the tunnel walls; close up they are clean.
- **Previews:** `Assets/Previews/2026-12-20_map-m2b3/`.
- **Next:** owner saves the place (File > Save), then M2c (U3, U7, IC1–IC3).

## 2026-12-19 — Map M2b2: smooth road surfaces, rails on all roads, 200-stud underpasses (branch `map-v2`)
- **Data still v4.12, no terrain import.** BuildRoads (`SURFACE_ONLY = true`) then BuildJunctions; the other four tools were not rerun. Terrain identical before and after at 34,225 grid points and at RB3, RB5, K1, SUMMIT, X1.
- **Smooth joints: NEXT.md option d, a continuous surface made of wedges.**
  - Where two slabs are in line and at the same grade, they still overlap by 4. Where they only differ in grade, both end at the joint.
  - Where they can't meet flush (a bend on a slope, a banked mouth, a side road joining), that stretch becomes a strip of wedges (`RoadStrip`, in `City.Expressway`) sharing its neighbours' end edges. Its slab stays just below, so the mini map still draws it.
  - Junction pads, turnaround pads and corner patches are built from the same wedges.
  - **Not done as written:** the 0.25% grade rule for merging runs. The data's heights are rounded to 0.1, so it would break up straight roads for nothing.
- **Parts:** Roads 6,793 → 6,845, Expressway 1,982 → 27,078, Touge 1,234 → 2,836, JunctionProps 676 → 928. About 23,000 of the new parts are wedges.
- **Rails:** 4,475 parts, 174,725 studs (connector 48,433, highway 37,138, arterial 31,382, skyline 18,002, exit 13,788, pass 12,759, hill climb 8,152, circuit 4,818, junction 252). None on `local` or alleys. None inside tunnels' open cuts either: their retaining walls stand at the road edge.
- **Underpasses U1 and U6:** 200 long, walls, roof, portal bands with the name and "16 studs", 5 lamps each, 40 apart. Roof 32.7 (U1) and 59.6 (U6) above the road.
- **Gates:**
  - **Surface lips: PASS.** 674,772 samples, largest step 0.10 (limit 0.10). Before: 1,536 over the limit, worst 2.56. Largest left: ginmon_back/midtown_3 at (−800, 2336), 0.1000, two parallel streets 0.1 apart in the data. A "lip" is a height change that neither surface's own slope explains: a 14% road rises 0.14 per stud by itself.
  - **Two pinholes** under 1 stud at road edges: alley_k1 (−1546, −323), tekko_cross (−3703, 2665).
  - **Junction paths (97 pairs): PASS.** No hole, no terrain, no prop in a lane; largest change over 2 studs 0.39, on the hill climb's own slope.
  - **Open ends: PASS** (4 pier ends with kerbs). **Curve joints:** widest gap 0.02. **Terrain above a road:** 0 of 166,643.
  - **Rails: PASS.** 0 inside a drive corridor, 0 at a car spawn, 0 across a plot's front. 6 rails at sharp inside corners stand on the new corner fill, outside the road's width.
  - **Headroom: PASS.** Lowest thing over a lane: U1's lamps, 23.7. In U6 the road-closed sign (already there) stands 7 above the road at its barrier. Terrain inside: 0.
  - **Mini map: PASS.** 200,210 bytes in 2 chunks.
- **Playtest** (same script, car and routes before and after, 50 studs/s; largest vertical jolt, then 99th percentile, studs/s per frame):

| Route | Largest before | after | 99% before | after |
|---|---|---|---|---|
| Kagero Pass through RB4 | 1.93 | 1.24 | 0.81 | 0.56 |
| Kagero Pass through RB5 | 1.98 | 1.76 | 1.37 | 0.76 |
| Nagamichi through RB1 | 1.50 | 0.53 | 0.52 | 0.38 |
| Hakuren Rd through HC | 2.36 | 1.90 | 1.90 | 0.76 |
| HC, first 400 of the hill climb | 2.63 | **2.81** | 0.73 | **1.01** |
| J1 | 0.86 | 0.34 | 0.68 | 0.31 |
| U1 | 0.50 | 0.33 | 0.31 | 0.27 |
| U6 | not recorded | 0.28 | not recorded | 0.23 |

  All arrived, upright ≥ 0.99. The hill climb got slightly worse: its largest jolt is at (4005, −2773), where the level platform turns straight into the climb. That is a kink in the data's heights, not a lip.
- **For the map Claude:** the sudden grade changes left (foot of the hill climb, RB5 west at (2937, −2731), RB4 west at (−1155, −3089)) need the heights eased over 30–60 studs in the data.
- **Not checked:** driving by hand, and frame rate on a phone with 25,000 more parts.
- **Previews:** `Assets/Previews/2026-12-19_map-m2b2/`.
- **Next:** owner saves the place (File > Save), then M2c (U3, U7, IC1–IC3).

## 2026-12-19 — Map M2b: data v4.12, level mountain junctions, ring underpasses (branch `map-v2`)
- **Data v4.12 loaded, terrain re-imported by the owner.** Δ: RB3 −0.08, RB5 −0.60, K1 −0.19, SUMMIT +0.01, X1 −0.32, RB1 −0.73, RB4 −0.61, HC −0.53. All six tools built in order; BuildRoads once.
- **BuildJunctions:**
  - **All 9 junctions are level.** No arm is more than 0.73 from its junction's height, so none needed the plane fit. The special cases from M2a (long kagero_pass approach, hill climb running into the box) are gone.
  - **Guard rails: only RB5 needs them** (14 pieces, south side). The terrain 6 studs outside is never more than 4 below, because the builder itself fills the first 12 studs level; so the drop is checked at 6 and at 30 studs.
  - **Banks:** cuts blend over 60 studs at up to 39°. Steepest: RB4 39.5°, HC 39.7°, RB5 46.6° at 10 of 3,096 points on the outer rim, where the natural cliff starts; the rest of RB5 is under 41°.
  - Approach ends and ring tops raised slightly so no slab sits level with another.
- **Underpasses:** only **U1** (ring over kirigaoka_gate) and **U6** (ring over dockside) are real crossings, so only those got walls and "16 studs" boards. **U2, U4 and U5 have none:** minato_link passes 108 studs north of where docks_rd starts; at U4 and U5 the ring runs beside ring_frontage. dockside ends at its barrier under the deck.
- **BuildRoads (pillars only):** a pillar's face stays at least 4 studs from every ground road below its deck. **No pillar moved:** all 116 stand exactly where they did, because M1g's rule had already shifted the six that were in a road; the new rule only guarantees the distance. One gap is over 220: 241 on ring_cross at (1991, −250), where it runs above kirigaoka_gate.
- **Gates:**
  - **Drive paths (97 pairs):** surface PASS, 0 off-road. Step PASS, max 0.57 (HC, on the hill climb). Props PASS, 0. Every ring and box level PASS (height spread ≤ 0.04).
  - **Grade against each road's own limit: FAIL** at RB1, RB4, RB5 and HC (over any 20 studs): nagamichi 6.9% (limit 6), kagero_pass 9.2% (8), market_st 9.6% (8), hakuren_rd 11.9% east of HC and 10.7% at RB5 (8), hill climb 15.2% on the inside of its first bend (14). RB2, RB3, RB6, RB7, X1 pass.
  - **Surface overlap: FAIL by one spot.** 1 of about 68,000 samples on junction surfaces (RB6, under 1 stud wide). 46 more are BuildRoads' own slabs.
  - **Open ends: PASS** (4 pier ends with kerbs). **Junction step ≤ 1.2: PASS**, max 1.08 at shrine_rd_2/skyline_shrine; the 1.59 at HC is gone.
  - **Curve joints:** widest gap 0.1, terrain on wedges 0. **Tunnels covered/open:** same as M1i.
  - **Headroom:** U1 31.2 to the board, 37.2 to the deck; U6 61.6 to the deck. **Pillars:** 0 within 4 studs of a ground road.
  - **Mini map: PASS.** 199,554 bytes in 2 chunks.
- **Playtest:** a script steered a real Kestrel GT at 50 studs/s through RB4 both ways, RB5 both ways, RB1 north→south, HC both ways and up the hill climb, RB6 in from r1_access, and U1, U4, U5, U6. All 13 arrived, no sudden slowdown, upright ≥ 0.99.
- **For the map Claude:** HC's level platform covers only about 64 studs of hakuren_rd east of the centre, not 120 (196.5 at 72, 194.9 at 88), which is why that arm is steep.
- **Not checked:** driving by hand, phone view.
- **Previews:** `Assets/Previews/2026-12-19_map-m2b/`.
- **Next:** owner saves the place (File > Save), then M2c (U3, U7, IC1–IC3).

## 2026-12-19 — Map M2a: at-grade junctions RB1–RB7, HC, X1 (branch `map-v2`)
- **New tool `BuildJunctions.luau`**, run after the five M1 tools. Data still v4.10; no terrain import. Everything it makes is tagged `MapV2Junction`; rings, boxes and approaches are in `City.Roads`, the rest in `City.JunctionProps`.
- **Changed from NEXT.md, on purpose:**
  - **Rings and boxes are planes fitted through their arms, not level at the marker Y.** The assumption "all RB arms meet within ±2 of the marker Y" doesn't hold: at the ring edge the arms are −8.8/+7.2/+4.4 off at RB4, −6.4/−5.1 at RB5, +3.6/−2.0 at RB1, and +5.9/−3.6 at HC. A level ring would need ramps of about 26%. Tilt: RB4 8.1%, HC 7.8%, RB1 3.0%, the rest under 1%. Centres are within 1.3 of the marker, except **RB5: 5.6 lower**. `LEVEL = true` in the tool builds them flat (not tested).
  - **BuildRoads and the other four tools were not rerun.** The place already held their exact v4.10 output, and BuildRoads erodes tunnel cover when it runs on built terrain (its own header).
  - Every arm's last 40 studs were rebuilt as an approach (kagero_pass at RB5: 100, laid over a dip in the road).
  - Signs: 120 from the centre, or 20 outside the edge where the ring is bigger (RB3, RB5). No Kirigaoka Heights at RB5: no road goes there.
  - Circulation checked clockwise seen from above, which is what keeping left gives (NEXT.md says anticlockwise).
- **Gates:**
  - **Drive paths: FAIL on grade only.** 97 arm pairs, no terrain and no hole on any path, worst step 0.34 at the roundabouts and X1 (0.73 at HC, on the old hill climb). Grade: RB1 4.6%, RB2 1.5%, RB3 1.4%, RB6 1.2%, RB7 1.5%, X1 1.3%; **RB4 10.5%, RB5 8.8%, HC 20.5%**. Those roads are already that steep in the data (Kagero Pass 8.2%, Hakuren Rd 7.8–8.5%, hill climb 17%).
  - **No surface overlap: FAIL, small.** About 37 of 70,000 samples on the new surfaces are within 0.01 of another one, all at short joints. (About 100 more are M1's own slabs, mostly r1_access and farm_rd.)
  - **Props clear: PASS** (0).
  - **Mini map: PASS.** 7 rings and 2 boxes; 197,739 bytes in 2 chunks.
  - **M1 gates:** open ends 0 new (road data unchanged). Junction step **FAIL**: max 1.59, at the side edge of the hill climb's mouth at HC, not in a lane; next is the old 1.08 at shrine_rd_2/skyline_shrine.
- **Playtest:** RB3 west→north and south→east, RB5 both ways, X1 north→west and east→south: all arrived, no sudden slowdown, car upright. A script steered a real Kestrel GT at 45–55 studs/s.
- **To look at (not changed):** RB5's race-start pad floats about 5 above the lowered island and cuts through the torii (BuildMarkers puts it at the marker Y). A car spawn at (4014, −2661) is in the mouth of HC. r1_access joins right at RB6's rim, so it crosses the east arm's entry. Steep earth banks behind RB4 and RB5 (cuts up to 25.6 and 30.1). No guard rails round the rings.
- **Previews:** `Assets/Previews/2026-12-19_map-m2a/`.
- **Next:** owner saves the place (File > Save), then M2b (underpasses).

## 2026-12-18 — Map M1i: data v4.10, mountain spring and stream above Ryusei Falls (branch `map-v2`)
- **Data v4.10:** 124 road pieces, 24 dead ends, 25 plots, 48 car spawns, 35 spawns (counts match). `MapV2Data` and the PNG backups replaced. Terrain re-imported by the owner: RB3 −0.08, RB5 −0.32, K1 −0.19, SUMMIT +0.01, X1 −0.32.
- **Stream check: MISS on height.** The surface is Water at the spring and all 31 points, but 4.2–14.1 below "bed + 4" (the import puts the water surface at or below the bed height, with water more than 50 deep under it). Terrain not touched; BuildWaterfall reads the real surface.
- **BuildWaterfall additions** (all in `City.Markers.Waterfall`):
  - a. Spring: bubbles and a quiet stream sound (free Pro Sound Effects asset 9119647236, RollOffMaxDistance 120).
  - b. 20 cascades (bed drop > 6 between two points; 10–15 were expected), 14 wide, with mist.
  - c. 10 see-through flow strips between them.
  - The scroll script now runs on each client: 32 textures scrolled on the server would replicate every step.
- **BuildRoads: `CornerPatch`.** A road joining at a shallow angle was cut where its centreline meets the other road, leaving part of its width unpaved. Its strip now carries on in the plane of the other road, 0.05 lower, wherever an edge has no slab. 74 patches at 18 roads, including the four corners (torii_lane, alley_k1, nishi_3, east_hwy_s): no bare ground left in any lane.
- **Build:** one run each, in order. BuildWaterfall was run a second time to make the flow strips more see-through (it only replaces its own parts).
- **Gates:**
  - **Open ends: PASS** (only the 4 pier ends with kerbs). Barrier rows 12, none on another road.
  - **Junction step: FAIL, about the same.** 48 of 220,692 pairs over 0.5 (0.02%) at 16 places, max 1.08 (shrine_rd_2/skyline_shrine); docks_rd/quay_rd 0.90 (was 0.76).
  - **Curve joints:** widest open gap 0.1 on 2,662 joints; terrain on wedges 0.
  - **Terrain over road surfaces:** 43 of 1,182,695 samples, 32 at tunnel edges; tallest 7.3 right at the kurogane wall (−1080, −1234).
  - **Pillars in lanes / terrain on decks / rails on roads:** 0 / 0 / 0.
  - **Feet:** worst measured +0.15; kumo_bridge/k4 can't be measured.
  - **Poke / float / edge dents:** 0.01% / 0.27% / 0.05%.
  - **Dealerships / lot:** 25, 0 overlaps; the lot touches only market_access and its turnaround pad.
  - **Tunnels covered/open:** ginmon_ug 2357/783, kurogane 2518/744, south_tun_a and b 725/708.
  - **Mini map:** 194,720 bytes in 2 chunks; the big map draws. Boot: no new errors. At the spring in a playtest: 32 of 32 textures scroll, the sound plays.
- **Ride check:** torii_lane/shrine_rd_2 1.9, spur/kagero_pass 1.7 (both unchanged); hz_w1 and hanamori_rd fold-backs gone.
- **Previews:** `Assets/Previews/2026-12-18_map-m1i/`.
- **Next:** owner saves the place (File > Save).

## 2026-12-18 — Map M1h: data v4.9, last open ends and joins (branch `map-v2`)
- **Data v4.9:** 124 road pieces, 25 plots, 48 car spawns, 35 spawns, 21 dead ends (counts match NEXT.md). `MapV2Data` and the PNG backups replaced. Terrain re-imported by the owner: RB3 −0.08, RB5 −0.32, K1 −0.19, SUMMIT +0.01, X1 −0.32.
- **BuildRoads fixes:**
  - Terrain sweep after all other terrain work: measures the terrain over every road surface and curve wedge, plus lumps over 0.5 up to 2 studs beside the road, and clears it (at most 5 passes). One clear left partly filled voxels at slab edges.
  - A junction pad at a right-angle turn is square, not round: the disc missed the outer corner (hanazono_rd/kurogane, the "lump" at −2001, −1216 was unpaved ground).
- **Build:** the final tool ran once from start to finish on fresh terrain (after dry runs on the old terrain), then BuildMarkers, BuildDealerships, BuildMarketplace, BuildWaterfall. No hand fixes.
- **Gates:**
  - **Open ends: PASS.** Only the 4 pier ends, which have kerbs (was 12).
  - **Junction step: FAIL, about the same.** 43 of 221,741 pairs over 0.5 (0.02%) at 16 places, max 1.08 (shrine_rd_2/skyline_shrine).
  - **Curve joints:** widest open gap 0.1 on 2,614 joints. **Terrain on curve wedges** 0 (was 7).
  - **Terrain over road surfaces:** 44 of 1,175,504 samples, 32 of them at tunnel edges.
  - **Pillars in lanes / terrain on decks / rails on roads:** 0 / 0 / 0.
  - **Feet:** worst measured +0.15; kumo_bridge/k4 can't be measured (k4 yields there).
  - **Poke / float / edge dents:** 0.01% / 0.27% / 0.05%.
  - **Dealerships / lot:** 25, 0 overlaps; the lot touches only market_access and its turnaround pad.
  - **Tunnels covered/open:** ginmon_ug 2357/783, kurogane 2518/744, south_tun_a and b 725/708.
  - **Mini map:** 193,983 bytes in 2 chunks; the big map draws. Boot: no new errors.
- **Ride check:** torii_lane/shrine_rd_2 1.9 (−2367, −3069; was 5.5), spur/kagero_pass 1.7 (816, −2890; unchanged). The hanamori_rd and kurogane lumps are gone.
- **Left for the map Claude (data):**
  - Snapped road starts fold back on themselves: hz_w1 point 1 (−4417, −2377) and hanamori_rd point 1 (4418, −1192) lie past the road they start on. Steps 2.4 and 1.2 there.
  - dockside is a 9-stud stub inside docks_rd, so it has no parts; it is not in `dead_ends` (NEXT.md says osm_stub).
  - Small unpaved corners, 1.2–3.1 below the road: torii_lane (−2434, −3080), alley_k1 (−1537, −316), nishi_3 (−2460, 2609), east_hwy_s (4474, 3978).
- **Previews:** `Assets/Previews/2026-12-18_map-m1h/` (map_overview shows Studio's gizmo arrows).
- **Next:** owner saves the place (File > Save).

## 2026-12-18 — Map M1g: data v4.8, curve joints, dead ends, owner test-drive fixes (branch `map-v2`)
- **Mini map chunks:** `minimap-chunks` reviewed and tested (2 chunks; 4 chunks with a 50,000 limit, same map drawn), merged: main `869ca8c`, map-v2 `4d9086a`.
- **Data v4.8:** 126 roads, 218,704 studs; `MapV2Data` and the PNG backups replaced. Terrain re-imported by the owner: RB3 −0.08, RB5 −0.32, K1 −0.19, SUMMIT +0.01, X1 −0.32.
- **Owner screenshots, located by mini map and matched from the same camera:**
  1. Weird turns: (−3180, −3765), the skyline_w / skyline_shrine corner, **not K4**. No paving behind the corner and a sawtooth curve edge. Fixed (junction pad + curve joints).
  2. Road ends: (3480, −535), minato_link's square start stuck out through the ring's far side. Fixed by v4.8.
  3. Extra road: (−835, 1325). The short ginmon_x2 stub beside the dealership is gone in v4.8. **Still there:** midtown_2 runs beside ginmon_dori for about 1,000 studs with a thin sliver between them. Needs a data fix.
- **BuildRoads additions:**
  - a. Dead ends from `markers.json`: 12 turnaround pads, 7 "Road opens soon" barrier rows. r7_access (−950, −1702) has no room for a circle (it sticks out 22 studs past market_st, which is 3 higher), so it gets barriers without a sign.
  - b. Curve joints: 272 wedges fill the outer side of every bend; the edge is continuous.
  - c. Open-end gate, listed in the build report.
  - Bug fixed: at an exact right-angle T a sine rounded above 1 gave a NaN slab (ginmon_back) and stopped the build.
  - Terrain is now also cleared over the wedges and beside the pads, and bridge decks are sampled every 8 studs.
- **Build:** one run each on the fresh terrain: BuildRoads, BuildMarkers, BuildDealerships, BuildMarketplace, BuildWaterfall. The terrain clears in the last bullet above were found by the gates and applied in place with the same operations; the final tool was compiled but not run again from start to finish.
- **Gates:**
  - **Open ends: FAIL, 12.** central_ave (380, 1108) and circuit_rd (380, 158) stop about 36 short of ring_frontage; midtown_1 (−934, 515) 6 short of market_st; hz_e3 (−1425, −1172) at the Kurogane cut, 34 above its road; docks_rd (3793, −173), dockside (3578, 792) and both kirigaoka_gate ends (1979, −495 / −317) stop under raised decks; plus the 4 pier ends, which have kerbs.
  - **Junction step: FAIL, but better.** 44 of 224,327 pairs over 0.5 (0.02%) at 14 places, max 1.08 (was 2.79).
  - **Curve joints:** widest open gap 0.0 measured on 2,623 joints (the builder leaves at most 0.25).
  - **Pillars in lanes** 0, **terrain on decks** 0, **rails on roads** 0.
  - **Feet:** worst of those measured +0.15. kumo_bridge/k4 can't be measured (k4 yields there).
  - **Poke / float / edge dents:** 0.02% / 0.28% / 0.07%. Terrain still shows up to 0.65 on 7 curve wedges.
  - **Dealerships / lot:** 25, 0 overlaps; the lot touches only market_access and its turnaround pad.
  - **Tunnels covered/open:** ginmon_ug 2357/783, kurogane 2518/744, south_tun_a and b 725/708.
  - **Mini map:** 196,453 bytes in 2 chunks. Boot clean, big map draws.
- **Ride check:** torii_lane joins shrine_rd_2 almost side by side and up to 5.5 lower (−2475, −3093): **over 1, reported, not hand-fixed.** spur/kagero_pass 1.7 (816, −2890). Terrain lumps at lane edges: hanamori_rd 1.7 (4441, −1213), kurogane 1.5 (−2001, −1216).
- **Also:** kirigaoka_n is only 17 studs long and lies inside other roads, so it has no parts of its own.
- **Previews:** `Assets/Previews/2026-12-18_map-m1g/`.
- **Next:** owner saves the place; map Claude: open ends, midtown_2/ginmon_dori, r7_access overshoot, torii_lane.

## 2026-12-17 — Map M1 test drive: results + BuildRoads fixes for M1g (branch `map-v2`)
- **Test drive (M1f build, place unchanged):** all 21 checkpoints in `Docs/test-drive.md` checked with an automated drive (car footprint on 3 lanes of all 127 roads + every junction turn; headroom, steps, terrain/walls on the road, pillars in lanes, waterfall, kerbs). Result per checkpoint is in its Result column.
- **Build problems found and fixed in `Tools/BuildRoads.luau` (go live with the M1g build):**
  - Unpaved wedges where roads end at one node (summit, skyline_w, hakuren_rd, east_hwy_s, both nagamichi corners): new `JunctionPad` discs (10), in Expressway so the mini map string doesn't grow.
  - Near-parallel roads cut where only half covered (ginmon_back, farm_link, alley_k1).
  - Tunnel walls standing up through other roads (fm_1, hz_s1, sakura_coast ×2, midtown_n2_br1 at U4).
  - Ryusei Bridge: river bank on the deck edge, grass through the deck.
  - 7 elevated-road pillars standing in ground-road lanes.
  - Ground rails now also beside a drop onto a road more than 6 below (hz_s1 over the Kurogane cut); not verified.
- **Tested:** the fixed BuildRoads rebuilt in a Play session (discarded on stop): ride check, the 6 chain nodes driven both ways with no bare patch, pillars in lanes 0, terrain on the Ryusei deck 0, junction-step gate unchanged (68 pairs > 0.5, max 2.79). Edit place checked afterwards: no pads, nothing changed.
- **Data items for the map Claude:** torii_lane/shrine_rd_2 step 4.3, kirigaoka_n/kagero_pass 2.3, fm_1 crossing the Ginmon UG ramp at grade, hz_s1 along the Kurogane cut edge, farm_lane_s overlapping farm_link, plus the known shrine junction (v4.7), spur and kn_1 cliff (list in `test-drive.md`).
- **Previews:** `Assets/Previews/2026-12-17_map-m1-testdrive/` (9 before/after pairs).
- **Next:** map Claude: data fixes into v4.7/M1g; then M1g build (owner re-imports terrain once).

## 2026-12-17 — Map M1f: data v4.6, final M1 fixes, test-drive prep (branch `map-v2`)
- **Data v4.6:**
  - Brief v4.6, 127 roads. `MapV2Data` replaced; PNG backups overwritten.
  - Terrain re-imported by the owner: RB3 −0.1, RB5 −0.3, K1 −0.2, SUMMIT 0.0, X1 −0.3.
- **kn_1 under the terrain (build issue, fixed):**
  - market_st and r7_access run about 47 above kn_1, 55 studs to the side. Their skirt step blocks reach down to the "far ground", which there is kn_1's own carved road, so terrain (Asphalt colour) filled a column 12–24 above kn_1's start. kn_1's clear only reaches 10 above its surface, so the top stayed as an overhang.
  - Fix: `otherSlabIn` skips any skirt block with another road's slab inside its column.
  - Result: poke-through 0.02%, kn_1 none. The edge gate now shows the real 47-stud cliff beside r7_access.
- **Server boot failure, found in the gate playtest and fixed:**
  - `MapService` puts the mini map JSON in one StringValue, which Roblox caps at 200,000 characters. This build gave 200,569, so `MapService.Init` errored and no service started (no MapData, Showrooms or Listings).
  - Cause: my M1e change built city/quay GuardRails in `City.Roads`, which the mini map counts as streets.
  - Fix: the builder puts those rails in `Expressway/`, and the 38 rails in this build were moved there in place (no re-run of BuildRoads).
  - Boot is clean again with MapData at 199,775: only 225 under the limit, so new roads need a MapService change in `src/` first.
- **Build:**
  - BuildRoads ran once on the fresh terrain: Roads 6883, Expressway 1474, Touge 1186; 10 shared-node yields; 39 rails; no road without parts.
  - Then BuildMarkers, BuildDealerships (25), BuildMarketplace (24), BuildWaterfall.
- **Gates:**
  - **Junction step: FAIL.** 66 of 158,718 pairs over 0.5 (0.04%), at 21 places, max 2.79 at shrine_rd_2/skyline_shrine. The lake split went from 4.23 to 0.70. The shrine junction: skyline_shrine meets at 58° still on a 9% grade, so its acute corner sits 2.8 above shrine_rd_2; a data fix is needed.
  - **Rails on roads:** 0.
  - **Feet:** 17, worst +0.15.
  - **Tunnels, covered/open:** unchanged from M1e.
  - **Edge dents / poke / float:** 0.15% / 0.02% / 0.24%.
  - **Dealerships and lot:** 25 dealerships, 0 overlaps; lot touches only market_access.
- **Test drive:**
  - `test-drive.md` (v4.6) adds checkpoint 20 (Ryusei Falls, from the bridge) and 21 (Hanamori, hm_1 centre), plus a "what to look at" line per Street Plan v2 area.
  - All 21 teleports were raycast against the build. 20 were on a road. U4 was on terrain: the U4 marker itself is 55 studs east of ring_frontage, so the teleport moved to x 310. Ryusei moved up to Y 144 for the arched deck.
- **Rojo:** server started on port 34872 for the owner to connect.
- **Previews:** `2026-12-17_map-m1f/` (4 shots).

## 2026-12-17 — Map M1e: data v4.5, Street Plan v2, Ryusei Falls, junction landings (branch `map-v2`)
- **Data v4.5:**
  - Brief v4.5, 128 roads. `MapV2Data` replaced (Part1–4 + Markers1); PNG backups overwritten.
  - Terrain re-imported by the owner: RB3 −0.1, RB5 −0.3, K1 −0.2, SUMMIT 0.0, X1 −0.3.
- **`Tools/BuildRoads.luau`:**
  - **(a) Shared end nodes:** where ground roads end at the same node, the lower rank yields (tie: the later road). Two roads that continue each other's line (≤ 30° bend) never yield, and such a through pair wins over a road branching off there. 12 shared-node yields.
  - **(b) Water-side rails:** every ground road also gets rails where the ground 12 studs out is water or drops more than 6. Touge roads keep the +3 check. 39 rails, 34 of them on quay_rd.
- **New `Tools/BuildWaterfall.luau`:**
  - Ryusei Falls in `City.Markers.Waterfall` (tag `MapV2Water`): 2 Glass sheets (36 wide, drop 75) with a scrolling Creator Store water texture, a mist emitter, and a free looping waterfall sound (RollOff 300).
  - It must run after BuildMarkers, which rebuilds Markers.
  - Checked in a playtest: the texture offset moves and the sound loads and plays.
- **Build:**
  - BuildRoads ran once on the fresh terrain: Roads 6868, Expressway 1439, Touge 1186, TunnelShell 837; 255 mouth cuts; 838 deck walls.
  - Then BuildMarkers, BuildDealerships (25), BuildMarketplace (24 spots), BuildWaterfall. OldMap tags 0.
- **Gates:**
  - **Junction step: FAIL**, but better than M1d. 80 of 159,754 pairs over 0.5 (0.05%), at 23 places; M1d had 149 at 26. The max is still 4.23 at lake_loop_2/sakura_lane (−1840, −2320), the acute split.
  - **Rails on roads:** 0.
  - **Feet:** 17, worst +0.15 (spur→kagero_pass). kumo_bridge→k4 reads "no top" because k4 now yields to skyline_w there; that foot is flush on skyline_w.
  - **Tunnels, covered/open:** ginmon_ug 2357/783, kurogane 2486/776, south_tun_a 725/708, south_tun_b 725/708.
  - **Edge dents:** 0.11%.
  - **Poke-through:** 0.03%, including one kn_1 point 25.5 under terrain.
  - **Floating:** 0.24%.
  - **Dealerships and lot:** 25 dealerships, 0 overlaps; only market_access touches the lot.
  - **Mini map:** 199,917 bytes. The boot log is clean apart from the known items.
- **Data problems found:**
  - `drift_spur` is an exact copy of `drift_access` (same points), so it yields everywhere and builds no parts.
  - `midtown_n2_br1` is 176 long at street level (Y 18) but only crosses the narrow Ginmon cut, so its side walls stand on the flat street.
  - quay_rd still has 30-stud drops at the quay edge; it now has rails along them.
  - The lake_loop_2/sakura_lane split and the shrine_rd_2/skyline_shrine junction are still the worst steps.
- **Previews:** `2026-12-17_map-m1e/` (8 shots).
- **Next:** the map Claude fixes the data items above; then the owner's test drive.

## 2026-12-17 — Map M1d: data v4.3 + build fixes (junctions, rails, feet, tunnels, edges) (branch `map-v2`)
- **Data v4.3:**
  - Checked: brief v4.3, 106 roads, 25 plots, 48 car spawns, 35 spawns. `MapV2Data` was replaced and the PNG backups overwritten.
  - Terrain re-imported by the owner. RB3 −0.1, RB5 −0.3, K1 −0.4, SUMMIT 0.0, X1 −0.3.
- **`Tools/BuildRoads.luau`:**
  - **(a) alley:** rank 0, built in Roads/.
  - **(b) Junction mouths:** a road that ends inside another (a T) yields; where two through roads cross, the lower rank yields. The yielding road is cut at the other road's edge and takes its height. The correction is spread over 40 studs, and the last 40 studs are banked to the other road's cross-slope. 182 cuts.
  - **(c) Rails:** outside the edge (w/2 + 1), built in spans. They skip within another road's w/2 + 16, and any span that would touch a road slab.
  - **(d) Deck walls:** they stop 8 studs before a foot and open across other decks' mouths.
  - **(e) Tunnels:** clearance 24, slabs ≤ 64 long so cover is judged locally. Portal faces where the cover starts. Carve from 3 below the road. No grass near the tunnel floor (blades grew through the road).
  - **(f) Bridges:** piers on every bridge except Kaiko (towers), and kerbs on the 4 outer pier ends.
  - **(g) Skirt:** terrain beside ground roads at edge height for 12, then stepped down over 24. Not over water or other roads. Clears no longer dig beside the edge.
  - **Re-run warning:** run it once on freshly imported terrain. During development 4 runs on one terrain cut tunnel cover each time (south_tun_a 725 → 661 covered) and hid the rail drop, so the owner re-imported and the final build ran once.
- **Final build:**
  - Roads 5511, Expressway 1457, Touge 1157, TunnelShell 753.
  - 1 rail, 850 deck walls, 4 kerbs, 8 portal faces, 3501 skirt chunks.
  - Then BuildMarkers (48 car spawns), BuildDealerships (25), BuildMarketplace (24 spots).
- **Gates:**
  - **Junction step: FAIL.** Sampled within 80 of 115 junctions and mouths, top faces only, grade removed: 149 of 134,219 pairs over 0.5 (0.11%), at 26 places, max 4.23. Causes:
    - an acute split with opposite grades (lake_loop_2/sakura_lane);
    - roads that end at the same node, so neither yields (hakuren_rd/kagero_pass, skyline_summit/hill_climb, skyline_shrine/skyline_w);
    - steep mountain junctions (skyline_shrine/shrine_rd_2, shrine_rd/nagamichi).
  - **Rails on roads:** 0 (1 rail in total; the v4.3 heightmap gives the touge roads a shoulder, so few spots drop more than 6 at edge+3).
  - **Feet:** 15, worst +0.15 (spur→kagero_pass) and +0.13 (IC3); no walls within 8.
  - **Tunnels, covered/open:** kurogane 2518/772, ginmon_ug 1827/799, south_tun_a 725/708, south_tun_b 725/708.
  - **Edge dents:** 12/9139 = 0.13%.
  - **Poke-through:** 3/11417 = 0.03%. **Floating:** 25/9864 = 0.25%.
  - **Dealerships and lot:** 25 dealerships, 0 overlaps; only market_access touches the lot.
  - **Mini map:** 167,765 bytes. The boot log is clean apart from the known early PlayerDots drops.
- **Data problems found:**
  - midtown_n2 and nishi_1 cross ginmon_ug's east portal ramp while it is still an open cut, so they span a 15–26-stud trench as a bare slab.
  - quay_rd has 30-stud drops beside it at x ≈ 3957.
- **Docs:** `test-drive.md` (v4.3) has checkpoints 14–19 in both teleport tables; checkpoint 10 is at 24 clear.
- **Previews:** `2026-12-17_map-m1d/` (9 shots).
- **Next:**
  - The map Claude decides on the 26 step places (data: flat landings, yielding at shared end nodes, the acute split) and the ginmon_ug crossings.
  - Then the owner's test drive.

## 2026-12-17 — Map M1: spawn diagnosis (branch `map-v2`, read only, no fix)
- **Edit-mode check:**
  - 25 DealershipPlot tags, all in `workspace.City.Plots`, none in ServerStorage.
  - `workspace.Dealerships` has D01–D25, each with a direct `PlayerSpawn` child (anchored, invisible, non-collide).
  - No SpawnLocation in workspace. The only two are in `ServerStorage.OldTemplate` and `ServerStorage.OldMap.City`.
  - StreamingEnabled is on (min 512, target 2048).
- **Play tests:**
  - Server + 1 client: PlotId D01. On server and client the character stood on D01's PlayerSpawn (−3049.8, 52.1, −1670.8), Running, with the PlotPad below. 3 `LoadCharacter` respawns in a row were sampled at 0.2/2/5/15 s and stayed there every time; no fall, no reset.
  - Solo Play: PlotId D22, on its PlayerSpawn from 5.6 s to +15 s.
  - No warnings or errors from DealershipService. The client errors are only the known early `PlayerDots` drops; the server and client warnings are only `rbxassetid://203785492` (wrong asset type).
- **Cause:** not reproduced in the current place. It's none of the NEXT.md fix cases, so nothing was changed.
- **Next:** the owner says how they saw it (which Play button, which session or saved copy, what they saw) so it can be reproduced.

## 2026-12-17 — Map M1c: data v4.2, ridge circuit follows ground, Marketplace clear of tunnel (branch `map-v2`)
- **Data v4.2** (pushed to `map-v2` by the map Claude, terrain PNGs now in git):
  - Checked: brief v4.2, 62 roads, 25 plots, 47 car spawns, 35 spawns, lot 600×400.
  - `ServerStorage.MapV2Data` was replaced, and the PNG backups were overwritten.
  - The zip in GAME MAP is still v4.1 and was not used.
- **Terrain:** cleared and re-imported by the owner. Junction check: RB3 −0.1, RB5 −0.3, K1 +0.4, SUMMIT −0.3, X1 −0.3.
- **Material audit** (64-stud grid, 22,201 surface samples):
  - Pavement 5390, Grass 5891, LeafyGrass 4374, Asphalt 2286, Rock 1642, Water 1129, Ground 754, Sand 557, Snow 178.
  - **No Slate**, so no replace pass was run.
- **Rebuild:**
  - BuildRoads: Roads 3527, Expressway 1146, Touge 1164, TunnelShell 747 (548 in M1b: more cover, more enclosed tunnel); conform fills 985.
  - BuildMarkers: 25 plots, 47 + 35 spawns, 36 junctions, 7 RaceStarts.
  - BuildDealerships: 25.
  - BuildMarketplace: 24 spots.
  - Nothing in `ServerStorage.OldMap` carries a builder tag.
- **`tools/BuildMarketplace.luau`:**
  - It reads the lot's centre, top and size from `MapV2Data` markers.
  - It replaces any old `RoadId=marketplace` lot, wherever it was; before, the old 600×560 lot at z −870.8 would have stayed.
  - It asserts that the hall fits the lot.
- **Gates PASS:**
  - Poke-through 2/8835 = 0.02%.
  - Floating 7/7400 = 0.09%, plus 16 overpass points.
  - Ridge circuit: Y 336.7–455.1, max grade 10.0%.
  - Only market_access touches the lot. The Kurogane tunnel is now covered (ground ≈ +57 over it).
  - 25 dealerships, 0 road overlaps.
- **Docs:** `test-drive.md` has new coordinates for checkpoint 10 and the Marketplace (12 and the teleport table), and a new checkpoint 13 at the ridge circuit's low point.
- **Previews:** `2026-12-17_map-m1c/`: ridge_circuit (same angle as M1b), marketplace, dealership_D02.
- **Next:** the owner saves the place and does the test drive.

## 2026-12-17 — Map M1b: data v4.1, markers, dealerships, marketplace, boot test (branch `map-v2`)
- **Part A, data v4.1:**
  - The pack was unpacked over the repo. Checked: 62 roads (new: ridge_link), 25 + 11 plots, 47 car spawns, 35 spawns.
  - The PNG backups were overwritten.
  - `ServerStorage.MapV2Data` was replaced: Part1–3 hold roads.json and Markers1 holds markers.json.
  - The terrain was cleared and re-imported by the owner. Junction check: RB3 −0.1, RB5 −0.3, K1 +0.4, SUMMIT −0.3, X1 −0.3.
  - BuildRoads: Roads 3526, Expressway 1146, Touge 1164, TunnelShell 548; conform fills 917.
  - **Gate PASS:**
    - Poke-through 2/8835 = 0.02% (spur #151–152 only).
    - Floating 7/7400 = 0.09% (max 4.8, on hill_climb), plus 16 overpass points over tunnel trenches.
- **Markers:** built by the new `Tools/BuildMarkers.luau`, which copies BuildCity's plot and spawn parts, sizes, offsets, attributes and tags.
  - Plots: 25 plots (PlotPad, DealershipPlot, 2 SignPoles, DealerSign).
  - Spawns: 47 CarSpawnPoints and 35 HomeSpawns.
  - Labels and pads: 36 junction labels and 7 RaceStarts.
  - Old tags: `ServerStorage.OldMap` still carried 20 DealershipPlot and 31 CarSpawnPoint tags, which the game and
    BuildDealerships picked up (45 dealerships on the first run). Those tags were removed. Each part keeps the attribute
    `M1bRemovedTag` so the tags can be restored. Nothing was deleted.
- **Tools:**
  - `BuildDealerships`: ground comes from each marker (Y − 0.75). Built 25; none overlaps a road.
  - `BuildMarketplace`: CENTER and LOT_TOP come from markers.json; it creates its own ParkingLot; Driveway and RoadSign are gone. Built 24 spots.
  - Lot touches: market_access, as expected. Also kurogane: the tunnel's open trench runs along the lot's north edge, and its
    north wall sticks 2–7.5 above the lot. Not fixed; needs a data or M2 decision.
- **Boot test** (server + 1 client, about 85 s):
  - No errors or warnings from MapService, DealershipService, CarSpawnService or ListingService. The client dropped a few
    early `PlayerDots` events (MapService's remote fired before MapController connected).
  - The player got plot D18. The first world car spawned at 82 s, as designed (Config.Spawn 75–105 s).
  - A forced spawn at all 47 points: all 47 cars landed upright.
  - MapData is 119,697 bytes.
  - The place's scripts write to Studio DataStores (Player1 test data, the Leaderboard test store).
- **Not redone:** the re-import brought back Slate rock; M1a-fix's Slate → LeafyGrass pass was not re-run.
- **Previews:** `2026-12-17_map-m1b/`: dealership_D02, marketplace, minimap_play, ridge_circuit.
- **Next:** the owner's test drive (`Docs/test-drive.md`), a decision on the Kurogane/lot edge, and re-running the Slate pass.

## 2026-12-17 — Map M1a-fix: terrain conform, bridge piers, bamboo material (branch `map-v2`)
- **BuildRoads terrain pass** for ground roads (Roads, Touge) and the ends of bridge decks. It runs after all slabs and
  before the tunnel carve. It differs from the spec in four ways, each because of a measured problem:
  - The fill tests the slab centre and both ends, and goes as deep as the gap + 2 (minimum 12).
  - The clear starts 3 below the road surface, not at the slab centre: with 4-stud voxels the spec'd clear left up to
    ~1.1 of terrain above roads.
  - Bridge decks get the clear only where terrain is within 1 of the deck bottom. No water was touched.
  - A re-fill pass was tried and dropped: it pushed poke-through to 1.09%.
- **Result over all 8,861 non-tunnel road points:**
  - Poke-through 0.16% (from 15%).
  - Floating 0.77%, plus 8 points that are overpasses over tunnel trenches.
  - Almost all of what's left is where ridge_circuit (Y 468) and skyline_mid (Y 437–476) run side by side at different
    heights (skyline_mid #181–188 is up to 29 under the ridge plateau), and where torii_lane and shrine_rd do the same. This
    needs a data fix in gen.py.
- **Bridges:** kumo_bridge has 6 Piers (every 200). kaiko_bridge has 2 Abutments plus its 2 towers.
- **Material:** Slate → LeafyGrass over the whole map in 361 tiles of 512 studs (2,375-stud tiles are over Roblox's region
  limit). A 100-stud grid now finds 0 Slate.
- **Previews:** top views are near-orthographic (FOV 10, framed exactly on each quadrant), plus hill-climb hairpin, Kumo and
  Kaiko low-angle shots. The dashed look of roads in the top views is terrain detail dropping at that camera distance; the
  low-angle shots show roads clean.
- **Next:** a gen.py fix for the ridge/skyline and torii/shrine overlaps, then M1b.

## 2026-12-17 — Map M1a: old map stored, terrain, roads (branch `map-v2`, place 101347881120570)
- Brief v4 (9,500 × 9,500). The pack was re-unpacked: 61 roads, 25/11 plots, 47 car spawn points and 35 spawns checked. The old
  City, Dealerships and Marketplace were moved to `ServerStorage.OldMap` (old terrain saved there as `OldTerrain`). Backups are
  in `car-game-backups/2026-12-17_map-m1a_*.rbxm`.
- Terrain was imported at Position (0, 460, 0), Size (9500, 1000, 9500). The first try used Generate by mistake, and was
  cleared and redone. Junction check RB3/RB5/K1/SUMMIT/X1: Δ −0.3 to +0.4, so no correction.
- `roads.json` is stored in `ServerStorage.MapV2Data` (3 StringValues, 209,627 bytes). `City/Map/Tools/BuildRoads.luau` has
  been run:
  - Parts per folder: Roads 3,548, Expressway 1,138, Touge 1,173, TunnelShell 548.
  - 5,044 slabs; 4,330 points merged away.
  - 61/61 roads have parts. Longest part 1,988.
  - Mini map JSON 116.9 KB.
  - 5 sampled slab tops are within 0.04 of the JSON after the planned junction lift.
- Problem: terrain pokes through ground roads on slopes. 15% of points have terrain more than 0.1 above the road top, mostly
  up to about 3.7 (one spot on skyline_mid 29). The worst roads are hill_climb, east_hwy_n, sakura_lane and torii_lane. So
  roads look dashed. A fix is needed before driving tests.
- Previews: `Previews/2026-12-17_map-m1a/` (nw, ne, sw, se).
- Next: the owner decides the terrain-under-roads fix, then M1b (plots, markers, `tools/` patch).

## 2026-12-17 — Map M0: pack + street survey (branch `map-v2`)
- Map pack unpacked to `City/Map/` (60 roads, 25 plots, 48 car spawn points, 35 spawns checked). Its PNGs are backed up
  in `car-game-backups/map/`. Survey of the old city's streets (read-only) is in `City/Map/Docs/map-streets.md`. Checks and conflicts: `City/Map/Docs/m0-report.md`.
- Tools respond: Blender 5.3.0, BlenderGIS 2.2.14, the BlenderMCP socket, three 0.187.0; StreamingEnabled is on. The open
  place is still "Place1", not `CarGame_MapV2`.
- Next: M1 (greybox terrain, roads, markers) once the place copy exists and the owner approves.

## 2026-12-15 — Meshy test: a Meshy-generated car against the scripted Kaze RS
**Goal:** decide which pipeline to use for future cars. Nothing in the game changed: the Kaze RS, `car-kaze-rs` and main are
untouched. Details, rebuild steps and source report: `Cars/Kaze_RS_Meshy/NOTES.md`.

**Comparison**

| | Meshy version | Current Kaze RS (scripted) |
|---|---|---|
| Looks vs the real car | **Much closer**: right nose, lamps, fastback, rear; surfaces flow like a real car | Recognisable type of car, but boxy; nose and rear look invented |
| Sharpness | Slightly soft: wavy edges at lamps and glass, handles are bumps | Crisp lines, real grille mesh, wipers, fuel cap |
| Triangles | 29,467 (body 20,495) in 30 parts | 25,625 in 51 parts |
| Texture memory | Two 1024 px images, about 2–3 MB (estimate, not measured) | None |
| Draw cost, 20 cars in view | 0.55 ms GPU, 89 draw calls | 0.77 ms GPU, 141 draw calls |
| FPS | No difference found (see below) | Same |
| Paint shop | Works with the game's own `CarLook`, no code change; paint + rims only | Works |
| Doors and tailgate | Not separate yet | Already cut, with hinges |
| Cleanup work | About 20 minutes in one session, testing included; most of it reusable for the next car | Three modelling steps plus fixes, and still less like the real car |
| Licence | Credit line needed in the game (CC BY 4.0) | Ours, no credit |

**Recommendation:** Meshy for the body shape plus our cleanup scripts, wheels and interior. Looks are the biggest gap and
the costs are small.

**Doors estimate:** medium work, roughly as much again as this cleanup. The door lines only exist in the texture, so each
door must be cut along them, get its own window, hinge origin and inner side. Not hard, but it is per car.

**Done**
- Fitted to the chassis (7.15 × 16.50 studs, wheelbase 10, track 5.8), Meshy's wheels swapped for ours, 225,196 → 29,467 triangles.
- Hidden inner walls removed (55 % of the body's faces), badges flattened and repainted, lettering removed.
- Split into Body_Paint, Glass, Trim_Black, Wing, HeadlightL/R, TaillightL/R, ReverseL/R, Light_HousingL/R. See-through smoked
  glass with our interior behind it.
- **Paint:** plain part colour with a transparent overlay for the door lines. The shop already sets that colour, so all 16
  colours are exact with no code change. A greyscale texture was tried and ignores the part colour.
- Credits rule and Meshy metadata rule added to `PIPELINE.md`.
- Studio (edit mode, `ServerStorage.AssetTests` only): added `Kaze_RS_Meshy_Import` and `Kaze_RS_Meshy`. Backup:
  `car-game-backups/2026-12-15_meshy-test_before.rbxm`.

**Tested** (solo playtests; the test car took the Kaze RS's place at runtime only, so the real spawn code ran on it)
- Spawns, hull 7.2 × 3.1 × 16.5, driver in the left seat, drives straight and level, front wheels steer 20°, rims spin.
- Same straight run for both cars: top 75 studs/s, 182 against 181 studs covered.
- Night: head- and taillights glow, beams light the road. Recolour: only Body_Paint and the 4 rims changed.
- **FPS:** Studio's frame rate jumped between about 15 and 60 whatever was on screen (Meshy car driving: 58, 19 and 15; scripted: 33 and
  60; an empty road: 22). So driving FPS can't separate the cars here; the draw cost in the table can.

**Not checked:** drifting, crashes, chases, the shop's screens, phones, and whether Roblox keeps Meshy's metadata after upload.

**Problems:** FBX upload loses texture transparency (uploaded separately); textured lamps don't glow (kept plain).
Small flaws left are listed in the car's NOTES.md.

**Previews:** `Previews/2026-12-15_meshy-vs-scripted/` (front 3/4, rear 3/4, side, front, night front and rear, recoloured,
driving, paint options).

**Next:** the owner compares and picks the pipeline.

## 2026-12-14 — Car 1 → "Kaze RS": model fixes, re-export, re-upload (replaces the Bolt Mini)
**Owner's decision:** the Civic test car goes into the game as the **Kaze RS** (Stock, beginner, $800), replacing
the Bolt Mini. The game-side work (CarModels, CarLook, data remap, tests) is on the game branch `car-kaze-rs`
(see its PROGRESS.md). This entry covers the model side.

**Done**
- **Seams:** continuous thin lines instead of dashed. `detail.py` gets a `dense(P, step=0.01)` resampler; side and
  top seams now default to 7 mm wide, 4 mm proud; hatch seam grids are sampled densely (41/24 points).
- **Glass:** dark smoked grey (`Glass_Tint` (0.035, 0.037, 0.04), alpha 0.72). In Studio: SmoothPlastic (40, 43, 47),
  Transparency 0.25, Reflectance 0.08.
- **Driver seat offset** (−1.32, 0, −1.0): applied in game, not in the mesh. The built car carries a `SeatOffset`
  attribute and VehicleService shifts the SeatWeld when a driver sits.
- Rebuilt in Blender (detail.py → refs.py), then export_prep.py + export.py: **51 parts, 25,625 triangles**
  (Trim_Black 3,839). FBX re-uploaded once: asset **123101102300674** ("KazeRS body v3", moderation approved).

**Tested**
- Renders: the seams read as clean continuous lines, and the glass is grey, not blue.
- In Studio (game branch tests): BODY_PAINT 7.20 × 16.50 studs; drives, gets painted in the shop, and shows on
  displays. In-game screenshots are below.

**Previews**
- `Previews/2026-12-14_kaze-fixes/`: side, front 3/4, rear 3/4, side over the reference.
- `Previews/2026-12-14_kaze-rs/` (in game):
  - beginner pick;
  - in the garage;
  - a remapped old Bolt Mini on a showroom display;
  - after painting in the shop;
  - a stolen Kaze RS being driven.

**Problems:** none on the model side.

**Next:** the owner's playtest of `car-kaze-rs`. Brake/reverse lights and the door-open button come in a separate
step (rules in NOTES.md).

## 2026-12-14 — Car 1 step 4: Civic Type R export + Studio pipeline test
**Done** (owner: step 3 "good enough for now", final polish in Phase 12)
- **Export prep** (`Blender/scripts/export_prep.py` → `Civic_Type_R_export.blend`): 51 parts, one material each,
  23,265 triangles. Doors `Door_FL/FR/RL/RR` (+ `_Glass`, `_Trim` with the handle) cut along the seams with their
  origin on the hinge line; `Tailgate` (+ glass, trim incl. wing, light bar, plate) with its origin on the top edge;
  `Trim_Black`/`Trim_Grille`; `HeadlightL/R`, `Light_DRL`, `Light_Inner`; `TaillightL/R` (brake) and `ReverseL/R`
  (white). Body_Paint + doors + tailgate are the paint parts; one `Rim` per wheel.
- **Export** (`Blender/scripts/export.py`): `Export/Civic_Type_R.fbx` (+ .glb). Settings and findings in `PIPELINE.md`.
- **Studio** (place backed up first: `car-game-backups/2026-12-14_civic-step4_before.rbxm`; only
  `ServerStorage.AssetTests` added): FBX uploaded as a private Model asset, loaded with `GetObjects` into
  `AssetTests.Civic_Type_R_Import`, normalised (ScaleTo 1/0.28, 180° turn), coloured. Test car
  `AssetTests.Civic_Type_R_Test` = PacerHatch copy with hidden boxes, invisible Floor/Shell collision, the Civic
  MeshParts in Body, tyre/rim/disc/caliper in each wheel's Parts, the lamp meshes as HeadlightL/R and TaillightL/R
  (NeonColor + Headlight tag + SpotLight). No src/, CarModels, CarCatalog or CarLook changes.

**Tested** (solo playtest, runtime only)
- Size/orientation: 7.20 × 16.50 studs, front −Z, tyres and rims exactly on the A-Chassis wheels (2.40 Ø).
- Drives, steers, drifts (tyre smoke); rims spin and steer with the wheels; no wheel clipping; lights glow at night
  with working beams; door FL swings 60° about its hinge correctly; recolouring the 6 paint parts and 4 rims changes
  nothing else; driver view correct with a SeatWeld offset (−1.32, 0, −1.0) — the DriveSeat is centred, the
  modelled LHD seat is not.
- FPS: 60 standing, 14 driving — the stock PacerHatch also gives 14 in the same playtest, so not the mesh.
- Screenshots: `Previews/2026-12-14_civic-studio/` (front/rear 3/4, side, driving/drift, night headlights and
  taillights, recolour, door open, driver view).

**Problems**
- The Open Cloud FBX upload ignores the exporter's axis/scale settings (fixed in Studio, recorded in PIPELINE.md).
- FBX colours don't import (set in Studio). glTF not tried in Studio.
- Doors are single surfaces (open inside), no firewall under the dash, calipers spin with the wheels (better welded
  to the hub). Two rollovers came from hitting buildings at speed; a test car has no CarHull (only game-spawned cars
  get one).
- Re-parenting a driven A-Chassis car (to ServerStorage and back) broke its physics: a test-harness mistake, fixed
  with a fresh clone.

**Next**
- Owner review. Integration list (CarCatalog, CarLook, BuildCars, seat offset) and the door / brake / reverse
  light notes for Maaz are in `Cars/Civic_Type_R/NOTES.md`. Owner: save the place (AssetTests is in edit mode).

## 2026-12-14 — Car 1 step 3: Civic Type R fixes + details + wheels + preview materials
**Done** (owner approved the step-2 shape as a base; "reads as a generic sedan, not a Type R")
- Script `Blender/scripts/detail.py` (step-2 shell + everything below); same body objects, names and dimensions.
- **A. Fixes:**
  - Wing: slim swan-necks (about a third of the old thickness) hooking just over the plane, wing top at about the
    roofline; angled end plates.
  - Fenders: wide flares are back. The doors are pulled in to 6.71 studs, and the front and rear fenders flare out to
    the full 7.20 and blend into the body.
  - Front: less bulbous, with flatter corners. Taller, sharper headlights (pointed inner end, tall outer end, wrapping
    round) with a smoked lens, a DRL strip plus a vertical bar, an inner module and a black housing. Wider honeycomb
    band, full-width lower intake and large triangular corner vents.
  - Rear: the corner shading is cleaned up. The crease fades out at nose and tail, the end caps are flat-shaded with
    sharp rims, and the rear flare ends before the bumper. Patches now sit along the surface normal, so the taillights,
    vents and diffuser no longer show ragged or sunken edges.
- **B. Details:** door seams, hatch and hood seams, door handles (body colour on black pockets), fuel cap, shark-fin
  antenna, raised hood scoop with a black forward opening, two front wipers and a rear wiper, blank front and rear
  plates. The honeycomb is real 3D hex cells in a lighter gloss "Grille_Black" slot, so it reads against the satin
  backing.
- **C. Wheels** (per `Assets/Cars/NOTES.md` shop rules), one collection per wheel:
  - Tyre: plain sidewalls.
  - Rim: separate mesh named `Rim`; 5 split Y-spokes, plain hub with 5 lugs, no badge.
  - Brake disc and a plain red caliper.
  - Exact A-Chassis position and size: 2.40 studs Ø, centred at ±0.812 / ±1.4 m.
- **D. Preview materials** (game recolours the paint): white paint with clear coat, satin black trim, dark tinted glass,
  smoked lenses with white DRLs, red tails, chrome exhaust tips, gloss black mirrors, dark grey rims, red calipers.
  Simple interior: two red bucket seats, dashboard, console, steering wheel (left-hand drive), floor, door cards and a
  black headliner. New non-paint objects: Exhaust, Plates, Interior, Interior_Seats (+ wheel parts).
- `.blend`: `Blender/Civic_Type_R_detail.blend` (git-ignored; the step 1 and 2 .blends are kept).

**Tested**
- Body_Paint **7.20 × 16.50 × 5.12 studs**. Tyres 2.40 studs Ø × 1.19 wide at the A-Chassis positions.
- Triangles **21,294** total (under 30,000). Largest object Trim_Black **6,138**, so every object is far under Roblox's
  20,000-triangle MeshPart limit. Per object: see `Civic_Type_R/NOTES.md`.
- No branding modelled anywhere (checklist in NOTES ticked).
- Side overlay at 50 %: still lines up (roof, glass, pillars, arches, wheels, lights, wing).
- Previews in `Assets/Previews/2026-12-14_civic-detail/`: front, side, rear, both three-quarters, top, side overlay,
  wheel close-up. Material renders use Eevee with Blender's bundled studio HDRI; all ≤ 1400 px and < 800 KB.

**Problems / known gaps**
- Preview-only: the windscreen shows a soft reflection of the body near the A-pillar (glass reflection in Eevee),
  and there is slight shadow grain on the ground.
- Rims are simple straight bars (no sculpted spoke sweep); the steering wheel and seats are low-poly boxes.
- Faint faceting remains low on the rear bumper corners.
- Roblox gives one colour/material per MeshPart, so the multi-slot objects (Trim_Black + grille cells; Lights_Front
  lens + DRL + inner) need splitting or simplifying at export. Decide that at the export step.
- The DriveSeat/driver position vs. the modelled seat (left-hand drive at x −0.37 m) needs checking in Studio.

**Next**
- Owner review. Export (FBX) and the Studio import test only after approval.

## 2026-12-14 — Car 1 step 2: Civic Type R shape pass
**Done** (owner approved the step-1 proportions and scale; this pass fixes "reads as a box")
- Body rebuilt as **one smooth shell lofted through 86 cross-sections** (`Blender/scripts/shape.py`): hood, windscreen,
  roof, rear glass and hatch are one fastback flow. Each face is tagged paint / glass / black, the arches are cut,
  then the shell is split into Body_Paint, Glass and Trim_Black. Same objects, names, collections and dimensions.
- Front: nose and hood slope down to the bumper, rounded corners in plan; slim headlights wrapping round the corners
  onto the fenders; black grille strip between them; big lower intake with honeycomb; vertical corner vents; black
  lower lip; splitter now sits under the bumper and never sticks out past it.
- Glasshouse: tumblehome, A-pillars and window surrounds black, thin black B-pillar, belt moulding, black cowl.
- Mirrors: rounded housings on short stalks into the doors at the base of the A-pillars.
- Rear: sloped, rounded tail; taillights wrapping onto the rear quarters (L-shape), joined by the thin light bar; big
  black diffuser with four fins and the triple centre exhaust; vertical corner reflector slots (black + red insert).
- Wing: swan-neck stands from the tailgate, rising behind the trailing edge and hooking over to hold the plane from
  above (as `details_spoiler`); smaller end plates.
- Arches: one cutter per wheel (outer half only, no see-through tunnel), radius 0.38 m → ~5 cm above the tyre;
  black arch liners. Wide flared fenders kept (7.20 studs).
- Sides: shoulder crease from headlight to taillight, scalloped lower doors rising to the rear, black side skirts.
- Black parts (grilles, intake, lip, splitter, diffuser, skirts, pillars, surrounds, cowl, arch liners, underbody) are
  all in Trim_Black; Body_Paint is painted panels only. No materials, rims, interior or export.
- `.blend`: `Blender/Civic_Type_R_shape.blend` (git-ignored; the step-1 blockout .blend is kept).

**Tested**
- Body_Paint **7.20 W × 16.50 L × 5.12 H studs**; wheels unchanged at the A-Chassis positions.
- Triangles (evaluated): **8,266** in total (Body_Paint 3,356, Trim_Black 2,830, Wing 560, Mirrors 416, Glass 312,
  Lights_Rear 168, Lights_Front 128, wheels 124 each), well under 20,000.
- Side overlay at 50 %: roofline, glasshouse, B-pillar, belt, arches, wheels, lights and wing line up with the photo.
- Previews in `Assets/Previews/2026-12-14_civic-shape/` (front, side, rear, both three-quarters, top, side overlay),
  all ≤ 1400 px and < 700 KB.

**Problems / known gaps**
- Some rear-corner shading is slightly wavy where the tail sections tighten; light/diffuser edges are a little ragged
  where they wrap round sharp corners. Fine at this detail level; cleaned up in the detail pass.
- Honeycomb is black on black, so it only shows as faint relief in the grey previews.
- Not modelled yet (not asked): shark-fin antenna, door handles, fuel flap, plates, rims, interior.

**Next**
- Owner review of the shape. Then details/materials/rims/export only once approved.

## 2026-12-14 — Car 1 step 1: Civic Type R (FL5) references + body blockout
**Done**
- `Assets/Cars/Civic_Type_R/` from `_Template`. Owner's photos copied (originals untouched) and renamed:
  front, side, rear, front_three_quarter, top, wheel, interior, details_grille, details_lights, details_spoiler,
  plus `rear_three_quarter` (it's really the same wing close-up as details_spoiler). `stats.jpeg` (another game's
  car-select screen, 2015 model) not copied. Photos are git-ignored.
- `Civic_Type_R/NOTES.md`: reference analysis, signature features, branding-to-remove list, published dimensions,
  scale approach, scene layout.
- **Scale:** wheelbase-locked ×1.024 (real 2.735 m wheelbase = our 10 studs), width widened 6.9 → 7.2 studs to
  cover our 1.2-stud tyres, overhangs −5 % → length 16.5 studs. Height 5.12 studs (true).
- **Blockout** built live in Blender 5.3 through the BlenderMCP add-on (socket 9876; the MCP tools weren't loaded in
  this Claude session, so commands went to the same add-on with a small client, `Blender/scripts/bl.js`). Skills
  followed: vehicle-artist (proportions first, separate systems), blender-modeler (collections, live modifiers,
  cutter collection), reference-image-match (reference planes, overlay compare).
  - Objects: Body_Paint (painted panels only: body, fender flares, roof skin), Glass, Trim_Black (splitter, grilles,
    hood-scoop slot, skirts, diffuser, triple exhaust), Wing, Mirrors, Lights_Front, Lights_Rear, Wheel_FL/FR/RL/RR
    placeholders at the exact A-Chassis positions. Collections named `COL_*`.
  - Reference planes behind the model: REF_Side (scaled so the photo's wheel centres sit on ours), REF_Front, REF_Rear.
  - Plain grey; the only materials are the reference planes' image materials.
- `.blend` saved to `Assets/Cars/Civic_Type_R/Blender/Civic_Type_R_blockout.blend` (git-ignored); the build
  scripts are committed in `Blender/scripts/` so the blockout can be rebuilt without the .blend.

**Tested**
- Body_Paint measures **7.20 W × 16.50 L × 5.12 H studs**; wheels at ±2.9 / ±5 studs, radius 1.2 studs.
- Side overlay with the photo at 50 %: wheels, arches, roofline, beltline, glasshouse and wing line up; the bumpers
  stick out a little past the photo's (deliberate: the photo's perspective shortens the ends, real overhangs used).
- ≈ 3,600 triangles in total (evaluated).
- Previews (all PNG/JPG ≤ 1400 px, < 700 KB) in `Assets/Previews/2026-12-14_civic-blockout/`: front, side, rear,
  front_three_quarter, rear_three_quarter, top, side_reference_overlay.jpg.

**Problems**
- The first fender-flare try made the exact boolean drop the whole body (overlapping solids in one mesh); fixed with
  the boolean's self-intersection option.
- Still blockout-level: body sides are flat (no shoulder line), nose and tail are boxy in front/rear view, wing
  stands are straight (not swan-neck yet), no B-pillar trim, no antenna. Left for the detail step.
- No rear three-quarter photo (the file named so is a close-up).

**Next**
- Owner reviews the blockout and the scale approach. Then (only after approval): shape pass (shoulders, nose, tail),
  details, then separate paint meshes / Rim meshes per the shop rules, materials, export test.

## 2026-12-14 — BlenderGIS Get OSM fixed (User-Agent + Overpass server)
**Done** (owner approval, 2026-12-14)
- `BlenderGIS/core/settings.json`: User-Agent changed from a fake 2016 Firefox string to
  `car-game-map-pipeline/0.1 (BlenderGIS 2.2.14; Blender 5.3)`.
- BlenderGIS preferences: `https://overpass-api.de/api/interpreter` added to the Overpass server list and selected
  (the old default lz4.overpass-api.de doesn't answer). Saved with `save_userpref`; a fresh Blender reads it back.
- Originals of both files kept outside the repo. `Assets/PIPELINE.md` updated (re-apply after any reinstall).

**Tested**
- Get OSM (`importgis.osm_query`) exactly as installed, no test-time overrides: the log shows the new User-Agent
  and server, certificate checks on. Same ~245 m square on the Shibuya crossing, buildings + highways → operator
  FINISHED, 1,398-vertex / 791-face building mesh, 1,181-vertex road ways (same as the earlier test).
  Preview (data © OpenStreetMap contributors): `Assets/Previews/2026-12-14_getosm-fixed/shibuya-crossing-top.png`.

**Problems**
- overpass-api.de was at capacity: the first run and four retries (90 s apart) got HTTP 502; the fifth worked.
  That's the public server's load, not our setup (a bad User-Agent gets 406). Large city pulls should be split into
  small tiles, or use a downloaded extract (.osm.pbf) instead of live queries.

**Next**
- Plan the real Shibuya data pull (tile it, or use an extract), then the first car test.

## 2026-12-14 — Blender skills added (arjun988/blender-skills, MIT)
**Done**
- Cloned https://github.com/arjun988/blender-skills (commit 7b6c2b1, MIT) to a temp folder outside the repo, copied
  21 skills into `.claude/skills/` (vehicle-artist, hard-surface, blender-modeler, environment-artist,
  procedural-modeling, geometry-nodes, archviz, set-dressing, scene-assembly, vegetation-artist, neon-retrofuturism,
  materials, texture-workflow, uv-workflow, realistic-style, asset-optimization, lod-pipeline, collision-proxy,
  export-pipeline, qa-review, meshy-3d) plus the shared `references/` folder, unchanged. Temp clone deleted.
- Not copied: its `.mcp.json`, `CLAUDE.md`, `site/`. Our `roblox-*` skills untouched.
- `Assets/PIPELINE.md`: source, licence, "our NOTES.md rules win", and the MCP setup they use.

**Tested**
- All 22 folders present; Markdown files only (68 .md, nothing executable).
- Every `references/...` link in the copied files resolves.
- MCP check: the skills expect BlenderMCP by ahujasid (`execute_blender_code`, `get_scene_info`, a viewport
  screenshot). Already covered here: the `blender_mcp.py` 2.1 add-on (listening on 127.0.0.1:9876 in the open
  Blender) and the `blender` MCP server in Claude Code's user config (`uvx mcp-for-blender` 2.5.3, safe mode on;
  `claude mcp list` → Connected). That server has `execute_blender_code` and `get_scene_info`; the screenshot is
  `viewport_capture`. Nothing installed.

**Problems**
- Their `.mcp.json` would start a second server (`uvx blender-mcp`, the older package name) on the same port; not
  needed and not copied.
- `meshy-3d` needs a paid Meshy API key; not set up (would go in an environment variable, never the repo).
- Some skills mention related skills we didn't copy (blender-director, lighting, rendering, lookdev, prop-artist,
  unity/unreal-export, ...). Harmless: they're just "see also" names.
- The Blender MCP tools aren't loaded in this Claude session yet (a new session picks them up).

**Next**
- Owner decisions still open: BlenderGIS User-Agent/server fix (see the entry below).
- First car test with vehicle-artist + export-pipeline against `Assets/Cars/NOTES.md`.

## 2026-12-14 — Parts A + B: pipeline set up; HTTPS patch; branch and routine
**Done**
- **Part A (read-only):** inspected the repo, the place and the reference folder for a ~12,000 × 12,000-stud
  Neo-Shibuya map and real-shape, de-badged cars. Findings went into the docs below.
- **Part B (setup):**
  - Blender 5.3.0 is used by full path (not on PATH). glTF 2.0 and FBX exporters are enabled.
  - BlenderGIS 2.2.14 installed from the owner's `BlenderGIS-master.zip` and enabled. GDAL/pyproj not installed.
  - Three.js 0.187.0 via `npm install three` in `Assets/City/Generator/`, plus a tiny local server (127.0.0.1:5173,
    serves only its own folder) and a test page (12,000-stud grid, 40 neon placeholder towers).
  - Docs: `Assets/PIPELINE.md` (tools, paths, scale 1 stud ≈ 0.28 m, export settings to test, the
    "© OpenStreetMap contributors" credit rule), `Assets/Cars/NOTES.md` (A-Chassis body spec),
    `Assets/Cars/_Template/`, `Assets/City/Shibuya/NOTES.md`.
  - Big binaries are git-ignored (.blend, .fbx, .glb, textures, OSM/elevation data, node_modules).
- **This step (owner approval, 2026-12-14):**
  - **BlenderGIS HTTPS patch applied** to the installed add-on: removed the block in `__init__.py` (old lines
    131–134) that turned off certificate checks for all of Blender's Python. No other bypass is left in the add-on
    source (grep for `_create_unverified_context`, `CERT_NONE`, `verify=False`).
  - Branch `asset-pipeline` made from `main` (87c032e). Only `Assets/`, `.gitignore` and `CLAUDE.md` changed;
    `phase9-draft` is untouched (still cfea67b, no Assets files).
  - Routine set up: this log, `Assets/Previews/` (committed via a `.gitignore` exception), and an "Asset pipeline"
    section in `CLAUDE.md`.
  - `Assets/Cars/NOTES.md`: customization shop rules from `CarLook.luau` (separate paint meshes, a `Rim` mesh per
    wheel, the CarLook change needed at integration time; CarLook not changed).
  - `Assets/City/Shibuya/NOTES.md`: dealership plot requirements from `BuildCity`, `BuildDealerships`,
    `DealershipService`, `FloorService`, `ShopService` (110 × 120 plot, up to 4 floors = roof at 61 studs, customs
    shop at x 5..50, z 0..40).

**Tested**
- BlenderGIS: a fresh Blender loads it with no errors (58 operators, 10 UI classes); offline OSM import of a small
  hand-made file → a 45.8 × 45.0 × 30.0 m building, a road and georef keys.
- HTTPS with checks on, from Blender's Python: TLS 1.3 OK to tile.openstreetmap.org, overpass-api.de,
  nominatim.openstreetmap.org, portal.opentopography.org, server.arcgisonline.com, github.com.
- After the patch: `ssl._create_default_https_context` is the verifying default inside Blender with the add-on loaded.
- FreeImage DLL the add-on downloaded on first enable: SHA-256 matches a fresh download over verified HTTPS.
- Three.js test page: index 200, three.module.js 200, dotfile and encoded `..%2F` 403; headless Edge renders
  "three r187 · 1 frames · 482 triangles". Preview: `Assets/Previews/2026-12-14_parts-a-b/threejs-test-page.png`.
- `.gitignore`: preview PNGs are tracked; a .blend inside Previews and PNGs elsewhere in Assets stay ignored.
- **Real download through BlenderGIS with checks on:** the add-on's own "Get OSM" operator (`importgis.osm_query`),
  run in Blender (window mode, scripted), scene georeferenced on the Shibuya crossing (EPSG:3857), query area a
  ~245 m square, buildings + highways. Result: "Overpass query successful", operator FINISHED, 1,398-vertex /
  791-face building mesh (extruded), road ways (1,181 vertices). Top-down preview (data © OpenStreetMap
  contributors): `Assets/Previews/2026-12-14_overpass-test/shibuya-crossing-top.png`. Test only, no data saved.

**Problems**
- **Get OSM does not work out of the box** (not caused by the patch, TLS was fine both times):
  - overpass-api.de answers the add-on's built-in User-Agent (a fake 2016 Firefox string in
    `BlenderGIS/core/settings.json`) with **HTTP 406**. The test sent an honest one
    (`car-game-map-pipeline/0.1 (BlenderGIS 2.2.14; Blender 5.3)`) set at runtime in the test script.
  - The add-on's default server **lz4.overpass-api.de did not answer** (connection timeout); kumi.systems (listed
    mirror) returned an error page instead of data; openstreetmap.fr (listed) is plain http, so not tried. The test used the main
    https://overpass-api.de/api/interpreter, also set at runtime.
  - Fix proposed, waiting for the owner: change the User-Agent in `core/settings.json` and add the main server
    to BlenderGIS's Overpass server list in its preferences.
- overpass-api.de was at capacity (HTTP 502) for the first two retries (60 s apart); fine on the third.
- The FBX/glTF export settings in PIPELINE.md are not tested in Studio yet.

**Next**
- Owner: OpenTopography API key (goes in BlenderGIS preferences only).
- First real data pull for the Shibuya area and a top-down preview; first car test (import scale and wheel
  positions against the A-Chassis spec).

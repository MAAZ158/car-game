# NEXT: Shinbaya overhaul, part 3: street life. About 45 minutes, in the background

Written by the owner's map Claude, 2 Jan 2027. Part 2 was excellent; finding the junction strips, the 0.02 transparency and the override name were real finds, and all your changes stay.
**First: has the place been saved by hand since part 2? Studio closed once without saving. If not, ask the owner's friend to save before you begin.** This is the last part of the overhaul.

**The owner's wish:** overhead cables, vending machines, izakaya fronts, narrow alleys, traffic signals, street signs, utility poles, bicycles, barriers, organic clutter; "neon-heavy commercial districts contrasting with warm inviting streets and darker quieter side streets". Layout stays.
**Target:** `Assets/Previews/2027-01-02_shinbaya-clutter-plan/`, Blender, with these very meshes at their real places.

## What comes (4,633 places, 40 meshes, **one** surface for all)
| Thing | Number | Collides |
|---|---|---|
| Power poles with transformers, boxes, small ads; wires between them; wires to houses | 698, 562, 209 | only the shaft |
| Traffic signals at 15 crossings of wide streets, they change by themselves | 32 | only the shaft |
| Railings on the kerb | 585 | no |
| Glowing boards, flags, lanterns on walls | 360, 213, 377 | no |
| Rows of lanterns over six busy alleys (`sb_068`, `sb_085`, `sb_133`, `sb_056`, `sb_061`, `sb_127`) | 41 | no |
| Bicycles, plants, crates, rubbish under a net, bins, electric boxes, no-parking signs | 323, 411, 276, 139, 137, 132, 118 | no |
| Steam from drains, only near the camera | 20 | no |

Small things don't collide on purpose: pavements are only about 6 wide, and no car may get caught.

## The brief's keywords
| Keywords | Here |
|---|---|
| Utility poles, overhead cables, layered streets | poles on one side of small and middle streets, ten wires each, hanging to the road side so that they miss signs and balconies |
| Izakaya, warm streets against quiet ones | six lit alleys with lantern rows, flags and boards at every house; the others get little |
| Signals, signs, barriers, bicycles, clutter | as in the table; words are everyday words, **no names or brands** |
| Warm amber, no even brightness | the district's lamps become warmer and a quarter weaker (`UNDO` gives them back); the travelling lights also stand at lanterns and lamps on poles |
| Haze, steam | thin steam, hardly visible on purpose |
| Distant city | stays as it is, `KeepSkyline` |

**The ten points:** 1 instancing (40 meshes, one surface), 2 PBR, 3 weathering (dirt in the materials), 9 light in the air (steam), 10 indirect light (more spots for the travelling lights) change. 4 a little. 5 to 8: "unchanged, nothing of it in this task".

## Rules
As in `NEXT_SHINBAYA_1.md`: only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; no Rojo with `map-v2`; not at the same time as a car task; PC stays free. Backup `<date>_ShinbayaClutter_before.rbxm`.

## Steps
1. Upload from `props`, `Assets/Props/Clutter_Kit/Export`: `Clutter.fbx`, 4 `.png`. **Image ids.**
2. `ImportClutterKit`: 40 of 40, "wrong: nothing".
3. `Data/shinbaya_clutter.json` as text into `ServerStorage.MapV2Data.ShinbayaClutter` (195,000 characters, just under the limit). Update `TokyoNight`: the repo's version has your numbers from part 1 (`NIGHT` 0.9, steady dusk) and adds signals and steam. Your changes from part 2 are in it.
4. `BuildShinbayaClutter` with `TRIAL = true` (Lane 39, one of the lit alleys). Check by day and at night:
   - everything stands on the ground, backs to the wall, boards and flags readable from both ways of the street, lanterns outside of the wall;
   - wires end at the insulators and hang over the road side; none goes through a glowing sign in plain sight;
   - glow calm: lanterns are paper, not lamps.
5. `TRIAL = false`. Say its whole line with "left out". Many "no ground" or "something in the way" (over about 15 % of a kind): find out why first.
6. Check against the railway, ring, ramps and lanes: no pole or wire in the train's way or through a deck. Leave out what does (take its line out of the data, say which).
7. Signals: stand at a crossing for 40 s: green one way only, amber, both red, then the other. The arm reaches over the driver's own side, front to the driver.
8. Drive 60 and 150 on five streets, the six alleys and two crossings: only poles may stop a car.
9. Numbers before and after at the scramble, in Lane 39 and on `sb_006`, day and night: parts, draw calls, triangles, script time. **Limit: 60 more draw calls in Lane 39.** Above it: lower `FAR` (Plants, Crates, Bags, Bins, Bikes to 110 first), then thin out.
10. `UNDO = true` once, then build again.
11. Order for later: part 1, part 2, then `BuildShinbayaClutter`.

## Finish
The owner's friend **saves by hand, publishes only CarGame_MapV2, closes all old servers.** What needs Studio in front: "open". Log with the tables in `PROGRESS_ASSETS.md`, before/after pictures in `Assets/Previews/<date>_shinbaya-clutter/`, push to `map-v2`. Then stop.

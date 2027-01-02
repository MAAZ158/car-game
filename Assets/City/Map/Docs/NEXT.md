# NEXT: Shinbaya overhaul, part 2: roads and pavements. About 45 minutes, in the background

Written by the owner's map Claude, 2 Jan 2027. Part 1 was very good: the trimmed looks at the railway, the light behind the glass and the steady dusk all stay.
**If the place hasn't been saved by hand since part 1: ask the owner's friend to do that first.** Part 1 and 2 can be published together.

**The owner's wish:** high-resolution asphalt, grain, subtle cracks, patches, tyre wear, manhole covers, drains, Japanese markings, detailed kerbs, tiled pavements, tactile paving, puddles. No flat asphalt, nothing plastic. Layout stays.
**Target:** `Assets/Previews/2027-01-02_shinbaya-streets-plan/`, Blender, with these very sheets at their real places. Poles, cables, railings and machines there are **part 3**.

**How it works:** the road parts are **not touched**. The rain script knows its roads by material Asphalt and their colour, so nobody may change either. Wear lies on top as thin see-through sheets (22 x 44, 22 x 20), ready-made with 3 to 9 pieces each, so 2,075 sheets of 16 kinds do the work of about 15,000 single pieces. Pavement parts get a tile material; `TokyoNight` gives it back while the rain has its wet pavement set, otherwise they'd stay dry.

## The brief's keywords
| Keywords | Here |
|---|---|
| Asphalt PBR, grain, roughness variation | every patch, tar line, tyre lane, cover has its own colour, normal, roughness (covers and grates also metalness); between them stays the game's asphalt |
| Cracks, patches, tyre wear, manholes, drains | in the sheets; drains along the kerbs |
| Japanese markings | 止まれ before junctions, 30 and 40, arrows, edge lines, broken middle line; worn paint. Cars drive on the left |
| Kerbs, tiled sidewalks, tactile paving | kerbs stay; slabs in three tones; yellow strip on streets 48 and wider |
| Puddles, wet reflections, Fresnel | smooth puddles in some sheets; they shine with lamps and sky. Real mirror images of signs: **not possible in Roblox**, the rain work draws streaks for them |
| Balanced exposure | `TokyoNight`: walls away from shops were almost black (your note 1), the factors on Ambient are higher now |
| No oversized glowing rectangles | orange windows of the screen blocks and the department store calmer (your note 2) |

**The ten points:** 1 instancing, 2 PBR, 3 weathering, 4 ambient occlusion (dark seams, joints) change; 10 indirect light a little (ambient). 5 to 9: "unchanged, nothing of it in this task".

## Rules
As in `NEXT_SHINBAYA_1.md`: only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; no Rojo with `map-v2`; not at the same time as a car task; PC stays free. Backup `<date>_ShinbayaStreets_before.rbxm` (`City.Shinbaya`, `City.JunctionProps`, `ReplicatedStorage.MapV2Client`).

## Steps
1. Upload from `props`, `Assets/Props/Street_Kit/Export`: `Street_Sheets.fbx`, 10 `.png`. **Image ids.** If the review blocks a grey one (Rough, Metal), say which and leave that map out.
2. `ImportStreetKit`: 25 of 25, "wrong: nothing".
3. `Data/shinbaya_streets.json` as text into `ServerStorage.MapV2Data.ShinbayaStreets` (StringValue, 141,000 characters). Update `TokyoNight`.
4. `FinishShinbayaStreets` with `TRIAL = true` (Lane 39). Look by day and at night, close and from the driver's seat:
   - 止まれ and numbers upright for the driver who comes towards the junction on the left, not mirrored.
   - Patches a little lighter or darker than the road, not glowing: `TINT` in `ImportStreetKit`. Pavement neither white nor black: `PAVE`.
   - No flicker between sheet and road, also from 100 studs. If there is: raise 0.04 in `bed`, at most to 0.08.
   - See-through parts show no dark or light rims.
5. `TRIAL = false`. Say its whole line, also "left out". Under about 15 % left out is fine (bends, joints); if much more, find out why before you go on.
6. Drive 60 and 150 on five streets and two lanes: nothing may be felt, nothing collides. Tyre marks of the game still visible on top.
7. Rain isn't in this place. Test the switch by hand in Play on the client: a MaterialVariant as override of `Pavement` on, then off: pavers change within about a second and come back.
8. Numbers before and after at the scramble and in Lane 39, day and night: parts, draw calls, triangles, picture memory, script time. If draw calls rise by more than 40: lower `FAR` (Short, Grate, Tactile first) and measure again.
9. `UNDO = true` once, then build again.
10. Order for later: `BuildJunctions`, `BuildShinbayaLanes`, `FinishShinbayaStreets`.

## Finish
The owner's friend **saves by hand, publishes only CarGame_MapV2, closes all old servers.** What needs Studio in front: "open". Log with both tables in `PROGRESS_ASSETS.md`, before/after pictures in `Assets/Previews/<date>_shinbaya-streets/`, push to `map-v2`. Then stop; part 3 (poles, cables, clutter, signals) comes from the map Claude.

# DONE on 2 Jan 2027, kept for reference: Yuhi Beach, part 1: the coast, the sea and the light. About 3 hours

Written by the owner's map Claude, 2 Jan 2027. **First finish `Docs/NEXT.md` (white leaves, publish). Then this.**

**The owner's wish:** a cinematic Japanese coast: crystal-clear blue-green water, curved sandy bays, dramatic rocks, black pines, a few traditional things. Peaceful, wide, nostalgic. *"really focus on the keywords for catching the visuals."* No artificial water, no repeated plants, no oversaturated colours, no clutter.
**How it should look:** `Assets/Previews/2027-01-02_beach-plan/`: `01` from above, `02` torii, `03` bay. 02 and 03 are rendered in Blender Cycles **with exactly the models, pictures, heights and places you build here**. Roblox can't reach all of it; get as near as you can and say where it falls short.
Part 2 later: fishing village, pier, harbour, shrine, lanterns, beach street. Don't build any of it now.

## Rules
**Changed 2 Jan, 01:10 (Riyadh), owner's order: the PC stays free for other work.** Stop every watcher that waits for an idle PC or for Studio in front, and don't start another. All tests below run in the background; steps 7 and 9 and the pictures need Studio in front: leave them open, they don't hold up the save and the publish. Rule: `CLAUDE.md`, Map v2.

Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; not at the same time as a car task; no Rojo with `map-v2`; `TestSave` off. Backup `<date>_Beach_before.rbxm` (`City`, `MapV2Client`, `TreeKit`), the terrain keeps itself in `ServerStorage.Beach_Terrain_before`. Nothing is deleted: old things move to `Beach_Removed`. No `SunRaysEffect`. The owner's friend saves the place before and after.

## The brief's keywords: what each one becomes here
| Keywords | Here |
|---|---|
| Procedural terrain, sculpted shoreline, coastal erosion, cliffs, sand displacement, splatting | Made by script: two bays, three headlands, sand bars under water, 90,000 drops of erosion. Sand, rock, slate, grass by height and slope |
| Gerstner / FFT waves, shoreline interaction, foam, whitewater, wave displacement | `BeachLife`: ridges of swell run in, rise in the shallows, break; a sheet of foam runs up the real slope and back. **No real FFT in Roblox**, that is only in the preview |
| Fresnel, reflections, refraction, water shader | Roblox's own terrain water over a real, pale bed that slopes down slowly |
| Caustics, sunlight caustics | Moving net of light over the shallows, by day, near the camera |
| Wet sand, dynamic wetness, footprints, debris, driftwood | Sand shines behind every wave and dries; footprints and tyre tracks until a wave takes them; 17 pieces of driftwood |
| Japanese black pine, coastal grass, density variation, wind | 273 pines in 3 shapes, bent by the sea wind, in groups with gaps; 1,500 tufts |
| Torii, traditional elements, minimalism | One weathered sea torii. The rest in part 2 |
| Atmosphere, cirrus, golden hour, horizon haze, tone mapping, grading, depth of field | `BeachMood`: soft afternoon sun by day, thin clouds, haze. Depth of field only on PC |
| Sea mist, spray, wind-driven sand, gulls, dust | `BeachLife`, few particles |
| LOD, instancing, atlases | 28 models, 20 pictures; pines through `MountainTrees`; small things tagged `FarHide` |

## The owner's ten points (`Docs/REALISM.md`): **the report answers each one**
1 instancing, 2 PBR materials, 3 weathering (rocks, torii, bark), 4 ambient occlusion (dark joints and hollows in the rock picture), 5 water refraction, 6 caustics, 7 subsurface scattering (needles against the sun; green in the crest of a wave), 8 wind (pines, grass), 9 volumetric light (haze, mist; no sun rays), 10 global illumination (sky colour in the shade of the cliffs).

## Steps
1. **Upload** from branch `props`, `Assets/Props/Coast_Kit/Export`: 28 `.fbx`, 20 `.png`, same account as before. Ids into `ImportCoastKit.luau`, run it. **Black pines go into `TreeKit`: after every `SlimMountains` run it again.**
2. Look at each model once beside a car: front, size, see-through parts, wet foot of the rocks. Is a rock's collision near its shape?
3. **Ground:** `Data/beach_1.json` to `_4` as `StringValue`s `Beach1` to `Beach4` in `ServerStorage.MapV2Data`. `BuildBeach.luau`. Say its whole line. Important: "still standing on the new ground" (Tekko's trees and fences, rails, spawn points near the edge?) and "sand off the plan" (should be below about 0.5).
4. **Scripts** into `MapV2Client`: new `BeachLife`, `BeachMood` (Script, RunContext Client). `MountainTrees` has three new lines in `STORE`; take the new file, keep any change you made since.
5. **First look in a playtest, before all else:**
   - Does the **bright lip of the foam** run ahead on the side of the land? If not: `BeachLife` attribute `Flip` = true.
   - Do neighbouring sheets of foam join without a seam? Does foam hover or sink in on the slope?
   - Do the wave ridges look like water, not like plastic tubes? Else change `WATER`, transparency and `Height` (2.3). **Water that looks fake is the one thing the owner has ruled out: better fewer and flatter waves.**
   - Is there a hard line where the real water ends at the dark sheet (`FarSea`), 500 beyond the map? Adjust its colour to the water, by day and at night.
   - Hard edges on the wet, shining sand?
6. **Drive:** from Market Street's end at (-950, 4354) down the sand way through the passage in the middle rock to the west end and back, at 60 and 150 (250 is driven by the owner in the published version). Lips, jolts, height under the rock walls, tyre tracks. Then into the water up to the doors, and out again. What happens when a car drives into deep water? Say it, don't change game code.
7. **Compare with 02 and 03** from the same places, sun as there: camera (-2520, 9.5, 4425) looking at (-2850, 15, 4548); (-2120, 46, 4330) looking at (-2900, -6, 4500). Then adjust colours of sand, rock, needles and water. Two rounds at most, then tell me what is missing.
8. Night: do breaking waves glow blue softly (`Glow`)? It should be magic, not neon.
9. **Cost,** several times alternating with `BeachLife.On` true and false: standing at the water, driving at 150, level 3 and 21. **At least 50 at level 3.** Too dear: first fewer pieces (`MOST`), then `REACH`, then the net of light.
10. Edge of the area: Tekko Yard, the coast highway and the ramps of U3 unchanged? Any step or hole between old and new ground?

## Finish
Save. iPad test together with the next publish: waves, tracks, heat. Pictures in `Assets/Previews/<date>_beach/`: the two comparisons, a wave running up in four steps, tracks, night, from above. Log with the two tables, one line in `MAP_WORKFLOW.md`, commit, push.

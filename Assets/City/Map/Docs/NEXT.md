# NEXT: Real sand for Yuhi Beach. About 75 minutes, in the background

Written by the owner's map Claude, 2 Jan 2027, 13:30 (Karachi). The sea edge with the group `CarDoor` is better than my version; it stays.
**If the place hasn't been saved by hand since the beach was built: ask the owner's friend to do that first.**

**The owner's wish:** no flat sand any more. Grain by grain, wind ripples, pressed and loose patches, shells, a driving path of compacted sand with overlapping tracks. **"Absolutely no straight texture boundaries or artificial road-like strips."** No repeating pattern, no plastic look, no blown-up bumps.
**Target:** `Assets/Previews/2027-01-02_sand-plan/01` (driver's view) and `02` (close to the ground), rendered in Blender with these very pictures, heights and places.

## The brief's keywords
| Keywords | Here |
|---|---|
| Multi-scale PBR, albedo, varied grains, mineral colours, micro bumps, roughness | Three pictures of about 330,000 grains each, every grain with its own size, colour and height; normal and roughness made from it |
| Ripples, ridges, depressions, erosion, scattered grains | In the loose sand; mounds of up to about a stud as real ground |
| Pebbles, shells, organic debris | `BeachSand`: real small models near the camera |
| Compacted path, multi-material blending, no boundaries | The path is **ground**, not a part: its own material, 36 to 92 wide with a ragged edge; Roblox blends it. The old `FirmSand` parts only carry the wheels, invisible |
| Tread, overlapping tracks, disturbed edges | 248 old ruts with relief and soft ends, new print behind every car, sand from the wheels |
| Repetition | Pattern `Organic`, three materials in patches |
| Ambient occlusion, micro shadows, grazing light | Painted into the colour and carried by the normal picture |
| **Not possible in Roblox** | Parallax occlusion, real displacement by a picture, light scattering in sand. Only in the preview |

**The ten points:** 1 instancing (shells), 2 PBR materials, 3 weathering (ruts), 4 ambient occlusion (hollows between grains), 7 light in the sand (colour only) can change; say how. The others: "unchanged".

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; no Rojo with `map-v2`; not at the same time as a car task; PC stays free (`CLAUDE.md`, Map v2). Backup `<date>_Sand_before.rbxm` (`City.Beach`, `BeachKit`, `MapV2Client`). `UNDO = true` in `SandBeach` takes everything back.

## Steps
1. **Check the three base materials before anything else:** `Glacier`, `CrackedLava`, `Ice`. (a) Count on the whole map: terrain and parts that use them already (in our scripts: none). (b) What do the cars' `Tires` do on them? They must not count as soft or slippery. If one fails either way: take another that nothing uses, and change it in `SandBeach` (`KINDS`, `OURS`), `BeachSand` (`SHARE`) and `BeachLife` (`SAND`).
2. Upload from branch `props`, `Assets/Props/Coast_Kit/Sand`: 18 `.png`, 4 `.fbx`. **Image ids, not decal ids.** `Sand_Rut_Rough` is a plain grey square again: if the review blocks it, take `Matt_85`.
3. Data: `beach_5.json`, `beach_6.json` as `Beach5`, `Beach6` in `MapV2Data`.
4. `SandBeach` with `TRIAL = true`. Do all three show the sand's own picture? Does `CrackedLava` glow or `Ice` shine through? Is a grain small beside a car's tyre (else `StudsPerTile`)? That can be read from a screenshot of the view if it works in the background; otherwise go on and note it as open. Take the patches away.
5. `TRIAL = false`. Say its whole line. "Above the wheels' surface" should be below about 0.2; else lay the ground there lower, not the parts higher. "Cells of other ground replaced" should be near 0.
6. Scripts: new `BeachSand`, new version of `BeachLife` (keep your changes of the waves).
7. Drive at 60 and 150, on the path, across into the loose sand and through the wet sand: same speed as on the path? No jolt at the edge of the invisible parts? Tracks on all three kinds, above the old ruts? Count the pieces of `BeachSand` (64 at most) and its script time.
8. Order for later: `BuildBeach`, `FinishBeach`, `SandBeach`.

**Change you should know:** loose sand no longer slows cars, because it isn't Roblox's `Sand` any more. The owner can still decide otherwise.

## Finish
The owner's friend **saves by hand, publishes only CarGame_MapV2, closes all old servers.** Then the owner looks at it on the laptop and the iPad. Fps and comparison pictures: "open: needs Studio in front". Log with both tables, one line in `MAP_WORKFLOW.md`, commit, push.

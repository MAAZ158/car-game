# NEXT: Shinbaya overhaul, part 1: new fronts and light. About 60 minutes, in the background

Written by the owner's map Claude, 2 Jan 2027. Your sand work was very good, also the change of the base materials; it stays as you made it. The missing pictures of `Coast_Kit/Sand` are on `props` now, and this kit is complete there (checked: 7 `.fbx`, 8 `.png`).
**If the place hasn't been saved by hand since the sand: ask the owner's friend to do that first.**

**The owner's wish:** "The city should feel like a real Japanese metropolis that happens to have spectacular neon lighting, not a neon-themed Roblox map." **"Preserve the existing layout and structures."** No cyberpunk, no oversized glowing rectangles, no strong bloom, no repeated buildings, no plastic.
**Target:** `Assets/Previews/2027-01-02_shinbaya-plan/`, rendered in Blender from these very models, pictures and building places. Road surface, kerbs, poles, cables and machines in those pictures are **part 2 and 3**, not this task.

**What happens:** 1,280 of the 1,289 buildings keep place, size, name, tags and foundation, and get new fronts: 26 looks instead of 7. Sky tower, lattice tower, station, department store and the screen blocks stay. No street changes.

## The brief's keywords
| Keywords | Here |
|---|---|
| Facades, depth, glass walls, balconies, varied heights | Windows set back with reveals, balconies with rails, glass fronts, ledges; heights and footprints stay |
| Shopfronts, izakaya, layered signs, adverts | 8 kinds of shops, lantern-warm pubs with curtains and menus, sign boxes up the edge, boards for each floor. Everyday words only (pub, noodles, chemist), **no names or brands** |
| AC units, ventilation, pipes, rooftop equipment | Real small meshes in `Details` and on the roofs |
| Concrete, tiles, metal, weathering, imperfections | 16 wall materials in one picture, rain streaks, rust, dirt under edges; normal and roughness pictures |
| Window light, controlled glow, no glare | Rooms with depth behind the glass, glow by mask, about half of the windows dark |
| Warm shops, restrained colour, dark side streets | Warm light before the nearest shops; backs of houses nearly without light |
| Haze, distance, balanced exposure | `TokyoNight`, a small change on top of the game's own look |
| LOD, optimised meshes | 3 parts for each building, details hidden far away, two surfaces for all |
| **Not possible in Roblox** | Light bouncing from the signs (the travelling lights stand in for it), mirror reflections in streets, rooms with real depth |

**The ten points:** 1 instancing (26 looks, every mesh shared), 2 PBR materials, 3 weathering, 4 ambient occlusion (painted under edges and in corners), 9 light in the air (haze), 10 indirect light (travelling lights) change; say how. 5 to 8 (water refraction, caustics, light in leaves, wind): "unchanged, nothing of it in this task".

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; no Rojo with `map-v2`; not at the same time as a car task; PC stays free (`CLAUDE.md`, Map v2). Backup `<date>_Shinbaya_before.rbxm` (`City.Shinbaya`, `ReplicatedStorage.MapV2Client`).

## Steps
1. Upload from branch `props`, `Assets/Props/Tokyo_Kit/Export`: 7 `.fbx`, 8 `.png`. **Image ids, not decal ids.** Fill them in `ImportTokyoKit`. `Tokyo_Lit_Rough` has only plain greys; if the review blocks it, take `Matt_75`.
2. `ImportTokyoKit`: 78 of 78 parts, "wrong: nothing". If it says sizes or directions are wrong, stop and fix that first: fronts must look to -Z.
3. `DressShinbaya` with `TRIAL = true` (around Shinbaya Lane 39), `TokyoNight` into `ReplicatedStorage.MapV2Client` as a Script with RunContext Client. Play at night. Check: signs readable and not mirrored; no surface missing or seen through from outside; nothing plain grey; shop floors at street level; signs not inside a neighbour. If signs are burnt to white, lower `Night` (1.1).
4. `TRIAL = false`. Dry run here: 1,280 buildings, nearest two alike 95 studs apart. Say its whole line.
5. Check what touches the fronts: lanes, vending machines, railway, ring ramps. Houses at a lane may have an awning or sign above it, never below 9 studs over a road. List what collides; move the **small thing**, not the house.
6. Drive at 60 and 150 on five streets and two lanes: nothing catches the car that wasn't there before (`Walls` is a plain box inside the old outline, `Details` and `Lit` don't collide).
7. Dusk and dawn: windows come on one after another over about 24 s, script time below 0.3 ms. Leaving the district: colours go back exactly. Rain, if it is in this place: still grey and wet.
8. Numbers before and after at the scramble and in Lane 39: parts, draw calls, triangles, memory of pictures. Draw calls should fall. If the iPad needs it: fewer `Details` first (`FarAt`). `Walls` and `Lit` are `Precise` because of your finding with the grass; `TagSmall` leaves them alone now.
9. Order for later: `BuildShinbaya`, `BuildRailway`, `BuildRingRamps`, `DressShinbaya`, `KeepSkyline`. `ServerStorage.ShinbayaOld` stays until the owner has seen it; `UNDO = true` puts everything back.

## Finish
The owner's friend **saves by hand, publishes only CarGame_MapV2, closes all old servers.** Fps and comparison pictures: "open: needs Studio in front". Log with both tables in `PROGRESS_ASSETS.md`, previews if they work in the background, push to `map-v2`. Then stop; part 2 (roads and pavements) comes from the map Claude.

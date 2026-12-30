# NEXT: Hanamori streets: the loose sakura groups between Hanamori Forest Road and the coast highway, all in one go. About 45 minutes

Crowns and grass are very good, thank you. Your change in `FixDriftGround` stays: leftover `Asphalt` in the ground also becomes grass here. The giant tree at (4354, 4354) was a false alarm of my script. The smeared sheets on the wide highway trees and the violet blossom at night are noted for the light and polish step, nothing for you to do.

**First ask whether the place was saved after the iPad test** (`TestSave` off).

Written by the owner's map Claude, 30 Dec 2026. Plan: `Assets/Previews/2026-12-30_hanamori-streets-plan/`. The owner asked for it in one go: no stop in between, one report at the end.

## The owner's ten points come first (`Docs/REALISM.md`)
He gives them the highest importance. **The report answers each one with yes or no, a number or a picture.**

| # | Point | Here | How you check it |
|---|---|---|---|
| 1 | Instancing | Only models that are in the kits; variety from size, turn, lean, tint | No new MeshId, one SurfaceAppearance per look |
| 2 | PBR materials | New crowns, bark, rocks, reeds have colour, normal, roughness | Close-up of a trunk and a rock in low sun |
| 3 | Weathering | Mossy rocks, bare earth under cedars, trodden trails, wet dark line round the pond, worn middle lines | Close-up at the pond's edge |
| 4 | Ambient occlusion | Baked in crowns and rocks; **new: soft dark ground under roadside trunks and rocks** | Trunk with and without `ContactShadow`, one picture |
| 5 | Water refraction | Moon pond with a real bed: shelf of about 2, then up to 6 deep | The bed is seen through the water at level 21 |
| 6 | Caustics | `LakeLife` finds the shallow water by itself | Moving light at (1510, 3742) by day |
| 7 | Subsurface scattering | `LakeLife`, petal glow on the new trees | Towards the sun and away from it |
| 8 | Wind | `LakeLife`: trees, reeds | Crowns near the camera move |
| 9 | Volumetric light | **New `ForestLight`: shafts of sunlight between the crowns**, in all sakura regions | Morning and afternoon, towards the sun |
| 10 | Global illumination | **New `ForestLight`: soft light thrown back under the crowns**; warm lantern strings at night | Attribute `Bounce` on and off, one picture each |

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; don't publish before the iPad test. **Never at the same time as a car task, and don't serve `map-v2` with Rojo.** Ask whether the place was saved; `TestSave` is off. Backup: `<date>_Streets_before.rbxm` (`City`). Never delete `Streets_Terrain_before`, `Streets_Removed`.

## 1. Upload (same account as the other map uploads)
Branch `props` (fetch first): **one picture**, `Assets/Props/Contact_Shadow/Export/Contact_Shadow.png`. Its id into `SHADOW` at the top of `Tools/BuildHanamoriStreets.luau`.

## 2. Build
1. `Data/hanamori_streets.json` (about 133,000 characters) as text into `ServerStorage.MapV2Data` as the StringValue **`HanamoriStreets`**.
2. `Tools/BuildHanamoriStreets.luau` -> `City.HanamoriStreets`. Built from your corrected `BuildLakeForest`. My dry run: 1,400 trees, 137 near/far pairs, about 110,000 columns shaped, pond at 12.0, 290 rails to chains, 171 contact shadows, 172 bushes, 73 lanterns, 8 strips at the car meet, nothing missing.
3. `Tools/ForestLight.client.luau` as a Script with RunContext Client into `ReplicatedStorage.MapV2Client`.

New in the ground: soft mounds up to 4 high by noise, never under roads, plots, homes or trails. It fills 2 lower, as you measured, and keeps away from anything built that my data doesn't know ("cells left flat"). A rerun starts from the old ground, so **run it again before, not after, other ground work there**.

**Look at the report first.** Many trees "left out", a pond more than 1 from 12.0, a car meet more than 1.5 from 17.1: don't delete anything, tell me.

## Checks (only these)
1. **Ground:** no mound against a wall, home, sign or over a pavement; none hangs over the edge of South Tunnel A or B (x about 1260 and 3095); no step at the edge of the area (x 262 and 4396, z 3200 and 3958). Grey patches of the old city left on open land or along the road edges: make them short grass as at the drift track, not at D15 to D18, D23 and the homes.
2. **Pond** at (1510, 3706): water stands level, no gap or wall of water at the shore, reeds in the water, rocks half in the ground. Raycast its level.
3. **Kaze at 60** along `hm_1` from end to end, then `hm_2` to `hm_5` and `r6_access`: jolt below 1.5, no branch below 14 over a lane.
4. **Car meet** at (2735, 3579): in and out at 25, jolt below 1.5; ten bays; a car can't get past the post onto the trail or off the slab; carts face the slab.
5. **Entrances** of D15, D16, D17, D18, D23 and the R6 homes: free, no chain, tree or hedge across them.
6. **Where it meets the coast highway:** the avenue's chains are not doubled at the street mouths, its petals are still there, the change from loose groups to forest looks natural.
7. **Look, day and night:** `hm_1` at (2000, 3563), pond, old tree at (566, 3742), car meet with lantern strings, a trail. Honest words: what looks artificial?
8. **Sunlight:** shafts faint, like dust in the light, not white bars; none stands on a road like an object. Too strong: attribute `Strength` 0.6. Also look at the Hanamori highway and the lake road, it works there too.
9. **Frame rate, Studio in front,** level 21 and 3, by day: `hm_1` at (2550, 3535), pond, car meet at night; once with `Shafts` and `Bounce` off. Also once more on the lake lawn, because `ForestLight` runs there now. Below 50 at level 3: first `SHAFTS`, then `FILLS`, then the inner limit of the trees 520 -> 440.
10. If you correct something, correct it in the script and tell me what.

## Finish
The owner's friend saves. Then the **iPad test**: `TestSave = true` in the open place only, check `DataService.TestSave` in a playtest, publish only CarGame_MapV2, close old servers; all five streets, the pond on foot, the car meet at night. Afterwards `TestSave` off, save, don't publish. If somebody sees his own money or cars: stop.
Pictures in `Assets/Previews/<date>_hanamori-streets/`: from above, `hm_1` day and night, pond, old tree, car meet at night, a trail, sun shafts, one close-up for points 2 to 4. Log, one line in `MAP_WORKFLOW.md`, commit, push. Report with the table of the ten points.

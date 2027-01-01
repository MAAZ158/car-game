# DONE on 1 Jan 2027, kept for reference: Farmland: endless corn that cars press flat and that grows back. All in one go, about 110 minutes

Written by the owner's map Claude, 1 Jan 2027. The mountains are done, thank you. Pictures: `Assets/Previews/2027-01-01_farmland-plan/` (01 is a Blender render with the real models: that mood is the goal). No stop in between, one report at the end.

**The owner's idea:** a vast, quiet, nostalgic field in warm evening light. **Cars drive through the corn, it falls, and stands again 5 seconds later. So the track shows where a car has driven.**

## The owner's ten points (`Docs/REALISM.md`) and his wishes for this field
**The report answers each one with yes or no, a number or a picture.**

| # | Point | Here | How you check it |
|---|---|---|---|
| 1 | Instancing | 1.02 million stalks as a plan; only a few thousand pieces exist, used again and again | `workspace.CornField` attribute `Pieces`, standing and after a long drive |
| 2 | PBR materials | Leaves, weathered boards, peeling paint, rusty tin | Close-up of a barn wall and a leaf |
| 3 | Weathering | Old boards, fallen shed, crooked fences | House and shed by day |
| 4 | Ambient occlusion | Dark foot of the rows is in the pictures; near plants cast shadows | Look into a row from the road |
| 5, 6 | Water, caustics | None here | Say no |
| 7 | Subsurface scattering | Leaves towards the low sun | Is it warm, or white as in the mountains? |
| 8 | Wind | Waves run over the field, plants lean away from a car | Two pictures 1 s apart from a hill |
| 9 | Volumetric light | Haze, sun rays, motes, dust veils, wide clouds | Towards the sun |
| 10 | Global illumination | Warm light from sky and ground, lit windows | House at dusk |
| + | Distance steps, no repeating pattern, muted colours | Leaves to 46 studs, cards to 150, whole blocks beyond; three tones, heights vary | From a hill and from high above |

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; don't publish before the iPad test. **Never at the same time as a car task, and don't serve `map-v2` with Rojo.** The place must be saved from last time; `TestSave` off while building. Backup: `<date>_Farmland_before.rbxm` (`City`). Never delete `Farmland_Terrain_before` or `Farmland_Removed`.

## 1. Uploads (branch `props`, fetch first; same account as the other map uploads)
14 models and 21 pictures: `Assets/Props/Farm_Corn/Export` and `Assets/Props/Farm_Buildings/Export`. The names are the list in `Tools/ImportFarmKit.luau`: ids in there, run it. Say the sizes it reports (corn 9 to 10 high with its foot at 0, barn about 50 x 71 x 42).

## 2. Build
1. As text into `ServerStorage.MapV2Data`: `Data/farmland_1.json`, `_2`, `_3` as StringValues **`Farmland1`**, **`Farmland2`**, **`Farmland3`**.
2. Run `BuildFarmland.luau`. It rolls the ground between the roads into low hills, makes 22 dirt tracks, sets the farms and **opens the guard rails wherever a field lies behind** (moved to `Farmland_Removed`, not deleted). It puts the plan for the corn into `ReplicatedStorage.FarmData`.
3. Two new client scripts into `ReplicatedStorage.MapV2Client` (Script, RunContext Client): `CornField`, `FarmMood`.

My dry run, twice the same: 418 rails opened, 267,000 columns of ground (16 up, 11 down), ground 0.12 off the plan on average and 0.21 at most, steepest 26 %, lip from road to field about 0.3 (at most 1.1), 18 bales, 5 silos, 5 wind pumps, 5 trees, barn, house, 3 sheds, nothing in the way, nothing missing. Corn script in a simulation: 5,400 pieces on a PC and 2,450 on a tablet; the track was there for 5 s and everything stood again after it. **Nothing of this has been seen in Roblox yet:** above all the light, the look of the cards, and the time the corn script takes.

**Look at the report first.** Ground more than 1 off the plan, "solid things in the corn", something "missing", or rails opened beside a dealership or another district: don't delete anything old, tell me.

## Checks (only these)
1. **The track (most important).** Drive through the corn at 30, 60 and top speed, straight and in bends: closed track without gaps? Does it stand again after 5 s, softly? Leaves and dust? Brake and stand still: the corn under the car stays down. Jump over it: it stays up. Then **two players** (local server): does each see the other's track, also from 400 studs away?
2. **From road to field and back** at 40, at ten places on different roads: jolt, lip, rails left in the way? Over a hill at top speed: does the car stay calm? Does the field slow the car (that would be the driving side's: only tell me)?
3. **All 22 tracks** at 40: smooth, corn stays 2 or more beside the track, drive **through the barn** (20 wide). Corn in the ground or in the air on the hills?
4. **Where leaves change to cards (46) and cards to blocks (150):** a visible ring, a jump in colour or height? Blocks from above: squares to see? If so, change the picture's tone in `TONES`, not the distances.
5. **Light:** noon outside, warm evening inside; cross the edge at 60 at noon: does the sun glide or jump? Night: still night, headlights in the corn. Leave the farmland: is everything exactly as before (`ClockTime`, `Atmosphere`, `ColorShift_Top`, `Clouds`)? Clouds: is there a `Clouds` object in `Terrain`? If not, add one with Cover 0.5, Density 0.3 and tell me.
6. **White leaves or white roofs of corn towards the low sun?** Here the sun is always low, so this matters more than anywhere. If yes: test `rays.Intensity` 0.05, then `GOLD` 16.6, then `EnvironmentSpecularScale` 0. Say what helps.
7. **Dealerships D09, D10, D11, D25:** entrance free, no corn or hill inside, garage level.
8. **Places day and dusk:** farmhouse, barn, silos, shed, wind pumps (do the wheels turn round their middle?), lone trees. Honest words. If something floats or stands in the ground, correct it in the script.
9. **Frame rate, Studio in front, level 21 and 3:** middle of the big north field (-3600, 200), farmhouse, a hill, and while driving through corn at 100. Take the script's own time from the MicroProfiler or with `os.clock`. Too slow: first `Mid` 150 -> 110, then `Near` 46 -> 34, then `Far` 2400 -> 1500 (attributes of `CornField`; write the values that work into the script).
10. **Races and checkpoints** on the farm roads still work with open rails.
11. If you correct something, correct it in the script and tell me what.

## Finish
The owner's friend saves. Then the **iPad test**: `TestSave = true` in the open place only, check `DataService.TestSave` in a playtest, publish only CarGame_MapV2, close old servers. On the iPad: drive across three fields at top speed, through the barn, stand on a hill and look round, chase each other through the corn with two devices, once at night. Afterwards `TestSave` off, save, don't publish. If somebody sees his own money or cars: stop.
Pictures in `Assets/Previews/<date>_farmland/`, **one of them from the same kind of view as 01**. Log, one line in `MAP_WORKFLOW.md`, commit, push. Report with the table.

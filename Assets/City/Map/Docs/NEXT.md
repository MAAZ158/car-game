# NEXT: Kita K1, the hill: ground, roads, stairs, tunnel. About 45 minutes

Written by the owner's map Claude, 27 Dec 2026. The owner approved the plan (`Assets/Previews/2026-12-27_kita-plan/`, last district; he wants it to look amazing). Two drawings of what this script builds, from my test run: `Assets/Previews/2026-12-27_kita-k1-test/`. **The houses come in the next step;** now the hill is green and empty, that is right.

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; don't publish. **Never at the same time as a car task, and don't serve `map-v2` with Rojo** (older `src/`). Backup: `2026-12-27_K1_before.rbxm` (`City`). `TestSave` is off at the start: check it. **This step changes terrain;** the untouched terrain is copied to `ServerStorage.Kita_Terrain_before` first: never delete that folder.

## Steps
1. **Upload** from branch `props`: `Kita_TunnelGate`, `Kita_LanternPost`, `Kita_RedBridge`: 3 FBX, 12 pictures (`_Colours`, `_Normal`, `_Rough`, `_Metal`, not `_Palette`). Ask your owner first whether some are uploaded already. Fill in the ids in `Tools/ImportKitaKit.luau`, run it. Expected: gate 44 x 6 x 30, post 2.5 x 2.5 x 9.5, bridge 12 x 40 x 10.
2. Two texts into `ServerStorage.MapV2Data` as StringValues: `Data/kita_ground.json` as **`KitaGround`** (41,600 characters) and `Data/kita_heights.txt` as **`KitaHeights`** (35,862 characters, one line, no line break at the end; the script checks the length).
3. **First look, before building:** does anything stand in Kita's blocks already (x -2076 to -1000, z -1002 to -68) that is not a street, its lamps, a spawn or the dealership at (-1707, -729)? The ground rises by up to 36 at (-1290, -325). If something important would be buried: stop and tell me.
4. Run **`Tools/BuildKitaGround.luau`**. It builds `City.Kita.Ground`. A rerun starts from the untouched terrain.
5. Read what it returns, above all the last line ("stood in the blocks before"), then the checks. Run `TagFarHide.luau` again.

## What it builds
- **The hill:** 46,000 columns of terrain with `ReadVoxels` / `WriteVoxels`. Streets that exist, their pavements and the dealership plot stay; the last 16 studs beside them blend from the measured ground. Steep places become rock.
- **16 roads:** hill road up (663 long, 10.5 %) and down (337, 9 %), 12 lanes, one cobbled alley 11 wide, the tunnel road. Low stone walls where the ground falls away.
- **Tunnel** from `kita_3` (z -436) to `market_st` (z -447), straight through the hill: 28 wide, 19 high, covered from x -1396 to -1212, before it open cuttings with brick walls. The road dips by 6.
- **Stairs:** six, 160 steps of at most 0.9 to 1.3; bollards at the foot of the two that start at a street.
- **Lookout** 110 x 110 at 68 high with parking bays, yards for inn, salon, temple, arcade, bath house, music hall and playground, two ponds, garden paths, 81 lamps, 69 lantern posts (every third with a light).
- My test with the real height map: nothing missing, no earth on a road, in the tunnel or above its roof line; 2,115 plain parts. **Not tested in Studio.**

## Checks (only these)
1. **Terrain:** no hole, no earth wall and no grass spikes on roads, steps or yards; the seam between hill and old pavements; the ground above the tunnel is closed; look into both mouths: no gap between brick front, walls and hill.
2. **Drive with Kaze:** up the hill road, over the lookout, down the other side at 45, then as fast as it goes; **through the tunnel both ways** at 60 and at full speed; all lanes once at 45; the cobbled alley at 20. A jolt above 2: fix it. Does a car take off at the edge of the lookout?
3. **All 22 ends** at existing streets: difference below 0.3, kerbs open.
4. **On foot:** all six stairs up and down, no step where you get stuck. Can a car drive up the lantern stairs? It should not get in between the bollards.
5. **Night:** lamps on and off, warm; the tunnel is lit but not white.
6. **Frame rate** at night, level 3 and 21: lookout looking west and south, foot of the lantern stairs, in the tunnel.
7. If you correct something, correct it in the script and tell me what.

## Finish
The owner saves; no phone test in this step, it comes with the houses. Pictures in `Assets/Previews/2026-12-27_kita-k1/`: hill from the south-west (like my drawing), lantern stairs from below, tunnel mouth, lookout at night, whole district from above. Log, one line in `MAP_WORKFLOW.md`, commit, push. Report.

# NEXT: G1, Ginmon's buildings and the test street. About 30 minutes

Written by the owner's map Claude, 26 Dec 2026. The owner approved style and layout (`Assets/Previews/2026-12-25_ginmon-plan/Ginmon_final_layout.jpg`). First 98 buildings round Ginmon Crossing and a phone test; `NEXT_G2.md` builds the rest.

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; Rojo with `servePlaceIds`; branch `map-v2`, pull first; `src/` untouched; don't publish. Ask whether the last work (railway) is saved. Back up `City` without terrain: `2026-12-26_G1_before.rbxm`. No street, terrain or other building is changed.

## Steps
1. From branch `props` (pull it first, read only), upload as private, 1 m = 1 stud: the 23 FBX files named in `MODELS` of `Tools/ImportGinKit.luau`, and the 32 pictures that are 0 in `IMAGES`: `Gin_Sheet` and `Room_Sheet` **once** from `Gin_Salon/Export` (I compared them: the same in every building), the others from the street models' own `Export`. `Deal_LightPanel` is already there as `LightPanel`. `_Palette` is not needed. If something was already uploaded for G1, reuse it.
   **New since the first version of this task (26 Dec, 11:30):** Gin_Arcade, Gin_Tree, Gin_Lamp, Gin_Fountain, Gin_Cafe and Gin_Cafe_B. If you already built the test street with the plain lamps and planters: import the new models, renew `MapV2Data.Ginmon` and run `BuildGinmon` again. `Gin_Office` is not used (owner).
2. Fill the ids into `Tools/ImportGinKit.luau` and run it.
3. `Data/ginmon.json` as text into `ServerStorage.MapV2Data.Ginmon`.
4. A `Script` with `RunContext = Client` named `GinRooms` in a new folder `ReplicatedStorage.Ginmon`, source `Tools/GinRooms.client.luau`. It hides the furnished rooms beyond 380 studs and shows a warm block behind the windows instead.
5. Run `Tools/BuildGinmon.luau` as it is (`RADIUS = 430`). In my test on the height data: 98 buildings, 55 lamps, 34 planters, 235 plain parts, 34 trees, 8 roof pieces, tallest foundation 2.2. All scripts compile; **they have never run in Studio.**

## Checks (only these)
- **Sizes** from the importer: Flagship 60 x 56 x 74, PanelTower 44 x 44 x 96, Salon 50 x 36 x 62, Boutique 34 x 36 x 46, Townhouse 30 x 36 x 62, Clock 80 x 80 x 120, Department 130 x 70 x 80, Theatre 130 x 90 x 60, Hotel 200 x 80 x 104, Arcade 42 x 40 x 35, Tree 14.8 x 14.8 x 23.2, Lamp 6.4 x 2 x 20, Fountain 21.4 across. Feet at 0, fronts at -Z.
- **Clock corner:** glass and clocks look at Ginmon Dori **and** Market Street. If they look away from Market Street, mirror nothing: tell me.
- Blocked list: signals, signs and rails that stand in a building: tell me which. Lamps and planters that are blocked are left out by the script.
- Shop floors: at most 1 step from the pavement at three places on Ginmon Dori.
- **Rooms:** stand 20 from a flagship by night: furniture lit, not white. Drive away: rooms change to the warm block without a hole you can look through; at 400 away the change is hardly visible. The block never shows in front of a window frame. If it does, make it less deep.
- Glow: panels gold, not white. If too strong, lower `GLOW` in the importer and in the kit.
- Glass roof over Tsukimi Street: Kaze at 45 through it, both ways; columns not in the lane, no gap between the pieces, the glass is clear and not speckled.
- Trees: leaves visible from both sides, gold and not white at night; crowns don't hang into the lane lower than 8.
- Frame rate at night, level 3 and 21, 5 s: middle of the crossing looking along Ginmon Dori; once with `GinRooms` on, once off.

## Phone test (with the owner)
As last time: the owner saves; `TestSave = true` in the open place only; he publishes **CarGame_MapV2**; afterwards `TestSave` off, save, don't publish.

## Finish
Pictures by night and one by day in `Assets/Previews/2026-12-26_ginmon-test/`: Ginmon Dori at eye level, clock corner, a flagship from close, under the glass roof, from above. Filled-in ids, entry in `Assets/PROGRESS_ASSETS.md`, commit, push. Report.

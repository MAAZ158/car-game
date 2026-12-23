# NEXT: Map M6a: the Kaiko Bridge, night windows, five small fixes. About 30–40 minutes

Written by the owner's map Claude, 23 Dec 2026, after M5b (`cabe524`). All of Kirigaoka in one go with clear numbers: excellent. **One model to import, no terrain, no BuildRoads run, only the checks listed.**

## What it is
1. **Kaiko Suspension Bridge:** the finished model `Kaiko_Bridge` from `props` replaces the simple bridge. I measured the FBX against `roads.json`: length exact, road within 0.004 studs everywhere, nothing inside the 80 studs of road, 9,632 triangles.
2. **House windows glow only at night:** the `Windows` parts get the `StreetLight` tag and `NeonColor`, so the game's LightingController switches them.
3. **Small fixes (data v5.9):** the fence ends off the temple paths (2 fences), the lantern string at (3015, −1669) and the lamps at (3301, −1511) and (3665, −2394) removed. The narrow corner at `M050` stays: for players on foot only.

## Rules
Only place 101347881120570; **STOP** if `PlaceId == 118121598057756`. Branch `map-v2`, **pull first**. `src/` untouched, never delete `ServerStorage.OldMap`, don't publish. Ask whether M5b was saved, then back up: `G:\roblox games\car-game-backups\2026-12-23_M6a_before.rbxm`. Take the model from `props` without switching branches; no FBX on `map-v2`.

## Owner's answers (23 Dec)
The model may be used, with its 234-stud towers. Start with about half the real lights. How the road is handled is in the script: the map's slabs stay for driving but turn invisible, the model's road is only seen.

## Steps
1. **Import the bridge** as `ServerStorage.MapKit.Kaiko_Bridge` (values: its `Export/studio.json`): 8 parts, scaled to studs, `WorldPivot` at the seabed in the middle of the bridge, the lower **south** end towards −Z. `Road_S` and `Road_N`: collision `Box` is enough, the script turns it off. `Lights_*` and `Beacons_*`: `StreetLight` tag and `NeonColor` from its `NOTES.md`. `RenderFidelity = Precise` on `Steel_*`. Expected size: 124 × 2,533.4 × 267.4.
2. **Run `BuildKaikoBridge.luau`** (new, never run in Studio yet). Expected: 2 × 3 tower parts, 2 abutments and all side walls removed, deck parts hidden, 38 lights. `BuildRoads.luau` no longer makes those parts; don't run it now. After any later BuildRoads run, run this script again.
3. **Run `ImportKiriKit.luau`:** it adds nothing new, it only tags the `Windows` of the models that are already there.
4. **Load the data** (v5.9) and **run `BuildKiriBuildings`** as it is. Expected: 1,333 finished buildings, 0 placeholders.
5. Texture packs: all present, bridge included.

## Checks (only these)
- **Bridge:** both ends meet the East Highway with no step over 0.3 and no gap; south end low (8.1), north end 14.2. No flicker on the road. The mini map still shows the bridge.
- **Drive** over it both ways in the right-hand lane at 45 and at the fastest car's top speed: nothing touched. Drive into a side barrier once: the car stays on the bridge.
- **Under it:** the towers and piers reach the seabed.
- **Windows:** at noon no window glows, at night all do. How long is the longest frame when day turns to night (about 1,340 windows switch at once)? Send one picture of a shop street at noon, because the owner judges the look of the dark windows.
- **Fence ends:** none on a temple path.
- Frame rate, draw calls and triangles on the bridge's middle, day and night, looking along it.

## Finish
- Screenshots in `Assets/Previews/2026-12-23_map-M6a/`: the bridge from the shore by day and by night, driving on it, one end; a shop street at noon and at night.
- File → Save. Entry in `Assets/PROGRESS_ASSETS.md`, commit, push to `map-v2`. Report time, counts, checks and drives.

## For later, not now
- **The docks** are next: `Docs/NEXT_DOCKS.md` is ready. Start it when this step is saved and pushed.
- The parking set, real trees in the parks, player homes.

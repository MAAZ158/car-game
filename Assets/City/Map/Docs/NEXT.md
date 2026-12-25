# NEXT: N4: the elevated railway and the train. About 30 minutes

Written by the owner's map Claude, 25 Dec 2026. The owner approved the plan (`Assets/Previews/2026-12-25_railway-plan/Railway_plan.jpg`): one station, the train is scenery, **and the four buildings on the bend may be deleted** (Shin_Hotel (2699, 1632), Shin_NeonCorner (2694, 1686), Shin_NeonShops (2654, 1698) and (2684, 1594)). **The phone test of N1 to N3 was smooth, nothing to fix: please log that.**

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; Rojo with `servePlaceIds`; branch `map-v2`, pull first; `src/` untouched; don't publish. Ask whether the last work was saved. Back up `City` without terrain: `2026-12-25_N4_before.rbxm`. Terrain is not changed. Delete nothing but the four buildings and the street lamps the script lists.

## Steps
1. `Data/shinbaya_rail.json` as text into `ServerStorage.MapV2Data.ShinbayaRail`. Update `MapV2Data.Shinbaya1..n` from `Data/shinbaya_buildings.json` (four buildings fewer). `BuildShinbaya` is **not** run again.
2. Make a `Script` with `RunContext = Client` named `RailTrain` in a folder `ReplicatedStorage.Railway`; its source is `Tools/RailTrain.client.luau`.
3. Run `Tools/BuildRailway.luau`. In my test on the height data: 95 deck pieces, 321 plain parts, 47 supports, tallest pillar 25.6; in the place also 4 buildings out and up to about 13 street lamps out. Both scripts compile; **the train script has never run**, so read it first.
4. Run `BuildShinbayaPlaces.luau` again, so no wall or roof piece hangs where a building stood.

## Checks (only these)
- The blocked list. Signs and bracket lamps that touch the deck: move or shorten, tell me which. A building or a pillar of the ring road: stop and tell me.
- **Station:** the open side of the four platforms looks at the track, stairs reach the ground, a player walks up. If they look the wrong way, turn them by 180° in the script. Close gaps between the platforms of more than 1 with a plain slab. Ground where the four buildings stood: paved or plain, no hole, no leftover foundation.
- **Train,** ride along with the camera for one whole trip there and back: wheels on the rails, no wall or platform touched on the bend (0.6 free by my calculation), stops with its middle at the station, both ends stop before the wall, red lamps only at the back, no jump when it turns round. The same place on two clients. Neon on at night.
- Under the ring road (about 2,700 along the line): masts and train free of the deck above.
- **Cars:** Kaze at 60 through the north street and both sides of the south avenue under the whole line: no pillar in a lane; junctions free.
- Flicker on the bend where deck pieces overlap.
- Frame rate at night, level 3 and 21, 5 s: north street, station with the train in it. More than 5 under the values before: switch off shadows of the deck pieces first.

## Finish
Pictures in `Assets/Previews/2026-12-25_railway/`: station with train by night, north street from a car, south avenue, the bend from above, under the ring road. File → Save (ask the owner). Entry in `Assets/PROGRESS_ASSETS.md`, one line in `MAP_WORKFLOW.md`, commit, push. Report. Then a phone test as last time: `TestSave` on, publish CarGame_MapV2 only, `TestSave` off again, save.

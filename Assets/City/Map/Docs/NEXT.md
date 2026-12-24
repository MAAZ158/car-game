# NEXT: D4: garage beside the test dealership (about 20 minutes), then a plan for the game code

Written by the owner's map Claude, 24 Dec 2026, after D3 (`59bf313`, excellent, thank you for the sign values). **Two parts. Part A builds, part B only writes a plan: no code.** Finish, push and report part A before you start part B.

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; Rojo with `servePlaceIds`; branch `map-v2`, **pull first**, fetch `props`; `src/` untouched; don't publish. Ask whether D3 was saved, then back up `DealRoom`: `G:\roblox games\car-game-backups\2026-12-24_D4_before.rbxm`.

# Part A: the garage
## What changes in `BuildDealRoom.luau` (done, please run it as it is)
- `Deal_Garage` at plot x 34, z -34.5, floor on the plot. **No turning or mirroring:** the model's -x is the left side seen from the street, and so is the plot's +x after the import. Expected: glass room x 42 to 48, workbench x 20 to 23, free lane x 22.6 to 41.5.
- Four driveway slabs with dark joints, no collision.
- **The terminal moves out:** at its old place (x 19 to 20, z -47 to -45) it would stand in the workbench. A stand-in now hangs on the garage's outside wall towards the driveway (x 17.5 to 18, z -43 to -41), 8 in front of `PlayerSpawn`.
- The roof sign of `Deal_Ext_Neon` with your values (0.94, 0.66 / 0.03, 0.035), only for this style.

## Steps
1. Add `Deal_Garage` to `ImportDealKit.luau` (own sheet with metal map, glass picture) and import it. Values from `Export/studio.json` (`906eca2`): `Body` precise, `Bench` and `Glass` box, all others no collision; `CanQuery` off on `Interior`, `Metal`, `Lamps`, `Details`.
   **The lamp does not come with the FBX:** make it, one PointLight in `Lamps`, range 26, brightness 0.5, colour 255, 196, 128, no shadows.
2. Run `BuildDealRoom.luau`. Expected: 42 models, 8 show cars, missing: nothing.

## Checks (only these)
- Compare with `Assets/Previews/2026-12-24_deal-garage-room-plan/`.
- **Sides** from the street: glass room left, workbench right. If not: STOP, tell me the measured positions.
- **Cars** (playtest): find the widest and the longest car in `CarModels` and name them with their sizes. Those two and the Kaze: in forwards, out backwards, in backwards, out forwards, at walking pace and once at 40. Nothing touched, no invisible wall, no jolt on the slabs or at the sill, roof clear of the opening (11.2 high).
- Park at the old `GarageSpawn` (30, -34): clearance to bench, glass and back wall.
- On foot all round the car and round the garage.
- `PointLight` there with 26 and 0.5; glass see-through from both sides; warm at night, not glaring, by day not black. If it glares: 0.3, once.
- Roof sign: one line inside its frame.
- Frame rate at night, level 3 and 21, 5 s, from the street with both buildings in view.

## Finish
Screenshots in `Assets/Previews/2026-12-24_deal-garage-room/`: garage from the front by night and day, both buildings, inside, terminal side, widest car inside. File → Save (ask the owner). Entry in `Assets/PROGRESS_ASSETS.md`, commit, push to `map-v2`. Report.

# Part B: plan the game code, don't build it
Read `Assets/City/Map/Docs/DEALERSHIP_CODE_BRIEF.md` and do exactly that: one plan document, no change in `src/`, no change in any place.

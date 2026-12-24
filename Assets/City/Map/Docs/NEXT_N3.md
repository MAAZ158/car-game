# N3: fill the lanes and courtyards of Shinbaya. About 25 minutes

Written by the owner's map Claude, 25 Dec 2026. **Only after N1 and N2.** Plan: `Assets/Previews/2026-12-25_shinbaya-places-plan/`.

## Rules
As in N2. Back up `City` without terrain first: `2026-12-25_N3_before.rbxm`. Terrain is not changed.

## Steps
1. `Data/shinbaya_places.json` as text into `ServerStorage.MapV2Data.ShinbayaPlaces`.
2. Run `Tools/BuildShinbayaPlaces.luau`. In my test: about 980 models, 108 plain parts, 11 lights of its own (plus those of the lamps and carts); 154 wall spots, 172 roofs, 0 blocked. A model missing from the kit is left out and listed. A rerun replaces everything.
3. Read the list of blocked places. Big ones (garage, courts, store, drive) are placed all the same and listed: look at each one. If it is a pillar of the elevated road, stop and tell me; I move the building.

## Checks (only these)
- **Garage:** in from the street and out again, widest car; no kerb at either end of the drive; the drive passes under the elevated road.
- **Drift yard** at 80: tyre walls stop the car, nothing stands in the lane. The two barrels in the lane are soft.
- Night market and L57 at 45: carts, lamps and machines leave the lane free.
- Courts and store: walk in from the front without a step.
- **Walls and roofs:** look at 10 of each. Floating or sunk because the building's collision is a plain box: find the offset per building model and correct it in the script. If one building model can't be corrected, leave it out.
- Nothing plain white at night. Lamps soft and warm.
- Frame rate at night, level 3 and 21, 5 s: city centre courtyard, night market, L57. If the night market is under the usual, keep only one real light per cart, then every second lamp.

## Finish
Pictures by night in `Assets/Previews/2026-12-25_shinbaya-places/`: city centre, market, drift yard, garden, garage, court, one lane, from above. File → Save. Entry in `Assets/PROGRESS_ASSETS.md`, one line in `MAP_WORKFLOW.md`, commit, push. Report. Afterwards a phone test.

## Left out on purpose
Not finished as models: graffiti, newsstand, road signs, bicycles, post box, planters. Next from me: N4, the railway and the train.

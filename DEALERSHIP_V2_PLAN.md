# The new dealerships: plan

24 December 2026. **Plan only: no code written, no place changed.** Nothing starts before the owner says yes.

# Page 1: for the owner

**What players will notice**
- Every dealership looks like the test room: glass front, round reception, sofas, cars on low platforms. The inside is the same everywhere, the outside fits the district.
- Upper floors appear when they are bought. One escalator goes up and one goes down; the old stairs go.
- The new garage stands beside it. The garage terminal, with the contracts, hangs outside on its wall.
- Free dealerships stand dark and closed until a player gets one.
- The colour shop stays where it is and as it is. Its new look comes later.

**Players who already own something**
- They keep all cars, floors, displays, staff, colours and money. Cars on show stay on the same display number; only its place in the room changes.
- Nothing has to be bought again, and no price changes.

**The steps**

The times are my working time, tests included. Your own look at each step comes on top.

| # | Step | Time | What you can test afterwards |
|---|---|---|---|
| 1 | Bring the code together: start-up fix, and the Kaze RS if you say yes | 10 min | The game starts, you can drive the Kaze |
| 2 | Import the outsides that are still missing, and the second escalator | 20 min | Pictures of every style |
| 3 | New buildings and garages on all 36 plots, with a switch between old and new | 30 min | Join, get a dealership, take out and store a car |
| 4 | Cars on the platforms | 20 min | Show, sell and buy a car |
| 5 | Upper floors and escalators | 30 min | Buy floors, ride up and down |
| 6 | Reception and staff | 25 min | A second player is led to a car |
| 7 | Full test: many dealerships, phone, guide texts | 25 min | Your walk on the phone |

Everything happens in CarGame_MapV2. The test room on plot 28 becomes a normal dealership in step 3. The normal game is a separate step later, only with your yes.

**What could go wrong**
- **Phones:** 30 full dealerships ran at 60 frames per second on this PC. A phone is not measured yet, so step 7 can still bring changes.
- **Cars in the showroom:** the new door is wide enough for a car. I'll block it for cars only.
- **Going back:** one switch brings the old dealerships back, and nobody loses anything. The Kaze is the one exception, see decision 4.

**Your decisions**

| # | Question | My recommendation |
|---|---|---|
| 1 | The reception desk is in every new dealership. What does "Hire staff" still buy? | The desk is always there; the six staff come when bought. Same price as now |
| 2 | How does a display look that isn't bought yet? | The platform stands there empty with a small "Locked" sign, so the room never looks bare |
| 3 | What stands on the roof sign? | The player's display name in capitals, for example "ALEX". It's short enough to read from the street |
| 4 | Shall the Kaze RS replace the Bolt Mini here too? The Bolt Mini has no car model in this map any more. Saved Bolt Minis become Kazes, and that can't simply be undone | Yes |
| 5 | How many players per server? There are 36 plots, but the map place is set to 60 players. Number 37 would get no dealership | 30 |

---

# Page 2 onwards: for the map Claude and for building

Checked against `map-v2` at `36d28b9`, and against the place by reading only. "Measured" means a running playtest that was thrown away afterwards.

## Found in the code: these break if the room is simply swapped

1. **`DisplaySpot1` is the origin of everything.** `FloorService.Build` and `Clear`, `StaffService.Build` and `ShopService.Build` work out the plot frame as `spot1.CFrame * CFrame.new(43, -0.5, 32)`. Moving display 1 moves floors, staff and colour shop. Fix first: one `DealershipService.GetPlotBase(player)` from the marker.
2. **`GarageHeader` is a start signal.** `UpgradeService.Start` builds floors, staff, shop and signs only once `GetPlotPart(p, "GarageHeader")` exists. The new garage has none, so nothing would be built.
3. **No free spot beside the new garage.** `DealershipService.isFree` uses `GetPartBoundsInBox`, which sees the bounding box of a mesh. The garage and the outside each count as one solid block. I ran the same search on plot 28: the 15 nearest spots, up to 36 studs away, are all blocked. The search goes on up to about 80 studs, so a moved car would land on somebody else's ground, or back in the bay if nothing is free. Fix: fixed spots in front of the garage and on the driveway, tested with `GetPartsInPart`.
4. **Room limits are typed in.** `StaffService.Start` puts staff back at the desk when z > -8, and `FloorService.Clear` looks for visitors only up to z -8 and drops them at (-8, -4). The new room ends at z 30, and (-8, -4) is now inside it.
5. **The entrance is 9 wide, the cars 7.2 to 7.7.** The old bollards disappear with the old back entrance.
6. **Plot ids are texts here** (`D28`). `DevPanelService` and `GetPlotSpawn` expect numbers, so "teleport to my plot" in the developer panel fails in this map.

## 1. Who builds what, when

**The server builds everything from `ServerStorage.DealKit`; the place keeps its old dealerships.** At start, with the switch on "new", the old models and the street signs with their poles go to `ServerStorage`, and 36 shells are built at the top of `DealershipService.Init`, before it collects the plots (the order of the services is not fixed, so no other service can do it). That makes the switch one line, and no plot has to be edited by hand.

| Built | When | Parts, without cars |
|---|---|---|
| Shell: outside V1, roof piece, floor, walls, glass, closed ceiling, paving, garage, terminal, markers; door closed, lamps off | Always, 36 times | about 50 (estimate; the old one has 23) |
| Ground floor interior | Plot claimed | about 100 more |
| Each upper floor with its pair of escalators | Bought | about 140 |
| **Full dealership, four floors** | | **574 (measured, without the drawn steps)** |
| 16 show cars | On show | 779 now, about 300 when slimmed |

- **Show cars are too heavy today.** `VehicleService.BuildDisplay` removes only the scripts. A box car keeps 46 parts, of which 16 are visible, plus springs, hinges and the complete touch controls of the chassis. Slimming means: remove invisible parts (except the primary part), constraints, values and GUI, after the car has been placed.
- **Measured with 31 full dealerships** (all in the neon style, night, this PC, Studio in front; Studio stops at 60):

| | Before | 31 full, cars as today | 31 full, cars slimmed |
|---|---|---|---|
| Parts on the server | 173,981 | 214,560 | 199,618 |
| All objects in `workspace`, server | 191,116 | 403,624 | 238,890 |
| All objects in `workspace`, client | 99,193 | 237,462 | 109,946 |
| Studio memory, server and client together | 5,050 MB | 6,110 MB | 5,980 MB, see below |
| Street view, level 3 / 21 | 60 / 60 fps | 60 / 60 fps | not measured |
| Draw calls in the street, level 3 / 21 | 278 / 501 | 292 / 573 | not measured |

- Building all 31 took 3.5 seconds, cars included.
- **Limits of this test:** the slimmed memory value was read right after deleting, so it probably still holds freed memory. The copies were not `Atomic` as real display cars are, so the client column is likely too high. The other styles bring their own textures. Phone, network and joining time are not measured.
- Lamps: 44 in the test room with two floors, none with shadows. They exist only on owned plots.

## 2. Buying floors

- Floor tops stay 0, 19, 33 and 47 (`FloorService.Top`), measured from the new ground floor, which is 0.3 above the plot.
- The roof piece V3 and the plain roof move to 19, 33, 47 or 61. The slab above the highest floor is closed. Buying a floor replaces it with the one that has the opening (x -33 to -19, z 2 to 20).
- Escalators: `Deal_Escalator_V1` from floor 1 to 2, `V2` (rise 14) for the others. They stand above each other in the same lanes, with about 14 studs between two treads at the tightest point.
- Upper floors as in the test room: four platforms, the left lounge, the ceiling ring, panels V2.
- **Blossom garden:** as long as floor 2 is not bought, the area x -33 to -19, z -10 to 23 stays reserved on the ground floor. The statue at z 22.8 stays. The model comes later through a named slot in the kit, and buying floor 2 removes it.
- Missing in the kit: Lodge, Barn, City, Harbour (three pieces each) and `Deal_Escalator_V2`.

## 3. Display cars

`DisplaySpotN` keeps its name and meaning. The save stores display number to car, so nothing in it changes.

| Display on each floor | Position x, z | Car looks to |
|---|---|---|
| 1st | -11, -42 | -x |
| 2nd | -41, -42 | +x |
| 3rd | -7.4, 18 | street |
| 4th | -44.6, 18 | street |

- Free displays 1 and 2 are the front pair, seen from the street. Floor n uses 4(n-1)+1 to 4n, as before.
- The spots sit 1.0 above the floor. `onGround` casts from 10 above the spot, which stays below every ceiling, so the wheels land on the platform.
- **Lock signs:** `UpgradeService.Signs` writes on `DisplayPadN`. The new pad is a thin plate on the platform with that name.
- **Labels through glass:** `LabelSightController` passes parts with the attribute `SeeThrough`. All new glass needs it, railings included.
- **Buying:** the prompt reaches 12 and the server allows 15 studs. The platform is 18 x 10, so both work from its edge. No change in `ListingService`.
- **Stealing:** shown cars can't be stolen today, and that stays.
- **Cars stay outside:** an invisible wall in the doorway in its own collision group, which only the car groups touch.

## 4. Escalators

- **Carrying as today:** anchored treads with `AssemblyLinearVelocity`, now one up (x -22.3) and one down (x -29.7), each with a flat plate at both ends. Positions from the test room.
- **Look:** `EscalatorController` draws dark step blocks on the client instead of cyan lines and moves them, only within `AnimateRange`. That saves 38 server parts per pair.
- **Owner leaves with visitors upstairs:** `FloorService.Clear` first gets them off the sofas, then puts them on the pavement at (-26, -57), then removes the floors. It covers the whole new room.

## 5. Staff

- `StaffService` keeps its rules (six staff, one per visitor, only with visitors nearby). New are desk, places and trails.
- **Places:** four inside the desk around (-26, -27), two at the entrance at (-31, -46) and (-21, -46). The prompt sits on the front of the round desk.
- **Trail:** out of the open back of the desk, round the art wall, to the escalator foot at z -10. At the top (z 23) along x -16 beside the railing to the front, and there to the car or the next escalator.
- They come back with the down escalator.
- The trail points become one table per floor instead of the fixed `CORRIDOR`, `FOOT`, `HEAD` and `PAD_X`.
- Old desk, office and back entrance go. The sofas get the `Seat` parts from the test room.

## 6. Garage

- `GarageZone` (x 19 to 41, z -50 to -20) and `GarageSpawn` (30, -34) stay.
- **Storing works wherever a car can stand.** The seat decides. Between bench and glass the seat of a 7.7 wide car can only be between about x 26 and 38, which lies fully inside the zone.
- `GarageTerminal` moves to x 17.5 to 18, z -43 to -41. Both prompts are created on that part, so they come along. All range checks measure from the zone's middle (40 allowed, about 18 needed).
- The text "GARAGE · n CARS" moves to the band above the opening, on a thin plate named `GarageHeader`. This also solves finding 2.
- Spots for moved cars: finding 3.

## 7. Colour shop

- It stays at x 5 to 50, z 0 to 40. Only its origin changes (finding 1).
- Free way past the garage: from the paving (x 2.6) to the terminal (x 17.5), 14.9 wide. Behind the garage there are 19 studs up to the shop front, and the shop door spans x 6 to 30.
- The turn into the shop door is not driven yet. Step 3 tests it with the widest and the longest car, in and out.

## 8. Outside by district

Read from the 36 markers in the place:

| Style | District attribute | Plots |
|---|---|---|
| Neon | Shinbaya | 6 |
| Japanese | Kirigaoka 5, Bamboo 2, Hanazono 1, Hanamori 1 | 9 |
| Lodge | Forest | 7 |
| Barn | Farmland 4, Outskirts 3 | 7 |
| City | Midtown 2, Ginmon 1, Kita 1 | 4 |
| Harbour | TekkoYard 2, Docks 1 | 3 |

- `Deal_Ext_Harbour` is finished on `props` (`b209aa9`); the brief still says it is not.
- An unknown district falls back to City, with a warning.
- **Roof sign:** `Player.DisplayName`, which Roblox has already filtered. A name typed by the player would need `TextService:FilterStringAsync`; that is not planned.
- The text area depends on the style, because some `Sign` parts are higher than their panel. One table with size and position per style, checked in step 2.
- The 36 street signs and 72 poles leave at start when the switch is on.

## 9. Which code line

- `main` is fully contained in `map-v2`. Start: new branch **`dealership-v2` from `map-v2`**.
- Merge `controllers-startup` (one file, no conflict), then `car-kaze-rs` (conflict only in `PROGRESS.md`). Both were tried without changing anything.
- **Why the Kaze first:** the catalog on `map-v2` still offers the Bolt Mini as a starter car, but `CarModels` in this place has only the Kaze RS. That matches the log line "no model for car BoltMini".
- `cars` changes nothing in `src/`. It is not needed and stays separate.
- `dealership-v2` goes back into `map-v2` after the owner's test. `main` comes later.

## 10. Safety

- **Saved data:** no new field and no changed field. `Upgrades`, `Showroom` and `Colours` are read as they are, so old and new code read the same save in both directions.
- **Exception, the Kaze:** `RemapRetired` renames Bolt Mini to Kaze RS on load. Code without the Kaze keeps such a car in the save but can't spawn it. Way back: keep the Kaze in the catalog.
- **Switch:** `Config.Dealership.New`, `false` until the owner has tested. If `DealKit` is missing, the server warns and uses the old ones. The live place has no kit from this work, so it would stay old even by mistake.
- Studio tests use their own store (`PlayerData_Studio`).
- 118121598057756 is not touched. Rojo runs only with `servePlaceIds` set to 101347881120570.
- Backup before steps 2 and 3. Step 3 runs `RESTORE = true` once, so that plot 28 gets its tag and old dealership back.

## Files

| File | Change | Step |
|---|---|---|
| `DealershipKit.luau` (new, server) | Builds shell, interior and floors from the kit | 3, 5 |
| `Config.luau` | Switch, style per district | 3 |
| `DealershipService.luau` | `GetPlotBase`, building before `Init`, free spots, plot ids | 3 |
| `UpgradeService.luau` | Start signal, garage sign, lock signs | 3, 4 |
| `ShopService.luau` | Origin only | 3 |
| `DevPanelService.luau` | Plot ids as texts | 3 |
| `VehicleService.luau` | Slim display cars, group for the doorway | 4 |
| `FloorService.luau`, `EscalatorController.luau` | New floors, steps, visitors out | 5 |
| `StaffService.luau` | Desk, places, trails | 6 |
| `Guides.luau`, `PatchNotes.luau` | "Take the stairs" is no longer true; update note | 7 |
| `ImportDealKit.luau` | Thirteen missing models | 2 |

The old building code stays until the switch is no longer needed.

## Tests per step

1. Start without errors; pick each starter car and drive it; an old Bolt Mini save loads as a Kaze.
2. Every style stacked with one and four floors: no gaps, sign text inside its frame, day and night.
3. All 36 plots built, right style, nothing floating; join, leave, join again; take out and store; contract from the new terminal; a second car in the bay is moved away; colour shop in and out; **switch to old and back**.
4. All 16 displays: show, take off, sell, buy with a second player; lock signs; labels through the glass; a car can't get through the door.
5. Buy floors 2 to 4 one after the other; 50 rides up and down, also against the direction; owner leaves while visitors stand, ride and sit upstairs.
6. Staff to every one of the 16 displays and back; seven visitors, the seventh waits; visitor leaves on the way.
7. 30 full dealerships in mixed styles with slim cars: memory, frame rate, joining time; phone; regression of stealing, chase, contracts and sales.

## Old decisions from `PHASE9_PLAN.md` that change

| Old | New |
|---|---|
| Answer 7: escalators only up, stairs down | One up, one down, no stairs |
| B and §3: four displays in one row, floors 50 x 40 | Two at the front, two at the back, room 52 x 80 |
| §3: bollards at the back entrance | Entrance at the front, blocked for cars only |
| C and §4: desk is part of "Hire staff" | Desk always there (decision 1) |
| §4: desk at the right wall | Round reception in the middle |
| §10: 20 plots | 36 plots, up to 30 players |

All other decisions stay, among them prices, buying order, locked show cars and no stealing from displays.

## What I could not find out

- How it runs on a phone, and how long joining takes with 30 full dealerships.
- The player limit of the published game. 60 is what the map place reports in Studio.
- Whether players of the live game already have a Kaze in their save.
- Sizes of the new cars on `cars`. Nobody has checked them against the lane and the platforms.

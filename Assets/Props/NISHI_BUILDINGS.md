# Nishi: models for the car culture district

Written by the owner's map Claude, 27 Dec 2026. The owner approved the plan (`Nishi_plan.jpg` on `map-v2`, `Assets/Previews/2026-12-27_nishi-plan/`): **its simple shapes show what stands where, not the look.** One picture per model; the picture decides the look, this list decides size, parts and limits. Where they differ, the list wins. Pictures stay in `_Inbox/`. One model per run.

## Style, the same for all
- An ordinary, lived-in part of Tokyo with small workshops, homes and old apartment blocks beside a river. Everyday buildings, a little worn, friendly; not a factory (that is Tekko Yard), not premium (Ginmon), no neon towers (Shinbaya).
- Corrugated steel sheet, faded paint, plaster, tiles, concrete; colours rust red, teal, ochre, grey-green, cream. Roller doors, awnings, pipes, wall units, small signs.
- **At night soft and warm:** open workshop doors, windows, a lamp over the door. No harsh white, no neon colours.
- No lettering, logos, real companies or copies of real buildings. Signs are blank.
- One shared `Nishi_Sheet` for all (steel sheet in five colours, plaster, tiles, concrete, roller door, windows lit and dark, blank signs), with emissive. Make it with the first model.

## Rooms
**Real furnished rooms only where the table says "real room".** Everywhere else lit windows in the sheet. This wins over the rule in `/building`.

## Models. Metres, front -Y, pivot foot in the middle of the footprint, flat foot
### First batch: used most
| # | Name | Wide x deep x high | Triangles at most | Used about | Notes |
|---|---|---|---|---|---|
| 1 ✔ | `Nishi_Garage` | 12.60 x 9.80 x 6.72 | 4,500 | 20 | **real room:** tuning garage, two open doors 4.20 wide, 3.64 high in the front, free floor for one car behind each door, car lift, tool wall, engine on a stand, tyres. Corrugated walls, flat gable roof. Three colour maps: rust red, teal, ochre. Second design: `Nishi_Garage_B`, with the shared `Nishi_Sheet` |
| 2 ✔ | `Nishi_Factory` | 16.80 x 8.40 x 8.12 | 1,800 | 25 | small two-storey workshop, closed roller door, office windows above, outside stairs at one end, wall units, pipe. Three colour maps: grey, grey-green, cream |
| 3 ✔ | `Nishi_House` | 6.16 x 8.96 x 9.24 | 1,200 | 45 | narrow three-floor Tokyo house, garage space for one small car at the bottom, balcony, wall unit. `_V2` other front, same size. Three colour maps: cream, grey, brown |
| 4 ✔ | `Nishi_Danchi` | 47.60 x 9.80 x 16.80 | 5,000 | 4 | long old apartment block, five floors, balconies along the whole front (some with laundry, plants), three stairwells at the back, water tanks on the roof |

### Second batch: special places, once or twice each
| # | Name | Wide x deep x high | Triangles at most | Used | Notes |
|---|---|---|---|---|---|
| 5 ✔ | `Nishi_CarWash` | 11.76 x 33.60 x 7.00 | 5,000 | 1 | **Cars drive through along Y.** Openings at both ends 6.16 wide, 4.48 high. **Free inside, the whole length: 6.16 wide, 4.48 high, no floor.** At the sides between the opening and the walls: big upright brushes, water pipes, soft light arches (their feet outside the free space) |
| 6 ✔ | `Nishi_PartsMall` | 42.00 x 23.52 x 7.84 | 7,000 | 1 | **real room, front half only:** car parts store with rims, tyres and shelves behind a long glass front. **The roof is a parking deck at 6.44, flat and free, solid;** wall round it 1.40 high with one gap 8.40 wide in the **left** side (seen from the front), for the round ramp that the map script builds. No things on the deck |
| 7 ✔ | `Nishi_TyreShop` | 15.40 x 9.80 x 6.16 | 4,500 | 3 | **real room:** wide open front, tyre racks inside and outside, two car bays free, big awning |
| 8 ✔ | `Nishi_Bowling` | 36.40 x 25.20 x 14.00 | 8,000 | 1 | 1970s bowling and arcade hall, 9.80 high without the sign; a big plain bowling pin on the roof. **Real room at the front:** lobby with counter and arcade machines (blank screens), behind it six lanes |
| 9 ✔ | `Nishi_ParkingTower` | 9.52 x 9.52 x 30.80 | 2,500 | 3 | slim automatic parking tower, one car door at the foot, a narrow glass strip over the whole height with invented cars on platforms behind it, warm light |
| 10 ✔ | `Nishi_UsedCars` | 14.56 x 8.40 x 5.60 | 4,000 | 1 | **real room:** low office of a used car lot, glass front, desk, sofa, key board; wide flat roof edge with a blank lit band |

### Small things, with `/quick`
| # | Name | Wide x deep x high | Triangles at most | Used | Notes |
|---|---|---|---|---|---|
| 11 ✔ | `Nishi_FoodTruck` | 5.88 x 2.24 x 3.08 | 2,000 | 6 | boxy food truck, open hatch with counter and awning on the long side (front -Y), warm light inside. Three colour maps: red, yellow, blue. Invented model |
| 12 ✔ | `Nishi_StartLights` | 0.84 x 0.84 x 3.64 | 500 | 1 | drag race start light pole: two rows of round lamps, the same from both sides. Part names `Amber`, `Green`, `Red` for the lamps, so that a script can switch them |
| 13 ✔ | `Nishi_Playground` | 9.80 x 7.00 x 3.64 | 2,500 | 2 | slide tower, two swings, a round climbing dome, on no floor |

- **All sides are seen;** most models are repeated and turned: no single eye-catching detail that gives a copy away.

## Already finished, will be used again
`Kiri_ModernHouse`, `Kiri_Apartment`, `Kiri_CornerStore`, `Kiri_Shop`, `Kiri_TempleHall` and `Kiri_Torii` (shrine), `Tekko_Workshop`, `Petrol_Station`, `Cart_*`, `Kiri_VendingMachine`, `Kiri_PowerPole`, `Race_TyreWall`, `Street_*`, bushes, trees. **Don't build these again.**

## Parts
`Body` (collision: precise for 1, 5, 6, 7, 8, 10, 13; box for 3, 9, 11, 12; hull for 2, 4), `Rooms` (no collision) where it says real room, `Lamps` (Neon 255, 200, 125, no collision).

River, bridges, streets, park paths, pond, drag strip, car parks, fences, vegetable plots and the round ramp are built by the map script.

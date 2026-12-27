# Kita: models for the lantern hill

Written by the owner's map Claude, 27 Dec 2026. The owner approved the plan (`Kita_plan.jpg` and `Kita_at_dusk.jpg` on `map-v2`, `Assets/Previews/2026-12-27_kita-plan/`): **their simple shapes show what stands where, not the look.** One picture per model; the picture decides the look, this list decides size, parts and limits. Where they differ, the list wins. Pictures stay in `_Inbox/`. One model per run. This is the last district and the owner wants it to look amazing.

## Style, the same for all
- An old quarter on a hill: stone lanes, stairs, wooden houses, small bars, a big inn. Cosy, a little old, well cared for.
- Dark brown wood, cream plaster, blue-grey tiled roofs with wide eaves, wooden lattice, paper windows, grey stone foundations. Red only for gates, the inn and the fire tower.
- **At night warm lantern light,** windows amber. No harsh white. **Neon only on the arcade, nowhere else.**
- No lettering, logos, real companies, copies of real buildings or of buildings from films and games. Signs and lanterns are blank.
- One shared `Kita_Sheet` for all (two woods, cream plaster, roof tiles, lattice, paper windows lit and dark, stone, brick, red paint), with emissive. Make it with the first model.

## Rooms
**Real furnished rooms only where the table says "real room".** Everywhere else lit windows in the sheet. This wins over the rule in `/building`. Doors of real rooms are open, at least 1.40 wide and 2.52 high, floor at most 0.28 above the foot.

## Models. Metres, front -Y, pivot foot in the middle of the footprint, flat foot
Sizes include the eaves. The stone walls that level the ground under a house are built by the map script.

### First batch: used most
| # | Name | Wide x deep x high | Triangles at most | Used about | Notes |
|---|---|---|---|---|---|
| 1 ✔ | `Kita_House` | 7.28 x 8.96 x 7.28 | 1,200 | 60 | two-storey wooden town house, lattice front, small tiled roof over the ground floor, main gable roof. `_V2` other front, same size. Three colour maps: dark wood, honey wood, cream plaster |
| 2 ✔ | `Kita_HillHouse` | 8.40 x 8.40 x 9.52 | 1,500 | 35 | slope house: stone ground floor with a small garage door and an outside stair up to the house door, above it two light floors of wood and plaster with a wooden balcony. Two colour maps |
| 3 ✔ | `Kita_Bar` | 4.76 x 5.88 x 6.16 | 2,500 | 16 | **real room downstairs:** tiny bar, counter with five stools, bottle shelf, warm lamp; sliding door open, short cloth curtain above it, one round red lantern. `_V2` other front, same size. Two colour maps |

### Second batch: special places, once each
| # | Name | Wide x deep x high | Triangles at most | Notes |
|---|---|---|---|---|
| 4 ✔ | `Kita_Inn` | 17.36 x 15.12 x 23.24 | 10,000 | **landmark:** old inn of five wooden floors, each smaller than the one below, a balcony with red rail and a tiled eave round every floor, rows of lanterns, every window lit. Own invented design. **Real room on the ground floor:** lobby with desk, stairs, low seats. Seen from all sides |
| 5 ✔ | `Kita_Arcade` | 16.80 x 14.00 x 14.56 | 9,000 | **Changed by the owner, 27 Dec: a normal arcade on the main street, not hidden any more.** Own invented design: old three-storey timber house turned into a retro arcade. The whole ground floor is open to the street, front and **left side (corner building, seen from the front)**; pink and cyan light tubes along beams and eaves, a big arcade joystick with a glowing red ball on the roof, 11.20 high without it. **Real room downstairs:** two rows of arcade machines with blank coloured screens, two racing seats, claw machines beside the entrance, counter, drinks machine, paths at least 1.96 wide. Upper floors: big windows in the sheet with coloured light and machine outlines. Back plain |
| 6 ✔ | `Kita_Salon` | 9.52 x 7.84 x 6.16 | 4,500 | **real room:** cosy hair salon in an old wooden house, wide window front, three chairs with round mirrors, wash basin, small sofa, plants, warm bulbs, pale pink and wood |
| 7 ✔ | `Kita_FireTower` | 7.28 x 7.28 x 26.04 | 3,000 | old red wooden fire watch tower on four slightly leaning legs, crossed braces, closed lantern room with lit windows, tiled roof. **Can be climbed:** stairs inside the legs, at least 1.40 wide, steps at most 0.28 high, with landings; platform at 19.60 with a rail 1.12 high |
| 8 ✔ | `Kita_BathHouse` | 16.24 x 16.80 x 21.00 | 7,000 | old public bath, 9.52 high without the chimney; curved gable over the entrance, blue-grey tiles, tall slim brick chimney at the back right. **Real room:** entrance with shoe lockers, behind it one large tiled bath with a painted hill on the wall |
| 9 ✔ | `Kita_MusicHall` | 23.52 x 21.28 x 10.08 | 8,000 | live music hall in an old brick and wood storehouse, blank poster frames, canopy with bulbs. **Real room:** low stage with drums, speakers and warm spotlights, open floor, bar at the side |
| 10 ✔ | `Kita_TeaHouse` | 11.76 x 8.40 x 5.04 | 3,500 | low tea house at a pond, wooden veranda all round, open paper doors. **Real room:** straw mats, low tables, cushions, hanging lamp |

### Small things, with `/quick`
| # | Name | Wide x deep x high | Triangles at most | Used about | Notes |
|---|---|---|---|---|---|
| 11 ✔ | `Kita_TunnelGate` | 12.32 x 1.68 x 8.40 | 1,000 | 2 | front of an old brick road tunnel, stone arch, two lanterns. **Opening free: 7.84 wide, at least 4.48 high at the sides and 5.32 in the middle.** No floor |
| 12 ✔ | `Kita_LanternPost` | 0.70 x 0.70 x 2.66 | 150 | 250 | short dark wooden post with a square paper lantern under a tiny roof. Very light, it is used most of all |
| 13 ✔ | `Kita_RedBridge` | 3.36 x 11.20 x 2.80 | 1,000 | 1 | red arched garden bridge, walked along Y, path 2.24 wide, 1.40 high in the middle, smooth |

- **All sides are seen;** 1, 2 and 3 are repeated and turned: no single eye-catching detail that gives a copy away.

## Already finished, will be used again
`Kiri_ModernHouse`, `Kiri_RowHouse`, `Kiri_OldHouse`, `Kiri_Shop`, `Kiri_CornerStore`, `Kiri_Apartment`, `Kiri_TempleHall`, `Kiri_Torii`, `Kiri_Lantern_Chochin`, `Kiri_Lamp_Shrine`, `Kiri_Lamp_DoubleArm`, `Kiri_VendingMachine`, `Cart_*`, `Street_Bench_Wood`, `Road_CurveMirror`, bamboo, maple, pine, `Sakura_Tree_B` (plum garden), bushes, rocks. **Don't build these again.**

## Parts
`Body` (collision: precise for 3 to 11 and 13; box for 1, 2, 12), `Rooms` (no collision) where it says real room, `Lamps` (Neon 255, 190, 110, no collision). `Kita_Arcade` also `Neon_Pink`, `Neon_Cyan` and `Neon_Red` (Neon, no collision).

Hill, roads, stairs, tunnel tube, walls, ponds, lookout car park and strings of lanterns are built by the map script.

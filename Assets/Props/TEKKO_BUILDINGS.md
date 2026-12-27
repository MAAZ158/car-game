# Tekko Yard: models for the industrial district

Written by the owner's map Claude, 26 Dec 2026. The owner approved the plan (`Tekko_Yard_plan.jpg` on `map-v2`, `Assets/Previews/2026-12-26_tekko-yard-plan/`): **its simple shapes show what stands where, not the look.** One picture per model; the picture decides the look, this list decides size, parts and limits. Where they differ, the list wins. Pictures stay in `_Inbox/`. One model per run.

**26 Dec, later: the owner wants the district much bigger.** It now fills the whole south-west corner of the map, from beyond the west highway down to the sand; models repeat. No size below changed, only how often some models are used.

## Style, the same for all
- A working factory at night, after real Japanese factory skylines: rusty red-brown steel sheet, bare grey steel, stained concrete, faded yellow for cranes and railings, red and white bands on the chimneys. Worn, never dirty black.
- **Many small warm lamps** on platforms, ladders and roof edges; warm windows; red warning lamps at the very top. No plain white, no neon colours.
- Ladders, railings, platforms, pipes and bolts where they are seen from the street, as real shapes up to about 12 m; higher up in the texture.
- No lettering, logos, real companies or copies of real plants.
- One shared `Tekko_Sheet` for all (rust sheet, painted steel, bare steel, concrete, pipes in four colours, yellow, red-white, windows lit and dark, hazard stripes), with emissive.

## Rooms
**No furnished rooms**, except where the table says so. Windows are lit panes in the sheet. This wins over the rule in `/building`.

## Models. Metres, front -Y, pivot foot in the middle of the footprint, flat foot

### First batch (steelworks and main street: the test part)
| # | Name | Wide x deep x high | Triangles at most | Used | Notes |
|---|---|---|---|---|---|
| 1 ✔ | `Tekko_Hall` | 33.60 x 72.80 x 23.80 | 9,000 | 1 | **Cars drive through along Y.** Openings at both ends 12.90 wide, 9.50 high. **Free inside, the whole length: 12.90 wide, 9.50 high, no floor.** Inside: on both sides a channel of glowing metal behind a low yellow-black kerb, hanging ladles, crane beam under the roof, a walkway with railing at 6.7 on each side, wall lamps. Saw-tooth roof with lit glass |
| 2 ✔ | `Tekko_Furnace` | 19.60 x 19.60 x 44.80 | 5,000 | 2 | blast furnace: round, narrower upwards, ring platforms with railings, thick pipes, glowing band near the foot |
| 3 ✔ | `Tekko_Chimney` | 6.16 x 6.16 x 58.80 | 900 | 11 | concrete, red-white bands on the upper half, two ring platforms |
| 4 ✔ | `Tekko_Silos` | 20.16 x 6.16 x 28.56 | 1,500 | 21 | three concrete silos in a row, one walkway over all three, ladder |
| 5 ✔ | `Tekko_PipeRack` | `_V1` 9.52 x 5.04 x 11.20, `_V2` 20.16 x 5.04 x 12.60 | 900 / 1,300 | 25 | pipes run along X and **join end to end**: same pipes at the same place at both ends of both versions. V1: one steel frame in the middle. V2 spans a street: legs only at its two ends, 10.60 free below, 17.90 free between the legs |
| 6 ✔ | `Tekko_Train` | `_V1` 11.20 x 2.91 x 5.88, `_V2` 10.36 x 2.80 x 5.04 | 2,500 / 900 | 1 / 8 | V1 freight engine, faded red with a cream band; V2 open wagon with ore. Length along X, wheels at the foot, no rails |

### Second batch
| # | Name | Wide x deep x high | Triangles at most | Used | Notes |
|---|---|---|---|---|---|
| 7 ✔ | `Tekko_Tank` | 15.12 x 15.12 x 10.08 | 1,500 | 37 | round oil tank, outside stairs going round, railing on the roof |
| 8 ✔ | `Tekko_Columns` | 22.40 x 11.20 x 41.00 | 5,000 | 9 | three refinery towers of different height, ring platforms, ladders, pipes between them, many lamps |
| 9 ✔ | `Tekko_Sphere` | 11.76 x 11.76 x 13.44 | 1,400 | 17 | round gas tank on legs, stairs |
| 10 ✔ | `Tekko_CoolingTower` | 29.12 x 29.12 x 42.00 | 2,000 | 3 | curved concrete shell on slanted legs, open at the top |
| 11 ✔ | `Tekko_Turbine` | 53.20 x 21.28 x 26.00 | 3,500 | 21 | long power station hall, tall lit windows, three short stacks |
| 12 ✔ | `Tekko_Workshop` | 42.00 x 14.56 x 10.64 | 6,000 | 9 | **real room:** car workshop at the scrapyard, three open doors 6.20 wide, 5.60 high in the front, car lifts, tool walls, tyres, warm lamps; blank lit sign |
| 13 ✔ | `Tekko_ScrapCrane` | 29.40 x 16.80 x 19.00 | 1,500 | 1 | yellow gantry crane, round magnet holding a wreck; 12.00 free between the legs |
| 14 ✔ | `Tekko_Crusher` | 9.52 x 6.16 x 10.64 | 1,000 | 1 | yellow hydraulic car press with hazard stripes |
| 15 ✔ | `Tekko_CarStack` | 4.76 x 2.52 x 2.60 / 3.90 / 5.20 / 1.90 | 1,500 each | 100 | wrecked cars, invented models without wheels or glass: `_V1` two, `_V2` three, `_V3` four on top of each other, `_V4` one pressed cube 2.52 wide |
| 16 ✔ | `Tekko_Diner` | 19.60 x 8.40 x 5.32 | 5,000 | 1 | **real room:** truckers' diner, counter, stools, booths; glass front, faded red roof, blank lit sign on a pole at one end inside the footprint, up to 11.80 high |
| 17 ✔ | `Tekko_Truck` | 13.44 x 2.60 x 4.20 | 1,800 | 33 | parked box lorry, invented; three colour maps: red, blue, cream. Length along X |
| 18 ✔ | `Tekko_Pylon` | 19.04 x 6.72 x 36.40 | 900 | 9 | lattice power pylon, three cross arms, no wires |

- The sizes are the largest footprint, stairs and pipes included.
- **All sides are seen,** and most models are repeated and turned: no single eye-catching detail that gives a copy away.
- `Tekko_Turbine` and `Tekko_Workshop` also stand elsewhere as plain factory halls: two extra colour maps each (rust red, grey-green), same shape.

## Parts
`Body` (collision: box for 3, 4, 6, 14, 15, 17; hull for 2, 7, 9, 10; precise for 1, 5, 8, 12, 13, 16, 18), `Hot` (glowing metal in 1 and 2, Neon 255, 120, 40), `Lamps` (Neon 255, 200, 125, no collision), `Beacon` (red, Neon 255, 60, 45, top of 2, 3, 8, 10, 18), `Rooms` for 12 and 16.

Conveyors, water tower, yard crane, coal, fences, gates, wires, smoke, drums, barriers and floors are built by the map script.

# Dealership garage

Written by the owner's map Claude, 24 Dec 2026, after a picture the owner chose ("exactly this, but for one car"). **The inside is the same everywhere; the outside comes in six styles, one for each dealership style** (owner, 24 Dec, same evening). Draft to scale: `Assets/Previews/2026-12-24_deal-garage-plan/` (grey boxes: size and layout only, model the pieces properly).

## Two kinds of models
1. **`Deal_Garage`: the inside only.** Floor, ceiling, back wall, both side walls as seen from inside, bench, shelf, glass room, gate, spots and light lines. Outer size 8.10 wide x 8.50 deep x 3.30 high; from outside it is plain and hidden.
2. **`Deal_Garage_Ext_<Style>`: a hollow shell round it**, one model per style: side walls, back, piers, the band or gable over the opening, roof, two wall lamps. Nothing inside 8.14 x 8.54 x 3.34; opening 8.06 x 3.15 stays free. Walls at most 8.96 x 8.68. Same pivot as the inside. At most 1,500 triangles.

| `<Style>` | Outside | Whole height at most | Sheet |
|---|---|---|---|
| `City` | **the owner's picture as it is:** dark concrete panels, deep flat band, bronze lamps | 4.28 | `Deal_Garage_Sheet` |
| `Japanese` | dark timber, lattice, tiled hip roof, paper lanterns | 6.20 | Kirigaoka |
| `Lodge` | natural stone piers, timber truss gable, dark tiles | 6.20 | `Deal_Ext_Lodge_Sheet` |
| `Barn` | light vertical boards, black steel lintel, metal gable roof | 6.00 | `Deal_Ext_Barn_Sheet` |
| `Neon` | black metal panels, thin magenta and cyan lines (`Neon_A`, `Neon_B`), flat roof | 4.28 | Shinbaya |
| `Harbour` | dark brick, riveted steel, sawtooth roof, orange cage lamps | 5.60 | the Harbour outside's sheet |

Eaves only above 3.30: up to 0.60 at the front and sides. Use the same boards, stones, tiles and lamps as the matching `Deal_Ext_<Style>`, so that both look like one property. **Order:** `Deal_Garage` first, then the shells.

## The inside, and the `City` outside
Metres, front −Y (street), pivot foot in the middle of the footprint.

| | Metres | Studs |
|---|---|---|
| Footprint of the walls | 8.96 wide × 8.68 deep | 32 × 31 |
| Whole height | 4.28 | 15.3 |
| Opening at the front | 8.06 wide × 3.15 high | 28.8 × 11.25 |
| Free lane for the car, front to 1.5 m before the back wall | 5.3 wide | x 22.5 to 41.5 in the plot |

**Outside:** dark blue-grey fair-faced concrete in large panels with thin joints; a deep flat band over the opening, slightly in front of the walls; slim piers, each with one tall warm wall lamp in a bronze frame. Flat roof with a thin dark edge.

**Inside, seen from the street:**
- **Back:** a wide panel door of dark bronze-brown horizontal slats, closed, with stone beside it and a warm hidden light line above it.
- **Right (−x):** dark low workbench with a few tools and boxes, a shelf with a light line underneath, warm wood behind it, one plant.
- **Left (+x):** a narrow glass room (1.75 wide) with slim black posts, warm wood wall and a bench; in front of it a folded black bar gate.
- **Ceiling:** dark wood, two rows of small square spots, light lines along both sides.
- **Floor:** smooth warm-grey concrete, level with z = 0.

The door stays open: the game stores and hands out cars by driving in and out.

## Limits
- `Deal_Garage` at most 3,500 triangles. Parts: `Body` (floor, walls, ceiling; precise or boxes, opening free), `Interior` (wood, bench, slats, shelf; no collision except the bench as a box), `Metal`, `Glass` (see-through), `Lamps` (neon: wall lamps, spots, light lines; warm, about 200, 120, 70), `Details` (tools, plant, gate).
- Own sheet `Deal_Garage_Sheet` 1024 with normal and roughness: concrete, bronze slats, warm wood, stone, dark metal. Two or three lamp objects at most.
- Driveway slabs, gravel and plants outside are not part of the model.
- The picture stays in `_Inbox/`, not in git. No brands on the tools.

## In the game
- Place on the plot: walls x 18 to 50, z −50 to −19. It grows to the left; the driveway beside the dealership stays 18 wide.
- `GarageZone` (x 19 to 41), `GarageSpawn` (30, −35) and `GarageTerminal` keep their places and names, so the game code needs no change. The terminal moves only if it stands in the workbench.

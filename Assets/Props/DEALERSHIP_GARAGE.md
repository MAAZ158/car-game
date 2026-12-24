# Dealership garage

Written by the owner's map Claude, 24 Dec 2026, after a picture the owner chose ("exactly this, but for one car"). **One garage for all 36 dealerships, in every district: final decision of the owner, 24 Dec, 17:00. The six outsides that stood here for a few minutes are dropped.** The owner approved a model sheet (six views); it goes with the model into `_Inbox/Deal_Garage/` and shows the exact look. Draft to scale: `Assets/Previews/2026-12-24_deal-garage-plan/` (grey boxes: size and layout only, model the pieces properly).

## `Deal_Garage`, one model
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
- **Right (−x):** dark low workbench with a few tools and boxes, a shelf with a light line underneath, warm wood behind it.
- **Left (+x):** a narrow glass room (1.75 wide) with slim black posts, warm wood wall and a bench; in front of it a folded black bar gate.
- **Ceiling:** dark wood, two rows of small square spots, light lines along both sides.
- **Floor:** smooth warm-grey concrete, level with z = 0.

The door stays open: the game stores and hands out cars by driving in and out.

**From the approved sheet:** concrete panels in three rows (low, high, band) with thin dark joints, plain back and sides; wall lamps are slim upright bronze frames with two light bars; back door of about 14 dark bronze slats between concrete panels; bench of four closed dark cupboards with a pale top, two shelves on light warm wood boards with a light line under each; glass room with four black posts and a warm lit wall; **no plant, no tools on the wall.** Where sheet and table differ, the sizes in the table win.

## Limits
- At most 4,500 triangles. Parts: `Body` (concrete, precise or boxes, opening free), `Interior` (wood, bench, slats, shelf; no collision except the bench as a box), `Metal`, `Glass` (see-through), `Lamps` (neon: wall lamps, spots, light lines; warm, about 200, 120, 70), `Details` (tools, plant, gate).
- Own sheet `Deal_Garage_Sheet` 1024 with normal and roughness: concrete, bronze slats, warm wood, stone, dark metal. Two or three lamp objects at most.
- Driveway slabs, gravel and plants outside are not part of the model.
- The picture stays in `_Inbox/`, not in git. No brands on the tools.

## In the game
- Place on the plot: walls x 18 to 50, z −50 to −19. It grows to the left; the driveway beside the dealership stays 18 wide.
- `GarageZone` (x 19 to 41), `GarageSpawn` (30, −35) and `GarageTerminal` keep their places and names, so the game code needs no change. The terminal moves only if it stands in the workbench.

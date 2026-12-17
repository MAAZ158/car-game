# Current map: street style (survey for map v2)

Map M0, 2026-12-17. This is a read-only survey of the old city (`workspace.City`, built by `tools/BuildCity.luau`)
in the open place, done with `execute_luau`. Nothing was changed. All numbers are studs and come from the real parts
unless marked "from code".

The old city is a flat grid with a raised ring, an elevated expressway and one winding mountain road (the "touge").
Roads are plain Asphalt slabs on a Concrete ground slab (ground top 0, road top 0.20).

## a. Road widths per kind

| Kind (part name) | Parts | Measured width | `ROAD_WIDTH` in BuildCity | Map v2 brief |
|---|---|---|---|---|
| highway (ring) | 14 | 80 | 80 | 64 |
| Expressway Deck / Ramp | 4 / 2 | 70 | `DECK_HALF` 35 → 70 | elevated 64 |
| avenue | 2 | 90 (N–S), 60 (E–W) | avenueNS 90, avenueEW 60 | — |
| arterial | 14 | 50 | 50 | 64 |
| street (downtown) | 12 | 48 | 48 | side street 30 |
| residential | 27 | 48 | 48 | local 30 |
| local | 14 | 40–60 | 40 (the 60s are the docks roads, `docks = 60`) | local 30 |
| touge (mountain road) | 244 | 36 | 36 | pass 64, hill climb 30 |
| alley | 64 | 28 | 28 ("two cars side by side") | 18–20 |
| runway | 2 | 60 | 60 | — |
| dockLane | 0 parts | — | 28 (only registered for spawns) | — |
| ParkingLot | 6 | 480–600 × 560–760 | — | — |

All measured widths match `ROAD_WIDTH`. Map v2 roads are narrower, about 0.6–0.8× today's. A car is 7.2 wide.

## b. Corner and turn construction
- **Grid roads have no curves.** Every grid road is a straight axis-aligned slab, 1 thick, up to 1,950 long. They meet
  at hard 90° corners with square edges and no corner radius or fillet.
- **The touge is the only curved road.** It is a Catmull-Rom spline through 14 points, cut into about 30-stud steps
  (from code). Each step is one slab, 36 × 6 thick, made 4 longer than the step so neighbours overlap and bends have
  no gaps (from code: `len + 4`).
  - 244 parts for about 7,300 studs of road.
  - Curve radius at the road centre (measured from the heading change between neighbouring slabs):
    - tightest hairpin 64;
    - 10% of bends under 126;
    - median 638.
- The expressway is dead straight (x = 0).

## c. Junctions
- **All junctions are flat.** Two slabs overlap at the same height (top 0.20), and there are no junction parts. The
  footprint is simply width × width:
  - avenue × avenue 90 × 60, under the expressway;
  - highway × arterial 80 × 50;
  - arterial × street 50 × 48;
  - street × street 48 × 48;
  - residential 48 × 48.
- **Types:**
  - + crossings across the downtown and residential grids;
  - T junctions where grid roads end at an arterial or the ring;
  - the touge's ends simply butt onto the grid at (−1025, −1250) and the ring at (−2700, −3515).
- **No roundabouts, interchanges or grade separation.** The expressway's two ramps land straight on the ring highway
  at z ±3510.
- Parking lots sit 0.02 higher (top 0.22) than the roads they overlap, so the two surfaces don't flicker against each
  other.

## d. Slopes and ramps

| Where | Max angle | Grade | Length |
|---|---|---|---|
| Expressway ramps (2) | 6.39° | 11.2% (44.8 rise over 400 run) | 404.5, one slab 70 × 3 thick |
| Touge | 6.65° | 11.7% | climbs from 0 to about 125 over about 3,600, then back down |
| Everything else | 0° (flat) | 0% | — |

- Expressway deck top 45; 37 Concrete pillars of 6 × 6 × 42, about 170 apart (worked out from count ÷ length).
- Terrain is used only around the touge (Grass/Rock fill under it). The rest of the city stands on a flat Concrete slab.

## e. Kerbs, sidewalks, markings
- **Kerbs:** none. The road is 0.20 above the ground slab, the only step there is.
- **Sidewalks:** none. Buildings stand on the bare Concrete ground.
- **Road markings:** none on any road.
  - `RunwayDash`: 1.5 × 30 × 0.1 SmoothPlastic, 30 of them, runway only.
  - `BayLine`: 0.6 × 30 × 0.1 SmoothPlastic, 155 of them, parking lots only.
- **Barriers:**

  | Part | Material | Size | Where |
  |---|---|---|---|
  | `Barrier` | Concrete | 4 wide × 3 high | outer edge of the ring |
  | `DeckWall` | Concrete | 1 × 3 | both sides of the expressway |
  | `GuardRail` | Metal | 0.8 × 3 | both touge edges (0.4 outside the road), only where the road is higher than 6 |
  | `QuayWall` | Concrete | 2 × 3.2 | along the docks |

- **Materials:**
  - roads: Asphalt (alleys in their own colour);
  - ground and walls: Concrete;
  - rails: Metal;
  - markers: SmoothPlastic.

## f. What to copy into the new map
- **Roads:** straight Asphalt slabs with about 4 studs of overlap at every bend, so there are no gaps and no seams.
  Today's slabs are 1 thick and 6 on the touge; the brief asks for 2.
- **Flicker:** offset overlapping surfaces by 0.02 (lots over roads), and give every junction one road surface on top.
- **Curves:**
  - 30-stud steps along a smooth spline;
  - 64 is the tightest hairpin cars already handle;
  - 0.8 × 3 Metal guard rails only where the road is raised.
- **Elevated:** 6 × 6 pillars, 1 × 3 Concrete walls and a single-slab ramp. The ramps today are 11.2%, steeper than the
  brief's 6–8% for highways, so make the new ramps longer.
- **Markers:** keep them exactly as BuildCity makes them:
  - `DealershipPlot` 110 × 1 × 120 and `CarSpawnPoint` 8 × 1 × 16, same tags and attributes;
  - plots set 8 back from the road edge, with plot-local −Z facing the road.

  The game finds them by tag, so the folder can change. **But `MapService` (the mini map) reads roads only from
  `workspace.City.{Roads, Expressway, Touge}`:**
  - in `Roads`, every part counts;
  - in the other two, only parts named `highway`, `Deck`, `Ramp`, `TougeRoad`, `ParkingLot` or `runway`.

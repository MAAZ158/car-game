# Map M0 report (2026-12-17)

Prep and survey only: nothing was built or installed, and nothing in Studio, `src/` or `tools/` changed.
The street survey is in [map-streets.md](map-streets.md).

## Preconditions
- **P1 OK (updated 2026-12-17):** the map copy is a new place in the car game experience, place id **101347881120570**
  (Studio shows it as "Place2"; renaming it failed because the API key lacks `universe.place:write`). Before every
  build step, Studio must report this place id. The real game (root place 118121598057756) is never edited by map work.
- **P2 OK:** the pack came from `CAR GAME DEV\GAME MAP\Car-Game-Map-Pack.zip`, not Downloads. Counts checked: 60 roads,
  25 dealership plots, 48 car spawn points, 35 spawns. The PNGs are backed up in `car-game-backups\map\` (git-ignored
  here).

## Tool check
| Tool | Result |
|---|---|
| Blender | OK, 5.3.0 |
| BlenderGIS add-on folder | OK, 2.2.14 |
| Blender MCP | OK: the BlenderMCP add-on answered `get_scene_info` on port 9876 (the `blender` MCP server wasn't loaded in that session) |
| three (`City/Generator`) | OK, 0.187.0 |
| `workspace.StreamingEnabled` | true |
| Workspace children | City, Dealerships, Terrain, Marketplace, Camera |

## Conflicts between MAP_BRIEF.md and the repo, CLAUDE.md or NOTES.md
1. **Mini map:** the brief puts roads in `Workspace.Map/Roads/<chunk>/<road_id>`. `MapService` reads roads only from
   `workspace.City.{Roads, Expressway, Touge}` (in the last two, only parts named `highway`, `Deck`, `Ramp`,
   `TougeRoad`, `ParkingLot` or `runway`). Built as the brief says, the mini map comes up empty unless `MapService`
   changes, which is game code.
2. **Branch:** CLAUDE.md says all map work happens on `asset-pipeline` and is pushed there after every step. The brief
   and the M0 request use `map-v2`. CLAUDE.md needs updating if that's the new rule.
3. **Place edits:** CLAUDE.md says this pipeline makes no place edits. The brief's M1 builds terrain, roads and markers
   in Studio, so it needs the owner's explicit OK.
4. **Python:** `Tools/gen.py` and `preview.py` are Python; the working rule is no Python outside Blender (use node).
   Regenerating the plan data needs Python, or a port to node.
5. **Progress log:** the brief says "append"; CLAUDE.md says the newest entry goes at the top. The top was used.
6. **Dealerships and Marketplace:** the game also needs `workspace.Dealerships` (from `tools/BuildDealerships.luau`)
   and `workspace.Marketplace`. The brief doesn't mention them, and it says not to run BuildCity. The new map needs a
   plan for rebuilding them on the new plots.

## Not checked
- Whether "Place1" is a renamed copy or the real game place.
- How the plot heights in `markers.json` line up with BuildCity's (plot ground = road top + 0.05). This fits M1.

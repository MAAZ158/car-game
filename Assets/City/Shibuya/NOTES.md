# Neo-Shibuya city

Target: about 12,000 × 12,000 studs (≈ 3.36 × 3.36 km) based on the real Shibuya street layout, compressed and with
widened roads, plus expressway, bridges, tunnels, mountains, forests and sakura areas.

- `Data/`: OpenStreetMap extracts (.osm / .pbf) and elevation (GeoTIFF / .hgt). Git-ignored. Note each file's source,
  date and bounding box here.
- `Blender/`: .blend working files (BlenderGIS imports). Git-ignored.
- `Export/`: meshes for Roblox. Git-ignored.

## Rules
- OSM data is © OpenStreetMap contributors (ODbL): the credit must show in the game.
- Elevation via BlenderGIS needs an OpenTopography API key (not set up yet). It goes in Blender's BlenderGIS
  preferences only, never in this repo.
- The finished city must recreate the `DealershipPlot` and `CarSpawnPoint` markers exactly as `tools/BuildCity.luau`
  makes them (see `Assets/PIPELINE.md`).

## Dealership plots (must fit the Phase 9 dealership)
Read on `phase9-draft` (2026-12-14): `tools/BuildCity.luau`, `tools/BuildDealerships.luau`,
`DealershipService`, `FloorService`, `ShopService`, `Config.Upgrades`. All numbers are studs.
- **Plot:** the `DealershipPlot` marker is **110 wide × 120 deep** (`PLOT_W, PLOT_D = 110, 120`), so plot-local
  x −55..55, z −60..60. Its **−Z side faces the road**; the garage bay and the shop door open toward it.
- **What stands on it** (plot-local, y 0 = ground, which is the road top + 0.05):

  | Building | x | z | height |
  |---|---|---|---|
  | Showroom, glass front on the road | −50..0 | −50..−10 | 18 (floor 1) |
  | Floors 2–4 + roof (`Config.Upgrades.MaxFloors = 4`) | −50..0 | −50..−9 | floor n top = 19 + 14 (n − 2); roof top **61** with 4 floors |
  | Escalator + stairs (inside, back strip) | −45..−15 | −19.2..−10 | up to floor 4 |
  | Office | −50..−15 | −10..20 | 12 (+ roof to 13) |
  | Garage (open bay at z −50) | 18..42 | −50..−19 | 11 (+ roof to 12) |
  | Customs shop (`ShopService`) | **5..50** | **0..40** (door/glass face the road at z 0) | 14 (+ roof to 15, overhang x 4..51, z −1..41) |
  | Player spawn | 9..11 | −41..−39 | |

- The lane between the showroom and the garage (x 0..18) leads to the shop: keep it drivable (a car needs about
  9 × 20 studs; the plot must stay flat).
- **Clearance:** nothing from the city may sit inside the plot box up to **at least 62 studs high** (floor 4 roof),
  plus the shop overhang. Street lamps or trees in front of the garage bay block cars (BuildDealerships removes lamps
  that block a driveway).
- Display cars stand on pads at x −43, −31, −19, −7 (z −41..−23) on every floor; 4 per floor, up to 16.

## Data log
| File | Source | Date | Area |
|---|---|---|---|

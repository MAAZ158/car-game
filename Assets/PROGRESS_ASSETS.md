# Asset pipeline progress (branch `asset-pipeline`)

Newest first. Routine (CLAUDE.md → "Asset pipeline"): after every step add an entry here, save previews to
`Assets/Previews/<date>_<step>/`, then commit and push to `asset-pipeline`.

## 2026-12-14 — Parts A + B: pipeline set up; HTTPS patch; branch and routine
**Done**
- **Part A (read-only):** inspected the repo, the place and the reference folder for a ~12,000 × 12,000-stud
  Neo-Shibuya map and real-shape, de-badged cars. Findings went into the docs below.
- **Part B (setup):**
  - Blender 5.3.0 is used by full path (not on PATH). glTF 2.0 and FBX exporters are enabled.
  - BlenderGIS 2.2.14 installed from the owner's `BlenderGIS-master.zip` and enabled. GDAL/pyproj not installed.
  - Three.js 0.187.0 via `npm install three` in `Assets/City/Generator/`, plus a tiny local server (127.0.0.1:5173,
    serves only its own folder) and a test page (12,000-stud grid, 40 neon placeholder towers).
  - Docs: `Assets/PIPELINE.md` (tools, paths, scale 1 stud ≈ 0.28 m, export settings to test, the
    "© OpenStreetMap contributors" credit rule), `Assets/Cars/NOTES.md` (A-Chassis body spec),
    `Assets/Cars/_Template/`, `Assets/City/Shibuya/NOTES.md`.
  - Big binaries are git-ignored (.blend, .fbx, .glb, textures, OSM/elevation data, node_modules).
- **This step (owner approval, 2026-12-14):**
  - **BlenderGIS HTTPS patch applied** to the installed add-on: removed the block in `__init__.py` (old lines
    131–134) that turned off certificate checks for all of Blender's Python. No other bypass is left in the add-on
    source (grep for `_create_unverified_context`, `CERT_NONE`, `verify=False`).
  - Branch `asset-pipeline` made from `main` (87c032e). Only `Assets/`, `.gitignore` and `CLAUDE.md` changed;
    `phase9-draft` is untouched (still cfea67b, no Assets files).
  - Routine set up: this log, `Assets/Previews/` (committed via a `.gitignore` exception), and an "Asset pipeline"
    section in `CLAUDE.md`.
  - `Assets/Cars/NOTES.md`: customization shop rules from `CarLook.luau` (separate paint meshes, a `Rim` mesh per
    wheel, the CarLook change needed at integration time; CarLook not changed).
  - `Assets/City/Shibuya/NOTES.md`: dealership plot requirements from `BuildCity`, `BuildDealerships`,
    `DealershipService`, `FloorService`, `ShopService` (110 × 120 plot, up to 4 floors = roof at 61 studs, customs
    shop at x 5..50, z 0..40).

**Tested**
- BlenderGIS: a fresh Blender loads it with no errors (58 operators, 10 UI classes); offline OSM import of a small
  hand-made file → a 45.8 × 45.0 × 30.0 m building, a road and georef keys.
- HTTPS with checks on, from Blender's Python: TLS 1.3 OK to tile.openstreetmap.org, overpass-api.de,
  nominatim.openstreetmap.org, portal.opentopography.org, server.arcgisonline.com, github.com.
- After the patch: `ssl._create_default_https_context` is the verifying default inside Blender with the add-on loaded.
- FreeImage DLL the add-on downloaded on first enable: SHA-256 matches a fresh download over verified HTTPS.
- Three.js test page: index 200, three.module.js 200, dotfile and encoded `..%2F` 403; headless Edge renders
  "three r187 · 1 frames · 482 triangles". Preview: `Assets/Previews/2026-12-14_parts-a-b/threejs-test-page.png`.
- `.gitignore`: preview PNGs are tracked; a .blend inside Previews and PNGs elsewhere in Assets stay ignored.
- **Real download through BlenderGIS with checks on:** the add-on's own "Get OSM" operator (`importgis.osm_query`),
  run in Blender (window mode, scripted), scene georeferenced on the Shibuya crossing (EPSG:3857), query area a
  ~245 m square, buildings + highways. Result: "Overpass query successful", operator FINISHED, 1,398-vertex /
  791-face building mesh (extruded), road ways (1,181 vertices). Top-down preview (data © OpenStreetMap
  contributors): `Assets/Previews/2026-12-14_overpass-test/shibuya-crossing-top.png`. Test only, no data saved.

**Problems**
- **Get OSM does not work out of the box** (not caused by the patch, TLS was fine both times):
  - overpass-api.de answers the add-on's built-in User-Agent (a fake 2016 Firefox string in
    `BlenderGIS/core/settings.json`) with **HTTP 406**. The test sent an honest one
    (`car-game-map-pipeline/0.1 (BlenderGIS 2.2.14; Blender 5.3)`) set at runtime in the test script.
  - The add-on's default server **lz4.overpass-api.de did not answer** (connection timeout); kumi.systems (listed
    mirror) returned an error page instead of data; openstreetmap.fr (listed) is plain http, so not tried. The test used the main
    https://overpass-api.de/api/interpreter, also set at runtime.
  - Fix proposed, waiting for the owner: change the User-Agent in `core/settings.json` and add the main server
    to BlenderGIS's Overpass server list in its preferences.
- overpass-api.de was at capacity (HTTP 502) for the first two retries (60 s apart); fine on the third.
- The FBX/glTF export settings in PIPELINE.md are not tested in Studio yet.

**Next**
- Owner: OpenTopography API key (goes in BlenderGIS preferences only).
- First real data pull for the Shibuya area and a top-down preview; first car test (import scale and wheel
  positions against the A-Chassis spec).

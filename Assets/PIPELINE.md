# Asset pipeline (Blender → Roblox)

Set up 2026-12-14. Nothing here is part of the Rojo build (`default.project.json` only maps `src/`).

## Tools (tested 2026-12-14)
| Tool | Version | Where | Test |
|---|---|---|---|
| Blender | 5.3.0 | `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe` (not on PATH: scripts use the full path) | `--version` OK; glTF 2.0 and FBX exporters enabled |
| BlenderGIS | 2.2.14 | `%APPDATA%\Blender Foundation\Blender\5.3\scripts\addons\BlenderGIS` (from `BlenderGIS-master.zip`) | enabled, loads with no errors, 58 operators; offline OSM import OK |
| Node.js / npm | 26.14.0 / 11.21.3 | system | — |
| Three.js | 0.187.0 (npm) | `Assets/City/Generator/node_modules/three` | test page renders in headless Edge |

BlenderGIS notes:
- GDAL and pyproj are not installed (not allowed by the setup rules). OSM import, basemaps, Delaunay, drop-to-ground
  work without them; some GeoTIFF reprojection is limited.
- On first enable it downloaded `FreeImage-3.18.0-win64.dll` (unsigned) to `%LOCALAPPDATA%\imageio`. SHA-256
  `4594BD0538F7F6B05148B00996FF36DDFEDEF8D66910E931503DCFEBF8EFE1DB` matches a fresh download from
  github.com/domlysz/freeimage_bin over verified HTTPS.
- **Patched (owner-approved, 2026-12-14):** the add-on used to turn off HTTPS certificate checks for all of Blender's
  Python (`__init__.py`, old lines 131-134). That block is replaced by a comment; checks stay on. Re-apply after any
  BlenderGIS reinstall or update (original kept outside the repo).
- **Get OSM fix (owner-approved, 2026-12-14):** overpass-api.de refused the add-on's built-in User-Agent (a fake
  2016 Firefox string) with HTTP 406, and its default server lz4.overpass-api.de stopped answering.
  - `core/settings.json` → `"user_agent": "car-game-map-pipeline/0.1 (BlenderGIS 2.2.14; Blender 5.3)"` (also used
    for basemap tiles and elevation requests). No personal details in it.
  - BlenderGIS preferences → Overpass servers: `https://overpass-api.de/api/interpreter` added at the top and
    selected (saved in Blender's user preferences).
  - Both are lost on a BlenderGIS reinstall/update: re-apply them with the HTTPS patch.
  - overpass-api.de is often at capacity (HTTP 502): wait a minute or two and try again. Keep queries small.
- OpenTopography API key: not set up yet (needed for real elevation). Put it in Blender → Preferences → Add-ons →
  BlenderGIS only, never in the repo.

## Where things live
```
Assets/
  PIPELINE.md                 this file
  Cars/NOTES.md               A-Chassis body spec (wheel positions, named parts, CarLook change)
  Cars/_Template/             copy to Cars/<CarName>/: References, Blender, Export, Textures, NOTES.md
  City/Shibuya/               Data (OSM + elevation), Blender, Export, NOTES.md
  City/Generator/             Three.js layout generator + browser preview (npm start → http://127.0.0.1:5173)
```
Big binaries (.blend, .fbx, .glb/.gltf/.bin, .obj, images, .tif/.hgt, .osm/.pbf, .zip, node_modules) are git-ignored.
Back them up outside the repo (e.g. next to `G:\roblox games\car-game-backups\`).

## Scale
- Blender works in **metres** (scene unit scale 1.0).
- **1 stud ≈ 0.28 m**, so 1 m ≈ 3.57 studs.
- Map: 12,000 studs ≈ 3.36 km per side. Car: wheelbase 10 studs = 2.8 m, wheel 2.4 studs = 0.67 m, width 7.2 studs ≈ 2.0 m.
- Generator and preview work in studs.

## Export settings to test (none verified in Studio yet)
| Format | Blender settings | Studio 3D Importer | Check |
|---|---|---|---|
| FBX | Selected only; Apply Scalings "FBX All"; Forward −Z, Up Y; Apply Unit on; Apply Transform on; mesh only | File dimensions: Meters | a 2.8 m wheelbase imports as 10 studs; front faces −Z |
| glTF (.glb) | Selected only; +Y up on; Apply modifiers; materials export | File dimensions: Meters | same checks; compare texture/PBR results with FBX |

Also to test: triangle count per MeshPart (split bodies if the importer refuses), pivot = DriveSeat origin, and
collision fidelity (visual meshes are non-collide; Floor/Shell boxes do collision).

## Blender skills
- 21 skills in `.claude/skills/` (vehicle-artist, hard-surface, ..., export-pipeline, qa-review, meshy-3d) plus their
  shared `.claude/skills/references/` come from https://github.com/arjun988/blender-skills (MIT licence, © 2026
  blender-skills contributors; commit 7b6c2b1, copied 2026-12-14, unchanged). **When a skill conflicts with
  `Assets/Cars/NOTES.md` or `Assets/City/Shibuya/NOTES.md`, our notes win** (Roblox has its own limits: triangle
  caps per MeshPart, studs scale, named parts the game code looks up).
- They drive Blender through the BlenderMCP add-on (`blender_mcp.py` 2.1, port 9876) and the `blender` MCP server
  already configured for Claude Code (`uvx mcp-for-blender` 2.5.3, safe mode on), same author (ahujasid). Their
  viewport "screenshot" step maps to that server's `viewport_capture`. `meshy-3d` needs a paid Meshy API key
  (`MESHY_API_KEY`), not set up.

## Credits and rules
- **"© OpenStreetMap contributors" must show in the game** (ODbL licence for any map data from OSM), e.g. in the
  Guide/credits and the big map.
- Cars: real shapes with every badge, logo and real name removed; fictional names only in the game (owner, 2026-12-14).
- Command-line Blender example:
  `& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b file.blend --python script.py`

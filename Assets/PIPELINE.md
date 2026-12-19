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
  Cars/_Pipeline/             Meshy car -> finished car, one command per car (README.md there)
  Cars/_Inbox/                drop new Meshy zips here (git-ignored)
  Cars/_Template/             copy to Cars/<CarName>/: References, Blender, Export, Textures, NOTES.md
  City/Shibuya/               Data (OSM + elevation), Blender, Export, NOTES.md
  City/Generator/             Three.js layout generator + browser preview (npm start → http://127.0.0.1:5173)
```
Big binaries (.blend, .fbx, .glb/.gltf/.bin, .obj, images, .tif/.hgt, .osm/.pbf, .zip, node_modules) are git-ignored,
except preview images and car exports (below).
Back them up outside the repo (e.g. next to `G:\roblox games\car-game-backups\`).

**Car exports reach Maaz's PC via git; Maaz's Claude Code uploads them to Roblox (owner's account can't upload).**
- Committed: `Cars/<CarName>/Export/*.fbx`, `*.glb` and their textures (.png/.jpg, also in subfolders of `Export/`).
- **At most 25 MB per file.** Check before committing; if one is larger, stop and tell the owner.
- `.blend` files and `Cars/<CarName>/Source/` stay ignored.

## Scale
- Blender works in **metres** (scene unit scale 1.0).
- **1 stud ≈ 0.28 m**, so 1 m ≈ 3.57 studs.
- Map: 12,000 studs ≈ 3.36 km per side. Car: wheelbase 10 studs = 2.8 m, wheel 2.4 studs = 0.67 m, width 7.2 studs ≈ 2.0 m.
- Generator and preview work in studs.

## Export settings (tested in Studio 2026-12-14, Car 1 step 4)
Recorded in `Cars/Civic_Type_R/Blender/scripts/export.py` (+ `export_prep.py` for the splits).
| Step | Settings |
|---|---|
| Before export | One material per object (Roblox: one colour/material per MeshPart); rotation/scale already identity; origins where the pivots should be (DriveSeat for body parts, wheel centre, door/tailgate hinge). Under 20,000 triangles per object. |
| FBX (`export_scene.fbx`) | Selected meshes only (no REF_/PREVIEW_/CUT_), `apply_unit_scale` on, `apply_scale_options = FBX_SCALE_ALL`, Forward −Z, Up Y, `bake_space_transform` (Apply Transform) on, modifiers applied, smoothing "Normals only", no leaf bones, no animation. |
| glTF (`.glb`) | +Y up, apply modifiers, materials exported. Written but **not** tested in Studio yet. |
| Upload | MCP `upload_asset` (Open Cloud), type **Model**, neutral name (no real car names). Private to the owner; moderation approved in seconds. Then `game:GetObjects("rbxassetid://<id>")` in Studio (edit mode) — not `insert_asset`. |
| In Studio | `model.WorldPivot = CFrame.new()`, `model:ScaleTo(1 / 0.28)`, `model:PivotTo(CFrame.Angles(0, math.pi, 0))`, then set colours/materials (FBX colours don't come through: every part arrives grey Plastic). |

Findings:
- The Open Cloud upload **ignores** the exporter's axis and scale settings (Forward −Z and Forward +Z with a
  1/0.28 global scale gave exactly the same result): **1 Blender metre arrives as 1 stud**, and a car whose front is
  +Y in Blender arrives facing **+Z**. Hence the `ScaleTo` + 180° turn above (exact, keeps every pivot). The Studio
  3D Importer (File dimensions option) was not tried: it is GUI-only.
- **Object origins arrive as the MeshParts' pivots** (`PivotOffset`), so hinge pivots made in Blender work in Studio.
- Names are kept (object name → MeshPart name); the hierarchy is flat (one Model).
- A MeshPart turned 180° has its Front face pointing backwards: a SpotLight on a headlight mesh needs Face = Back.

Textures (tested 2026-12-15, Meshy car):
- Textures embedded in the FBX (`path_mode='COPY', embed_textures=True`) arrive as each MeshPart's `TextureID`, but
  **lose their transparency**. Upload a texture that needs alpha as a Decal and use its image id.
- Recolourable paint with detail on top: `SurfaceAppearance`, `AlphaMode = Overlay`, transparent PNG; the part's Color
  shows through. A normal `TextureID` hides the Color. `ColorMap` can't be set at runtime, only in edit mode.
- A textured part does not glow as Neon: keep lamps untextured.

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
- **"3D models generated with Meshy" must show in the game, next to the OpenStreetMap credit, if any Meshy model ships.**
  Free-plan output is licensed to us under CC BY 4.0: credit Meshy, link the licence
  (https://creativecommons.org/licenses/by/4.0/) and say the models were edited. (Licence terms as given by the owner,
  2026-12-15; re-check them if the plan changes.)
- **Never strip Meshy's AI identifiers.** Its PNGs carry an XMP block (`meshy:AIGenerated`, `ContentID`, `Provider`,
  `System`). Blender drops it when it saves an image, so run `Cars/Kaze_RS_Meshy/Blender/scripts/keep_xmp.js` on every
  texture derived from a Meshy one, before export and upload.
- Cars: real shapes with every badge, logo and real name removed; fictional names only in the game (owner, 2026-12-14).
- Command-line Blender example:
  `& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b file.blend --python script.py`

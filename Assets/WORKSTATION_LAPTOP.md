# Second workstation: laptop

Set up 2026-12-18 to match the main PC (`PIPELINE.md`). Repo clone: `D:\Claude\projects\Rblx car game\car-game`.
**Not ready yet: Roblox uploads from this laptop** (see "Asset ownership test").

## Specs
| | |
|---|---|
| Windows | 11 Enterprise, 10.0.26300 |
| CPU | Intel Core i7-1255U (10 cores, 12 threads) |
| GPU | Intel Iris Xe, integrated: no dedicated card, no VRAM of its own (shares system RAM) |
| RAM | 23.7 GB usable |
| Free disk | D: 253.6 GB; **C: 9.8 GB** (measured before the setup) |

## Tools
| Tool | Version | Where | Status |
|---|---|---|---|
| Git / GitHub CLI | 2.56.0 / 2.106.1 | system | push access OK |
| Node.js / npm | 24.11.1 / 11.21.2 | system | OK (main PC: 26.14.0 / 11.21.3) |
| Blender | 5.3.1 | `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe` | was installed (main PC: 5.3.0) |
| glTF 2.0 / FBX exporters | bundled | Blender | a cube exported and re-imported at the right size in both |
| BlenderMCP add-on | 2.4 | `%APPDATA%\Blender Foundation\Blender\5.3\scripts\addons\blender_mcp.py` | enabled, starts with Blender on 127.0.0.1:9876, telemetry off (main PC: 2.1) |
| BlenderGIS | 2.2.14 (master, commit 2add45f) | `%APPDATA%\Blender Foundation\Blender\5.3\scripts\addons\BlenderGIS` | enabled and patched, see below |
| Three.js | 0.187.0 | `Assets/City/Generator/node_modules/three` | `npm install`: 0 vulnerabilities; test page renders |
| Roblox Studio | 0.751.0.7511587 | `%LOCALAPPDATA%\Roblox\Versions\` | was installed, signed in |

## MCP servers (Claude Code, user config)
| Server | Command | Round trip |
|---|---|---|
| `blender` | `uvx mcp-for-blender==2.5.3`, `BLENDER_MCP_SAFE_MODE=1` | cube created and deleted |
| `Roblox_Studio` | `cmd.exe /c %LOCALAPPDATA%\Roblox\mcp.bat` (full path in the config) | part created and deleted in a blank baseplate |

- Blender must be open for `blender`. Studio needs a place open and "Enable Studio as MCP server" on.
- Both were tested with a small MCP client, because servers added mid-session only load in a new Claude session.

## Skills
21/21 Blender skills and the shared `references/` folder are in `.claude/skills/`. A new Claude Code session started in
the repo folder lists all 21.

## BlenderGIS changes (as in `PIPELINE.md`)
1. `__init__.py`: the block that turned off HTTPS certificate checks is replaced by a comment.
2. `core/settings.json`: `"user_agent": "car-game-map-pipeline/0.1 (BlenderGIS 2.2.14; Blender 5.3)"`.
3. Preferences: `https://overpass-api.de/api/interpreter` added at the top of the Overpass servers and selected.

Read back in a fresh Blender: all three are active, certificate and host name checks on. The FreeImage DLL it downloads
on first enable has the SHA-256 listed in `PIPELINE.md`. GDAL and pyproj are not installed.

**Get OSM test:** 245 m square on the Shibuya crossing, buildings + highways. Three HTTP 502 (server busy), then OK on the
fourth try: buildings 988 vertices / 558 faces, roads 854 vertices.

## Asset ownership test: FAILED
A test cube (FBX) was imported with Studio's 3D Importer into a blank baseplate. Roblox refused the upload with HTTP 403,
so no asset was created and there was nothing to insert or load. The refusal is on the Roblox account side, not the
laptop's setup. Whether assets uploaded from this account load is still **unknown**. Repeat the test once the account
can upload.

Uploading through MCP (`open_cloud_invoke`) also needs a published place with `asset:read`, `asset:write` and an upload
folder allowed in Studio's MCP Permissions. Not set up here.

## Performance
25,000-triangle object, Eevee, 1600 × 900, 64 samples, Blender in background mode (Studio was open):
| | |
|---|---|
| First render (includes building shaders) | 33.9 s |
| Second render | 9.4 s |
| Blender peak RAM | 2.8 GB |

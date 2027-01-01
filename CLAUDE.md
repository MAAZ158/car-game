# Project rules for Claude

## execute_luau
- Inside a running playtest (solo or multiplayer): run `execute_luau` / runtime evals freely.
- In edit mode (anything that changes the saved place), no need to ask before each run (owner, 2026-12-13), but:
  - **Before each batch** of edit-mode changes, save a backup of the place: an `.rbxm` in
    `G:\roblox games\car-game-backups\` named with the date and the step (e.g. `2026-12-13_phase9B_before.rbxm`).
  - **Only change what the current step needs** (dealership plots, floors, shop, ...). Never delete or move the
    city, roads, terrain or anything outside the step's scope.
  - **After each batch**, tell the owner in one line what changed.
  - **Still ask first** before anything destructive: deleting many objects, replacing whole models, or touching
    DataStores / live data.
  - Remind the owner to save / publish at the end.

## Rojo
- Always start Rojo with `servePlaceIds` set to the one place you are working in, so no other place can connect by
  itself (owner, 2026-12-24). Studio connects on its own when a place is opened: on that day the normal place was
  overwritten with the `map-v2` scripts this way.
- Set it in a separate copy of `default.project.json` and serve that copy; never commit the copy.
  Normal place: 118121598057756. CarGame_MapV2: 101347881120570.

## Asset pipeline (branch `asset-pipeline`)
The owner's other Claude follows this work on GitHub, so every step must be visible there.
- All Blender, map and asset work happens on `asset-pipeline` (made from `main`). No gameplay code (`src/`), place
  edits or Phase branches from this work. Tools, paths and rules: `Assets/PIPELINE.md`.
- **After every step**, add a dated entry at the **top** of `Assets/PROGRESS_ASSETS.md` (same style as `PROGRESS.md`):
  what was done, what was tested and the result, problems, what's next.
- **Previews for every visual step** in `Assets/Previews/<date>_<step-name>/`: PNG or JPG, at most 1600 px wide,
  under 1 MB each. Cars: front, side, rear and three-quarter renders. Map: top-down views. Plus browser screenshots.
  No account names or private screens in them.
- Everything else big (.blend, .fbx, .glb, textures, OSM/elevation data, node_modules) stays out of git
  (`.gitignore`); only `Assets/Previews/` images are committed.
- **Commit and push to `asset-pipeline` at the end of every step**, with a clear message.

## Map v2 (`Assets/City/Map`)
- **The PC belongs to the people who use it (owner, 2027-01-02).** Never ask anybody to keep Studio in front or to leave the PC alone, and never wait for that. No watcher that starts a test by itself when the PC is idle or Studio comes to the front; nothing may bring Studio to the front or move the mouse.
  - Tests run in the background at the 15 fps Studio has there: heights, lips, getting stuck, collisions, tracks, errors, counts, script times. Drives up to 150 that way; say "tested at 15 fps" in the log.
  - What really needs Studio in front (fps values, pictures): leave it out, write "open: needs Studio in front" in the log and **go on with the next step**. It never holds up a build, a save or a publish.
  - These open points are collected and done in one go of at most 5 minutes, only when the owner or his friend says by himself that now is a good time. Otherwise fps and looks come from the iPad and laptop test after the publish.
- Map work (`Assets/City/Map`) runs on branch `map-v2`, not `asset-pipeline`.
- Place edits are allowed only in CarGame_MapV2 (place id 101347881120570), for map stages the owner approved (M1 approved 2026-12-17); never in the live place 118121598057756.
- `Assets/City/Map/Tools/*.py` is run by Claude in chat to regenerate data, never on this PC.
- The map Claude pushes data and tasks to `map-v2` directly. The current task is `Assets/City/Map/Docs/NEXT.md`. The three terrain PNGs in `Assets/City/Map/Data/` are committed (exception in `.gitignore`); other map binaries stay out.

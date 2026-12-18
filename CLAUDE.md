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

## Asset pipeline (branch `asset-pipeline`)
The owner's other Claude follows this work on GitHub, so every step must be visible there.
- All Blender, map and asset work happens on `asset-pipeline` (made from `main`). No gameplay code (`src/`), place
  edits or Phase branches from this work. Tools, paths and rules: `Assets/PIPELINE.md`.
- **After every step**, add a dated entry at the **top** of `Assets/PROGRESS_ASSETS.md` (same style as `PROGRESS.md`):
  what was done, what was tested and the result, problems, what's next.
- **Previews for every visual step** in `Assets/Previews/<date>_<step-name>/`: PNG or JPG, at most 1600 px wide,
  under 1 MB each. Cars: front, side, rear and three-quarter renders. Map: top-down views. Plus browser screenshots.
  No account names or private screens in them.
- **Car exports are committed too:** .fbx, .glb, .png and .jpg in `Assets/Cars/*/Export/`, at most 25 MB per file
  (see `Assets/PIPELINE.md`).
- Everything else big (.blend, `Assets/Cars/*/Source/`, other .fbx/.glb/textures, OSM/elevation data, node_modules)
  stays out of git (`.gitignore`).
- **Commit and push to `asset-pipeline` at the end of every step**, with a clear message.

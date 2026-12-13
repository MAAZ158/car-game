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

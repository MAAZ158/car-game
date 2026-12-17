# NEXT: find out why the player doesn't spawn at their dealership

Updated by the owner's map Claude, 17 Dec 2026. Diagnose first, report, and only fix with the minimal change described in step 4.

Place 101347881120570 only (STOP if PlaceId == 118121598057756). Branch map-v2. src/ untouched unless step 4 says so.

1. Edit-mode check (read only):
   - The list of `CollectionService:GetTagged("DealershipPlot")`: count, and the full path of each. All 25 must be in workspace.City.Plots, none in ServerStorage.
   - `workspace.Dealerships`: the child names. Each PlotId must have a model of that name containing a `PlayerSpawn` part.
   - The SpawnLocation objects anywhere in workspace: path, position, Enabled, Neutral. Any leftover from the old map or a default Baseplate SpawnLocation?
   - Is `workspace.StreamingEnabled` on? Report StreamingMinRadius and StreamingTargetRadius.
2. Play test (server + 1 client) for 30 s:
   - Report: the player's PlotId attribute; where the character actually stands at 2 s, 5 s and 15 s; the plot's PlayerSpawn position; whether the character fell (Y < −50) or was reset.
   - Report every warning or error, especially from DealershipService.
3. Report the cause in one line.
4. Fix (only if the cause is one of these):
   - A leftover SpawnLocation → move it to ServerStorage.OldMap, don't delete it.
   - A missing or misnamed PlayerSpawn or Dealerships model → re-run tools/BuildDealerships.luau.
   - Terrain or a plot not loaded in time under streaming (the character arrives before the ground) → STOP and report. Don't edit src/; I'll decide the fix.
   - Anything else → STOP and report.
   Then repeat step 2 and confirm 3 spawns in a row land on the PlayerSpawn.
5. Tell me to save the place. PROGRESS_ASSETS.md entry at the top. Commit "Map M1: spawn diagnosis" (and the fix, if any). Push.

DO NOT: edit src/ (unless I say so later); delete anything; run tools/BuildCity.luau; publish; edit this file.

REPLY FORMAT (nothing else):
## Edit-mode check — tags | Dealerships | SpawnLocations | streaming
## Play test — PlotId | positions at 2/5/15 s vs PlayerSpawn | errors
## Cause — one line
## Fix — what changed (or "none, stopped")
## Commit — hash

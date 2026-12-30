Task: driving-5
Branch: driving (exists on origin)
Status: READY

# Put the new driving into the test place, so both of you can drive it

For the friend's PC. The owner tuned the driving on his laptop: new drift, shorter slide after it, cars that stay on their wheels, a bumper box against rails and walls, cinematic night colours. All of it is on `driving` (top entries of `PROGRESS.md`). Scripts only: the map stays as it is.

## Steps
1. Ask whether map work is running, and whether CarGame_MapV2 is saved with `TestSave` off. Wait if not. Backup of the place first (CLAUDE.md).
2. Pull `driving`; if `origin/driving-exit` (after a drift the car goes where its nose points) isn't in it yet, merge it. Open **CarGame_MapV2** (101347881120570), serve this branch with Rojo for that place only (CLAUDE.md, "Rojo"). Check in Studio that `HandlingLogic`, `LookController` and `Config.Stability` have arrived, and that the client scripts of the map in the place are still there.
3. `TestSave = true` locally, never committed. Short solo playtest, 10 minutes at most: a car spawns with a `CarBumper` part, one drift, one rail at 45 degrees with the Shiden, one kerb, in and out of a dealership garage and a tunnel, "Cinematic colours" on and off. No errors.
4. Tell your user he can drive now in Studio (Play).
5. Ask him whether to publish CarGame_MapV2 with the test save on, so that both can drive online. Only on his yes: check `DataService.TestSave` in a playtest, publish only that place, close its old servers.
6. Give him this list for the drive with the owner: head-on, T-bone and rear-end at speed (nobody on the roof); a chase with rams on a drifting car (each ram counts once, also right when the drift button is let go) and drifts close past it (none counted); one drive on a phone.
7. After the drive: `TestSave` off again, save the place. **Before the next map task, serve the map's own branch again as usual.**

## Limits
Change no numbers and no map. A plain bug: fix it on `driving` and say so. Don't merge into other branches.

## Report
What works, what doesn't, whether it was published; short entry in `PROGRESS.md`, commit with `[task driving-5]`, push `driving`.

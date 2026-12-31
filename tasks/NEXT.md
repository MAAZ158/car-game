Task: freecam-pc
Branch: driving-release (exists on origin)
Status: READY

# Free cam for recording reels, on the friend's PC (about 10 minutes)

The free cam is on `driving-release` and works on the owner's laptop. It exists only in Studio (`RunService:IsStudio()`): nothing to publish, players never get it.

## Steps
1. Ask your user: is no map task running? Place CarGame_MapV2 (101347881120570) only; **STOP if `PlaceId == 118121598057756`**. Pull `driving-release`, serve it with `servePlaceIds` for this place only.
2. Playtest with `TestSave` on (local, never committed). Check:

| Check | Target |
|---|---|
| F7, and F4 > Cam > Free cam | On and off; normal camera and walking back afterwards |
| W A S D, E, Q, right mouse button, Shift, Ctrl | Fly and look |
| F, G | Follows a driving car; stops |
| 1, 2, P | Glides between two saved spots |
| H | Hides all menus, **and brings every one back** |
| Z, X, R, Space | Zoom, level, freeze |
| 9 s without input in the free cam while sitting in a car | The showcase camera doesn't take over |

3. Fix what fails, only in `FreeCam.luau`, the Cam row, or the start condition of the showcase camera.
4. `TestSave` off, save the place. **Don't publish.**

## Report
A line per check in `PROGRESS.md`, commit with `[task freecam-pc]`, push `driving-release`. Tell your user the keys: F7 on and off, right mouse button to look, F to follow a car, H to hide the menus, 1, 2 and P to glide. To film, start a two-player test: one window drives, the other films.

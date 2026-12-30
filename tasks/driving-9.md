Task: driving-9
Branch: driving (exists on origin)
Status: OWNER (the owner does this one on his own laptop; on any other PC there is no new task)

# The complete look, round 2: highlights, black cars, finer sparkle

Continues `driving-8` in the same place copy (its limits and its "The look" part still hold: `tasks/driving-8.md` on `driving-beauty`). Round 1 verdict: with `LightingStyle` Soft, lamps leave no highlights on paint; black cars are a silhouette; sparkle too coarse; rims grey; no beams, glow or flames (ids were missing).

## New on `origin/driving-beauty`
- Finer, weaker `Paint_Flake`. Ids that are filled in `LookAssets` are final.
- Studio lamps stand behind the car as the camera sees it and move with the view, stronger on dark paint, and stay on at 45 % while driving.

## Steps
1. Commit your round 1 changes locally first (smoke 60, blur disc, passing lamps 1.1), then merge `origin/driving-beauty`, keep your numbers. Take its `LookAssets`. Upload and publish nothing.
2. Backup, then set `LightingStyle` to **Realistic in the local copy only**. Before that, take the pictures below with Soft, so the owner can compare.
3. Run `GlossPaint` again (new sparkle, metal rims). Fill `EXHAUST` per car.
4. Same camera, night, black Kitsune, white Kaze RS, one coloured Shiden: front three-quarter, rear three-quarter, side at speed. Soft against Realistic.
5. Tune yourself, at most 4 rounds, by looking at the pictures:

| Problem | Turn |
|---|---|
| Black car still a silhouette | `STUDIO_RIM`, `STUDIO_DARK`, then the lamp positions |
| Lit pool on the ground around the car | lower `STUDIO_KEY`, lamps higher |
| White car too bright, or anything harsh | `STUDIO_RIM` down, `STUDIO_DARK` up |
| City too bright or too dark with Realistic | only note it, the owner decides |

6. Test what round 1 left open: passing lamps gliding over the body, beams, glow, flames, rim blur, smoke at 60, shadow under the car (picture from the side at road height), Low effects, chase and menu exclusion.
7. Frame rate, same spot, 30 s each: Soft and Realistic; standing, driving, 4 cars drifting; also graphics quality 3 as a stand-in for a phone.
8. Show the owner Soft and Realistic side by side.

Stop after 45 minutes. Report like `driving-8`. After his approval: `PROGRESS.md`, previews, commit with `[task driving-9]`, push `driving`.

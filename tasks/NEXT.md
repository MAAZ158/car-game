Task: driving-8
Branch: driving (exists on origin)
Status: OWNER (the owner does this one on his own laptop; on any other PC there is no new task)

# The complete look: cars that are breathtaking to look at, standing and driving

Owner, 30 Dec: "perfect these car visuals to the point that it looks absolutely breathtaking to just look at cars and when they're driving." His 11 keywords (`Assets/Look/KEYWORDS.md`) are the measure. This replaces `driving-6` and `driving-7`: everything together, then he looks once. All code is on `origin/driving-beauty` (contains paint and motion), compiled, **never run in Studio**: expect to fix small things.

## Steps
1. Laptop, local copy `game file.rbxl`, Rojo for that file only, never publish, upload nothing. Keep a copy of the place first. Merge `origin/driving-beauty` into `driving` (`LookAssets.luau`: take the branch's version). If the owner approved values in `driving-6`, keep his.
2. Check that every filled id in `LookAssets` loads in Play. An empty one switches its effect off, that's no fault.
3. Edit mode: run `tools/GlossPaint.luau`: 18 cars, none with 0 painted parts or 0 other surfaces. Look at a rim, the glass and a tyre up close; a colour chosen in the garage must still show on rims and paint.
4. Playtest, night first, then day: Kaze RS, Kitsune, Shiden; one dark, one bright paint colour. Work through the table, fix, repeat. **Look at screenshots yourself and judge them against the look below**, don't only check that things exist.
5. Show the owner, tune with him, then report.

## The look
Dark teal night. The car is the brightest, sharpest thing in the picture: crisp highlights along shoulders and roof, sparkle in the paint, polished rims, firm on the road. At speed, lights glide over the body and the world streaks while the car stays sharp. Warm light, never harsh white, nothing that flashes.

| Part (file) | Target |
|---|---|
| Paint, rims, chrome, discs, tyres, glass (`GlossPaint`) | Each reacts to light differently; right colours; no black or white parts; rims also fade correctly under the blur disc |
| Shadow under the car (`CarShadowController`) | Soft, stays under the car, follows slopes, no flicker |
| Passing lamps (`CarBeautyController`) | Night, own car: highlights slide over the body, front to back; no pops, no flashing, the pools on the road look like street light |
| Studio lamps | Night, standing: warm in front, teal behind, shape easy to read, no hard spot on the ground |
| Beams and glow | Soft edges, start at the lamps, none by day; glow only when you look at the front; not blinding |
| Boost flames | At the real exhausts: measure per car and fill `EXHAUST` (CarId -> right-hand position from the DriveSeat); only during the boost. If a car has one central exhaust, x = 0 |
| Showcase camera | After 8 s without input in a standing car; slow, smooth, never inside walls or the car; any key, click or stick ends it at once and the normal camera is back; not in a chase, menu, cutscene or photo mode; setting "Showcase camera" works |
| Tyre smoke, skid marks (`MotionController`) | Thick and soft, only when sliding, starts within 0.2 s; streaks of the mark run along the road; no line across a gap |
| Rim blur, wider view, streaks | From about 60 km/h, smooth in and out; streaks only above 110 studs/s, under all menus |
| Low effects on | Lamps, beams, flames off, thin smoke; game looks normal |
| Frame rate | Same spot, 30 s, clean Output: standing, driving, 4 cars drifting. At most 8 fps less than with Low effects |

If the frame rate misses: fewer `BEAM_CARS`, then `SMOKE_RATE`, then `MOST`.

**Check once and report, don't change:** `Lighting.LightingStyle` and `PrioritizeLightingQuality` in the place. Highlights of lamps on paint need `Realistic`. If it isn't, tell the owner and show him the difference in his local copy only.

## Limits
No handling, drift, car stats or map. Brake lights stay as approved. Stop after 60 minutes with what you have.

## Report
Each keyword 1, 2, 4, 5, 6, 8, 10, 11: visible, yes or no, and what is missing. The table with results, changed numbers, fps. Pictures in `Assets/Previews/<date>_beauty/`: front and rear three-quarter at night, side at speed, drift from behind, a rim up close, one by day. `PROGRESS.md`, commit with `[task driving-8]`, push `driving`.

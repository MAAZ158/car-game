Task: look-upload
Branch: driving-motion (exists on origin)
Status: OWNER (the owner uploads the pictures himself; friend: nothing to do)

# Upload 7 small pictures for the look of the cars (5 minutes, no Studio work)

For the friend's PC. The owner tests the visuals on his laptop, but his account can't upload, and Studio doesn't load local pictures in Play. Nothing in the place or the map changes, so map work can stay open.

## Steps
1. Check out `driving-motion` in a separate worktree, so the map folder stays as it is.
2. Ask your user: "May I upload 7 pictures (car paint, shadow, smoke, skid mark, rim, streaks) to your Roblox account?" Only on his yes, upload these from `Assets/Look/`, the same way as the car pictures (`Assets/PIPELINE.md`; as Decal, then use the **image** id, not the decal id):

| File | Key in `src/shared/LookAssets.luau` |
|---|---|
| `Paint_Rough.png` | `PaintRough` |
| `Paint_Flake.png` | `PaintFlake` |
| `Car_Shadow.png` | `CarShadow` |
| `Tyre_Smoke.png` | `TyreSmoke` |
| `Skid_Mark.png` | `SkidMark` |
| `Rim_Blur.png` | `RimBlur` |
| `Speed_Streaks.png` | `SpeedStreaks` |

3. Check for each that moderation has passed. **If Roblox offers it, let anyone use the pictures** (open use), because the owner's place copy doesn't belong to this account.
4. Fill in the keys as `"rbxassetid://<id>"`, change nothing else, commit with `[task look-upload]`, push `driving-motion`.

## Report
The 7 ids, and any picture that was refused.

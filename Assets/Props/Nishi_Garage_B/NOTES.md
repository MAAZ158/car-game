# Nishi_Garage_B
Second design of the Nishi tuning garage, after Maaz's picture (`NISHI_BUILDINGS.md` row 1). Built at the same time as the owner's `Nishi_Garage`, which stays as it is. 12.60 x 9.80 x 6.72 m = 45 x 35 x 24 studs, same size as the first design, front -Y, pivot at the foot in the middle.
- **Look:** corrugated steel walls on a concrete base, grey gable roof with rust, two vents and two hatches, two open doors (4.20 wide, 3.64 high) with rolled-up doors, blank worn sign with a lamp, fan units, louvres, pipes, meter boxes, rain pipes, grey side door.
- **Room:** two-post car lift, engine on a red stand, tool wall, workbench, tool chests, tyres, barrels, shelf, red steel frames, six hanging tube lamps, yellow floor lines.
- **Three colours, one mesh:** `Nishi_Sheet` (rust red), `Nishi_Sheet_Teal`, `Nishi_Sheet_Ochre` as `ColorMap` on `Body`.
- **Shared `Nishi_Sheet`:** made here by `_Nishi/nishi.py` (`nishi_sheet()`), for all Nishi models: corrugated steel in six colours, roofing, plaster, tiles, concrete, roller door, windows lit and dark, blank sign, flat colours, with emissive. With `Nishi_House` the tiles became pale, the plaster cleaner, and window and door pictures were added; this garage uses none of them. **Frozen from now on:** use its strips, don't change them; new cells only at the end, then update the file in every finished model.
- **Differs from the picture:** doors wider and floor edge lower, so cars get in; the yellow lines are added.
- **Parts:** `Body` 1,629 triangles (Precise), `Rooms` 2,445 (no collision), `Lamps` 136 (Neon 255, 200, 125). Total 4,210 of 4,500.
- **Free for cars:** `build.py` stops if anything stands in a door or in the 2.16 m wide lane behind it. Cars and players pass through the lift and the furniture. **Test at import:** drive in through both doors.
- **Glow, by hand at import** (not in `studio.json`): `EmissiveMaskContent` = `Nishi_Sheet_Emissive`, tint 255, 255, 255 on `Body`; `Room_Sheet_Emissive`, tint 255, 214, 158 on `Rooms`. Start with strength 0.4 by day and 1 at night.
- **Textures:** `Room_Sheet` is the same file as in the other models. Upload each sheet once. `Nishi_Garage_B_Palette` is not needed.
- Checks passed, not tested in Roblox or on a phone.

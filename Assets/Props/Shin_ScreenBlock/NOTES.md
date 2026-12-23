# Shin_ScreenBlock

Number 5 of `SHINBAYA_BUILDINGS.md`. **Look approved by Maaz on 2026-12-23, not exported yet:** it waits for the shared `Shinbaya_Sheet.png`. Until then it uses the stand-in sheet `Shin_Tower_Draft.png` from `_ShinTowers/tower.py`.

- **After Maaz's picture:** curved front with one giant curved screen, louvre band with a light line on top, colour column on the right side, plain back, cooling units and a stair house on the roof.
- **Walls:** 110 x 80 x 170 studs, pivot in the middle of the walls on the ground, front -Y. The curve is 4 m deep and lies inside the footprint: its middle touches the front line, the front corners are 4 m behind it. **Triangles:** 2,399 of 2,500.
- **Limits:** the build stops if anything goes past the owner's limits, or if the roof floor does not face up. The roof over the door is above 5 m, where 1.20 m is allowed.
- **Parts:** exactly those of the list. `Neon_A`: light line on top, line over the shops, half of the column. `Neon_B`: edge of the door roof, other half of the column.
- **Screen:** about 22.1 x 28.6 m (width : height 0.77), curved, picture mapped 0 to 1. Picture `Shin_Screen_C.png` is invented (slanting brush strokes).
- **Collision:** `box`, as the list asks. With the curved front this leaves an invisible corner up to 4 m deep at both front corners; `hull` would follow the curve (question in `ASK_BEFORE_IMPORT.md`).
- **To finish:** change over to the shared sheet as described in `Shin_NeonTower/NOTES.md` (now 12 panes by 5 floors on one glass pattern), then set `approved` and build. Not tested in Roblox.

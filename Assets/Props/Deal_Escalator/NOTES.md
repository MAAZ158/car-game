# Deal_Escalator

One escalator lane for all dealerships (`DEALERSHIP_INTERIOR.md`, model 4), after Maaz's picture: warm stone sides, clear glass, bronze handrails round both ends, gold line at the first step, closed underneath. V1 rises 5.32 m (19 studs, ground floor), V2 3.92 m (14 studs, upper floors). Look approved by Maaz on 2026-12-24.

- **Size (studs):** V1 6.2 x 33 x 22.9, V2 6.2 x 33 x 17.9; inner width for the steps 4.0. Rises towards +Y. **Triangles:** 1,121 each.
- **Pivot:** on the floor at the first step (the first bend, where the flat 3 studs end), not the middle of the lane. The lane reaches 3 studs in front of it and 30 studs behind it: for a lane from z -10 to 23 in the plot, the pivot stands at z -7.
- **No steps:** they are made by the game. The line of the steps: flat at 0 from -3 to 0 studs, straight up to 19 (or 14) at 27 studs, flat to 30. The stone stands 0.6 studs above that line. The dark steps in the pictures are not part of the model.
- **Parts:** `Side_L` and `Side_R` (stone and handrail, `hull` collision up to the rail, so nobody falls off; a box would block the space under the high end), `Under` (stone underneath, no collision), `Glass` (see-through, no collision), `Gold` (Neon line, no collision).
- Textures: the shared `Deal_Sheet` (same file as `Deal_Reception`) and `Deal_Escalator_Glass.png`. `Deal_Escalator_Palette.png` is not needed.
- Not tested in Roblox or on a phone.

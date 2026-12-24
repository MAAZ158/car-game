# Deal_Lounge

Lounge for the dealerships (`DEALERSHIP_INTERIOR.md`, model 6), after Maaz's picture: two sofas facing each other over a white marble table with a flower vase, on a thin rug. Look approved by Maaz on 2026-12-24.

- **Size (studs):** 10 x 17.5 x 3. The sofas face each other along Y (the long side). Pivot on the floor in the middle. **Triangles:** 2,115.
- **Colours:** sofas and rug use one light fabric picture and get their colour from `SurfaceAppearance.Color` (the tint). Teal (in the file): 33, 79, 79. Cognac for the right lounge: 158, 61, 23. Set it on `Sofa_A` and `Sofa_B`. Rug: 194, 176, 156. The light pillows are in `Details` and keep their colour.
- **Parts:** `Sofa_A`, `Sofa_B`, `Table` (`hull` collision), `Rug` and `Details` (legs, light pillows, vase, flowers; no collision).
- The hull of a sofa also fills the space above the seat: players cannot sit deep in it. For real seats use `precise` or a few boxes, and Seat objects.
- Textures: the shared `Deal_Sheet` (same file as `Deal_Reception`) and `Deal_Lounge_Fabric.png` (512, repeats every 0.6 m; the woven cell of the shared sheet was too coarse for a whole sofa). `Deal_Lounge_Palette.png` is not needed.
- Not tested in Roblox or on a phone.

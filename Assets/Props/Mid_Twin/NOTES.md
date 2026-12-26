# Mid_Twin
Midtown twin towers after the owner's picture (`MIDTOWN_BUILDINGS.md` row 5). 53.20 x 16.80 x 64.4 m = 190 x 60 x 230 studs, front -Y, pivot at the foot. Kit `_Midtown/midtown.py` (shared `Mid_Sheet`).
- **Two towers, 16.80 x 16.80 each,** at x = -18.2 and 18.2. The **19.60 m between them stays free** for a road: nothing below the lower bridge (24 m).
- **Each tower:** a 6 m lobby of high glass in bronze frames with real furniture (reception, lifts, sofas, plants, ring lamp), stone at the back. Above it 16 floors of 3.6 m in rounded dark blue glass with lit windows from `Mid_Sheet`, a silver line at every floor, a silver ring at every fourth floor, and a silver roof edge.
- **Two curved glass bridges,** undersides at 24 and 46 m (the list; the picture has three), bowed 1.2 m towards the street. Pale deck, tinted glass, silver roof, a light line along the street side.
- **Parts:** 6,888 of 7,000 triangles. `Body` 4,500 (**precise** collision, cars drive through the gap), `Rooms` 1,812, `Trim_Light` 576 (Neon 120, 165, 200). Only `Body` has collision.
- **Glow, by hand at import:** `EmissiveMaskContent` = `Mid_Sheet_Emissive` and `Room_Sheet_Emissive`, strength 0.4 by day and 1 at night to start with. `Rooms` may be left out far away.
- **Differs from the picture:** square towers as the list says (the picture's are long), two bridges, no lobby block between the towers, and no modelled window bars (the bars painted on the glass stay, to keep within the triangle limit).
- Checks passed, not tested in Roblox.

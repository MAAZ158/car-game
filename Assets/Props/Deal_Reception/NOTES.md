# Deal_Reception

Round reception desk for all dealerships (`DEALERSHIP_INTERIOR.md`, model 1), after Maaz's picture: cream marble, bronze bands, thick ends, low worktop inside, light strip under the lower band. Look approved by Maaz on 2026-12-24.

- **Size (studs):** 12.8 x 11.4 x 4.0. **Triangles:** 1,460. The ring is 280 degrees; the opening at the back (+Y) is 5 studs wide.
- **Depth:** 3.18 m, the plan says 3.30 (inside the 5 %). A ring 3.60 m wide would need a narrower opening to be deeper.
- **Pivot:** the middle of the foot, which is 0.85 studs in front of the middle of the ring. To centre the ring on the round floor and under the ceiling ring, move the desk 0.85 studs to its front (-Y).
- **Parts:** `Body` (collision `precise`: a hull would fill the middle, where the staff stand), `Light` (Neon strip, no collision, one soft PointLight).
- **Shared sheet:** `Deal_Sheet.png` with normal, roughness and metal maps, from `../_Deal/deal.py`. It is locked from now on: the same files for all `Deal_*` models, upload them once. The metal map is an extra: without it the bronze looks like brown plastic.
- `Deal_Reception_Palette.png` is not needed: it only holds the colour of the Neon part.
- Not tested in Roblox or on a phone. The glow on the floor in the pictures comes from extra lamps and may be weaker in the game.

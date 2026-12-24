# Shin_Billboard
Lit advertising boards with our own patterns, no words, after Maaz's two Gemini sheets. Look approved by Maaz on 2026-12-25.
- **V1** wide board on two steel posts for a roof: 9.00 x 1.50 x 5.99 m = 32.1 x 5.4 x 21.4 studs, 696 of 700 triangles. Waves and circles, four lamps on arms, open frame and ladder behind.
- **V2** street board on one post: 2.00 x 0.40 x 3.48 m = 7.1 x 1.4 x 12.4 studs, 170 of 200 triangles. Slanting shapes, two small lamps. The sheet shows an 8 m sign with a walkway; the list asks for a small one, so the walkway and ladder are left out.
- Front -Y, pivot in the middle of the footprint on the ground. V1 needs a flat roof at least 7 m wide.
- **Parts:** `Body` (collision box), `Screen` (the picture, no collision), `Lamps` (neon, warm 200, 120, 70).
- **Screen at night:** it is a textured part, not Neon, because Neon hides the picture. Treat it like the `Screen` of Shin_ScreenBlock, or it stays dark at night. Both pictures are on one 1024 px file, `Shin_Billboard_Screen.png`: V1 the upper half, V2 the lower half.
- **V2 collision:** the box covers the free space under the board as well. For players to walk under it, set `Body` to Hull or PreciseConvexDecomposition.

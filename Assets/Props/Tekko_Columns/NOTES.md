# Tekko_Columns
Tekko refinery columns after the owner's picture (`TEKKO_BUILDINGS.md` row 8). 22.40 x 11.20 x 41.00 m = 80 x 40 x 146 studs, front -Y, pivot at the foot. Kit `_Tekko/tekko.py` (shared `Tekko_Sheet`). All sides seen.
- **Three steel towers on a concrete slab,** each with a wider foot: 27.2 m (x -7.4), 40.05 m (x -0.8) and 33.2 m (x 6.6). Twelve ring platforms in all (3, 5, 4), each with a yellow railing (hand rail, middle rail, posts) and a ladder up to the next one.
- **Pipes:** two between each pair of towers, one from the tallest tower down onto a lower pipe, five that go out from a tower and down to the slab, and two long pipes low along the slab on supports.
- **Lamps:** three warm lamps on every platform (36) glow from `Tekko_Sheet` (`lampglow`) in `Body`, because lamps on open ring decks can't be tied into one neon part. `Lamps` (Neon 255, 200, 125) is a warm line round the slab edge. Red lamps on all three tops: `Beacon` (Neon 255, 60, 45) on the tallest, the other two `beacon` colour in `Body`.
- **Parts:** 3,630 of 5,000 triangles. `Body` 3,586 (precise collision), `Lamps` 16, `Beacon` 28. Only `Body` has collision.
- **Glow, by hand at import:** `EmissiveMaskContent` = `Tekko_Sheet_Emissive` on `Body`, strength 1 at night.
- Railings are open faces (seen from outside). Checks passed, not tested in Roblox.

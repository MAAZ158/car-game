# Nishi_UsedCars
Office of a used car lot after the owner's picture (`NISHI_BUILDINGS.md` row 10). 14.56 x 8.40 x 5.60 m = 52 x 30 x 20 studs (built 14.60 x 8.59, the front step), front -Y, pivot at the foot. Kit `_Nishi/nishi.py`: shared `Nishi_Sheet` (Body), `Room_Sheet` (Rooms), own `Nishi_UsedCars_Glass.png`.
- **Outside:** worn cream corrugated walls on a concrete plinth, glass front 8.9 m wide with a double door and a step, wide flat mustard roof edge all round with a blank lit band in front, flat roof with three units. Wall units, meters and pipes on every side; doors with lamps at the back and on the left; windows at the back and on the right.
- **Real room:** one office: desk with screen, chair and visitor chair, cabinet, key board with coloured tags, a picture, two sofas round a coffee table, three plants, water stand; wooden floor, ceiling with six light panels.
- **Parts:** 1,580 of 4,000 triangles. `Body` 820 (precise collision), `Glass` 12 (box collision), `Rooms` 668 (no collision), `Lamps` 80 (Neon 255, 200, 125).
- **Glow at import:** `Nishi_Sheet_Emissive` on `Body` (lit band, door lamps) and `Room_Sheet_Emissive` on `Rooms` as `EmissiveMaskContent`, strength 0.4 by day, 1 at night.
- Checks passed. Not tested in Roblox.

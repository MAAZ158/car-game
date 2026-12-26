# Tekko_Furnace
Tekko Yard blast furnace after Maaz's picture (`TEKKO_BUILDINGS.md` row 2). 19.60 x 19.60 x 44.80 m = 70 x 70 x 160 studs, front -Y (big door), pivot at the foot in the middle, one variant.
- **Look:** round steel tower, narrower upwards, five ring platforms with yellow railings, glowing band near the foot all the way round with fire light on the steel above it, stack with red lamps and four rods. Warm wall lamps with their light on the wall.
- **Pipes:** nine thick pipes that bend down, eight to the ground, the one at the back to the lowest ring platform. Two upright vessels with small platforms, four pipe stands at the corners.
- **Differs from the picture:** slimmer, because the list is much taller for its width. Fewer thin pipes and ladders, because the triangle limit is full.
- **Parts:** `Body` 4,470 triangles (Hull), `Hot` 36 (Neon 255, 120, 40), `Lamps` 402 (Neon 255, 200, 125), `Beacon` 92 (Neon 255, 60, 45). Total 5,000 of 5,000, nothing can be added.
- **Collision** is one hull as the list says: nobody climbs it or walks between the pipes. Around the narrow top the hull is wider than the steel.
- **Textures:** `Tekko_Sheet` is the same file as in `Tekko_Hall`. Upload it once. `Tekko_Furnace_Palette` is not needed.
- **Kit:** `_Tekko/tekko.py` has new helpers for round things: `drum` (wall, also with lamp light), `deck` (ring platform with railing), `round_rail`, `pipe`, `bend`, `rib`. Made for chimney, silos, tanks, columns and cooling tower too. `Tekko_Sheet` is unchanged.
- **Glow, by hand at import** (not in `studio.json`): `EmissiveMaskContent` = `Tekko_Sheet_Emissive`, tint **255, 255, 255**. Start with strength 0.4 by day and 1 at night.
- Checks passed, not tested in Roblox or on a phone.

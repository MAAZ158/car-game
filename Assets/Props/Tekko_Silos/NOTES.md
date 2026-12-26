# Tekko_Silos
Tekko Yard silos after Maaz's picture (`TEKKO_BUILDINGS.md` row 4). 20.16 x 6.16 x 28.56 m = 72 x 22 x 102 studs, front -Y, pivot at the foot in the middle, one variant.
- **Look:** three concrete silos in a row with rust-red bands, one walkway with railings over all three, a lower walkway all round with lamp light on the walls under it, ladder with three small platforms at the right end (+X), big pipe up the back, thin pipes between the silos, doors and boxes at the foot on both long sides. Two red lamps on top.
- **Differs from the picture:** slimmer, because the list allows 6.16 m of depth for 28.56 m of height. Concrete darker and greyer (shared `concrete` strip). No ladder cage, no railings round the silo roofs, fewer pipes and lamps: the triangle limit is full.
- **Parts:** `Body` 1,367 triangles (Box), `Lamps` 132 (Neon 255, 200, 125, no collision). Total 1,499 of 1,500. The red lamps and the five lamps on the top walkway belong to `Body` and glow through the sheet: the list gives this model no `Beacon`.
- **Collision is one block** (Box, as listed): nobody can climb the ladder or walk between the silos.
- **Textures:** `Tekko_Sheet` is the same file as in the other Tekko models. Upload it once. `Tekko_Silos_Palette` is not needed.
- **Glow, by hand at import** (not in `studio.json`): `EmissiveMaskContent` = `Tekko_Sheet_Emissive`, tint **255, 255, 255**. Start with strength 0.4 by day and 1 at night.
- Checks passed, not tested in Roblox or on a phone.

# Tekko_Tank
Tekko Yard oil tank after Maaz's picture (`TEKKO_BUILDINGS.md` row 7). 15.12 x 15.12 x 10.08 m = 54 x 54 x 36 studs, front -Y, pivot at the foot in the middle, one variant.
- **Look:** round tank of five rows of worn pale steel plates on a round concrete plate, stairs that climb round the outside from the front left to the right side (+X) with a landing half way, yellow railings on the stairs and the roof, ladder at the back, two long wall pipes, roof pipe, vents, lids, small red hut. Warm lamps on all sides, three red lamps on top.
- **Differs from the picture:** brown chips and grey streaks instead of long orange rust runs, steel a bit lighter (shared `band_pale` strip, one strip per row of plates). No valve wheels or bolts, plain ladder. The triangle limit is full.
- **Parts:** `Body` 1,448 triangles (Hull), `Lamps` 52 (Neon 255, 200, 125, no collision). Total 1,500 of 1,500. The red lamps belong to `Body` and glow through the sheet: the list gives this model no `Beacon`.
- **Collision is one hull** (as listed): nobody can walk up the stairs.
- **Turning copies:** the stairs show which way it stands; turn neighbours by different angles so the row does not look copied.
- **Textures:** `Tekko_Sheet` is the same file as in the other Tekko models. Upload it once. `Tekko_Tank_Palette` is not needed.
- **Glow, by hand at import** (not in `studio.json`): `EmissiveMaskContent` = `Tekko_Sheet_Emissive`, tint **255, 255, 255**. Start with strength 0.4 by day and 1 at night.
- Checks passed, not tested in Roblox or on a phone.

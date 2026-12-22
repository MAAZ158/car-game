# Kiri_GrandTemple

Large three-storey red temple with black tiled roofs, after Maaz's photos.

- **Size:** 108.9 x 82.2 x 74.6 studs, front -Y. **Triangles:** 14,969 of 15,000.
- **Spot (confirmed 2026-12-23):** the biggest temple court, `temples[0]` in `kirigaoka_buildings.json`: middle at (2601.5, -1901), 124 studs free all round, so no house has to move. It is a third model beside `Kiri_TempleHall` and `Kiri_Pagoda`; on this court it stands in place of the white hall.
- **Ground:** the court falls about 24 studs from the houses in the north to those in the south, so roughly 7 studs under the temple. It needs a level terrace of about 115 x 90 studs. Front: south, towards the lower street (confirmed 2026-12-23).
- **Parts:** `Body` (precise: platform, stairs, veranda, ground floor; players can walk up the front and both side stairs and all the way round), `Roofs` (hull: everything from the lowest eave up), `Windows` (neon). No rooms inside, the doors don't open.
- The left side is not in the photos; it mirrors the right side. No lettering, no crest: the round emblem on the gable is a plain board.
- **Night:** tag `Windows` with `StreetLight` and set the Color3 attribute `NeonColor` to 255, 214, 148. Lanterns and the glow under the roofs: `../Kiri_Lantern_Temple/NOTES.md`.
- Not tested in Roblox yet (scale, walking up the stairs, SurfaceAppearance, glow).
- **Before importing:** ask the open questions in `Assets/Props/ASK_BEFORE_IMPORT.md`.

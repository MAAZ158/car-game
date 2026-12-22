# Kiri_Lantern_Temple

Big temple lanterns and the night lighting of all three temples, after Maaz's night photo.

- **V1** huge red paper lantern, 5.3 x 5.3 x 6.8 studs, 749 triangles. **V2** gold lantern, 3.3 x 3.3 x 5.4 studs, 581 triangles. Budget 800 each.
- **Parts:** `Body` (black caps), `Gold` (bands, hook), `Light` (neon), `Mark` (see-through skin: ribs and a cherry blossom, or the gold lattice). No lettering.
- **Colour of `Light` (RGB):** V1 red 255, 43, 23; V2 amber 255, 184, 87. The export is red for both: recolour V2. The small lanterns are `Kiri_Lantern_Chochin` V1, and V2 over the side stairs, with a red `Light` (255, 43, 23).
- **First (decided 2026-12-23):** put the lanterns and light strips on one temple only and test it on a phone. Add them to the other temples only if it runs well.
- **Where everything goes:** `placement.json` lists every lantern and light strip for `Kiri_GrandTemple` (17 lanterns, 22 strips), `Kiri_TempleHall` (7, 5) and `Kiri_Pagoda` (32, 16), in metres from each temple's origin. Place them with a script; divide by 0.28 for studs. The previews are made from this file.
- **Light strips** make the glow under the roofs: an invisible part as long as the strip and 1 stud wide, no collision, tag `StreetLight`, with a `SurfaceLight` on its top face: colour 255, 188, 127, Angle 100, Range 24, Shadows off. Start at Brightness 3 (white temple 1.5) and adjust by eye.
- **For phones:** only the big lanterns keep their PointLight. Take it out of the small ones; the strips light the walls already. If it is still heavy, drop the strips at the back first.
- Lanterns hang at least 5.5 studs above where players walk.
- Not tested in Roblox yet: the glow there will differ from the Blender pictures.
- **Before importing:** ask the open questions in `Assets/Props/ASK_BEFORE_IMPORT.md`.

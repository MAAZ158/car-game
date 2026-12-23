# Shin_Station

Number 11 of `SHINBAYA_BUILDINGS.md`, the train station. Look approved by Maaz and by the owner on 2026-12-24, exported.

- **After Maaz's picture:** long hall with a curved roof, see-through glass front with a big clock (no numbers), flat roof over set-back doors, skylight, both short ends open for cars.
- **Walls:** 260 x 96 x 64 studs, pivot in the middle on the ground, front -Y. **Triangles:** 4,652 of 6,000.
- **Lane:** both openings are 60 studs wide and 33 high. The build stops if anything stands in the lane. Shops, ticket gates and ticket machines stand along the back wall.
- **Front doorways:** four without glass, 5.5 studs wide: enough for a player, too narrow for a car (7.2).
- **Parts:** the five of the list, plus two extra ones (the owner agreed on 2026-12-24):
  - `Trim` (posts, bars, ribs, canopy, clock rim; no collision), so the precise collision of `Body` stays simple and cars don't catch on it.
  - `Glass` (see-through, alpha in `Shin_Station_Glass.png`, AlphaMode `Transparency`, `CastShadow` off). Its precise collision keeps players from walking between the bars.
- **Colours:** `Neon_A` is the roof edge, `Neon_B` the frames round the openings; white in the model, turquoise and pink in the preview. The guards are orange and black because they glow with `Shops`; the shared sheet has no yellow.
- **Floor:** 0.18 studs thick, sloped at the openings. **Owner, 2026-12-24:** make the ground flat under the station, with gentle ramps at both ends if needed. Before placing it, the map Claude checks that there is enough room to drive in and out at speed next to the sky tower. If there is not, the owner sees the options first.
- **Real lights:** four warm ones in the hall (owner's yes, 2026-12-24). They are not in the FBX: add them when placing the station, and check them in the phone test. Each is a `PointLight` in a small invisible part, anchored, no collision, tag `StreetLight` without `NeonColor`, so `LightingController` switches it on at night. Colour 255, 214, 160, Range 60, Shadows off, start at Brightness 2. Studs from the pivot: x -96, -32, 32 and 96; middle of the depth; 39 up. See `with_and_without_lights.jpg`.
- **Joins:** the glowing pieces are joined inside the walls, roof and posts, because the hall is open.
- **After importing:** drive through at top speed and look for invisible walls. Not tested in Roblox.

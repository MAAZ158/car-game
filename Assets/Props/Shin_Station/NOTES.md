# Shin_Station

Number 11 of `SHINBAYA_BUILDINGS.md`, the train station. **Look approved by Maaz on 2026-12-24, not exported yet:** it waits for the owner's answers in `ASK_BEFORE_IMPORT.md`.

- **After Maaz's picture:** long hall with a curved roof, see-through glass front with a big clock (no numbers), flat roof over set-back doors, skylight, both short ends open for cars.
- **Walls:** 260 x 96 x 64 studs, pivot in the middle on the ground, front -Y. **Triangles:** 4,652 of 6,000.
- **Lane:** both openings are 60 studs wide and 33 high. The build stops if anything stands in the lane. Shops, ticket gates and ticket machines stand along the back wall.
- **Front doorways:** four without glass, 5.5 studs wide: enough for a player, too narrow for a car (7.2).
- **Parts:** the five of the list, plus two extra ones that the owner has to agree to:
  - `Trim` (posts, bars, ribs, canopy, clock rim; no collision), so the precise collision of `Body` stays simple and cars don't catch on it.
  - `Glass` (see-through, alpha in `Shin_Station_Glass.png`, AlphaMode `Transparency`, `CastShadow` off). Its precise collision keeps players from walking between the bars.
- **Colours:** `Neon_A` is the roof edge, `Neon_B` the frames round the openings; white in the model, turquoise and pink in the preview. The guards are orange and black because they glow with `Shops`; the shared sheet has no yellow.
- **Floor:** 0.18 studs thick, sloped at the openings. The ground must be flat with it at both ends.
- **Lights:** none in the model. The hall is dark at night without some; the preview uses four warm lights 11 m up. See `with_and_without_lights.jpg`.
- **Joins:** the glowing pieces are joined inside the walls, roof and posts, because the hall is open.
- **To finish:** set `approved` and build. After importing, drive through at top speed and look for invisible walls. Not tested in Roblox.

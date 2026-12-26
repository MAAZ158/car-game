# Tekko_Sphere
Tekko gas sphere after the owner's picture (`TEKKO_BUILDINGS.md` row 9). 11.76 x 11.76 x 13.44 m = 41 x 41 x 48 studs (built 11.48 wide), front -Y, pivot at the foot. Kit `_Tekko/tekko.py` (shared `Tekko_Sheet`). All sides seen.
- **Sphere** 9.2 m across (middle at 7.0 m), weathered steel plates with seams, 16 facets. An outlet underneath, a nozzle on top with a red lamp (`beacon` colour of the sheet: the list has no `Beacon` part for the sphere).
- **Six legs** on concrete feet with diagonal braces between them.
- **Platforms:** one round the middle at 8.2 m (out to 5.85 m) and a small one on top at 11.05 m, both with yellow railings. **Two-flight stair** on the +x side: ground, landing at 4.1 m, middle platform.
- **Lamps:** six warm lamps on yellow poles, four on the middle platform and two on top (`Lamps`, Neon 255, 200, 125).
- **Parts:** 1,388 of 1,400 triangles. `Body` 1,272 (**hull** collision as the list says, so the space under the sphere is solid), `Lamps` 116.
- **Glow, by hand at import:** `EmissiveMaskContent` = `Tekko_Sheet_Emissive` on `Body` (red lamp), strength 1 at night.
- Checks passed, not tested in Roblox.

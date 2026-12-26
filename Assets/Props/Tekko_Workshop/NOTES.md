# Tekko_Workshop
Tekko Yard car workshop after Maaz's picture (`TEKKO_BUILDINGS.md` row 12). 42.00 x 14.56 x 10.64 m = 150 x 52 x 38 studs, front -Y (three doors), pivot at the foot in the middle, one variant.
- **Look:** long hall with three gables, ribbed red sheet in a steel frame on concrete feet, lit windows, blank sign with three lamps, yellow-black guards at the doors, roof vents, skylights, red lamps. Both ends have a platform with yellow railings and a caged ladder. The back has doors, pipes and an air conditioner.
- **Doors:** three, always open, 6.20 x 5.60 m each. `build.py` stops if anything stands in one of them. The slab is 0.10 m high.
- **Garage:** one room behind all three doors, 9.9 m deep: two car lifts, tool boards, benches, cabinets, tyre racks and stacks, shelves, barrels, roof trusses, six tube lights.
- **Three colours, same shape:** `Tekko_Sheet` (red, as in the picture), `Tekko_Sheet_Red` (rust red), `Tekko_Sheet_Green` (grey-green). Swap the ColorMap of `Body`, all other maps stay (`ColorMapVersions` in `studio.json`). Only the ribbed wall sheet changes. **They fit `Tekko_Turbine` too**, because it uses the same sheet. Made by `tekko_tones()` in `_Tekko/tekko.py`; `Tekko_Sheet` itself is unchanged.
- **Differs from the picture:** doors narrower and taller, building flatter (the list's sizes). Sign greyer, garage things simpler.
- **Parts:** `Body` 3,285 triangles (Precise), `Rooms` 2,207 (no collision), `Lamps` 496 (Neon 255, 200, 125). Total 5,988 of 6,000, nothing can be added. The red lamps are the sheet's `beacon` colour in `Body`, because the list has no `Beacon` part here.
- **Collision:** walls, floor slab and roof are solid; lifts and furniture are not. **Test at import:** drive a car through each door. If the Precise shape closes a door, turn off the collision of `Body` and use invisible blocks for the walls.
- **Glow, by hand at import** (not in `studio.json`): `EmissiveMaskContent` = `Tekko_Sheet_Emissive`, tint 255, 255, 255 on `Body`; `Room_Sheet_Emissive`, tint 255, 214, 158 on `Rooms`. Start with strength 0.4 by day and 1 at night. The garage is a little dark at night: a warm light under some of the tube lights helps.
- **Textures:** `Tekko_Sheet` and `Room_Sheet` are the same files as in the other models. Upload them once. `Tekko_Workshop_Palette` is not needed.
- Checks passed, not tested in Roblox or on a phone.

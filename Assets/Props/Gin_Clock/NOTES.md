# Gin_Clock
Ginmon corner building with a clock tower, after the owner's picture (mirrored, so the glass corner faces the +x street as the list asks). 22.40 x 22.40 m, main block 17.9 m, tower to 33.6 m = 80 x 80 x 64 studs, tower 120 studs. Front -Y, pivot at the foot. Kit `_Building/building.py`.
- **Two street sides:** front -Y and **+x in Blender** (in Roblox the building's left, -X). Left and back are marble, the back has small windows.
- **Clock tower:** marble shaft on the front-left corner from the ground, bronze cap, glowing edge lines, clocks (bronze ring, lit dial, hands) on the front and on the +x side, crown of ten bronze rods.
- **Rooms, real furniture:** ground floor car showroom with reception and sofas; floor 1 jewellery (watch cases) and lounge; floor 2 restaurant and office. Open frames, no panes.
- **Parts:** `Body` 3,162 triangles (box collision), `Panels` 18, `Rooms` 4,598, `Trim_Light` 584 (Neon 200, 120, 70). Total 8,362 of 10,000. Only `Body` has collision.
- **Rooms** may be left out far away (more than half of the triangles).
- **Glow, by hand at import:** `EmissiveMaskContent` = `Gin_Sheet_Emissive`, `Room_Sheet_Emissive`, `Deal_LightPanel_Emissive`, strength 0.4 by day and 1 at night to start with.
- Shared textures `Gin_Sheet`, `Room_Sheet`, `Deal_LightPanel`. Checks passed, not tested in Roblox. Red carpet and display car come from the map script.

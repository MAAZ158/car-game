# Gin_Boutique
Ginmon boutique after the owner's picture: narrow marble and bronze town shop. 9.52 x 10.08 x 12.90 m = 34 x 36 x 46 studs, front -Y, pivot at the foot. Kit `_Building/building.py`.
- **One street side:** front -Y. Sides and back are plain marble (stands in rows). A bronze step at the back balances the curved canopy at the front.
- **Front:** curved bronze canopy with a glowing line over the glass shopfront and door; round-arched windows on floors 1 and 2 (V1 two a floor, panel strips both sides; V2 three narrower a floor, one panel strip on the right).
- **Rooms, real furniture:** ground floor boutique (clothes rails, shelves, tables); floor 1 boutique; floor 2 gallery. Open frames, no panes.
- **Parts:** V1 3,185 / V2 3,499 of 3,500 triangles. `Body` 1,822 / 2,092 (box collision), `Panels` 24 / 16, `Rooms` 1,010 / 1,012, `Trim_Light` 329 / 379 (Neon 200, 120, 70). Only `Body` has collision.
- **Rooms** may be left out far away.
- **Glow, by hand at import:** `EmissiveMaskContent` = `Gin_Sheet_Emissive`, `Room_Sheet_Emissive`, `Deal_LightPanel_Emissive`, strength 0.4 by day and 1 at night to start with.
- V2 has the same stone as V1 (the list's darker stone would need its own outside sheet). Checks passed, not tested in Roblox.

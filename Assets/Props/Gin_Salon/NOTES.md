# Gin_Salon
Ginmon salon after the owner's picture: four-storey marble and bronze house. 14.00 x 10.08 x 17.40 m = 50 x 36 x 62 studs, front -Y, pivot at the foot. Kit `_Building/building.py`.
- **One street side:** front -Y. Sides and back plain marble (stands in rows). A bronze step at the back balances the canopy band at the front.
- **Front:** ground floor glass shopfront and door between marble pilasters and bronze fins, bronze canopy band with a light line; floors 1 to 3 a glass middle between marble pilasters with glowing panel strips (V1 one wide window of three panes with fins, V2 two windows a floor).
- **Rooms, real furniture:** ground floor boutique; floor 1 lounge; floor 2 gallery; floor 3 empty but lit (triangle limit). Open frames, no panes.
- **Parts:** V1 4,394 / V2 4,220 of 4,500 triangles. `Body` 2,004 / 1,854 (box collision), `Panels` 8, `Rooms` 1,930 / 1,934, `Trim_Light` 452 / 424 (Neon 200, 120, 70). Only `Body` has collision.
- **Rooms** may be left out far away.
- **Glow, by hand at import:** `EmissiveMaskContent` = `Gin_Sheet_Emissive`, `Room_Sheet_Emissive`, `Deal_LightPanel_Emissive`, strength 0.4 by day and 1 at night to start with.
- Cream marble of the shared `Gin_Sheet` (the picture's marble is whiter with grey veins). Checks passed, not tested in Roblox.

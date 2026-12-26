# Gin_Townhouse_B
Ginmon townhouse, dark design, after the owner's picture: the Gin_Townhouse front in dark veined marble (`wall2` of the shared `Gin_Sheet`, via `b.body.fix`) with bronze. 8.40 x 10.08 x 17.40 m = 30 x 36 x 62 studs, front -Y, pivot at the foot. Kit `_Building/building.py`.
- **One street side:** front -Y. Sides and back plain marble (stands in rows). A bronze step at the back balances the canopy band at the front.
- **Front:** ground floor bronze fins, glass door, two glowing wall lamps, bronze canopy band with a light line; floors 1 to 3 glowing panel strips beside the windows (V1 one window of three panes with marble gaps, V2 one wider window and wider panels).
- **Rooms, real furniture:** ground floor lounge; floor 1 gallery; floor 2 lounge; floor 3 empty but lit (triangle limit). Open frames, no panes.
- **Parts:** V1 3,470 / V2 3,304 of 3,500 triangles. `Body` 1,560 / 1,392 (box collision), `Panels` 8, `Rooms` 1,558, `Trim_Light` 344 / 346 (Neon 200, 120, 70). Only `Body` has collision.
- **Rooms** may be left out far away.
- **Glow, by hand at import:** `EmissiveMaskContent` = `Gin_Sheet_Emissive`, `Room_Sheet_Emissive`, `Deal_LightPanel_Emissive`, strength 0.4 by day and 1 at night to start with.
- Mix with Gin_Townhouse (cream) along a street. V1 and V2 both dark. Checks passed, not tested in Roblox.

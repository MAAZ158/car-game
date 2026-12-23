# Dock_Warehouse_B

Red brick dock warehouse, closed. It matches `Dock_Warehouse_Drive`: same walls, roof, windows and textures, with big green doors in the short ends. Made at the same time as the owner's own closed model, `Dock_Warehouse`, which is unchanged. Use one of the two; the owner chooses.

- **Size:** 132.1 x 82.4 x 49.2 studs with the roof; walls with the stone foot at most 130 x 78, as `DOCKS_DIMENSIONS.md` (branch `map-v2`) allows. Its fixed limits are tested in every build (`check()` in `_Docks/warehouse.py`).
- **Front:** -Y, the three green doors, towards Docks Road and the containers. X runs along the road. **Pivot:** middle of the walls at ground level.
- **Compared with `Dock_Warehouse`:** wall height 32 studs instead of 30, roof edge 49 instead of 50, walls 129 x 77 instead of 129 x 75, doors in the short ends instead of plain brick.
- **Triangles:** 1,806 of 2,500 (Walls 10, Trim 1,596, Roof 26, Windows 79, Lights 95).
- **Collision:** `Walls` one box, `Roof` hull, the rest none. The doors don't open and it is empty inside.
- **Night:** give `Windows` and `Lights` the `StreetLight` tag and `NeonColor`, like the other models' windows, so they only glow at night. By day the glass should be dark grey. The previews show a light at every lamp; the model has only one real light, in front of the doors (`Lights`).
- **Textures:** `Dock_Brick*` and `Dock_Sheet*` are the same files for `Dock_Warehouse_B` and `Dock_Warehouse_Drive`: upload them once.
- No names or logos. Not tested in Roblox yet.
- **Before importing:** ask the open questions in `Assets/Props/ASK_BEFORE_IMPORT.md`.

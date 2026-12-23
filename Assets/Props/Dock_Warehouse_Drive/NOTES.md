# Dock_Warehouse_Drive

Red brick dock warehouse, the drive-through version of `DOCKS_DIMENSIONS.md`: cars go in at one short end and out at the other. After Maaz's picture.

- **Size:** 132.1 x 82.4 x 49.2 studs with the roof; walls with the stone foot at most 130 x 78, as `DOCKS_DIMENSIONS.md` (branch `map-v2`) allows. Its fixed limits are tested in every build (`check()` in `_Docks/warehouse.py`).
- **Front:** -Y, the three green doors, towards Docks Road and the containers. X runs along the road. **Pivot:** middle of the walls at ground level.
- **Lane:** both openings are 32 studs wide and 21 high; the hall behind them is 74 studs wide. Nothing stands or hangs in the lane.
- **Triangles:** 2,499 of 2,500 (Walls 56, Trim 2,160, Roof 26, Windows 79, Lights 95, HallLights 83).
- **Floor:** none, so there is no step or flicker. The map's ground has to be flat and paved under the whole footprint.
- **Collision:** `Walls` precise (walls 1.6 studs thick, simple faces), `Roof` hull (it only fills the space above the walls), everything else none: doors, lamps, pipes and roof frames can't catch a car. The green doors don't open. **After importing, drive through at top speed, in the middle and along both sides of the openings,** and check that no invisible wall is in the way.
- **Night:** give `Windows`, `Lights` and `HallLights` the `StreetLight` tag and `NeonColor`, like the other models' windows, so they only glow at night. By day the glass should be dark grey. The previews show a light at every lamp; the model has only two real lights: one in the middle of the hall (`HallLights`) and one in front of the doors (`Lights`).
- **Textures:** `Dock_Brick*` and `Dock_Sheet*` are the same files for `Dock_Warehouse_B` and `Dock_Warehouse_Drive`: upload them once.
- No names or logos. Not tested in Roblox yet.
- **Before importing:** ask the open questions in `Assets/Props/ASK_BEFORE_IMPORT.md`.

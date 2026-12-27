# Kita_House
Two-storey wooden town house after the owner's picture (`KITA_BUILDINGS.md` row 1). 7.24 x 8.90 x 7.24 m with the eaves = 26 x 32 x 26 studs, pivot at the foot, front -Y. `_Kita` kit, shared `Kita_Sheet`.
- Dark timber frame on cream plaster, board walls below, stone foot, blue-grey tiled gable roof (ridge front to back) with gutters, rain pipes and a stove pipe.
- **V1 front:** lattice window, paper sliding doors, wide lattice window with a bench, small tiled roof over the ground floor, paper lantern by the door; upstairs a paper window with a wooden balcony rail.
- **V2 front:** one wide lattice window, the door on the right, lantern on the right; upstairs two sash windows. Same size and back.
- Sides and back: small windows (some lit), back door with a lantern, meter boxes. No rooms (the list says none).
- **Triangles:** V1 861, V2 753 of 1,200. `Body` box collision; `Lamps` (two paper lanterns, Neon 255, 190, 110), no collision.
- **Colour maps:** dark wood = `Kita_Sheet.png`; versions `Kita_Sheet_Honey.png` (all wood lighter) and `Kita_Sheet_Cream.png` (board walls become cream plaster). Made in this `build.py` from the shared sheet; the kit is unchanged.
- **Glow:** `Kita_Sheet_Emissive.png` (paper doors, lattice and lit windows) as `EmissiveMaskContent`, strength 0.4 by day and 1 at night to start with.
- Simpler than the picture: no ridge end tiles, front lattice is the sheet's bar strip. Checks passed. Not tested in Roblox.

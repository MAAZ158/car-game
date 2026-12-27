# Nishi_CarWash
Drive-through car wash after Maaz's picture (`NISHI_BUILDINGS.md` row 5). 11.76 x 33.60 x 7.00 m = 42 x 120 x 25 studs with its ground slabs, front -Y, pivot at the foot in the middle.
- **The lane along Y is free the whole length: 6.16 m wide, 4.48 m high, no floor.** `build.py` checks every face. The road runs through; beside it are two slabs 0.10 m high with kerbs, 0.30 m high.
- **Inside:** four pairs of brushes, six pipe arches with warm light, steel roof frame, water pipes. All feet stand outside the lane. The brushes do not turn.
- **Differs from the picture:** no floor, ramp or drain (the list's rule); more brushes, arches and roof windows, because the list's size is longer than the picture; the shared teal is darker and rustier than in the picture.
- **Parts:** `Body` 4,346 triangles, precise collision; `Lamps` 470 (Neon 255, 200, 125, no collision). Total 4,816 of 5,000.
- **Glow, by hand at import** (not in `studio.json`): `EmissiveMaskContent` = `Nishi_Sheet_Emissive`, tint 255, 255, 255 on `Body`. Start with strength 0.4 by day and 1 at night. A few PointLights under the arches would help at night.
- **Textures:** `Nishi_Sheet` is the same file as in `Nishi_Garage_B` and `Nishi_House`; two cells with bristles are new. Upload it once. `Nishi_CarWash_Palette` is not needed.
- Checks passed, not tested in Roblox or on a phone. Open test: drive through it.

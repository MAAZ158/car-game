# Nishi_TyreShop
Tyre shop after Maaz's picture (`NISHI_BUILDINGS.md` row 7). 15.40 x 9.80 x 6.16 m = 55 x 35 x 22 studs with its ground slab, front -Y, pivot at the foot in the middle.
- **Two car bays, each 4.04 m wide and 3.30 m high, with free floor for one car** (`build.py` checks it). Tyre stack and jack stand between them. The slab is 0.10 m high.
- **Real room:** racks full of tyres, tool boards, benches, chests, hanging lamps. Two more racks stand outside under the yellow awning.
- **Writing on the sign:** the list wants blank signs. Maaz asked for "wheel shop" in katakana. A general word, no name. For a blank sign set `WORD = ()` in `build.py`. All copies in the district show the same sign.
- **Differs from the picture:** flatter (the list's height); tools instead of letters on the board; inside racks with simpler tyres, because of the triangle limit.
- **Parts:** `Body` 4,112 triangles, precise collision (the racks are solid); `Rooms` 290 and `Lamps` 76 (Neon 255, 200, 125), no collision. Total 4,478 of 4,500, nothing can be added.
- **Glow, by hand at import** (not in `studio.json`): `EmissiveMaskContent` = `Nishi_Sheet_Emissive`, tint 255, 255, 255 on `Body`; `Room_Sheet_Emissive`, tint 255, 214, 158 on `Rooms`. Start with strength 0.4 by day and 1 at night.
- **Textures:** `Nishi_Sheet` has four new cells (tyres, yellow cloth); same file in `Nishi_Garage_B`, `Nishi_House`, `Nishi_CarWash`. Upload this newest copy once; it also fits `Nishi_UsedCars`. `Nishi_TyreShop_Palette` is not needed.
- Checks passed, not tested in Roblox or on a phone. Open test: drive into both bays.

# Nishi_Garage
Tuning garage after the owner's picture (`NISHI_BUILDINGS.md` row 1), the first Nishi model. 12.60 x 9.80 x 6.72 m = 45 x 35 x 24 studs (built 12.70 x 9.82), front -Y, pivot at the foot. Plain props factory (`quick.py`), own `Nishi_Garage_Colours.png` (corrugated sheet made as a pattern in `build.py`).
- **V1** rust red, **V2** teal, **V3** ochre walls and roof, same shape (the list's three colour maps).
- **Outside:** corrugated walls on a concrete base, gable roof with ridge cap, vent and roof boxes, gutters and downpipes. Front: two open doors 4.20 wide, 3.64 high with steel frames, rolled-up doors, awnings and a lamp over each, a blank sign, conduit and switch boxes. Sides: two high lit windows each, a pipe, two wall units on the right. Back: steel door with canopy, two wall units, louvres.
- **Real room (`Rooms`):** behind each door a blue two-post car lift with yellow arms, a tool wall and a red tool chest; between the bays a workbench and an engine on a stand; tyre stacks, a shelf. Free floor for one car per bay (keep-out boxes x ±1.4 m round each bay centre, y -4.9 to 2.0, z 0.3 to 3.1).
- **Lamps:** a lamp over each door, a ceiling tube in each bay, the side windows (`Lamps`, Neon 255, 200, 125).
- **Parts:** 1,876 of 4,500 triangles in each variant. `Body` 900 (precise collision), `Rooms` 828 (no collision), `Lamps` 148.
- **Not the shared `Nishi_Sheet` yet:** the list wants one for all Nishi models; this one has its own texture, to be swapped once the sheet exists.
- Inside reads dim at night: a PointLight (warm, range 8) under each ceiling tube is suggested. Checks passed. Not tested in Roblox.

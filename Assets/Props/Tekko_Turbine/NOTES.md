# Tekko_Turbine
Tekko turbine hall after the owner's picture (`TEKKO_BUILDINGS.md` row 11). 53.20 x 21.28 x 26.00 m = 190 x 76 x 93 studs (built 53.00 x 21.64), front -Y, pivot at the foot. Kit `_Tekko/tekko.py` (shared `Tekko_Sheet`). All sides seen.
- **Long hall** 50 x 20.4 m, walls of rust-red ribbed sheet on a grey base, 7 bays on the long sides and 3 on the ends, steel piers between them. In every bay a row of low lit windows and a tall lit window (`win` strip). A big door in the middle of the front, with a beam over it. Gables at both ends, a ribbed roof up to 20.5 m.
- **Belt beam** at 3 m and a cornice at the eaves; a yellow railing along both long roof edges.
- **Three short stacks** on the ridge with collars and red lamps (`beacon` colour of the sheet, top at 26 m).
- **At both ends:** two pipes up the wall, a platform at 9.5 m with a railing, a ladder and a lamp on a post.
- **Lamps:** a warm lamp on every pier at 3.6 m, plus one on each end platform (`Lamps`, Neon 255, 200, 125).
- **Parts:** 2,094 of 3,500 triangles. `Body` 1,574 (box collision: the list names none for this hall), `Lamps` 520.
- **Glow, by hand at import:** `EmissiveMaskContent` = `Tekko_Sheet_Emissive` on `Body` (windows, red lamps), strength 0.4 by day and 1 at night.
- **Not done:** the list's two extra colour maps (rust red, grey-green), because the shared sheet has only one. Checks passed, not tested in Roblox.

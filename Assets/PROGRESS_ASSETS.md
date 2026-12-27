# Asset pipeline progress (branch `asset-pipeline`)

Newest first. Routine (CLAUDE.md → "Asset pipeline"): after every step add an entry here, save previews to
`Assets/Previews/<date>_<step>/`, then commit and push to `asset-pipeline`.

## 2026-12-27 — Kita_TeaHouse built (branch `props`, Maaz's Claude)
**Done**
- `Kita_TeaHouse` from `KITA_BUILDINGS.md` row 10 after Maaz's picture: low tea house with a tiled hip-and-gable roof, railed veranda all round and open paper doors; real tea room with straw mats, sunken hearth, alcove with a scroll, shelves, two low tables, cushions and a round paper lamp. Lanterns on the front, the back and the four corners. Own room sheet `Kita_Tea_Sheet`; `Kita_Sheet` was not changed.
**Tested**
- Factory build: RESULT PASS, 3,443 of 3,500 triangles, size exact. Looked at from all sides, from the street and in the room in Blender, by day and night. Not tested in Roblox or on a phone.
**Problems**
- **For the owner** (in `ASK_BEFORE_IMPORT.md`): real lights must be placed by hand at import; one extra sheet. The deck is lower than in the picture because of the 0.28 m floor limit.
**Next:** every row of the Kita list is built; import and tests in Roblox.

## 2026-12-27 — Kita_MusicHall built (branch `props`, Maaz's Claude)
**Done**
- `Kita_MusicHall` from `KITA_BUILDINGS.md` row 9 after Maaz's picture: old brick and timber storehouse with a blue corrugated roof and a canopy with bulbs, real concert room with stage, drums, speakers, light truss, mixing desk and bar. Lamps on all four sides. Own sheet `Kita_Hall_Sheet`; `Kita_Sheet` was not changed.
**Tested**
- Factory build: RESULT PASS, 7,708 of 8,000 triangles, size exact. Looked at from all sides, from the street and in the room in Blender, by day and night. Not tested in Roblox or on a phone.
**Problems**
- **For the owner** (in `ASK_BEFORE_IMPORT.md`): real lights must be placed by hand at import; red and green stage lights; one extra sheet.
**Next:** `Kita_Arcade` (new plan of the owner) and `Kita_TeaHouse`, when Maaz sends the pictures.
## 2026-12-27 — Kita_Arcade built (branch `props`)
**Done**
- `Kita_Arcade` from `KITA_BUILDINGS.md` row 5 (changed by the owner) after the owner's picture: old three-storey timber house on a corner turned into a retro arcade, ground floor open front and left, pink and cyan tubes, glowing upper windows with machine outlines, giant joystick with a red ball. Real arcade room: 21 machines, two racing seats, three claw machines, counter, drinks machine. `_Kita` kit, shared `Kita_Sheet` unchanged.
**Tested**
- Factory build: RESULT PASS, 5,407 of 9,000 triangles, 17.08 x 14.08 x 14.53 m, no loose pieces. Look render by day, night, inside, upper floor and back; one correction (window bars on the glowing windows). Not tested in Roblox.
**Problems**
- The upper floors have no rooms; the glow comes from neon panels behind the windows.
**Next**
- Remaining Kita rows.

## 2026-12-27 — Kita_BathHouse built (branch `props`, Maaz's Claude)
**Done**
- `Kita_BathHouse` from `KITA_BUILDINGS.md` row 8 after Maaz's picture: old public bath with curved gable over the entrance, tall brick chimney and a real bath room (lockers, nine washing places, two tiled baths, painted hill). After the first look Maaz asked for more light at night: 12 paper lanterns and lit amber windows.
- `Kita_Sheet`: two new cells. The copies in `Kita_Inn`, `Kita_Salon` and `Kita_FireTower` are updated; they use none of them. New own room sheet `Kita_Bath_Sheet`.
**Tested**
- Factory build: RESULT PASS, 6,987 of 7,000 triangles, size exact. Looked at from all sides, from the street and in the room in Blender, by day and night. `Kita_Inn`, `Kita_Salon` and `Kita_FireTower` rebuilt: RESULT PASS, only the new cells differ. Not tested in Roblox or on a phone.
**Problems**
- **For the owner** (in `ASK_BEFORE_IMPORT.md`): the light on walls and ground in the night pictures comes from point lights that must be placed by hand at import; one extra sheet.
- The owner's Kita models were not touched: their sheet copies lack the two new cells but use none of them.
**Next:** the next Kita model, when Maaz sends the picture.
## 2026-12-27 — Kita_RedBridge built (branch `props`)
**Done**
- `Kita_RedBridge` from `KITA_BUILDINGS.md` row 13 after the owner's picture: red arched garden bridge, smooth plank deck 2.24 wide rising to 1.40, red posts and rails, stone ends with a step, four lantern posts. `quick.py`, own colour sheet.
**Tested**
- Factory build: RESULT PASS, 910 of 1,000 triangles, 3.38 x 11.20 x 2.80 m, no loose pieces. Look render by day, night, back and close. First run was too wide, too low and over the limit (lantern roofs narrower, lantern posts taller, five posts a side). Not tested in Roblox.
**Problems**
- Lantern posts are taller than in the picture to reach the list's height.
**Next**
- Remaining Kita rows.

## 2026-12-27 — Kita_LanternPost built (branch `props`)
**Done**
- `Kita_LanternPost` from `KITA_BUILDINGS.md` row 12 after the owner's picture: dark wooden post on a stone foot, square paper lantern, tiny tiled gable roof. `quick.py`, own colour sheet.
**Tested**
- Factory build: RESULT PASS, 136 of 150 triangles, 0.70 x 0.70 x 2.66 m exact, no loose pieces. Look render by day, night, back and close. Not tested in Roblox.
**Problems**
- Lattice, bracket and iron bands left out to stay under 150 triangles.
**Next**
- Remaining Kita rows.

## 2026-12-27 — Kita_TunnelGate built (branch `props`)
**Done**
- `Kita_TunnelGate` from `KITA_BUILDINGS.md` row 11 after the owner's picture: brick tunnel front, stone arch ring and keystone, plaster band with timber posts, small tiled roof, two wall lanterns. `quick.py`, own colour sheet, brick courses laid level on every face.
**Tested**
- Factory build: RESULT PASS, 828 of 1,000 triangles, 12.36 x 1.70 x 8.40 m, free opening kept (keep-out boxes), no loose pieces. Look render by day, night, back and close; one correction (brick courses ran upright). Not tested in Roblox.
**Problems**
- The list's opening (4.48 at the sides) needs a flatter arch than the picture's half circle.
**Next**
- Remaining Kita rows.

## 2026-12-27 — Kita_House_B built (branch `props`)
**Done**
- `Kita_House_B`, a second design of `Kita_House` after the owner's picture (same size and limit): timber frame on cream plaster, lattice panel bands, paper doors, lattice window, lantern, bench, tiled roofs front and back, tiled hood over the upper window, blank board. `_Kita` kit, shared `Kita_Sheet`, honey and cream versions.
**Tested**
- Factory build: RESULT PASS, 915 of 1,200 triangles, 7.24 x 8.91 x 7.24 m, no loose pieces. Look render by day, night, back and close; one correction (back lantern moved off the door). Not tested in Roblox.
**Problems**
- None.
**Next**
- Remaining Kita rows.

## 2026-12-27 — Kita_Bar built (branch `props`)
**Done**
- `Kita_Bar` from `KITA_BUILDINGS.md` row 3 after the owner's picture: tiny bar in an old two-storey wooden house, open sliding door with a short cloth curtain, round red lantern, lattice window, bench, small tiled roof with a blank board. Real bar room: counter, five stools, bottle shelves, pendant lamp. V2 mirrored front. `_Kita` kit, shared `Kita_Sheet`, honey version.
**Tested**
- Factory build: RESULT PASS for both variants, 1,540 of 2,500 triangles, 4.92 x 5.96 x 6.16 m, door kept free, no loose pieces. Look render by day, night, inside and back; one correction (the cloth curtain was missing). Not tested in Roblox.
**Problems**
- The doorway is free up to 2.22 m under the cloth curtain (lintel 2.80 m).
**Next**
- Remaining Kita rows.

## 2026-12-27 — Kita_FireTower built (branch `props`, Maaz's Claude)
**Done**
- `Kita_FireTower` from `KITA_BUILDINGS.md` row 7 after Maaz's picture: red wooden tower on four leaning legs, crossed braces, stairs with landings inside, gallery with rail, closed room with lit windows, bell, tiled roof. Can be climbed through a hatch behind the room.
- `Kita_Sheet`: three new cells and a row of weathered red paint. The copies in `Kita_Inn` and `Kita_Salon` are updated; they use none of them.
**Tested**
- Factory build: RESULT PASS, 2,990 of 3,000 triangles, size exact. A check in `build.py` walks the whole climb: 1.40 m wide steps, at least 2.80 m headroom. Looked at from all sides, from the street and on the stairs in Blender, by day and night. `Kita_Inn` and `Kita_Salon` rebuilt: RESULT PASS, only the new cells differ. Not tested in Roblox or on a phone.
**Problems**
- **For the owner** (in `ASK_BEFORE_IMPORT.md`): the second part `Stairs`, the hatch, and one test climb.
- `Kita_House` was pushed meanwhile and not touched: its sheet copies (also Honey and Cream) lack the new cells but it uses none of them. For the shared plain `Kita_Sheet` upload the newest copy.
**Next:** the next Kita model, when Maaz sends the picture.
## 2026-12-27 — Kita_HillHouse built (branch `props`)
**Done**
- `Kita_HillHouse` from `KITA_BUILDINGS.md` row 2 after the owner's picture: stone ground floor with garage door, outside stone stair up to a wooden front balcony, two floors of timber and plaster, small tiled roof, upper balcony, tiled gable roof, lantern. `_Kita` kit, shared `Kita_Sheet`, honey version.
**Tested**
- Factory build: RESULT PASS, 1,408 of 1,500 triangles, 8.44 x 8.49 x 9.65 m, no loose pieces. Look render by day, night, back and close; one correction (stone ground floor faced in three bands, the stones were stretched). Not tested in Roblox.
**Problems**
- Gable roof instead of the picture's hip-and-gable, to stay within the triangles.
**Next**
- `Kita_Bar`.

## 2026-12-27 — Kita_House built (branch `props`)
**Done**
- `Kita_House` from `KITA_BUILDINGS.md` row 1 after the owner's picture: two-storey wooden town house, timber frame on cream plaster, lattice and paper front, small tiled roof over the ground floor, tiled gable roof, lantern, bench. V2 other front. `_Kita` kit, shared `Kita_Sheet`; versions `Kita_Sheet_Honey` and `Kita_Sheet_Cream` made in its `build.py`.
**Tested**
- Factory build: RESULT PASS for both variants, 861 and 753 of 1,200 triangles, 7.24 x 8.90 x 7.24 m, no loose pieces. Look render by day, night, back and close, both fronts. Not tested in Roblox.
**Problems**
- Bench and lanterns first stood loose; bench legs reach the stone step, lanterns hang from the floor beam.
**Next**
- `Kita_HillHouse`, `Kita_Bar`.

## 2026-12-27 — Kita_Salon built (branch `props`, Maaz's Claude)
**Done**
- `Kita_Salon` from `KITA_BUILDINGS.md` row 6 after Maaz's picture: old wooden house with board walls, tiled roofs, open window front, all four sides finished; real pink room with three chairs, round mirrors, wash basin, sofa and warm bulbs. At Maaz's wish "Nasreen parlour" in katakana on the sign.
- `Kita_Sheet`: 15 new cells and a row of upright boards. The copy in `Kita_Inn` is updated; it uses none of them, its mesh is unchanged.
**Tested**
- Factory build: RESULT PASS, 4,496 of 4,500 triangles, size exact. Looked at from all sides, from the street and inside, by day and night in Blender. `Kita_Inn` rebuilt: RESULT PASS, only the new cells differ in its textures. Not tested in Roblox or on a phone.
**Problems**
- **For the owner** (in `ASK_BEFORE_IMPORT.md`): the lettering is against the list's style rules.
- Its glow needs another tint than `Kita_Inn`: see `Kita_Salon/NOTES.md`.
**Next:** the next Kita model, when Maaz sends the picture.

## 2026-12-27 — Kita_Inn built (branch `props`, Maaz's Claude)
**Done**
- `Kita_Inn` from `KITA_BUILDINGS.md` row 4 after Maaz's picture: five wooden floors with tiled eaves, red rails and rows of paper lanterns, hip-and-gable roof, all four sides finished, real lobby.
- New kit `_Kita/kita.py` with the shared `Kita_Sheet` (and its glow map) for all Kita models.
**Tested**
- Factory build: RESULT PASS, 9,604 of 10,000 triangles, size exact. Looked at from all sides, from the street and inside the lobby, by day and night in Blender. Not tested in Roblox or on a phone.
**Problems**
- **For the owner** (in `ASK_BEFORE_IMPORT.md`): the lanterns are an own textured part instead of Neon; lantern rows on the sides need a higher triangle limit.
**Next:** the next Kita model, when Maaz sends the picture.

## 2026-12-27 — Nishi_FoodTruck built (branch `props`, Maaz's Claude)
**Done**
- `Nishi_FoodTruck` from `NISHI_BUILDINGS.md` row 11 after Maaz's picture: boxy van with open hatch, lit kitchen and awning; at Maaz's wish with katakana graffiti, rainbow art all round, neon tubes and coloured bulbs. Three colour maps (red, yellow, blue).
- `Nishi_Sheet`: five new cells. The copies in `Nishi_Garage_B`, `Nishi_House`, `Nishi_CarWash`, `Nishi_TyreShop` and `Nishi_ParkingTower` are updated; they use none of the new cells, their meshes are unchanged.
**Tested**
- Factory build: RESULT PASS, 1,998 of 2,000 triangles, size exact. Looked at from all sides and from the street, by day and night in Blender, all three colours. The five other models rebuilt: RESULT PASS, only the new cells differ in their textures. Not tested in Roblox or on a phone.
**Problems**
- **For the owner** (in `ASK_BEFORE_IMPORT.md`): neon and lettering are against the list's style rules. How to make it calmer: `Nishi_FoodTruck/NOTES.md`.
**Next:** all 13 rows of `NISHI_BUILDINGS.md` are built.

## 2026-12-27 — Nishi_Playground built (branch `props`)
**Done**
- `Nishi_Playground` from `NISHI_BUILDINGS.md` row 13 after the owner's picture: slide tower with yellow roof, stairs, bridge to a round climbing dome, two swings on an A-frame. `quick.py`, own colour sheet.
**Tested**
- Factory build: RESULT PASS, 2,040 of 2,500 triangles, 9.86 x 6.86 x 3.64 m, no loose pieces. Look render by day, night, back and close. Not tested in Roblox.
**Problems**
- Bridge and swing beam first stood loose; cross bars between the tower posts now hold them. Stairs lengthened for the depth.
**Next**
- More rows of `NISHI_BUILDINGS.md`.

## 2026-12-27 — Nishi_ParkingTower built (branch `props`, Maaz's Claude)
**Done**
- `Nishi_ParkingTower` from `NISHI_BUILDINGS.md` row 9 after Maaz's picture: slim corrugated tower with a tall lit window strip, seven cars on platforms, roller door, braced steel frame and ladder at the back.
- Blue-grey colour map `Nishi_Sheet_Tower_Blue` (the approved look); grey with the plain sheet.
- `Nishi_Sheet`: three new cells (cars). The copies in `Nishi_Garage_B`, `Nishi_House`, `Nishi_CarWash` and `Nishi_TyreShop` are updated; they use none of the new cells, their meshes are unchanged.
**Tested**
- Factory build: RESULT PASS, 2,443 of 2,500 triangles, size exact. Looked at from all sides and from the street, by day and night in Blender. The four other models rebuilt: RESULT PASS, only the new cells differ in their textures. Not tested in Roblox or on a phone.
**Problems**
- The sign says "parking" in katakana (Maaz's wish); the list wants blank signs. How to take it out: `Nishi_ParkingTower/NOTES.md`.
**Next:** the next Nishi model, when Maaz sends the picture.

## 2026-12-27 — Nishi_Factory built (branch `props`)
**Done**
- `Nishi_Factory` from `NISHI_BUILDINGS.md` row 2 after the owner's picture: two-storey corrugated workshop, roller door, lit office windows, outside steel stair at the right end, wall units, meters, pipes. `_Nishi` kit, shared `Nishi_Sheet` with grey-green and cream versions.
**Tested**
- Factory build: RESULT PASS, 1,226 of 1,800 triangles, 16.79 x 8.42 x 8.12 m, no loose pieces. Look render by day, night, back and close. Not tested in Roblox.
**Problems**
- First builds stopped on a loose pipe and on size; pipes now start inside the slab, footprint trimmed.
**Next**
- More rows of `NISHI_BUILDINGS.md`.

## 2026-12-27 — Nishi_TyreShop built (branch `props`, Maaz's Claude)
**Done**
- `Nishi_TyreShop` from `NISHI_BUILDINGS.md` row 7 after Maaz's picture: grey steel shop with a big yellow awning, two open car bays, racks full of tyres, real workshop inside.
- `Nishi_Sheet`: four new cells (tyres, yellow cloth). The copies in `Nishi_Garage_B`, `Nishi_House` and `Nishi_CarWash` are updated; they use none of the new cells, their meshes are unchanged.
**Tested**
- Factory build: RESULT PASS, 4,478 of 4,500 triangles, size exact, both bays free (every face checked). Looked at from all sides, from the street and from inside, by day and night in Blender. The three other models rebuilt: RESULT PASS, only the new cells differ in their textures. Not tested in Roblox or on a phone.
**Problems**
- The sign says "wheel shop" in katakana (Maaz's wish); the list wants blank signs. How to take it out: `Nishi_TyreShop/NOTES.md`.
**Next:** the next Nishi model, when Maaz sends the picture.

## 2026-12-27 — Nishi_StartLights built (branch `props`)
**Done**
- `Nishi_StartLights` from `NISHI_BUILDINGS.md` row 12 with `quick.py`, after the owner's picture. Drag race start light pole: steel post on a concrete foot, two columns of lamps (three amber, one green, one red) that look the same from both sides, staging bulbs on two cross bars, junction box. Lamp parts `Amber`, `Green`, `Red` for the race script.
**Tested**
- Factory build: RESULT PASS, 500 of 500 triangles, box collision. On the way: post and staging bulbs moved up to touch the bars; the base plate went to stay within 500. Look render checked. Not tested in Roblox.

## 2026-12-27 — Nishi_UsedCars built (branch `props`)
**Done**
- `Nishi_UsedCars` from `NISHI_BUILDINGS.md` row 10 with the `_Nishi` kit and shared `Nishi_Sheet`, after the owner's picture. Low office of a used car lot: cream corrugated walls, glass front with double door, wide flat mustard roof edge with a blank lit band, wall units, meters, pipes. Real room: desk, chairs, cabinet, key board, sofas, coffee table, plants.
**Tested**
- Factory build: RESULT PASS, 1,580 of 4,000 triangles, precise collision, glass with box collision. On the way: door handles, a wall panel for the key board, plants as blocks; the lit band first showed the colour palette (fixed). Not tested in Roblox.
## 2026-12-27 — Nishi_CarWash built (branch `props`, Maaz's Claude)
**Done**
- `Nishi_CarWash` from `NISHI_BUILDINGS.md` row 5 after Maaz's picture: long teal hall with a cream band, open at both ends, four pairs of brushes, six pipe arches with warm light.
- `Nishi_Sheet`: two new cells with bristles. The copies in `Nishi_Garage_B` and `Nishi_House` are updated; they use none of the new cells, their meshes are unchanged.
**Tested**
- Factory build: RESULT PASS, 4,816 of 5,000 triangles, size exact, lane 6.16 x 4.48 m free over the whole length (every face checked). Looked at from all sides, from the street and from inside, by day and night in Blender. `Nishi_Garage_B` and `Nishi_House` rebuilt: RESULT PASS, only the new cells differ in their textures. Not tested in Roblox or on a phone.
**Problems**
- The picture's floor, ramp and drain are left out (list: no floor).
- **For the owner** (in `ASK_BEFORE_IMPORT.md`): `Nishi_Bowling` has an older copy of `Nishi_Sheet`.
**Next:** the next Nishi model, when Maaz sends the picture.

## 2026-12-27 — Nishi_Bowling built (branch `props`)
**Done**
- `Nishi_Bowling` from `NISHI_BUILDINGS.md` row 8 with the `_Nishi` kit and shared `Nishi_Sheet`, after the owner's picture. A 1970s bowling hall: cream plaster below, red corrugated sheet above, low gable roof, red canopy and columns over a glass entrance, blank sign, ribbon window, big white pin on a steel frame on the roof. Real room: lobby with arcade machines, counter, shoe shelves; six lanes with pins, ball returns, benches and score screens.
**Tested**
- Factory build: RESULT PASS, 6,752 of 8,000 triangles, precise collision, glass with box collision. On the way: posts for the stair railing, a stacked wall unit, a roof unit grille and four hall columns to tie the room together. One look round: machines and counter moved into the entrance view. Not tested in Roblox.

## 2026-12-27 — Nishi_House built (branch `props`, Maaz's Claude)
**Done**
- `Nishi_House` from `NISHI_BUILDINGS.md` row 3 after Maaz's picture: V1 the picture, V2 other front, three colour maps (cream, grey, brown).
- `Nishi_Sheet`: pale tiles, cleaner plaster, new cells with windows and a front door. `Nishi_Garage_B` uses none of them; its copies of the file are updated, its mesh is unchanged.
**Tested**
- Factory build: RESULT PASS for both variants, 1,195 and 1,197 of 1,200 triangles, size exact. Looked at from all sides and from the street, by day and night in Blender, grey and brown from two views. `Nishi_Garage_B` rebuilt: RESULT PASS. Not tested in Roblox or on a phone.
**Problems**
- **For the owner** (in `ASK_BEFORE_IMPORT.md`): one collision box closes the garage space.
**Next:** the next Nishi model, when Maaz sends the picture.

## 2026-12-27 — Nishi_PartsMall built (branch `props`)
**Done**
- `Nishi_PartsMall` from `NISHI_BUILDINGS.md` row 6 with `quick.py`, after the owner's picture. A low car parts store: grey and rust-orange corrugated walls, heavy concrete edge, long glass front, blank sign. Real room in the front half: rim walls, tyre stacks, shelves, counter, lit ceiling. Roof: free parking deck at 6.44 m with stall lines, 1.40 m wall round it, 8.40 m gap in the left side for the ramp.
**Tested**
- Factory build: RESULT PASS, 2,656 of 7,000 triangles, precise collision, glass with box collision, keep-out box over the deck. One look round: lower ceiling with lights, lit strips, lighter glass. Not tested in Roblox.
**Problems**
- The picture's stair hut on the roof is left out (list: no things on the deck). The inside stays dim without PointLights. Own texture until `Nishi_Sheet` exists.
## 2026-12-27 — Nishi_Garage_B built, shared Nishi_Sheet (branch `props`, Maaz's Claude)
**Done**
- `Nishi_Garage_B` after Maaz's picture: second design of the tuning garage (`NISHI_BUILDINGS.md` row 1), three colour maps. Both garages were built at the same time; the owner's `Nishi_Garage` is not changed.
- The shared `Nishi_Sheet` for all Nishi models, made by `_Nishi/nishi.py`.
**Tested**
- Factory build: RESULT PASS, 4,210 of 4,500 triangles, size exact. Looked at from all sides, from the street and from inside, by day and night in Blender, teal and ochre from two views. Not tested in Roblox or on a phone.
**Problems**
- **For the owner** (in `ASK_BEFORE_IMPORT.md`): which garage, or both? And which Nishi models do you make next, so nothing is built twice?
- `Nishi_Garage` and `Nishi_Danchi` still have their own textures; they could now use `Nishi_Sheet`.
**Next:** the next Nishi model, when Maaz sends the picture.

## 2026-12-27 — Nishi_Danchi built (branch `props`)
**Done**
- `Nishi_Danchi` from `NISHI_BUILDINGS.md` row 4 with `quick.py`, after the owner's picture. A long old apartment block: five floors, balconies with railings along the whole front (laundry, plants, wall units), window strips at the back, three stairwell towers, two water tanks and a pump hut on the roof, a quarter of the windows lit.
**Tested**
- Factory build: RESULT PASS first time, 4,360 of 5,000 triangles, hull collision. Look render checked. Not tested in Roblox.
**Problems**
- Own texture until the shared `Nishi_Sheet` exists (as `Nishi_Garage`).

## 2026-12-27 — Nishi_Garage built (branch `props`)
**Done**
- `Nishi_Garage` from `NISHI_BUILDINGS.md` row 1 with `quick.py`, after the owner's picture: the first Nishi model. A tuning garage with corrugated walls on a concrete base, gable roof, two open doors (4.20 x 3.64) with awnings, blank sign, pipes and wall units. Real room: two car lifts, tool walls, tool chests, bench, engine on a stand, tyres, shelf. V1 rust red, V2 teal, V3 ochre.
**Tested**
- Factory build: RESULT PASS for all three variants, 1,876 of 4,500 triangles, precise collision, keep-out boxes keep each bay free for a car. On the way: first build was 10.40 m deep (awnings), walls moved in. Look render checked. Not tested in Roblox.
**Problems**
- The shared `Nishi_Sheet` doesn't exist yet; this garage has its own texture. Inside is dim at night without a PointLight.

## 2026-12-27 — Tekko_Diner built (branch `props`, Maaz's Claude)
**Done**
- `Tekko_Diner` from `TEKKO_BUILDINGS.md` row 16 after Maaz's picture: cream walls with red stripes, faded red metal roof, glass front, real room (booths, chequered floor, counter with seven stools, open kitchen), lit sign on a pole with a red lamp.
**Tested**
- Factory build: RESULT PASS, 4,995 of 5,000 triangles, size exact. Looked at from all sides, from the street and from inside, by day and night in Blender. `Tekko_Sheet` and `Room_Sheet` are unchanged. Not tested in Roblox or on a phone.
**Problems**
- **For the owner:** the list wants a blank sign; Maaz asked for the Japanese word for "diner" on it. The fan units and the chimney stand up to 1.04 m above the 5.32 m roof, as in the picture.
- Windows are open frames, the list has no glass part. Test at import: walk through the door (precise collision).
**Next:** all 18 Tekko models are built.

## 2026-12-27 — Tekko_ScrapCrane built (branch `props`)
**Done**
- `Tekko_ScrapCrane` from `TEKKO_BUILDINGS.md` row 13 with `quick.py`, after the owner's picture. A worn yellow gantry crane: A-frame ends on concrete feet, box girders with a walkway and railing, a trolley, a lit cab, a ladder, and a round magnet holding a rusty wreck. Warm lamps, red lamps on the top corners.
**Tested**
- Factory build: RESULT PASS, 1,316 of 1,500 triangles, precise collision, keep-out box for the 20 m wide, 6 m high way under it. On the way: the cables stopped short of the magnet (fixed); one look round made the yellow plainer and gave the wreck wheel wells, lights and bumpers. Not tested in Roblox.
**Problems**
- The list names no Beacon part for this crane; it has one for the red lamps in the picture.

## 2026-12-27 — Tekko_Tank built (branch `props`, Maaz's Claude)
**Done**
- `Tekko_Tank` from `TEKKO_BUILDINGS.md` row 7 after Maaz's picture: round tank of worn pale steel plates, stairs that climb round the outside with a landing, railings, ladder at the back, pipes, vents, small red hut, warm lamps, three red lamps on top.
**Tested**
- Factory build: RESULT PASS, 1,500 of 1,500 triangles, size exact. Looked at from all sides by day and night and from street level in Blender. `Tekko_Sheet` is unchanged. Not tested in Roblox or on a phone.
**Problems**
- No long orange rust runs as in the picture: the shared sheet has none. Used 37 times: turn neighbours differently.
**Next:** open rows: 13 `Tekko_ScrapCrane`, 16 `Tekko_Diner`.

## 2026-12-27 — Tekko_Silos built (branch `props`, Maaz's Claude)
**Done**
- `Tekko_Silos` from `TEKKO_BUILDINGS.md` row 4 after Maaz's picture: three concrete silos with rust-red bands, one walkway over all three, a lower walkway all round with lamp light under it, ladder with platforms at the right end, pipes, doors, two red lamps on top.
**Tested**
- Factory build: RESULT PASS, 1,499 of 1,500 triangles, size exact. Looked at from all sides by day and night in Blender. `Tekko_Sheet` is unchanged. Not tested in Roblox or on a phone.
**Problems**
- Slimmer than the picture, because the list allows 6.16 m of depth. No ladder cage: the limit is full.
**Next:** open rows: 7 `Tekko_Tank`, 13 `Tekko_ScrapCrane`, 16 `Tekko_Diner`.

## 2026-12-26 — Tekko_CarStack built (branch `props`)
**Done**
- `Tekko_CarStack` from `TEKKO_BUILDINGS.md` row 15 with `quick.py`, after the owner's picture. Invented wrecked sedans without wheels or glass: V1 two, V2 three, V3 four stacked a little off line, V4 one pressed cube with straps. Faded grimy paint, rust on roof and bonnet, empty wheel wells, a small warm lamp on top.
**Tested**
- Factory build: RESULT PASS for all four variants, 616 / 904 / 1,204 / 184 of 1,500 triangles, box collision. On the way: V3 ran out of colours (fixed); one look round made the bodies deeper, added wheel wells and rust, and muddied the paint. Not tested in Roblox.
**Next**
- Remaining Tekko Yard rows.

## 2026-12-26 — Tekko_Crusher built (branch `props`, Maaz's Claude)
**Done**
- `Tekko_Crusher` from `TEKKO_BUILDINGS.md` row 14 after Maaz's picture: yellow press frame with cross braces, press head on four cylinders, open chamber, hazard stripes, red cabin with lit windows on a platform, ladder, main pipe, tanks and pump, red lamp on top.
**Tested**
- Factory build: RESULT PASS, 997 of 1,000 triangles, size exact. Looked at from all sides by day and night in Blender. `Tekko_Sheet` is unchanged. Not tested in Roblox or on a phone.
**Problems**
- The limit is full: beams without flanges, square pipes. Used once on the map, so about 1,500 triangles would allow both, if the owner wants it.
**Next:** the remaining Tekko Yard rows.

## 2026-12-26 — Tekko_Pylon built (branch `props`)
**Done**
- `Tekko_Pylon` from `TEKKO_BUILDINGS.md` row 18 with `quick.py`, after the owner's picture. A lattice power pylon: four rusty legs on concrete feet, diagonal braces, three cross arms with yellow railings, a warm lamp under each arm tip and a red lamp on top. No wires.
**Tested**
- Factory build: RESULT PASS, 896 of 900 triangles, precise collision. The first build had 948, so the two leg lamps went and the red lamp has 6 sides. Look render checked. Not tested in Roblox.
**Problems**
- Simpler than the picture because of the 900-triangle limit: fewer braces, railings without posts, no walkways.

## 2026-12-26 — Tekko_Truck built (branch `props`)
**Done**
- `Tekko_Truck` from `TEKKO_BUILDINGS.md` row 17 with `quick.py`, after the owner's picture. A parked box lorry: a flat cab with a visor, grille and lamps, a ribbed box body with rear doors, three axles. V1 red, V2 blue, V3 cream.
**Tested**
- Factory build: RESULT PASS for all three variants, 1,376 of 1,800 triangles each, box collision. On the way: the axles got spring boxes, the box body was lowered onto the chassis, and the rear lamps were lengthened to touch the box. Look render checked. Not tested in Roblox.
**Next**
- Remaining Tekko Yard rows.

## 2026-12-26 — Tekko_Workshop built (branch `props`, Maaz's Claude)
**Done**
- `Tekko_Workshop` from `TEKKO_BUILDINGS.md` row 12 after Maaz's picture: red hall with three gables, three open doors 6.20 x 5.60 m, a real garage inside with car lifts, tool boards, benches and tyres, blank lit sign, platforms with ladders at both ends.
- **The two extra colour maps, rust red and grey-green:** `Tekko_Sheet_Red.png` and `Tekko_Sheet_Green.png`, made by the new `tekko_tones()` in `_Tekko/tekko.py`. **`Tekko_Turbine` can use the same two files**, no new build needed: swap the ColorMap. That answers the open question in its entry. `Tekko_Sheet` is unchanged.
**Tested**
- Factory build: RESULT PASS, 5,988 of 6,000 triangles, size exact, nothing stands in the doors. Looked at from all sides by day and night in Blender, and in all three colours. The two colours were not looked at on `Tekko_Turbine`. Not tested in Roblox or on a phone.
**Problems**
- Precise collision could make the doors tighter: drive a car through each one at import (fallback in its NOTES). Lifts and furniture have no collision.
**Next:** `Tekko_Silos` is the last model of the first batch.

## 2026-12-26 — Tekko_Turbine built (branch `props`)
**Done**
- `Tekko_Turbine` from `TEKKO_BUILDINGS.md` row 11 with the `_Tekko` kit, after the owner's picture. A long hall with rust-red walls between steel piers, low and tall lit windows in every bay, a big door, gables and a roof railing, three stacks with red lamps, and platforms with pipes and ladders at both ends. Walls are built from `Plant.sheet` faces, as in `Tekko_Hall`.
**Tested**
- Factory build: RESULT PASS, 2,094 of 3,500 triangles, box collision. On the way: two vector mistakes in `build.py`, and the end-platform lamp touched only the wall, so it now stands on a post. Look render checked. Not tested in Roblox.
**Problems**
- The list's two extra colour maps (rust red, grey-green) aren't made: `Tekko_Sheet` has one look. Open question for the map Claude.

## 2026-12-26 — Tekko_Chimney built (branch `props`, Maaz's Claude)
**Done**
- `Tekko_Chimney` from `TEKKO_BUILDINGS.md` row 3 after Maaz's picture: concrete chimney, five red and white bands on the upper half, two ring platforms with yellow railings, ladder with a landing, warm lamps, two red lamps on top. `Tekko_Sheet` and the `_Tekko` kit are unchanged.
**Tested**
- Factory build: RESULT PASS, 891 of 900 triangles, size exact, box collision. Looked at from all sides by day and night in Blender. Not tested in Roblox or on a phone.
**Problems**
- Much slimmer than the picture: its shape would need about 13 m of width, the list allows 6.16 m. No ladder cage, because of the triangle limit.
**Next:** the silos are the last model of the first batch.
## 2026-12-26 — Tekko_CoolingTower built (branch `props`)
**Done**
- `Tekko_CoolingTower` from `TEKKO_BUILDINGS.md` row 10 with the `_Tekko` kit, after the owner's picture. A curved shell of weathered plates on twelve pairs of slanted legs, open at the top with an inner wall and a dark floor. A walkway with a railing and ten lamps runs round the foot; a ladder with four platforms and lamps goes up one side, with a red lamp at the top.
**Tested**
- Factory build: RESULT PASS, 1,922 of 2,000 triangles, hull collision. On the first try the ladder rungs followed the shell's curve instead of the straight rails (loose-piece STOP). Look render checked. Not tested in Roblox.
**Problems**
- None known.

## 2026-12-26 — Tekko_Sphere built (branch `props`)
**Done**
- `Tekko_Sphere` from `TEKKO_BUILDINGS.md` row 9 with the `_Tekko` kit (`drum`, `deck`, `round_rail`), after the owner's picture. A weathered steel sphere on six braced legs, platforms round the middle and on top with yellow railings, a two-flight stair, six lamps on poles, and a red lamp on the top nozzle.
**Tested**
- Factory build: RESULT PASS, 1,388 of 1,400 triangles, hull collision. The first build was too narrow (11.06 m), so the middle platform was widened to 5.85 m. The sphere first used the ribbed rust strip and looked like a red barrel, so it now uses the weathered sheet strip. Look render checked. Not tested in Roblox.
**Problems**
- The red lamp is the sheet's `beacon` colour in `Body`, because the list has no `Beacon` part for the sphere.

## 2026-12-26 — Tekko_Furnace built (branch `props`, Maaz's Claude)
**Done**
- `Tekko_Furnace` from `TEKKO_BUILDINGS.md` row 2 after Maaz's picture: round blast furnace, five ring platforms with railings, nine thick pipes, glowing band near the foot, stack with red lamps.
- `_Tekko/tekko.py`: new helpers for round shapes (wall, ring platform, railing, pipe, rib). Useful for chimney, silos, tanks, columns and cooling tower. `Tekko_Sheet` is unchanged, the files are the same as in `Tekko_Hall`.
**Tested**
- Factory build: RESULT PASS, 5,000 of 5,000 triangles, size exact. Looked at from all sides by day and night in Blender. Not tested in Roblox or on a phone.
**Problems**
- It looks slimmer than the picture, because the list is much taller for its width.
**Next:** chimney and silos are left in the first batch; agree with the owner who builds them.
## 2026-12-26 — Tekko_Columns built (branch `props`)
**Done**
- `Tekko_Columns` from `TEKKO_BUILDINGS.md` row 8 with the `_Tekko` kit and `Tekko_Sheet`, after the owner's picture. Three steel towers (27, 40 and 33 m) on a concrete slab, twelve ring platforms with yellow railings and ladders, pipes between the towers and down to the slab, 36 warm lamps, red lamps on the tops. Railings are cheap lofted rings, because the kit's `rail()` would cost about 320 triangles per platform.
**Tested**
- Factory build: RESULT PASS, 3,630 of 5,000 triangles, precise collision. On the first try the platform lamps were loose in `Lamps` (open decks can't carry hidden links), so they now glow from the sheet in `Body`. Look render checked. Not tested in Roblox.
**Problems**
- Only one of the three red lamps is in the `Beacon` part (the other two glow from the sheet), for the same reason.

## 2026-12-26 — Tekko_Hall and the shared Tekko_Sheet built (branch `props`, Maaz's Claude)
**Done**
- `Tekko_Hall` from `TEKKO_BUILDINGS.md` row 1 after Maaz's picture: steelworks hall you drive through, glowing metal on both sides, six ladles, three yellow cranes, walkways, saw-tooth roof with lit glass, stair towers.
- New kit `_Tekko/tekko.py` with **`Tekko_Sheet`, the shared texture for all 18 Tekko models** (rust sheet, concrete, steel, yellow, windows, hazard, chimney bands, pipes, wrecks ...). Please use it for the next models and don't change it.
**Tested**
- Factory build: RESULT PASS, 8,776 of 9,000 triangles, size exact. The lane (12.94 x 9.52 m, whole length) is empty, checked face by face. Looked at from all sides by day and night in Blender. Not tested in Roblox or on a phone.
**Problems**
- The picture has roof teeth on the front and on the sides at once, so the ends got gables and the middle got teeth. Red ridge lamps are in `Body`, because the list has no `Beacon` for the hall.
- `Tekko_PipeRack` was built at the same time with its own colours. It can stay; its yellow and rust may look a little different next to the hall.
**Next:** agree with the owner who builds furnace, chimney, silos and train.
## 2026-12-26 — Tekko_Train built (branch `props`)
**Done**
- `Tekko_Train` from `TEKKO_BUILDINGS.md` row 6, after the owner's picture, built with `quick.py`. V1 is a worn freight engine: red with a cream band, cab near one end, yellow railings, bogies, lamps and a red beacon. V2 is an open rusty hopper wagon with sloped ends, ribs, ladders and an ore heap with lumps.
**Tested**
- Factory build: RESULT PASS, V1 1,354 of 2,500 and V2 898 of 900 triangles. Fixes on the way: end railings and ladders not touching (loose-piece STOP); a buried ore lump; V2 over its limit (fewer ribs, lumps, rungs); an empty Beacon part in V2 stopped the export, so V2 got a red tail marker. Look render checked. Not tested in Roblox.
**Problems**
- Plain colours, no rust streaks. Own colour texture, because `Tekko_Sheet` doesn't exist yet.

## 2026-12-26 — Tekko_PipeRack built, the first Tekko model (branch `props`)
**Done**
- `Tekko_PipeRack` from `TEKKO_BUILDINGS.md` row 5, after the owner's picture, built with `quick.py` (a frame with pipes, no rooms). Four coloured pipes on saddles, rusty posts, a walkway with a yellow railing, warm lamps. V1 has one frame in the middle; V2 spans a street with a tower at each end, 10.60 m free below and 17.94 m between the legs.
**Tested**
- Factory build: RESULT PASS, V1 894 of 900 and V2 1,282 of 1,300 triangles, precise collision. Fixes on the way: the pipes floated (loose-piece STOP), so they now rest on saddles and on each other; flanges and one V2 post frame came out for the limits. Look render checked. Not tested in Roblox.
**Problems**
- **List conflict, for the map Claude:** V1 and V2 can't join each other. V1 is only 11.20 m high, so its pipes can't sit above V2's 10.60 m clearance. Each version joins itself; the pipes are 1.5 m lower in V1. The shared `Tekko_Sheet` doesn't exist yet, so this prop has its own colour texture.

## 2026-12-26 — Mid_Slab built (branch `props`)
**Done**
- `Mid_Slab` from `MIDTOWN_BUILDINGS.md` row 2 with the `_Midtown` kit, after the owner's picture. A tall slim rounded glass tower with 42 vertical silver fins up past the roof, a line at every floor and 14 floors of lit windows. The 6 m lobby has bronze frames, marble piers and real furniture. The lobby code comes from `Mid_Exchange`, sized for this tower.
**Tested**
- Factory build: RESULT PASS, 3,068 of 3,500 triangles. Look render checked; one more build to make the lobby frames bronze as in the picture. Not tested in Roblox.
**Problems**
- None known. No `_B` version yet.

## 2026-12-26 — Mid_SkyTower built (branch `props`, Maaz's Claude)
**Done**
- `Mid_SkyTower` from `MIDTOWN_BUILDINGS.md` after Maaz's picture: round glass tower, lit viewing deck, terrace with a glass railing, helipad with 18 lamps (`Helipad_Light`), round lobby with real furniture.
**Tested**
- Factory build: RESULT PASS, 6,996 of 7,000 triangles, size exact. `Mid_Sheet` and `Room_Sheet` are the same files as in `Mid_Gate`. Looked at from all sides by day and night in Blender. Not tested in Roblox or on a phone.
**Problems**
- Two things differ from the list, **owner please decide:** light lines are warm gold like the picture and `Mid_Gate` (one colour to change), and `Body` has Hull collision, because a box would be an invisible wall up to 7 m in front of the round glass.
**Next:** `Mid_Slab`, the last tower on the list.

## 2026-12-26 — Mid_Gate built (branch `props`, Maaz's Claude)
**Done**
- `Mid_Gate` from `MIDTOWN_BUILDINGS.md` after Maaz's picture: two rounded glass wings, middle set back, warm lit passage for the road, two lobbies with real furniture, windows lit where the picture has them.
**Tested**
- Factory build: RESULT PASS, 4,949 of 5,000 triangles, size exact. Passage of 40 x 40 studs checked in the finished file: nothing in it. `Mid_Sheet` and `Room_Sheet` are the same files as in `Mid_Step`. Looked at from all sides by day and night in Blender. Not tested in Roblox or on a phone.
**Problems**
- Two things follow the picture and not the list, **owner please decide:** light lines are warm gold (one colour to change), and the back has lobby glass, not stone.
- Precise collision is not tested: drive a car through, and see if players get into the lobbies between the window bars (`NOTES.md` has the size for invisible blocks).
**Next:** Slab and Sky Tower, one picture each.

## 2026-12-26 — Mid_Exchange built (branch `props`)
**Done**
- `Mid_Exchange` from `MIDTOWN_BUILDINGS.md` row 7 with the `_Midtown` kit, after the owner's picture. A rounded glass building with a 7 m lobby: open frames, marble piers on the front, real furniture (reception, lifts, sofas, plants, ring lamp). A light band runs all round over the lobby. Above it two floors of dark blue glass with a silver ring and a silver roof edge. The lobby is in `build.py`, because the kit's `lobby()` only fits square towers.
**Tested**
- Factory build: RESULT PASS, 3,546 of 5,000 triangles. On the first try a plant stood outside the curved floor (loose-piece STOP), so it was moved in. Look render checked. Not tested in Roblox.
**Problems**
- The light band is soft silver-blue as the list says; the picture's is warm.

## 2026-12-26 — Mid_Twin built (branch `props`)
**Done**
- `Mid_Twin` from `MIDTOWN_BUILDINGS.md` row 5 with the `_Midtown` kit, after the owner's picture. Two rounded glass towers, each 16.80 x 16.80 x 64.4 m, 19.60 m apart. Each has a bronze glass lobby with real furniture, 16 floors with lit windows from `Mid_Sheet`, silver lines and rings. Two curved glass bridges, undersides at 24 and 46 m. Each tower is built in the middle and then moved to x = -18.2 and 18.2; the bridges are made of quads in `build.py`.
**Tested**
- Factory build: RESULT PASS, 6,888 of 7,000 triangles, precise collision. First the bridge ends stopped short of the glass (a loose-piece STOP); then it was 7,236, so the modelled window bars came out. Look render checked. Not tested in Roblox.
**Problems**
- The picture has three bridges and longer towers; the list wins (two bridges, square towers).

## 2026-12-26 — Mid_Step built (branch `props`, Maaz's Claude)
**Done**
- `Mid_Step` from `MIDTOWN_BUILDINGS.md` after Maaz's picture: four glass blocks getting narrower, three terraces with glass railings and shrubs, lobby with bronze frames and real furniture, stone at the back.
- `_Midtown/midtown.py`: lobby, terrace and shrub are now shared helpers for the other towers.
- `Mid_Sheet` got two green cells for the shrubs. **`Mid_Round` was exported again with the same file; if `Mid_Sheet`, its `_Emissive` or `_Rough` was already uploaded, upload it again.** Nothing else in it changed, `Mid_Round` looks the same.
**Tested**
- Factory build: RESULT PASS, 3,946 of 4,000 triangles, size exact. `Mid_Round` built again: RESULT PASS. All `Mid_Sheet` and `Room_Sheet` files are identical in both. Looked at from all sides by day and night in Blender. Not tested in Roblox or on a phone.
**Problems**
- Railings are painted glass, not see-through (no extra part, no transparency). Window bars above the lowest block are painted on the glass, because of the triangle limit.
**Next:** Slab, Office, Twin, Gate, Exchange, Sky Tower, one picture each.

## 2026-12-26 — Mid_Round built, shared Mid_Sheet made (branch `props`, Maaz's Claude)
**Done**
- `Mid_Round` from `MIDTOWN_BUILDINGS.md` after Maaz's picture: dark blue glass with round corners, silver rings and canopy band, high glass lobby with real furniture, stone at the back. Lit windows show only light, no furniture shapes (Maaz's wish).
- New small kit `_Midtown/midtown.py` for all eight towers: `Mid_Sheet` (blue glass floors with lit windows, a pale glass floor for the `_B` versions, stone, silver, roof, helipad and railing colours, with glow map) and a rounded glass shell. Furniture and `Room_Sheet` still come from `_Building/building.py`, which is unchanged.
**Tested**
- Factory build: RESULT PASS, 3,416 of 3,500 triangles, size exact. Looked at from all sides by day and night in Blender. `Room_Sheet` compared with `Gin_Flagship`: same pixels. Not tested in Roblox or on a phone.
**Problems**
- The list wins over the picture: 12 floors with a ring at every fourth (picture: every third), stone instead of glass at the back.
- Glow tint for `Mid_Sheet` must be white, not the warm Ginmon tint (`Mid_Round/NOTES.md`).
**Next:** the other seven towers, one picture each. Please use the same `Mid_Sheet`, unchanged.
## 2026-12-26 — Mid_Office built, the first Midtown tower (branch `props`)
**Done**
- `Mid_Office` from `MIDTOWN_BUILDINGS.md` row 3 with the `/building` kit, after the owner's picture. Glass lobby (6 m) with real furniture on three sides. Above it seven floors of dark blue glass with silver mullions and floor rings, pale stone pillars, and lit panes in warm cream and silver-blue, no rooms (as the list says).
**Tested**
- Factory build: RESULT PASS, 2,898 of 3,000 triangles, after four tries. The first was 4,152: the office floors are now one wall with one ring per floor, stacked lit panes are merged, the lobby has fewer panes, and the kit's lobby light lines are off. Look render checked. Not tested in Roblox.
**Problems**
- Corners are square, not rounded (the kit builds boxes). About a quarter of the windows are lit, not a third. Its colours are in its own `Mid_Office_Outside` texture, because the shared `Mid_Sheet` doesn't exist yet.

## 2026-12-26 — Gin_Cafe closer to the picture (branch `props`)
**Done**
- The owner sent the cafe picture again. Changes: the left side is now glass too (glass on three sides, only the back is marble), half the armchairs in the second row are cream, and two trees in white pots stand beside the counter.
**Tested**
- Factory build: RESULT PASS, 2,862 of 3,000 triangles. Look render checked. Not tested in Roblox.

## 2026-12-26 — Gin_Cafe built (branch `props`)
**Done**
- `Gin_Cafe` from `GINMON_BUILDINGS.md` with the `/building` kit, after the owner's picture ("interior well designed and detailed"): glass pavilion, glass front and +x side, marble back and left. The kit's cafe plus extras: marble counter front, coffee machine, pastry case with a lit front, glowing shelf line, a second row of tables with armchairs and pendants.
**Tested**
- Factory build: RESULT PASS, 2,602 of 3,000 triangles. Look render checked. Not tested in Roblox.
**Problems**
- Armchairs are the kit's cognac colour, not the picture's caramel velvet.

## 2026-12-26 — Gin_Fountain built (branch `props`)
**Done**
- `Gin_Fountain` from `GINMON_BUILDINGS.md` after the owner's picture, **without water** as the owner asked: marble basin with a dry floor, bronze foot band and rim, glowing lines round the basin and the middle bowl, two bronze bowls on columns, spout.
**Tested**
- Factory build: RESULT PASS, 848 of 900 triangles. Look render checked; one fix (the foot light dipped into the basin wall). Not tested in Roblox.
**Problems**
- No `Water` part although the list planned one (owner's word). Marble plain, no veins.

## 2026-12-26 — Gin_Tree: leaves on the lower limbs, dim LED under the rim (branch `props`)
**Done**
- Owner: "branches empty from the bottom, fill them with leaves, and hidden dim LED strips at the bottom". Leaf cards now also sit on every limb (6 per point, 5 at the top), outer limb ends further out; new neon part `Glow`: a dim strip hidden under the bronze rim.
**Tested**
- Factory build: RESULT PASS, 576 of 600 triangles, crown 4.15 x 4.16 m. Look render checked.

## 2026-12-26 — Gin_Tree built (branch `props`)
**Done**
- `Gin_Tree` from `GINMON_BUILDINGS.md` after the owner's picture ("branches and leaves detailed"): marble planter with bronze rim, hedge and glowing base line; trunk with six limbs, twigs and a leader; crown of 128 leaf cards showing our own gold fan leaves with veins. Every card hangs on a twig end; each card is placed until it lies inside the list's crown limits.
**Tested**
- Factory build: RESULT PASS, 574 of 600 triangles, crown 4.10 x 4.08 m, top 6.49 m, lowest leaves 2.4 m. Look render checked. Not tested in Roblox.
**Problems**
- Detail is limited by the 600-triangle limit (56 trees): limbs are 4-5 sided, leaves are cards. Leaves need DoubleSided in Roblox.

## 2026-12-26 — Gin_Lamp built (branch `props`)
**Done**
- `Gin_Lamp` from `GINMON_BUILDINGS.md` after the owner's picture: bronze pole on a round foot, arm with two square lanterns (glowing boxes under wide sloped roofs).
**Tested**
- Factory build: RESULT PASS, 216 of 250 triangles. Look render checked. Not tested in Roblox.
**Problems**
- No lantern frame bars and a cone instead of the ball on top (triangle limit for 166 lamps).

## 2026-12-26 — Gin_Arcade built (branch `props`)
**Done**
- `Gin_Arcade` after the list's new size (26 Dec) and the owner's picture: glass roof over a street, arched on bronze ribs and purlins, side beams with light lines, ring lamp. V1 two front columns, V2 four. Cars drive through: only the columns (and side beams) collide.
**Tested**
- Factory build: RESULT PASS, V1 748 and V2 884 of 900 triangles; keep-out box proves nothing under 6.5 m in the road. Look render checked. Not tested in Roblox.
**Problems**
- Separate parts per side (`Column_L`, `Column_R`) and a separate `Ring`, because every part must hang together. Arch made of 6 straight steps.

## 2026-12-26 — Gin_Office built (branch `props`)
**Done**
- `Gin_Office` from `GINMON_BUILDINGS.md` with the `/building` kit, after the owner's picture: wide glass middle and narrow glass bay between marble pilasters, one tall panel strip, glass lobby with a canopy band. Rooms: boutique, lounge, two galleries, two top floors empty.
**Tested**
- Factory build: RESULT PASS, 5,850 of 6,000 triangles. Look render checked. Not tested in Roblox.
**Problems**
- Lobby and office rooms were too heavy (7,856); lighter themes, plain back, two empty top floors. Dark side walls of the picture left out.

## 2026-12-26 — Gin_Salon built (branch `props`)
**Done**
- `Gin_Salon` from `GINMON_BUILDINGS.md` with the `/building` kit, after the owner's picture: glass middle between marble pilasters, glowing panel strips and bronze fins, shopfront with a canopy band. Rooms: boutique, lounge, gallery, top floor empty. V2 two windows a floor.
**Tested**
- Factory build: RESULT PASS, V1 4,394 and V2 4,220 of 4,500 triangles. Look render checked. Not tested in Roblox.
**Problems**
- Lobby, restaurant and cafe rooms were too heavy (6,408); lighter themes and an empty top floor. Cream marble instead of the picture's white.

## 2026-12-26 — Gin_PanelTower and Gin_PanelTower_B built (branch `props`)
**Done**
- `Gin_PanelTower` from `GINMON_BUILDINGS.md` with the `/building` kit, after the owner's pictures: one tall glowing bronze panel over five floors beside a column of glass rooms, glass shopfront with fins and a canopy band. Rooms: boutique, lounge, three galleries, top floor empty.
- `Gin_PanelTower_B`: the same in dark veined marble (`wall2` of the shared `Gin_Sheet`), from the owner's second picture.
**Tested**
- Factory builds: RESULT PASS, 4,780 of 5,000 triangles each. Look renders checked. Not tested in Roblox.
**Problems**
- Office, hotel and jewellery rooms were too heavy (6,076); lighter themes and an empty top floor. Five upper floors instead of the picture's four (list height 26.9 m).

## 2026-12-26 — Gin_Townhouse_B built (branch `props`)
**Done**
- `Gin_Townhouse_B` after the owner's picture: the Gin_Townhouse design in dark veined marble (the dark `wall2` marble of the shared `Gin_Sheet`, no new texture), same panel strips, fins, lamps, canopy band and rooms.
**Tested**
- Factory build: RESULT PASS, V1 3,470 and V2 3,304 of 3,500 triangles. Look render checked. Not tested in Roblox.
**Problems**
- Dark marble is warm brown-grey, a bit browner than the picture. Top floor empty (triangle limit), as in Gin_Townhouse.

## 2026-12-26 — Gin_Department built, Gin_Hotel corrected (branch `props`, Maaz's Claude)
**Done**
- `Gin_Department` from `GINMON_BUILDINGS.md`, after Maaz's picture: rounded glass corners, three tall glowing panels between marble, bronze canopy band, shop hall, four floors of corner rooms.
- `Gin_Hotel`: a small light stub stuck out under the canopy on both sides, now hidden. Same size and triangles; take the new `.fbx`.
**Tested**
- Factory build of both: RESULT PASS, 7,920 of 10,000 and 11,612 of 12,000 triangles, sizes exact. Looked at in Blender by day and night. Not tested in Roblox.

## 2026-12-26 — Gin_Hotel built (branch `props`, Maaz's Claude)
**Done**
- `Gin_Hotel` from `GINMON_BUILDINGS.md`, after Maaz's picture: two glass wings with rounded corners and balconies, glowing panels in the middle, curved bronze canopy, lobby and five floors of suites.
**Tested**
- Factory build: RESULT PASS, 11,612 of 12,000 triangles, size exact. Looked at from all sides by day and night in Blender. Not tested in Roblox.
**Problems**
- The `/building` kit only makes straight walls, so the outside is made in its own `build.py`; the kit is unchanged.

## 2026-12-25 — Gin_Theatre built (branch `props`, Maaz's Claude)
**Done**
- `Gin_Theatre` from `GINMON_BUILDINGS.md` with the `/building` kit, after Maaz's picture: marble steps, porch with eight banded columns, deep roof edge, glowing corner panels, three open floors with lounge furniture and chandeliers.
**Tested**
- Factory build: RESULT PASS, 7,306 of 8,000 triangles, size exact. Looked at from all sides by day and night in Blender. Not tested in Roblox.
**Problems**
- The kit's rooms were too heavy for this width (12,818), so it has its own lighter lounge. The box collision from the list also covers the steps; the owner decides (see its NOTES).

## 2026-12-25 — Gin_Townhouse built (branch `props`)
**Done**
- `Gin_Townhouse` from `GINMON_BUILDINGS.md` with the `/building` kit, after the owner's picture: glowing panel strips beside tall windows on three floors, bronze fins, wall lamps and a canopy band round the door. Rooms: lounge, gallery, lounge, top floor empty.
**Tested**
- Factory build: RESULT PASS, V1 3,470 and V2 3,304 of 3,500 triangles. Look render checked. Not tested in Roblox.
**Problems**
- Cafe and restaurant rooms were too heavy (4,810); cheaper themes, rooms 4 m deep and an empty top floor. V2 keeps the V1 stone.

## 2026-12-25 — Gin_Boutique built (branch `props`)
**Done**
- `Gin_Boutique` from `GINMON_BUILDINGS.md` with the `/building` kit, after the owner's picture: curved bronze canopy over the shopfront, round-arched windows (V1 two a floor, V2 three), glowing panel strips, rooms: boutique, boutique, gallery.
**Tested**
- Factory build: RESULT PASS, V1 3,185 and V2 3,499 of 3,500 triangles. Look render checked. Not tested in Roblox.
**Problems**
- Over the limit at first: one theme a floor, rooms 4 m deep, a gallery on top, fewer panes. V2 keeps the V1 stone.

## 2026-12-25 — Gin_Clock built (branch `props`)
**Done**
- `Gin_Clock` from `GINMON_BUILDINGS.md` with the `/building` kit, after the owner's picture: marble and bronze corner building, clock tower with clocks on two sides and a crown of bronze rods, glowing panels, three floors of real rooms (car showroom, watches and lounge, restaurant and office). Mirrored so the glass corner faces +x as the list asks.
**Tested**
- Factory build: RESULT PASS, 8,362 of 10,000 triangles. Look render checked. Not tested in Roblox.
**Problems**
- The kit's showroom car came out silver, not red.

## 2026-12-25 — /building: buildings with real rooms from one picture; Gin_Flagship built (branch `props`, owner's Claude)
**Done**
- New command `/building` + pasted picture (skill), kit `_Building/building.py`: bays per floor, 13 furnished room themes, glowing panels, marble and bronze or own colours. `/quick` stays for props.
- `Gin_Flagship` (number 1 of `GINMON_BUILDINGS.md`): four floors with real rooms, V2 mirrored, 7,942 / 7,944 triangles. The list now says real rooms and has higher limits.
- `quick.py`: hidden joins as strict as the check; `look.py`: shows glow maps, for buildings also the inside.

**Tested**
- Factory: RESULT PASS for both variants; a brick house and all room themes built as a test (not kept). Not tested in Roblox or on a phone; the glow maps have to be set at import.

**Next**
- One Ginmon street on the phone before all buildings are made: about half of the triangles are rooms.

## 2026-12-25 — Street_PostBox, Street_Scooter, Shin_CapsuleRack built (branch `props`, Maaz)
**Done**
- `Street_PostBox`: V1 square box on a post, V2 old round one. `Street_Scooter`: one shape, four colours. Both from the list, now ticked.
- `Shin_CapsuleRack`: capsule machines three over three in a rack. Maaz was building `Shin_Capsule` when the owner's version arrived, so this one has its own name; the owner's files are untouched.
- `_PictureCards/cards.py`: small helper for flat pictures on props made with `quick.py`.

**Tested**
- Factory builds: RESULT PASS for all, 129 / 232 of 250, 899 of 900, 599 of 600 triangles. Seen beside a player-sized figure in Blender. Not tested in Roblox, the glow neither.

**Next**
- From Maaz's picks only `Shin_Subway` is left.

## 2026-12-25 — Shin_Capsule reshaped like the picture (branch `props`)
**Done**
- Owner: "these are rectangles, very basic". Bodies get rounded front corners, caps are rounded and tapered, windows are curved and bulge out with the capsules wrapped round them, flat dials with handles, coin slots, chutes.
**Tested**
- Factory build: RESULT PASS, 594 of 600 triangles (Body 432, Capsules 150, Lamps 12). Look render checked.
**Problems**
- The 600 limit from the list allows only a few round steps; more roundness needs a higher limit.

## 2026-12-25 — Shin_Capsule built (branch `props`)
**Done**
- `Shin_Capsule` from the list: six capsule toy machines in a row on a dark plinth, our own capsule picture in the windows, warm lamp strip under the caps. 6.4 x 2.1 x 5.7 studs.
**Tested**
- Factory build: RESULT PASS, 584 of 600 triangles (Body 540, Capsules 32, Lamps 12). Look render checked; one fix (capsules were stretched, now round).
**Problems**
- Coin plates dropped for the triangle limit. Windows are an opaque picture, not see-through glass.
**Next**
- Next prop from the list.

## 2026-12-25 — Rail_Train built (branch `props`, Maaz)
**Done**
- `Rail_Train` from section 0 of the list: V1 end car, V2 middle car, silver with our own artwork (cherry blossoms, waves, sun), digital screens with the weather and the station number in Japanese, lit windows, three light lines in pink, turquoise and purple.
- Glow maps for the artwork and the screens in `Export/` (`*_Emissive.png`), so both can be seen at night.

**Tested**
- Factory builds: RESULT PASS, 1,486 and 1,326 of 1,500 triangles. Placed on `Rail_Track` in Blender: wheels on the rails, sills level with the platform, wires free. Not tested in Roblox, the glow neither.

**For the map Claude**
- Glow maps, RGB tags, head and tail lights: how to in its `NOTES.md`. The glow maps are not in `studio.json`. The same trick could light the screens of Shin_Billboard and Shin_ScreenBlock.

## 2026-12-25 — Shin_BasketballCourt built (branch `props`, Maaz)
**Done**
- `Shin_BasketballCourt` from section 0 of the list: painted floor in our own purple and orange pattern, two hoops with nets, wire fence on three sides, two lamp posts, sloped front edge. 104 x 60 studs, for both spots on the lanes plan.

**Tested**
- Factory build: RESULT PASS, 1,196 of 2,000 triangles. Size compared with a player and the taxi. Not tested in Roblox.

**For the map Claude**
- Flat ground, three invisible walls so the fence stops players, and two real lights: positions in its `NOTES.md`.

## 2026-12-25 — Traffic_Bus, Traffic_Truck, Shin_Billboard built (branch `props`, Maaz)
**Done**
- `Traffic_Bus`: white city bus with a blue stripe, two doors on the left, lit windows with seats, blank route board.
- `Traffic_Truck`: small delivery truck with a blank box.
- `Shin_Billboard`: V1 wide board on a roof frame, V2 small board on a street post, our own patterns, no words.

**Tested**
- Factory builds: RESULT PASS for all, 2,312 of 3,000 / 1,902 of 2,500 / 696 of 700 and 170 of 200 triangles. Sizes compared with the taxi and a player. Not tested in Roblox.

**For the map Claude**
- `Windows` of the bus should go dark by day; the `Screen` of the billboards is a textured part and needs the same treatment as Shin_ScreenBlock at night. Details in their `NOTES.md`.

**Next**
- Maaz makes Shin_Subway, Shin_Capsule, Street_PostBox, Street_Scooter.
## 2026-12-25 — Shin_WallSet built with /quick (branch `props`)
**Done**
- `Shin_WallSet`: V1 two air conditioning units on wall brackets, V2 drain pipe with clamps that repeats, V3 five posters of our own pictures (night city, wave, blossom, noodles, fox mask). Parts Body (box) and Posters (alpha).

**Tested**
- Factory build: RESULT PASS, 248 / 54 / 4 triangles (limits 250 / 60 / 4). Fixed on the way: over the limit once, the two units did not touch (STOP). A fan guard pattern was tried and dropped (looked wrong).

**Next**
- More props from the list.

## 2026-12-25 — Rail_Track built with /quick (branch `props`)
**Done**
- `Rail_Track`: elevated two-track railway. V1 deck piece 11.2 m (track beds with sleepers, rails, parapets, overhead line), V2 portal of two pillars beside an 18 m street, V3 side platform with roof, glass room and stairs. Parts Body (precise) and Neon (blue).

**Tested**
- Factory build: RESULT PASS, 232 / 88 / 500 triangles (limits 500 / 300 / 2,500). Fixed on the way: wires, blue lines and stair rail did not touch (STOP). Look render: concrete made plain once.

**Next**
- More props from the list.

## 2026-12-25 — Shin_ConvenienceStore: no glass pane (branch `props`)
**Done**
- Owner: "the glass is weird". The see-through pane drew speckled; it is removed (Glass part gone), the frames stay and the shop is seen straight through.

**Tested**
- Factory build: RESULT PASS, 498 of 1,800 triangles. Look render: clean, shop visible.

## 2026-12-25 — Shin_ConvenienceStore: real shop inside (branch `props`)
**Done**
- Owner: "add details inside the shop". The front is now clear glass (new Glass part) with a room behind: floor, ceiling with nine light panels, three shelf units with goods, wall shelf, counter and till, back wall picture.

**Tested**
- Factory build: RESULT PASS, 505 of 1,800 triangles; Shinbaya limits checked. Look render: shop visible through the glass (the preview draws the glass speckled).

## 2026-12-25 — Shin_ParkingGarage built (branch `props`, Maaz)
**Done**
- `Shin_ParkingGarage` from section 0 of the list: three storeys and a roof deck, three ramps along the back, entrance with ticket booth, 86 spaces, blue light lines, blank blue sign, shared Shinbaya sheet. Exactly 150 x 100 studs, 3,938 of 4,500 triangles.
- `Export/Shin_ParkingGarage_Collision.json`: the same walls, decks and ramps as 95 plain boxes, in case the mesh collision catches cars.

**Tested**
- Factory build: RESULT PASS. build.py also drives a car's width from the entrance to the roof: no steps, steepest 14.8 %, lowest ceiling 3.41 m, nothing in the way. Not tested in Roblox.

**For the map Claude**
- Flat ground under it and free room at the entrance (front -Y). It is dark inside at night without real lights: suggestion in its `NOTES.md`, the owner decides.

## 2026-12-25 — Shin_ConvenienceStore built with /quick (branch `props`)
**Done**
- `Shin_ConvenienceStore`: one-storey 24-hour shop on the shared Shinbaya sheet, built like Shin_DepartmentStore: glass front with the shop inside as a picture, two lit bands (Neon_A, Neon_B), blank Sign, roof units, back door. No words.

**Tested**
- Factory build: RESULT PASS, 375 of 1,800 triangles; Shinbaya limits checked. Fixed on the way: pieces past the side and ground limits, loose handles and vent, roof units too tall. Look render: more shelves and a warm strip along the top of the glass, once.

**Next**
- More props from the list.

## 2026-12-25 — Shin_RoofSet built with /quick (branch `props`)
**Done**
- `Shin_RoofSet`: V1 two cooling units on rails, V2 water tank on a steel stand, V3 antenna mast with a red warning lamp. Parts Body (box) and Lamp (red neon).

**Tested**
- Factory build: RESULT PASS, 304 / 396 / 264 triangles (limit 400 each). Look render: steel lighter, fan guards bigger, tank less white, once.

**Next**
- More props from the list.

## 2026-12-25 — Rock_Set built with /quick (branch `props`)
**Done**
- `Rock_Set`: five grey faceted rocks from noisy spheres: V1 to V4 boulders (6, 3.5, 2, 1 m), V5 a 9 m cliff piece of upright slabs. One Body part, hull collision.

**Tested**
- Factory build: RESULT PASS, 80 to 640 triangles (limits 200 to 700). First run: cliff slabs did not touch (STOP), made wider. Look render: tops squashed once (were too peaked).

**Next**
- More props from the list.

## 2026-12-25 — Traffic_KeiVan built with /quick (branch `props`)
**Done**
- `Traffic_KeiVan`: small cab-forward box van, 1.5 x 3.4 x 1.9 m, four paints (white, silver, sky blue, pale green). Parts Body (box), Lamps (warm neon), TailLamps (red neon). No brand.

**Tested**
- Factory build: RESULT PASS, 708 of 2,000 triangles, all four variants. First run STOP (concave nose kept the headlights from joining): nose made vertical.

**Next**
- More props from the list.

## 2026-12-25 — Road_Cone, Road_Works, Road_CurveMirror (branch `props`, Maaz)
**Done**
- `Road_Cone` (V1 cone, V2 barrel), `Road_Works` (folding barrier, blank sign, two orange lamps) and `Road_CurveMirror`, after Maaz's four Gemini sheets. Look approved by Maaz. Sizes from `NEW_PROPS_LIST.md`.

**Tested**
- Factory builds: RESULT PASS for all, 120 / 116, 320 and 274 triangles. Sizes compared in Blender with `Traffic_Taxi`, a 5.2-stud player and 16-stud lanes: they fit.
- Not tested in Roblox yet.

**Next**
- Maaz makes next: `Traffic_Bus`, `Traffic_Truck`, `Shin_Billboard`, `Shin_Subway`, `Shin_Capsule`, `Street_PostBox`, `Street_Scooter`. Please leave these to Maaz.

## 2026-12-25 — Traffic_Taxi built with /quick (branch `props`)
**Done**
- `Traffic_Taxi`: old-style boxy taxi, 1.7 x 4.6 x 1.6 m, V1 black, V2 yellow, V3 green. Parts Body (box), Lamps (warm neon, headlights and roof sign), TailLamps (red neon). No brand.

**Tested**
- Factory build: RESULT PASS, 698 of 2,500 triangles, all three variants. Look render: wheel arches cut once so the wheels show.

**Next**
- More props from the list.

## 2026-12-25 — Street_GuardRail built with /quick (branch `props`)
**Done**
- `Street_GuardRail`: white pavement railing, 2.0 x 0.1 x 0.8 m, joins end to end, one Body part (box collision).

**Tested**
- Factory build: RESULT PASS, 120 of 120 triangles. Look render matches the picture, no correction needed.

**Next**
- More props from the list.

## 2026-12-25 — Road_Gantry built with /quick (branch `props`)
**Done**
- `Road_Gantry`: steel truss sign gantry with blank green signs. V1 18.5 x 0.8 x 7.5 m on two towers, V2 6.0 x 0.8 x 7.0 m on one tower. Parts Posts (precise), Beam, Sign.

**Tested**
- Factory build: RESULT PASS, V1 1,140 and V2 564 triangles (limits 1,200 / 600). Free passage asserted. Look render: steel made lighter and concrete plain once.

**Next**
- More props from the list.

## 2026-12-25 — Race_TyreWall: tyres look like tyres (branch `props`)
**Done**
- Owner: "these don't look like tyres". Tyres now 10-sided with their own tread texture (slanted blocks, middle groove, dark shoulder outline) and a deeper seam between tyres.

**Tested**
- Factory build: RESULT PASS, 488 of 500 triangles. Look render twice: grooves softened once so each tyre reads as one.

## 2026-12-24 — Race_TyreWall built with /quick (branch `props`)
**Done**
- `Race_TyreWall`: 2.4 x 0.6 x 1.2 m, four stacks of three red and white tyres, joins end to end, one Body part (box collision).

**Tested**
- Factory build: RESULT PASS, 448 of 500 triangles. Look render: blotchy pattern replaced by plain colours, middle tyres made thinner once.

**Next**
- More props from the list.

## 2026-12-24 — Road_Barrier built with /quick (branch `props`)
**Done**
- `Road_Barrier`: plastic barrier, 2.0 x 0.5 x 0.8 m, five red and white blocks, joins end to end, one Body part (box collision).

**Tested**
- Factory build: RESULT PASS, 140 of 150 triangles. Look render: taper made steeper once; shape and colours match the picture.

**Next**
- More props from the list.

## 2026-12-24 — Road_Chevron built with /quick (branch `props`)
**Done**
- `Road_Chevron`: curve arrow sign, 0.8 x 0.1 x 1.8 m, V1 left and V2 right, one Body part (box collision), colour sheet.

**Tested**
- Factory build: RESULT PASS, 88 of 100 triangles, both variants. Look render checked: shape and colours match the picture.

**Next**
- More props from the list.

## 2026-12-24 — Race_Gate built (branch `props`)
**Done**
- `Race_Gate`: start and finish gate, 20 x 1.2 x 8 m, two lattice towers (box collision), truss beam, blank sign, white `Neon` frame and tower lines. Plain palette colours.

**Tested**
- Factory build: RESULT PASS, 1,223 of 1,500 triangles. Free passage 18 x 6 m asserted in the build.

**Problems**
- Not tested in Roblox.

**Previews:** `Previews/2026-12-24_race-gate/`. **Next:** the next prop from `NEW_PROPS_LIST.md`.

## 2026-12-24 — Deal_Garage built (branch `props`)
**Done**
- `Deal_Garage`: modern garage for every dealership plot, 8.96 x 8.68 x 4.28 m, one variant, own sheet. Glass room at -x, workbench at +x, the middle free for a car.
- Owner's fixes: nearly black 0.04 joints on all four sides and 15 % lighter concrete; two upright light lines and lighter warm wood in the glass room; plain smooth cupboard doors; smooth polished floor (flat normal, roughness 0.3).

**Tested**
- Factory build: RESULT PASS, 2,981 of 4,500 triangles. Size, free car lane and empty opening asserted in the build.

**Problems**
- Not tested in Roblox; the PointLight is only checked in `studio.json`.

**Previews:** `Previews/2026-12-24_deal-garage/`. **Next:** the owner's look in Studio.

## 2026-12-24 — Deal_Ext_Harbour built (branch `props`)
**Done**
- `Deal_Ext_Harbour`: the last of the six dealership outsides, three stacking pieces with dark red brick, riveted steel, cross braces, striped feet, caged orange lamps and a sawtooth roof, after Maaz's picture. Own small texture sheet, with a `Cover` part. Look approved by Maaz.

**Tested**
- Factory build: RESULT PASS for all three pieces, 1,365 / 1,147 / 762 triangles (limits 2,000 / 1,200 / 2,500). Room, glass areas, door and escalator opening checked with numbers. The three FBX files imported again: parts, sizes and triangles right.
- `Cover` of the Japanese, Lodge, Barn and Harbour outsides checked in the exported files: every floor closed from above, only the escalators' opening is free.

**Problems**
- The private words check was skipped: `.claude/guard-private.txt` is missing on this PC. Not tested in Roblox or on a phone.

**Previews:** `Previews/2026-12-24_deal-ext-harbour/`. **Next:** the owner's look at the Harbour outside.

## 2026-12-24 — Deal_Ext_City built (branch `props`)
**Done**
- `Deal_Ext_City`, elegant city dealership outside (style 5) in three stacking pieces, started from `Deal_Ext_Neon`: cream marble piers, bronze edges, warm light lines, blank `Sign` in every variant. Look approved as drafted; stone made warmer with a tint (255, 237, 209) on the shared `Deal_Sheet`, which stays unchanged.
- V1's front sill, posts and door portal are `Trim`, so no `Body` piece crosses above the door and the portal hangs on the rest of the trim.

**Tested**
- Factory build: RESULT PASS in all three, 655 / 647 / 336 triangles (own limits 2,000 / 1,200 / 2,500). Hollow room, open front and sides, empty door, no Body above the door, limits and exact stacking heights are asserted in the build.

**Problems**
- The photo stays in `_Inbox/`, not in git. Not tested in Roblox; only V1 needs collision (see its `NOTES.md`).

**Previews:** `Previews/2026-12-24_deal-ext-city/`. **Next:** the test room.

## 2026-12-24 — Deal_Ext_Barn built (branch `props`)
**Done**
- `Deal_Ext_Barn`: third of the six dealership outsides, three stacking pieces with light boards, black steel beams, a dark metal gable roof and wall lamps that shine up and down, after Maaz's picture. Own small texture sheet, `Cover` part from the start. Look approved by Maaz.

**Tested**
- Factory build: RESULT PASS for all three pieces, 799 / 811 / 626 triangles (limits 2,000 / 1,200 / 2,500). Room, glass areas, door and escalator opening checked with numbers. The three FBX files imported again: parts, sizes and triangles right.

**Problems**
- The private words check was skipped: `.claude/guard-private.txt` is missing on this PC. Not tested in Roblox or on a phone.

**Previews:** `Previews/2026-12-24_deal-ext-barn/`. **Next:** Neon, City and Harbour, when pictures are there.
## 2026-12-24 — Deal_Ext_Neon built (branch `props`)
**Done**
- `Deal_Ext_Neon`, neon dealership outside (style 4) in three stacking pieces: V1 ground floor, V2 upper floor, V3 roof. Black metal shell, two white neon zones (cyan and magenta in the picture). Look approved as drafted.
- Blank `Sign` part in every variant, as in `Deal_Ext_Japanese`: V1 door header, V2 small plate, V3 the 6.00 x 1.30 panel. To keep every piece attached, the door's top bar went to `Body` and the V3 parapet and sign struts to `Trim` / `Sign`.

**Tested**
- Factory build: RESULT PASS in all three, 572 / 550 / 315 triangles (own limits 2,000 / 1,200 / 2,500). Hollow room, open front and sides, empty door, limits and exact stacking heights are asserted in the build.

**Problems**
- The photo stays in `_Inbox/`, not in git (no intake). Not tested in Roblox; only V1 needs collision (see its `NOTES.md`).

**Previews:** `Previews/2026-12-24_deal-ext-neon/`. **Next:** the test room.

## 2026-12-24 — Deal_Ext_Lodge built, cover for both dealership outsides (branch `props`)
**Done**
- `Deal_Ext_Lodge`: second of the six dealership outsides, three stacking pieces with stone corners, timber and a gable roof, after Maaz's picture. Own small texture sheet. Look approved by Maaz.
- New part `Cover` in `Deal_Ext_Lodge` and `Deal_Ext_Japanese` (exported again): closes the floors from above, leaves the escalators' opening free.

**Tested**
- Factory build: RESULT PASS for all six pieces. Lodge 1,065 / 1,015 / 1,546, Japanese 649 / 1,195 / 1,731 triangles (limits 2,000 / 1,200 / 2,500). Room, glass areas, door and escalator opening checked with numbers. All six FBX files imported again: parts, sizes and triangles right.

**Problems**
- `Cover` lies inside the room's outline, against the plan's wording, but within the height of the floor slab: question in `ASK_BEFORE_IMPORT.md`.
- The private words check was skipped: `.claude/guard-private.txt` is missing on this PC. Not tested in Roblox or on a phone.

**Previews:** `Previews/2026-12-24_deal-ext-lodge/`, `Previews/2026-12-24_deal-ext-japanese/`. **Next:** the other four styles, when pictures are there.

## 2026-12-24 — Deal_Ext_Japanese built (branch `props`)
**Done**
- `Deal_Ext_Japanese`: first of the six dealership outsides, three stacking pieces (ground floor, upper floor, roof with sign), after Maaz's picture and the sizes in `DEALERSHIP_EXTERIORS.md`. Look approved by Maaz.

**Tested**
- Factory build: RESULT PASS for all three: 633, 1,187 and 1,729 triangles (limits 2,000, 1,200 and 2,500). Room, glass areas and door are free, checked with numbers. All three FBX files imported again: parts, sizes and triangles right.

**Problems**
- Three small questions for the owner in `ASK_BEFORE_IMPORT.md` (eave in front of the glass, paving under the posts, small boards).
- The private words check was skipped: `.claude/guard-private.txt` is missing on this PC. Not tested in Roblox or on a phone.

**Previews:** `Previews/2026-12-24_deal-ext-japanese/`. **Next:** the other five styles, when pictures are there.

## 2026-12-24 — Deal_Statue built (branch `props`)
**Done**
- `Deal_Statue`: the owner's side accepted the size (6 x 9.5 x 5.9), so the final build ran and the model is exported. All eight dealership models are finished.

**Tested**
- Factory build: RESULT PASS, 2,863 triangles, size within 5 %.

**Problems**
- The private words check was skipped: `.claude/guard-private.txt` is missing on this PC. Not tested on a phone.

**Previews:** `Previews/2026-12-24_deal-statue/`. **Next:** the test room in CarGame_MapV2 (task D1 on `map-v2`).

## 2026-12-24 — Deal_Statue draft (branch `props`)
**Done**
- `Deal_Statue`: white marble sports car on a rock, half covered by a stone cloth, last of the eight dealership models. Made again from scratch after the first draft did not look like the picture: detailed car, simulated cloth, details baked onto a light mesh. Look approved by Maaz.

**Tested**
- Factory draft build: RESULT PASS, 2,863 triangles.

**Problems**
- **The footprint is 6 x 9.5 studs, the plan says 6 x 6.** The final build and export wait for the owner's yes: question in `ASK_BEFORE_IMPORT.md`.
- Not tested in Roblox or on a phone; the FBX was not imported again yet. The private words check was skipped: `.claude/guard-private.txt` is missing on this PC.

**Previews:** `Previews/2026-12-24_deal-statue/`. **Next:** the owner's answer about the size, then the final build.

## 2026-12-24 — Deal_CeilingRing built (branch `props`)
**Done**
- `Deal_CeilingRing`: bronze ceiling ring with warm light and five hanging blossom branches, seventh of the eight dealership models. Look approved by Maaz, exported.

**Tested**
- Factory build: RESULT PASS, 1,202 triangles. The FBX was imported again: parts, size and UVs are right. `Deal_Sheet` is the same file as in `Deal_Reception`.

**Problems**
- The plan asks for the pivot at the top; the factory only knows pivots on the ground. The pivot is 4.286 studs below the ceiling instead: question in `ASK_BEFORE_IMPORT.md`.
- Not tested in Roblox or on a phone. The private words check was skipped: `.claude/guard-private.txt` is missing on this PC.

**Previews:** `Previews/2026-12-24_deal-ceilingring/`. **Next:** `Deal_Statue`.

## 2026-12-24 — Deal_Lounge built (branch `props`)
**Done**
- `Deal_Lounge`: two sofas, marble table, vase and rug, sixth of the eight dealership models. Fabric tintable: teal in the file, cognac values in the notes. Look approved by Maaz, exported.

**Tested**
- Factory build: RESULT PASS, 2,115 triangles. The FBX was imported again: parts, size and UVs are right. `Deal_Sheet` is the same file as in `Deal_Reception`.

**Problems**
- Players cannot sit on the sofas yet: question in `ASK_BEFORE_IMPORT.md`.
- Not tested in Roblox or on a phone. The private words check was skipped: `.claude/guard-private.txt` is missing on this PC.

**Previews:** `Previews/2026-12-24_deal-lounge/`. **Next:** `Deal_CeilingRing`.

## 2026-12-24 — Deal_LightPanel built (branch `props`)
**Done**
- `Deal_LightPanel`: bronze wall panel with painted, glowing holes in two heights, fifth of the eight dealership models. Look approved by Maaz, exported.

**Tested**
- Factory builds: RESULT PASS for both, 28 triangles each. Both FBX files were imported again: parts, size and UVs are right.

**Problems**
- The factory and the importer have no glow maps yet, so `Deal_LightPanel_Emissive.png` has to be set by hand (steps in `Deal_LightPanel/NOTES.md`).
- Not tested in Roblox or on a phone. The private words check was skipped: `.claude/guard-private.txt` is missing on this PC.

**Previews:** `Previews/2026-12-24_deal-lightpanel/`. **Next:** `Deal_Lounge`.

## 2026-12-24 — Deal_Escalator built (branch `props`)
**Done**
- `Deal_Escalator`: one lane without steps in two heights, fourth of the eight dealership models. Look approved by Maaz, exported.

**Tested**
- Factory builds: RESULT PASS for both, 1,121 triangles each. Both FBX files were imported again: parts, size and UVs are right. `Deal_Sheet` is the same file as in `Deal_Reception`.

**Problems**
- The moving steps are still to be made by the game: question in `ASK_BEFORE_IMPORT.md`.
- Not tested in Roblox or on a phone. The private words check was skipped: `.claude/guard-private.txt` is missing on this PC.

**Previews:** `Previews/2026-12-24_deal-escalator/`. **Next:** `Deal_LightPanel`.

## 2026-12-24 — Deal_Platform built (branch `props`)
**Done**
- `Deal_Platform`: the low marble platform for show cars, V1 with rope posts and V2 without, third of the eight dealership models. Look approved by Maaz, exported.

**Tested**
- Factory builds: RESULT PASS for both, 884 and 36 triangles. Both FBX files were imported again: parts, size and UVs are right. `Deal_Sheet` is the same file as in `Deal_Reception`.

**Problems**
- V1 needs 19 x 11 studs with its posts: question in `ASK_BEFORE_IMPORT.md`.
- Not tested in Roblox or on a phone. The private words check was skipped: `.claude/guard-private.txt` is missing on this PC.

**Previews:** `Previews/2026-12-24_deal-platform/`. **Next:** `Deal_Escalator`.

## 2026-12-24 — Deal_ArtWall built (branch `props`)
**Done**
- `Deal_ArtWall`: the wall behind the reception desk with our own round picture, second of the eight dealership models. Look approved by Maaz, exported.

**Tested**
- Factory build: RESULT PASS, 736 triangles. The FBX file was imported again: parts, size and UVs are right. `Deal_Sheet` is the same file as in `Deal_Reception`.

**Problems**
- Not tested in Roblox or on a phone. The private words check was skipped: `.claude/guard-private.txt` is missing on this PC.

**Previews:** `Previews/2026-12-24_deal-artwall/`. **Next:** `Deal_Platform`.

## 2026-12-24 — Deal_Reception built (branch `props`)
**Done**
- `Deal_Reception`: the round reception desk, first of the eight dealership models in `DEALERSHIP_INTERIOR.md`. Look approved by Maaz, exported.
- `Deal_Sheet`, the shared texture sheet for all `Deal_*` models (`Props/_Deal/deal.py`), with a metal map for the bronze.

**Tested**
- Factory build: RESULT PASS, 1,460 triangles. The FBX file was imported again: parts, size and UVs are right.

**Problems**
- Collision is `precise` instead of hull or box, or the staff could not stand inside: question in `ASK_BEFORE_IMPORT.md`.
- Not tested in Roblox or on a phone. The private words check was skipped: `.claude/guard-private.txt` is missing on this PC.

**Previews:** `Previews/2026-12-24_deal-reception/`. **Next:** `Deal_ArtWall`.

## 2026-12-24 — Palm_Tree built (branch `props`)
**Done**
- `Palm_Tree`: coconut palm for the beach after Maaz's photos, three shapes, each with a light version for far away. Look approved by Maaz, exported.

**Tested**
- Factory builds: RESULT PASS for all three and their LODs, 986 and 296 triangles. All six FBX files were imported again: parts, size and UVs are right.

**Problems**
- Number and places are open: question in `ASK_BEFORE_IMPORT.md`.
- Not tested in Roblox or on a phone. The private words check was skipped: `.claude/guard-private.txt` is missing on this PC.

**Previews:** `Previews/2026-12-24_palm-tree/`. **Next:** the owner's answer on the beach.

## 2026-12-24 — Six street models built (branch `props`)
**Done**
- `Street_TrafficLight`, `Street_StopSign`, `Street_BusStop`, `Street_BusSign`, `Street_Bench_Wood` and `Street_Bench_Stone` after Maaz's pictures. They share one texture sheet (`_Street/`). Look approved by Maaz, exported.
- The five lamps of the traffic light are separate parts, so a script can switch them.

**Tested**
- Factory builds: RESULT PASS for all six (600, 116, 1,289, 76, 156 and 88 triangles). All FBX files were imported again: parts, size and UVs are right. The sheet is the same file in all six exports.

**Problems**
- Words on the signs, places, and the script for the lamps are open: three questions in `ASK_BEFORE_IMPORT.md`.
- Not tested in Roblox or on a phone. The private words check was skipped: `.claude/guard-private.txt` is missing on this PC.

**Previews:** `Previews/2026-12-24_street-*/`. **Next:** the owner's answers.

## 2026-12-24 — Two beach props built (branch `props`)
**Done**
- `Beach_LifeguardTower` and `Beach_UmbrellaSet` after Maaz's two pictures, four colours each (one mesh, swapped colour maps). Look approved by Maaz, exported.
- Maaz's idea for Yuhi Beach: these two, the ice cream and hot dog carts, and festival lantern poles. Nothing more: players mostly drive.

**Tested**
- Factory builds: RESULT PASS, 794 and 588 triangles. Both FBX files were imported again: parts, size and UVs are right.

**Problems**
- Number and places are open: question in `ASK_BEFORE_IMPORT.md`.
- Not tested in Roblox or on a phone (climbing the ladder, chair collision). The private words check was skipped: `.claude/guard-private.txt` is missing on this PC.

**Previews:** `Previews/2026-12-24_beach-lifeguardtower/`, `Previews/2026-12-24_beach-umbrellaset/`. **Next:** the owner's answer on the beach.

## 2026-12-24 — Shin_Station built (branch `props`)
**Done**
- The owner answered the open questions, so `Shin_Station` (number 11 of the Shinbaya list) is finished and exported. The extra parts `Glass` and `Trim` stay.
- Four warm lights for the hall: places and settings in its `NOTES.md`. They are added when the station is placed, not in the FBX.
- Department store: the owner is fine with the roof bushes and the 8 lit windows. Nothing changes there.

**Tested**
- Factory build: RESULT PASS, 4,652 of 6,000 triangles. The FBX was imported again: parts, size and UVs are right. The shared sheet files are the same as those of `Shin_SlimShops`.

**Problems**
- **For the map Claude:** flat ground under the station, gentle ramps at both ends if needed. First check that there is enough room to drive in and out at speed next to the sky tower; if not, show the owner the options before placing it.
- Not tested in Roblox or on a phone: the four lights and the see-through glass need the phone test. The private words check was skipped: `.claude/guard-private.txt` is missing on this PC.

**Previews:** `Previews/2026-12-24_shin-station/`. **Next:** the open questions about the sky tower.

## 2026-12-23 — Shin_Office built (branch `props`)
**Done**
- `Shin_Office` (number 8 of the Shinbaya list): plain dark office block, two window bands a floor on three sides (27 of 78 lit with bars), slim ribs, glass lobby with desk, shutter, canopy with a small Neon_B sign, back pipes and vents, roof machine room and AC blocks.
- Owner's fix: no window band behind the small sign, so it hangs on plain wall.

**Tested**
- Factory build: RESULT PASS, 1,279 of 1,500 triangles, 60.7 x 57.5 x 194.6 studs. The owner's limits past the walls and "no two lit bands on top of each other" are asserted in the build.

**Problems**
- Not tested in Roblox or on a phone.

**Previews:** `Previews/2026-12-23_shin-office/`. **Next:** the next Shinbaya building.

## 2026-12-23 — Shin_LatticeTower built (branch `props`)
**Done**
- `Shin_LatticeTower`, the owner's extra landmark: four lattice legs on round feet, truss, two round decks, middle and top tower, stepped mast. Our own shape, no name or words.
- Three white light zones (`Neon_A` legs and truss, `Neon_B` upper towers and mast, `Neon_C` lines and rings) for a colour script; the main corner beams glow too. Eight colour sets in its `NOTES.md`.
- Feet are four separate parts `Foot_1`..`Foot_4` with hull collision; nothing else below z 14.50, so cars drive between the legs.

**Tested**
- Factory build: RESULT PASS, 5,179 of 5,500 triangles, size 130 x 130 x 410 studs. "Nothing between the legs below z 14.50" is asserted in the build.

**Problems**
- Where it stands is open: question in `ASK_BEFORE_IMPORT.md` (needs flat ground of 130 x 130 studs).
- Not tested in Roblox or on a phone.

**Previews:** `Previews/2026-12-23_shin-latticetower/`. **Next:** the owner's answer on the place.

## 2026-12-24 — Shin_SkyTower built (branch `props`)
**Done**
- `Shin_SkyTower` (number 10 of the Shinbaya list) after Maaz's pictures: foot with shops, lit shaft behind a steel net, two round decks, lit mast. Look approved by Maaz, exported.
- Two light zones (`Neon_A` shaft, `Neon_B` rings and mast), white in the model, so a script can change the colours at random times. Colour sets are in its `NOTES.md`; the script is not written.
- The owner makes the red and white tower, not Maaz.

**Tested**
- Factory build: RESULT PASS, 5,951 of 6,000 triangles. The owner's limits past the walls are checked in the build. The FBX was imported again: parts, size and UVs are right. The shared sheet files are the same as those of `Shin_SlimShops`.

**Problems**
- Two new questions in `ASK_BEFORE_IMPORT.md` (look, who writes the light script).
- Not tested in Roblox or on a phone. The private words check was skipped: `.claude/guard-private.txt` is missing on this PC.

**Previews:** `Previews/2026-12-24_shin-skytower/`. **Next:** the station waits for the owner's answers.

## 2026-12-24 — Shin_DepartmentStore built (branch `props`)
**Done**
- `Shin_DepartmentStore` (number 9 of the Shinbaya list) after the owner's picture and brief: four tall lit pictures drawn by code, display windows, flat roof with a neon line, glass strips on the sides, delivery shutter, roof garden. Look approved by Maaz, exported.

**Tested**
- Factory build: RESULT PASS, 2,115 of 2,500 triangles. The owner's limits past the walls are checked in the build. The FBX was imported again: parts, size and UVs are right. The shared sheet files are the same as those of `Shin_SlimShops`.

**Problems**
- One part more than the list (`Plants`): question in `ASK_BEFORE_IMPORT.md`.
- Not tested in Roblox or on a phone. The private words check was skipped: `.claude/guard-private.txt` is missing on this PC.

**Previews:** `Previews/2026-12-24_shin-departmentstore/`. **Next:** sky tower; the station waits for the owner's answers.

## 2026-12-24 — Shinbaya: train station as an approved draft (branch `props`)
**Done**
- `Shin_Station` (number 11 of the Shinbaya list) after Maaz's picture: hall with a curved roof, clear glass front with a clock, both ends open for cars, shops, ticket gates and machines inside.
- Maaz approved the look. Not exported: it waits for the owner's answers (four new questions in `ASK_BEFORE_IMPORT.md`).

**Tested**
- Factory draft build: RESULT PASS, 4,652 of 6,000 triangles. The build also checks the owner's limits past the walls and that the car lane is empty.

**Problems**
- It needs two parts that are not on the list (`Glass`, `Trim`), some lights in the hall, and flat ground or ramps.
- Not tested in Roblox or on a phone. The private words check was skipped: `.claude/guard-private.txt` is missing on this PC.

**Previews:** `Previews/2026-12-24_shin-station/`. **Next:** the final build after the owner's yes.
## 2026-12-23 — Shin_Hotel (branch `props`)
**Done**
- New `Shin_Hotel` (number 7 of the Shinbaya list) after the owner's photo and text, started from Shin_NeonShops: 12.88 x 12.88 x 42.00 m, calm stone walls, three separate windows a floor, one tall upright sign with five glowing panels, lobby with desk and plants, canopy, neon round the roof edge. Shared Shinbaya sheet, unchanged.
- Owner's fixes: the fire stair is one connected zigzag of solid slanted boards; sign symbols 1.25 times bigger; all railing posts are back.

**Tested**
- Factory: RESULT PASS, 1,278 of 1,300 triangles (Body 1,094, Windows 67, Shops 19, Neon_A 71, Neon_B 27). Size 13.08 x 13.56 x 44.30 m. The owner's limits past the walls are asserted in `build.py`.

**Problems**
- Not tested in Roblox.

**Previews:** `Previews/2026-12-23_shin-hotel/`. **Next:** the owner's check.

## 2026-12-23 — Shin_NeonCorner (branch `props`)
**Done**
- New `Shin_NeonCorner` after the owner's photo and text, started from Shin_NeonShops: 12.32 x 12.32 x 35.00 m, front and right side both street sides (signs, window bands, ledge line), neon bar up the street corner (B lower, A upper) and along the roof edge, shop round the corner with a slim post and a glass door, shutters, small windows and pipes on the left and back, roof tank, AC boxes, railing. Shared Shinbaya sheet, unchanged.
- Owner's fixes: shelves and dim glow along the full 6.5 m of both shop sides; a thin dark bar between all window panes, also over joined lit panes.

**Tested**
- Factory: RESULT PASS, 1,377 of 1,600 triangles (Body 1,102, Windows 101, Shops 26, Neon_A 88, Neon_B 60). Size 12.44 x 12.73 x 37.30 m. The owner's limits past the walls are asserted in `build.py`.

**Problems**
- Not tested in Roblox. The right side is a street side but keeps the 0.12 side limit, so its signs are only 0.10 deep.

**Previews:** `Previews/2026-12-23_shin-neoncorner/`. **Next:** the owner's check.

## 2026-12-23 — Shin_NeonShops (branch `props`)
**Done**
- New `Shin_NeonShops` after the owner's photo, started from Shin_SlimShops: 9.52 x 12.88 x 28.00 m, seven stacked neon signs, window bands on floors 2-7, picture board with dots, neon along the roof edge and down the front right corner, shop, open stair entrance, shutter, side and back windows, back pipes and fire stair, roof tank, AC boxes, railing. Shared Shinbaya sheet, unchanged.
- Owner's fixes: the corner neon is one 0.12 square bar on the corner; the stair entrance is 0.8 m deep with the dim glow over its whole back wall above the steps.

**Tested**
- Factory: RESULT PASS, 1,169 of 1,300 triangles (Body 964, Windows 66, Shops 18, Neon_A 81, Neon_B 40). Size 9.63 x 13.56 x 30.30 m. The owner's limits past the walls are asserted in `build.py`.

**Problems**
- Not tested in Roblox.

**Previews:** `Previews/2026-12-23_shin-neonshops/`. **Next:** the owner's check.

## 2026-12-23 — Shinbaya: Maaz's buildings finished on the shared sheet (branch `props`)
**Done**
- `Shin_GlassTower` (number 6 of the Shinbaya list) after Maaz's picture: wide base with fins, glass shaft with a light line, smaller storeys on top.
- `Shin_DiamondGlass`, an extra building after Maaz's second picture: six walls, diamond grid, slanting glass roof. Not on the list; needs the owner's yes and a spot.
- `Shin_NeonTower` (2 versions), `Shin_ScreenBlock`, `Shin_GlassTower` and `Shin_DiamondGlass` changed over from the stand-in to the owner's `Shinbaya_Sheet.png` and exported. Maaz approved all looks as drafts; on the new sheet only the stone is a little lighter.
- `_ShinTowers/tower.py` no longer draws a sheet of its own; it takes it from `_Pipeline/shinbaya.py`. `Hub` and `finish_`, which `Shin_SlimShops` uses, are unchanged.

**Tested**
- Factory build: RESULT PASS for all five files. Triangles: 1,591 and 1,975 of 2,200; 2,425, 2,232 and 2,100 of 2,500. The owner's limits past the walls are checked in the build.
- The five exported FBX files read back into Blender: parts, sizes, triangles right. The sheet files are byte-identical to those of `Shin_SlimShops`, which still builds with RESULT PASS.

**Problems**
- A real store in Tokyo also has diamond glass: the owner should say if ours is different enough. Box collision leaves invisible corners at the curved and cut corners. Questions in `ASK_BEFORE_IMPORT.md`.
- Not tested in Roblox or on a phone. The private words check was skipped: `.claude/guard-private.txt` is missing on this PC.

**Previews:** `Previews/2026-12-23_shin-glass/`, `_shin-neontower/`, `_shin-screenblock/`, `_shin-glasstower/`, `_shin-diamondglass/`. **Next:** the owner's `NeonShops` and `NeonCorner`, then the test block and the phone test; wave 2 after that.

## 2026-12-23 — Shin_SlimShops and the shared Shinbaya sheet (branch `props`)
**Done**
- New `Shin_SlimShops` after the owner's photo: 7.28 x 10.64 x 20.16 m, window bands, four glowing signs, neon line over the shop, shop with shelves and dim glow, shutter, side and back windows, back fire stair, roof tank, AC boxes, railing.
- Owner's fixes: upper walls in the big stone panels (stone made lighter), tiles only on the ground floor; shelves in the lower 40 % of the shop window with the dim glow above; symbols 1.2 times larger (about 75 % of a sign); tank top in the roof cell.
- **For the towers:** the shared sheet is `_Pipeline/shinbaya.py`, with the cell notes (metres, windows, floors) at the top. It writes `Shinbaya_Sheet.png` (+ `_Normal`, `_Rough`) and the versions `_B` (warm brown) and `_C` (dark blue). The normal strength is fixed at 0.5 (not read from prop.json), so the sheet is byte-identical for every building. "stone", "metal" and "shop" are half as wide as in the `_ShinTowers` draft, with the same pattern size in metres; the new cells are "brick", "tile" and "inside". To change over, import `CELL`, `cell()` and `sheet()` from it.

**Tested**
- Factory: RESULT PASS, 805 of 900 triangles (Body 707, Windows 43, Shops 13, Neon_A 21, Neon_B 21). Size 7.33 x 11.31 x 22.50 m. The owner's limits past the walls are asserted in `build.py`.

**Problems**
- In the B and C versions the whole "wall" cell is tinted, its baked-in window glass too. Not tested in Roblox.

**Previews:** `Previews/2026-12-23_shin-slimshops/`. **Next:** the owner's check; the towers change over to the shared sheet.

## 2026-12-23 — Shinbaya: screen building as approved draft (branch `props`)
**Done**
- `Shin_ScreenBlock` (number 5 of the Shinbaya list) after Maaz's picture: curved front, giant curved screen, louvre band. Maaz approved the look. Not exported: it waits for the shared texture sheet.
- `Shin_NeonTower`: thin connecting slivers no longer lie on the roof (now 1,567 and 1,959 triangles).

**Tested**
- Factory draft build: RESULT PASS for the screen building (2,399 of 2,500 triangles) and both neon towers. The owner's limits past the walls are checked in the build.

**Problems**
- The screen is curved, the list says flat; box collision leaves an invisible corner at the curved front. Both are questions for the owner.
- Not tested in Roblox or on a phone. The private words check was skipped: `.claude/guard-private.txt` is missing on this PC.

**Previews:** `Previews/2026-12-23_shin-screenblock/`. **Next:** `Shin_GlassTower`, then the final builds when `Shinbaya_Sheet.png` is on `props`.

## 2026-12-23 — Shinbaya: Japanese signs built, neon tower as approved draft (branch `props`)
**Done**
- `Shin_Banner`: 13 hanging signs after Maaz's pictures, separate from the buildings so the map script can hang them at random. Board and letters are plain Neon, any two colours.
- `Shin_NeonTower` (number 4 of the Shinbaya list): two versions, look approved by Maaz. Not exported: it waits for the shared texture sheet.

**Tested**
- Factory: RESULT PASS for all 13 signs (211 to 507 triangles) and for both tower drafts (1,563 and 1,951 of 2,200). Sign FBX files re-imported in Blender: names, sizes, UVs and pivots right.
- The tower's build script checks the owner's limits past the walls (sides 0.12 m, back 0.40, front 0.30 and 1.20, roof 4.00).

**Problems**
- At full size the signs stick out further than the 1.20 m of the list, and they have readable words: questions for the owner.
- Not tested in Roblox or on a phone. The private words check was skipped: `.claude/guard-private.txt` is missing on this PC.

**Previews:** `Previews/2026-12-23_shin-banner/` and `Previews/2026-12-23_shin-neontower/`. **Next:** `Shin_ScreenBlock` and `Shin_GlassTower`, then the final towers when the shared sheet is there. Questions in `Props/ASK_BEFORE_IMPORT.md`.

## 2026-12-23 — Lights: tunnel panel, tunnel lamp and neon strip (branch `props`)
**Done**
- `Tunnel_Panel` and `Tunnel_Lamp` for tunnels and underpasses, `Neon_Strip` in five pieces for the city, after Maaz's two pictures and the sizes on them. Maaz approved the look.
- Nine colours, listed in each `NOTES.md`. The glow is a plain part, so a colour is only a setting and one mesh is enough.
- Shared build script in `Props/_RgbLights/`.

**Tested**
- Factory: RESULT PASS for all 7 models, 36 to 256 triangles. Every FBX re-imported in Blender: names, size, UVs, pivot and ground height right.
- Read in the scripts on `map-v2`: `LightingController` can switch the strips at night and change their colour slowly; `BuildRoads` puts no lamps in the four tunnels.

**Problems**
- Not tested in Roblox or on a phone. The previews have extra lights and a soft glow added afterwards.
- The private words check was skipped again: `.claude/guard-private.txt` is missing on this PC.

**Previews:** `Previews/2026-12-23_tunnel-panel/`, `Previews/2026-12-23_tunnel-lamp/` and `Previews/2026-12-23_neon-strip/`. **Next:** the owner's answers in `Props/ASK_BEFORE_IMPORT.md` (four light questions).

## 2026-12-23 — Dock warehouses: drive-through, and a closed one that matches (branch `props`)
**Done**
- `Dock_Warehouse_Drive` after Maaz's picture and the sizes in `DOCKS_DIMENSIONS.md`: openings 32 x 21 studs in both short ends, brick hall with steel roof frames and lamps, windows that glow at night.
- `Dock_Warehouse_B`: the closed version with the same walls, roof and textures. The owner's own `Dock_Warehouse` was pushed while this was being made; it is unchanged, and the owner chooses which closed one to use.
- Shared build script in `Props/_Docks/`. Maaz approved the look of both.

**Tested**
- Factory: RESULT PASS for both, 2,499 and 1,806 of 2,500 triangles. Both FBX re-imported in Blender: names, size, UVs, pivot and ground height right.
- The build itself tests the fixed limits (walls 130 x 78, roof edge, height) and that nothing reaches into the lane.

**Problems**
- Not tested in Roblox: the precise collision of the hollow building needs a drive test at top speed. The night pictures show more light than the real lights will give.
- The private words check was skipped again: `.claude/guard-private.txt` is missing on this PC.

**Previews:** `Previews/2026-12-23_dock-warehouse-drive/` and `Previews/2026-12-23_dock-warehouse-b/`. **Next:** the owner's answers in `Props/ASK_BEFORE_IMPORT.md` (four warehouse questions).
## 2026-12-23 — Quay_Crane: red harbour container crane (branch `props`)
**Done**
- New `Quay_Crane` after the owner's photo: four legs on wheel sets, twin-beam arm with railing, A mast with stays, machine house, cabin with slanted glass, trolley and yellow grab frame, zigzag stair, 6 work lamps and 3 red beacons. Own 512 px sheet.
- Owner's fixes: brighter orange-red steel, beacons 0.7 m on black feet, grab as a frame, size_m from the measured size.

**Tested**
- Factory: RESULT PASS, 1,398 of 4,000 triangles (Body 1,326, Lamps 36, Beacons 36). Size 8.78 x 55.72 x 39.85 m. Lowest beam between the legs z 13.60.

**Problems**
- Not tested in Roblox; precise collision on a 56 m model not checked for cost.

**Previews:** `Previews/2026-12-23_quay-crane/`. **Next:** the owner's check.

## 2026-12-23 — Food carts: six standing carts and a bicycle cart (branch `props`)
**Done**
- `Cart_Sushi`, `Cart_Soba`, `Cart_Oden`, `Cart_Sweets` after Maaz's pictures; `Cart_IceCream` and `Cart_HotDog` designed for the set (no pictures given). They stay in one place.
- `Cart_Bike` after Maaz's picture, for an NPC to ride: V1 food, V2 clothes. Wheels and steering are separate parts; `NOTES.md` has the positions a script needs.
- After Maaz's check: wheels on four carts turned the right way (they cut into the body), glowing paper lanterns on every cart. Maaz approved the look.
- All carts share one 1024 px sheet, made in `Props/_Carts/`; there is a version without words.

**Tested**
- Factory: RESULT PASS for all 8 models. Every FBX re-imported in Blender: names, size, UVs, pivot and ground height right, no lights or other extras inside. 2,999 to 5,401 triangles.
- A blocky 6-stud figure sits on the bicycle and reaches the grips (Blender only).

**Problems**
- The factory has no triangle budget for carts, so the limits were set per model. The private words check was skipped again: `.claude/guard-private.txt` is missing on this PC.
- Not tested in Roblox or on a phone. The night pictures are Blender previews; the brightness may differ.

**Previews:** `Previews/2026-12-23_food-carts/` and `Previews/2026-12-23_cart-*/`. **Next:** the owner's answers in `Props/ASK_BEFORE_IMPORT.md` (five cart questions).

## 2026-12-23 — Tractor: notes added (branch `props`)
**Done**
- New `Tractor/NOTES.md`: size, front, pivot, triangles per part, what cars hit, where it belongs, night. The model and its files are unchanged.

**Tested**
- Size and triangles measured on the exported FBX in Blender: 5.0 x 10.0 x 7.0 studs, 4,304 triangles, the same as before.

**Problems**
- Still not tested in Roblox.

**Previews:** `Previews/2026-12-23_tractor/` (unchanged). **Next:** the owner's answer in `Props/ASK_BEFORE_IMPORT.md` (tractor question).

## 2026-12-23 — Kaiko_Bridge: notes completed (branch `props`)
**Done**
- `Kaiko_Bridge/NOTES.md` now has the size in metres and studs, triangles per part, what cars hit, and every difference from `KAIKO_BRIDGE_DIMENSIONS.md`. The model and its files are unchanged.

**Tested**
- Size, triangles, tower legs, crossbeams, cables and hangers measured on the exported FBX in Blender: 9,632 triangles, the same as before.

**Problems**
- Biggest differences from the document: towers 234 instead of 175, 58 hangers instead of 114, middle crossbeam about 20 studs lower. Still not tested in Roblox.

**Previews:** `Previews/2026-12-23_kaiko-bridge/` (unchanged). **Next:** the import; the owner has answered the four bridge questions (map slabs for driving, 38 real lights to start).

## 2026-12-23 — Bamboo: tall bamboo that closes over Bamboo Lane (branch `props`)
**Done**
- `Bamboo`: **exported, look approved by Maaz.** After Maaz's sheet and photo: two single stalks, a 45-stud clump, two 80-stud clumps that arch over the road, and an 80-stud straight clump. Dry yellow colour maps for old stalks. A light far version (LOD) of each.
- The sheet's 45 studs cannot close over the 64-stud lane, so the road clumps are 80 high.

**Tested**
- Every factory check that could run passes: at most 2,354 of 3,000 triangles, LOD 504 of 700. All 12 FBX files re-imported in Blender with the right size, parts and UVs. Lowest leaves over the road: 29 studs up. The tunnel was checked in Blender on a straight road of the lane's real width, not on the map's own curves.

**Problems**
- Many copies are heavy: test one stretch on a phone first. Not tested in Roblox. The private-words check was skipped (`.claude/guard-private.txt` is missing on Maaz's PC).

**Previews:** `Previews/2026-12-23_bamboo/`. **Next:** the owner's answers in `Props/ASK_BEFORE_IMPORT.md` (bamboo questions), then the import together with the other models.

## 2026-12-23 — Phone_Booth: phone booth in red, black and brown (branch `props`)
**Done**
- `Phone_Booth`: **exported, look approved by Maaz.** After Maaz's five pictures: clear glass on three sides, pay phone inside, lit signs and ceiling lamp. One mesh, three colour maps. A cherry blossom replaces the royal crown of the pictures.

**Tested**
- Every factory check that could run passes: 607 of 800 triangles. The FBX re-imported in Blender with the right size, parts and UVs.

**Problems**
- The signs say "TELEPHONE"; the owner still has to say yes to the word. Not tested in Roblox or on a phone, the see-through glass included. The private-words check was skipped (`.claude/guard-private.txt` is missing on Maaz's PC).

**Previews:** `Previews/2026-12-23_phone-booth/`. **Next:** the owner's answers in `Props/ASK_BEFORE_IMPORT.md` (phone booths question), then the import together with the other models.

## 2026-12-23 — Kaiko_Bridge: suspension bridge for the docks (branch `props`)
**Done**
- `Kaiko_Bridge`: **exported, look approved by Maaz.** After Maaz's five pictures, to replace the simple Kaiko bridge. Length, road width, road heights and tower positions exactly as on the map (`KAIKO_BRIDGE_DIMENSIONS.md`). Two halves, because of the 2,048-stud limit.
- Night: road lamps, bulbs on the cables, light bars on the towers, red beacons. `Kaiko_Bridge/NOTES.md` has the position, what to take away, and 74 real lights to add in Roblox.

**Tested**
- Every factory check that could run passes: 9,632 of 15,000 triangles. The FBX re-imported in Blender with the right size, parts and UVs. 3,000 points on the road: right height, no holes; nothing sticks into the 80 clear studs.

**Problems**
- `NEXT.md` on `map-v2` says the owner is modelling this bridge: ask first which model is used. The towers are taller than the document suggests (234 studs, not 175).
- Not tested in Roblox or on a phone. The private-words check was skipped (`.claude/guard-private.txt` is missing on Maaz's PC).

**Previews:** `Previews/2026-12-23_kaiko-bridge/` (the night pictures show all 74 real lights). **Next:** the owner's answers in `Props/ASK_BEFORE_IMPORT.md` (suspension bridge questions), then the import together with the other models.

## 2026-12-23 — Cargo_Container: dock container in four colours (branch `props`)
**Done**
- `Cargo_Container`: **exported, look approved by Maaz.** One 20-foot container, 8.7 x 21.7 x 9.2 studs, the size of those on `Cargo_Ship`; colour maps red, blue, yellow and green. Stackable, box collision, no names or logos. How to place: `Cargo_Container/NOTES.md`.

**Tested**
- Every factory check that could run passes: 404 of 800 triangles. The FBX re-imported in Blender with the right size, part and UVs. Stacks beside the ship checked in a Blender picture.

**Problems**
- Not tested in Roblox or on a phone. The private-words check was skipped (`.claude/guard-private.txt` is missing on Maaz's PC).

**Previews:** `Previews/2026-12-23_cargo-container/`. **Next:** the owner's answer in `Props/ASK_BEFORE_IMPORT.md` (containers question), then the import together with the other models.

## 2026-12-23 — Cargo_Ship: container ship for the docks (branch `props`)
**Done**
- `Cargo_Ship`: **exported, look approved by Maaz.** After Maaz's pictures. 420 studs long, so it lies between two piers (506 studs clear). Real-size containers, two-arm crane, bridge tower, lifeboats. No names or logos.
- Night, brighter at Maaz's wish: lit bridge and cabin windows, railing lamps, 10 floodlights, crane lamps, red warning lights. `Cargo_Ship/NOTES.md` has the dock positions and 22 real lights to add in Roblox.

**Tested**
- Every factory check that could run passes: 5,531 of 8,000 triangles. The FBX re-imported in Blender with the right size, parts and UVs. Pier gap, quay edge and water depth taken from `roads.json` and the height map on `map-v2`.

**Problems**
- Not tested in Roblox or on a phone; 22 real lights may be too many for phones. The private-words check was skipped (`.claude/guard-private.txt` is missing on Maaz's PC).

**Previews:** `Previews/2026-12-23_cargo-ship/` (day, night; the night pictures show all 22 lights). **Next:** the owner's answers in `Props/ASK_BEFORE_IMPORT.md` (cargo ship question), then the import together with the other models.

## 2026-12-23 — Tractor: small red farm tractor (branch `props`)
**Done**
- `Tractor`: **exported, look approved by Maaz.** After Maaz's picture. 5 x 10 x 7 studs, the scale of our cars. Parked scenery in three parts: Body, Wheels (the only solid part), Headlights. No brand badge.

**Tested**
- Every factory check that could run passes: 4,304 of 4,500 triangles, 2,641 of them in the tyres. The limit is this prop's own, above the usual 800 for small props. The FBX re-imported in Blender with the right size, parts and UVs. Size checked beside the Kuro and a 1.8 m person.

**Problems**
- Not tested in Roblox or on a phone; fine for a few, too heavy for dozens. The private-words check was skipped (`.claude/guard-private.txt` is missing on Maaz's PC).

**Previews:** `Previews/2026-12-23_tractor/`. **Next:** the owner's answer in `Props/ASK_BEFORE_IMPORT.md` (tractor question), then the import together with the other models.

## 2026-12-23 — Bushes: round, azalea, hedge, wild (branch `props`)
**Done**
- `Bush_Round`, `Bush_Azalea` (2 shapes), `Bush_Hedge` (16 and 8 studs), `Bush_Wild` (2 shapes): **exported, look approved by Maaz.** After Maaz's pictures. One mesh and one material each, all on one shared leaf sheet.
- Colour maps that fit every bush: green, dark pink, light pink, maple red; the azalea also has light pink flowers on green leaves.

**Tested**
- Every factory check passes: 330 to 1,038 triangles. All 7 FBX files re-imported in Blender with the right size, part and UVs. The sheet files are byte-identical in the four folders. Seen from above over a bright floor: no see-through. Hedge pieces in a row and round a corner: no gaps.

**Problems**
- Not tested in Roblox or on a phone. The private-words check was skipped (`.claude/guard-private.txt` is missing on Maaz's PC).

**Previews:** `Previews/2026-12-23_bush-round/` (street, all colours), `..._bush-azalea/`, `..._bush-hedge/`, `..._bush-wild/`. **Next:** the owner's answers in `Props/ASK_BEFORE_IMPORT.md` (three bush questions), then the import together with the other models.

## 2026-12-22 — Kiri_Storehouse: white plaster storehouse (kura) (branch `props`)
**Done**
- `Kiri_Storehouse`: **exported, look approved by the owner.** Two storeys, gable roof with the ridge front to back, stone foot, diagonal tile base on all four walls, white plaster, tiled band between the floors, dark double door under a tiled roof with 3D tile rolls and brackets, stone steps and blocks, two door lamps, two barred windows in heavy white surrounds with small tiled roofs, two-step ridge with a round end tile. 18.7 x 28.6 x 22.1 studs.

**Tested**
- Every factory check passes: 512 of 800 triangles (Body 488, Windows 24), no loose pieces. Day and night views at eye level from 13 m checked by the owner before the build: window slits and both lamps glow at night.

**Problems**
- Not tested in Roblox. By day the window slits look whitish in the Blender render.

**Previews:** `Previews/2026-12-22_kiri-storehouse/`. **Next:** the import together with the other models.

## 2026-12-23 — Parking lot set: wall, payment machine, sign, lamp, wheel stops (branch `props`)
**Done**
- `Kiri_ParkingWall` (16 and 8 studs), `Kiri_ParkingMachine`, `Kiri_ParkingSign`, `Kiri_ParkingLamp`, `Kiri_WheelStop`: **exported, look approved by Maaz.** They are the details on top of the painted lots (step 2 of `PARKING_LOTS.md`), after Maaz's photos, on one shared texture sheet.
- `Props/Kiri_ParkingWall/placement.json`: every piece for lots A, B, C and D in map coordinates: 138 wall sections, 8 machines, 8 signs, 75 lamps, 190 wheel stop pairs.
- **Map Claude, to do if the owner wants them:** place them after the basic lots are in. How: `Props/Kiri_ParkingWall/NOTES.md`.

**Tested**
- Every factory check that could run passes (21 to 258 of 800 triangles each), no loose pieces. All 6 FBX files imported back into Blender with the right parts, size and ground.
- Positions checked on data v5.2: every space has its wheel stops; walls stay 14 studs or more from the middle of every shortcut and entrance and 2.7 or more from every house.

**Problems**
- Not tested in Roblox or on a phone. The private-words check did not run (`.claude/guard-private.txt` is missing on this PC).
- Open questions for the owner in `Props/ASK_BEFORE_IMPORT.md`: his own parking lot model, wall, wheel stops, number of real lights, the letter P.

**Previews:** `Previews/2026-12-23_kiri-parkingwall/` (whole lots by day and night, with simple stand-in houses) and the folders of the other four. **Next:** the import together with the other models.

## 2026-12-22 — Kiri_Apartment: small old three-floor apartment block (branch `props`)
**Done**
- `Kiri_Apartment`: **exported, look approved by the owner** (taken over from Maaz's list). Beige plaster, four flats a floor, open walkways on floors 2 and 3, dark brown staircase on the right, almost flat roof over the walkways and the stairs, block wall with a low gate. 46.6 x 33.1 x 33.0 studs.
- Owner's fixes: roof over the staircase strip, posts reach the roof, stronger railings (0.045 bars, 0.08 top and 0.06 bottom rails, gate too), floor-3 bars back, joint lines on the right block wall, letterboxes back.
- **Triangle limit raised to 1,850 by the owner** (noted in NOTES.md).

**Tested**
- Every factory check passes: 1,717 of 1,850 triangles (Body 1,606, Windows 111), no loose pieces. Extra front-right view at eye level, 18 m: no post ends in the air, the roof covers the stairs, the railings read clearly.

**Problems**
- Not tested in Roblox. Blender crashed rendering the previews while 8 old watch windows were open (GPU memory); closing them fixed it.

**Previews:** `Previews/2026-12-22_kiri-apartment/` (hero, check sheet, front right). **Next:** the import together with the other models.

## 2026-12-23 — Kiri_TempleWall, Kiri_TempleFloor: walls and stone floor for the temple courts (branch `props`)
**Done**
- `Kiri_TempleWall`: **exported, look approved by Maaz.** Long section, short section and pillar; blue tiled roof, orange wood, cream plaster, stone base. The sections step down the slope; part of the stone goes into the ground.
- `Kiri_TempleFloor`: **exported, look approved by Maaz.** Flagstones with moss joints in two sizes that repeat without a seam.
- `Props/Kiri_TempleWall/placement.json`: every wall piece (145 sections, 31 pillars) and floor slab (657) for the three courts Maaz marked, in map coordinates, with one entrance per court.
- **Map Claude, to do if the owner wants them:** level ground for each temple at the height of its front edge (sizes in the file), then place the pieces. How: `Props/Kiri_TempleWall/NOTES.md`.

**Tested**
- Every factory check that could run passes: 612, 444 and 454 of 800 triangles, floor 18 of 50, no loose pieces. All FBX files imported back into Blender with the right parts, size and ground.
- Positions checked on the `map-v2` data: 15 studs or more from every house, 33 or more from every road; no gap under a wall on the slope.

**Problems**
- Not tested in Roblox or on a phone. Not on the handover's list, so the owner has to agree (questions in `Props/ASK_BEFORE_IMPORT.md`). The line was traced from a picture, good to about 8 studs. The fourth, smallest court has no wall. The private-words check was skipped (`.claude/guard-private.txt` is missing on this PC).

**Previews:** `Previews/2026-12-23_kiri-templewall/`, `Previews/2026-12-23_kiri-templefloor/`. **Next:** the owner's answers, then the import together with the other models.

## 2026-12-23 — Temple answers; final builds of Kiri_TempleHall and Kiri_Pagoda (branch `props`)
**Done**
- `Kiri_TempleHall` and `Kiri_Pagoda`: **approved and exported.**
- Answers written into `Props/ASK_BEFORE_IMPORT.md` and the models' notes: `Kiri_GrandTemple` on the biggest court with its front to the south, `Kiri_TempleHall` on the other three courts, `Kiri_Pagoda` in black with green tiles.
- **Map Claude, to do:** a level terrace of about 115 x 90 studs for the red temple at (2601.5, -1901), and a level spot of about 60 x 60 studs for the pagoda near the shrine.
- **Before the lanterns go on every temple:** put them on one temple and test it on a phone.

**Tested**
- Every factory check that could run passes: 5,729 and 5,999 of 6,000 triangles, no loose pieces. Both FBX files imported back into Blender with the right parts, size and ground.

**Problems**
- Not tested in Roblox or on a phone. The smallest temple court, (3346.6, -2374.3), only just fits the hall: 33.6 studs free, 32.7 needed. The private-words check was skipped (`.claude/guard-private.txt` is missing on this PC).

**Previews:** `Previews/2026-12-23_kiri-templehall/`, `Previews/2026-12-23_kiri-pagoda/`. **Next:** the remaining open questions, then the import together with the other models.

## 2026-12-23 — Kiri_Torii: new torii gate with a blue roof and stone steps (branch `props`)
**Done**
- `Kiri_Torii`: **exported, look approved by Maaz. Replaces the first gate of 22 December under the same name.** Blue shingle roof with a raised middle, gold trim, four pillars, painted tree on the name board, stone steps; 34.3 x 16.1 x 33.7 studs.
- `Kiri_Lamp_Torii`: **exported, look approved by Maaz.** The lantern for the gate's two plinths, a separate prop so it switches on at night.
- **Map Claude:** same spot on roundabout RB5 and same direction as before. The two lanterns and the night lights are in a table in `Props/Kiri_Torii/NOTES.md`; it replaces the first gate's table.

**Tested**
- Every factory check that could run passes: 2,472 of 2,500 and 537 of 800 triangles, no loose pieces. Both FBX files imported back into Blender with the right parts, size and ground.

**Problems**
- Not tested in Roblox: walking up the steps, scale, facing, night lights. The private-words check was skipped (`.claude/guard-private.txt` is missing on this PC).

**Previews:** `Previews/2026-12-23_kiri-torii/`, `Previews/2026-12-23_kiri-lamp-torii/`. **Next:** the owner's answers, then the import together with the other models.

## 2026-12-23 — Kiri_Lantern_Temple: lanterns and night glow for the three temples (branch `props`)
**Done**
- `Kiri_Lantern_Temple`: **exported, look approved by Maaz.** V1 huge red lantern, V2 gold lantern, after Maaz's night photo.
- `placement.json` beside it: where the lanterns and light strips go on `Kiri_GrandTemple`, `Kiri_TempleHall` and `Kiri_Pagoda`. The temple models themselves are unchanged.

**Tested**
- Every factory check that could run passes: 749 and 581 of 800 triangles, no loose pieces. The FBX imported back into Blender with the right parts, size and ground.

**Problems**
- The lighting is only tested in Blender, not in Roblox or on a phone. The private-words check was skipped (`.claude/guard-private.txt` is missing on this PC).

**Previews:** `Previews/2026-12-23_temples-night/`. **Next:** the owner's answers, then the import together with the other models.

## 2026-12-23 — Kiri_GrandTemple: big three-storey red temple (branch `props`)
**Done**
- `Kiri_GrandTemple`: **exported, look approved by Maaz.** Red wood, black tiled roofs, three storeys, gables, veranda and balconies, red front steps and white side stairs, after Maaz's photos. 108.9 x 82.2 x 74.6 studs.
- **Map Claude:** Maaz picked the biggest temple court, middle at (2601.5, -1901). It fits the free circle there, but the court slopes: it needs a level terrace of about 115 x 90 studs.
- **Owner:** do you want it there in place of the white hall? It is not on the handover's list.

**Tested**
- Every factory check that could run passes: 14,969 of 15,000 triangles, no loose pieces. The FBX imported back into Blender with the right parts, size and ground.

**Problems**
- Not tested in Roblox. `.claude/guard-private.txt` is missing on this PC, so the private-words check was skipped.

**Previews:** `Previews/2026-12-23_kiri-grandtemple/`. **Next:** the owner's answers, then the import together with the other models.

## 2026-12-22 — Kiri_ModernHouse: modern two-storey house (branch `props`)
**Done**
- `Kiri_ModernHouse`: charcoal siding below and off-white plaster above, 26 deg hip roof with flat rows, lower roof across the front with a wood underside, framed windows with paper curtains, wood slat panel, wooden door with glowing slits, framed lantern; low block wall with posts, mailbox, fence, steps, planters with a slim tree and shrubs. Parts `Body` (box collider), `Windows` (neon, one connected mesh), `Siding` (shutter strip, tint for recolouring per house).
- Replaces the handover's three-floor design with a garage, at the owner's request. Owner's 7 fixes applied (siding bands, tint, pitch, window frames, tree, lantern, steps). Shared Kirigaoka sheet and `_Pipeline/` unchanged.

**Tested**
- Every factory check passes: 809 of 900 triangles, 24.7 x 30.2 x 26.0 studs, no loose pieces. Hero view approved.

**Problems**
- Not tested in Roblox (scale, facing, glow, siding tint). From eye level the roof shows only as a thin strip (accepted).

**Previews:** `Previews/2026-12-22_kiri-modernhouse/`. **Next:** more Kirigaoka buildings; all imported into Studio together later.

## 2026-12-22 — Kiri_OldHouse: old house behind a garden wall (branch `props`)
**Done**
- `Kiri_OldHouse`: 8.40 m lot with a cream plaster garden wall (tiled top mitred at the corners, concrete foot all round), roofed gate with lattice doors folded open, planked two-storey house in the back right corner with a hip-and-gable roof (ridge front to back), short roof between the floors, paper-screen windows, railing with balusters, lit lattice door, lantern; tree, mossy ground, stepping stones, a pot. Parts `Body` (precise collider, so players can walk into the garden) and `Windows` (neon, one connected mesh).
- Owner's 6 fixes applied (screen windows, wall corners, gate gable, tree leaves, stone colour, balusters). Cut for the budget: back door, one pot, rolls on the short roof. Shared Kirigaoka sheet and `_Pipeline/` unchanged.

**Tested**
- Every factory check passes: 1,347 of 1,400 triangles, 30.6 x 32.1 x 22.0 studs, no loose pieces. Hero view: corners closed, gate opening 1.40 x 2.00 m.

**Problems**
- Not tested in Roblox: whether the precise collider leaves the gate walkable (fallback in NOTES.md), scale, facing, glow.

**Previews:** `Previews/2026-12-22_kiri-oldhouse/`. **Next:** more Kirigaoka buildings; all imported into Studio together later.

## 2026-12-22 — Petrol_Station: four-lane petrol station with neon (branch `props`)
**Done**
- `Petrol_Station`: **exported, look approved by Maaz.** Japanese self-service station after Maaz's photos: two islands, four double-sided pumps, four lanes, canopy, walk-in shop, price sign, cyan neon lines and pink neon Japanese words. 71.4 x 92.9 x 24.3 studs.
- **Map Claude:** there is no spot for it on the map. It needs a level plot of about 75 x 95 studs beside a road.
- **Owner:** do you want it, and is the Japanese writing OK? It is on no list yet.

**Tested**
- Every factory check that could run passes: 11,641 of 15,000 triangles, no loose pieces. The FBX imported back into Blender with the right parts, size and ground.

**Problems**
- Not tested in Roblox. `.claude/guard-private.txt` is missing on this PC, so the private-words check was skipped.

**Previews:** `Previews/2026-12-22_petrol-station/`. **Next:** a spot on the map, then the import together with the other models.

## 2026-12-22 — Kiri_CornerStore: two-storey corner store (branch `props`)
**Done**
- `Kiri_CornerStore`: cream plaster on a concrete foot, flat roof with a raised edge and metal cap, deep green band (part `Awning`, tint for recolouring), open shopfront with a double door, clear aisle and four rows of goods on shelves, light grey ceiling with two glowing strips, red and white vending machines in a niche, upstairs windows with paper curtains, roof box sign with a green stripe, AC units, bin, drainpipe; side and back windows, back door. Parts `Body` (box collider), `Windows` (neon, one connected mesh), `Awning`.
- Owner's 7 fixes applied (shelves, door, plaster bands, band colour, side-window bars, curtains, sign). Uses the shared Kirigaoka sheet unchanged. `_Pipeline/` unchanged.

**Tested**
- Every factory check passes: 1,294 of 2,000 triangles, 28.6 x 30.4 x 22.1 studs, no loose pieces. Hero view approved by the owner.

**Problems**
- Not tested in Roblox (scale, facing, glow, `SurfaceAppearance`). Faint vertical streaks on the plaster are kept as weathering.

**Previews:** `Previews/2026-12-22_kiri-cornerstore/`. **Next:** more Kirigaoka buildings; all imported into Studio together later.

## 2026-12-22 — Kiri_Torii: torii gate for roundabout RB5, with night lighting (branch `props`)
**Done**
- `Kiri_Torii`: **exported, look approved by Maaz.** Red torii with a curved tiled roof after his photos, 34.0 x 8.2 x 24.5 studs: same width, height and leg positions as the plain torii `BuildJunctions.luau` builds on RB5.
- **Night lighting, chosen by Maaz:** two hanging `Kiri_Lantern_Chochin`, two `Kiri_Lamp_Shrine` and four hidden spotlights. Exact positions and settings in `Props/Kiri_Torii/NOTES.md`.
- **Map Claude:** it is meant to replace the four plain `Torii` parts, same spot and direction. **Owner:** OK to swap it? Both questions are in `Props/ASK_BEFORE_IMPORT.md`.

**Tested**
- Every factory check that could run passes: 2,056 of 2,500 triangles, no loose pieces. The FBX imported back into Blender with the right part, size and ground.

**Problems**
- Not tested in Roblox: walking through, facing, and the light brightness (the night pictures are Blender renders). `.claude/guard-private.txt` is missing on this PC, so the private-words check was skipped.

**Previews:** `Previews/2026-12-22_kiri-torii/`. **Next:** the import together with the other models.

## 2026-12-22 — Questions to ask before the Roblox import (branch `props`)
**Done**
- `Props/ASK_BEFORE_IMPORT.md`: every open question about Maaz's models in one list. **Whoever imports or places them: ask these first**, then write the answers in the file. Linked from `CATALOG.md` and the notes of the models concerned.

**Tested**
- Text only, no model changed.

**Next:** the owner's yes for the temple and the pagoda, then their final builds.

## 2026-12-22 — Kiri_Pagoda: tall pagoda in two colours, draft (branch `props`)
**Done**
- `Kiri_Pagoda`: **draft, waiting for approval, not exported.** Four-storey pagoda after Maaz's photos: 55.4 x 55.4 x 87.9 studs, stone platform with stairs on all four sides, glowing lattice doors and windows. Two colour maps for the same mesh, Maaz keeps both: black wood with green tiles (main), red wood with black tiles.
- **Map Claude:** Maaz wants it at the shrine. The `SHRINE` marker is on a road junction and there is no plot, so please choose a level spot of at least 60 x 60 studs nearby.
- **Owner:** is a pagoda at the shrine OK? It is not on the handover's list.

**Tested**
- Every factory check that could run passes: 5,999 of 6,000 triangles, no loose pieces.

**Problems**
- Not tested in Roblox. `.claude/guard-private.txt` is missing on this PC, so the private-words check was skipped.

**Previews:** `Previews/2026-12-22_kiri-pagoda-draft/`. **Next:** the final build after the owner's yes.

## 2026-12-22 — Bins, silver electric poles and black wires; temple hall draft (branch `props`)
**Done**
- `Kiri_Dustbin` (3 variants), `Kiri_Dustbin_Mesh`, `Kiri_PowerPole` (2 variants) and `Kiri_PowerWires`, after Maaz's photos and approved by him: silver steel poles, black wires, clean green big bin. They share one new sheet, `Kiri_Street_Sheet` (`Props/_KiriStreet/street.py`). `_Pipeline/` and the Kirigaoka sheet unchanged.
- `Kiri_TempleHall`: **draft, waiting for the owner's yes, not exported.** White plaster and brown wood, veranda, wooden front steps 21 studs wide, 14.00 x 11.76 x 11.00 m. Maaz chose it over a red-brown version, which is dropped.
- **Owner:** is the temple's look OK? See `temple_draft_sheet.jpg` and `2_temple.jpg`.
- **Map Claude:** your list has "street poles"; these are ready to use. How to place and turn them is in the `NOTES.md` of the pole and the wires.

**Tested**
- Every factory check that could run passes. Bins, poles and wires: 490-798 of 800 triangles; the 7 FBX files imported back into Blender with the right parts, size and ground. Temple draft: 5,729 of 6,000 triangles, no loose pieces.

**Problems**
- Not tested in Roblox (scale, facing, glow, `SurfaceAppearance`, stretching the wires). `.claude/guard-private.txt` is missing on this PC, so the private-words check was skipped.

**Previews:** `Previews/2026-12-22_kirigaoka-street/` (street by day and night, temple, poles, bins, temple check sheet; the two street pictures still show the dropped red-brown temple and the old narrow steps) and one folder per finished prop. **Next:** the temple's final build after the owner's yes; more Kirigaoka models; all imported into Studio together later.

## 2026-12-22 — Five trees: sakura B, maple, black pine, cedar, zelkova (branch `props`)
**Done**
- `Maple_Tree`, `Pine_Tree`, `Zelkova_Tree` (3 variants each), `Cedar_Tree` (2) and `Sakura_Tree_B` (3), after Maaz's photos and approved by him. Crowns are separate foliage masses on real branches; every card is a whole painted twig. Maple has orange and green colour maps (`ColorMapVersions`).
- Parts `Trunk` (hull collider, straight lower part only), `Branches`, and the leaves (`Blossom`, `Leaves` or `Needles`). Shared code in `Props/_Trees/kit.py`; `_Pipeline/` and `Sakura_Tree` unchanged.
- **Owner: `Sakura_Tree_B` is an alternative to your `Sakura_Tree`** (about a third of the triangles, no fallen petals). Maaz wants to compare them; say which one goes in the game.

**Tested**
- Every factory check passes for all 14 trees and their 14 LODs: 4,438-5,996 of 6,000 triangles, LOD 1,148-1,486 of 1,500. All 28 FBX files imported back into Blender: 3 parts, 1 UV map, right size, ground at 0.

**Problems**
- Not tested in Roblox (scale, `SurfaceAppearance`, how the leaf cards look and perform with many trees). Very close up, some sakura cards look like thin strips. Lowest leaves 2.1 m (maple).
- `.claude/guard-private.txt` is missing on this PC, so the private-words check was skipped.

**Previews:** `Previews/2026-12-22_trees/` (all together, old and new sakura, test roads, colours, LOD) and one folder per tree. **Next:** more models; all imported into Studio together later.

## 2026-12-22 — Kiri_RowHouse: lit door and window bars (branch `props`)
**Done**
- Door and right-window bars made nearly flat (2 cm deep, glow 1 cm behind, about 50 % wood and 50 % light). Recesses and the solid lower door panels unchanged.

**Tested**
- Every factory check passes: 1,160 of 1,200 triangles. Hero view: warm light shows between the bars of the door and the window.

**Previews:** `Previews/2026-12-22_kiri-rowhouse/` (updated). **Next:** more Kirigaoka buildings.

## 2026-12-22 — Kiri_RowHouse: two-storey machiya (branch `props`)
**Done**
- `Kiri_RowHouse`: dark plank row house, roof ridge along the street with front tile rolls, pent roof between floors, lit upstairs window with lowered blinds, railing and lattice panels beside it, lattice sliding door (wood panels below, lit bars above) and window, navy 5-panel curtain, two lanterns, plants, bench, drainpipe; simple back door and window. Parts `Body` (box collider) and `Windows` (neon, one connected mesh).
- Owner's 7 fixes applied: panelled door base, wider bars (about 60 % wood), no glow below the panels, curtain without gaps, blinds lowered, lattice panels, dark brown drainpipe, framed wall lantern.
- Uses the shared Kirigaoka sheet unchanged (B and C tones). `_Pipeline/` unchanged.

**Tested**
- Every factory check passes: 1,160 of 1,200 triangles, 20.7 x 36.9 x 23.9 studs, no loose pieces.

**Problems**
- Not tested in Roblox (scale, facing, glow, `SurfaceAppearance`). The sheet has no bamboo strip, so the blinds are flat beige.

**Previews:** `Previews/2026-12-22_kiri-rowhouse/`. **Next:** more Kirigaoka buildings; all imported into Studio together later.

## 2026-12-22 — Kiri_VendingMachine: snack machine in three colours (branch `props`)
**Done**
- `Kiri_VendingMachine`: one mesh, three colour maps (yellow, light blue, pink; `ColorMapVersions`). Three shelves with 18 made-up snacks, coin section, tray, stickers; plain sides and back. Parts `Body`, `Light` (neon sign face and window strip, PointLight, on day and night), `Mark` (the sign's writing).
- The sign says "vending machine" in Japanese, asked for by Maaz: a general word, no brand. **Owner: say if signs should stay without readable words** (the Kirigaoka buildings list asks for that).

**Tested**
- Every factory check that could run passes: 496 of 800 triangles, 4.5 x 2.6 x 7.8 studs. The FBX re-imported into Blender with the right parts, size and triangle count.

**Problems**
- Not tested in Roblox (scale, facing, glow, `SurfaceAppearance`). `.claude/guard-private.txt` is missing on this PC, so the private-word check was skipped.

**Previews:** `Previews/2026-12-22_kiri-vendingmachine/`. **Next:** more models; all imported into Studio together later.

## 2026-12-22 — Six Japanese lamps and lanterns for Kirigaoka (branch `props`)
**Done**
- `Kiri_Lamp_DoubleArm`, `Kiri_Lamp_FourArm`, `Kiri_Lamp_Shrine` (red, plus a brown sheet), `Kiri_Lamp_Festival`, `Kiri_Lantern_Square`, `Kiri_Lantern_Chochin` (V1 tall, V2 large round; paper recoloured cream, white or red). Parts `Body` and `Light` (neon); the chochin also has `Mark`, a see-through skin with rib lines and simple pictures. No lettering.
- `Props/_KiriLamps/kit.py`: helpers shared by these six, and one 512 px `Kiri_Lamp_Sheet.png` (+ normal, roughness), byte-identical for all of them. `_Pipeline/` and the Kirigaoka sheet are unchanged.

**Tested**
- Every factory check passes: 253-753 triangles, each within its limit. All 7 FBX files re-imported into Blender with the right parts, sizes and triangle counts.

**Problems**
- Not tested in Roblox (scale, facing, glow, `SurfaceAppearance`). `.claude/guard-private.txt` is missing on this PC, so the private-word check was skipped.
- The festival lanterns are plain and a little blocky up close. The night glow in Roblox needs the `NeonColor` attribute on `Light` (see each `NOTES.md`).

**Previews:** `Previews/2026-12-22_kiri-lamp-*/` and `_kiri-lantern-*/`. **Next:** more models first; all imported into Studio together later.

## 2026-12-22 — Kiri_Shop built; shared Kirigaoka sheet (branch `props`)
**Done**
- `Kiri_Shop`: walls 5.60 x 8.40 m, hip-and-gable roof with its ridge along the street and round tile rolls in front, framed lattice windows, timber band and sign, lit displays with shelves of goods, 1.2 m deep entrance with a door curtain, counters, banner, standing sign, two glowing lanterns, pots, navy awning. Parts Body (box collider), Windows (neon, one connected mesh), Awning.
- Pipeline: `lib.kirigaoka_sheet()` writes the shared 1024 px Kirigaoka sheet (strips that repeat sideways + cells; signs carry pictures, no lettering) with normal and roughness maps, plus `_B` / `_C` tones, byte-identical for every building; `lib.sheet_uv` for its uvs. Material options `"versions"` (export copies them, studio.json `ColorMapVersions`) and `"tint"` (studio.json `SurfaceAppearance.Color`, shown in the previews). README updated.

**Tested**
- Every check passes: 1,627 of 2,000 triangles (Body 1,566, Windows 43, Awning 18), 20.7 x 36.8 x 25.0 studs. Sheet files identical across two builds. studio.json lists the B and C sheets and the awning's SurfaceAppearance.Color.

**Problems**
- Lit displays are flat warm panels behind the goods, not a lit room; the side roof overhang is small (0.10 m limit); from eye level the deep entrance mostly reads dark.
- Not tested in Roblox (scale, facing, SurfaceAppearance.Color, ColorMapVersions).

**Previews:** `Previews/2026-12-22_kiri-shop/`. **Next:** import test; the other Kirigaoka buildings on the same sheet.

## 2026-12-21 — Sakura_Tree v3: ragged crown, open underside, distinct variants; eye-level hero (branch `props`)
**Done**
- Cards 0.4-0.75 m, 25-37 a clump (about 2x), slight tilt; outer cards at most 0.25 m outside the envelope, dark inner cards >= 0.3 m inside (cards that cannot fit are left out). Blossom tile rounded (superellipse, about 85 % of the square) so square card corners no longer show.
- Ragged outline: 6-10 lobes of 15-25 % of the radius plus 2-3x as many sub-lobes; outer clumps in the gaps between lobes use the darker tiles.
- Crown underside concave and open (rises 0.8-1.2 m from the rim towards the trunk, no clumps on it); rim at 3.4 m so the main limbs show from the street.
- Variants: V2 tall and narrow with upswept limbs (35-42 deg), V3 flat-topped umbrella with near-level limbs (58-70 deg), V4 trunk leaning 13 deg with its crown 1.2 m to the side.
- Pipeline: hero camera at eye level (1.7 m high, 13.5 m away, tilted up just enough to frame the tallest variant).

**Tested**
- Every check passes: 14,794-15,660 triangles (Blossom 10,542-11,316, Branches <= 3,820), LODs 2,470-2,778. Lowest blossom 3.53-3.59 m (LOD 3.60-3.77).

**Problems** (hero vs the reference's three-quarter view)
- The crown still reads as one dense mass: the reference shows separate flower sprays with dark sky and branches between them inside the silhouette.
- The outline is lumpier than before but still rounder and smoother than the reference's feathery edge of single flower clusters.
- Only the lower metre or so of the limbs shows under the rim; the reference shows limbs forking up into the crown.
- Lowest blossom is now about 3.5 m (raised from 3.0 m so the limbs show); the crown is a little shallower.
- Not tested in Roblox.

**Previews:** `Previews/2026-12-21_sakura-tree/` (replaced). **Next:** owner's look; Roblox import test.

## 2026-12-21 — Sakura_Tree v2: full crown, detailed branches; PBR maps for every prop (branch `props`)
**Done**
- Sakura rebuilt to the owner's corrections: lumpy closed crown (outer shell + darker inner layer, 168-182 clumps of single-sided cards), 4-6 wide limbs forking three times into ~130 kinked twigs, budget 18,000 / LOD 3,000.
- Pipeline: `lib.texture` may return height; lib writes `_Normal` (OpenGL), `_Rough` and, when a material sets "metal", `_Metal` maps (the palette too). Export triangulated with tangents, every map in `Export/`; studio.json has a SurfaceAppearance per part (none on Neon parts, they glow in their Color) and DoubleSided on alpha parts (no more duplicated back faces). New check: maps exist, same size as the colour map, normal map RGB with mean blue > 0.7.
- Streetlight_Single re-exported this way (flat normal, roughness, metal map for the pole).

**Tested**
- Every check passes: Sakura 8,148-8,994 triangles (Blossom <= 4,690, Branches <= 3,740), LODs 2,170-2,862; lowest blossom 2.61-3.12 m (LOD 2.54-2.80). Streetlight 496, PASS.

**Problems** (hero vs the reference's three-quarter view)
- Full dome, no see-through, no hanging clusters, bark grooves visible. Still differs: the crown is one smooth pink mass with a few flat card edges catching light on top; the reference shows many small distinct flower sprays and darker gaps inside the silhouette.
- Under the dome the limbs are mostly hidden: from the hero's raised angle only the trunk shows; the reference shows forking limbs below the crown.
- Crown is rounder and its edge less ragged than the reference; the variants read mostly as size/proportion changes.
- Not tested in Roblox (SurfaceAppearance, DoubleSided, custom normals).

**Previews:** `Previews/2026-12-21_sakura-tree/` and `_streetlight-single/` (replaced). **Next:** owner's look; import test on Maaz's PC.

## 2026-12-21 — Sakura_Tree built, 4 variants + LOD (branch `props`)
**Done**
- `Sakura_Tree`: flared S-twisting trunk, 3-5 forking limbs, 25-40 blossom clusters at the tips, petal ring. V1 dome 7.5 m, V2 tall oval 9 m, V3 umbrella 7 m / 8 m wide, V4 leaning 8 m. Generated bark, blossom (2 x 2 atlas) and petal textures.
- Pipeline (owner's corrections): `size_m` may be one size per variant; `lib.tube_along` makes UVs (u around, v along); the LOD is a second run of `build.py` with `lib.LOD = True`, checked against `lod_triangles` (Decimate removed).

**Tested**
- Every check passes for all 4 variants and their LODs: 2,684-4,110 triangles (LOD 828-1,216). Streetlight_Single draft still 496 triangles, PASS.

**Problems** (hero vs the reference's three-quarter view)
- Canopy far sparser: separate pom-pom clusters with large gaps instead of one full, dense dome; bare branch ends show between clusters.
- Some low clusters hang below the dome on long side branches (V1 right side), the outline is lumpy, not round.
- Variants differ less than asked at hero distance (V3 does not read as an umbrella).
- Pink is close but cooler; no blossom inside the canopy, so the trunk and limbs are seen right through it. Not tested in Roblox.

**Previews:** `Previews/2026-12-21_sakura-tree/`. **Next:** owner's look; likely more clusters per tip and tips kept inside the dome.

## 2026-12-21 — Prop factory set up, pilot Streetlight_Single (branch `props`)
**Done**
- `Assets/Props/_Pipeline/`: `process_prop.py` (intake, build `--draft`/`--watch`, variants), `lib.py` (build.py helpers: palette, part, tube_along, lathe, card, texture, bevel, set_pivot, seeded), `checks.py`, `previews.py`, `export.py` (car FBX settings, LOD by Decimate, `studio.json`).
- Pilot `Streetlight_Single`: tapered pole, base sleeve, quarter-circle arm, oval lamp head, neon lens. 2 parts, 496 triangles, 1.2 x 7.5 x 28.5 studs. Exported to `Props/Streetlight_Single/Export/`.

**Tested**
- Every check passes (`RESULT PASS`); a second build gives the same 496 triangles. A throwaway foliage prop (alpha card, generated texture, 2 seeded variants, LOD) built, checked and exported, then deleted.

**Problems**
- Not tested in Roblox. Sleeve a little fat, arm bend tighter and head shorter than in the reference.

**Previews:** `Previews/2026-12-21_streetlight-single/`. **Next:** import on Maaz's PC; `/prop plan Sakura_Tree`.

## 2026-12-20 — Kaze RS back to v2, smoothing off (branch `cars`)
**Done**
- `smooth_body` removed from the Kaze RS's `car.json` (it made the hood scoop worse) and the car rebuilt. `Cars/Kaze_RS_Meshy/Export/` is v2 again and is the `--check` baseline. The deterministic fix in the pipeline stays.

**Tested**
- `build --check` against v2 (`ac0a62c`): accepted, 44 parts, 31,472 triangles, vertices 0.000 mm, textures identical. The same against the new export.

**Problems**
- None new; the v2 flaws in its `NOTES.md` remain. Not tested in Roblox.

**Previews:** `Previews/2026-12-20_kaze-rs-meshy/` (replaced). **Next:** owner's look, then upload.

## 2026-12-20 — Kaze RS v3: smoothed body, new check baseline (branch `cars`)
**Done**
- Kaze RS rebuilt with `smooth_body` 0.6 (`crease_deg` 8). Seats stay red. `Cars/Kaze_RS_Meshy/Export/` replaced: from now on `--check` compares with this version, not with v2.

**Tested**
- Every check passes: 44 parts, 31,440 triangles, largest move 1.25 cm (limit 1.5), nothing clips when fully open.
- `build --check` against the new baseline: accepted, 0.000 mm.

**Problems**
- The gain is small, because this body was already fairly smooth. The hood vent got flatter with a ragged left end, and there are jagged highlights above the left headlight and on the bumper. Not tested in Roblox.

**Previews:** `Previews/2026-12-20_kaze-rs-meshy/`. **Next:** owner's look: keep v3 or go back to v2 (`ac0a62c`).

## 2026-12-20 — Kuro rebuilt: smoothed, chrome rims, black seats, tail in body colour (branch `cars`)
**Done**
- Kuro: `smooth_body` 0.6, black seats, bright chrome rims by default (one `Rim` per wheel, the shop can still colour them), tail panel between the lamps in the body colour. `Cars/Kuro/Export/` replaced.
- New opt-in keys in `car.json`: `rim_colour`, and `crease_deg` inside `smooth_body`. With the normal limit of 25 degrees the Kuro's long shoulder line turned lumpy; with 8 it is nearly clean.

**Tested**
- Every check passes: 36 parts, 29,474 triangles, largest move 1.29 cm (limit 1.5), nothing clips when fully open.
- Kuro `build --check` three times in a row against the new export: accepted each time with identical output, 0.000 mm.
- Kaze RS and Shinobi `build --check` after the pipeline change: accepted, 0.000 mm.

**Problems**
- Small glints on the shoulder line and the front corners of the hood, black nicks under the spoiler, frayed rear arches. Not tested in Roblox.

**Previews:** `Previews/2026-12-20_kuro/`. **Next:** the Kaze RS with the same smoothing.

## 2026-12-20 — Car pipeline: the check gives the same answer every time (branch `cars`)
**Done**
- `_Pipeline/split.py`: a tiny crumb joins the neighbour it touches most. Three crumbs on the Kuro's doors touch paint and glass equally often, and Python's order of text sets, new on every start, decided. The tie is now settled by name.

**Tested**
- Kuro `build --check` three times in a row: the same result every time, textures included.
- All three say "not accepted" against the Kuro's current `Export/`, because that one was built with another draw of those ties. With that draw forced in a scratch copy: accepted, 0.000 mm. The rebuild that follows replaces it.
- Kaze RS `build --check`: accepted, vertices 0.000 mm (no ties there).

**Next:** rebuild the Kuro and the Kaze RS.

## 2026-12-20 — Preview file to open in Blender (branch `cars`)
**Done**
- After each build the car pipeline also saves `<Car>/Blender/<Car>_preview.blend`: the finished car in the colours of the preview renders, in Material Preview, framed (`_Pipeline/preview_file.py`). Not in git. Export and checks unchanged.
- Made for the Shinobi from its existing export file, no rebuild.

**Tested**
- Opened the Shinobi file in Blender: paint, glass and lamps show, car framed. The export file did not change. Not yet run as part of a full build.

**Next:** owner's look at the Shinobi, then upload.

## 2026-12-20 — Shinobi smoothed, black seats (branch `cars`)
**Done**
- New opt-in step `_Pipeline/smooth.py` (`smooth_body` in `car.json`): takes bumps and waves out of the shop-coloured parts and cleans their shading. Seams, lamp and vent outlines, arch edges and creases do not move.
- New opt-in key `interior_colour`. The Shinobi's seats are black.
- Shinobi is a Stock beginner car. `Cars/Shinobi/Export/` replaced.

**Tested**
- Kaze RS `build --check`: accepted, identical to v2 (44 parts, 31,472 triangles, vertices 0.000 mm).
- Shinobi: every check passes. 39 parts, 27,903 triangles, largest move 1.45 cm (limit 1.5), 95 % of the points under 0.33 cm.

**Problems**
- The crease where the front fenders meet the doors is smaller but still there: it sits on the seam, which is protected.

**Previews:** `Previews/2026-12-20_shinobi/`, before and after in `smooth_compare.jpg`. **Next:** owner's look, then upload.

## 2026-12-20 — Shinobi built, and watch mode for the car pipeline (branch `cars`)
**Done**
- New car: `Cars/Shinobi/Export/`, notes in `Cars/Shinobi/NOTES.md`. Two doors, boot lid with the spoiler on it, fixed rear window.
- Mirrors are parts of their own (`Door_FL_Mirror`, `Door_FR_Mirror`), so they swing with the doors and the shop never paints them.
- Clean window edges, straight sill, round wheel arches with a new black liner, leftover tyre bits gone.
- `process_car.py ... --watch` opens a Blender window that shows the car after every step and stays open at the end.
- Pipeline, only used when a car asks for it in `car.json`: `mirrors`, `clean_arch`, `wheel_cut_margin`, `clean_glass_edges.bars`, `glass.rear.outline` (`_Pipeline/README.md`).

**Tested**
- Kaze RS `build --check`: accepted, identical to v2 (44 parts, 31,472 triangles, vertices 0.000 mm).
- Shinobi: every check passes. 39 parts, 27,923 triangles, largest file 2.0 MB, 7.11 studs wide (7.49 with mirrors), open doors and boot lid clip nothing, Meshy identifiers kept, no branding.

**Problems**
- Kuro's `--check` was skipped: it is unreliable, the same code passes one run and fails the next.
- The doors' inner trim grazes the body in the first 18 degrees. Looks: ragged bits at the spoiler's corners, uneven front fenders, small light gaps in the open boot.

**Previews:** `Previews/2026-12-20_shinobi/`. **Next:** owner's look at the previews, then class, rarity and upload.

## 2026-12-20 — Kuro polished and rebuilt (branch `cars`)
**Done**
- `Cars/Kuro/Export/` replaced. Clean window and sill edges, four equal round headlights, one wide grille, chrome bumpers as their own part (`Chrome`), hood scoop and boot floor closed, classic 5-spoke rims.
- Last touches: wipers in one colour, the notch between the outer taillight bars is gone, the hood stripes end straight.
- Pipeline, only used when a car asks for it in `car.json`: `clean_glass_edges`, `clean_sill_edge`, `chrome`, `panels`, `rim_style`, separate lamp outlines, exact repaint boxes (`_Pipeline/README.md`).

**Tested**
- Kaze RS `build --check`: accepted, identical to v2 (44 parts, 31,472 triangles, vertices 0.000 mm, textures the same).
- Kuro: every check passes. 36 parts, 29,478 triangles, largest file 2.9 MB, open doors and boot lid clip nothing, Meshy identifiers kept, no branding. No holes left in the lamps.

**Problems**
- Looks, not checks: frayed paint edge on the rear wheel arches, dark smudges between the tail panels, a small black nick under the spoiler, tiny holes in the wipers.
- `Chrome` has no texture: it needs a metal material in Roblox, and the shop must not paint it.

**Previews:** `Previews/2026-12-20_kuro/`. **Next:** owner's look at the previews, then upload from Maaz's PC.

## 2026-12-20 — Guard hook and `/car` skill for Claude Code (branch `cars`)
**Done**
- `.claude/hooks/guard.py`, switched on in `.claude/settings.json`. On `cars` it blocks edits to `src/`, pushes to other branches, and commits with `src/`, `Source/`, files over 25 MB or a private word.
- The private words are in `.claude/guard-private.txt`, which stays on each PC. Without it, commits go through with a warning.
- `/car propose <Car>` and `/car build <Car>` run the pipeline with the standing rules. Only the owner can start them.

**Tested**
- `python .claude/hooks/test_guard.py`: all cases pass.

**Problems**
- The hook reads the command text. It stops slips, not a script that runs git by itself. Files must be staged in one command and committed in the next.

**Next:** first real use of `/car` with the next Meshy car.

## 2026-12-20 — Kuro built and exported (branch `cars`)
**Done**
- Kuro approved and built: `Cars/Kuro/Export/`, notes in `Cars/Kuro/NOTES.md`. The blobs beside the taillamps are black now.
- New shared step `_Pipeline/interior.py`: fits seats, dash and steering wheel into each cabin, and leaves out the old roof lining when it was made for another roof.
- `doors.py` finds the old door cards by each door's name and hinge. It also joins a door outline that a folded sliver had broken (Kuro's left door).
- `--check` now fails when any vertex moved more than 1 mm; before, that was only printed.

**Tested**
- Kaze RS `build --check`: accepted, identical to v2 (44 parts, 31,472 triangles, vertices 0.000 mm, textures the same).
- Kuro: every check passes. 35 parts, 27,670 triangles, largest file 3.0 MB, open doors and boot lid clip nothing, Meshy identifiers kept, no branding.

**Problems**
- Looks, not checks: wavy lower door edges, bumpers in body colour (Meshy's chrome counts as paint), a see-through hood scoop, small gaps to the ground beside the boot floor.

**Previews:** `Previews/2026-12-20_kuro/`. **Next:** owner's look at the previews, then upload from Maaz's PC.

## 2026-12-19 — Kuro: check sheet corrected by hand (branch `cars`)
**Done** (`Cars/Kuro/car.json` only, still not approved)
- Headlamps: four round ones. Taillamps: three bars per side, the innermost is the reverse light. Left and right are mirrored.
- Boot lid instead of a hatch, hinged at its front edge below the rear window. The rear window's own limits moved with it.
- Both rear pillar badges and the whole tail emblem are painted over, the number plate is blank, the false box on the left taillamp is gone.
- The right door's lower edge is at the same height as the left one.

**Tested**
- Trial cut in a temporary copy: both doors, the boot lid and all lamps come out as separate parts in the right places.

**Problems**
- The full build stops after that, in `doors.py`: Kuro's low roof squeezes the shared interior, so its old door cards are not recognised. Needs a pipeline fix.
- Meshy drew no side or rear seams for the boot lid; they are placed from the reference photos.
- Meshy added a bright blob in each black panel next to the taillamps. They are not on the real car and are left as they are.

**Next:** decide on the blobs, fix the door-card step, approve, build.

## 2026-12-19 — Fused wheels, and the first new car: Kuro proposed (branch `cars`)
**Done**
- New shared step `_Pipeline/wheels.py`: when Meshy fused the wheels to the body, it finds the four tyres, cuts them out with a 2 cm margin
  and closes the arches with a plain black liner. It stops when four clear wheels are not there.
- The seam finder now recognises a coupé with one long door per side. Four-door cars take the same route as before.
- Kuro (Stock, beginner) proposed: `Cars/Kuro/car.json`, not approved, nothing cut into parts yet.

**Tested**
- Kuro: 4 of 4 wheels cut. Two doors found, 90 to 100 % of their upright edges on drawn lines.
- Kaze RS `build --check`: accepted, identical to v2 (44 parts, 31,472 triangles, vertices and textures the same). Its proposal is identical too.

**Problems** (Kuro's `car.json` must be corrected before approval)
- Headlamps and taillamps were not found (grey on grey): they need an outline by hand. The tailgate line hangs on the taillamps, so it is wrong too.
- The round badges on the rear pillars were missed, and the left taillamp is wrongly boxed as lettering.
- The right door's lower edge sits lower than the left one (Meshy drew that line only on the left).

**Next:** correct Kuro's `car.json`, approve, build.

## 2026-12-19 — Reusable pipeline for Meshy cars (branch `cars`)
**Done** (workflow and prompts: `Cars/_Pipeline/README.md`)
- The Kaze RS scripts moved to `Cars/_Pipeline/` and are no longer tied to one car. Everything car-specific is in the car's `car.json`.
- One command: `process_car.py propose <Car>` (unzip, find the lines, check sheet, stop) and `build <Car>` (cut to export, checks, previews).
- New seam finder: proposes doors, tailgate, badges, lettering, lamps, hinges and wing, and draws them on five pictures.
- `library.blend` (our wheels, rims, interior, lamps) is built by a script. New Meshy zips go in `Cars/_Inbox/`.

**Tested**
- Kaze RS rebuilt from `car.json`: 44 parts, 31,472 triangles in the re-imported FBX (v2: the same), same names, hinges within 0.05 mm, all
  vertices and textures identical. `Export/` is untouched.
- Seam finder on the Kaze RS: its door lines lie 2 to 6 mm (average) from the hand-drawn ones. The car built from that proposal, without
  any correction, passes every check.
- A made-up second car (the same body in red, other size, direction and roof height) also goes through both steps and passes.
- The two-door, no-wing route builds and passes too (the same body without rear doors).

**Problems**
- No other real Meshy car has been tried yet, so the first new one may need corrections on the check sheet. Boot lids (saloons) are untested.
- Meshy's wheels must be separate parts, else it stops.
- Lamps in the colour of the paint (taillights on a red car, headlights on a white one) are found less exactly: check their outline.

**Previews:** `Previews/2026-12-19_kaze-rs-meshy-seams/` (check sheet sample)

**Next:** the first new car through `_Inbox/`.

## 2026-12-18 — Meshy Kaze RS v2: doors, tailgate, flaws fixed, exported (branch `cars`)
**Done** (details, hinge table and paint list: `Cars/Kaze_RS_Meshy/NOTES.md`)
- The whole pipeline runs on the laptop. `raw.py` (step 0) is new and all paths are relative now. `CLAUDE.md` has the car-export rule.
- Four doors and the tailgate are separate, each with its own glass, trim, inner panel, overlay texture and hinge origin. The
  body has jambs, B-pillars, a firewall and boot sides, so open doors show no holes.
- Smooth edges around lamps and glass, dark speck gone, lighter headlight housings.
- Exported to `Cars/Kaze_RS_Meshy/Export/`: FBX 2.5 MB + 7 textures, Meshy's AI identifier in each.

**Tested**
- Source matches the notes (225,196 triangles, same ContentID). Rebuild of v1: 30 parts, 29,467 triangles, exactly as noted.
- v2: 44 parts, 31,473 triangles (budget 32,000), body 7.15 × 16.50 studs, wheelbase 10, track 5.8. The FBX re-imports with the
  same parts and size, and the hinge origins are kept.
- Doors at 70° and tailgate at 80° clip nothing. Not tested in Studio.

**Problems**
- While opening, the left rear door grazes the sill by about 5 mm and the tailgate brushes the taillights at about 8°.
- The game dims lamp colours by day (`DAY_DIM`), so the headlights may still look a bit grey there.

**Previews:** `Previews/2026-12-18_kaze-meshy-v2/`

**Next:** upload and integration on the main PC (checklist in the car's notes).

## 2026-12-18 — Car workspace and car exports through git (branch `cars`)
**Done**
- Laptop: `cars` is checked out in its own folder (git worktree) next to the main clone. Blender's temp and render cache
  folders now point to D:.
- `.gitignore`: FBX/GLB files and PNG/JPG textures in `Assets/Cars/*/Export/` are now committed, at most 25 MB per file.
  `.blend` and `Source/` stay ignored. Rule and reason: `PIPELINE.md`, "Where things live".

**Tested:** `git check-ignore` on sample paths gives the expected result for each rule.

**Problems:** none. No exports are committed yet (the earlier ones are only on the main PC).

**Next:** the Meshy car pipeline.

## 2026-12-18 — Laptop set up as a second workstation
**Done** (specs, versions and paths: `WORKSTATION_LAPTOP.md`)
- Repo cloned, push access OK. Blender 5.3.1 and Roblox Studio were already installed.
- Added the BlenderMCP add-on, BlenderGIS 2.2.14 with the three changes from `PIPELINE.md`, Three.js 0.187.0, and the `blender`
  and `Roblox_Studio` MCP servers.
- Branch `cars` is made from this commit, for car work only. Nothing in `src/`, the game place or other branches changed.

**Tested**
- MCP round trips: Blender (cube) and Studio (part in a blank baseplate) both created and deleted.
- glTF and FBX export: a cube re-imports at the right size.
- 21/21 Blender skills listed by a new Claude Code session in the repo.
- Get OSM with certificate checks on: OK on the fourth try (three HTTP 502, server busy).
- Three.js test page renders in headless Edge; 0 vulnerabilities.
- Eevee, 25,000 triangles at 1600 × 900: 33.9 s the first time, 9.4 s the second; 2.8 GB peak RAM.

**Problems**
- **Asset ownership test failed:** Roblox refused the cube upload with HTTP 403 (account side, not the setup). Until that is
  solved, assets can't be uploaded from this laptop's account.
- Integrated GPU only, and C: had 9.8 GB free.
- Small version differences from the main PC: Blender 5.3.1 / 5.3.0, BlenderMCP add-on 2.4 / 2.1, Node 24 / 26.

**Previews:** `Previews/2026-12-18_laptop-setup/` (Get OSM top view, data © OpenStreetMap contributors; Three.js test page;
Eevee test).

**Next:** solve the upload refusal, then repeat the ownership test.

## 2026-12-15 — Meshy test: a Meshy-generated car against the scripted Kaze RS
**Goal:** decide which pipeline to use for future cars. Nothing in the game changed: the Kaze RS, `car-kaze-rs` and main are
untouched. Details, rebuild steps and source report: `Cars/Kaze_RS_Meshy/NOTES.md`.

**Comparison**

| | Meshy version | Current Kaze RS (scripted) |
|---|---|---|
| Looks vs the real car | **Much closer**: right nose, lamps, fastback, rear; surfaces flow like a real car | Recognisable type of car, but boxy; nose and rear look invented |
| Sharpness | Slightly soft: wavy edges at lamps and glass, handles are bumps | Crisp lines, real grille mesh, wipers, fuel cap |
| Triangles | 29,467 (body 20,495) in 30 parts | 25,625 in 51 parts |
| Texture memory | Two 1024 px images, about 2–3 MB (estimate, not measured) | None |
| Draw cost, 20 cars in view | 0.55 ms GPU, 89 draw calls | 0.77 ms GPU, 141 draw calls |
| FPS | No difference found (see below) | Same |
| Paint shop | Works with the game's own `CarLook`, no code change; paint + rims only | Works |
| Doors and tailgate | Not separate yet | Already cut, with hinges |
| Cleanup work | About 20 minutes in one session, testing included; most of it reusable for the next car | Three modelling steps plus fixes, and still less like the real car |
| Licence | Credit line needed in the game (CC BY 4.0) | Ours, no credit |

**Recommendation:** Meshy for the body shape plus our cleanup scripts, wheels and interior. Looks are the biggest gap and
the costs are small.

**Doors estimate:** medium work, roughly as much again as this cleanup. The door lines only exist in the texture, so each
door must be cut along them, get its own window, hinge origin and inner side. Not hard, but it is per car.

**Done**
- Fitted to the chassis (7.15 × 16.50 studs, wheelbase 10, track 5.8), Meshy's wheels swapped for ours, 225,196 → 29,467 triangles.
- Hidden inner walls removed (55 % of the body's faces), badges flattened and repainted, lettering removed.
- Split into Body_Paint, Glass, Trim_Black, Wing, HeadlightL/R, TaillightL/R, ReverseL/R, Light_HousingL/R. See-through smoked
  glass with our interior behind it.
- **Paint:** plain part colour with a transparent overlay for the door lines. The shop already sets that colour, so all 16
  colours are exact with no code change. A greyscale texture was tried and ignores the part colour.
- Credits rule and Meshy metadata rule added to `PIPELINE.md`.
- Studio (edit mode, `ServerStorage.AssetTests` only): added `Kaze_RS_Meshy_Import` and `Kaze_RS_Meshy`. Backup:
  `car-game-backups/2026-12-15_meshy-test_before.rbxm`.

**Tested** (solo playtests; the test car took the Kaze RS's place at runtime only, so the real spawn code ran on it)
- Spawns, hull 7.2 × 3.1 × 16.5, driver in the left seat, drives straight and level, front wheels steer 20°, rims spin.
- Same straight run for both cars: top 75 studs/s, 182 against 181 studs covered.
- Night: head- and taillights glow, beams light the road. Recolour: only Body_Paint and the 4 rims changed.
- **FPS:** Studio's frame rate jumped between about 15 and 60 whatever was on screen (Meshy car driving: 58, 19 and 15; scripted: 33 and
  60; an empty road: 22). So driving FPS can't separate the cars here; the draw cost in the table can.

**Not checked:** drifting, crashes, chases, the shop's screens, phones, and whether Roblox keeps Meshy's metadata after upload.

**Problems:** FBX upload loses texture transparency (uploaded separately); textured lamps don't glow (kept plain).
Small flaws left are listed in the car's NOTES.md.

**Previews:** `Previews/2026-12-15_meshy-vs-scripted/` (front 3/4, rear 3/4, side, front, night front and rear, recoloured,
driving, paint options).

**Next:** the owner compares and picks the pipeline.

## 2026-12-14 — Car 1 → "Kaze RS": model fixes, re-export, re-upload (replaces the Bolt Mini)
**Owner's decision:** the Civic test car goes into the game as the **Kaze RS** (Stock, beginner, $800), replacing
the Bolt Mini. The game-side work (CarModels, CarLook, data remap, tests) is on the game branch `car-kaze-rs`
(see its PROGRESS.md). This entry covers the model side.

**Done**
- **Seams:** continuous thin lines instead of dashed. `detail.py` gets a `dense(P, step=0.01)` resampler; side and
  top seams now default to 7 mm wide, 4 mm proud; hatch seam grids are sampled densely (41/24 points).
- **Glass:** dark smoked grey (`Glass_Tint` (0.035, 0.037, 0.04), alpha 0.72). In Studio: SmoothPlastic (40, 43, 47),
  Transparency 0.25, Reflectance 0.08.
- **Driver seat offset** (−1.32, 0, −1.0): applied in game, not in the mesh. The built car carries a `SeatOffset`
  attribute and VehicleService shifts the SeatWeld when a driver sits.
- Rebuilt in Blender (detail.py → refs.py), then export_prep.py + export.py: **51 parts, 25,625 triangles**
  (Trim_Black 3,839). FBX re-uploaded once: asset **123101102300674** ("KazeRS body v3", moderation approved).

**Tested**
- Renders: the seams read as clean continuous lines, and the glass is grey, not blue.
- In Studio (game branch tests): BODY_PAINT 7.20 × 16.50 studs; drives, gets painted in the shop, and shows on
  displays. In-game screenshots are below.

**Previews**
- `Previews/2026-12-14_kaze-fixes/`: side, front 3/4, rear 3/4, side over the reference.
- `Previews/2026-12-14_kaze-rs/` (in game):
  - beginner pick;
  - in the garage;
  - a remapped old Bolt Mini on a showroom display;
  - after painting in the shop;
  - a stolen Kaze RS being driven.

**Problems:** none on the model side.

**Next:** the owner's playtest of `car-kaze-rs`. Brake/reverse lights and the door-open button come in a separate
step (rules in NOTES.md).

## 2026-12-14 — Car 1 step 4: Civic Type R export + Studio pipeline test
**Done** (owner: step 3 "good enough for now", final polish in Phase 12)
- **Export prep** (`Blender/scripts/export_prep.py` → `Civic_Type_R_export.blend`): 51 parts, one material each,
  23,265 triangles. Doors `Door_FL/FR/RL/RR` (+ `_Glass`, `_Trim` with the handle) cut along the seams with their
  origin on the hinge line; `Tailgate` (+ glass, trim incl. wing, light bar, plate) with its origin on the top edge;
  `Trim_Black`/`Trim_Grille`; `HeadlightL/R`, `Light_DRL`, `Light_Inner`; `TaillightL/R` (brake) and `ReverseL/R`
  (white). Body_Paint + doors + tailgate are the paint parts; one `Rim` per wheel.
- **Export** (`Blender/scripts/export.py`): `Export/Civic_Type_R.fbx` (+ .glb). Settings and findings in `PIPELINE.md`.
- **Studio** (place backed up first: `car-game-backups/2026-12-14_civic-step4_before.rbxm`; only
  `ServerStorage.AssetTests` added): FBX uploaded as a private Model asset, loaded with `GetObjects` into
  `AssetTests.Civic_Type_R_Import`, normalised (ScaleTo 1/0.28, 180° turn), coloured. Test car
  `AssetTests.Civic_Type_R_Test` = PacerHatch copy with hidden boxes, invisible Floor/Shell collision, the Civic
  MeshParts in Body, tyre/rim/disc/caliper in each wheel's Parts, the lamp meshes as HeadlightL/R and TaillightL/R
  (NeonColor + Headlight tag + SpotLight). No src/, CarModels, CarCatalog or CarLook changes.

**Tested** (solo playtest, runtime only)
- Size/orientation: 7.20 × 16.50 studs, front −Z, tyres and rims exactly on the A-Chassis wheels (2.40 Ø).
- Drives, steers, drifts (tyre smoke); rims spin and steer with the wheels; no wheel clipping; lights glow at night
  with working beams; door FL swings 60° about its hinge correctly; recolouring the 6 paint parts and 4 rims changes
  nothing else; driver view correct with a SeatWeld offset (−1.32, 0, −1.0) — the DriveSeat is centred, the
  modelled LHD seat is not.
- FPS: 60 standing, 14 driving — the stock PacerHatch also gives 14 in the same playtest, so not the mesh.
- Screenshots: `Previews/2026-12-14_civic-studio/` (front/rear 3/4, side, driving/drift, night headlights and
  taillights, recolour, door open, driver view).

**Problems**
- The Open Cloud FBX upload ignores the exporter's axis/scale settings (fixed in Studio, recorded in PIPELINE.md).
- FBX colours don't import (set in Studio). glTF not tried in Studio.
- Doors are single surfaces (open inside), no firewall under the dash, calipers spin with the wheels (better welded
  to the hub). Two rollovers came from hitting buildings at speed; a test car has no CarHull (only game-spawned cars
  get one).
- Re-parenting a driven A-Chassis car (to ServerStorage and back) broke its physics: a test-harness mistake, fixed
  with a fresh clone.

**Next**
- Owner review. Integration list (CarCatalog, CarLook, BuildCars, seat offset) and the door / brake / reverse
  light notes for Maaz are in `Cars/Civic_Type_R/NOTES.md`. Owner: save the place (AssetTests is in edit mode).

## 2026-12-14 — Car 1 step 3: Civic Type R fixes + details + wheels + preview materials
**Done** (owner approved the step-2 shape as a base; "reads as a generic sedan, not a Type R")
- Script `Blender/scripts/detail.py` (step-2 shell + everything below); same body objects, names and dimensions.
- **A. Fixes:**
  - Wing: slim swan-necks (about a third of the old thickness) hooking just over the plane, wing top at about the
    roofline; angled end plates.
  - Fenders: wide flares are back. The doors are pulled in to 6.71 studs, and the front and rear fenders flare out to
    the full 7.20 and blend into the body.
  - Front: less bulbous, with flatter corners. Taller, sharper headlights (pointed inner end, tall outer end, wrapping
    round) with a smoked lens, a DRL strip plus a vertical bar, an inner module and a black housing. Wider honeycomb
    band, full-width lower intake and large triangular corner vents.
  - Rear: the corner shading is cleaned up. The crease fades out at nose and tail, the end caps are flat-shaded with
    sharp rims, and the rear flare ends before the bumper. Patches now sit along the surface normal, so the taillights,
    vents and diffuser no longer show ragged or sunken edges.
- **B. Details:** door seams, hatch and hood seams, door handles (body colour on black pockets), fuel cap, shark-fin
  antenna, raised hood scoop with a black forward opening, two front wipers and a rear wiper, blank front and rear
  plates. The honeycomb is real 3D hex cells in a lighter gloss "Grille_Black" slot, so it reads against the satin
  backing.
- **C. Wheels** (per `Assets/Cars/NOTES.md` shop rules), one collection per wheel:
  - Tyre: plain sidewalls.
  - Rim: separate mesh named `Rim`; 5 split Y-spokes, plain hub with 5 lugs, no badge.
  - Brake disc and a plain red caliper.
  - Exact A-Chassis position and size: 2.40 studs Ø, centred at ±0.812 / ±1.4 m.
- **D. Preview materials** (game recolours the paint): white paint with clear coat, satin black trim, dark tinted glass,
  smoked lenses with white DRLs, red tails, chrome exhaust tips, gloss black mirrors, dark grey rims, red calipers.
  Simple interior: two red bucket seats, dashboard, console, steering wheel (left-hand drive), floor, door cards and a
  black headliner. New non-paint objects: Exhaust, Plates, Interior, Interior_Seats (+ wheel parts).
- `.blend`: `Blender/Civic_Type_R_detail.blend` (git-ignored; the step 1 and 2 .blends are kept).

**Tested**
- Body_Paint **7.20 × 16.50 × 5.12 studs**. Tyres 2.40 studs Ø × 1.19 wide at the A-Chassis positions.
- Triangles **21,294** total (under 30,000). Largest object Trim_Black **6,138**, so every object is far under Roblox's
  20,000-triangle MeshPart limit. Per object: see `Civic_Type_R/NOTES.md`.
- No branding modelled anywhere (checklist in NOTES ticked).
- Side overlay at 50 %: still lines up (roof, glass, pillars, arches, wheels, lights, wing).
- Previews in `Assets/Previews/2026-12-14_civic-detail/`: front, side, rear, both three-quarters, top, side overlay,
  wheel close-up. Material renders use Eevee with Blender's bundled studio HDRI; all ≤ 1400 px and < 800 KB.

**Problems / known gaps**
- Preview-only: the windscreen shows a soft reflection of the body near the A-pillar (glass reflection in Eevee),
  and there is slight shadow grain on the ground.
- Rims are simple straight bars (no sculpted spoke sweep); the steering wheel and seats are low-poly boxes.
- Faint faceting remains low on the rear bumper corners.
- Roblox gives one colour/material per MeshPart, so the multi-slot objects (Trim_Black + grille cells; Lights_Front
  lens + DRL + inner) need splitting or simplifying at export. Decide that at the export step.
- The DriveSeat/driver position vs. the modelled seat (left-hand drive at x −0.37 m) needs checking in Studio.

**Next**
- Owner review. Export (FBX) and the Studio import test only after approval.

## 2026-12-14 — Car 1 step 2: Civic Type R shape pass
**Done** (owner approved the step-1 proportions and scale; this pass fixes "reads as a box")
- Body rebuilt as **one smooth shell lofted through 86 cross-sections** (`Blender/scripts/shape.py`): hood, windscreen,
  roof, rear glass and hatch are one fastback flow. Each face is tagged paint / glass / black, the arches are cut,
  then the shell is split into Body_Paint, Glass and Trim_Black. Same objects, names, collections and dimensions.
- Front: nose and hood slope down to the bumper, rounded corners in plan; slim headlights wrapping round the corners
  onto the fenders; black grille strip between them; big lower intake with honeycomb; vertical corner vents; black
  lower lip; splitter now sits under the bumper and never sticks out past it.
- Glasshouse: tumblehome, A-pillars and window surrounds black, thin black B-pillar, belt moulding, black cowl.
- Mirrors: rounded housings on short stalks into the doors at the base of the A-pillars.
- Rear: sloped, rounded tail; taillights wrapping onto the rear quarters (L-shape), joined by the thin light bar; big
  black diffuser with four fins and the triple centre exhaust; vertical corner reflector slots (black + red insert).
- Wing: swan-neck stands from the tailgate, rising behind the trailing edge and hooking over to hold the plane from
  above (as `details_spoiler`); smaller end plates.
- Arches: one cutter per wheel (outer half only, no see-through tunnel), radius 0.38 m → ~5 cm above the tyre;
  black arch liners. Wide flared fenders kept (7.20 studs).
- Sides: shoulder crease from headlight to taillight, scalloped lower doors rising to the rear, black side skirts.
- Black parts (grilles, intake, lip, splitter, diffuser, skirts, pillars, surrounds, cowl, arch liners, underbody) are
  all in Trim_Black; Body_Paint is painted panels only. No materials, rims, interior or export.
- `.blend`: `Blender/Civic_Type_R_shape.blend` (git-ignored; the step-1 blockout .blend is kept).

**Tested**
- Body_Paint **7.20 W × 16.50 L × 5.12 H studs**; wheels unchanged at the A-Chassis positions.
- Triangles (evaluated): **8,266** in total (Body_Paint 3,356, Trim_Black 2,830, Wing 560, Mirrors 416, Glass 312,
  Lights_Rear 168, Lights_Front 128, wheels 124 each), well under 20,000.
- Side overlay at 50 %: roofline, glasshouse, B-pillar, belt, arches, wheels, lights and wing line up with the photo.
- Previews in `Assets/Previews/2026-12-14_civic-shape/` (front, side, rear, both three-quarters, top, side overlay),
  all ≤ 1400 px and < 700 KB.

**Problems / known gaps**
- Some rear-corner shading is slightly wavy where the tail sections tighten; light/diffuser edges are a little ragged
  where they wrap round sharp corners. Fine at this detail level; cleaned up in the detail pass.
- Honeycomb is black on black, so it only shows as faint relief in the grey previews.
- Not modelled yet (not asked): shark-fin antenna, door handles, fuel flap, plates, rims, interior.

**Next**
- Owner review of the shape. Then details/materials/rims/export only once approved.

## 2026-12-14 — Car 1 step 1: Civic Type R (FL5) references + body blockout
**Done**
- `Assets/Cars/Civic_Type_R/` from `_Template`. Owner's photos copied (originals untouched) and renamed:
  front, side, rear, front_three_quarter, top, wheel, interior, details_grille, details_lights, details_spoiler,
  plus `rear_three_quarter` (it's really the same wing close-up as details_spoiler). `stats.jpeg` (another game's
  car-select screen, 2015 model) not copied. Photos are git-ignored.
- `Civic_Type_R/NOTES.md`: reference analysis, signature features, branding-to-remove list, published dimensions,
  scale approach, scene layout.
- **Scale:** wheelbase-locked ×1.024 (real 2.735 m wheelbase = our 10 studs), width widened 6.9 → 7.2 studs to
  cover our 1.2-stud tyres, overhangs −5 % → length 16.5 studs. Height 5.12 studs (true).
- **Blockout** built live in Blender 5.3 through the BlenderMCP add-on (socket 9876; the MCP tools weren't loaded in
  this Claude session, so commands went to the same add-on with a small client, `Blender/scripts/bl.js`). Skills
  followed: vehicle-artist (proportions first, separate systems), blender-modeler (collections, live modifiers,
  cutter collection), reference-image-match (reference planes, overlay compare).
  - Objects: Body_Paint (painted panels only: body, fender flares, roof skin), Glass, Trim_Black (splitter, grilles,
    hood-scoop slot, skirts, diffuser, triple exhaust), Wing, Mirrors, Lights_Front, Lights_Rear, Wheel_FL/FR/RL/RR
    placeholders at the exact A-Chassis positions. Collections named `COL_*`.
  - Reference planes behind the model: REF_Side (scaled so the photo's wheel centres sit on ours), REF_Front, REF_Rear.
  - Plain grey; the only materials are the reference planes' image materials.
- `.blend` saved to `Assets/Cars/Civic_Type_R/Blender/Civic_Type_R_blockout.blend` (git-ignored); the build
  scripts are committed in `Blender/scripts/` so the blockout can be rebuilt without the .blend.

**Tested**
- Body_Paint measures **7.20 W × 16.50 L × 5.12 H studs**; wheels at ±2.9 / ±5 studs, radius 1.2 studs.
- Side overlay with the photo at 50 %: wheels, arches, roofline, beltline, glasshouse and wing line up; the bumpers
  stick out a little past the photo's (deliberate: the photo's perspective shortens the ends, real overhangs used).
- ≈ 3,600 triangles in total (evaluated).
- Previews (all PNG/JPG ≤ 1400 px, < 700 KB) in `Assets/Previews/2026-12-14_civic-blockout/`: front, side, rear,
  front_three_quarter, rear_three_quarter, top, side_reference_overlay.jpg.

**Problems**
- The first fender-flare try made the exact boolean drop the whole body (overlapping solids in one mesh); fixed with
  the boolean's self-intersection option.
- Still blockout-level: body sides are flat (no shoulder line), nose and tail are boxy in front/rear view, wing
  stands are straight (not swan-neck yet), no B-pillar trim, no antenna. Left for the detail step.
- No rear three-quarter photo (the file named so is a close-up).

**Next**
- Owner reviews the blockout and the scale approach. Then (only after approval): shape pass (shoulders, nose, tail),
  details, then separate paint meshes / Rim meshes per the shop rules, materials, export test.

## 2026-12-14 — BlenderGIS Get OSM fixed (User-Agent + Overpass server)
**Done** (owner approval, 2026-12-14)
- `BlenderGIS/core/settings.json`: User-Agent changed from a fake 2016 Firefox string to
  `car-game-map-pipeline/0.1 (BlenderGIS 2.2.14; Blender 5.3)`.
- BlenderGIS preferences: `https://overpass-api.de/api/interpreter` added to the Overpass server list and selected
  (the old default lz4.overpass-api.de doesn't answer). Saved with `save_userpref`; a fresh Blender reads it back.
- Originals of both files kept outside the repo. `Assets/PIPELINE.md` updated (re-apply after any reinstall).

**Tested**
- Get OSM (`importgis.osm_query`) exactly as installed, no test-time overrides: the log shows the new User-Agent
  and server, certificate checks on. Same ~245 m square on the Shibuya crossing, buildings + highways → operator
  FINISHED, 1,398-vertex / 791-face building mesh, 1,181-vertex road ways (same as the earlier test).
  Preview (data © OpenStreetMap contributors): `Assets/Previews/2026-12-14_getosm-fixed/shibuya-crossing-top.png`.

**Problems**
- overpass-api.de was at capacity: the first run and four retries (90 s apart) got HTTP 502; the fifth worked.
  That's the public server's load, not our setup (a bad User-Agent gets 406). Large city pulls should be split into
  small tiles, or use a downloaded extract (.osm.pbf) instead of live queries.

**Next**
- Plan the real Shibuya data pull (tile it, or use an extract), then the first car test.

## 2026-12-14 — Blender skills added (arjun988/blender-skills, MIT)
**Done**
- Cloned https://github.com/arjun988/blender-skills (commit 7b6c2b1, MIT) to a temp folder outside the repo, copied
  21 skills into `.claude/skills/` (vehicle-artist, hard-surface, blender-modeler, environment-artist,
  procedural-modeling, geometry-nodes, archviz, set-dressing, scene-assembly, vegetation-artist, neon-retrofuturism,
  materials, texture-workflow, uv-workflow, realistic-style, asset-optimization, lod-pipeline, collision-proxy,
  export-pipeline, qa-review, meshy-3d) plus the shared `references/` folder, unchanged. Temp clone deleted.
- Not copied: its `.mcp.json`, `CLAUDE.md`, `site/`. Our `roblox-*` skills untouched.
- `Assets/PIPELINE.md`: source, licence, "our NOTES.md rules win", and the MCP setup they use.

**Tested**
- All 22 folders present; Markdown files only (68 .md, nothing executable).
- Every `references/...` link in the copied files resolves.
- MCP check: the skills expect BlenderMCP by ahujasid (`execute_blender_code`, `get_scene_info`, a viewport
  screenshot). Already covered here: the `blender_mcp.py` 2.1 add-on (listening on 127.0.0.1:9876 in the open
  Blender) and the `blender` MCP server in Claude Code's user config (`uvx mcp-for-blender` 2.5.3, safe mode on;
  `claude mcp list` → Connected). That server has `execute_blender_code` and `get_scene_info`; the screenshot is
  `viewport_capture`. Nothing installed.

**Problems**
- Their `.mcp.json` would start a second server (`uvx blender-mcp`, the older package name) on the same port; not
  needed and not copied.
- `meshy-3d` needs a paid Meshy API key; not set up (would go in an environment variable, never the repo).
- Some skills mention related skills we didn't copy (blender-director, lighting, rendering, lookdev, prop-artist,
  unity/unreal-export, ...). Harmless: they're just "see also" names.
- The Blender MCP tools aren't loaded in this Claude session yet (a new session picks them up).

**Next**
- Owner decisions still open: BlenderGIS User-Agent/server fix (see the entry below).
- First car test with vehicle-artist + export-pipeline against `Assets/Cars/NOTES.md`.

## 2026-12-14 — Parts A + B: pipeline set up; HTTPS patch; branch and routine
**Done**
- **Part A (read-only):** inspected the repo, the place and the reference folder for a ~12,000 × 12,000-stud
  Neo-Shibuya map and real-shape, de-badged cars. Findings went into the docs below.
- **Part B (setup):**
  - Blender 5.3.0 is used by full path (not on PATH). glTF 2.0 and FBX exporters are enabled.
  - BlenderGIS 2.2.14 installed from the owner's `BlenderGIS-master.zip` and enabled. GDAL/pyproj not installed.
  - Three.js 0.187.0 via `npm install three` in `Assets/City/Generator/`, plus a tiny local server (127.0.0.1:5173,
    serves only its own folder) and a test page (12,000-stud grid, 40 neon placeholder towers).
  - Docs: `Assets/PIPELINE.md` (tools, paths, scale 1 stud ≈ 0.28 m, export settings to test, the
    "© OpenStreetMap contributors" credit rule), `Assets/Cars/NOTES.md` (A-Chassis body spec),
    `Assets/Cars/_Template/`, `Assets/City/Shibuya/NOTES.md`.
  - Big binaries are git-ignored (.blend, .fbx, .glb, textures, OSM/elevation data, node_modules).
- **This step (owner approval, 2026-12-14):**
  - **BlenderGIS HTTPS patch applied** to the installed add-on: removed the block in `__init__.py` (old lines
    131–134) that turned off certificate checks for all of Blender's Python. No other bypass is left in the add-on
    source (grep for `_create_unverified_context`, `CERT_NONE`, `verify=False`).
  - Branch `asset-pipeline` made from `main` (87c032e). Only `Assets/`, `.gitignore` and `CLAUDE.md` changed;
    `phase9-draft` is untouched (still cfea67b, no Assets files).
  - Routine set up: this log, `Assets/Previews/` (committed via a `.gitignore` exception), and an "Asset pipeline"
    section in `CLAUDE.md`.
  - `Assets/Cars/NOTES.md`: customization shop rules from `CarLook.luau` (separate paint meshes, a `Rim` mesh per
    wheel, the CarLook change needed at integration time; CarLook not changed).
  - `Assets/City/Shibuya/NOTES.md`: dealership plot requirements from `BuildCity`, `BuildDealerships`,
    `DealershipService`, `FloorService`, `ShopService` (110 × 120 plot, up to 4 floors = roof at 61 studs, customs
    shop at x 5..50, z 0..40).

**Tested**
- BlenderGIS: a fresh Blender loads it with no errors (58 operators, 10 UI classes); offline OSM import of a small
  hand-made file → a 45.8 × 45.0 × 30.0 m building, a road and georef keys.
- HTTPS with checks on, from Blender's Python: TLS 1.3 OK to tile.openstreetmap.org, overpass-api.de,
  nominatim.openstreetmap.org, portal.opentopography.org, server.arcgisonline.com, github.com.
- After the patch: `ssl._create_default_https_context` is the verifying default inside Blender with the add-on loaded.
- FreeImage DLL the add-on downloaded on first enable: SHA-256 matches a fresh download over verified HTTPS.
- Three.js test page: index 200, three.module.js 200, dotfile and encoded `..%2F` 403; headless Edge renders
  "three r187 · 1 frames · 482 triangles". Preview: `Assets/Previews/2026-12-14_parts-a-b/threejs-test-page.png`.
- `.gitignore`: preview PNGs are tracked; a .blend inside Previews and PNGs elsewhere in Assets stay ignored.
- **Real download through BlenderGIS with checks on:** the add-on's own "Get OSM" operator (`importgis.osm_query`),
  run in Blender (window mode, scripted), scene georeferenced on the Shibuya crossing (EPSG:3857), query area a
  ~245 m square, buildings + highways. Result: "Overpass query successful", operator FINISHED, 1,398-vertex /
  791-face building mesh (extruded), road ways (1,181 vertices). Top-down preview (data © OpenStreetMap
  contributors): `Assets/Previews/2026-12-14_overpass-test/shibuya-crossing-top.png`. Test only, no data saved.

**Problems**
- **Get OSM does not work out of the box** (not caused by the patch, TLS was fine both times):
  - overpass-api.de answers the add-on's built-in User-Agent (a fake 2016 Firefox string in
    `BlenderGIS/core/settings.json`) with **HTTP 406**. The test sent an honest one
    (`car-game-map-pipeline/0.1 (BlenderGIS 2.2.14; Blender 5.3)`) set at runtime in the test script.
  - The add-on's default server **lz4.overpass-api.de did not answer** (connection timeout); kumi.systems (listed
    mirror) returned an error page instead of data; openstreetmap.fr (listed) is plain http, so not tried. The test used the main
    https://overpass-api.de/api/interpreter, also set at runtime.
  - Fix proposed, waiting for the owner: change the User-Agent in `core/settings.json` and add the main server
    to BlenderGIS's Overpass server list in its preferences.
- overpass-api.de was at capacity (HTTP 502) for the first two retries (60 s apart); fine on the third.
- The FBX/glTF export settings in PIPELINE.md are not tested in Studio yet.

**Next**
- Owner: OpenTopography API key (goes in BlenderGIS preferences only).
- First real data pull for the Shibuya area and a top-down preview; first car test (import scale and wheel
  positions against the A-Chassis spec).

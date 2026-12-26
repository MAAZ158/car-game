# Ginmon: buildings for the premium district

Written by the owner's map Claude, 25 Dec 2026. The owner approved the style with his own picture (cream marble, bronze, glowing gold panels, red carpet, gold ginkgo trees). **He makes one picture per model; the picture decides the look, this list decides size, parts and limits.** Pictures stay in `_Inbox/`, not in git. One model per run.

## Style, the same for all
- Cream marble with fine grey veins, slim bronze edge at every floor, flat roofs with a bronze edge.
- Bronze panels with small irregular rounded holes, lit from behind: **one glowing texture on a flat panel, no modelled holes** (as `Deal_` panels; reuse that picture).
- Large warm lit windows with bronze frames. **Rooms behind the glass are real, with furniture** (owner's decision, 25 Dec 2026: "design inside, not just painted doors"). Command: `/building`, kit `_Building/building.py`, example `Gin_Flagship`.
- Warm light only: no neon colours, no plain white. No lettering, logos, brands or copies of real buildings.
- One shared `Gin_Sheet` for all (marble, bronze, windows by day and night, panels, dark bronze). Reuse `Deal_Sheet` parts where they fit.

## Models. Metres, front -Y (street), pivot foot in the middle of the footprint, flat foot

| # | Name | Wide x deep x high | Triangles at most | Used |
|---|---|---|---|---|
| 1 ✔ | `Gin_Flagship` | 16.80 x 15.68 x 20.7 | 8,000 | 18 |
| 2 ✔ | `Gin_Clock` | 22.40 x 22.40 x 17.9, tower to 33.6 | 10,000 | 1 |
| 3 ✔ | `Gin_PanelTower` | 12.32 x 12.32 x 26.9 | 5,000 | 34 |
| 4 ✔ | `Gin_Salon` | 14.00 x 10.08 x 17.4 | 4,500 | 77 |
| 5 ✔ | `Gin_Townhouse` | 8.40 x 10.08 x 17.4 | 3,500 | 57 |
| 6 ✔ | `Gin_Boutique` | 9.52 x 10.08 x 12.9 | 3,500 | 75 |
| 8 ✔ | `Gin_Department` | 36.40 x 19.60 x 22.4 | 10,000 | 2 |
| 9 ✔ | `Gin_Hotel` | 56.00 x 22.40 x 29.1 | 12,000 | 1 |
| 10 ✔ | `Gin_Theatre` | 36.40 x 25.20 x 16.8 | 8,000 | 1 |
| 11 ✔ | `Gin_Arcade` | **new use and size, 26 Dec:** glass roof over a street, cars drive through. Piece 11.76 wide x 11.20 long x 9.8 high, repeats along y, open at both ends, no floor. Two variants: **V1** with two columns at the front end only (y -5.6), **V2** (the last piece of the row) with four, one in every corner. Columns only at the outer edges (x at least 5.5 from the middle), none in between; arched roof and ring lamp as in the owner's picture, the lamp's lowest point at least 6.5 above the ground; free height under the roof at least 6.5. Glass as its own part `Glass`. Only the columns have collision | 900 | 8 |
| 12 ✔ | `Gin_Lamp` | 1.80 x 0.55 x 5.6, lanterns left and right (x), foot at most 0.45 wide | 250 | 166 |
| 13 ✔ | `Gin_Tree` | planter 2.0 x 2.0 x 0.7, gold ginkgo 6.5 high in all, crown at most 4.2 wide, lowest leaves 2.4 above the ground | 600 | 56 |
| 14 ✔ | `Gin_Fountain` | 6.0 across, 2.6 high | 900 | 2 |
| 15 ✔ | `Gin_Cafe` | 11.20 x 7.84 x 5.0, real furniture inside (`/building` rooms) | 3,000 | 1 |
| 16 ✔ | `Gin_Cafe_B` | 11.20 x 7.84 x 5.0, first design: glass on the front and +x, marble on the other side | 3,000 | 1 |

12 to 15 replace the old `Gin_Street` set, one picture each. Own parts: the gold leaves of `Gin_Tree` (`Leaves`), lanterns and light lines (`Lamps`, Neon 200, 120, 70), the water of `Gin_Fountain` (`Water`). 12 and 13 stand many times: keep them light. Collision: the pole and foot of 12, the planter and trunk of 13, box or precise; leaves none.


- The sizes are the largest footprint, awnings and steps included. **Nothing sticks out**: the buildings stand 1.4 studs apart.
- Buildings stand in rows, so the sides of 3 to 7 are plain marble. The backs stay simple: marble and a few windows.
- `Gin_Clock` stands on a corner: front -Y and the side **+x in Blender** look at a street (in Roblox that is the building's left, -X; checked before import).
- 1, 4, 5, 6: two variants where cheap (V2 with another window rhythm and a slightly darker stone). The height may differ by 1.5.

`Gin_Office` (number 7) is dropped: owner, 26 Dec 2026. Don't build it.

## Parts
`Body` (box collision), `Panels` (glowing texture `Deal_LightPanel`), `Rooms` (floor, walls and furniture, no collision, own glow map; a separate part so the map can leave it out far away), `Trim_Light` (Neon 200, 120, 70: warm lines).
The limits above are higher than at first because of the furniture: about half of every building is `Rooms`. All 285 buildings are at most about 1.3 million triangles; check that on the phone with one street before building all of them.

Red carpets, planters in rows and display cars are placed by the map script, not part of the models.

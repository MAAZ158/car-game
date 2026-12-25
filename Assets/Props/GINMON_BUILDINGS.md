# Ginmon: buildings for the premium district

Written by the owner's map Claude, 25 Dec 2026. The owner approved the style with his own picture (cream marble, bronze, glowing gold panels, red carpet, gold ginkgo trees). **He makes one picture per model; the picture decides the look, this list decides size, parts and limits.** Pictures stay in `_Inbox/`, not in git. One model per run.

## Style, the same for all
- Cream marble with fine grey veins, slim bronze edge at every floor, flat roofs with a bronze edge.
- Bronze panels with small irregular rounded holes, lit from behind: **one glowing texture on a flat panel, no modelled holes** (as `Deal_` panels; reuse that picture).
- Large warm lit windows with bronze frames. Rooms behind the glass are a picture on a flat plane, no furniture.
- Warm light only: no neon colours, no plain white. No lettering, logos, brands or copies of real buildings.
- One shared `Gin_Sheet` for all (marble, bronze, windows by day and night, panels, dark bronze). Reuse `Deal_Sheet` parts where they fit.

## Models. Metres, front -Y (street), pivot foot in the middle of the footprint, flat foot

| # | Name | Wide x deep x high | Triangles at most | Used |
|---|---|---|---|---|
| 1 | `Gin_Flagship` | 16.80 x 15.68 x 20.7 | 1,500 | 18 |
| 2 | `Gin_Clock` | 22.40 x 22.40 x 17.9, tower to 33.6 | 3,000 | 1 |
| 3 | `Gin_PanelTower` | 12.32 x 12.32 x 26.9 | 900 | 34 |
| 4 | `Gin_Salon` | 14.00 x 10.08 x 17.4 | 900 | 77 |
| 5 | `Gin_Townhouse` | 8.40 x 10.08 x 17.4 | 700 | 57 |
| 6 | `Gin_Boutique` | 9.52 x 10.08 x 12.9 | 700 | 75 |
| 7 | `Gin_Office` | 16.80 x 14.00 x 25.2 | 900 | 16 |
| 8 | `Gin_Department` | 36.40 x 19.60 x 22.4 | 2,500 | 2 |
| 9 | `Gin_Hotel` | 56.00 x 22.40 x 29.1 | 4,000 | 1 |
| 10 | `Gin_Theatre` | 36.40 x 25.20 x 16.8 | 3,000 | 1 |
| 11 | `Gin_Arcade` | piece 6.72 x 11.20 x 8.4, repeats along y, open at both ends | 500 | 10 |
| 12 | `Gin_Street` | variants: V1 double lamp 5.6 high; V2 marble planter 2.0 x 2.0 x 0.7 with a gold ginkgo, 6.5 high in all; V3 fountain 6.0 across, 2.6 high; V4 garden cafe 11.20 x 7.84 x 5.0 | 250 / 600 / 900 / 700 | 60 / 70 / 2 / 1 |

- The sizes are the largest footprint, awnings and steps included. **Nothing sticks out**: the buildings stand 1.4 studs apart.
- Buildings stand in rows, so the sides of 3 to 7 are plain marble. The backs stay simple: marble and a few windows.
- `Gin_Clock` stands on a corner: front -Y and the side **+x in Blender** look at a street (in Roblox that is the building's left, -X; checked before import).
- 1, 4, 5, 6: two variants where cheap (V2 with another window rhythm and a slightly darker stone). The height may differ by 1.5.

## Parts
`Body` (box collision; precise only for 9 to 11, V3 and V4), `Panels` (glowing texture), `Windows` and `Shop` (warm glow at night), `Trim_Light` (thin warm lines), `Lamps`. Neon material only for `Trim_Light` and `Lamps`, colour 200, 120, 70.

Red carpets, planters in rows and display cars are placed by the map script, not part of the models.

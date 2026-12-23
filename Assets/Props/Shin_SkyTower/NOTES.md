# Shin_SkyTower (Shinbaya no. 10)
Number 10 of `SHINBAYA_BUILDINGS.md`, the highest building of the city. Look approved by Maaz on 2026-12-24. Walls at the foot exactly 30.80 x 30.80 m (110 x 110 studs), 156.80 m (560 studs) high, 170.75 m (610 studs) with the needle; front -Y, pivot at the foot.

Our own mix of Maaz's pictures, not a copy of one real tower: square foot with shops and one glass storey, a lit shaft behind a steel net that opens again under the first deck, two round decks, a lit mast in steps.

| Part | Material | Collision | Triangles |
|---|---|---|---|
| `Body` | shared `Shinbaya_Sheet.png` (versions B, C) | Box | 4,424 |
| `Windows` | Neon (255, 214, 160) | none | 153 |
| `Shops` | Neon, dim (150, 98, 56) | none | 88 |
| `Neon_A` | Neon, white: the shaft | none | 382 |
| `Neon_B` | Neon, white: rings, deck edges, mast, line round the foot | none | 904 |

Total 5,951 of 6,000. Past the walls: sides 0.10, back 0.10, front 1.17 (above 5 m), up 13.95; checked in every build. The bars of the net have no inner faces: they are only seen from outside.

## Changing the lights
Nothing is coloured in the model. A script sets `Color` on two parts (both Neon), so any colour works at any time:
- `Neon_A`: the shaft (keep it a bit darker, it is the biggest lit surface)
- `Neon_B`: rings, deck edges, mast and the line round the foot

`Windows` and `Shops` stay warm. Colour sets used in the pictures (RGB):

| Set | Neon_A | Neon_B |
|---|---|---|
| Turquoise | 0, 158, 153 | 140, 255, 242 |
| Pink | 158, 64, 158 | 255, 184, 242 |
| Orange | 217, 61, 8 | 255, 158, 64 |
| Blue and white | 13, 56, 217 | 255, 255, 255 |
| Violet and cyan | 107, 26, 204 | 26, 242, 255 |
| Red | 191, 10, 20 | 255, 204, 158 |
| By day | 140, 148, 158 | 204, 214, 224 |

At night the server picks a random set every 2 to 3 minutes, and every player's game fades to it over 3 seconds. By day: the day set.

**At import, for the changing lights** (game code: `TowerLightService` and `TowerLightController`, branch `tower-lights`). Set the attributes first, then add the tag:

| Part | CollectionService tag | Attribute `Tower` (string) | Attribute `Zone` (string) |
|---|---|---|---|
| `Neon_A` | `TowerLight` | `SkyTower` | `A` |
| `Neon_B` | `TowerLight` | `SkyTower` | `B` |

- Do **not** tag these parts `NeonSign` or `StreetLight`, and give them no `NeonColor`: `LightingController` would recolour them too.
- `Windows` and `Shops` get none of this and keep their colour.
- The colours the game uses are in `Config.TowerLights`. If a set changes in the table above, change it there too.

**Code:** `build.py`, with wall helpers from `_ShinTowers/walls.py`. Not tested in Roblox or on a phone: the shaft is a very large Neon surface, so look at its brightness there first.

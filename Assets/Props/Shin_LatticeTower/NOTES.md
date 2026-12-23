# Shin_LatticeTower

Open steel lattice tower, a second Shinbaya landmark (the owner's own request; our own shape, no real name, no words). All four sides the
same; front -Y, pivot at the foot (middle between the feet). 36.40 x 36.40 x 114.80 m. Four tapering lattice legs on round concrete feet
(middles at x, y +-15.40); nothing but feet and legs below z 14.50 (asserted in `build.py`), so cars drive through between the legs.
Level truss z 14.6-17.2, big round deck z 38.5-48.0, middle tower with X bars and a lift shaft, small round deck z 74.5-81.0, top tower, stepped mast.

| Part | Material | Collision | Triangles |
|---|---|---|---|
| `Foot_1` .. `Foot_4` | own `Shin_LatticeTower_Sheet.png` (concrete, yellow-black stripes) | Hull | 48 each |
| `Body` | own sheet: decks, roofs, lift shaft, plate, lower mast, dark window bars | none | 764 |
| `Windows` | Neon (255, 214, 160) | none | 83 |
| `Beacon` | Neon red (255, 40, 40): mast tip, 4 lights on the small deck | none | 72 |
| `Neon_A` | Neon, white: leg corner beams, leg and truss bars | none | 2,236 |
| `Neon_B` | Neon, white: upper tower corner beams and bars, upper two mast steps | none | 1,062 |
| `Neon_C` | Neon, white: lines up the legs and the lift shaft, deck rings, mast rings | none | 770 |

Total 5,179 of 5,500. Each light part is one welded piece: bars end on the corner beam lines; hidden joins run inside the decks, the lift
shaft, one top-tower corner beam and the mast. The mast rings are flat discs that reach into the mast. Neon_C lines stand 4 cm in front of the beams.

## Changing the lights
Nothing is coloured in the model. A script sets `Color` on `Neon_A`, `Neon_B` and `Neon_C` (all Neon). `Windows` stays warm, `Beacon` red.

| Set | Neon_A | Neon_B | Neon_C |
|---|---|---|---|
| Violet and pink (as in the photo) | 107, 26, 204 | 255, 40, 130 | 60, 230, 255 |
| Classic red | 217, 45, 8 | 255, 90, 30 | 255, 235, 210 |
| Turquoise | 0, 130, 150 | 0, 220, 190 | 220, 255, 250 |
| Blue and white | 13, 56, 217 | 70, 140, 255 | 255, 255, 255 |
| Gold | 200, 90, 10 | 255, 170, 50 | 255, 240, 200 |
| Green | 0, 120, 50 | 90, 230, 80 | 230, 255, 200 |
| Cherry blossom | 200, 60, 130 | 255, 160, 205 | 255, 255, 255 |
| By day | 185, 60, 40 | 200, 75, 50 | 225, 225, 225 |

At night the server picks a random set every 2 to 3 minutes, and every player's game fades to it over 3 seconds. By day: the day set.

**At import, for the changing lights** (game code: `TowerLightService` and `TowerLightController`, branch `tower-lights`). Set the attributes first, then add the tag:

| Part | CollectionService tag | Attribute `Tower` (string) | Attribute `Zone` (string) |
|---|---|---|---|
| `Neon_A` | `TowerLight` | `LatticeTower` | `A` |
| `Neon_B` | `TowerLight` | `LatticeTower` | `B` |
| `Neon_C` | `TowerLight` | `LatticeTower` | `C` |

- Do **not** tag these parts `NeonSign` or `StreetLight`, and give them no `NeonColor`: `LightingController` would recolour them too.
- `Windows` and `Beacon` get none of this and keep their colour.
- The colours the game uses are in `Config.TowerLights`. If a set changes in the table above, change it there too.

- **Studio:** apply `Export/studio.json`. Needs flat ground of 130 x 130 studs; place still open (`ASK_BEFORE_IMPORT.md`).

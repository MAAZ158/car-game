# Shinbaya: the 11 building models

For the two people (and their Claude Code) who make the models. Written by the map Claude, 23 Dec 2026. Layout and look approved by the owner. **You make the buildings; the map script places them.**

Pictures: `Assets/Previews/2026-12-23_map-shinbaya-plan/` on branch `map-v2`. They show **sizes, places and light only**: the buildings in them are plain boxes, so don't copy their walls.

## 1. The look
A downtown of neon towers at night, like the busy centre of Tokyo. Dark walls, coloured light.
**Owner, 23 Dec: no big white light at street level.** Ground floors glow softly: warm orange and peach shop windows, now and then pink, turquoise or violet, some shutters closed. The bright parts are thin neon lines, signs and screens higher up.

## 2. The list
1 stud = 0.28 m. Width along the street × depth × height, **walls without signs**.

| # | Name | What | Metres | Studs | Max triangles | Used |
|---|---|---|---|---|---|---|
| 1 | `Shin_SlimShops` | Narrow shop building, 5 to 6 floors, signs stacked up one side | 7.28 × 10.64 × 20.16 | 26 × 38 × 72 | 900 | 578 |
| 2 | `Shin_NeonShops` | Shop building, 7 to 8 floors, a sign for every floor, small picture board | 9.52 × 12.88 × 28.00 | 34 × 46 × 100 | 1,300 | 329 |
| 3 | `Shin_NeonCorner` | Square corner building, signs on front **and** right side | 12.32 × 12.32 × 35.00 | 44 × 44 × 125 | 1,600 | 129 |
| 4 | `Shin_NeonTower` | Tower with a big picture screen near the top, neon lines on the edges | 17.92 × 17.92 × 78.40 | 64 × 64 × 280 | 2,200 | 52 |
| 5 | `Shin_ScreenBlock` | Wide building at the crossing, one giant screen over most of the front | 30.80 × 22.40 × 47.60 | 110 × 80 × 170 | 2,500 | 4 |
| 6 | `Shin_GlassTower` | Dark glass tower, light line up the middle and round the top | 22.40 × 22.40 × 106.40 | 80 × 80 × 380 | 2,500 | 28 |
| 7 | `Shin_Hotel` | Slim hotel, small regular windows, one tall upright sign | 12.88 × 12.88 × 42.00 | 46 × 46 × 150 | 1,300 | 101 |
| 8 | `Shin_Office` | Plain office block, rows of windows, little neon | 16.80 × 15.68 × 53.20 | 60 × 56 × 190 | 1,500 | 70 |
| 9 | `Shin_DepartmentStore` | Broad store, few windows, four tall picture panels | 36.40 × 23.52 × 33.60 | 130 × 84 × 120 | 2,500 | 3 |
| 10 | `Shin_SkyTower` | The landmark: highest building of the city, light rings all the way up | 30.80 × 30.80 × 156.80 | 110 × 110 × 560 | 6,000 | 1 |
| 11 | `Shin_Station` | Long low station hall, glass front, roof over the entrance | 72.80 × 26.88 × 17.92 | 260 × 96 × 64 | 6,000 | 1 |

## 3. Who makes what
Suggested split. **Wave 1 first:** these six are 1,120 of the 1,296 buildings and all that the test block at the crossing needs.

| | Owner | Friend |
|---|---|---|
| **Wave 1** | 1 `SlimShops`, 2 `NeonShops`, 3 `NeonCorner` | 4 `NeonTower`, 5 `ScreenBlock`, 6 `GlassTower` |
| **Wave 2** (after the phone test) | 7 `Hotel`, 8 `Office` | 9 `DepartmentStore`, 10 `SkyTower`, 11 `Station` |

`Shin_SlimShops` comes first of all, because it brings the shared texture sheet (section 5). The friend can plan his three meanwhile.

## 4. Fixed rules
- Branch `props`, the usual way: picture and `brief.txt` in `Assets/Props/_Inbox/<Name>/`, then `/prop plan`, then `/prop build`. Pull before you start and before you push, never force-push.
- **Front −Y.** `"pivot": "foot"`: middle of the walls at ground level. Only the walls touch z = 0. No foundation: the map script puts one under each building (the ground slopes by up to 1.6 m under a building).
- Shop floor: 4.2 m high. Other floors: 3.5 m.
- **Space:** neighbours stand 0.33 m apart, and cars drive close by.

  | Side | How far past the walls |
  |---|---|
  | Left and right | 0.12 m |
  | Back | 0.40 m |
  | Front, below 5 m | 0.30 m |
  | Front, above 5 m (hanging signs, screens) | 1.20 m |
  | Up (tanks, machines, signs on the roof) | 4.00 m, SkyTower mast 14 m |

- All four sides are seen: from the elevated ring, the courtyards and later from roads between the buildings. Back and sides may be simple, but never blank.
- Largest part: 2,048 studs a side and 20,000 triangles.
- **No readable words, logos, brands, copied signs, real people or known characters.** Signs and screens show invented shapes, colours and symbols.

## 5. Parts and light
| Part | What | Material | At night |
|---|---|---|---|
| `Body` | walls, roof, frames, dark windows, shutters, sign boxes | shared sheet | dark |
| `Windows` | about 4 of 10 windows on the upper floors; join neighbours into one strip to save triangles | Neon, soft warm white (255, 214, 160) | on |
| `Shops` | shop windows at street level | Neon, **dim** (150, 98, 56), so it looks warm, not white | on |
| `Neon_A` | first sign colour: edge lines, half of the signs | Neon, white in the model | on |
| `Neon_B` | second sign colour: the other signs | Neon, white in the model | on |
| `Screen` | only 4, 5, 9: the picture surfaces, flat, mapped 0 to 1 | own small picture sheet | on |

- The map script colours `Neon_A` and `Neon_B` differently for every building (pink, turquoise, yellow, violet, green, orange, blue). That way one model looks like many, so **put no colour into these two parts**.
- Collision: `Body` box, everything else none. The station: `Body` precise.
- **One shared texture sheet** for all 11, `Shinbaya_Sheet.png`, 1024 px, with normal and roughness: dark panels, concrete, tiles, brick, glass by day, metal, shutters, shop interiors, vents, roof. Three colour versions (`_A` cool grey, `_B` warm brown, `_C` dark blue). Same mesh, same UVs.
- No real lights in the models: the map script adds a few per street.

## 6. Done means
Factory check passed, look approved, FBX and `studio.json` exported, `NOTES.md` and a `CATALOG.md` row written, pushed to `props`. Preview pictures by day and at night.

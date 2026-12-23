# Docks: warehouse and quay crane dimensions

The owner makes both models himself. Scale: **1 stud = 0.28 m**. Model in metres, Z up, ground at z = 0.
**Fixed** = the spot on the map allows no more. **Suggested** = free to match the owner's pictures.

## 1. Warehouse (`Dock_Warehouse`)
Placed 23 Dec: 8 (3 drive-through + 5 closed). Spot: a row along the west side of Docks Road, 172 studs (48.16 m) from middle to middle.
**Front (-Y) faces Docks Road and the containers.** X = along the road. Pivot: middle of the walls at ground level.

| Fixed | Metres | Studs |
|---|---|---|
| Length along the road, at most | 36.40 | 130 |
| Depth, at most | 21.84 | 78 |
| Roof or gutters past the walls, at most, each side | 0.84 | 3 |
| Awning or ramp past the front, at most | 1.68 | 6 |
| Total height, at most (the ring road runs beside it at 75 studs) | 16.80 | 60 |

| Suggested | Metres | Studs |
|---|---|---|
| Wall height | 8.96 | 32 |
| Roof ridge height | 13.16 | 47 |
| Front loading doors, 3: width | 6.16 | 22 |
| Front loading doors: height | 5.04 | 18 |
| Distance between door middles | 10.64 | 38 |

**Drive-through version** (3 of the 9), same outside size:

| | Metres | Studs |
|---|---|---|
| Opening in both short ends, facing each other: width, at least | 7.84 | 28 |
| Opening: height, at least | 5.04 | 18 |
| Lane through the whole length, kept empty: width, at least | 7.84 | 28 |

Triangles: at most 2,500 each. Closed version: box collision. Drive-through: precise collision, flat floor at z = 0 or no floor.

## 2. Quay crane (`Quay_Crane`)
Spots: 2, at the water's edge, at Z 1600 and 1840. Cars drive between the legs.
**Front (-Y) is the water side, where the long arm reaches out.** X = along the quay. Pivot: middle between the four legs at ground level.

| Fixed | Metres | Studs |
|---|---|---|
| Front legs to back legs, middle to middle (Y) | 16.52 | 59 |
| Front leg middles at Y = - | 8.26 | 29.5 |
| Back leg middles at Y = + | 8.26 | 29.5 |
| Leg feet with wheels: size across (Y), at most | 2.80 | 10 |
| Leg feet with wheels: size along the quay (X), at most | 8.40 | 30 |
| Free height under every beam between the legs, at least | 12.60 | 45 |

| Suggested | Metres | Studs |
|---|---|---|
| Legs along the quay, middle to middle (X) | 7.28 | 26 |
| Leg thickness | 1.40 | 5 |
| Arm: underside above the ground | 26.88 | 96 |
| Arm: reach past the front leg middles, over the water | 30.80 | 110 |
| Arm: reach past the back leg middles | 8.40 | 30 |
| Arm: width | 5.04 | 18 |
| Top of the mast | 39.20 | 140 |
| Hook or container grab: lowest point above the ground, at least | 12.60 | 45 |

Triangles: at most 4,000. Collision: precise on legs and beams. Lamps and red warning lights as separate glowing parts.

## 3. For both
- No real company names or logos.
- Parts that glow (windows, lamps) are separate objects, so they can switch on at night.
- FBX export with textures, as with the other props on branch `props`.

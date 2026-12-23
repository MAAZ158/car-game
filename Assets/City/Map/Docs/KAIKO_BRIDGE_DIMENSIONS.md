# Kaiko Suspension Bridge: dimensions

Scale: **1 stud = 0.28 m**. Model in metres, Z up. All heights are above the water surface (z = 0).

- **Origin (0, 0, 0):** water surface, below the middle of the bridge.
- **X** = across the bridge. **Y** = along the bridge, +Y = north. The bridge is perfectly straight.
- **Fixed** = set by the map, must match exactly. **Suggested** = realistic for this span; may be adjusted to match your picture.

## 1. Overall (fixed)
| | Metres | Studs |
|---|---|---|
| Total length, shore to shore | 709.35 | 2533.4 |
| Main span, tower to tower | 354.68 | 1266.7 |
| Each side span, shore to tower | 177.34 | 633.3 |
| Tower centres at Y | ±177.34 | ±633.3 |
| Road width, kept completely clear | 22.40 | 80 |
| Road top, south end | 2.27 | 8.1 |
| Road top, highest point | 11.54 | 41.2 |
| Road top, north end | 3.98 | 14.2 |
| Seabed | -8.40 | -30 |

The road is a gentle arch, not flat. Follow the heights in section 6.

## 2. Deck (suggested)
| | Metres | Studs |
|---|---|---|
| Full deck width | 28.00 | 100 |
| Deck width between the tower legs, over 24 studs (6.72 m) of length | 23.52 | 84 |
| Deck depth, road top to underside | 2.24 | 8 |
| Side barrier: height | 0.84 | 3 |
| Side barrier: thickness, starting at the road edge (X = ±11.20 m) | 0.42 | 1.5 |
| Strip outside each barrier | 2.38 | 8.5 |
| Clear height above the water at the middle | 9.30 | 33.2 |

## 3. Towers: 2, identical (suggested)
| | Metres | Studs |
|---|---|---|
| Top | 49.00 | 175 |
| Foot, on the seabed | -8.40 | -30 |
| Total height | 57.40 | 205 |
| Leg: across the bridge | 2.52 | 9 |
| Leg: along the bridge | 3.92 | 14 |
| Leg centres, X = ± | 13.16 | 47 |
| Clear width between the legs | 23.80 | 85 |
| Outside width over both legs | 28.84 | 103 |
| Lower crossbeam, under the deck: top at | 5.88 | 21 |
| Middle crossbeam: underside at | 28.00 | 100 |
| Upper crossbeam: underside at | 44.80 | 160 |
| Every crossbeam: height | 2.80 | 10 |
| Every crossbeam: along the bridge | 2.80 | 10 |
| Footing, one per leg: across | 6.72 | 24 |
| Footing, one per leg: along | 8.40 | 30 |
| Footing: top at | 1.68 | 6 |

## 4. Main cables: 2 (suggested)
| | Metres | Studs |
|---|---|---|
| Cable centres, X = ± | 13.16 | 47 |
| Cable diameter | 0.70 | 2.5 |
| Height at the tower tops | 49.00 | 175 |
| Lowest point, at the middle of the bridge | 14.00 | 50 |
| Sag of the main span | 35.00 | 125 |
| South end of the cable | 3.39 | 12.1 |
| North end of the cable | 5.10 | 18.2 |

- Main span: `z = 14.00 + 35.00 × (Y / 177.34)²` in metres.
- The side spans hang slightly too. Use the heights in section 6.

## 5. Hangers (suggested)
| | Metres | Studs |
|---|---|---|
| Spacing along the bridge | 11.82 | 42.22 |
| Diameter | 0.22 | 0.8 |
| X = ± | 13.16 | 47 |

57 per side, 114 in total. Vertical, from the cable down to the deck edge. None at the towers. Exact heights are in section 7.

## 6. Heights along the bridge
21 joints, 20 equal deck pieces of **35.47 m** (126.67 studs). Each piece can be straight. The road heights are **fixed**, the cable heights are suggested.

| Joint | Y (m) | Road top (m) | Cable centre (m) | Cable above road (m) | From south end (studs) | Road top (studs) | Cable (studs) |
|---|---|---|---|---|---|---|---|
| 0 (south end) | -354.68 | 2.27 | 3.39 | 1.12 | 0.0 | 8.1 | 12.1 |
| 1 | -319.21 | 3.68 | 6.91 | 3.23 | 126.7 | 13.1 | 24.7 |
| 2 | -283.74 | 5.03 | 13.23 | 8.20 | 253.3 | 18.0 | 47.3 |
| 3 | -248.27 | 6.33 | 22.36 | 16.02 | 380.0 | 22.6 | 79.8 |
| 4 | -212.81 | 7.55 | 34.28 | 26.73 | 506.7 | 27.0 | 122.4 |
| 5 (south tower) | -177.34 | 8.64 | 49.00 | 40.36 | 633.3 | 30.9 | 175.0 |
| 6 | -141.87 | 9.56 | 36.40 | 26.84 | 760.0 | 34.2 | 130.0 |
| 7 | -106.40 | 10.36 | 26.60 | 16.24 | 886.7 | 37.0 | 95.0 |
| 8 | -70.94 | 10.93 | 19.60 | 8.67 | 1013.4 | 39.0 | 70.0 |
| 9 | -35.47 | 11.34 | 15.40 | 4.06 | 1140.0 | 40.5 | 55.0 |
| 10 (middle) | 0.00 | 11.51 | 14.00 | 2.49 | 1266.7 | 41.1 | 50.0 |
| 11 | 35.47 | 11.51 | 15.40 | 3.89 | 1393.4 | 41.1 | 55.0 |
| 12 | 70.94 | 11.29 | 19.60 | 8.31 | 1520.0 | 40.3 | 70.0 |
| 13 | 106.40 | 10.86 | 26.60 | 15.74 | 1646.7 | 38.8 | 95.0 |
| 14 | 141.87 | 10.25 | 36.40 | 26.15 | 1773.4 | 36.6 | 130.0 |
| 15 (north tower) | 177.34 | 9.49 | 49.00 | 39.51 | 1900.0 | 33.9 | 175.0 |
| 16 | 212.81 | 8.57 | 34.62 | 26.05 | 2026.7 | 30.6 | 123.6 |
| 17 | 248.27 | 7.55 | 23.04 | 15.49 | 2153.4 | 27.0 | 82.3 |
| 18 | 283.74 | 6.41 | 14.26 | 7.85 | 2280.1 | 22.9 | 50.9 |
| 19 | 319.21 | 5.19 | 8.28 | 3.08 | 2406.7 | 18.5 | 29.6 |
| 20 (north end) | 354.68 | 3.98 | 5.10 | 1.12 | 2533.4 | 14.2 | 18.2 |

## 7. Hangers one by one
| No. | Y (m) | Road top (m) | Cable centre (m) | Cable above road (m) |
|---|---|---|---|---|
| 1 | -342.85 | 2.74 | 4.25 | 1.51 |
| 2 | -331.03 | 3.21 | 5.43 | 2.22 |
| 3 | -319.21 | 3.68 | 6.91 | 3.23 |
| 4 | -307.39 | 4.12 | 8.71 | 4.59 |
| 5 | -295.56 | 4.59 | 10.81 | 6.22 |
| 6 | -283.74 | 5.03 | 13.23 | 8.20 |
| 7 | -271.92 | 5.48 | 15.96 | 10.49 |
| 8 | -260.10 | 5.92 | 19.00 | 13.09 |
| 9 | -248.27 | 6.33 | 22.36 | 16.02 |
| 10 | -236.45 | 6.75 | 26.02 | 19.27 |
| 11 | -224.63 | 7.16 | 29.99 | 22.83 |
| 12 | -212.81 | 7.55 | 34.28 | 26.73 |
| 13 | -200.98 | 7.93 | 38.87 | 30.95 |
| 14 | -189.16 | 8.30 | 43.78 | 35.48 |
| 16 | -165.52 | 8.97 | 44.49 | 35.51 |
| 17 | -153.69 | 9.27 | 40.29 | 31.02 |
| 18 | -141.87 | 9.56 | 36.40 | 26.84 |
| 19 | -130.05 | 9.86 | 32.82 | 22.96 |
| 20 | -118.23 | 10.11 | 29.56 | 19.45 |
| 21 | -106.40 | 10.36 | 26.60 | 16.24 |
| 22 | -94.58 | 10.58 | 23.96 | 13.38 |
| 23 | -82.76 | 10.76 | 21.62 | 10.87 |
| 24 | -70.94 | 10.93 | 19.60 | 8.67 |
| 25 | -59.11 | 11.08 | 17.89 | 6.81 |
| 26 | -47.29 | 11.23 | 16.49 | 5.26 |
| 27 | -35.47 | 11.34 | 15.40 | 4.06 |
| 28 | -23.65 | 11.42 | 14.62 | 3.21 |
| 29 | -11.82 | 11.48 | 14.16 | 2.68 |
| 30 | 0.00 | 11.51 | 14.00 | 2.49 |
| 31 | 11.82 | 11.54 | 14.16 | 2.62 |
| 32 | 23.65 | 11.54 | 14.62 | 3.09 |
| 33 | 35.47 | 11.51 | 15.40 | 3.89 |
| 34 | 47.29 | 11.45 | 16.49 | 5.04 |
| 35 | 59.11 | 11.39 | 17.89 | 6.50 |
| 36 | 70.94 | 11.29 | 19.60 | 8.31 |
| 37 | 82.76 | 11.16 | 21.62 | 10.46 |
| 38 | 94.58 | 11.03 | 23.96 | 12.93 |
| 39 | 106.40 | 10.86 | 26.60 | 15.74 |
| 40 | 118.23 | 10.68 | 29.56 | 18.88 |
| 41 | 130.05 | 10.47 | 32.82 | 22.35 |
| 42 | 141.87 | 10.25 | 36.40 | 26.15 |
| 43 | 153.69 | 10.03 | 40.29 | 30.26 |
| 44 | 165.52 | 9.76 | 44.49 | 34.73 |
| 46 | 189.16 | 9.20 | 43.90 | 34.70 |
| 47 | 200.98 | 8.90 | 39.10 | 30.20 |
| 48 | 212.81 | 8.57 | 34.62 | 26.05 |
| 49 | 224.63 | 8.23 | 30.45 | 22.22 |
| 50 | 236.45 | 7.89 | 26.59 | 18.70 |
| 51 | 248.27 | 7.55 | 23.04 | 15.49 |
| 52 | 260.10 | 7.18 | 19.80 | 12.62 |
| 53 | 271.92 | 6.78 | 16.87 | 10.09 |
| 54 | 283.74 | 6.41 | 14.26 | 7.85 |
| 55 | 295.56 | 6.01 | 11.95 | 5.94 |
| 56 | 307.39 | 5.61 | 9.96 | 4.35 |
| 57 | 319.21 | 5.19 | 8.28 | 3.08 |
| 58 | 331.03 | 4.80 | 6.91 | 2.11 |
| 59 | 342.85 | 4.39 | 5.85 | 1.45 |

## 8. Shore ends
| | Metres | Studs |
|---|---|---|
| Abutment: across | 28.00 | 100 |
| Abutment: along, inward from each end | 8.40 | 30 |
| Abutment: from the seabed up to the deck underside, south | -8.40 to 0.03 | -30 to 0.1 |
| Abutment: from the seabed up to the deck underside, north | -8.40 to 1.74 | -30 to 6.2 |
| Road that joins at both ends: width | 22.40 | 80 |

## 9. Roblox size limits
- No single piece longer than **573 m** (2,048 studs). The whole bridge is longer, so it must be in pieces.
- Under **20,000 triangles** per object.

## 10. Place in the map
- Origin in Studio: X = 4433.3, Y = 0, Z = 1425.0. North is −Z.
- South end Z = 2691.7, north end Z = 158.3.

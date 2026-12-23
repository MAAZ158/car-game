# Cargo_Ship

Container ship for the docks after Maaz's pictures: light blue hull, red bottom, yellow crane with two arms, white bridge tower.

- **Size:** 420 long x 86 wide (109 at the crane arms) x 184 high in studs, front (bow) -Y. **Triangles:** 5,531 of 8,000.
- **Spot (from map data, not tried in Studio):** between two piers, along the quay. The piers are 554 studs apart (middle to middle), 506 clear, so about 43 free at each end. The water (surface Y 0, bed Y -30) starts at x 3958. Middle of the ship:

| Between | x | z |
|---|---|---|
| Pier 1 and 2 | 4012 | 643 |
| Pier 2 and 3 | 4012 | 1197 |
| Pier 3 and 4 | 4012 | 1751 |

- **Height:** pivot is the bottom of the keel. Put it at Y -9, so a band of red shows above the water. The deck is then about 25 studs above the quay. One crane arm reaches slightly over the quay, more than 100 studs up.
- **Parts:** `Body` and `Containers` (precise: players can stand on the deck and the containers), `Lights` (warm Neon), `Beacons` (red Neon, warning lights). No stairs or gangway: it is scenery for now.
- **Night:** for the day/night switch tag `Lights` and `Beacons` `StreetLight` and set the Color3 attribute `NeonColor` (255, 219, 158 and 255, 31, 20).
- **Real lights:** not in the model. The night previews show all 22: PointLight, colour 255, 209, 140, Range 60, shadows off, in small invisible parts without collision, tagged `StreetLight` without `NeonColor`. Metres from the middle of the ship (x to the side, y towards the stern, height above the keel; divide by 0.28 for studs):

| Light | x | y | Height |
|---|---|---|---|
| 4 over the containers round the crane | -6 and 6 | -26.9 and -5.9 | 24 |
| 2 at the foremast | 0 | -49.1 / -41.1 | 20 / 23 |
| 2 in front of the bridge tower | -6 and 6 | 22.9 | 24 |
| 1 behind the tower | 0 | 47.3 | 23 |
| 10 along the hull, over water and quay | -18 and 18 | -43.6, -19.4, 8.5, 36.4, 57.0 | 10 |
| 2 under the crane arms | -7 and 7 | -30.9 | 35 |
| 1 at the crane top | 0 | -12.9 | 43 |

- **For phones:** test one ship with all 22 first. If it is heavy, take out the 5 on the sea side, then the 3 at the crane.
- No names or logos on the ship and containers.
- Not tested in Roblox yet (scale, collision, glow, real lights).
- **Before importing:** ask the open questions in `Assets/Props/ASK_BEFORE_IMPORT.md`.

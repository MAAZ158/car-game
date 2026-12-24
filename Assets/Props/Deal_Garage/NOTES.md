# Deal_Garage

Modern garage beside every dealership (`brief.txt`, `DEALERSHIP_GARAGE.md`), one design for all 36 plots. 8.96 x 8.68 x 4.28 m
(32.0 x 31.0 x 15.3 studs), origin in the middle, front -Y, pivot at the foot. Open front (|x| < 4.03, up to z 3.15), ceiling at 3.30.
Own sheet `Deal_Garage_Sheet.png` (1024 px, normal and roughness), patterns in metres, never stretched.

- **Sides, seen from the street:** the **glass room is on the left (-x)**, x -4.03..-2.30, from the back wall to y -2.4; the folded gate
  stands in front of it, left of x -2.15. The **workbench is on the right (+x)**: four cupboards x 3.22..4.03, y -3.6..3.6.
- **Free lane for the car:** nothing between z 0.03 and 3.10 inside x -2.10..3.20, y -4.34..2.50 (asserted in `build.py`); the opening
  is empty too. The floor is only 0.02 high, flush with the opening.
- **Outside:** lighter blue-grey concrete in three rows (to 1.0, to 3.15, band), nearly black joints 0.04 wide on all four sides, uprights
  every 2.9 to 3.0 m; the band stands 0.05 in front of the piers; thin black roof edge; a bronze wall lamp with two glowing bars on each pier.
- **Inside:** dark wood ceiling with two rows of four spots and light lines along both sides; back door of 14 bronze slats with a light line
  above it; light wood and two lit shelves over the bench; glass room with lighter warm wood, two upright light lines and a low seat.

| Part | Material | Collision | Triangles |
|---|---|---|---|
| `Body` | sheet: concrete walls, piers, band, roof (closed boxes, no floor) | Precise | 258 |
| `Bench` | sheet: four plain dark cupboard doors, pale top | Box | 154 |
| `Interior` | sheet: floor, ceiling, wood, shelves, door slats, seat | none | 408 |
| `Metal` | sheet: glass room frame, gate, lamp frames, door frame, opening trim, roof edge, spot frames | none | 1,836 |
| `Glass` | `Deal_Garage_Glass.png`, clear warm grey | Box | 24 |
| `Lamps` | Neon 200, 120, 70, one PointLight (range 26, brightness 0.5) | none | 128 |
| `Details` | sheet: nine boxes, canisters and books | none | 173 |

Total 2,981 of 4,500. All glowing pieces are joined by thin hidden slivers above the ceiling and inside the walls.
**Studio:** apply `Export/studio.json`. Metal is the largest part because gate and glass-room rails are cut at every bar so the pieces join.

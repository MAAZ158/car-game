# Shogin (Street, an additional car: it replaces nothing)

Built 2026-12-23 by `_Pipeline/process_car.py build Shogin` from a Meshy model. All positions are in `car.json`. Upload `Export/`.

- 38 parts, 31,881 triangles (limit 32,000). Two doors (`Door_FL`, `Door_FR`) and a normal boot lid (`Tailgate`), hinged below the rear window.
- The side mirrors are body colour and part of `Door_FL` and `Door_FR`: painted and turned with the door, nothing extra to do.
- Origins sit on the hinges. Doors and boot lid clip nothing when open; on the way they brush the body slightly.
- Width: 6.85 studs for the body (limit 7.2), 7.59 with mirrors (limit 7.6).
- Interior black, rims dark metal by default, number plate blank black.

## For the integration
- It needs its own new entry in the Street list; no existing car is removed.
- **The shop colours:** `Body_Paint`, `Door_FL`, `Door_FR`, `Tailgate` and the four `Rim_*`.
- Each of the four painted body parts gets a `SurfaceAppearance` with `AlphaMode = Overlay` and its own map. Their `TextureID` must be empty.
- `Chrome` is the grille surround and the four exhaust tips: bright metal, never painted.
- `behind_rim`: brake discs and calipers are dark, and the inside of each rim belongs to `Tyre_*`. The shop's rim colour reaches only the spokes and the outer lip.
- `ReverseL/R` are the clear upper parts of the taillights. The fog lamps belong to `HeadlightL/R`.

## Known flaws, left for Phase 12
- Fog lamp openings: light patches inside.
- Wheel arches: rough edges.
- Wipers: blue specks (body colour) next to them.
- Boot lid: small notches at the lower corners.
- Doors: the sill line is wavy.

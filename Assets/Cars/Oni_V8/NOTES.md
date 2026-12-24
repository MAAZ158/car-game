# Oni_V8 (Super, an additional car: it replaces nothing)

In-game name: "Oni V8". Built 2026-12-24 by `_Pipeline/process_car.py build Oni_V8` from a Meshy model. All positions are in `car.json`. Upload `Export/`.

- 39 parts, 31,730 triangles (limit 32,000). Two doors (`Door_FL`, `Door_FR`) and a glass hatch (`Tailgate`): rear window, deck and spoiler open as one piece, hinged at the roof.
- All door and hatch lines were set by hand: `propose` found no front door line, so there is no check sheet.
- The side mirrors are body colour and part of `Door_FL` and `Door_FR`: painted and turned with the door, nothing extra to do.
- Origins sit on the hinges. Doors and hatch clip nothing when open.
- Width: 6.81 studs for the body (limit 7.2), 7.56 with mirrors (limit 7.6). The car was narrowed to fit.
- The wheels stick out about 0.1 stud on each side. The owner accepts that.
- The black shapes on the rear fenders are air vents. Keep them.
- The black rear panel is new geometry (`rebuild.panel`). Seats black, rims dark metal by default, number plate blank.

## For the integration
- It needs its own new entry in the Super list; no existing car is removed.
- **The shop colours:** `Body_Paint`, `Door_FL`, `Door_FR`, `Tailgate` and the four `Rim_*`. The roof is body colour.
- Each of the four painted body parts gets a `SurfaceAppearance` with `AlphaMode = Overlay` and its own map. Their `TextureID` must be empty.
- `Chrome` is the four exhaust tips: bright metal, never painted.
- `behind_rim`: brake discs and calipers are dark, and the inside of each rim belongs to `Tyre_*`. The shop's rim colour reaches only the spokes and the outer lip.
- `ReverseL/R` are the clear upper parts of the inner taillights.

## Known flaws, left for Phase 12
- Fender vents: rough.
- Side windows: a blue piece (body colour) near the mirrors.
- Doors: jagged gap at the handles and the window line; a dark dot on the left door.
- Rear panel: a fold and a small gap at the lower right.
- Bonnet vent crumpled, grille uneven.
- Windscreen: faint wiper traces.

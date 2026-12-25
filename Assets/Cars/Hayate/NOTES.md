# Hayate (Sport, an additional car: it replaces nothing)

In-game name: "Hayate". Built 2026-12-25 by `_Pipeline/process_car.py build Hayate` from a Meshy model. All positions are in `car.json`. Upload `Export/`.

- 40 parts, 31,942 triangles (limit 32,000). Two doors (`Door_FL`, `Door_FR`) and a glass hatch (`Tailgate`): rear window, deck and the middle of the spoiler open as one piece, hinged at the roof. The outer spoiler ends stay on the body.
- All lines were set by hand: `propose` stopped because the wheels are fused to the body, so there is no check sheet.
- The side mirrors are body colour and part of `Door_FL` and `Door_FR`: painted and turned with the door, nothing extra to do.
- Origins sit on the hinges. Doors and hatch clip nothing when open; the front top corners of the doors brush the body while they open.
- Width: 6.71 studs for the body (limit 7.2), 7.55 with mirrors (limit 7.6). The car was narrowed to fit.
- New geometry in place of Meshy's, the right side mirrored: headlights, taillights with the red bar, grille slats, floors of the intakes, cowl under the windscreen, spoiler, diffuser with fins, exhaust tips, reflectors, front arch linings, door handles, quarter windows with their frame and the side intake slots (`modelled` in `car.json`).
- Roof, rear window, deck and fender tops are two new smooth surfaces, the same left and right (`sheets` in `car.json`). The door handles are part of `Door_FL_Trim` and `Door_FR_Trim`. The rims are `split_5spoke` from the library.
- All branding is gone, the number plate is blank and dark.

## For the integration
- **The shop colours:** `Body_Paint`, `Door_FL`, `Door_FR`, `Tailgate` and the four `Rim_*`. Roof and spoiler are always black. Rims are dark and calipers red by default.
- Each of the four painted body parts gets a `SurfaceAppearance` with `AlphaMode = Overlay` and its own map. Their `TextureID` must be empty.
- `Chrome` is the four exhaust tips: bright metal, never painted. `Trim_Gloss` is the two red rear reflectors: glossy, they do not glow.
- `HeadlightL/R` are the six lamps and the light strip of each side. The amber corner belongs to `Light_HousingL/R` and must not glow.
- `TaillightL/R` are the red frames with the bar between them, `ReverseL/R` the clear lights inside.

## Known flaws, left for Phase 12
- Windscreen pillars: small dark flecks along the edge to the windscreen, mostly on the left side and at the front corner of the roof.
- Doors: the front top corners brush the body between about 7 and 18 degrees while they open. Fully open they touch nothing.
- Fender tops: a soft crease where the new surface meets the side of the car.
- Outer front intakes: the inner edge is slightly ragged.
- Small blue flecks inside the cabin, seen through the side windows.
- The tyres stick out a little past the body.
- Not tested in Roblox yet.

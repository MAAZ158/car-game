# Kurotora (Super, an additional car: it replaces nothing)

In-game name: "Kurotora". Built from a Meshy model with `_Pipeline/process_car.py build Kurotora`. All positions are in `car.json`. Upload `Export/`.

- 39 parts, about 31,900 triangles (limit 32,000). Two doors (`Door_FL`, `Door_FR`) and the engine cover (`Tailgate`) with the wing, hinged below the rear window.
- All lines were measured from the model by hand (fused wheels), so there is no check sheet.
- Width: 7.02 studs for the body (limit 7.2), 7.24 with mirrors (limit 7.6). Length 16.8.
- The side mirrors are body colour and part of the doors. No indicators.
- New geometry in place of Meshy's: headlights, all grilles with their honeycomb, slots beside the intakes, taillights, blank number plate, diffuser with fins, exhaust frames, wing, black cowl under the windscreen, front lip, side blades, black panels behind the door windows, door windows with their frame and bar, inner edges of the wheel arches. The rims are `split_5spoke` from the library.
- All branding is gone, the number plate is blank and dark.

## For the integration
- **The shop colours:** `Body_Paint`, `Door_FL`, `Door_FR`, `Tailgate` and the four `Rim_*`. The wing, side blades, sills and bumper trims stay black in every colour.
- `Body_Paint`, `Door_FL`, `Door_FR` and `Tailgate` each get a `SurfaceAppearance` with `AlphaMode = Overlay` and their own map. Their `TextureID` must be empty.
- `Chrome` is the two exhaust tips: bright metal, never painted. `Trim_Gloss` is the dark red glass of the taillights: glossy, it does not glow.
- `HeadlightL/R` are the white light lines, `TaillightL/R` the bright red shapes, `ReverseL/R` the clear strips under them.
- The wing belongs to `Tailgate_Trim`.

## Known flaws, left for Phase 12
- Small loose corners behind the sills, seen only straight from the side.
- Tiny blue slivers at the inner edge of the bumper intakes.
- A thin light line under the left foot of the wing.
- A tiny gap at the lower front corner of the doors, and a small pinched corner where the door meets the top of the side blade.
- The left door's trim briefly brushes the body at about 7 degrees while the door opens; fully open it touches nothing.
- Not tested in Roblox yet.

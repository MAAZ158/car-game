# Kurokami (Super, an additional car: it replaces nothing)

In-game name: "Kurokami". Built from a Meshy model with `_Pipeline/process_car.py build Kurokami`. All positions are in `car.json`. Upload `Export/`.

- 38 parts, about 31,000 triangles (limit 32,000). Two doors (`Door_FL`, `Door_FR`) and a body-colour engine cover (`Tailgate`), hinged at the roof.
- The roof is closed and black, as in the model.
- All lines were measured from the model by hand (fused wheels), so there is no check sheet.
- Width: 7.04 studs for the body (limit 7.2), 7.53 with mirrors (limit 7.6). The mirrors were pulled in a little.
- The side mirrors are body colour and part of the doors.
- `facets` keeps the creases between the flat panels sharp.
- New geometry in place of Meshy's: headlights with the Y-shaped light, front intakes with nets, the whole rear end (taillights, grilles, plate panel, bumper band, exhaust, diffuser) and the engine windows. The rims are `y_spoke` from the library.
- A black wall behind the seats closes the cabin. All branding is gone, the number plate is blank and dark.

## For the integration
- **The shop colours:** `Body_Paint`, `Door_FL`, `Door_FR`, `Tailgate` and the four `Rim_*`. The cab and roof stay black in every colour.
- `Body_Paint`, `Door_FL`, `Door_FR` and `Tailgate` each get a `SurfaceAppearance` with `AlphaMode = Overlay` and their own map. Their `TextureID` must be empty.
- `Trim_Gloss` is the exhaust: bright metal, never painted, it does not glow.
- `HeadlightL/R` are the Y-shaped light strips, `TaillightL/R` the red Y shapes, `ReverseL/R` the clear patches beside them.

## Known flaws, left for Phase 12
- The engine windows are closed dark panes with braces; the real car shows its engine.
- The vents on the rear haunches have slightly rough edges.
- Soft reflections on the bonnet, where the real car has creases.
- The doors and the engine cover brush the black frame during the first degrees of opening (black on black); fully open they touch nothing.
- Tiny blue flecks at the rear edge of the side windows, seen from the front.
- Not tested in Roblox yet.

## Idea for later
- Doors that open upwards, like on the real car.

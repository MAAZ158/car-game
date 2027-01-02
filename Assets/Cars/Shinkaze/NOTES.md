# Shinkaze (build label Street, an additional car: it replaces nothing)

In-game name: "Shinkaze". Built from a Meshy model with `_Pipeline/process_car.py build Shinkaze`. All positions are in `car.json`. Upload `Export/`.

- Four doors (`Door_FL`, `Door_FR`, `Door_RL`, `Door_RR`) and the boot lid (`Tailgate`), hinged at the rear window. The big wing is part of the boot lid and opens with it.
- 44 parts, 35,374 triangles. Own limit 36,000 (`triangle_limit`): four doors, and the round boot lid and bumpers showed dents with fewer.
- No `facets` setting here: it is for angular cars and made this round body look dented.
- Most of the body is Meshy's own shape: bumpers, sills, bonnet, wing and roof.
- New geometry (`modelled` in `car.json`): 14-spoke rims and tyres, headlights with three lamps, grille net, intercooler, nets in the bumper and the bonnet vent, windscreen cowl and wipers, all side windows, door handles, taillights with two round red lamps, reflectors, exhaust, blank plate, eight small fins at the rear edge of the roof, wheel arch liners, front lip and the strip with the two slots under the grille (both even left and right).
- All lines were measured from the model by hand, so there is no check sheet.
- Width: 7.14 studs, 7.55 with the mirrors (pulled in a little). Height 5.36, one of the tallest cars.

## For the integration
- The owner's numbers: 145 km/h, 0 to 100 in 5.8 s, handling 8, braking 7, drift 6.
- **The shop colours:** `Body_Paint`, the four `Door_*`, `Tailgate` and the four `Rim_*`. Suggested default colour: graphite grey (70, 74, 84).
- `Body_Paint`, the four `Door_*` and `Tailgate` each get a `SurfaceAppearance` with `AlphaMode = Overlay` and their own map. Their `TextureID` must be empty.
- Extra part with `Trim_Color`: `Trim_Gloss` (exhaust pipe, reflectors, clear strip and rings in the taillights).
- `ReverseL/R` are the small round white lamps in the taillights.
- No indicators: the orange parts of the real lamps are clear, and the small ones on the front wings are gone.

## Known flaws, left for Phase 12
- The doors' and the boot lid's trim brush the body while opening. Fully open they touch nothing.
- Small see-through gap in the right rear corner of the open boot.
- A few ends of the net in the bonnet vent reach the edge.
- Seen straight from the side, the wheel arch liners show as a grey rim.
- Tiny mark on the bonnet where a washer jet was.
- Shared black seats and dash, not the real cabin.

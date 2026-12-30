# Rengoku V12 (Hyper, an additional car: it replaces nothing)

In-game name: "Rengoku V12". Built from a Meshy model with `_Pipeline/process_car.py build Rengoku_V12`. All positions are in `car.json`. Upload `Export/`.

- Closed roof, two doors (`Door_FL`, `Door_FR`) and the black engine cover (`Tailgate`), hinged at the roof end. The tail with its spoiler lip stays on the body.
- 38 parts, 31,421 triangles.
- Most of the body is Meshy's own shape, bumpers, intakes and diffuser included. The new settings `hidden` and `paint.exact` made that possible.
- New geometry (`modelled` in `car.json`): rims and tyres, Y light strips, headlights, radiators, front mouth, windscreen cowl, door windows, engine cover with louvres and the engine, hexagon exhausts, taillights, blank plate, fins on the rear bumper, sill edges, back walls of the front mouth and the side intakes.
- All lines were measured from the model by hand, so there is no check sheet.
- Width: 7.12 studs, 7.57 with the mirrors (pulled in a little). Height 4.03.

## For the integration
- **The shop colours:** `Body_Paint`, `Door_FL`, `Door_FR` and the four `Rim_*`. `Tailgate` and `Tailgate_Trim` stay black in every shop colour. Suggested default colour: orange (230, 92, 13).
- `Body_Paint`, `Door_FL`, `Door_FR` and `Tailgate` each get a `SurfaceAppearance` with `AlphaMode = Overlay` and their own map. Their `TextureID` must be empty.
- Extra part with `Trim_Color`: `Trim_Gloss` (exhaust pipes, reflectors, third brake light).
- `ReverseL/R` are the two small white strips in the rear bumper.
- A loose leftover on the inside of the front left tyre hung 0.07 studs below the road. It was shrunk and hidden under the bonnet in `Export/Rengoku_V12.fbx` (30 Dec), the rest is unchanged. A rebuild brings it back.
- The real car's doors open upwards.

## Known flaws, left for Phase 12
- The doors' and the engine cover's trim brush the body while opening. Fully open they touch nothing.
- The honeycomb beside the number plate is only a few cells wide.
- Small splinter in the slot above each taillight, tiny see-through corner low in the side intakes.
- Shared black seats and dash, not the real cabin.
- Tiny black speck on the lower lip of the front intake on the car's left.
- Ragged inner end on the right rear reflector.
- The black sill edges end in a square block just before the rear wheels.
- Pinhead-sized light spot in the front mouth.
- Body colour in the upper part of the side intakes.
- Uneven glass edge at the front of the side window.

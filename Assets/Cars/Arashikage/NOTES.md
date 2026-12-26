# Arashikage (Super, an additional car: it replaces nothing)

In-game name: "Arashikage". Built from a Meshy model with `_Pipeline/process_car.py build Arashikage`. All positions are in `car.json`. Upload `Export/`.

- 39 parts, about 31,300 triangles (limit 32,000). Two doors (`Door_FL`, `Door_FR`) and the engine cover (`Tailgate`) with the ducktail and the big rear wing, hinged below the rear window.
- All lines were measured from the model by hand (fused wheels), so there is no check sheet.
- Width: 7.06 studs for the body (limit 7.2), 7.40 with mirrors (limit 7.6). Length 16.6 with the wing.
- The side mirrors are body colour and part of the doors.
- New geometry in place of Meshy's: headlights, bonnet vents, net in the front grille, light bar, the whole rear bumper (plate, reflectors, blades, diffuser, exhaust), ribs on the engine cover, ducktail, rear wing, small roof fins, blades at the wheels. The rims are `ten_spoke` from the library.
- The ducktail is a new piece in the shop's colour: `modelled.replace` with `Tailgate`. This works because the top edge of `Tailgate_Overlay.png` is empty.
- All branding and the side stripe are gone, the number plate is blank and dark.

## For the integration
- **The shop colours:** `Body_Paint`, `Door_FL`, `Door_FR`, `Tailgate` and the four `Rim_*`. The wing and the bumpers stay black in every colour.
- `Body_Paint`, `Door_FL`, `Door_FR` and `Tailgate` each get a `SurfaceAppearance` with `AlphaMode = Overlay` and their own map. Their `TextureID` must be empty.
- `Chrome` is the two exhaust tips: bright metal, never painted. `Trim_Gloss` is the two red reflectors: glossy, they do not glow.
- `HeadlightL/R` are the four round lamps and the daytime strip in the bumper, `TaillightL/R` the red light bar, `ReverseL/R` the clear strips under it.
- The wing belongs to `Tailgate_Trim` and is the highest point of the car, above the roof.

## Known flaws, left for Phase 12
- Tiny spikes at two corners of the bonnet vents.
- The outer tips of the bonnet vents are slightly uneven, and a little blue shows inside the right vent from the front left.
- A slightly rough edge between the rear wheel and the rear bumper, and a tiny blue bit low ahead of the front wheels.
- The front bumper's panel line is a little thicker at its outer end.
- A small dark notch near the outer ends of the red light bar.
- Small blue bits inside, seen through the rear side windows.
- Not tested in Roblox yet.

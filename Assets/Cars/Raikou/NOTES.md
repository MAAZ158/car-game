# Raikou (Sport, replaces the Kestrel GT placeholder)

Built 2026-12-23 by `_Pipeline/process_car.py build Raikou` from a Meshy model. All positions are in `car.json`. Upload `Export/`.

- 38 parts, 30,663 triangles (limit 32,000). Two doors (`Door_FL`, `Door_FR`) and a rear engine lid with the ducktail and its black grille (`Tailgate`), hinged below the rear window. The rear window stays on the body.
- **One mirror only**, on the left, like the real car: body colour and part of `Door_FL`, so it turns with the door.
- Origins sit on the hinges. Doors and lid clip nothing when open.
- Width: 7.11 studs for the body (limit 7.2), 7.14 with the mirror (limit 7.6).
- Interior black, rims dark metal by default, number plate blank black.

## For the integration
- It takes the place of the Kestrel GT in the Sport list.
- **The shop colours:** `Body_Paint`, `Door_FL`, `Door_FR`, `Tailgate` and the four `Rim_*`.
- Each of the four painted body parts gets a `SurfaceAppearance` with `AlphaMode = Overlay` and its own map. Their `TextureID` must be empty.
- `Chrome` is the two exhaust tips: bright metal, never painted.
- `behind_rim`: brake discs and calipers are dark, and the inside of each rim belongs to `Tyre_*`. The shop's rim colour reaches only the spokes and the outer lip.
- The amber lamps front and rear are in `Trim_Black` and do not glow. `TaillightL/R` is the red part, `ReverseL/R` the clear part.

## Known flaws, left for Phase 12
- Black oval on the paint behind both rear arches.
- Bonnet vent slot too faint.
- Small dent in the bonnet near the headlight.
- Wipers: body-colour bits on them.
- Front ducts: rough edges.
- Headlight rings and window frames should be chrome (now light grey and black).

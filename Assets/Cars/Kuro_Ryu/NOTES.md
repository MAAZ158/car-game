# Kuro Ryū (Street, replaces the Vanta Coupe)

Built 2026-12-22, rebuilt 2026-12-23, by `_Pipeline/process_car.py build Kuro_Ryu` from a Meshy model. All positions are in `car.json`. Upload `Export/`.

- 39 parts, 31,752 triangles. Two doors (`Door_FL`, `Door_FR`) and a glass hatch (`Tailgate`), hinged at the roof. The wing is part of the hatch and moves with it.
- The side mirrors are body colour and part of `Door_FL` and `Door_FR`: painted and turned with the door, nothing extra to do. (Until 2026-12-23 they were separate parts.)
- Tested opening angles: doors 70 degrees, hatch 80 degrees. Origins sit on the hinges. Nothing touches the body, from closed to fully open.
- Width: 6.95 studs for the body, 7.59 with mirrors (limit 7.6). The car is about 2.7 % narrower than first proposed, so that the mirrors fit.
- The body is smoothed (`smooth_body`): no point moved more than 1.11 cm. The seats stay red, the rims are dark grey metal by default.

## For the integration
- **The shop colours:** `Body_Paint`, `Door_FL`, `Door_FR`, `Tailgate` and the four `Rim_*`.
- Each of the four painted body parts gets a `SurfaceAppearance` with `AlphaMode = Overlay` and its own map. Their `TextureID` must be empty.
- `Chrome` is the two exhaust tips: bright metal, never painted.
- `TaillightL/R` hold the three round lamps and the red part of the bumper lamp on each side, `ReverseL/R` the white part. The orange side lamps and red side reflectors belong to `Trim_Black` and do not light up.

## Known flaws
- The mirror glass is body colour too (Meshy painted no glass there).
- The pop-up headlight outlines are slightly jagged, and the front opening has a slightly ragged lower edge.
- The black strip between the taillights is as matt as the other trim, not glossy.
- The front lip has a small see-through gap at its outer end.
- With the hatch open, small gaps beside the boot floor let light through.
- The rims are the pipeline's shared style, not the original wheels.

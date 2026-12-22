# Kuro Ryū (Street, replaces the Vanta Coupe)

Built 2026-12-22 by `_Pipeline/process_car.py build Kuro_Ryu` from a Meshy model. All positions are in `car.json`. Upload `Export/`.

- 41 parts, 31,752 triangles. Two doors (`Door_FL`, `Door_FR`) and a glass hatch (`Tailgate`), hinged at the roof. The wing is part of the hatch and moves with it.
- **The mirrors are body colour and must be shop-painted like the doors.** On the Shinobi the parts with the same names are black and never painted.
- Tested opening angles: doors 70 degrees, hatch 80 degrees. Origins sit on the hinges. Nothing touches the body, from closed to fully open.
- Width: 6.95 studs for the body, 7.59 with mirrors (limit 7.6). The car is about 2.7 % narrower than first proposed, so that the mirrors fit.
- The body is smoothed (`smooth_body`): no point moved more than 1.11 cm. The seats stay red, the rims are dark grey metal by default.

## For the integration
- **The shop colours:** `Body_Paint`, `Door_FL`, `Door_FR`, `Tailgate`, `Door_FL_Mirror`, `Door_FR_Mirror` and the four `Rim_*`. The two mirrors must be added to the shop's paint list for this car, else they keep their old colour when the car is repainted.
- Each of those six painted parts gets a `SurfaceAppearance` with `AlphaMode = Overlay` and its own map; for the mirrors `Door_FL_Mirror_Overlay` and `Door_FR_Mirror_Overlay`. Their `TextureID` must be empty.
- The mirrors share their door's hinge and must turn with it.
- `Chrome` is the two exhaust tips: bright metal, never painted.
- `TaillightL/R` hold the three round lamps and the red part of the bumper lamp on each side, `ReverseL/R` the white part. The orange side lamps and red side reflectors belong to `Trim_Black` and do not light up.

## Known flaws
- The mirror glass is body colour too (Meshy painted no glass there).
- The pop-up headlight outlines are slightly jagged, and the front opening has a slightly ragged lower edge.
- The black strip between the taillights is as matt as the other trim, not glossy.
- The front lip has a small see-through gap at its outer end.
- With the hatch open, small gaps beside the boot floor let light through.
- The rims are the pipeline's shared style, not the original wheels.

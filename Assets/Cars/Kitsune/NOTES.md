# Kitsune (Super, an additional car: it replaces nothing)

In-game name: "Kitsune". Built from a Meshy model with `_Pipeline/process_car.py build Kitsune`. All positions are in `car.json`. Upload `Export/`.

- 40 parts, about 30,400 triangles (limit 32,000). Two doors (`Door_FL`, `Door_FR`) and a black lid (`Tailgate`): rear window and engine cover open as one piece, hinged at the roof.
- All lines were measured from the model by hand (fused wheels), so there is no check sheet.
- Width: 7.15 studs for the body (limit 7.2), 7.38 with mirrors (limit 7.6). The car was narrowed to fit.
- The side mirrors are body colour and part of the doors.
- New geometry in place of Meshy's: headlights, tail panel with red light strips, grille slats, two high exhausts, the whole rear bumper panel with plate, reflectors, blades and diffuser fins, ribs over the engine, backs of the front intakes. The rims are `ten_spoke` from the library.
- All branding is gone, the number plate is blank and dark.

## For the integration
- **The shop colours:** `Body_Paint`, `Door_FL`, `Door_FR` and the four `Rim_*`. The whole cab, the roof and `Tailgate` stay black in every colour.
- `Body_Paint`, `Door_FL`, `Door_FR` and `Tailgate` each get a `SurfaceAppearance` with `AlphaMode = Overlay` and their own map. Their `TextureID` must be empty.
- `Chrome` is the two exhaust tips: bright metal, never painted. `Trim_Gloss` is the two rear reflectors: glossy, they do not glow.
- `HeadlightL/R` are the four upper lamps and the light strip, `TaillightL/R` the red strips, `ReverseL/R` the short clear strips under them.

## Known flaws, left for Phase 12
- Shoulder channel under the side windows: small dark edges where the door line crosses it.
- Roof: slight waves in the reflection near the windscreen.
- A small lump from the wiper at the foot of the windscreen.
- The doors brush the body between about 7 and 18 degrees while they open. Fully open they touch nothing.
- The tyres stick out a little past the body at the front.
- Not tested in Roblox yet.

## Idea for later
- Doors that open upwards, like on the real car.

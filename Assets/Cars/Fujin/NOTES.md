# Fujin (Super, an additional car: it replaces nothing)

In-game name: "Fujin". Built from a Meshy model with `_Pipeline/process_car.py build Fujin`. All positions are in `car.json`. Upload `Export/`.

- 40 parts, about 31,980 triangles (limit 32,000). Two doors (`Door_FL`, `Door_FR`) and the rear window (`Tailgate`), hinged at the roof.
- All lines were measured from the model by hand (fused wheels), so there is no check sheet.
- Width: 6.95 studs for the body (limit 7.2), 7.50 with mirrors (limit 7.6). Length 16.75.
- The side mirrors are body colour and part of the doors. No indicators. No racing stripes: the whole car takes one shop colour.
- New geometry in place of Meshy's: headlights, front intakes with their honeycomb, front side fins, black cowl under the windscreen, door windows with their frame, lower edges of the doors, side skirts, panels behind the door windows, taillights with their tubes, black band under the spoiler, slots in the rear bumper, blank number plate, exhaust openings and tips, diffuser with fins, rain light, inner edges of the wheel arches. The rims are `ten_spoke` from the library.
- All branding is gone (nose, tail, shields on the wings), the number plate is blank and dark.

## For the integration
- **The shop colours:** `Body_Paint`, `Door_FL`, `Door_FR` and the four `Rim_*`. The frame of the rear window stays black in every colour.
- `Body_Paint`, `Door_FL`, `Door_FR` and `Tailgate` each get a `SurfaceAppearance` with `AlphaMode = Overlay` and their own map. Their `TextureID` must be empty.
- `HeadlightL/R` are the white light blocks and the main bulb, `TaillightL/R` the bright red rings, `ReverseL/R` the white centres.
- `Chrome` is the two exhaust tips: bright metal, never painted.
- `Trim_Gloss` is the dark red glass: glossy, it does not glow.

## Known flaws, left for Phase 12
- Two tiny dark specks in the frame of the left door window.
- A few rough bits deep under the rear, hidden behind the diffuser fins, and one small black splinter under the left front wheel arch.
- A hairline of body colour between the door's lower edge and the side skirt, seen only from close by and above.
- A small dent under the inner corner of the headlights, and one tiny light nick at the bottom edge of the front lip.
- The doors' trim briefly brushes the sill at 7 to 18 degrees, and the rear window's frame brushes the roof at 8 to 20 degrees while opening; fully open they touch nothing.
- Slightly ragged inner edge at the top of the door windows, seen through the glass from the rear.
- Not tested in Roblox yet.

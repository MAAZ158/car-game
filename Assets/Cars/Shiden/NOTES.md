# Shiden (Hyper: takes the place of the Aurex Zenith placeholder)

In-game name: "Shiden". Built from a Meshy model with `_Pipeline/process_car.py build Shiden`. All positions are in `car.json`. Upload `Export/`.

- 40 parts, about 31,800 triangles (limit 32,000). Two doors (`Door_FL`, `Door_FR`) and the rear window (`Tailgate`), hinged at the roof.
- All lines were measured from the model by hand (fused wheels), so there is no check sheet.
- Width: 7.15 studs for the body (limit 7.2), 7.48 with mirrors (limit 7.6). Length 16.8, height 3.85 with wheels: the lowest car so far, so check the driver's head.
- The gaps between the cabin and the rear wings are really open: you can look through them.
- The side mirrors are body colour and part of the doors. No indicators. No racing stripes: the whole car takes one shop colour.
- New geometry in place of Meshy's: headlights, grille with a closed tunnel behind it, front splitter, bonnet vent panels, side intakes, black cowl under the windscreen, door windows with their frame, rear window, panels round the taillights, taillights, the middle panel with two round exhausts (Meshy had four lamps and no exhausts), lower rear with the diffuser and fins, blank number plate, inner edges of the wheel arches. The rims are `split_5spoke` from the library.
- All branding is gone, the number plate is blank and dark.
- New opt-in settings, no other car uses them: `arch_inner`, `arch_reach`, `edge_flaps`, `cabin.door_inner` (see `_Pipeline/README.md`).

## For the integration
- **The shop colours:** `Body_Paint`, `Door_FL`, `Door_FR` and the four `Rim_*`. The frame of the rear window stays black in every colour.
- `Body_Paint`, `Door_FL`, `Door_FR` and `Tailgate` each get a `SurfaceAppearance` with `AlphaMode = Overlay` and their own map. Their `TextureID` must be empty.
- `HeadlightL/R` are the white light bars, `TaillightL/R` the bright red rings, `ReverseL/R` the white centres.
- `Chrome` is the two exhaust tips: bright metal, never painted. `Trim_Gloss` is the dark red glass: glossy, it does not glow.
- The real car's doors open upwards; here they swing out like on the other cars.

## Known flaws, left for Phase 12
- A hairline of body colour inside the lower rim of the headlights, seen only from close by.
- Small ragged spots where the mirror arms meet the doors, and a few tiny spikes along the roof edge above the door windows.
- A few small bits of the old grille behind the new one, at its lower corners.
- The doors' trim brushes the sill until about 35 degrees, and the rear window's frame brushes its edge until about 20 degrees while opening; fully open they touch nothing.
- Top edge of the door windows slightly ragged when seen straight through from the side; small rough spot at the back corner of the rear window frame; tiny light sliver at the bottom behind the door window.
- Not tested in Roblox yet.

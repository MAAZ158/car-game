# Chishin X (battle pass S1, build label Hyper, an additional car: it replaces nothing)

In-game name: "Chishin X". Built from a Meshy model with `_Pipeline/process_car.py build Chishin_X`. All positions are in `car.json`. Upload `Export/`.

- Closed roof, two doors (`Door_FL`, `Door_FR`) and the engine hatch (`Tailgate`), hinged at the roof end. The big rear wing stands on the body and does not move.
- 38 parts, 31,896 triangles.
- Most of the body is Meshy's own shape: bumpers, front lip, side blades, diffuser, wing and rear grilles included.
- New geometry (`modelled` in `car.json`): rims and tyres, headlights with light strips, side grilles and mouth net, windscreen cowl, door windows, engine hatch with louvres, ribbed spine and the engine, taillights, third brake light, four round exhausts, blank plate, black lip on the bonnet vent, side blades around the door seam.
- All lines were measured from the model by hand, so there is no check sheet.
- Width: 7.06 studs, 7.30 with the mirrors. Height 4.59 with the wing.

## For the integration
- **Battle pass, season 1.** No dealership price and no random spawn until the owner decides how the pass works.
- The owner's numbers: 245 km/h, 0 to 100 in 2.3 s, handling 9, braking 10, drift 5. The driving code has only been simulated down to 2.5 s.
- **The shop colours:** `Body_Paint`, `Door_FL`, `Door_FR`, `Tailgate` (the ribbed spine on the hatch) and the four `Rim_*`. `Tailgate_Trim` stays black. Suggested default colour: deep blue (29, 71, 173).
- `Body_Paint`, `Door_FL`, `Door_FR` and `Tailgate` each get a `SurfaceAppearance` with `AlphaMode = Overlay` and their own map. Their `TextureID` must be empty.
- Extra part with `Trim_Color`: `Trim_Gloss` (exhaust pipes, reflectors, third brake light, rails on the engine).
- `ReverseL/R` are the small white lights inside the taillights.

## Known flaws, left for Phase 12
- The doors' and the hatch's trim brush the body while opening (doors 7 to 35 degrees, hatch 8 to 20). Fully open they touch nothing.
- The line under the doors has a short break.
- Small speck of body colour at the edge of the black windscreen cowl, on one side.
- The black edge under the body in front of the rear wheels is slightly uneven.
- Tiny splinters at the edge of the front side grilles, black on black.
- Shared black seats and dash, not the real cabin.
- Seen straight from the side, the outer edge of the liner behind the rear wheels is a little ragged.
- Thin loose strands deep in the side intakes, only visible with a door open.
- Small light patch in the front mouth net and a few chips at the inner edge of the left front grille, seen in front_34.
- Seen straight from the side, the headlights' upper edge shows as a very thin rim.

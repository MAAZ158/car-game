# Puroton (Hyper, an additional car: it replaces nothing)

In-game name: "Puroton". Built from a Meshy model with `_Pipeline/process_car.py build Puroton`. All positions are in `car.json`. Upload `Export/`.

- Open top: no roof, a clear windscreen in a black frame, two seats, dash with screen, console and steering wheel (the cabin of the Raiden 8, 10 cm lower).
- 39 parts, about 35,000 triangles. **The limit is 36,000 for this car**, because of its open cabin and its own rims.
- Two doors (`Door_FL`, `Door_FR`) and the black engine cover (`Tailgate`), hinged behind the headrests. The rear wing stays on the body.
- New geometry (`modelled` in `car.json`): rims and tyres, lamps, windscreen, cabin, front lip and mouth, side intakes, diffuser with fins, rear wing, the deck under it, the engine cover's grilles, pipes and ribs.
- All lines were measured from the model by hand, so there is no check sheet.
- Width: 7.05 studs, also with the mirrors. Height 4.02.

## For the integration
- **The shop colours:** `Body_Paint` (with the wing), `Door_FL`, `Door_FR` and the four `Rim_*`. `Tailgate` stays black: its map covers any colour.
- `Body_Paint`, `Door_FL`, `Door_FR` and `Tailgate` each get a `SurfaceAppearance` with `AlphaMode = Overlay` and their own map. Their `TextureID` must be empty.
- Extra parts with `Trim_Color`, like on the Raiden 8: `Trim_Silver` and `Trim_Gloss`.
- The calipers are acid green (`caliper_colour`); brake discs and the inside of the rims are dark.
- `ReverseL/R` are the two halves of the white strip in the diffuser.
- 37 parts: the two empty door glass parts were taken out of `Export/Puroton.fbx` (30 Dec), the rest is unchanged. A rebuild brings them back: take them out again.
- No roof: nothing limits the driver's head, but the windscreen frame is low.

## Known flaws, left for Phase 12
- Small gap at the lower front corner of each door.
- From very low behind, the floor between the diffuser and the rear wheels has gaps.
- The doors' trim brushes the body while opening (7 to 35 degrees). Fully open they touch nothing.
- The black channel behind each door ends a bit bluntly at the bottom; a thin dark line runs along the fender's edge next to it.
- Angular seat backs, steering wheel without real spokes (same parts as the Raiden 8).
- Small black fragment between the diffuser and the rear wheel.
- Dark slivers at the feet of the wing posts.
- Jagged black patch at the inner foot of the right headrest hoop, ragged black strip along the inner door tops.
- Tiny blue specks in the rear mesh grilles.
- The engine cover's trim brushes the black trim at 8 degrees while opening.

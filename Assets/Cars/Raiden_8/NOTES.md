# Raiden_8 (Super, an additional car: it replaces nothing)

In-game name: "Raiden 8". Built 2026-12-24 by `_Pipeline/process_car.py build Raiden_8` from a Meshy model. All positions are in `car.json`. Upload `Export/`.

- Open top: no roof, a clear windscreen in a black frame, two seats, dash with screen, console and steering wheel.
- 39 parts, 39,962 triangles. **The limit is 40,000 for this car only**; every other car stays at 32,000.
- Its own rims, tyres, lamps, grilles and cabin are new geometry (`modelled` in `car.json`), not the shared ones. So are the windscreen, the black rear lid and the black tail band.
- Two doors (`Door_FL`, `Door_FR`) and the black rear lid (`Tailgate`), hinged at its front edge. The side mirrors and the small quarter windows are part of the doors.
- All lines were set by hand: the front wheels of the Meshy model are steered, which `propose` cannot read, so there is no check sheet.
- Width: 7.09 studs for the body (limit 7.2), 7.53 with mirrors (limit 7.6).

## For the integration
- It needs its own new entry in the Super list; no existing car is removed.
- **The light strips need a glowing material (Neon) in Roblox:** `HeadlightL/R` and `TaillightL/R`. `ReverseL/R` are the clear centres of the lamps in the rear bumper.
- **The shop colours:** `Body_Paint`, `Door_FL`, `Door_FR` and the four `Rim_*`. `Tailgate` stays black: its map covers any colour.
- `Body_Paint`, `Door_FL`, `Door_FR` and `Tailgate` each get a `SurfaceAppearance` with `AlphaMode = Overlay` and their own map. Their `TextureID` must be empty.
- Two parts other cars do not have, both with `Trim_Color`: `Trim_Silver` (grille rings, sill and bumper trim: satin metal) and `Trim_Gloss` (glossy black, screens, side lamps).
- `behind_rim`: brake discs and calipers are dark, and the inside of each rim belongs to `Tyre_*`. The shop's rim colour reaches only the spokes, the rim edge and the cap.

## Known flaws, left for Phase 12
- Taillight strips: a bit thick and too orange. A faint edge under each taillight's outer end.
- Wheel arches: torn lower ends.
- Cabin: steering wheel without spokes, angular seat backs.
- The lid and the door trim brush the body while opening (the lid at 8 and 20 degrees, the doors at 7 and 35). Fully open they touch nothing.
- `taillight.jpg` in the previews is an old picture, from before the new tail band.

## Idea for later
- Doors that open upwards, like on the real car.

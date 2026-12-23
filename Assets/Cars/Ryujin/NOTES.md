# Ryujin (Super, replaces the Nyx Spectre placeholder)

In-game name: "Ryūjin". Built 2026-12-24 by `_Pipeline/process_car.py build Ryujin` from a Meshy model. All positions are in `car.json`. Upload `Export/`.

- 38 parts, 31,698 triangles (limit 32,000). Two doors (`Door_FL`, `Door_FR`) and a normal boot lid (`Tailgate`). The rear window stays on the body.
- Origins sit on the hinges. Doors and lid clip nothing when open.
- Width: 6.69 studs for the body (limit 7.2), 7.56 with mirrors (limit 7.6). The car was narrowed a little to fit.
- Mirrors are body colour and part of the doors.
- The black panel between the tail and the diffuser is new geometry (`rebuild.panel`), the same left and right.
- Seats black, rims dark metal by default, number plate gone.

## For the integration
- It takes the place of the Nyx Spectre in the Super list.
- **The shop colours:** `Body_Paint`, `Door_FL`, `Door_FR`, `Tailgate` and the four `Rim_*`. The roof panel is body colour; the roof sides and pillars stay black.
- Each of the four painted body parts gets a `SurfaceAppearance` with `AlphaMode = Overlay` and its own map. Their `TextureID` must be empty.
- `Chrome` is the two exhaust tips: bright metal, never painted.
- `behind_rim`: brake discs and calipers are dark, and the inside of each rim belongs to `Tyre_*`. The shop's rim colour reaches only the spokes and the outer lip.
- `TaillightL/R` includes the small red lamps in the rear bumper; `ReverseL/R` is the clear part. The dark red strip on the lid and the side lamps do not glow.

## Known flaws, left for Phase 12
- Black slivers beside the boot lid seam.
- Taillight upper arm short and slightly uneven.
- Wavy reflections between the bonnet slits and along the door bottoms.
- Chrome grille bars missing (plain black).

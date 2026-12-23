# Oni R (Street, an additional car: it replaces nothing)

Built 2026-12-23 by `_Pipeline/process_car.py build Oni_R` from a Meshy model. All positions are in `car.json`. Upload `Export/`.

- 38 parts, 31,329 triangles (limit 32,000). Two doors (`Door_FL`, `Door_FR`) and the engine cover on the rear deck (`Tailgate`), hinged at the roof end. The wing moves with the cover.
- The side mirrors are body colour and part of `Door_FL` and `Door_FR`: painted and turned with the door, nothing extra to do.
- Origins sit on the hinges. Doors and cover clip nothing when open; on the way they brush the body slightly (accepted by the owner).
- Width: 7.15 studs for the body (limit 7.2), 7.52 with mirrors (limit 7.6).
- Interior black, rims dark metal by default.
- With the owner's word, three spots no longer have Meshy's shape (`rebuild`, `flat_panels`): the windscreen with the black bonnet panel, the diffuser, and the black panels in the grille and around the rear plate.

## For the integration
- It needs its own new entry in the Street list; no existing car is removed.
- **The shop colours:** `Body_Paint`, `Door_FL`, `Door_FR`, `Tailgate` and the four `Rim_*`.
- Each of the four painted body parts gets a `SurfaceAppearance` with `AlphaMode = Overlay` and its own map. Their `TextureID` must be empty.
- `Chrome` is the exhaust tip: bright metal, never painted. The yellow bonnet stripes belong to `Trim_Black`.
- `TaillightL/R` are the round red lamps. `ReverseL/R` are the small white lamps and also hold the light bar at the top of the tail.

## Known flaws, left for Phase 12
- Exhaust: the length of the tip still needs work.
- Engine cover: the rear seam is wavy.
- Left door: a dent at the front top corner.
- Bumpers: a few tiny dark dots.

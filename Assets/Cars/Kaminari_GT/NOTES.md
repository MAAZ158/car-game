# Kaminari GT (Street, an additional car: it replaces nothing)

Built 2026-12-22, rebuilt 2026-12-23, by `_Pipeline/process_car.py build Kaminari_GT` from a Meshy model. All positions are in `car.json`. Upload `Export/`.

- 38 parts, 31,894 triangles (limit 32,000). Two doors (`Door_FL`, `Door_FR`) and a boot lid (`Tailgate`), hinged below the rear window. The rear window is fixed. The wing moves with the lid.
- The side mirrors are body colour and part of `Door_FL` and `Door_FR`: painted and turned with the door, nothing extra to do. (Until 2026-12-23 they were separate parts.)
- Origins sit on the hinges. Nothing touches the body, from closed to fully open.
- Width: 6.97 studs for the body, 7.59 with mirrors (limit 7.6).
- Seats black, rims dark metal by default.
- With the owner's word, three spots no longer have Meshy's shape (`bonnet_edge`, `flat_panels`): the rear edge of the bonnet, the lower front intake, and the black panels between the taillights and around the rear plate.

## For the integration
- It needs its own new entry in the Street list; no existing car is removed.
- **The shop colours:** `Body_Paint`, `Door_FL`, `Door_FR`, `Tailgate` and the four `Rim_*`.
- Each of the four painted body parts gets a `SurfaceAppearance` with `AlphaMode = Overlay` and its own map. Their `TextureID` must be empty.
- `Chrome` is the two exhaust tips: bright metal, never painted.
- `TaillightL/R` hold the three red bars on each side, `ReverseL/R` the two halves of the lamp low in the middle of the diffuser. The amber and red side lamps and the red reflectors in the diffuser belong to `Trim_Black` and do not light up.

## Known flaws
- Up close: tiny nicks at the outer ends of the bonnet's rear edge and at the lower corners of the panel around the plate, slightly rough paint under the outer ends of the lower intake.
- The mesh in the two corner intakes is lumpy.
- Faint, broken panel lines on the front of the bonnet and on the front fenders (Meshy's texture).
- With the boot open, a small gap beside the boot floor lets light through.
- The rims are the pipeline's shared style, not the original wheels.

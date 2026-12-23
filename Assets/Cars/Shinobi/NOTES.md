# Shinobi (Stock, beginner car)

Built 2026-12-20, rebuilt 2026-12-23, by `_Pipeline/process_car.py build Shinobi` from a Meshy model. All positions are in `car.json`. Upload `Export/`.

- 37 parts, 27,902 triangles. Two doors (`Door_FL`, `Door_FR`) and a boot lid, named `Tailgate` like on the other cars. The rear window is fixed glass on the body; the spoiler sits on the lid.
- Tested opening angles: doors 70 degrees, boot lid 80 degrees. Origins sit on the hinges. The left door's inner trim grazes the body up to about 18 degrees, the right one only at about 7. The lid touches nothing from 8 degrees on.
- The side mirrors are body colour and part of `Door_FL` and `Door_FR`: painted and turned with the door, nothing extra to do. (Until 2026-12-23 they were separate black parts.)
- Width: 7.11 studs for the body, 7.49 with mirrors.
- Parts the shop colours: `Body_Paint`, `Door_FL`, `Door_FR`, `Tailgate`, each with its own `_Overlay.png`. The four `Rim_*` are coloured as on the other cars.
- The body is smoothed (`smooth_body`): bumps and waves taken out, no point moved more than 1.45 cm.
- The seats are black. In Roblox, give `Interior_Seats` a near-black colour instead of the usual red.

## Known flaws
- Small ragged black bits at the spoiler's outer corners, above the taillights.
- A crease stays where the front fenders meet the doors, strongest at mid-height (Meshy's shape; seams are not smoothed).
- The door handles are a little soft, and the bonnet has two small sharp glints above the left headlight.
- The drawn panel line around the rear plate is texture only. The lid really ends higher up, between the lamps, so that it clears them.
- With the boot open, small gaps beside the boot floor let light through.

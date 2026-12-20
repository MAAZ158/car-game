# Kuro (Stock, beginner car)

Built 2026-12-20 by `_Pipeline/process_car.py build Kuro` from a Meshy model. All positions are in `car.json`. Upload `Export/`.

- 36 parts, 29,474 triangles. Two doors (`Door_FL`, `Door_FR`) and a boot lid, named `Tailgate` like on the other cars.
- Tested opening angles: doors 70 degrees, boot lid 80 degrees. Origins sit on the hinges. The lid's inner edge grazes the body below about 20 degrees.
- Parts the shop colours: `Body_Paint`, `Door_FL`, `Door_FR`, `Tailgate`, each with its own `_Overlay.png`. The four `Rim_*` (classic 5-spoke, one mesh per wheel) are coloured as on the other cars; their default colour is now bright chrome, not dark.
- The seats are black. In Roblox, give `Interior_Seats` a near-black colour instead of the usual red.
- The tail panel between the lamps is in the body colour. The body is smoothed (`smooth_body`), no point moved more than 1.29 cm.
- `Chrome` is new: both bumpers. It has no texture. Give it a bright metal material in Roblox; the shop never paints it.
- Lights: `HeadlightL/R` hold two equal round lamps each, `TaillightL/R` the two outer bars, `ReverseL/R` the innermost bar. No `Light_Housing` parts.
- Interior: seats at full size, dash and steering wheel at full size but 15 cm lower, because the windscreen base is lower than on the Kaze RS.

## Known flaws
- The paint edge of the rear wheel arches is frayed.
- Small black nicks under the spoiler, and dark smudges around the outer taillights.
- Small glints on the front fenders' shoulder line and at the front corners of the hood, from the smoothing.
- The wipers are in the body colour and have a few tiny holes (Meshy's shape).

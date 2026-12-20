# Kuro (Stock, beginner car)

Built 2026-12-20 by `_Pipeline/process_car.py build Kuro` from a Meshy model. All positions are in `car.json`. Upload `Export/`.

- 35 parts, 27,670 triangles. Two doors (`Door_FL`, `Door_FR`) and a boot lid, named `Tailgate` like on the other cars.
- Tested opening angles: doors 70 degrees, boot lid 80 degrees. Origins sit on the hinges. The lid's inner edge grazes the body below about 20 degrees.
- Parts the shop colours: `Body_Paint`, `Door_FL`, `Door_FR`, `Tailgate`, each with its own `_Overlay.png`.
- Lights: `HeadlightL/R` hold two round lamps each, `TaillightL/R` the two outer bars, `ReverseL/R` the innermost bar. No `Light_Housing` parts.
- Interior: seats at full size, dash and steering wheel at full size but 15 cm lower, because the windscreen base is lower than on the Kaze RS.

## Known flaws
- The lower door edges are wavy.
- The bumpers take the body colour: Meshy's chrome counts as paint.
- The hood scoop is see-through from the front, and small gaps beside the boot floor show the ground.

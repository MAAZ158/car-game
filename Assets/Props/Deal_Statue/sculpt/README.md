How statue.npz and the baked maps were made. Only needed to change the shape; the normal build does not run this.
Blender in the background (`blender -b --factory-startup --python step_N.py -- ...`), W = any work folder:

1. `STATUE_STEP=.009` step_1.py `W/car.blend` and `STATUE_STEP=.014 STATUE_FINE=0` step_1.py `W/plain.blend`: the car from the formulas in car.py, with and without small details
2. step_2.py `W/car.blend W/drape.blend 80 -.08 .16 0`: tilts it on the rock and drops the simulated cloth
3. step_3.py `W/drape.blend W/plain.blend W/low.blend 1790 850`: the light mesh, without faces nobody can see
4. step_4.py `W/low.blend <Deal_Statue> W/bake.npz`: UVs, marble, bake, writes statue.npz
5. python (numpy, Pillow) step_5.py `W/bake.npz <Deal_Statue>/Textures`: the colour, normal and roughness maps

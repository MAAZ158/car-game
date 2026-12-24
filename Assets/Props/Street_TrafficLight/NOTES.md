# Street_TrafficLight

Japanese traffic light after Maaz's sheet: steel pole, arm with three lamps side by side under hoods, street name, walking light and push button. Look approved by Maaz on 2026-12-24.

- **Size:** 11.3 x 2.1 x 22 studs. Drivers see it from -Y; pole on the left kerb, arm to +X over the lanes. Pivot at the foot of the pole. The lowest point over the road (name sign) is about 15.7 studs up. **Triangles:** 600 of 1,200.
- **Parts:** `Pole` (hull collision), `Arm` (everything else, no collision), and five Neon lamps without collision: `Green`, `Yellow`, `Red`, `Walk`, `DontWalk`.
- **Switching (needs a script):** all five are lit in the file. Only one of the three, and one of the two walking lights, should be on. On: Neon in the colour from studio.json. Off: SmoothPlastic in about (24, 58, 52) green, (66, 54, 28) yellow, (62, 26, 24) red.
- **Until there is a script:** switch four of the five off by hand, for example `Green` and `DontWalk` on.
- **On the map:** it could replace the plain `SignalPole` / `SignalArm` / `SignalHead` / `SignalLamp` parts of `BuildJunctions.luau`. Those poles are 21 studs, about the same height.
- **Words:** 桜通り ("cherry street"), an ordinary invented street name. On both sides of the sign.
- **Texture:** `Street_Sheet.png`, the same file for all six `Street_*` models: upload it once. `*_Palette*.png` is not needed in Roblox.
- Not tested in Roblox or on a phone.

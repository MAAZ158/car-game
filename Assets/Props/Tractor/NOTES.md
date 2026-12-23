# Tractor

Small red Japanese farm tractor after Maaz's picture. Parked scenery, not drivable. No brand badge.

- **Size, measured on the FBX:** 5.0 wide x 10.0 long x 7.0 high in studs = 1.40 x 2.80 x 1.96 m, the scale of our cars.
- **Front:** the nose is -Y in Blender. **Pivot:** middle of the base, on the ground.
- **Triangles:** 4,304 of 4,500: `Body` 1,640, `Wheels` 2,641, `Headlights` 23. No far version (LOD).
- **What cars hit:** only `Wheels`. It has one hull round all four wheels: 5 wide, 8.7 long, 3.7 high. `Body` and `Headlights` have no collision, so the seat and the roll bar are not solid, and the nose sticks out 0.6 studs in front of the solid part.
- **Where:** farmland; idea: a few in map chunk A3. The owner has not chosen a spot or a number yet.
- **How many:** fine for a few, too heavy for dozens.
- **Night:** `Headlights` is Neon, so it glows all the time. If it should follow the day/night switch, tag it `StreetLight` and set the Color3 attribute `NeonColor` (255, 245, 219). There is no real light in the model.
- **Textures:** `Body` and `Wheels` share `Tractor_Sheet*.png`. `Tractor_Palette*.png` is not needed in Roblox.
- Not tested in Roblox yet (scale, collision, glow).
- **Before importing:** ask the open questions in `Assets/Props/ASK_BEFORE_IMPORT.md`.

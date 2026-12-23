# Cart_Bike

Bicycle vendor cart after Maaz's picture "vendor cart": a bicycle in front of a bamboo and wood cart. An NPC should ride it round the city.
`Cart_Bike_V1` sells food, `Cart_Bike_V2` sells clothes.

- **Size, measured on the FBX:** 5.7 wide x 13.1 long x 9.3 high in studs = 1.59 x 3.66 x 2.60 m.
- **Front:** it drives towards -Y in Blender. **Pivot:** middle of the base, on the ground.
- **Triangles:** V1 5,401 (`Top` 3,112), V2 4,612 (`Top` 2,323); both: `Base` 308, `Bike` 340, `Steer` 320, `Lantern` 357, `Wheel_L` and `Wheel_R` 316 each, `Wheel_Front` 332. No far version (LOD). The factory's budgets have no class for this; the limit in `prop.json` was set for this model.
- **What cars and players hit:** only `Base`, one box 5.6 wide x 7.6 long, from 1.4 to 3.6 studs above the ground. The bicycle, wheels and roof are not solid.

## For the script that moves it
The model does not move by itself, and `studio.json` anchors every part. A script has to move the whole model along its route (or unanchor and weld it).

Positions in studs from the pivot, as (side, forward, up):

| What | Position | Note |
|---|---|---|
| `Wheel_L`, `Wheel_R` centres | (±2.5, -2.0, 1.6) | radius 1.64; spin about their own centre |
| `Wheel_Front` centre | (0, 5.3, 1.2) | radius 1.23; spins about its own centre |
| Steering line | (0, 5.3, 1.2) to (0, 4.6, 2.9) | turn `Steer` and `Wheel_Front` together about this line |
| Saddle, top | (0, 3.1, 3.2) | the rider sits here |
| Handlebar grips | (±1.0, 4.0, 3.7) | hands |
| Pedal axle | (0, 3.5, 1.3) | the pedals are 0.6 studs from it; they belong to `Bike` and do not turn |

A blocky 6-stud figure was tried on it in Blender and fits: `Assets/Previews/2026-12-23_food-carts/bike_with_rider.jpg`. The riding pose or animation is still to be made in Roblox.

- **Night:** `Lantern` (four lanterns at the roof corners) is Neon and glows all the time, with one real light in the middle of the cart. If it should follow the day/night switch, tag it `StreetLight` and set the Color3 attribute `NeonColor` to its own colour.
- **Textures:** all Cart_* models share the same `Cart_Sheet*.png` files: upload them once. There are no words on this cart, so `Cart_Sheet_Plain.png` makes no difference here. `Cart_Bike_Palette*.png` is not needed in Roblox.
- Not tested in Roblox or on a phone yet (scale, collision, moving, brightness).
- **Before importing:** ask the open questions in `Assets/Props/ASK_BEFORE_IMPORT.md`.

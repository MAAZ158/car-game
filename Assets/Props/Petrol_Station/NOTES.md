# Petrol_Station

Japanese self-service petrol station after Maaz's photos: white and blue-grey, cyan neon lines, pink neon words.

- **Size:** 71.4 x 92.9 x 24.3 studs, front -Y (the road side). **Triangles:** 11,641 of 15,000.
- **Four lanes** along the road: two islands with two double-sided pumps each, so eight cars can fuel. Outer lanes 13.6 studs wide, the two middle lanes 25.7 together. Free height under the canopy 18.6 studs.
- **Spot:** the map has none yet. It needs a level plot of about 75 x 95 studs beside a road, long side away from the road. The ground slab has sloped edges, 0.36 studs high, so cars roll on from any side.
- **Parts:** `Body` (precise: cars drive under, players walk in), `Ground` (hull), `Signs` (pump faces, posters, price labels, shop goods), `Glass` (see-through), `NeonCyan`, `NeonPink`, `NeonWhite`.
- **Colours of the neon (RGB):** cyan 64, 235, 255; pink 255, 56, 133; white 235, 247, 255.
- **Night:** for the day/night switch tag the three neon parts `StreetLight` and set the Color3 attribute `NeonColor`. `Signs` doesn't glow by itself. Real lights to add, shadows off (metres from the middle, x along the road, y away from it, height):

| Light | Where | Settings |
|---|---|---|
| 4 under the canopy | x -4.5 and 4.5, y -7 and 1.5, height 5.2 | SpotLight down, white, Angle 140, Range 40 |
| 1 in the shop | 0, 9, height 2.9 | PointLight, white, Range 30 |
| 1 at the canopy words | -3.4, -14, height 5.9 | PointLight, pink, Range 16 |

- **Japanese words, all plain ones:** petrol station, petrol, fuel station, 24 hours, shop, welcome, self-service, regular / high-octane / diesel, no open flames, open, entrance, staff only, card. No brands. The buildings list asks for no readable words, so the owner has to agree.
- Prices on the sign are neon shapes; to change them edit `letters.py` and `art.py`, run both, then build.
- Not tested in Roblox yet (scale, driving through, walking in, glass, glow).
- **Before importing:** ask the open questions in `Assets/Props/ASK_BEFORE_IMPORT.md`.

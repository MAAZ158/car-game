# Shin_ParkingGarage
Multi-storey car park for the neon city: three storeys and a roof deck, all joined by ramps, 86 parking spaces. After Maaz's picture. Look approved by Maaz on 2026-12-25.

- **Size:** exactly 42.0 x 28.0 x 12.5 m = 150 x 100 x 44.6 studs, front -Y (the entrance, on the long side), pivot in the middle on the ground. Nothing reaches past the footprint. **Triangles:** 3,938 of 4,500.
- **Inside:** 3.41 m clear at the lowest place (under a lamp), entrance lanes 20 studs wide each side of the ticket booth, ramps 24 studs wide between their walls, about 25 studs to turn at both ends. Floors at 0.18, 13.3, 26.3 and 39.4 studs.
- **Ramps:** 14.8 % at the steepest, 7.4 % on the first and last 1.6 m. All three rise to the right (+X) in one strip along the back; cars go back along the aisle to reach the next one. Maaz's picture shows no ramp to the roof, the list asks for it.
- **Needs flat ground, and free room in front of the entrance** (the floor slopes down to the ground on the last 1.6 studs).
- **Collision:** `Decks` and `Walls` are set to precise. If a car catches on something, or an invisible wall appears, switch both to CanCollide off and build plain invisible anchored parts from `Export/Shin_ParkingGarage_Collision.json`: 95 boxes in studs (position, size, turn about Z) in the axes of the imported mesh, turned together with it.
- **Parts:** `Decks`, `Walls` (shared Shinbaya sheet), `Lines` (white, parking lines and arrows), `Yellow` (guards; the shared sheet has no yellow or white), `Neon_A` (blue light lines), `Sign` (blank, blue neon), `Lamps` (warm, 200, 120, 70).
- **Real lights:** the lamps glow but do not light the floor, so the inside is dark at night. Suggestion, for the owner to decide and to check in the phone test: per storey two warm `PointLight`s, x -40 and 40 studs, middle of the depth, 10 studs above the floor, Shadows off, switched on at night like the station's.
- **Checked in Blender only:** build.py drives a car's width from the entrance over every ramp to the roof and stops on a step, a slope over 15 %, less than 3.4 m of air or anything in the way. Not tested in Roblox: drive it with the widest car, also downwards.

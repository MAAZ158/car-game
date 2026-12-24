# Shin_BasketballCourt
Street basketball court for the neon city, after Maaz's picture: purple and orange floor in our own pattern, two hoops, wire fence on three sides, two lamp posts in the back corners. No words or logos. Look approved by Maaz on 2026-12-25.
- **Size:** 29.10 x 16.80 x 5.98 m = 103.9 x 60.0 x 21.4 studs, front -Y (the open side), pivot in the middle on the ground. **Triangles:** 1,196 of 2,000.
- **Needs flat ground.** The floor is 0.6 studs thick; the front edge is a slope 2.1 studs long, so players and cars get on without a step.
- **Parts:** `Body` (slab, low walls, posts, hoops; precise collision), `Floor` (the painted picture, no collision), `Mesh` (fence wire, boards and nets, see-through, no collision), `Lamps` (neon, warm 200, 120, 70).
- **The fence stops nobody by itself.** Add three invisible anchored parts, in studs in the axes of the imported mesh (y up, z = minus Blender y), turned together with it:
  - back: size 102.8 x 12.7 x 0.5 at (0, 6.3, -29.4)
  - left and right: size 0.5 x 12.7 x 56.5 at (-51.4, 6.3, -1.2) and (51.4, 6.3, -1.2)
- **Real lights:** the lamps glow but do not light the court. Suggestion for the owner, to check in the phone test: one warm light without shadows at each lamp, at (-49, 20.4, -27.4) and (49, 20.4, -27.4), aimed at the court, on at night. The night pictures show it with such test lights; they are not in the model.
- **Hoops:** rims 3.05 m (10.9 studs) high, middle at x -40.5 and 40.5 studs. A script can use this for a ball later; the rim's collision may be too rough for a real ball.
- The see-through wire can look speckled from far away. If it does, tell Maaz: the wire can be made thicker.
- Factory checks passed. Not tested in Roblox.

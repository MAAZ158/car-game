# Deal_Ext_Harbour

Harbour dealership outside (`DEALERSHIP_EXTERIORS.md`, style 6), after Maaz's picture. Look approved by Maaz on 2026-12-24.

| Piece | What | Height (studs) | Triangles |
|---|---|---|---|
| V1 | ground floor: brick pillars between steel posts, striped feet, door frame, brick walls with cross braces at the back | 19 | 1,365 |
| V2 | upper floor, up to three times | 14 | 1,147 |
| V3 | sawtooth roof with three teeth, the blank sign in front | 11.8 | 762 |

- **Stacking:** pivot of every piece = the middle of the room, at the piece's bottom. V1 at 0, V2 at 19, 33, 47, V3 on top of the last floor (19, 33, 47 or 61).
- **Room:** nothing inside 14.60 x 22.44 m except `Cover`; the front between the corners and the front 10.6 m of the sides are free (checked with numbers). Door posts at x +-1.36 m.
- **`Cover`** (Maaz's wish, also after the answer that the script leaves it out): a steel deck that closes V1 and V2 from above, and a ceiling under V3. It lies 2 cm to 26 cm under the floor's top, inside the 0.28 m of the room's own floor slab, and leaves the escalators' opening free (x +-2.0 m, y 3.32 to 8.44 m). No collision.
- **Floor height:** V1 starts at the room's floor, 0.3 studs above the plot, so the posts need the script's paving under them.
- **Other parts:** `Body` (bricks, steel, braces, lamp cages; `precise`, does not close the door), `Trim` (V1: door frame and beam edge, V2: beam edges, V3: roof; no collision), `Sign`, `Lamps` (neon, orange).
- **Lamps:** six caged lamps per floor. Their light on the bricks is painted into the texture, so it also shows by day. None at the back: they would stand out more than the plan's 0.30 m.
- **Sign:** V3 has the big blank sign, 23 x 5 studs, for the player's name. The small blank boards in V1 and V2 stay empty.
- The pillars are slimmer than in the picture and there is no beam on the ground in front: the plan keeps that space free for glass and door.
- Textures: own sheet `Deal_Ext_Harbour_Sheet` (bricks, bricks in lamp light, steel, rivet plates, stripes, roof, frame, iron). `Deal_Ext_Harbour_Palette` has the colours of `Sign`.
- Not tested in Roblox or on a phone.

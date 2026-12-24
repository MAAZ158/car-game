# Deal_Ext_Barn

Farm barn dealership outside (`DEALERSHIP_EXTERIORS.md`, style 3), after Maaz's picture. Look approved by Maaz on 2026-12-24.

| Piece | What | Height (studs) | Triangles |
|---|---|---|---|
| V1 | ground floor: board pillars, black steel beams and door frame, board walls at the back | 19 | 799 |
| V2 | upper floor, up to three times; the boards continue from piece to piece | 14 | 811 |
| V3 | metal gable roof with standing seams, the blank sign in the front gable | 15.5 | 626 |

- **Stacking:** pivot of every piece = the middle of the room, at the piece's bottom. V1 at 0, V2 at 19, 33, 47, V3 on top of the last floor (19, 33, 47 or 61).
- **Room:** nothing inside 14.60 x 22.44 m except `Cover`; the front between the corners and the front 10.6 m of the sides are free (checked with numbers). Door posts at x +-1.36 m.
- **`Cover`** (Maaz's wish): a boarded deck that closes V1 and V2 from above, and a ceiling under V3. It lies 2 cm to 26 cm under the floor's top, inside the 0.28 m of the room's own floor slab, and leaves the escalators' opening free (x +-2.0 m, y 3.32 to 8.44 m). Leave the part out where the slab is enough. No collision.
- **Floor height:** V1 starts at the room's floor. `BuildDealRoom.luau` puts that floor 0.3 studs above the plot, so the pillars and posts need paving under them.
- **Other parts:** `Body` (boards, steel; `precise`, does not close the door), `Trim` (V1: door frame and front beam edge, V2: front beam edge, V3: roof; no collision), `Sign`, `Lamps` (neon).
- **Lamps:** six wall lamps per floor that shine up and down. Their light on the boards is painted into the texture, so it also shows by day. None at the back: they would stand out more than the plan's 0.30 m.
- **Sign:** V3 has the big blank sign, 23 x 5 studs, for the player's name. V1 has a small blank board over the door and V2 a tiny one on its beam, because the factory wants the same parts in every piece.
- The pillars are slimmer than in the picture and there is no beam on the ground in front: the plan keeps that space free for glass and door.
- Textures: own sheet `Deal_Ext_Barn_Sheet` (boards, boards with lamp light, wood, steel, roof, iron). `Deal_Ext_Barn_Palette` has the colours of `Sign`.
- Not tested in Roblox or on a phone.

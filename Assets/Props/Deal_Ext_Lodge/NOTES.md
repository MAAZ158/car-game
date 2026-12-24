# Deal_Ext_Lodge

Forest lodge dealership outside (`DEALERSHIP_EXTERIORS.md`, style 2), after Maaz's picture. Look approved by Maaz on 2026-12-24.

| Piece | What | Height (studs) | Triangles |
|---|---|---|---|
| V1 | ground floor: stone corners, timber posts, door frame, board walls at the back | 19 | 1,065 |
| V2 | upper floor, up to three times; the stone pattern continues from piece to piece | 14 | 1,015 |
| V3 | gable roof, the blank sign in the front gable | 17.6 | 1,546 |

- **Stacking:** pivot of every piece = the middle of the room, at the piece's bottom. V1 at 0, V2 at 19, 33, 47, V3 on top of the last floor (19, 33, 47 or 61).
- **Room:** nothing inside 14.60 x 22.44 m except `Cover`; the front between the corners and the front 10.6 m of the sides are free (checked with numbers). Front posts at x +-1.35 (door) and +-2.6 m.
- **`Cover`** (Maaz's wish): a boarded deck that closes V1 and V2 from above, and a ceiling under V3. It lies inside the 0.28 m that the room's own floor slab takes (2 cm to 26 cm under the floor's top), so the slab hides it, and it leaves the escalators' opening free (x +-2.0 m, y 3.32 to 8.44 m). Leave the part out where the slab is enough. No collision.
- **Floor height:** V1 starts at the room's floor. `BuildDealRoom.luau` puts that floor 0.3 studs above the plot, so the pillars and posts need paving under them.
- **Other parts:** `Body` (stone, timber, boards; `precise`, does not close the door), `Trim` (V1: door frame, V2: front ledge, V3: tiles and roof edges; no collision), `Sign`, `Lamps` (neon).
- **Sign:** V3 has the big blank sign, 22 x 5 studs, for the player's name. V1 has a small blank board over the door and V2 a tiny one on its beam, because the factory wants the same parts in every piece.
- The stone corners are slimmer than in the picture: the plan leaves 1.38 m beside the front glass and 0.55 m beside the side glass.
- Textures: own sheet `Deal_Ext_Lodge_Sheet` (stone, timber, boards, tiles, iron). `Deal_Ext_Lodge_Palette` has the colours of `Sign`.
- Not tested in Roblox or on a phone.

# Deal_Ext_Japanese

Japanese dealership outside (`DEALERSHIP_EXTERIORS.md`, style 1), after Maaz's picture. Look approved by Maaz on 2026-12-24.

| Piece | What | Height (studs) | Triangles |
|---|---|---|---|
| V1 | ground floor: posts, door frame, board walls at the back | 19 | 649 |
| V2 | upper floor, up to three times; its tiled eave is at its **foot** | 14 | 1,195 |
| V3 | roof with the blank sign | 17.1 | 1,731 |

- **Stacking:** pivot of every piece = the middle of the room, at the piece's bottom. V1 at 0, V2 at 19, 33, 47, V3 on top of the last floor (19, 33, 47 or 61). The eave sits at the foot of V2 so that the top floor never has two eaves under the roof.
- **Room:** nothing inside 14.60 x 22.44 m except `Cover`; the front between the corner posts and the front 10.6 m of the sides are free (checked with numbers). Front posts at x +-1.35 (door) and +-2.6 m. The eave covers the lowest 0.7 m (2.5 studs) of the upstairs glass from outside.
- **Floor height:** V1 starts at the room's floor. `BuildDealRoom.luau` puts that floor 0.3 studs above the plot, so the posts need paving under them or they float by 0.3 studs.
- **Parts:** `Body` (timber, stone feet; `precise`, does not close the door), `Trim` (V1: door frame, V2 and V3: tiles; no collision, so nobody can stand on the roof tiles), `Sign`, `Lamps` (neon).
- **`Cover`** (added on 2026-12-24, Maaz's wish): a thin boarded deck that closes V1 and V2 from above, and a ceiling under V3. It lies 2 cm under the floor's top, inside the room's own floor slab, and leaves the escalators' opening free (x +-2.0 m, y 3.32 to 8.44 m). Leave the part out where the slab is enough. No collision.
- **Sign:** V3 has the big blank sign, 21.4 x 4.4 studs, for the player's name. The factory wants the same parts in every piece, so V1 has a small blank board over the door (7.5 x 1.6) and V2 a tiny one on its beam (3.6 x 0.7). Leave them empty or use them for a floor number.
- **Roof:** steep slopes all round, a low hip in the middle behind the ridges. One long roof over 24 m would have hidden the sign from the street.
- Thin slivers inside the beams join the lamps into one part; seen from inside only without the room's walls.
- Textures: the shared Kirigaoka sheet (byte-identical), with the other tones `_B` and `_C`.
- Not tested in Roblox or on a phone.

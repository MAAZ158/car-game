# Dealership interior: what to model, sizes, order

Written by the owner's map Claude, 24 Dec 2026. The owner approved the interior design that day. **The same interior goes into all 36 dealerships; only the exterior differs by district** (six styles, later).

Prop factory as usual: `/prop plan <Name>`, the owner looks, `/prop build <Name>`. **One model per run.** Metres, 1 stud = 0.28 m, front −Y, pivot foot.

## Style
Cream marble with grey veins, dark bronze, polished cream floor. Soft warm light, never harsh white. LED strips are hidden: a thin neon part in a recess, only the glow shows. No brands, no lettering.

One shared sheet for all pieces, `Deal_Sheet` (1024 px, with normal and roughness), like the Kirigaoka and Shinbaya sheets: cream marble, white marble, dark bronze, warm stone, dark step metal, teal fabric, cognac leather, dark wood, blossoms (own alpha texture if needed), flat colours. Make it with the first model, reuse it byte-identical afterwards.

## Models, in this order
| # | Name | What | Size in metres (x, y, z) | Triangles at most |
|---|---|---|---|---|
| 1 | `Deal_Reception` | Round marble desk, a ring of about 270 degrees, open at the back (+Y) for staff. Bronze bands at top and foot, LED strip in a recess at the foot. Low inner worktop | 3.60 × 3.30 × 1.12 | 1,500 |
| 2 | `Deal_ArtWall` | Free-standing slim wall behind the desk: round teal picture (mountain, moon, blossom branch, **our own motif**) with a bronze frame and an LED ring, bronze slats beside it. The back is seen from the escalators: plain warm stone panels | 3.20 × 0.30 × 3.90 | 900 |
| 3 | `Deal_Platform` | Low cream stone slab on a recessed dark base, so it seems to float; LED strip all round underneath. **V1** with slim bronze rope posts on the front (−Y) and both ends, **V2** without | 5.04 × 2.80 × 0.28 slab, V1 posts 0.95 high | V1 900, V2 150 |
| 4 | `Deal_Escalator` | One lane: warm stone sides, clear glass, dark bronze handrail curving down to the floor at both ends, thin gold line at the first step. **No steps:** the moving steps are parts made by the game. Inner width for the steps 1.12. Rises towards +Y, flat 0.84 at both ends. **V1** rise 5.32 (ground floor), **V2** rise 3.92 (upper floors) | 1.74 × 9.24 × rise + 1.10 | 1,200 each |
| 5 | `Deal_LightPanel` | Tall bronze wall panel with an irregular pattern of small rounded holes, lit from behind. **The holes are a texture, never geometry:** one flat bronze part, and the glow as an emissive mask as on the Shinbaya tower screens. **V1** for 4.90 high, **V2** for 3.80 | 3.20 × 0.12 × 4.90 / 3.80 | 60 each |
| 6 | `Deal_Lounge` | Two sofas facing each other over a white marble table with a small vase, thin light rug, slim dark legs. Fabric light and tintable (game: teal left, cognac right) | 2.80 × 4.90 × 0.85 | 2,500 |
| 7 | `Deal_CeilingRing` | Round recess ring for the ceiling with an LED edge and a few hanging blossom branches (cards). Pivot at the top | 4.20 × 4.20 × 1.20 | 1,500 |
| 8 | `Deal_Statue` | A sports car half covered by a stone cloth, as if being unveiled. White marble on a grey stone base. Invented car shape, no real model | 1.68 × 1.68 × 2.60 | 3,000 |
| later | round bar, blossom tree garden (reuse `Sakura_Tree`), planters | | | |

Collision: ropes and posts, rug, blossoms, LED strips none; desk, art wall, sofas and statue base hull or box; escalator sides box, nothing where the steps run.

## Where they stand (plot space of `BuildDealerships.luau`, studs; street at z −60)
Room x −52..0, z −50..30, ground floor 18 high, floors 2 to 4 at 19, 33, 47.

| Piece | Centre x, z | Looks |
|---|---|---|
| Red carpet, 7 wide | −26, from −60 to −38 | |
| Front platforms (18 × 10) | −11, −42 and −41, −42 | long side to the street |
| Reception, on a round floor design of radius 10 | −26, −28 | to the street |
| Ceiling ring | −26, −28 | |
| Art wall | −26, −19 | to the street |
| Lounges | −6.5, −22 and −45.5, −22 | to the room |
| Statues | −7.8, 0 and −44.2, 0 | to the room |
| Escalators, lanes 6.2 wide | −22.3 and −29.7, from z −10 to 23 | rise to the back |
| Back platforms (10 × 18) | −7.4, 19 and −44.6, 19 | along the side walls |
| Light panels | back wall, and both sides from z −12 to 30 | to the room |

## Rules
- The owner's reference pictures stay in `_Inbox/<Name>/`, which is git-ignored. **Never copy them into `References/` or commit them:** some are photos of other people's work. They show mood and material only; do not copy the bird picture or the museum statue in them.
- Floor, walls, glass, carpet and the round floor design are plain parts, made by a script in Studio. Do not model them.
- No import into any place yet. First the owner sees all pieces, then they are put together once in CarGame_MapV2 as a test room.
- Moving the display spots, floors, escalator lanes and staff in `src/` is a separate step on its own branch.

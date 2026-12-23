# Neon_Strip

Glowing light strip for buildings, signs, roof edges and tunnels, after Maaz's picture. Cross-section 0.5 high and 0.25 deep, dark channel at the back (`Back`), glowing cover (`Glow`). Front -Y.

| File | Piece | Size in studs (x, y, z) | Triangles |
|---|---|---|---|
| `_V1` | straight | 4 x 0.25 x 0.5 | 36 |
| `_V2` | inside corner of a room, 2 studs along each wall | 2 x 2 x 0.5 | 56 |
| `_V3` | outside corner of a building, 2 studs along each wall | 2.25 x 2.25 x 0.5 | 56 |
| `_V4` | quarter circle flat on the wall, radius 2 to the middle of the strip | 2.25 x 0.25 x 2.25 | 256 |
| `_V5` | end piece, closed on the right seen from the front; turn it half round for the left | 1 x 0.27 x 0.54 | 40 |

- **Any length:** stretch `_V1` along its length only (`Size.X` of `Back` and `Glow` together). Use one long piece instead of many short ones: fewer parts.
- **Square corners flat on a wall** (window and door frames): let two straight pieces meet, no extra piece needed.
- **Placing the corners** (from the middle of the piece, x to the right seen from the front, y backwards): the corner of the wall is at x +1, y +1 for `_V2` and at x +0.875, y -0.875 for `_V3`. The middle of `_V4`'s circle is at x -1.125, z -1.125 from the middle of the piece.
- **Night only:** give `Glow` the tag `NeonSign` and the attribute `NeonColor`; `LightingController` does the rest.
- **RGB, slowly changing colour:** add the attribute `NeonEffect` = `"Cycle"`. Only on a few strips: every one of them is updated 20 times a second, and each starts at its own colour, so a line of several pieces won't match. `"Flicker"` gives a broken neon tube.
- **Real light:** none. The strips glow but don't light the wall; add a `PointLight` here and there if a place needs it.

## Colours
The glow has no texture: only change the `Color` of the `Glow` part (and of its light, if it has one). One mesh does all colours. Any other colour works too.

| Colour | RGB |
|---|---|
| white | 255, 244, 225 |
| cool white | 225, 244, 255 |
| orange | 255, 150, 50 |
| pink | 255, 60, 150 |
| purple | 165, 70, 255 |
| blue | 50, 125, 255 |
| cyan | 60, 215, 255 |
| green | 70, 240, 95 |
| red | 255, 45, 45 |

- No collision, no words, no brand. Previews are Blender pictures with extra lights and a soft glow added; Roblox will look different. Not tested in Roblox or on a phone.
- **Before importing:** ask the open questions in `Assets/Props/ASK_BEFORE_IMPORT.md`.

# Shin_Banner

Hanging Japanese shop signs for the Shinbaya buildings, after Maaz's pictures. 13 single signs, lit on both sides. They are separate models: the map script hangs them on the buildings, so no two buildings look alike.

| File | Shape | Board in studs | Word | Colours in the preview (board, letters) |
|---|---|---|---|---|
| `_V1` | tall | 8.5 x 30 | ramen | red, white |
| `_V2` | tall | 8.5 x 30 | karaoke | blue, white |
| `_V3` | tall | 8.5 x 30 | izakaya (pub) | white, black |
| `_V4` | small | 8.5 x 16.5 | sushi | yellow, red |
| `_V5` | wide | 15 x 7 | game | pink, white |
| `_V6` | square | 6 x 6 | medicine | red, white |
| `_V7` | square | 6 x 6 | sake | blue, white |
| `_V8` | square | 6 x 6 | sushi | green, white |
| `_V9` | square | 6 x 6 | cafe | white, black |
| `_V10` | square | 6 x 6 | game | pink, white |
| `_V11` | round | 7.5 round | sake | red, white |
| `_V12` | round | 7.5 round | medicine | white, black |
| `_V13` | round | 7.5 round | good luck | yellow, red |

- **Size:** 1.3 studs deep; the brackets add 1.1 studs on the wall side. **Triangles:** 211 to 507. No collision.
- **Parts:** `Frame`, `Bracket`, `Glow` (the board) and `Letters`. `Glow` and `Letters` are plain Neon: set their `Color`, any two colours work. The files come in red with white letters.
- **Colours (RGB):** red 230, 15, 13; blue 10, 107, 242; white 255, 242, 224; yellow 255, 194, 26; pink 255, 56, 148; green 20, 158, 56; black 8, 8, 9.
- **Without words:** leave out `Letters`.
- **Hanging it sticking out:** the brackets are on the left (-X) seen from the front (-Y). Turn the sign so that -X points at the wall. The wall is half the full width from the middle: (board width + 1.1) / 2 studs.
- **Flat on a wall:** leave out `Bracket` and put the back on the wall; the middle of the board is then 0.55 studs to the right of the pivot.
- **Limits:** `SHINBAYA_BUILDINGS.md` allows 1.20 m (4.3 studs) past the front wall above 5 m. At full size the tall signs stick out 9.6 studs, the wide one 16.1. Inside the limit: flat on the wall, or made smaller (tall x 0.44, square x 0.6, round x 0.5). Nothing on the sides, where neighbours stand 0.33 m apart.
- **Stacks:** hang 3 to 5 square or 3 round signs above each other, 0.4 studs apart.
- **Random look that worked in the preview:** two to four columns per front, from about 20 studs up to between 85 and 155, mostly tall signs and stacks, not the same sign twice in a row, about a third in other colours.
- **Night only:** tag `Glow` and `Letters` `NeonSign` and set the Color3 attribute `NeonColor` to each part's colour.
- The letter shapes come from `letters.py` (`letters.json`); build.py only reads the json. To add a word, add its letters there and a line in `SIGNS`.
- Previews are Blender pictures with a soft glow added. Not tested in Roblox or on a phone. No brands.
- **Before importing:** ask the open questions in `Assets/Props/ASK_BEFORE_IMPORT.md`.

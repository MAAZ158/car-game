# Race_Gate

Start and finish gate for races (`brief.txt`, `NEW_PROPS_LIST.md`), one variant. 20.00 x 1.20 x 8.00 m (71.4 x 4.3 x 28.6 studs), origin in
the middle, front -Y, pivot at the foot. Plain palette colours, no texture sheet.

- **Free passage:** width 18 m = **64 studs** (|x| < 9.0), height 6 m = **21 studs**: nothing with |x| < 9.0 below z 6.0 (asserted in `build.py`).
- **Towers** (|x| 9.08..9.92): four columns, four X-braces with level bars between them on every side, collar at z 6.0..6.2, cap, tapered foot.
- **Beam** (z 6.1..7.8): four long bars, zigzag of 14 bars on the back, lighter zigzag underneath, plain dark back plate, six struts to the sign.
- **Sign:** one blank panel **x -8.75..8.75, z 6.35..7.80, front face at y -0.56 (facing -Y), 0.12 deep**; the game writes on it.
- **Light:** white in the model, **one colour set by the game** for the whole `Neon` part (sign frame and the tower lines).

| Part | Material | Collision | Triangles |
|---|---|---|---|
| `Post_L`, `Post_R` | black steel 30, 30, 33 (rough 0.45, metal) | Box | 342 each |
| `Beam` | darker steel 20, 20, 22 | none | 311 |
| `Sign` | 14, 14, 15, blank | none | 12 |
| `Neon` | Neon, white | none | 216 |

Total 1,223 of 1,500. Cars only hit the towers. All pieces are joined by thin hidden slivers inside columns, feet, collars, bars, plate and sign.

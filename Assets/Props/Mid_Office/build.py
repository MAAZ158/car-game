# Midtown office tower after the owner's picture: dark blue glass walls, pale stone pillars, a silver line at every floor, high clear glass lobby with a real lobby inside.
# Above the lobby no rooms (MIDTOWN_BUILDINGS.md): lit windows are panes on the glass, warm cream (pane_lit) and a few soft silver-blue (Trim_Light).
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Building"))
from building import *
own(wall=(30, 40, 60, "plain"), wall2=(228, 217, 198, "plain"), trim=(196, 199, 204, "plain"), base=(196, 188, 174, "stone"), roof=(62, 64, 68))
b = Building(16.80, 12.88, [6.0, 23.8], parapet=1.0, glow_lines=False)          # the seven office floors are one wall: no rooms there, floor rings below
FRONT, SIDE = [2.6, .9, 8.4, .9, 2.6], [2.0, .8, 6.0, .8, 2.0]                   # glass corner, pillar, glass, pillar, glass corner
PANES = {"front": [2, 5, 2], "back": [2, 5, 2], "right": [1, 3, 1], "left": [1, 3, 1]}
b.face("front", 0, [("glass", 2.6, 1), ("stone", .9), ("glass", 3.1, 2), ("door", 2.2), ("glass", 3.1, 2), ("stone", .9), ("glass", 2.6, 1)])
for f in ("right", "left"): b.face(f, 0, [("glass", 2.0, 1), ("stone", .8), ("glass", 6.0, 2), ("stone", .8), ("glass", 2.0, 1)])
b.face("back", 0, [("stone", 1)])
for f in ("front", "right", "left", "back"): b.face(f, 1, [("stone", 1)])
b.room(0, "lobby")
rng = np.random.RandomState(7); Z = [0]+[6.0+3.4*i for i in range(8)]
for z in Z[2:-1]: b.body.box("trim", (-b.w-.06, -b.d-.06, z-.05), (b.w+.06, b.d+.06, z+.04))    # silver ring at every floor, one box round the tower
for face in ("front", "right", "back", "left"):
    H = b.half(face); P = FRONT if face in ("front", "back") else SIDE; k = 2*H/sum(P); edges = [-H]
    for p in P: edges.append(edges[-1]+p*k)
    for i in (1, 3): b.on(face, b.body, "wall2", edges[i], edges[i+1], -.02, .09, 0, b.top-.02)          # pale stone pillar, lobby to roof
    for (a, c), n in zip(((edges[0], edges[1]), (edges[2], edges[3]), (edges[4], edges[5])), PANES[face]):
        s = (c-a)/n
        for j in range(1, n if face != "back" else 1): b.on(face, b.body, "trim", a+s*j-.035, a+s*j+.035, -.02, .05, Z[1], Z[-1])   # silver mullion
        for j in range(n):
            f = 1
            while f < 8:                                                            # lit panes; stacked ones are one box, the rings cover the joins
                r = rng.rand(); n = 1
                if r < .24:
                    while f+n < 8 and rng.rand() < .5: n += 1
                    piece, c = (b.body, "pane_lit") if r < .19 else (b.light, None)
                    b.on(face, piece, c, a+s*j+.08, a+s*(j+1)-.08, -.02, .025, Z[f]+.14, Z[f+n]-.10)
                f += n
b.finish()

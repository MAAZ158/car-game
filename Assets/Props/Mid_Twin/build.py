# Midtown twin towers after Maaz's picture: two rounded towers of dark blue glass, silver lines and rings, bronze glass lobbies with real furniture,
# two curved glass bridges (undersides 24 and 46 m, MIDTOWN_BUILDINGS.md; the picture has three). The 19.60 m between the towers stays free for a road.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Midtown"))
from midtown import *
t = Tower(); B, R, L = t.body, t.rooms, t.light
H, CR, LOW, FLOOR, N = 8.10, 3.2, 6.0, 3.6, 16; ROOF = LOW+N*FLOOR; X = 18.2      # half width of the glass, corner radius, lobby, floors; towers at x = -18.2 and 18.2
path = rounded(H, H, CR, 4); bays = ([7]+[1]*4)*4
for k, dx in enumerate((-X, X)):
    marks = [(p, len(p.v)) for p in (B, R, L)]                       # build the tower in the middle, then move it to its place
    B.glass(path, bays, LOW, FLOOR, N, ["floor_a", "floor_b", "floor_c"], 31+k)      # no modelled bars: the ones painted on the glass are enough (triangle limit)
    for i in range(1, N):
        z = LOW+i*FLOOR
        if i % 4 == 0: ring(B, path, z); glow_line(L, path, z-.30)
        else: floor_line(B, path, z)
    B.loft("alu", path, [(-.02, ROOF-.12), (.20, ROOF+.05), (.20, ROOF+.80)], cap="roof"); glow_line(L, path, ROOF-.06)
    lobby(t, path, H, CR, 4.0, "bronze")
    for p, n in marks:
        for v in p.v[n:]: v.x += dx

# ---- curved glass bridges: pale deck with a light line under it, tinted glass sides, silver roof; bowed towards the street
G0, G1, M = X-H+.30, -(X-H+.30), 9                                    # ends 30 cm inside the towers' glass
def bridge(z):
    xs = np.linspace(G1, G0, M); bow = lambda x: -1.2*(1-(x/G0)**2)
    sec = lambda x: [(x, bow(x)+y) for y in (-1.6, 1.6)]
    faces, glow = [], []
    for a, b in zip(xs[:-1], xs[1:]):
        (af, ak), (bf, bk) = sec(a), sec(b); s = ((b-a)**2+(bow(b)-bow(a))**2)**.5
        quad = lambda p, c, v0, v1: (p, B.uvs(c, [0, s, s, 0], [v0, v0, v1, v1]))
        faces += [quad([(*ak, z), (*bk, z), (*bf, z), (*af, z)], "deck", 0, 3.2),                                   # underside
                  quad([(*af, z), (*bf, z), (*bf, z+.45), (*af, z+.45)], "alu", 0, .45), quad([(*bk, z), (*ak, z), (*ak, z+.45), (*bk, z+.45)], "alu", 0, .45),
                  quad([(*af, z+.45), (*bf, z+.45), (*bf, z+2.85), (*af, z+2.85)], "rail", 0, 2.4), quad([(*bk, z+.45), (*ak, z+.45), (*ak, z+2.85), (*bk, z+2.85)], "rail", 0, 2.4),
                  quad([(*af, z+2.85), (*bf, z+2.85), (*bf, z+3.3), (*af, z+3.3)], "alu", 0, .45), quad([(*bk, z+2.85), (*ak, z+2.85), (*ak, z+3.3), (*bk, z+3.3)], "alu", 0, .45),
                  quad([(*af, z+3.3), (*bf, z+3.3), (*bk, z+3.3), (*ak, z+3.3)], "roof", 0, 3.2)]
        c, d = (a, bow(a)-1.62), (b, bow(b)-1.62); glow.append(([(*c, z+.08), (*d, z+.08), (*d, z+.18), (*c, z+.18)], [(.5, .5)]*4))   # light line along the street side
    B.skin(faces); L.skin(glow)
for z in (24.0, 46.0): bridge(z)
t.finish()

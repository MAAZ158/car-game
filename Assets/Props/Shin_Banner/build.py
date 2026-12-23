# Hanging signs for the Shinbaya buildings after Maaz's picture, sizes in studs from it. Lit on both sides (-Y and +Y); the brackets reach the wall on the left (-X).
# One plain colour per part, so every sign takes any colours. Glow = board, Letters = words; leave Letters out for a sign without words.
import sys, os, json; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriLamps"))
from kit import *
import bmesh
ST = .28; ABC = json.load(open(os.path.join(ROOT, "letters.json")))
SIGNS = [("tall", "ラーメン"), ("tall", "カラオケ"), ("tall", "居酒屋"), ("small", "寿司"), ("wide", "ゲーム"), ("square", "薬"), ("square", "酒"), ("square", "寿司"), ("square", "カフェ"), ("square", "ゲーム"), ("round", "酒"), ("round", "薬"), ("round", "寿")]
SIZE = {"tall": (8.5, 30), "small": (8.5, 16.5), "wide": (15, 7), "square": (6, 6), "round": (7.5, 7.5)}
D, RIM, GAP = .65, .4, 1.1                                             # half depth, frame width, distance to the wall
kind, word = SIGNS[VARIANT-1]; w, h = SIZE[kind]; F, K, G, L = Faces(), Faces(), Faces(), Faces()
def add(P, pts, n): P.add([Vector(p)*ST for p in pts], [(0, 0)]*len(pts), n)
def outline(i): return [((w/2-i)*cos(a), (h/2-i)*sin(a)) for a in (2*pi*(j+.5)/20 for j in range(20))] if kind == "round" else [(x*(w/2-i), z*(h/2-i)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
o, r = outline(0), outline(RIM); n = len(o)
for j in range(n):
    m = (j+1) % n; a, b, c, d = o[j], o[m], r[m], r[j]; out = Vector((a[0]+b[0], 0, a[1]+b[1])) if kind == "round" else Vector((b[1]-a[1], 0, a[0]-b[0]))
    add(F, [(a[0], -D, a[1]), (b[0], -D, b[1]), (b[0], D, b[1]), (a[0], D, a[1])], out)
    for s in (-1, 1): add(F, [(p[0], s*D, p[1]) for p in (a, b, c, d)], Y*s); add(F, [(d[0], s*D, d[1]), (c[0], s*D, c[1]), (c[0], s*(D-.2), c[1]), (d[0], s*(D-.2), d[1])], -out)
def sliver(P, p):
    """joins the pieces of a glowing part inside the box: straight back to the middle, then to the centre, so nothing shows in front"""
    p = Vector(p); m = Vector((p.x, 0, p.z)); add(P, [p, p+Z*.02, m], X); add(P, [m, m+Z*.02, (0, 0, 0)], Y)
# letters, one below the other on tall signs, side by side on the others
cols = len(word) if kind in ("wide", "square") else 1; rows = len(word) if cols == 1 else 1; IW, IH = w-2*RIM, h-2*RIM; e = min(IW/cols, IH/rows)*(.92 if cols > 1 else .74 if kind in ("tall", "small") else .66); step = (min(IW/cols, e*1.12), min(IH/rows, e*1.28))
if len(word) == 1: e = min(IW, IH)*(.60 if kind == "round" else .76)
for s in (-1, 1):
    q = [(p[0], s*(D-.2), p[1]) for p in r]; add(G, q, Y*s); sliver(G, q[0])
    for i, ch in enumerate(word):
        cx, cz = ((i-(cols-1)/2)*step[0], 0) if cols > 1 else (0, ((rows-1)/2-i)*step[1]); t = ABC[ch]; k = e*(.72 if ch == "ェ" else 1); cz -= e*.13*(ch == "ェ"); dash = ch == "ー" and rows > 1      # the long sound mark stands upright in upright words
        V = [((x, y) if not dash else (y, -x)) for x, y in t["v"]]; P3 = [((cx+x*k)*(1 if s < 0 else -1), s*(D-.12), cz+y*k) for x, y in V]
        if s > 0 and cols > 1: P3 = [(-((cx)+x*k), s*(D-.12), cz+y*k) for x, y in V]
        par = list(range(len(V)))                                      # strokes that hang together
        def root(a):
            while par[a] != a: a = par[a]
            return a
        for f in t["f"]: add(L, [P3[j] for j in f], Y*s); par[root(f[0])] = root(f[1]); par[root(f[1])] = root(f[2])
        for a in {root(f[0]) for f in t["f"]}: sliver(L, P3[a])
# brackets: arm, wall plate, cable
def box(x0, x1, y, z0, z1):
    v = [(x, yy, z) for x in (x0, x1) for yy in (-y, y) for z in (z0, z1)]
    for f, nn in (((0, 1, 3, 2), -X), ((4, 5, 7, 6), X), ((0, 1, 5, 4), -Y), ((2, 3, 7, 6), Y), ((0, 2, 6, 4), -Z), ((1, 3, 7, 5), Z)): add(K, [v[j] for j in f], nn)
for z in ((-h*.36, h*.36) if h > 10 else (-1.6, 1.6) if kind != "round" else (-1.0, 1.0)):
    q = 1 if h > 10 else .6; box(-w/2-GAP+.15, -w/2+(.35 if kind == "round" else .05), .22*q, z-.22*q, z+.22*q); box(-w/2-GAP, -w/2-GAP+.2, .45*q, z-.8*q, z+.8*q)
for name, P_ in (("Frame", F), ("Bracket", K), ("Glow", G), ("Letters", L)):
    ob = part(name, [P_.obj(name)]); bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(ob.data); bm.free(); ob.data.set_sharp_from_angle(angle=radians(40))

# Ginmon department store after Maaz's picture: rounded glass corners, three tall glowing panels between marble, bronze canopy band, shop hall and four floors of shop rooms.
# The kit's walls are straight, so this building has its own shell (the same way as Gin_Hotel); sheets, furniture and export come from the kit.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Building"))
from building import *
b = Building(36.4, 19.6, [5.6]); B, R, L, PN = b.body, b.rooms, b.light, b.panels; b.body.fix["base"] = "wall"
XI, XC, XW, YF, YA, YS, YB = 11.7, 14.4, 17.4, -9.0, -6.0, -5.0, -2.9        # corner glass: inner edge, start of the curve, side wall; front, end of the curve, end of the side glass, front of the solid house
Z = [5.6+3.8*i for i in range(5)]; ROOF, TOP = Z[4], 22.26
def path(o, n=4, x0=XI, y1=YS):
    """line along the wing's glass, o metres in front of it: front, round corner, side"""
    r = XW-XC+o; return [(x0, YF-o)]+[(XC+r*sin(a), YA-r*cos(a)) for a in np.linspace(0, pi/2, n+1)]+[(XW+o, y1)]
def plate(piece, colour, o, z0, z1, x0=XI, y1=YS, back=YB): p = path(o, 4, x0, y1); piece.prism(colour, p+[(p[-1][0], back), (x0, back)], z0, z1, "z")
def ribbon(piece, colour, p, q, z0, z1):
    """thin wall between the lines p and q"""
    n = len(p); v = [(x, y, z) for x, y, z in [(*a, z) for z in (z0, z1) for a in p+q]]; i = range(n-1); m = 2*n
    piece.solid(colour, v, [(k, k+1, n+k+1, n+k) for k in i]+[(m+k, m+k+1, m+n+k+1, m+n+k) for k in i]+[(k, k+1, m+k+1, m+k) for k in i]+[(n+k, n+k+1, m+n+k+1, m+n+k) for k in i]+[(0, n, m+n, m), (n-1, m-1, m+m-1, m+n-1)])
def open_ends(piece, make):
    """builds with make() and leaves out the level faces at its ends: they are hidden"""
    a = len(piece.f); k0 = len(piece.solids); make(); keep = [i for i in range(a, len(piece.f)) if abs(normal(piece, piece.f[i]).z) < .5]
    piece.f[a:], piece.uv[a:] = [piece.f[i] for i in keep], [piece.uv[i] for i in keep]; piece.solids[k0:] = [(a, len(piece.f))]
def normal(piece, f): v = piece.v; return (v[f[1]]-v[f[0]]).cross(v[f[2]]-v[f[0]]).normalized()
def post(x, y, z0, z1, w=.09, colour="trim"): open_ends(B, lambda: B.box(colour, (x-w/2, y-w/2, z0), (x+w/2, y+w/2, z1)))
def panel(x0, x1, y, z0, z1, s=1.5, face="front"):
    """glowing panel; wide ones are mirrored in the middle so the pattern runs on"""
    k = max(1, round((x1-x0)/(2.97*s))); w = (x1-x0)/k
    for i in range(k):
        a, c = x0+w*i, x0+w*(i+1); n, f = len(PN.v), len(PN.f); q = ((a, z0), (c, z0), (c, z1), (a, z1)); PN.v += [Vector((u, y, z) if face == "front" else (y, u, z)) for u, z in q]; PN.f.append([n, n+1, n+2, n+3]); PN.solids.append((f, f+1))
        uu = min(1, w/(2.97*s))*.80; U = (.10, .10+uu) if i % 2 == 0 else (.10+uu, .10); PN.uv.append([(U[0], 0), (U[1], 0), (U[1], (z1-z0)/2.395/s*.8), (U[0], (z1-z0)/2.395/s*.8)])

def right_half():
    # ---- closed house at the back, rows of marble with bronze joints
    H = [0]+Z+[TOP]
    for z0, z1 in zip(H, H[1:]): open_ends(B, lambda: B.box("wall", (0, YB, z0), (XW, 9.75, z1)))
    for x in (0, 5.8, 11.6): B.box("trim", (x-.04, 9.7, .1), (x+.04, 9.8, TOP-.05)) if x else None
    for z in Z[1:]: B.box("trim", (XW-.05, YB, z-.03), (XW+.04, 9.77, z+.03))
    B.box("trim", (0, YB-.05, TOP-.05), (XW+.05, 9.79, TOP+.1)); B.box("trim", (0, YB, 0), (XW+.05, 9.79, .16)); B.box("roof", (0, YB+.2, TOP+.05), (XW-.2, 9.55, TOP+.14))
    # ---- side: glowing strip between the glass and the marble
    B.box("wall2", (XW-.28, YS, 0), (XW+.02, YB+.05, TOP-.3)); panel(YS+.14, YB-.12, XW+.03, Z[0]+.02, TOP-.45, 1.5, "side"); B.box("trim", (XW-.1, YS+.1, 0), (XW+.04, YB, 5)); [open_ends(B, lambda: B.box("trim", (XW, y-.07, 0), (XW+.12, y+.07, 5))) for y in (-4.4, -3.95, -3.5)]
    for y in (YS+.05, YB-.03): open_ends(B, lambda: B.box("trim", (XW-.1, y-.1, 0), (XW+.10, y+.1, TOP-.2)))
    B.box("trim", (XW-.1, YS, TOP-.47), (XW+.1, YB+.05, TOP-.2))
    # ---- rounded corner: bands between the floors, window bars, stepped top
    for i, z in enumerate(Z):
        if i: plate(B, "trim", .16, z-.32, z); plate(L, None, .05, z-.39, z-.31)
    xs = [XI+.06, XI+(XC-XI)/2, XC]
    for lo, hi in ((0, 5.0), (Z[0]-.05, ROOF)):
        for x in xs: post(x, YF, lo, hi)
        for p in (path(0)[2], path(0)[4], path(0)[5], (XW, YS+.02)): post(*p, lo, hi)
    plate(B, "wall", 0, ROOF-.02, 21.5); plate(B, "trim", .06, 21.45, 21.6); plate(B, "wall", -.7, 21.58, 22.0); plate(B, "trim", -.64, 21.98, 22.1); plate(B, "roof", -.95, 22.08, 22.13); plate(L, None, -.62, 21.6, 21.67)
    # ---- marble between the panels, floor by floor
    for z0, z1 in zip(Z, Z[1:]+[TOP]): open_ends(B, lambda: B.box("wall", (0, YF-.1, z0-(.1 if z0 == Z[0] else 0)), (XI+.02, YB+.05, z1)))
    for z in Z[1:]: B.box("trim", (2.5, YF-.17, z-.05), (7.5, YF-.05, z+.05))
    B.box("trim", (0, YF-.17, TOP-.05), (XI+.05, YB, TOP+.1)); B.box("roof", (0, YF+.1, TOP+.05), (XI-.15, YB+.3, TOP+.14))
    for x in (2.82, 7.18): L.box(None, (x-.03, YF-.15, Z[0]+.1), (x+.03, YF-.08, TOP-.1))
    tall(7.4, XI)
    # ---- ground floor: bronze piers, glass front, hall
    B.box("wall2", (6.9, YF-.02, 0), (7.9, YF+1.0, 5.0))
    for x in (6.95, 7.4, 7.85): open_ends(B, lambda: B.box("trim", (x-.1, YF-.14, 0), (x+.1, YF+.05, 5.0)))
    for x in (7.18, 7.62): L.box(None, (x-.03, YF-.06, .3), (x+.03, YF-.01, 4.9))
    for x in (9.15, 10.4): post(x, YF, 0, 5.0)
    B.prism("trim", path(.12, 4, 0)+[(XW+.12, YB+.03), (0, YB+.03)], 0, .035, "z")
    hall(); [corner(i+1, Z[i], Z[i+1]-.32) for i in range(4)]
def tall(x0, x1):
    """tall glowing panel in a bronze frame"""
    y = YF-.1; B.box("wall2", (x0+.05, y-.06, Z[0]-.05), (x1-.05, y+.05, TOP)); panel(x0+.2, x1-.2, y-.07, Z[0]+.02, TOP-.15)
    for x in (x0+.1, x1-.1): B.box("trim", (x-.11, y-.16, Z[0]-.05), (x+.11, y+.05, TOP+.14))
    B.box("trim", (x0+.1, y-.15, TOP-.17), (x1-.1, y+.05, TOP+.14))
def lamp(r, x, y, s=.42, drop=.7): h = r.z1-r.z0; r.b("gold", x-.02, y-.02, h-drop, x+.02, y+.02, h+.02); r.cyl("lampshade", x, y, h-drop-.3, h-drop+.02, s, s*1.15, 10)
def bags(r, x, y, w=1.8):
    """display table with bags"""
    r.b("wood", x-w/2, y-.4, 0, x+w/2, y+.4, .72); r.b("white", x-w/2-.05, y-.45, .71, x+w/2+.05, y+.45, .8)
    for i, (c, h) in enumerate((("cognac", .36), ("navy", .28), ("red", .4))): q = x+(i-1)*w*.3; r.b(c, q-.17, y-.11, .79, q+.17, y+.11, .8+h)
def chairs(r, x, y, c, face=1):
    for q in (-1, 1): a = x+q*1.0; r.b(c, a-.36, y-.35, 0, a+.36, y+.35, .44); R.box(c, (a-.36, y+face*.2, r.z0+.4), (a+.36, y+face*.36, r.z0+.9))
def hall():
    p = lambda o: path(o, 4, 0)+[(XW+o, YB+.02), (0, YB+.02)]
    R.prism("floor", p(-.12), .005, .07, "z"); R.prism("ceiling", p(-.28), 4.58, 4.66, "z"); R.box("plaster", (0, YB-.12, .04), (XW-.2, YB+.01, 4.62)); R.box("plaster", (XW-.36, YS+.02, .04), (XW-.27, YB, 4.62)); plate(L, None, .05, 4.63, 4.72, 0)
    r = Room(b, 0, 0, XW-.4, YF+.2, YB-.12, .07, 4.62, 0)
    for x, w in ((4.6, 3.0), (9.4, 3.0), (14.2, 3.6)): r.wall_shelf(x, w, 2.5); L.box(None, (x-w/2, r.y1-.33, 2.63), (x+w/2, r.y1-.25, 2.70))
    for x, y in ((3.6, YF+3.4), (9.4, YF+2.4), (13.4, YF+2.6)): bags(r, x, y, 2.0); lamp(r, x, y, .5, .9)
    for x in (5.9, 8.6, 14.9): r.plant(x, YF+.95, 2.0)
    chairs(r, 13.6, YF+4.6, "navy")
def corner(f, z0, z1):
    """shop room behind the round glass, another one on every floor"""
    p = lambda o: path(o)+[(XW+o, YB+.02), (XI, YB+.02)]
    R.prism("boards", p(-.12), z0-.04, z0+.03, "z"); R.prism("ceiling", p(-.28), z1-.13, z1-.05, "z"); R.box("plaster", (XI, YB-.12, z0), (XW-.2, YB+.01, z1-.06)); R.box("plaster", (XW-.36, YS+.02, z0), (XW-.27, YB, z1-.06)); R.box("plaster", (XI-.02, YF+.2, z0), (XI+.06, YB, z1-.06))
    r = Room(b, f, XI+.1, XW-.4, YF+.2, YB-.12, z0+.03, z1-.05, 0); x, y = 14.4, YF+2.6; r.plant(XI+.75, YF+.9, 1.8)
    if f in (1, 3): r.wall_shelf(x, 4.2, 2.4); bags(r, x-.2, y, 1.9); lamp(r, x, y); chairs(r, x, y+1.7, "cream" if f == 1 else "cognac")
    elif f == 2:
        r.wall_shelf(x, 4.2, 2.4, "bottles"); r.b("wood", x-1.3, y-.45, .68, x+1.3, y+.45, .76); r.b("dark", x-.9, y-.1, 0, x+.9, y+.1, .7); [r.chair(x+q, y+s*.8, "navy", s) for q in (-.7, .7) for s in (-1, 1)]; [lamp(r, x+q, y, .26, .9) for q in (-.7, .7)]
    else:
        R.box("slats", (x-2.1, r.y1-.06, r.z0), (x+2.1, r.y1+.02, r.z1-.3)); r.sofa(x, y+1.5, "cream", 2.2); r.b("wood", x-.5, y, 0, x+.5, y+.5, .38); [r.sofa(x+q, y-.1, "navy", .8) for q in (-1.6,)]; [R.turned("lampshade", [(0, -.24), (.21, -.1), (.21, .1), (0, .24)], (x+q, y+w, r.z1-d), 8) or r.b("gold", x+q-.012, y+w-.012, r.z1-r.z0-d+.2, x+q+.012, y+w+.012, r.z1-r.z0+.02) for q, w, d in ((-.7, 0, .8), (.1, .5, 1.1), (.9, -.1, .7))]

def shell():
    right_half(); [p.mirror() for p in (B, R, L, PN)]
    tall(-2.55, 2.55); B.box("trim", (-.04, 9.7, .1), (.04, 9.8, TOP-.05))
    # ---- canopy band round the front and the corners
    def whole(o): h = path(.8+o, 4, XI, YB+.03); return [(-x, y) for x, y in h[::-1]]+h
    B.prism("trim", whole(-.10), 4.7, 4.95, "z"); B.prism("trim", whole(0), 4.93, 5.52, "z"); B.prism("trim", whole(-.10), 5.5, 5.6, "z"); ribbon(L, None, whole(-.16), whole(-.02), 4.86, 4.97); L.box(None, (13, YF-.67, 4.72), (13.1, YF, 4.92))      # the last one lies inside the canopy and ties its light line to the others
    # ---- entrance
    for x in (-5.9, -4.6, -3.0, -1.5, 0, 1.5, 3.0, 4.6, 5.9): post(x, YF, 0, 4.8, .18 if abs(x) == 3 else .09)
    B.box("trim", (-3.0, YF-.08, 3.3), (3.0, YF+.08, 3.48)); [B.box("black", (x-.02, YF-.10, .9), (x+.02, YF-.02, 2.1)) for x in (-1.445, -.055, .055, 1.445)]
    r = Room(b, 0, -3, 3, YF+.2, YB-.12, .07, 4.62, 1); R.box("slats", (-2.6, r.y1-.06, .06), (2.6, r.y1+.02, 4.3)); r.desk(0, r.y1-1.3, 3.0)
    R.ring("lampshade", (0, YF+2.6, 3.7), 1.3, .15, 16); [R.bar("gold", (1.3*cos(a), YF+2.6+1.3*sin(a), 3.7), (.1*cos(a), YF+2.6+.1*sin(a), 4.62), .03) for a in (0, 2.1, 4.2)]
def prune():
    """faces nobody sees: undersides on the floors, backs of the room walls"""
    fl = [.07]+[z+.03 for z in Z[:4]]
    for piece, hide in ((R, lambda n, c: (n.z < -.9 and any(-.09 < c.z-z < .16 for z in fl)) or (n.y > .9 and c.y > YB-.10)), (B, lambda n, c: (n.z < -.9 and c.z < .01) or (n.y > .9 and abs(c.y-YB) < .06))):
        f2, u2, s2 = [], [], []
        for a, e in piece.solids:
            k = [i for i in range(a, e) if not hide(normal(piece, piece.f[i]), sum((piece.v[j] for j in piece.f[i]), Vector())/len(piece.f[i]))]
            if k: s2.append((len(f2), len(f2)+len(k))); f2 += [piece.f[i] for i in k]; u2 += [piece.uv[i] for i in k]
        used = sorted({i for g in f2 for i in g}); new = {i: k for k, i in enumerate(used)}; piece.v = [piece.v[i] for i in used]; piece.f, piece.uv, piece.solids = [[new[i] for i in g] for g in f2], u2, s2
b._shell, b._rooms, b._prune = shell, lambda: None, prune
b.finish()

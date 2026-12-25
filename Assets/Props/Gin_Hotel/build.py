# Ginmon hotel after Maaz's picture: two glass wings with rounded corners and balconies, glowing panels in the middle, curved bronze canopy, lobby and five floors of rooms.
# The kit's walls are straight, so this building has its own shell; sheets, furniture and export come from the kit.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Building"))
from building import *
b = Building(56, 22.4, [6.2]); B, R, L, PN = b.body, b.rooms, b.light, b.panels; b.body.fix["base"] = "wall"
XI, XC, XW, YF, YA, YS, YB = 10.6, 24.1, 27.1, -9.7, -6.7, -5.2, -2.5        # wing: inner edge, start of the corner, side wall; front, end of the corner, end of the side glass, front of the solid house
Z = [6.2+3.95*i for i in range(6)]; ROOF = Z[5]                              # floors over the canopy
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
    H = [0]+Z[:]+[27.4]; H[1:7] = [Z[i] for i in range(6)]
    for z0, z1 in zip(H, H[1:]): open_ends(B, lambda: B.box("wall", (0, YB, z0), (XW, 11.15, z1)))
    for x in (5.5, 16.2): B.box("trim", (x-.04, 11.1, .1), (x+.04, 11.2, 27.3))
    B.box("trim", (XW-.05, 8.4, .1), (XW+.04, 8.5, 27.3))
    for z in (Z[1], Z[3]): B.box("trim", (XW-.05, YB, z-.03), (XW+.04, 11.17, z+.03))
    # ---- side: glowing strip between the glass and the marble
    B.box("wall2", (XW-.28, YS, 0), (XW+.02, YB+.05, 27.0)); panel(YS+.14, YB-.12, XW+.03, Z[0]+.02, 26.1, 1.5, "side")
    for y in (YS+.05, YB-.03): open_ends(B, lambda: B.box("trim", (XW-.1, y-.1, 0), (XW+.10, y+.1, 27.05)))
    # ---- wing: slabs, balconies, window bars, roof edge
    for i, z in enumerate(Z):
        if i: plate(B, "trim", .42 if i < 5 else .30, z-.34, z); plate(L, None, .05, z-.41, z-.33)
        if i < 5:
            ribbon(B, "pane", path(.32), path(.36), z-.02, z+.5); ribbon(B, "trim", path(.30), path(.38), z+.92, z+1.0)
            for x, y in (path(.34)[0], (17.4, YF-.34), path(.34)[1], path(.34)[-2]): post(x+(.05 if x < 11 else 0), y, z-.02, z+.95, .05)
    xs = [XI+.08]+[XI+(XC-XI)*k/7 for k in range(1, 8)]
    for lo, hi in ((0, 5.4), (Z[0]-.05, ROOF)):
        for x in xs: post(x, YF, lo, hi)
        for p in (path(0, 4)[3], path(0, 4)[5], (XW, YS+.02)): post(*p, lo, hi)
    plate(B, "wall", 0, ROOF-.02, 27.0); plate(B, "trim", .07, 26.95, 27.1); plate(B, "roof", -.3, 27.08, 27.13); B.box("roof", (5.7, YF, 27.88), (XI-.2, YB, 27.93)); B.box("trim", (0, YB-.05, 27.3), (XW+.05, 11.19, 27.45)); B.box("roof", (0, YB+.2, 27.4), (XW-.2, 10.95, 27.48))
    # ---- bronze ribs and marble beside the entrance
    B.box("wall2", (8.0, YF-.02, 0), (XI+.02, YB, 5.4)); B.box("trim", (XW-.1, YS+.1, 0), (XW+.04, YB, 5.4)); [open_ends(B, lambda: B.box("trim", (XW, y-.07, 0), (XW+.12, y+.07, 5.4))) for y in (-4.5, -3.85, -3.2)]
    for k in range(4): x = 8.2+k*.74; open_ends(B, lambda: B.box("trim", (x-.1, YF-.16, 0), (x+.1, YF+.05, 5.4)))
    L.box(None, (8.9, YF-.06, .3), (8.98, YF-.01, 5.2)); L.box(None, (9.64, YF-.06, .3), (9.72, YF-.01, 5.2))
    # ---- middle: narrow strip in marble
    B.box("wall", (5.3, YF-.25, 6.1), (XI+.02, YB+.05, 27.75)); B.box("trim", (5.2, YF-.31, 27.7), (XI+.08, YB+.05, 27.9))
    B.box("wall2", (6.9, YF-.30, 6.15), (9.5, YF-.2, 27.4)); panel(7.03, 9.37, YF-.31, 6.22, 27.25)
    for x in (6.95, 9.45): B.box("trim", (x-.09, YF-.38, 6.15), (x+.09, YF-.2, 27.45))
    B.box("trim", (6.9, YF-.37, 27.27), (9.5, YF-.2, 27.45)); L.box(None, (6.2, YF-.29, 6.4), (6.28, YF-.23, 27.4))
    # ---- rooms: ground floor wing and five floors of suites
    room_shell(0, .045, 5.0)
    for i in range(5): room_shell(i+1, Z[i], Z[i+1]-.34)
def room_shell(f, z0, z1):
    p = lambda o: path(o)+[(XW+o, YB+.02), (XI, YB+.02)]; n = len(R.f)
    R.prism("floor" if f == 0 else "boards", p(-.12), z0-.04, z0+.03, "z"); R.prism("ceiling", p(-.28), z1-.13, z1-.05, "z"); R.box("plaster", (XI, YB-.12, z0), (XW-.2, YB+.01, z1-.06)); R.box("plaster", (XW-.36, YS+.02, z0), (XW-.27, YB, z1-.06)); R.box("plaster", (XI-.02, YF+.2, z0), (XI+.06, YB, z1-.06))
    if f == 0: plate(L, None, .05, 4.93, 5.02)
    r = Room(b, f, XI+.1, XW-.4, YF+.2, YB-.12, z0+.03, z1-.05, 0)
    def group(x, y, c, d):
        r.sofa(x, y, c, 2.0); r.b("wood", x-.5, y-1.35, 0, x+.5, y-.85, .38)
        for q in (-1, 1): a = x+q*1.45; r.b(d, a-.36, y-1.5, 0, a+.36, y-.8, .44); r.b(d, a+q*.24-.12, y-1.5, .4, a+q*.24+.12, y-.8, .88)
    def lamp(x, y, s=.42): h = r.z1-r.z0; r.b("gold", x-.02, y-.02, h-.7, x+.02, y+.02, h+.02); r.cyl("lampshade", x, y, h-1.0, h-.68, s, s*1.15, 10)
    if f == 0:
        for x in (14.2, 21.4): group(x, YF+3.6, "cream", "navy"); R.box("slats", (x-2.7, r.y1-.06, r.z0), (x+2.7, r.y1+.02, r.z1-.3)); lamp(x, YF+3.0, .7)
        for x in (11.7, 17.8, 24.0): r.plant(x, YF+1.0, 2.0)
        r.art(17.8, 0, 1.4, 1.6, 1.4)
    else:                                                                    # two suites: lounge and bedroom, swapped from floor to floor
        R.box("plaster", (18.7, YF+2.6, z0), (18.85, YB, z1-.06)); la, be = (14.7, 22.6) if f % 2 else (22.4, 14.7); c = ("cream", "cognac", "teal")[f % 3]
        group(la, YF+3.4, c, "navy"); R.box("slats", (la-1.95, r.y1-.06, r.z0), (la+1.95, r.y1+.02, r.z1-.2)); lamp(la, YF+2.7, .55); r.plant(la-2.9, YF+1.3, 1.7)
        y = r.y1; r.b("dark", be-.95, y-2.15, 0, be+.95, y, .32); r.b("white", be-.92, y-2.12, .30, be+.92, y-.1, .58); r.b(c, be-.94, y-2.14, .55, be+.94, y-1.35, .62); r.b("cognac", be-1.5, y-.08, 0, be+1.5, y+.02, 1.5); r.art(be, f, 1.7, .9, 1.75)
        for q in (-1.25, 1.25): r.b("wood", be+q-.2, y-.45, 0, be+q+.2, y, .5); r.cyl("lampshade", be+q, y-.22, .49, .85, .15, .10, 8)
        lamp(be, YF+2.7, .4)

def shell():
    right_half(); [p.mirror() for p in (B, R, L, PN)]
    # ---- the parts in the middle
    M = -10.35
    B.box("wall", (-5.4, M, 6.1), (5.4, YB+.05, 28.2)); B.box("trim", (-5.46, M-.05, 28.15), (5.46, YB+.05, 28.35)); B.box("wall2", (-4.6, M-.05, 6.15), (4.6, M+.05, 27.9)); panel(-4.44, 4.44, M-.06, 6.22, 27.7)
    for x in (-4.55, 4.55): B.box("trim", (x-.12, M-.14, 6.15), (x+.12, M+.05, 27.95))
    B.box("trim", (-4.6, M-.13, 27.72), (4.6, M+.05, 27.95))
    for x in (-5.05, 5.05): L.box(None, (x-.04, M-.05, 6.4), (x+.04, M+.01, 28.0))
    def crown(o): return [(-4.2-o, YB), (-4.2-o, -8.2), (-3.9-o*.8, -9.1-o*.6), (-3.0, -9.6-o), (3.0, -9.6-o), (3.9+o*.8, -9.1-o*.6), (4.2+o, -8.2), (4.2+o, YB)]
    B.prism("wall", crown(0), 28.3, 28.95, "z"); B.prism("trim", crown(.08), 28.93, 29.1, "z"); L.prism(None, crown(.05), 28.34, 28.42, "z")
    # ---- canopy round the whole front, its middle swings out
    def outline(o): h = [(0, -11.2-o), (8.6, -11.2-o), (9.6, -11.05-o), (10.2, -10.7-o)]+[(x, max(y, -10.25-o)) for x, y in path(.9+o, 4, 10.7, YB+.03)]; return h
    def whole(o): h = outline(o); return [(-x, y) for x, y in h[:0:-1]]+h
    L.box(None, (17, YF-.52, 5.01), (17.1, YF, 5.28))                              # inside the canopy: ties its light line to the lights of the wing
    B.prism("trim", whole(-.10), 5.0, 5.32, "z"); B.prism("trim", whole(0), 5.3, 6.12, "z"); B.prism("trim", whole(-.10), 6.1, 6.2, "z"); ribbon(L, None, whole(-.16), whole(-.02), 5.22, 5.34)
    # ---- entrance: glass front with a double door, floor, back wall, reception
    for x in (-8.0, -6.3, -4.6, -2.9, -1.45, 0, 1.45, 2.9, 4.6, 6.3, 8.0): post(x, YF, 0, 5.4, .16 if abs(x) in (2.9, 8.0) else .09)
    B.box("trim", (-2.9, YF-.07, 3.3), (2.9, YF+.07, 3.46))
    for x in (-1.395, -.055, .055, 1.395): B.box("black", (x-.02, YF-.10, .9), (x+.02, YF-.02, 2.1))      # door handles
    B.prism("trim", [(-x, y) for x, y in path(.12, 4, 8, YB+.03)[::-1]]+path(.12, 4, 8, YB+.03), 0, .035, "z")
    R.box("floor", (-8.05, YF+.1, .02), (8.05, YB+.02, .06)); R.box("ceiling", (-8.05, YF+.1, 4.87), (8.05, YB+.02, 4.95)); R.box("plaster", (-8.05, YB-.12, .04), (8.05, YB+.01, 4.9))
    for s in (-1, 1): R.box("plaster", (s*8.02, YF+.25, .04), (s*7.93, YB, 4.9))
    r = Room(b, 0, -7.8, 7.8, YF+.2, YB-.12, .06, 4.87, 1); R.box("slats", (-3.4, r.y1-.06, .06), (3.4, r.y1+.02, 4.5)); r.desk(0, r.y1-1.3, 3.6)
    for s in (-1, 1): r.sofa(s*5.4, YF+3.6, "cream", 2.0); r.b("wood", s*5.4-.5, YF+2.2, 0, s*5.4+.5, YF+2.7, .38); r.plant(s*6.9, YF+1.0, 2.1); r.art(s*5.6, s > 0, 1.9, 1.3, 1.5)
    R.ring("lampshade", (0, YF+3.0, 3.9), 1.5, .16, 16)
    for a in (0, 2.1, 4.2): R.bar("gold", (1.5*cos(a), YF+3.0+1.5*sin(a), 3.9), (.1*cos(a), YF+3.0+.1*sin(a), 4.9), .03)
def prune():
    """faces nobody sees: undersides on the floors, backs of the room walls"""
    fl = [.06]+[z+.03 for z in Z[:5]]
    for piece, hide in ((R, lambda n, c: (n.z < -.9 and any(-.09 < c.z-z < .16 for z in fl)) or (n.y > .9 and c.y > YB-.10)), (B, lambda n, c: (n.z < -.9 and c.z < .01) or (n.y > .9 and abs(c.y-YB) < .06))):
        f2, u2, s2 = [], [], []
        for a, e in piece.solids:
            k = [i for i in range(a, e) if not hide(normal(piece, piece.f[i]), sum((piece.v[j] for j in piece.f[i]), Vector())/len(piece.f[i]))]
            if k: s2.append((len(f2), len(f2)+len(k))); f2 += [piece.f[i] for i in k]; u2 += [piece.uv[i] for i in k]
        used = sorted({i for g in f2 for i in g}); new = {i: k for k, i in enumerate(used)}; piece.v = [piece.v[i] for i in used]; piece.f, piece.uv, piece.solids = [[new[i] for i in g] for g in f2], u2, s2
b._shell, b._rooms, b._prune = shell, lambda: None, prune
b.finish()

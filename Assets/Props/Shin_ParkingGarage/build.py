# Shinbaya car park after Maaz's picture: three storeys and a roof deck, three ramps stacked in one strip along the back, all rising to +x. Metres, front -Y.
# Every solid that a car can touch also goes into Build/<Prop>_Collision.json as a plain box, in studs.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_ShinTowers"))
from tower import *
from mathutils.bvhtree import BVHTree
HX, HY, H = 21.0, 14.0, 12.5                                           # the footprint on the map is exactly 42 x 28
PX, PY, BX, BY, IX, IY = 20.94, 13.90, 20.74, 13.70, 20.40, 13.36      # outside of the pillars, outside and inside of the walls
LEV, SLAB = [.05, 3.71, 7.37, 11.03], .22                              # floors; slab thickness: 3.44 m from floor to ceiling
RY0, RY1, FLAT = 6.20, IY, 1.60                                        # ramp strip; length of the softer piece at both ends of a ramp
RISE, G = LEV[1]-LEV[0], .148; A = (2*FLAT+(RISE-FLAT*G)/G)/2          # steepest slope; half length of a ramp
RAMP = [(-A, 0), (-A+FLAT, FLAT*G/2), (A-FLAT, RISE-FLAT*G/2), (A, RISE)]
rz = lambda x: float(np.interp(x, *zip(*RAMP)))
sheet(); D, W_, LN, YL, N_, SG, L = (Faces() for _ in range(7)); COL = []
TILE = {"stone": (8.76, 8.40), "roof": (8.40, 8.40), "metal": (8.34, 99), "dark": (99, 99)}       # metres one cell covers

def pane(F, o, u, v, a, b, name, n):
    """rectangle a x b from corner o along the directions u, v, cut so the pattern keeps its size; name None: no texture"""
    tw, th = TILE[name] if name else (1e9, 1e9); o, u, v = Vector(o), Vector(u), Vector(v); i = 0
    while i*tw < a-1e-6:
        j = 0
        while j*th < b-1e-6:
            x0, x1, y0, y1 = i*tw, min(a, (i+1)*tw), j*th, min(b, (j+1)*th)
            q = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; F.add([o+u*x+v*y for x, y in q], [cell(name, x/tw-i, .1+.8*y/th-j*.8 if th == 99 else y/th-j) if name else (0, 0) for x, y in q], n); j += 1
        i += 1
def box(F, lo, hi, name="stone", skip="", solid=None):
    """box; skip: faces nobody sees, x X y Y z Z (small letter: the low side). Solids of Decks and Walls are collision boxes unless solid=False"""
    (x0, y0, z0), (x1, y1, z1) = lo, hi; a, b, c = x1-x0, y1-y0, z1-z0; assert min(a, b, c) > 0, (lo, hi)
    for k, o, u, v, s, t, n in (("x", lo, Y, Z, b, c, -X), ("X", (x1, y0, z0), Y, Z, b, c, X), ("y", lo, X, Z, a, c, -Y), ("Y", (x0, y1, z0), X, Z, a, c, Y), ("z", lo, X, Y, a, b, -Z), ("Z", (x0, y0, z1), X, Y, a, b, Z)):
        if k not in skip: pane(F, o, u, v, s, t, name, n)
    if solid if solid is not None else F in (D, W_): COL.append(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2, a, b, c, 0))
def slope(F, y0, y1, z, lo, hi, name, skip=""):
    """solid that follows a ramp starting at height z, from lo to hi above its surface; one collision box per straight piece"""
    for (xa, za), (xb, zb) in zip(RAMP, RAMP[1:]):
        za, zb = za+z, zb+z; k = np.hypot(xb-xa, zb-za); d = Vector((xb-xa, 0, zb-za))/k; up = Vector((-d.z, 0, d.x))
        for c, o, n in (("Z", (xa, y0, za+hi), up), ("z", (xa, y0, za+lo), -up)):
            if c not in skip: pane(F, o, d, Y, k, y1-y0, name, n)
        for c, y, n in (("y", y0, -Y), ("Y", y1, Y)):
            if c not in skip: F.add([(xa, y, za+lo), (xb, y, zb+lo), (xb, y, zb+hi), (xa, y, za+hi)], [cell(name, a, b) for a, b in ((0, .1), (1, .1), (1, .4), (0, .4))], n)
        m = Vector(((xa+xb)/2, (y0+y1)/2, (za+zb)/2))+up*(lo+hi)/2; COL.append((*m, k, y1-y0, (hi-lo)*d.x, float(np.degrees(np.arctan2(d.z, d.x)))))
    for c, x, zz, n in (("x", -A, z, -X), ("X", A, z+RISE, X)):
        if c not in skip: pane(F, (x, y0, zz+lo), Y, Z, y1-y0, hi-lo, name, n)

# ---- decks and ramps
box(D, (-BX+.1, -13.45, 0), (BX-.1, BY-.1, LEV[0]), "roof", "z")
D.add([(-6.3, -13.45, .05), (6.3, -13.45, .05), (6.3, -13.9, 0), (-6.3, -13.9, 0)], [cell("roof", a, b*.05) for a, b in Q4], Z)       # sloped edge at the entrance
for z in LEV[1:]:
    for lo, hi, sk in (((-IX-.1, -IY-.1), (IX+.1, RY0-.1), "xXy"), ((-IX-.1, RY0-.1), (-A, IY+.1), "xyY"), ((A, RY0-.1), (IX+.1, IY+.1), "XyY")): box(D, (*lo, z-SLAB), (*hi, z), "roof", sk)
for z in LEV[:3]: slope(D, RY0, RY1+.05, z, -SLAB, 0, "roof", "yYxX" if z > 1 else "yYxXz")

# ---- walls: pillars, bands of every floor, stone foot
FX, SY = (-14, -7, 7, 14), (-4.6, 4.6); P = .44
posts = [(s*(PX-P), t*(PY-P)) for s in (-1, 1) for t in (-1, 1)]+[(x, -PY+P) for x in FX]+[(x, PY-P) for x in (*FX, 0)]+[(s*(PX-P), y) for s in (-1, 1) for y in SY]
for x, y in posts:
    box(W_, (x-P, y-P, 0), (x+P, y+P, 12.12), "metal", "zZ"); box(W_, (x-P-.05, y-P-.05, 12.10), (x+P+.05, y+P+.05, 12.24), "stone", solid=False); box(W_, (x-.27, y-.27, 12.22), (x+.27, y+.27, 12.46), "dark", "z", solid=False)
def band(z0, z1, name, out=0, gap=0, top=""):
    """wall round the building between the corner pillars; gap: half width left open at the front"""
    e, f, bx, by = PX-.3, PY-.3, BX+out, BY+out
    for a, b in (((-e, -gap), (gap, e)) if gap else ((-e, e),)): box(W_, (a, -by, z0), (b, -IY, z1), name, "xX"+top)
    box(W_, (-e, IY, z0), (e, by, z1), name, "xX"+top); box(W_, (-bx, -f, z0), (-IX, f, z1), name, "yY"+top); box(W_, (IX, -f, z0), (bx, f, z1), name, "yY"+top)
band(0, 1.20, "stone", .12, 7, "z"); band(3.16, 4.46, "metal", 0, 7); band(6.82, 8.12, "metal"); band(10.48, 12.0, "metal")
for z in (3.40, 7.06, 10.72):                                          # shadow line along the foot of every band
    for a, b in (((-20.4, -7), (7, 20.4)) if z < 4 else ((-20.4, 20.4),)): pane(W_, (a, -BY-.015, z), X, Z, b-a, .09, "dark", -Y)
    pane(W_, (-20.4, BY+.015, z), X, Z, 40.8, .09, "dark", Y)
    for s in (1, -1): pane(W_, (s*(BX+.015), -13.4, z), Y, Z, 26.8, .09, "dark", X*s)

# ---- entrance: frame, island with the ticket booth
box(W_, (-7.55, -13.96, 3.46), (7.55, -IY+.02, 4.85), "stone")
for s in (1, -1): a, b = sorted((s*6.25, s*7.55)); box(W_, (a, -13.96, 0), (b, -IY+.02, 3.48), "stone", "zZ")
box(W_, (-.55, -13.3, .03), (.55, -10.0, .22), "dark", "z"); box(W_, (-.42, -12.6, .2), (.42, -11.6, 2.55), "metal", "z"); box(W_, (-.52, -12.72, 2.53), (.52, -11.48, 2.68), "stone", solid=False)
for q, n in (((-.30, -12.609, 1.25), -Y), ((-.30, -11.591, 1.25), Y)): pane(W_, q, X, Z, .60, .95, "dark", n)
for s in (1, -1): pane(W_, (s*.429, -12.4, 1.25), Y, Z, .60, .95, "dark", X*s)
for i in range(4):                                                     # yellow blocks round the island
    y = -13.22+i*.86
    for s in (1, -1): a, b = sorted((s*.50, s*.58)); box(YL, (a, y, .04), (b, y+.44, .215), None, "z"+("X" if s < 0 else "x"))
    if i: [YL.wire((s*.50, y-.86, .04), (s*.50, y, .04)) for s in (1, -1)]      # joined inside the island
YL.wire((-.50, -13.22, .04), (.50, -13.22, .04))
for s in (1, -1):                                                      # striped guards at the foot of the frame
    a, b = sorted((s*6.13, s*6.75)); box(YL, (a, -13.99, .02), (b, -13.30, 1.15), None, "z"); YL.wire((s*6.13, -13.30, .02), (s*.50, -13.22, .04))
    a, b = sorted((s*6.12, s*6.76))
    for z in (.22, .60, .98): box(W_, (a, -14.0, z), (b, -13.29, z+.14), "dark", "zZ", solid=False)

# ---- low walls along the ramps, columns
for i, z in enumerate(LEV):
    box(W_, (-A, 5.98, z-SLAB-.02 if i else .03), (A, RY0-.01, z+.90), "stone", "" if i else "z")
    if i < 3:
        slope(W_, RY0, RY0+.20, z, -SLAB-.01 if i else -.02, .75, "stone"); slope(W_, RY1-.26, RY1+.02, z, -SLAB-.01 if i else -.02, .75, "stone", "Y")
box(W_, (-A-.20, RY0-.2, LEV[3]-SLAB-.02), (-A+.01, IY+.05, LEV[3]+.90), "stone", "Y")      # end of the hole in the roof deck
box(W_, (A-.25, RY0-.1, .03), (A-.01, IY+.05, LEV[1]-SLAB-.045), "stone", "zY")               # closes the space under the first ramp
for x in (-12.6, -4.2, 4.2, 12.6):
    for z in LEV[:3]: box(W_, (x-.23, 5.72, z-.01), (x+.23, 6.17, z+RISE-SLAB+.01), "metal", "zZ")

# ---- white lines: parking spaces 2.8 m wide and 5 m deep, arrows, middle line of the ramps
w = .06
def line(x0, x1, y0, y1, z): pane(LN, (x0, y0, z), X, Y, x1-x0, y1-y0, None, Z)
spaces = 0
for i, z in enumerate(LEV):
    f = z+.02; xs = [-19.6+2.8*k for k in range(15)]
    for run in ([xs[:5], xs[-5:]] if i == 0 else [xs]):
        for x in run: line(x-w, x+w, -IY, -8.4, f)
        line(run[0]-w, run[-1]+w, -IY, -IY+.12, f+.002); spaces += len(run)-1
    xs = [-12.6+2.8*k for k in range(10)]; spaces += 9
    for x in xs: line(x-w, x+w, 1.0, 5.97, f)
    line(xs[0]-w, xs[-1]+w, 5.85, 5.97, f+.002)
def arrow(x, y, z, d):
    d = Vector(d); r = d.cross(Z); c = Vector((x, y, z+.02)); u = [(0, 0)]*4
    LN.add([c-d*1.5-r*.09, c-d*1.5+r*.09, c+d*.5+r*.09, c+d*.5-r*.09], u, Z); [LN.add([c+d*.45, c+d*.45+r*.36*k, c+d*1.5], u[:3], Z) for k in (-1, 1)]
arrow(-3.3, -11.4, .05, Y); arrow(3.3, -11.4, .05, -Y)               # keep left
for i, z in enumerate(LEV):
    if i < 3: arrow(-17.0, 3.0, z, Y)
    if i: arrow(6, -3.7, z, -X); arrow(17.0, 3.0, z, -Y)
    else: arrow(-9, -3.7, z, -X)
for z in LEV[:3]:
    m = (RY0+RY1)/2
    for (xa, za), (xb, zb) in zip(RAMP, RAMP[1:]): LN.add([(xa, m-w, z+za+.02), (xb+.02, m-w, z+zb+.02), (xb+.02, m+w, z+zb+.02), (xa, m+w, z+za+.02)], [(0, 0)]*4, Z)

# ---- blue light lines on every floor, round the entrance and the sign
def strip(p, q, n, z, h=.10, d=.035):
    """light line from p to q (x, y) on a wall facing n: front, top and bottom"""
    p, q, n = Vector((*p, z)), Vector((*q, z)), Vector(n); o = n*d; u = [(0, 0)]*4
    N_.add([p+o, q+o, q+o+Z*h, p+o+Z*h], u, n); N_.add([p, q, q+o, p+o], u, -Z); N_.add([p+Z*h, q+Z*h, q+o+Z*h, p+o+Z*h], u, Z)
def edge(c, fixed, sgn, axis, skip=()):
    """one side of a floor's line: c = pillar middles from end to end; the line steps out round every pillar"""
    at = lambda t, d: (t, sgn*d) if axis == "x" else (sgn*d, t); n = (0, sgn, 0) if axis == "x" else (sgn, 0, 0); t_ = (1, 0, 0) if axis == "x" else (0, 1, 0); inn, out = fixed
    for i, a in enumerate(c):
        if (i, "p") not in skip:
            strip(at(a-P-.03, out), at(a+P+.03, out), n, zz)
            for s in (-1, 1):
                if abs(a+s*P) < max(map(abs, c)): strip(at(a+s*P, inn), at(a+s*P, out+.03), [s*k for k in t_], zz, d=.03)
        if i+1 < len(c) and i not in skip: strip(at(a+P, inn), at(c[i+1]-P, inn), n, zz)
for k, zz in enumerate((4.13, 7.79, 11.45)):
    ex, ey = PX-P, PY-P
    edge((-ex, -14, -7, 7, 14, ex), (BY, PY), -1, "x", {0: (2, (2, "p"), (3, "p")), 1: (), 2: (2, (2, "p"), (3, "p"))}[k]); edge((-ex, -14, -7, 0, 7, 14, ex), (BY, PY), 1, "x")
    for s in (1, -1): edge((-ey, -4.6, 4.6, ey), (BX, PX), s, "y")
F0 = -13.96
strip((-7.0, F0), (7.0, F0), -Y, 4.13)
for s in (1, -1): a, b = sorted((s*6.90, s*7.0)); box(N_, (a, F0-.035, 1.3), (b, F0+.02, 4.14), None, "zZY")
SX, S0, S1 = 7.4, 10.42, 12.50                                         # sign: the light frame, then the blank blue board
box(W_, (-SX+.02, -13.93, S0+.02), (SX-.02, -BY+.05, S1-.02), "metal", "y", solid=False)
for lo, hi in (((-SX, S0), (SX, S0+.08)), ((-SX, S1-.08), (SX, S1)), ((-SX, S0+.07), (-SX+.08, S1-.07)), ((SX-.08, S0+.07), (SX, S1-.07))): box(N_, (lo[0], -14.0, lo[1]), (hi[0], -13.92, hi[1]), None, "Y")
box(SG, (-SX+.06, -13.975, S0+.06), (SX-.06, -13.925, S1-.06), None, "Y")
N_.wire((-PX+P, -PY-.035, 4.13), (-20.5, -13.5, 4.2), (-20.5, -13.5, 11.5), (-PX+P, -PY-.035, 11.45)); N_.wire((-20.5, -13.5, 7.85), (-PX+P, -PY-.035, 7.79))      # floors joined inside a corner pillar
N_.wire((-7.0, F0, 4.13), (-7.1, -13.6, 4.2), (-7.1, -13.6, 10.5), (-7.1, -13.92, 10.46)); N_.wire((-7.1, -13.6, 7.85), (-7-P-.03, -PY-.035, 7.79)); N_.wire((-7.1, -13.6, 7.85), (-20.5, -13.53, 7.85))

# ---- warm lamps under every ceiling, joined inside the slabs
def lamp(c, e, s, n): N0 = Vector(c); e, s = Vector(e), Vector(s); q = [N0+e*a*.85+s*b*.09 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; L.add(q, [(0, 0)]*4, n); return q[0]
for i, z in enumerate(LEV[1:]):
    c = z-SLAB; mid = c+.11
    for y in (-10.6, -3.6, 3.4):
        xs = [-16.8+5.6*k for k in range(7)]; hubs = [(x, y, mid) for x in xs]
        for x, h_ in zip(xs, hubs): L.wire(lamp((x, y, c-.03), X, Y, -Z), h_)
        L.wire(*hubs)
    L.wire((0, -10.6, mid), (0, -3.6, mid), (0, 3.4, mid), (4.2, 5.95, mid)); i and L.wire((4.2, 5.95, mid), (4.2, 5.95, mid-RISE))
    for s in (1, -1): L.wire(lamp((s*17, 9.8, c-.03), Y, X, -Z), (s*17, 9.8, mid), (s*16.8, 3.4, mid))
    if i < 2:                                                          # under the ramp above
        d = Vector((1, 0, G)).normalized(); up = Vector((-d.z, 0, d.x)); hs = []
        for x in (-8.4, 0, 8.4): p = Vector((x, 9.8, z+rz(x)-SLAB)); h_ = p+up*.11; L.wire(lamp(p-up*.03, d, Y, -up), h_); hs.append(h_)
        L.wire(hs[0], hs[-1]); L.wire(hs[0], (-A+FLAT, 9.8, z+rz(-A+FLAT)-.11), (-A, 9.8, mid), (-A-.3, 9.8, mid), (-17, 9.8, mid))
for x in (-14, 14):                                                    # small lamps on two front pillars
    box(L, (x-.10, -PY-.06, 2.0), (x+.10, -PY+.02, 2.5), None, "Y"); L.wire((x-.10, -PY+.02, 2.5), (x, -13.5, 3.55), (x*.8, -10.6, LEV[1]-.11))

# ---- checks
tri = {k: sum(len(f)-2 for f in F.f) for k, F in dict(Decks=D, Walls=W_, Lines=LN, Yellow=YL, Neon_A=N_, Sign=SG, Lamps=L).items()}; print("BUILT", tri, sum(tri.values()), "triangles,", spaces, "parking spaces, ramps %.2f m long" % (2*A))
v = np.array([p for F in (D, W_, LN, YL, N_, SG, L) for p in F.v]); assert np.abs(v[:, 0]).max() <= HX+1e-4 and np.abs(v[:, 1]).max() <= HY+1e-4 and -1e-6 < v[:, 2].min() and v[:, 2].max() <= H+1e-4, (v.min(0), v.max(0))
allv, allf = [], []
for F in (D, W_, YL, SG, N_): n = len(allv); allv += F.v; allf += [[n+i for i in f] for f in F.f]
tree = BVHTree.FromPolygons(allv, allf)
def drive(pts, wide=1.35):
    """drives a car's width along the points (x, y, floor it starts on): no step, no slope over 15 %, 3.4 m of air, nothing in the way"""
    n = 0; lowest = 99
    for (xa, ya, za), (xb, yb, zb) in zip(pts, pts[1:]):
        a, b = Vector((xa, ya, 0)), Vector((xb, yb, 0)); d = (b-a).normalized(); r = d.cross(Z); m = int((b-a).length/.1)
        for off in (-wide, 0, wide):
            old = None
            for k in range(m+1):
                p = a.lerp(b, k/m)+r*off; g = za+(zb-za)*k/m; hit = tree.ray_cast(p+Z*(g+.9), -Z); h = hit[0].z; assert abs(h-g) < .45, ("floor", p, g, h)
                if old is not None: assert abs(h-old)/((b-a).length/m) < .151, ("slope", p, h, old)
                up = tree.ray_cast(p+Z*(h+.05), Z)[0]; lowest = min(lowest, up.z-h if up else 99); assert not up or up.z-h >= 3.40, ("height", p, up.z-h); old = h; n += 1
            for k in range(m): q = a.lerp(b, k/m)+r*off; g = za+(zb-za)*k/m; hit = tree.ray_cast(q+Z*(g+.6), d, .11)[0]; assert hit is None or abs(hit.z-g) > 2, ("wall", hit)
    return n, lowest
ym = (RY0+RY1)/2; path = [(-3.3, -13.42, .05), (-3.3, -3.7, .05), (-16.8, -3.7, .05), (-16.8, ym, .05)]
for i in range(3): path += [(-A, ym, LEV[i]), (-A+FLAT, ym, LEV[i]+RAMP[1][1]), (A-FLAT, ym, LEV[i]+RAMP[2][1]), (A, ym, LEV[i+1]), (16.8, ym, LEV[i+1]), (16.8, -3.7, LEV[i+1]), (-16.8, -3.7, LEV[i+1]), (-16.8, ym if i < 2 else 2, LEV[i+1])]
print("BUILT drive test from the entrance to the roof: %d points, lowest ceiling %.2f m" % drive(path)); drive([(3.3, -3.7, .05), (3.3, -13.42, .05)])
ST = .28; json.dump({"note": "Plain invisible anchored parts instead of the mesh collision. Studs, in the axes of the imported mesh before it is turned: x right, y up, z = minus Blender y. turn_z: degrees about z",
    "boxes": [{"at": [round(x/ST, 3), round(z/ST, 3), round(-y/ST, 3)], "size": [round(a/ST, 3), round(c/ST, 3), round(b/ST, 3)], "turn_z": round(t, 3)} for x, y, z, a, b, c, t in COL]}, open(os.path.join(ROOT, "Build", PROP+"_Collision.json"), "w"), indent=0); print("BUILT", len(COL), "collision boxes")
finish_(Decks=D, Walls=W_, Lines=LN, Yellow=YL, Neon_A=N_, Sign=SG, Lamps=L)
for n in ("Decks", "Walls", "Yellow", "Neon_A", "Sign", "Lamps"): bpy.data.objects[n].data.set_sharp_from_angle(angle=radians(3 if n == "Decks" else 30))      # square edges stay square

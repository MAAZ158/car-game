# Nishi food truck after Maaz's picture: boxy step van, cab at +X, open hatch at the front (-Y), graffiti on the closed side (+Y); Graffiti = all the painted art, Neon_* = light tubes (Maaz's wish)
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "_Nishi"), HERE]
from nishi import *
import graffiti
T = {"Red": (1.13, .475, .455), "Yellow": (1.22, .90, .38), "Blue": (.50, .69, .86)}      # paint = the strip "plaster_grey" times this; plain Nishi_Sheet = off-white truck
v = np.mgrid[0:48, 0:G][0]/48; worn = np.clip((soft(G, 48, 90, 3, 61)*.6+soft(G, 48, 260, 6, 62)*.5-.79+.40*np.exp(-v/.09))*3.2, 0, 1)[..., None]*.55      # bare and dirty spots, most of them at the foot
nishi_sheet([("Truck_"+k, {"plaster_grey": np.array(c)*(1-worn)+np.array((.62, .54, .46))*worn, "shop": (1.10, .93, .68)}) for k, c in T.items()]); g, glow = graffiti.art(soft); maps("Nishi_FoodTruck_Graffiti.png", g, None, P["materials"]["graffiti"])
for f in (TEX, os.path.join(ROOT, "Build")): os.makedirs(f, exist_ok=True); write_png(os.path.join(f, "Nishi_FoodTruck_Graffiti_Emissive.png"), glow[..., None])      # the art glows at night (Maaz's wish)
B, A, L, NP, NC, NY = map(Plant, ("Body", "Graffiti", "Lamps", "Neon_Pink", "Neon_Cyan", "Neon_Yellow")); N4 = [(.5, .5)]*4
W, BK, Z0, ZR = .86, -2.75, .39, 2.62; H = House(B, BK, 2.86, -W, W)    # half width, rear wall, lower edge, foot of the roof
WX, WZ, AR = (-1.26, 2.10), .40, .485                                   # wheels, their middle, radius of the arches
def paint(pts, m):
    """the van's paint: s sides, y front and rear, t roof"""
    v = lambda k: B.at("plaster_grey", min(.92, max(0, k))); return pts, [((p[1]+1.25)/10, v((p[2]-.30)/2.5)) if m == "y" else ((p[0]-.88)/10, v((p[2]-.30)/2.5 if m == "s" else .30+(p[1]+W)*.33)) for p in pts]
def wall(f, pts, o, col):
    """polygon on a wall, points (a, z) anticlockwise in the drawing; col: colour, None = paint, "@name" = picture cell stretched over it"""
    p = [H.at(f, a, o, z) for a, z in pts]; u = None
    if col is None: q = paint(p, "y" if f in "lr" else "s")
    elif col[0] == "@":
        _, x, y, w, h, _ = REG[col[1:]]; a0, z0 = min(c[0] for c in pts), min(c[1] for c in pts); a1, z1 = max(c[0] for c in pts), max(c[1] for c in pts); q = p, [((x+.5+(w-1)*(a-a0)/(a1-a0))/G, (y+.5+(h-1)*(z-z0)/(z1-z0))/G) for a, z in pts]
    else: q = flat(B, col, p)
    return (q[0][::-1], q[1][::-1]) if f in "kl" else q
def cut(a0, a1, z0, z1, c=.05): return [(a0+c, z0), (a1-c, z0), (a1, z0+c), (a1, z1-c), (a1-c, z1), (a0+c, z1), (a0, z1-c), (a0, z0+c)]
def seams(f, *lines, w=.007, o=.0085, col="iron"): B.skin([wall(f, q, o, col) for l in lines for q in stroke(l, w)])
def loop(p): return list(p)+[p[0]]

# ================================================================ body: sides with wheel arches, nose, screen, rear, roof
arch = lambda x, a0=180, a1=0, n=7: [(x+AR*cos(radians(a0+(a1-a0)*i/n)), WZ+AR*sin(radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
NS = [(2.72, .63), (2.735, 1.13), (2.67, 1.23), (2.24, 1.49)]; NM = [(2.84, .63), (2.86, 1.15), (2.79, 1.27), (2.24, 1.53)]; foot = [(BK, Z0)]+arch(WX[0])+arch(WX[1], 180, 28)+NS; TOPX = 1.98
OX0, OX1, OZ0, OZ1 = -2.06, .30, 1.22, 2.50                             # the hatch
B.skin([wall("k", foot+[(TOPX, ZR), (BK, ZR)], 0, None)])
k = (OZ0-NS[1][1])/(NS[2][1]-NS[1][1]); cutp = (NS[1][0]+k*(NS[2][0]-NS[1][0]), OZ0)
B.skin([wall("f", foot[:-2]+[cutp, (BK, OZ0)], 0, None), wall("f", [(BK, OZ0), (OX0, OZ0), (OX0, ZR), (BK, ZR)], 0, None), wall("f", [(OX0, OZ1), (OX1, OZ1), (OX1, ZR), (OX0, ZR)], 0, None), wall("f", [(OX1, OZ0), cutp, NS[2], NS[3], (TOPX, ZR), (OX1, ZR)], 0, None)])
rows = [[(x, -W, z) for x, z in NS], [(x, -.72, z) for x, z in NM], [(x, .72, z) for x, z in NM], [(x, W, z) for x, z in NS]]
B.skin([paint([a[i], b[i], b[i+1], a[i+1]], "y") for a, b in zip(rows, rows[1:]) for i in range(3)]+[paint([(2.24, -W, 1.49), (2.24, -.72, 1.53), (2.24, .72, 1.53), (2.24, W, 1.49), (TOPX, W, ZR), (TOPX, -W, ZR)], "y"), paint([(BK, W, Z0), (BK, -W, Z0), (BK, -W, ZR), (BK, W, ZR)], "y")]
       +[flat(B, "hollow", [(BK, W, Z0), (2.72, W, Z0), (2.72, -W, Z0), (BK, -W, Z0)]), flat(B, "hollow", [(2.4, .70, .635), (2.84, .72, .63), (2.84, -.72, .63), (2.4, -.70, .635)])])
def ring(o, c=.04): x0, x1, y = BK-o, TOPX+.02+o, W+o; return [(x0+c, -y), (x1-c, -y), (x1, -y+c), (x1, y-c), (x1-c, y), (x0+c, y), (x0, y-c), (x0, -y+c)]
pr = [(-.004, 2.59), (.02, 2.615), (.02, 2.69), (-.015, 2.75), (-.075, 2.78)]; R = [[(*p, z) for p in ring(o)] for o, z in pr]
B.skin([paint([a[i], a[(i+1) % 8], b[(i+1) % 8], b[i]], "y" if i in (2, 6, 1, 3, 5, 7) else "s") for a, b in zip(R, R[1:]) for i in range(8)]+[paint(R[-1], "t")]+[flat(B, "iron", [(x-.006, -.76, 2.785), (x+.006, -.76, 2.785), (x+.006, .76, 2.785), (x-.006, .76, 2.785)]) for x in (1.55, .85, -.45, -1.65)])
# wheel housings, wheels, frame below
for x in WX:
    q = arch(x, 180, 0, 5)
    for s in (-1, 1): B.skin([flat(B, "hollow", ([(a[0], s*W, a[1]), (b[0], s*W, b[1]), (b[0], s*.50, b[1]), (a[0], s*.50, a[1])])[::s]) for a, b in zip(q, q[1:])]+[flat(B, "hollow", [(a, s*.50, z) for a, z in q][::s])])
    for s in (-1, 1):
        n = 12; r0 = WZ/cos(pi/n); c = lambda r, y: [(x+r*sin(2*pi*(i-.5)/n), s*y, WZ-r*cos(2*pi*(i-.5)/n)) for i in range(n)]; I, O, K = c(r0, .59), c(r0, .815), c(.235, .835); F = []
        def rim(p): _, u, v, w, _, _ = REG["wheel_van"]; return p, [((u+16+15.4*(a-x)/.235)/G, (v+16+15.4*(z-WZ)/.235)/G) for a, _, z in p]
        for a, b, col in ((I, O, "rubber"), (O, K, "tar")): F += [flat(B, col, [a[i], a[(i+1) % n], b[(i+1) % n], b[i]]) for i in range(n)]
        F += [rim([K[i], K[(i+1) % n], (x, s*.795, WZ)]) for i in range(n)]; B.skin([(p[::-1], u[::-1]) if s > 0 else (p, u) for p, u in F])
B.block("iron", (-2.55, -.52, .27), (2.60, .52, .42), ""); B.block("steel_dk", (-.35, -.80, .29), (.45, -.45, .41), ""); B.block("steel_dk", (-.10, .45, .29), (.55, .80, .41), "")
for s in (-1, 1): B.block("steel_dk", (-2.20, s*.62-.03, .02), (-2.14, s*.62+.03, .42), "bt"); B.block("iron", (-2.207, s*.62-.07, 0), (-2.05, s*.62+.07, .03), ""); q = [(-1.79, s*.70-.12, .13), (-1.79, s*.70+.12, .13), (-1.79, s*.70+.12, .43), (-1.79, s*.70-.12, .43)]; B.skin([flat(B, "rubber", q), flat(B, "rubber", q[::-1])])
tube(B, "steel_dk", [(-1.95, .45, .34), (-2.45, .45, .34), (-2.78, .45, .29)], .035, 6)
# ================================================================ both sides: windows, door, belt, pillar, louvre, box, small lamps
DR = [(.92, .47), (1.52, .47), (1.78, 1.00), (1.78, 2.30), (.92, 2.30)]
for f in "fk":
    for q, g in ((cut(.98, 1.68, 1.55, 2.18, .07), .035), ([(1.87, 1.62), (1.91, 1.56), (2.12, 1.56), (2.155, 1.62), (2.035, 2.15), (1.99, 2.20), (1.92, 2.20), (1.87, 2.14)], .035)):
        m = Vector((sum(a for a, _ in q)/8, sum(z for _, z in q)/8)); hx, hz = max(a for a, _ in q)-m.x, max(z for _, z in q)-m.y; B.skin([wall(f, [(m.x+(a-m.x)*(1+g/hx), m.y+(z-m.y)*(1+g/hz)) for a, z in q], .0085, "rubber"), wall(f, q, .013, "@glass_van")])
    B.skin([wall(f, [(1.31, 1.55), (1.33, 1.55), (1.33, 2.18), (1.31, 2.18)], .017, "rubber")]); seams(f, loop(DR), [(.88, Z0+.01), (.88, 2.585)], [(-2.62, Z0+.01), (-2.62, 2.585)], [(.92, 2.36), (1.93, 2.36)])
    H.box(f, "steel_dk", 1.70, 1.75, -.01, .035, 1.36, 1.53, "w"); H.box(f, "zinc", 1.712, 1.738, .02, .05, 1.38, 1.51, "w"); H.box(f, "zinc", .15, .76, -.01, .018, .49, .85, "w")
    B.skin([wall(f, [(.19, z), (.72, z), (.72, z+.028), (.19, z+.028)], .022, "hollow") for z in np.arange(.525, .80, .055)]); seams(f, loop([(-.70, .47), (-.03, .47), (-.03, .86), (-.70, .86)])); H.box(f, "zinc", -.15, -.07, -.01, .015, .72, .82, "w")
    H.box(f, "ac", -2.21, -2.04, -.01, .03, .95, 1.12, "w"); H.box(f, "paint_red", -2.56, -2.42, -.01, .025, .70, .75, "w"); H.box(f, "paint_orange", 2.50, 2.62, -.01, .02, .99, 1.04, "w")
def belt(f, a, b):
    p = [H.at(f, 0, o, z) for o, z in ((-.002, 1.29), (.03, 1.31), (.03, 1.35), (-.002, 1.37))]; F = [paint([(a, p[i][1], p[i][2]), (b, p[i][1], p[i][2]), (b, p[i+1][1], p[i+1][2]), (a, p[i+1][1], p[i+1][2])], "s") for i in range(3)]+[paint([(c, *q[1:]) for q in (p[::-1] if c == a else p)], "s") for c in (a, b)]; B.skin([(q[::-1], u[::-1]) if f == "k" else (q, u) for q, u in F])
seams("k", [(-2.62, 1.275), (.87, 1.275)]); seams("f", [(-2.62, 1.275), (OX0-.05, 1.275)], [(OX1+.05, 1.275), (.87, 1.275)]); belt("k", -2.62, .86); belt("f", -2.62, OX0-.05); belt("f", OX1+.05, .86)
for a in (.41, -2.355): H.box("k", "zinc", a-.15, a+.15, -.01, .03, 2.23, 2.50, "w"); B.skin([wall("k", [(a-.12, z), (a+.12, z), (a+.12, z+.024), (a-.12, z+.024)], .034, "hollow") for z in (2.265, 2.32, 2.375, 2.43)])
U = lambda a, b: ((a+.5)/1024, (b+.5)/1024); s0, s1, t0, t1 = graffiti.SIDE; ART = []
for f in "fk": p = [H.at(f, x, .006, z) for x, z in ((s0, t0), (s1, t0), (s1, t1), (s0, t1), (s0, 1.49))]; u = [U(0, 384), U(1023, 384), U(1023, 795), U(0, 795), U(0, 589.5)]; ART.append((p[::-1], u[::-1]) if f == "k" else (p, u))
ART.append(([(BK-.006, y, z) for y, z in ((.866, 1.0), (-.866, 1.0), (-.866, 2.3), (.866, 2.3))], [U(0, 796), U(303, 796), U(303, 1023), U(0, 1023)]))
for a, b in zip(rows, rows[1:]): p = [Vector(q)+Vector((.003, 0, .006)) for q in (a[2], b[2], b[3], a[3])]; ART.append((p, [U(320+703*(q.y+.86)/1.72, k) for q, k in zip(p, (796, 796, 1023, 1023))]))
A.skin(ART+[([H.at("k", x, .008, z) for x, z in ((.65, 1.385), (-2.55, 1.385), (-2.55, 2.575), (.65, 2.575))], [U(0, 0), U(1023, 0), U(1023, 383), U(0, 383)])])
# ================================================================ front: two screens with wipers, lamps, grille, bumper, mirrors
e = Vector((TOPX-2.24, 0, ZR-1.53)).normalized(); nn = Vector((e.z, 0, -e.x)); SC = lambda y, s, o: tuple(Vector((2.24, y, 1.53))+e*s+nn*o); sw = lambda q, o, col: flat(B, col, [SC(y, s, o) for y, s in q]) if col[0] != "@" else ([SC(y, s, o) for y, s in q], wall("r", q, 0, col)[1])
for s in (-1, 1):
    q = cut(.045, .775, .07, .76, .06) if s > 0 else cut(-.775, -.045, .07, .76, .06); g = cut(.012, .808, .037, .793, .075) if s > 0 else cut(-.808, -.012, .037, .793, .075); B.skin([sw(g, .005, "glow_cyan"), sw(q, .009, "@glass_van")]); m = -.05 if s < 0 else .62; B.skin([sw(p, .018, "iron") for l in ([(m-.12, .86), (m-.34, .70)], [(m-.50, .655), (m-.18, .735)]) for p in stroke(l, .010)])
FX = lambda z: 2.84+.02*(z-.63)/.52
def fr(q, o, col): p = [(FX(z)+o, y, z) for y, z in q]; return flat(B, col, p)
def disc(y, z, r, n=10): return [(y+r*cos(2*pi*(i+.5)/n), z+r*sin(2*pi*(i+.5)/n)) for i in range(n)]
F = []
for z0, z1 in ((.75, .89), (.95, 1.09)): F += [fr([(-.42, z0), (.42, z0), (.42, z1), (-.42, z1)], .005, "hollow")]+[fr([(-.40, z), (.40, z), (.40, z+.018), (-.40, z+.018)], .010, "glow_pink") for z in (z0+.035, z0+.085)]
for s in (-1, 1): F += [fr(disc(s*.59, 1.00, .115), .005, "zinc"), fr(disc(s*.59, 1.00, .088), .010, "signlit"), fr(disc(s*.59, 1.00, .034, 6), .014, "paint_silver"), fr([(s*.59-.07, .79), (s*.59+.07, .79), (s*.59+.07, .84), (s*.59-.07, .84)], .006, "paint_orange")]
B.skin(F); B.block("zinc", (2.70, -.84, .43), (2.93, .84, .63), ""); B.block("paint_white", (2.92, -.15, .455), (2.94, .15, .605), "l"); [B.block("iron", (2.50, s*.45-.05, .45), (2.72, s*.45+.05, .56), "lr") for s in (-1, 1)]
for y in (-.72, -.16, 0, .16, .72): B.block("paint_orange", (1.99, y-.05, 2.64), (2.045, y+.05, 2.68), "lb")
for s in (-1, 1):
    y = s*.90; b = lambda x0, x1, z0, z1, c="paint_yellow": B.block(c, (x0, y-.06, z0), (x1, y+.06, z1), ""); b(2.14, 2.20, 1.82, 2.12); b(2.14, 2.20, 1.60, 1.76); B.beam("steel_dk", (2.17, y, 1.52), (2.17, y, 2.20), .025)
    B.beam("steel_dk", (2.18, y, 2.19), (2.0, s*.84, 2.19), .025)
# ================================================================ rear: door, hinges, lamps, plate, step
seams("l", loop([(-.40, .66), (.36, .66), (.36, 2.37), (-.40, 2.37)]), [(-.31, .69), (-.31, 2.34)]); H.box("l", "steel_dk", .22, .30, -.01, .04, 1.36, 1.55, "w"); H.box("l", "zinc", .235, .265, .03, .06, 1.38, 1.50, "w")
for z in (.84, 1.52, 2.20): H.box("l", "zinc", -.42, -.24, -.01, .03, z-.03, z+.03, "w")
H.box("l", "paint_white", .43, .74, -.01, .02, .78, .97, "w"); H.box("l", "ac", -.66, -.55, -.01, .06, 1.02, 1.16, "w");
for s in (-1, 1):
    a = .60*s; H.box("l", "iron", a-.17, a+.17, -.01, .02, .46, .60, "w"); B.skin([wall("l", [(a+s*u-.045, .48), (a+s*u+.045, .48), (a+s*u+.045, .58), (a+s*u-.045, .58)], .025, c) for u, c in ((.105, "paint_red"), (0, "paint_orange"), (-.105, "ac"))]); H.box("l", "zinc", s*.79-.015, s*.79+.015, -.01, .05, 1.22, 1.52, "w")
H.box("l", "zinc", -.20, .20, -.01, .015, .43, .58, "w"); B.block("zinc", (-2.94, -.85, .30), (-2.70, .85, .40), "")
# ================================================================ hatch: frame, kitchen, counter, shelf, awning, bulbs
YB, IZ = .48, 2.56; Q = B.sheet; lamp = B.at("shop", .96)
B.skin([Q("shop", (OX0-.05, YB), (OX1+.05, YB), OZ0-.1, IZ), Q("shop", (OX0-.05, -W+.01), (OX0-.05, YB), OZ0-.1, IZ), Q("shop", (OX1+.05, YB), (OX1+.05, -W+.01), OZ0-.1, IZ), ([(OX0-.05, YB, IZ), (OX1+.05, YB, IZ), (OX1+.05, -W+.01, IZ), (OX0-.05, -W+.01, IZ)], [(0, lamp), (.24, lamp), (.24, lamp), (0, lamp)])])
for a, b in ((OX0-.045, OX0), (OX1, OX1+.045)): H.box("f", "zinc", a, b, -.06, .02, OZ0-.03, OZ1+.02, "bt")
H.box("f", "zinc", OX0-.07, OX1+.07, -.05, .06, OZ1, OZ1+.05, "")
B.block("zinc", (OX0-.04, -.81, 1.485), (OX1+.04, -.36, 1.525), ""); B.skin([wall("f", [(OX0, OZ0), (OX1, OZ0), (OX1, 1.49), (OX0, 1.49)], -.055, "@board")])
B.block("zinc", (OX0-.04, .10, 1.50), (OX1+.04, YB+.02, 1.56), "k")
def item(c, x0, x1, y0, y1, z0, z1): B.block(c, (x0, y0, z0-.01), (x1, y1, z1), "b")
item("zinc", -2.0, -1.45, -.74, -.42, 1.525, 1.66); item("zinc", -.31, .24, -.72, -.42, 1.525, 1.79); item("woodlight", -.44, -.36, -.68, -.58, 1.525, 1.69); [item("wooddark", x, x+.07, -.66, -.59, 1.525, 1.66) for x in (-1.20, -1.07)]; item("rustflat", -.72, -.52, -.62, -.46, 1.525, 1.64)
item("railgreen", -1.62, -1.32, .16, .38, 1.56, 1.70); item("ac", -.98, -.60, .16, .40, 1.56, 1.76)
B.block("steel_dk", (-1.28, .20, 2.07), (-.35, YB+.01, 2.50), "k"); B.skin([flat(B, "zinc", [(a, .194, 2.09), (b, .194, 2.09), (b, .194, 2.48), (a, .194, 2.48)]) for a, b in ((-1.265, -.825), (-.805, -.365))]); B.block("woodlight", (-.28, .20, 1.98), (.30, YB+.01, 2.01), "k"); item("rustflat", -.10, .12, .27, .42, 2.01, 2.13)
for x in (-1.90, -.88, .14): B.beam("iron", (x, -W+.01, 1.04), (x, -1.12, 1.20), .035); B.block("iron", (x-.02, -W-.03, .98), (x+.02, -W+.01, 1.21), "k")
def cell(key, p): return art(B, key, p)
S0, S1, SY = OX0-.02, OX1+.02, -1.20; B.skin([cell("board", [(S0, SY, 1.235), (S1, SY, 1.235), (S1, -.79, 1.235), (S0, -.79, 1.235)])]); NP.skin([(p, N4) for p in ([(S0, SY, 1.195), (S1, SY, 1.195), (S1, SY, 1.235), (S0, SY, 1.235)], [(S1, SY, 1.195), (S1, -W, 1.195), (S1, -W, 1.235), (S1, SY, 1.235)], [(S0, -W, 1.195), (S0, SY, 1.195), (S0, SY, 1.235), (S0, -W, 1.235)])]); B.skin([flat(B, "wooddark", [(S0, -W, 1.195), (S1, -W, 1.195), (S1, SY, 1.195), (S0, SY, 1.195)])])
item("zinc", -.22, -.04, -1.08, -.96, 1.235, 1.30); item("paint_orange", .06, .12, -1.06, -1.0, 1.235, 1.40)
for x in (OX0+.0, OX1-.0): B.beam("iron", (x, SY+.06, 1.23), (x, -W+.01, 1.56), .014)
# awning: seven stripes with a wavy edge, seen from both sides
P0, P1, NST = (-W-.045, 2.515), (-1.265, 2.345), 7; AW = (OX1-OX0+.06)/NST; F = []
for i in range(NST):
    a, b = OX0-.03+i*AW, OX0-.03+(i+1)*AW; col = ("awn_red", "awn_cream", "paint_yellow", "awn_cream", "paint_green", "awn_cream", "paint_blue")[i]; top = [(a, P1[0], P1[1]), (b, P1[0], P1[1]), (b, *P0), (a, *P0)]; low = [(a, P1[0], 2.235), (a+AW*.25, P1[0], 2.205), (a+AW*.75, P1[0], 2.205), (b, P1[0], 2.235), (b, P1[0], P1[1]), (a, P1[0], P1[1])]
    for p, v in ((top, (.55, .55, .80, .80)), (low, (.42, .38, .38, .42, .55, .55))): u = flat(B, col, p)[1]; F += [(p, u)]+([(p[::-1], u[::-1])] if p is low else [])
    c = Vector(((a+b)/2, -1.262, 2.180)); o = [c+Vector(d) for d in ((.024, 0, 0), (0, .018, 0), (-.024, 0, 0), (0, -.018, 0))]; key = ("glow_pink", "bulb", "glow_cyan")[i % 3]      # coloured bulb under each stripe
    B.skin([flat(B, key, t) for j in range(4) for t in ([o[j], o[(j+1) % 4], c+Vector((0, 0, .034))], [o[(j+1) % 4], o[j], c-Vector((0, 0, .034))])])
p = [(OX0-.03, *P0), (OX1+.03, *P0), (OX1+.03, *P1), (OX0-.03, *P1)]; B.skin(F+[flat(B, "awn_cream", p)]); NY.block(None, (OX0-.06, -1.28, 2.325), (OX1+.06, -1.25, 2.36), "")
for x in (OX0+.02, OX1-.02): B.beam("iron", (x, -1.262, 2.345), (x, -W+.02, 1.96), .022)
for x in (-1.49, -.22):
    B.beam("iron", (x, -.56, 2.18), (x, -.56, IZ+.01), .022)
    L.grid([L.circle(r, z, 5, (x, -.56)) for r, z in ((.020, 2.08), (.048, 2.125), (.018, 2.195))], lambda i, j: [(.5, .5)]*4); c = L.circle(.020, 2.08, 5, (x, -.56)); L.skin([(c[::-1], [(.5, .5)]*5)])
L.block(None, (-1.72, -.60, 2.535), (.0, -.52, 2.565), "t")
# ================================================================ neon tubes: pink round the roof and the hatch, cyan along the lower edge and round the wheels
R = [[(*p, z) for p in ring(o)] for o, z in ((-.004, 2.562), (.028, 2.572), (.028, 2.602))]; NP.skin([([a[i], a[(i+1) % 8], b[(i+1) % 8], b[i]], N4) for a, b in zip(R, R[1:]) for i in range(8)])
for a in (OX0-.080, OX1+.045): NP.block(None, (a, -W-.045, 1.20), (a+.035, -W+.004, 2.58), "kbt")
F = []
for f in "fk":
    for q in stroke([(BK-.012, Z0+.018)]+foot[1:-3], .017): p = [H.at(f, c.x, .012, c.y) for c in q]; F.append((p[::-1] if f == "k" else p, N4))
NC.skin(F+[([(BK-.012, y, z) for y, z in ((.872, .401), (-.872, .401), (-.872, .435), (.872, .435))], N4)])
# ================================================================ roof: fan with a round back, hatch
FY0, FY1 = .30, .74; pf = [(-2.15, 2.77), (-1.51, 2.77), (-1.53, 2.89), (-1.62, 3.01), (-1.76, 3.08), (-2.15, 3.08)]; n = len(pf)
B.skin([flat(B, "zinc", [(x, FY0, z) for x, z in pf]), flat(B, "zinc", [(x, FY1, z) for x, z in pf][::-1])]+[flat(B, "zinc", [(pf[i][0], FY0, pf[i][1]), (pf[i][0], FY1, pf[i][1]), (pf[(i+1) % n][0], FY1, pf[(i+1) % n][1]), (pf[(i+1) % n][0], FY0, pf[(i+1) % n][1])]) for i in range(1, n)]
       +[flat(B, "hollow", [(-2.155, FY1-.05, 2.84), (-2.155, FY0+.05, 2.84), (-2.155, FY0+.05, 3.02), (-2.155, FY1-.05, 3.02)])]+[flat(B, "hollow", q if s < 0 else q[::-1]) for s, y in ((-1, FY0-.005), (1, FY1+.005)) for q in [[(-2.08, y, 2.86), (-1.80, y, 2.86), (-1.88, y, 3.01), (-2.08, y, 3.01)]]])
B.block("steel_dk", (-.20, -.22, 2.77), (.22, .22, 2.83), ""); t = [(-.25, 2.90), (.25, 2.82), (.25, 2.855), (-.21, 2.94)]; y0, y1 = -.25, .25
B.skin([flat(B, "zinc", [(x, y0, z) for x, z in t]), flat(B, "zinc", [(x, y1, z) for x, z in t][::-1])]+[flat(B, "zinc", [(t[i][0], y0, t[i][1]), (t[i][0], y1, t[i][1]), (t[(i+1) % 4][0], y1, t[(i+1) % 4][1]), (t[(i+1) % 4][0], y0, t[(i+1) % 4][1])]) for i in range(4)]); B.beam("steel_dk", (-.15, 0, 2.80), (-.15, 0, 2.90), .06)
print("BUILT parts", [sum(len(f)-2 for f in p.f) for p in (B, A, L, NP, NC, NY)]); finish(B, A, L, NP, NC, NY)

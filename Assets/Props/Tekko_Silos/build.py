# Tekko Yard silos after Maaz's picture: three concrete silos, rust-red bands, walkway over all three, lower walkway all round, ladder tower at the right end.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Tekko"))
from tekko import *
tekko_sheet(); B, L = Plant("Body"), Plant("Lamps"); REG["concrete_lamp"] = REG["sheet_lamp"]
N, SX, R0, LOW, TOP = 16, (-7.0, -.45, 6.1), 2.6, 5.9, 25.8              # sides, middles and radius of the silos; tops of the two walkways
def strap(c, a, b, w, n, both=True):
    """flat bar from a to b whose face looks along n"""
    a, b, n = Vector(a), Vector(b), Vector(n); s = (b-a).cross(n).normalized()*w/2; l = (b-a).length; p = [a+s, b+s, b-s, a-s]; u = B.uvs(c, [0, l, l, 0], [0, 0, w, w])
    if (p[1]-p[0]).cross(p[2]-p[0]).dot(n) < 0: p, u = p[::-1], u[::-1]
    return [(p, u)]+([(p[::-1], u[::-1])] if both else [])
def rail(pts, step=2.2, h=1.05, bars=(1, .52), hide=()):
    """railing of flat bars; hide: points whose post would stand inside a wall"""
    out = []; U = Vector((0, 0, 1))
    for e, (a, b) in enumerate(zip(pts, pts[1:])):
        a, b = Vector(a), Vector(b); n = max(1, round((b-a).length/step)); o = (b-a).normalized().cross(U)
        for k in bars: out += strap("ochre", a+U*h*k, b+U*h*k, .09, o)
        for i in range(e > 0, n+1):
            if e+i/n in hide: continue
            p = a+(b-a)*i/n; out += strap("ochre", p-U*.08, p+U*h, .08, o)
    return out
def lamp(x, y, z, dx, dy, w=.2, on=L):
    """wall lamp: a pyramid that points outward"""
    t = Vector((-dy, dx, 0))*w; c = Vector((x, y, z)); u = Vector((0, 0, w)); p = [c-t-u, c+t-u, c+t+u, c-t+u]; on.skin([([p[i], p[(i+1) % 4], c+Vector((dx, dy, 0))*w*1.5], on.uvs(None if on is L else "lampglow", [0]*3, [0]*3)) for i in range(4)])
def plate(c, edge, pts, z0, z1):
    """level plate with an outline of corners, anticlockwise"""
    n = len(pts); f = [([(*p, z1) for p in pts], B.uvs(c, [p[0] for p in pts], [p[1] for p in pts])), ([(*p, z0) for p in pts[::-1]], B.uvs(c, [p[0] for p in pts[::-1]], [p[1] for p in pts[::-1]]))]
    for i in range(n): a, b = pts[i], pts[(i+1) % n]; l = (Vector(b)-Vector(a)).length; f.append(([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], B.uvs(edge, [0, l, l, 0], [0, 0, z1-z0, z1-z0])))
    B.skin(f if z0 else f[:1]+f[2:])                                     # no underside on the ground
def outline(x, y, cx, cy): return [(-x+cx, -y), (x-cx, -y), (x, -y+cy), (x, y-cy), (x-cx, y), (-x+cx, y), (-x, y-cy), (-x, -y+cy)]
# foot, silos
plate("concrete", "concrete", outline(10.08, 3.08, 1.3, 1.5), 0, .45)
for k, x in enumerate(SX):
    B.drum([(R0, .4), (R0, LOW-.2, "concrete", ((-90, 90), (-90, 90), (-90, 90, 0))[k], (0, .98)), (R0, 13.8, "concrete", (), (0, .98)), (R0, 21.75, "concrete", (), (0, .98))], N, (x, 0))
    B.drum([(R0+.006, 21.74), (2.74, 24.3, "rust", (), (0, .98)), (2.5, 25.35, "sheet", (), (0, .98))], N, (x, 0)); B.skin([(B.circle(2.5, 25.345, N, (x, 0)), B.uvs("roofing", [p[0] for p in B.circle(2.5, 0, N)], [p[1] for p in B.circle(2.5, 0, N)]))])
# lower walkway, all round, with the pipes that hang under it
O = outline(10.05, 3.05, 1.5, 1.7); plate("roofing", "ochre", O, LOW-.25, LOW); q = [(*p, LOW) for p in outline(9.99, 2.99, 1.5, 1.7)]; B.skin(rail(q+q[:1], 2.9, hide=(8,)))
for y in (-2.86, 2.86): B.pipe("sheet", [(-8.6, y, LOW-.38), (8.6, y, LOW-.38)], .18, 4)
for x, y in ((-8.0, -2.86), (-6.0, 2.86)): B.pipe("sheet", [(x, y, .4), (x, y, LOW-.35)], .11, 4)
for x in (-3.72, 2.82):
    for y in (-.62, .62): B.pipe("sheet", [(x, y, .4), (x, y, 25.65)], .17, 4)
# walkway over all three, on the vents
B.block("roofing", (-9.2, -.72, TOP-.05), (8.3, .72, TOP), "lrfkb"); B.block("ochre", (-9.2, -.72, TOP-.3), (8.3, .72, TOP), "t")
q = [(-9.16, -.68, TOP), (8.26, -.68, TOP), (8.26, .68, TOP), (-9.16, .68, TOP)]; B.skin(rail(q+q[:1], 3, hide=(4,)))
for x in SX: B.block("sheet", (x-.6, -.6, 25.2), (x+.6, .6, TOP-.293), "btlr")
for x in (-8.3, 7.4):
    B.drum([(.5, TOP-.05), (.5, 27.0, "sheet"), (.3, 27.25, "sheet")], 6, (x, 0)); B.skin([(B.circle(.3, 27.25, 6, (x, 0)), B.uvs("iron", [0]*6, [0]*6))])
    B.post("iron", x, 0, 27.2, 28.0, .14); B.block("beacon", (x-.19, -.19, 27.98), (x+.19, .19, 28.56), "")
# ladder at the right end with platforms
X = SX[2]+R0; lx = X+.22
B.skin([f for y in (-.28, .28) for f in strap("ochre", (lx, y, .4), (lx, y, 25.9), .1, (1, 0, 0))]+[f for z in list(np.arange(.9, 12.4, .6))+list(np.arange(13, 25.6, 1.4)) for f in strap("ochre", (lx, -.3, z), (lx, .3, z), .08, (1, 0, 0), False)])
for z, y0, y1 in ((11.4, -1.5, .3), (17.4, -.3, 1.5), (23.0, -1.5, .3)):
    B.block("ochre", (X-.35, y0, z-.2), (10.0, y1, z), "l"); B.skin(rail([(X-.2, y0+.05, z), (9.95, y0+.05, z), (9.95, y1-.05, z), (X-.2, y1-.05, z)], 1.9, hide=(0, 3))+[f for y in (y0+.15, y1-.15) for f in strap("ochre", (X-.1, y, z-1.3), (9.9, y, z-.1), .14, (0, 1, 0))])
# big pipe up the back of the middle silo
B.pipe("sheet", [(.9, 2.76, .4), (.9, 2.76, 23.9), (.9, 2.3, 24.7), (.9, 1.2, 25.5)], .3, 6)
# doors and boxes at the foot
for x in SX: B.block("iron", (x-.55, -2.72, .4), (x+.55, -2.4, 2.75), "bk"); B.block("iron", (x-.55, 2.4, .4), (x+.55, 2.72, 2.75), "bf")
for x, w, h in ((-5.6, .7, 1.5), (1.1, .8, 1.3), (-2.0, .5, 1.7), (7.6, .7, 1.2)):
    for s in (-1, 1): a, b = sorted((s*2.98, s*1.6)); B.block("sheet", (s*-x-w if s > 0 else x-w, a, .4), (s*-x+w if s > 0 else x+w, b, .4+h), "bk" if s < 0 else "bf")
# lamps
for x in SX:
    for s in (-1, 1): lamp(x, s*2.50, 3.05, 0, s); lamp(x, s*2.50, LOW+.75, 0, s, .17)
for z, y in ((8, -.75), (12.6, .75), (18.6, -.75), (21.2, .75)): lamp(X-.17, y, z, 1, 0, .17)
for x, y, a, b in ((-9.17, 0, -1, 0), (8.27, 0, 1, 0), (-3.72, -.69, 0, -1), (2.82, -.69, 0, -1), (-.45, .69, 0, 1)): lamp(x, y, TOP-.15, a, b, .15, B)      # on the top walkway: part of Body, they glow through the sheet
finish(B, L)

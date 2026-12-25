# Ginmon theatre after Maaz's picture: marble steps, porch with eight banded columns, deep roof edge, panels at the corners, chandeliers in the middle.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Building"))
import building
from building import *
FL, UP, BACK = [4.6, 4.1, 4.6], 1.8, 4.3                                    # the kit builds the house; at the end it goes up onto the podium and back behind the porch
b = Building(36.1, 16.6, FL, parapet=.12, sill=.2, head=.45)
b.body.fix["base"] = "wall"; B, L, R = b.body, b.light, b.rooms
side = [("glass", 12.9, 9)]
b.face("front", 0, [("panel", 1.85)]+side+[("door", 6.4, 4)]+side+[("panel", 1.85)])
b.face("front", "1-2", [("panel", 1.85)]+side+[("glass", 6.4, 4)]+side+[("panel", 1.85)])
b.face("right", "0-2", [("panel", 1.9), ("stone", 14.5)]); b.face("left", "0-2", [("stone", 14.5), ("panel", 1.9)])
b.face("back", "0-2", [("stone", 1)])
def foyer(s, c):
    """calm lounge over the whole width like in the picture: cream sofas, blue armchairs, plants, slatted wall panels, a chandelier in the middle"""
    xs = [q*x for q in (-1, 1) for x in (4.9, 9.7, 14.6)]
    for i, x in enumerate(xs):
        y = s.y0+2.5; s.sofa(x, y, ("cream", "cognac", "cream")[(i+s.f) % 3], 2.0); s.b("wood", x-.5, y-1.35, 0, x+.5, y-.85, .38)
        for q in (-1, 1): a = x+q*1.45; s.b("teal" if s.f == 1 else "navy", a-.36, y-1.5, 0, a+.36, y-.8, .44); s.b("teal" if s.f == 1 else "navy", a+q*.24-.12, y-1.5, .4, a+q*.24+.12, y-.8, .88)
        if i % 3 != 1: s.R.box("slats", (x-2.15, s.y1-.06, s.z0), (x+2.15, s.y1+.02, s.z1-.3))      # wider than high: the slats stand upright
        else: s.art(x, i//3+s.f, 2.2, 1.3, 1.5)
        if i % 3 != 2: s.b("gold", x-.02, y-1.1, s.z1-s.z0-.9, x+.02, y-1.06, s.z1-s.z0+.02); s.cyl("lampshade", x, y-1.08, s.z1-s.z0-1.25, s.z1-s.z0-.88, .42, .5, 10)
    for x in (2.6, 12.2) if s.f == 0 else (7.3,): s.plant(-x, s.y0+1.0, 1.9); s.plant(x, s.y0+1.0, 1.9)
    s.R.box("slats", (-2.4, s.y1-.06, s.z0), (2.4, s.y1+.02, s.z1-.3))
    if s.f == 0: s.desk(0, s.y1-1.4, 3.0)
    else: s.sofa(0, s.y0+3.2, "navy", 2.4); s.b("wood", -.6, s.y0+1.9, 0, .6, s.y0+2.4, .38)
Room.THEMES["foyer"] = foyer
b.room(0, "foyer", depth=6); b.room(1, "foyer", depth=5); b.room(2, "foyer", depth=5)
Y, TOP, G0 = -b.d, sum(FL), -UP                                             # front wall, underside of the roof edge, ground
X, PY, SY = 18.2, -13.2, -16.885                                              # half width, front of the podium, front of the lowest step
# podium and steps, block at each end
B.box("wall", (-17.95, PY, G0), (17.95, b.d, 0)); B.box("trim", (-18.05, Y-.9, G0), (18.05, b.d+.1, G0+.16))
n = 8
for i in range(n-1): B.box("wall", (-17.0, SY+i*(PY-SY)/(n-1), G0), (17.0, PY+.05, G0+UP*(i+1)/n)); y = SY+i*(PY-SY)/(n-1); z = G0+UP*(i+1)/n; B.box("trim", (-16.98, y-.015, z-.035), (16.98, y+.03, z+.006))      # bronze edge, makes the steps readable
for s in (-1, 1):
    for y, z in ((-15.1, .75), (PY-.7, 1.5)):
        B.box("wall", (s*16.9, y, G0), (s*18.0, PY+.1, G0+z)); B.box("trim", (s*16.86, y-.04, G0+z-.02), (s*18.04, PY+.1, G0+z+.07))
for s in (-1, 1): B.box("trim", (s*17.90, Y-.09, 0), (s*18.05, Y+.31, TOP+.02))      # bronze corner edge between the two panels
# columns with bronze bands
def tube(colour, x, r, z0, z1, r2=None, k=12):
    """round shaft without ends: they are never seen"""
    a = len(B.f); B.cyl(colour, (x, -11.0, z0), (x, -11.0, z1), r, k, r2); up = lambda g: abs((B.v[g[1]]-B.v[g[0]]).cross(B.v[g[2]]-B.v[g[0]]).normalized().z) > .5
    keep = [i for i in range(a, len(B.f)) if not up(B.f[i])]; f, u = [B.f[i] for i in keep], [B.uv[i] for i in keep]; B.f[a:], B.uv[a:] = f, u; B.solids[-1] = (a, len(B.f))
for x in (3.2, 7.5, 11.8, 16.1):
    for s in (-1, 1):
        tube("wall", s*x, .52, -.02, TOP+.02)
        for z in (.0, 3.0, 7.6, 12.1): tube("trim", s*x, .55, z, z+(.26 if z == 0 else .42), .51)     # a little conical, so it grips the shaft
# bronze beams between the floors, thin rails in front of the upper windows
for f in (1, 2):
    z = b.z[f]; b.on("front", B, "trim", -16.1, 16.1, -.02, .045, z-.45, z+.2)
    for h in (.62, 1.05): b.on("front", B, "trim", -16.0, 16.0, .14, .18, z+h, z+h+.04)
    for x in (.0, 1.6, 4.65, 6.05, 8.95, 10.35, 13.25, 14.65):
        for s in ((-1, 1) if x else (1,)): b.on("front", B, "trim", s*x-.02, s*x+.02, .02, .17, z+.1, z+1.07)
# roof edge: bronze underside, marble band, bronze rim, dark roof
F, K = -12.8, 8.3
B.box("trim", (-X+.05, F+.05, TOP-.05), (X-.05, K-.02, TOP+.22)); B.box("wall", (-X+.09, F+.09, TOP+.2), (X-.09, K-.04, TOP+1.6))
for lo, hi in (((-X, F), (X, F+.3)), ((-X, K-.3), (X, K)), ((-X, F+.28), (-X+.3, K-.28)), ((X-.3, F+.28), (X, K-.28))): B.box("trim", (*lo, TOP+1.5), (*hi, TOP+1.7))
B.box("roof", (-X+.2, F+.2, TOP+1.5), (X-.2, K-.2, TOP+1.64))
L.box(None, (-X+.5, F+.45, TOP-.08), (X-.5, F+.53, TOP-.04))
for s in (-1, 1): L.box(None, (s*(X-.5), F+.45, TOP-.08), (s*(X-.42), Y-.1, TOP-.04))
L.box(None, (-16.9, PY-.03, -.07), (16.9, PY+.02, -.03))
# chandeliers in the middle of every floor
for f in range(3):
    z, y = b.z[f+1]-.06, Y+2.0; R.box("gold", (-.03, y-.03, z-.9), (.03, y+.03, z+.02))
    for r, a, h in ((1.15, -.95, .5), (.8, -1.3, .42), (.42, -1.6, .35)): R.cyl("gold" if r > 1.1 else "lampshade", (0, y, z+a+h-.04), (0, y, z+a+h+.02), r+.03, 12) if r > 1.1 else None; R.cyl("lampshade", (0, y, z+a), (0, y, z+a+h), r*.93, 12, r)
def place(*parts):
    """drops what lies hidden inside the roof edge, then moves the house to its place"""
    keep = []
    for a, e in B.solids:
        q = [B.v[i] for g in B.f[a:e] for i in g]
        if not all(abs(p.x) < X-.1 and F+.1 < p.y < K-.05 and TOP+.02 < p.z < TOP+1.49 for p in q): keep.append((a, e))
    f, uv, s = [], [], []
    for a, e in keep: s.append((len(f), len(f)+e-a)); f += B.f[a:e]; uv += B.uv[a:e]
    B.f, B.uv, B.solids = f, uv, s
    end = lambda q: abs((q[1]-q[0]).cross(q[2]-q[0]).normalized().z) > .9 and max(p.x for p in q)-min(p.x for p in q) < .09 and max(p.y for p in q)-min(p.y for p in q) < .16      # ends of window bars and posts, hidden in the beams
    s = []; f2, u2 = [], []
    for a, e in B.solids:
        k = [i for i in range(a, e) if not end([B.v[j] for j in B.f[i]])]; s.append((len(f2), len(f2)+len(k))); f2 += [B.f[i] for i in k]; u2 += [B.uv[i] for i in k]
    B.f, B.uv, B.solids = f2, u2, s
    for p in parts:
        used = sorted({i for g in p.f for i in g}); new = {i: k for k, i in enumerate(used)}; p.f = [[new[i] for i in g] for g in p.f]
        p.v = [p.v[i]+Vector((0, BACK, UP)) for i in used]
    finish(*parts)
building.finish = place
b.finish()

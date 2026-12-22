# Kiri_Torii: red torii with a curved tiled roof after Maaz's photos, sized to the map's placeholder on roundabout RB5 (BuildJunctions.luau "Torii"):
# 34 studs wide, 24.5 high, legs at +-11 studs, crossbar 28 studs wide at 17 studs. The name plate is left blank: no readable words.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriLamps"))
import kit
from kit import *
SHEET = "Kiri_Torii_Sheet.png"; STRIP = ["red", "black", "tile", "pan", "stone", "gold", "board", "grey"]      # 128 px each, 2 m across, repeating sideways
COL = {"red": (.80, .135, .085), "black": (.075, .075, .095), "tile": (.23, .225, .22), "pan": (.10, .10, .105), "stone": (.47, .44, .40), "gold": (.72, .52, .20), "board": (.10, .075, .06), "grey": (.42, .42, .44)}
ROUGH = {"red": .5, "black": .5, "gold": .4, "stone": .85}
def torii_sheet():
    N, H = 1024, 128; u, y = np.meshgrid((np.arange(N)+.5)/N, (np.arange(H)+.5)/H); hgt, rgh, px = np.zeros((N, N)), np.zeros((N, N)), np.ones((N, N, 4))
    for k, s in enumerate(STRIP):
        g = np.random.RandomState(90+k); soft = sum(np.sin(2*pi*(g.randint(1, 7)*u+g.randint(0, 2)*y)+g.uniform(0, 6))/(i+2) for i in range(6)); soft = (soft-soft.min())/np.ptp(soft)
        t = .92+.12*soft; h = .5+.05*soft
        if s in ("red", "board"): grain = np.repeat(g.rand(H, N//64), 64, 1)*.5+np.repeat(g.rand(H, 1), N, 1)*.5; t = .96+.04*soft+.03*grain; h = .5+.06*grain
        if s in ("tile", "pan"): f = (u*6) % 1; step = np.clip(f/.10, 0, 1); t = t*(.55+.45*step)*(.85+.28*g.rand(6)[(u*6).astype(int)]); h = .3+.5*(1-f)*step      # overlapping tiles, six per 2 m
        if s == "stone": fine = np.repeat(np.repeat(g.rand(H//4, N//4), 4, 0), 4, 1); t = t*(.80+.2*fine+.12*g.rand(H, N)); h = .5+.2*fine
        r = slice(N-(k+1)*H, N-k*H); hgt[r] = h; rgh[r] = ROUGH.get(s, .6)+.08*(1-soft); px[r, :, :3] = np.array(COL[s])*t[..., None]
    maps(SHEET, px, hgt, P["materials"]["sheet"], rough=rgh)
def S(strip, a, b): k = STRIP.index(strip); e = 2/1024; return (a/2, 1-(k+1)/8+e+min(max(b, 0), 1)*(1/8-2*e))
kit.S = S; torii_sheet(); B = Faces()
LEG, W = 3.08, 4.76; lift = lambda x: .60*(x/W)**2                     # the roof and the beams under it curve up to the ends

def sweep(prof, half, strips, n=16, lean=0):
    """closed outline [(y, z)] carried along the curve from -half to half; one strip per edge; the ends lean outward by `lean` per metre of height"""
    z0 = min(z for _, z in prof); m = Vector((0, sum(y for y, _ in prof)/len(prof), sum(z for _, z in prof)/len(prof)))
    R = [[Vector((x+(lean*(z-z0)*x/half), y, z+lift(x))) for y, z in prof] for x in (half*(2*i/n-1) for i in range(n+1))]
    for a, b in zip(R, R[1:]):
        for j, s in enumerate(strips):
            if s: k = (j+1) % len(prof); (y0, q0), (y1, q1) = prof[j], prof[k]; B.add([a[j], b[j], b[k], a[k]], [S(s, p.x, v) for p, v in ((a[j], .1), (b[j], .1), (b[k], .9), (a[k], .9))], Vector((0, q1-q0, y0-y1)))
    return R[0], R[-1]
def end(rings, strip, w=1.2):
    for r, n in zip(rings, (-X, X)): B.add(r, [S(strip, p.y, .15+.7*(p.z-min(q.z for q in r))/w) for p in r], n)
box = lambda w, a, b: [(-w/2, a), (w/2, a), (w/2, b), (-w/2, b)]       # outlines run anticlockwise seen from +X

# ---- stone feet, tapered round legs with a collar and a neck into the beam
for s in (-1, 1):
    c = (s*LEG, 0)
    B.beam((*c, 0), (*c, .56), (1.14, 1.14), (1.08, 1.08), strip="stone", caps=""); B.beam((*c, .56), (*c, .64), (1.08, 1.08), (.96, .96), strip="stone", caps="1")
    B.rev([(.42, .62), (.335, 5.12)], 24, c, "red", uv=lambda a, z: S("red", z, 1-abs(2*a-1)))
    B.rev([(.335, 5.08), (.45, 5.08), (.45, 5.30), (.30, 5.30), (.30, 5.46)], 24, c, "red", uv=lambda a, z: S("red", a*2, .2+(z-5.08)*1.5))
    for t in (-1, 1): x = s*LEG+t*.33; B.beam((x, 0, 5.03), (x+t*.34, 0, 4.99), (.26, .12), (.26, .08), strip="red", caps="1"); B.beam((x+t*.30, 0, 4.965), (x+t*.30, 0, 5.10), (.10, .30), (.16, .34), strip="red", caps="1")      # wedges on the crossbar
B.beam((-3.92, 0, 4.76), (3.92, 0, 4.76), (.32, .42), strip="red")     # crossbar right through both legs
# ---- curved beams, stepped out to the roof
end(sweep(box(.60, 5.15, 5.40), 4.02, ["red", "red", None, "red"], lean=.4), "red"); end(sweep(box(1.16, 5.39, 5.50), 4.32, ["red", "red", None, "red"], lean=.4), "red"); end(sweep(box(1.72, 5.49, 5.58), 4.52, ["red", "red", None, "red"], lean=.4), "red")
# ---- roof: black eave board, tiled slopes that flatten towards the eave, round rolls, ridge
E, SL = 1.12, [(1.12, 5.70), (.60, 5.86), (.07, 6.10)]; RH = 4.60
prof = [(-E, 5.57), (E, 5.57), SL[0], SL[1], SL[2], (-.07, 6.10), (-SL[1][0], SL[1][1]), (-E, 5.70)]
ends = sweep(prof, RH, ["black", "black", None, None, None, None, None, "black"], lean=.15); end(ends, "black", .8)
XS = [RH*(2*i/16-1) for i in range(17)]
for s in (-1, 1):
    run = 0
    for (y0, z0), (y1, z1) in zip(SL, SL[1:]):
        L = ((y1-y0)**2+(z1-z0)**2)**.5; f = lambda x, y, z: Vector((x+.15*(z-5.57)*x/RH, s*y, z+lift(x)))
        for a, b in zip(XS, XS[1:]): B.add([f(a, y0, z0), f(b, y0, z0), f(b, y1, z1), f(a, y1, z1)], [S("pan", run, .2), S("pan", run, .8), S("pan", run+L, .8), S("pan", run+L, .2)], Z+Y*s*.3)
        run += L
    M = 21
    for k in range(M):
        x = (k-(M-1)/2)*2*(RH-.09)/(M-1); r = .085; R = []
        for y, z in [(1.145, 5.692)]+SL[1:]: p = f(x, y, z); R.append([p-X*r-Z*.02, p-X*r*.5+Z*.085, p+X*r*.5+Z*.085, p+X*r-Z*.02])
        l = k*.11
        for a, b in zip(R, R[1:]):
            L = (b[0]-a[0]).length
            for m, n in enumerate((-X+Z*.5, Z, X+Z*.5)): B.add([a[m], a[m+1], b[m+1], b[m]], [S("tile", l, m/3), S("tile", l, m/3+.33), S("tile", l+L, m/3+.33), S("tile", l+L, m/3)], n)
            l += L
        B.add(R[0], [S("grey", x, v) for v in (.2, .4, .6, .8)], Y*s)  # pale end tile
end(sweep(box(.26, 6.07, 6.17), 4.64, ["black", "black", "black", "black"]), "black"); LR = 4.72
end(sweep([(-.08, 6.16), (.08, 6.16), (.08, 6.27), (-.08, 6.27)], LR, [None, "black", "black", "black"], lean=(W-LR)/.11), "black")
for s in (-1, 1): x = s*4.59; z = lift(x); B.beam((x-s*.02, 0, 5.80+z), (x+s*.11, 0, 6.13+z), (.36, .10), (.50, .12), strip="grey", caps="01", up=X)      # end tile under the ridge
# ---- name plate: post between crossbar and beam, blank board in a gold frame, leaning forward a little
B.beam((0, 0, 4.95), (0, 0, 5.18), (.34, .28), strip="red", caps="")
t = Vector((0, -.42, 5.36)); b = Vector((0, -.26, 4.60)); u = (t-b).normalized(); n = X.cross(u).normalized(); n = n if n.y < 0 else -n
B.beam(b, t, (.60, .07), strip="board", caps="01", up=-n)
for x in (-.30, .30): B.beam(b+X*x-u*.035, t+X*x+u*.035, (.07, .12), strip="gold", caps="01", up=-n)
for p in (b, t): B.beam(p-X*.265, p+X*.265, (.12, .07), strip="gold", caps="", up=u)
B.beam(t+u*.02-n*.02, Vector((0, -.27, 5.36)), (.34, .10), strip="gold", caps="")
o = B.obj("Body"); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(o.data); bm.free(); part("Body", [o])      # corners joined, so round legs and the curved roof shade smoothly

# Kiri_GrandTemple: three-storey red temple with black tiled roofs after Maaz's photos. Front -Y: stone and red steps under a gable; left and right: white stairs under a gable with a lower porch roof.
# Body (precise: platform, stairs, veranda, ground floor), Roofs (hull: everything from the lowest eave up), Windows (neon panels, joined by slivers hidden inside). No lettering, no crest.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriLamps"))
import kit
from kit import *
SHEET = "Kiri_GrandTemple_Sheet.png"; STRIP = ["red", "planks", "bracket", "tile", "pan", "stone", "plaster", "rafter"]      # 128 px each, 2 m across, repeating sideways
COL = {"red": (.56, .085, .055), "planks": (.42, .062, .045), "bracket": (.54, .08, .05), "tile": (.118, .112, .108), "pan": (.050, .046, .044), "stone": (.66, .65, .62), "plaster": (.84, .82, .76), "rafter": (.50, .075, .05)}
def temple_sheet():
    N, H = 1024, 128; u, y = np.meshgrid((np.arange(N)+.5)/N, (np.arange(H)+.5)/H); hgt, rgh, col = np.zeros((N, N)), np.zeros((N, N)), np.ones((N, N, 4))
    for k, s in enumerate(STRIP):
        g = np.random.RandomState(70+k); soft = sum(np.sin(2*pi*(g.randint(1, 7)*u+g.randint(0, 2)*y)+g.uniform(0, 6))/(i+2) for i in range(6)); soft = soft if s not in ("stone", "plaster") else sum(np.cos(2*pi*(g.randint(1, 7)*u+g.choice([-5, -4, -3, -2, 2, 3, 4, 5])*y)+g.uniform(0, 6)) for i in range(16)); soft = (soft-soft.min())/np.ptp(soft)      # stone and plaster: even blotches without a grain
        fine = g.rand(H, N); grain = np.repeat(g.rand(H, N//32), 32, 1)*.6+np.repeat(g.rand(H, 1), N, 1)*.4; h = .5+.05*soft; t = .92+.12*soft; r0 = .55
        if s in ("red", "planks", "rafter"): t = t*(.92+.11*grain); h = .5+.10*grain
        if s == "planks": c = np.abs((u*8) % 1-.5)*2; gap = np.clip((c-.93)*20, 0, 1); t = t*(1-.6*gap)*(.92+.16*g.rand(8)[(u*8).astype(int)]); h = h-.4*gap
        if s == "rafter": c = np.abs((u*7) % 1-.5)*2; gap = np.clip((c-.52)*9, 0, 1); t = t*(1-.72*gap); h = .85-.7*gap      # rafters with dark gaps, running across the strip
        if s == "bracket":                                            # rows of stacked blocks, each wider than the one below it
            c = np.abs((u*4) % 1-.5)*2; w = np.where(y < .34, .42, np.where(y < .67, .64, .88)); gap = np.clip((c-w)*14, 0, 1); line = np.clip(1-np.abs((y*3) % 1-.03)*14, 0, 1)
            t = t*(1-.6*gap)*(1-.45*line)*(.9+.1*grain); h = .8-.6*gap-.25*line
        if s in ("tile", "pan"):                                      # tiles overlapping down the slope, five per 2 m
            f = (u*5) % 1; step = np.clip(f/.10, 0, 1); t = t*(.5+.5*step)*(.85+.28*g.rand(5)[(u*5).astype(int)]); h = .3+.5*(1-f)*step; r0 = .62
        if s == "stone": e = np.clip(np.maximum((np.abs(u-.5)*2-.990)*150, (np.abs(y-.5)*2-.93)*30), 0, 1); t = t*(.95+.08*fine)*(1-.4*e); h = h-.3*e; r0 = .8
        if s == "plaster": r0 = .85
        r = slice(N-(k+1)*H, N-k*H); hgt[r] = h; rgh[r] = r0+.08*(1-soft); col[r, :, :3] = np.array(COL[s])*t[..., None]
    maps(SHEET, col, hgt, P["materials"]["sheet"], rough=rgh)
def S(strip, a, b): k = STRIP.index(strip); e = 2/1024; return (a/2, 1-(k+1)/8+e+min(max(b, 0), 1)*(1/8-2*e))
kit.S = S; temple_sheet(); body, roofs, W = Faces(), Faces(), Faces(); B = body

SIDES = {"F": (X, -Y), "B": (-X, Y), "R": (Y, X), "L": (-Y, -X)}        # along the side, outwards
def at(k): e, o = SIDES[k]; return lambda x, d, z: e*x+o*d+Z*z
def wall(k, x0, x1, d, z0, z1, strip): V = at(k); B.add([V(x0, d, z0), V(x1, d, z0), V(x1, d, z1), V(x0, d, z1)], [S(strip, x0, 0), S(strip, x1, 0), S(strip, x1, 1), S(strip, x0, 1)], SIDES[k][1])
def floor(k, x0, x1, d0, d1, z, strip, n=Z, row=1.3):
    V = at(k); m = max(1, round(abs(d1-d0)/row))
    for i in range(m): a, b = (d0+(d1-d0)*j/m for j in (i, i+1)); B.add([V(x0, a, z), V(x1, a, z), V(x1, b, z), V(x0, b, z)], [S(strip, x0, 0), S(strip, x1, 0), S(strip, x1, 1), S(strip, x0, 1)], n)
def box(k, x0, x1, d0, d1, z0, z1, strip, faces="fsb"):
    """front, sides, top (t) and bottom of a block; its back sits in the wall"""
    V = at(k); e, o = SIDES[k]
    if "f" in faces: B.add([V(x0, d1, z0), V(x1, d1, z0), V(x1, d1, z1), V(x0, d1, z1)], [S(strip, x0, .1), S(strip, x1, .1), S(strip, x1, .9), S(strip, x0, .9)], o)
    if "s" in faces: [B.add([V(x, d0, z0), V(x, d1, z0), V(x, d1, z1), V(x, d0, z1)], [S(strip, d0, .1), S(strip, d1, .1), S(strip, d1, .9), S(strip, d0, .9)], n) for x, n in ((x0, -e), (x1, e))]
    for c, z, n in (("t", z1, Z), ("b", z0, -Z)):
        if c in faces: B.add([V(x0, d0, z), V(x1, d0, z), V(x1, d1, z), V(x0, d1, z)], [S(strip, x0, .1), S(strip, x1, .1), S(strip, x1, .9), S(strip, x0, .9)], n)
def bar(k, d, p, q, w, t, strip="red"):
    """wooden bar on a wall at depth d from (x, z) to (x, z): front and two sides"""
    V = at(k); p, q = V(p[0], d, p[1]), V(q[0], d, q[1]); n = SIDES[k][1]; u = (q-p).normalized(); c = u.cross(n)*(w/2); f = n*t; L = (q-p).length; o = p.x*.7+p.y*.4+p.z*.3
    for a, b, m in ((-c+f, c+f, n), (c+f, c-f*.2, c), (-c-f*.2, -c+f, -c)): B.add([p+a, p+b, q+b, q+a], [S(strip, o, .1), S(strip, o, .9), S(strip, o+L, .9), S(strip, o+L, .1)], m)
def lattice(k, x0, x1, d, z0, z1, nv, nh, w=.045):
    """glowing panel 3 cm off the wall with flat bars in front; their ends run into the frame around it"""
    V, n = at(k), SIDES[k][1]; W.add([V(x0, d+.03, z0), V(x1, d+.03, z0), V(x1, d+.03, z1), V(x0, d+.03, z1)], [(0, 0)]*4, n); W.wire(V(x0, d+.03, z1), Vector((0, 0, z1)))
    for i in range(1, nv): x = x0+(x1-x0)*i/nv; e = w*(2 if i*2 == nv else 1)/2; B.add([V(x-e, d+.06, z0), V(x+e, d+.06, z0), V(x+e, d+.06, z1), V(x-e, d+.06, z1)], [S("planks", .1, .3), S("planks", .1, .6), S("planks", .2, .6), S("planks", .2, .3)], n)
    for i in range(1, nh): z = z0+(z1-z0)*i/nh; B.add([V(x0, d+.065, z-w/2), V(x1, d+.065, z-w/2), V(x1, d+.065, z+w/2), V(x0, d+.065, z+w/2)], [S("red", x0, .3), S("red", x1, .3), S("red", x1, .6), S("red", x0, .6)], n)
def column(p, r, z0, z1, k=None, sides=8):
    """round pillar; with k only the half in front of that wall"""
    if not k: B.rev([(r, z0), (r*.94, z1)], sides, c=p, strip="red", uv=lambda t, z: S("red", z, .1+.8*t)); return
    e, o = SIDES[k]; q = lambda a, z: Vector((*p, z))+e*(r*cos(a))+o*(r*sin(a))
    for i in range(4): a, b = pi*i/4, pi*(i+1)/4; B.add([q(a, z0), q(b, z0), q(b, z1), q(a, z1)], [S("red", z, .1+.8*y) for z, y in ((z0, i/4), (z0, (i+1)/4), (z1, (i+1)/4), (z1, i/4))], e*cos((a+b)/2)+o*sin((a+b)/2))
def storey(k, L, d, z0, rail, head, top, posts, bays):
    """one wall of a floor. posts: x of the pillars, bays between them: l lattice, s upright slats, r red boards, D dark front doors, R red side doors"""
    V = at(k); wall(k, -L, L, d, z0, head, "planks"); wall(k, -L, L, d, head, top, "plaster"); run = [(-L, z0+.12, .24), (-L, head+.05, .26), (-L, top-.07, .14)]
    for x, z, w in run: bar(k, d, (-L, z), (L, z), w, .14)
    for x in posts:
        if abs(x) < L-.01: column(V(x, d, 0).xy, .19, z0, top, k)
        elif k in "FB": column(V(x, d, 0).xy, .22, z0, top)
        for w, t, a, b in ((.36, .34, top-.42, top-.20), (.66, .5, top-.20, top)): box(k, x-w, x+w, d, d+t, a, b, "red")      # stepped brackets on every pillar
    for a, b, c in zip(posts, posts[1:], bays):
        a, b = a+.16, b-.16; w = b-a; h = head-rail
        if c in "lsr": bar(k, d, (a, rail), (b, rail), .15, .12)
        if c == "l": lattice(k, a, b, d, rail+.05, head-.05, max(3, round(w/.30)), max(3, round(h/.32)))
        if c == "s": lattice(k, a, b, d, rail+.05, head-.05, max(4, round(w/.21)), 1, .075)
        if c == "r": [bar(k, d, (x, rail), (x, head), .09, .07) for x in (a+w/3, a+w*2/3)]
        if c in "DR":
            z1 = z0+.22; m = (a+b)/2
            if c == "D": box(k, a, b, d, d+.05, z1, head-.05, "pan", "f")
            for x in (a+.05, m, b-.05): bar(k, d, (x, z1), (x, head), .13, .11)
            for f in (.33, .72): z = z1+(head-z1)*f; bar(k, d, (a, z), (b, z), .10, .09)
            for s in (-1, 1): box(k, m+s*.2-.05, m+s*.2+.05, d, d+.15, z1+.95, z1+1.2, "tile", "fstb")      # handles
def railing(k, d, x0, x1, z, ends=(1, 1), h=.95):
    V = at(k); n = max(1, round((x1-x0)/2.1))
    for i in range(n+1):
        if (i == 0 and not ends[0]) or (i == n and not ends[1]): continue
        x = x0+(x1-x0)*i/n; e = .3 if (i in (0, n)) else 0; B.beam(V(x, d, z), V(x, d, z+h+e), (.17 if e else .12,)*2, strip="red", caps="1")
        if e: B.beam(V(x, d, z+h+e), V(x, d, z+h+e+.12), (.21, .21), (.09, .09), strip="tile", caps="01")
    for t, w in ((h, .11), (h*.62, .07), (h*.28, .07)): B.beam(V(x0, d, z+t), V(x1, d, z+t), (.09, w), strip="red", caps="")

def capbar(pts, w, h, strip="tile", ends="01"):
    """rounded ridge bar along pts"""
    R = []
    for i, p in enumerate(pts): u = pts[min(i+1, len(pts)-1)]-pts[max(i-1, 0)]; c = Vector((u.x, u.y, 0)).normalized().cross(Z); R.append([p-c*w, p-c*w*.65+Z*h, p+c*w*.65+Z*h, p+c*w])
    o = 0
    for a, b in zip(R, R[1:]):
        L = (b[0]-a[0]).length; c = (a[3]-a[0])
        for m, n in enumerate((-c+Z*.2, Z, c+Z*.2)): B.add([a[m], a[m+1], b[m+1], b[m]], [S(strip, o, .15), S(strip, o, .85), S(strip, o+L, .85), S(strip, o+L, .15)], n)
        o += L
    for e, a, b in (("0", R[0], R[1]), ("1", R[-1], R[-2])):
        if e in ends: B.add(a, [S(strip, .1, v) for v in (.2, .4, .6, .8)], a[0]-b[0])
def roll(pts, c, r=.15, t=.15, o=0):
    """round tile roll up a slope through pts, c = sideways direction"""
    R = [[p-c*r-Z*.03, p-c*r*.5+Z*t, p+c*r*.5+Z*t, p+c*r-Z*.03] for p in pts]
    for a, b in zip(R, R[1:]):
        L = (b[0]-a[0]).length
        for m in range(3): B.add([a[m], a[m+1], b[m+1], b[m]], [S("tile", o, m/3), S("tile", o, (m+1)/3), S("tile", o+L, (m+1)/3), S("tile", o+L, m/3)], [-c+Z*.6, Z, c+Z*.6][m])
        o += L
    B.add(R[0], [S("tile", .15, v) for v in (.2, .4, .6, .8)], R[0][0]-R[1][0])
KS = [-1, -.91, -.78, -.55, 0, .55, .78, .91, 1]
def skirt(E, I, ze, zt, lift, sp, wl, cut={}):
    """roof ring from the eave half sizes E at height ze up to I at zt, corners swept up; under it fascia, two rows of rafters and the boards back to the wall wl = (x, y, z). cut: rolls stop early behind a gable"""
    for k, (e, o) in SIDES.items():
        V = at(k); j = 0 if k in "FB" else 1; L, O, li, oi, wx, wo = E[j], E[1-j], I[j], I[1-j], wl[j], wl[1-j]; half = lambda d: L+(li-L)*d
        P = lambda t, d: V(t*half(d), O+(oi-O)*d, ze+(zt-ze)*(.62*d+.38*d*d)+lift*abs(t)**4*(1-d)**1.4); run = ((O-oi)**2+(zt-ze)**2)**.5
        for a, b in ((0, .45), (.45, 1)):
            for s, t in zip(KS, KS[1:]): B.add([P(s, a), P(t, a), P(t, b), P(s, b)], [S("pan", a*run, .2), S("pan", a*run, .8), S("pan", b*run, .8), S("pan", b*run, .2)], Z)
        n = int(2*(L-.2)/sp)
        for i in range(n):
            x = (i-(n-1)/2)*sp; lim = min(1, (L-abs(x))/(L-li)-.02)
            runs = [(-.02, lim)]
            for w, m, zb, zr in cut.get(k, ()):
                if abs(x) < w: q = 1-abs(x)/w; g = zb+(zr-zb)*(.55*q+.45*q*q); up = next((d/20 for d in range(20) if P(x/half(d/20), d/20).z > g-.1 and d/20 > m), 1); runs = [(-.02, min(lim, m))]+([(up, lim)] if up < lim-.08 else [])
            for a, b in runs:
                if b > .06: roll([P(x/half(max(d, 0)), d) for d in [a]+([.45] if a < .3 and b > .6 else [])+[b]], e, .17, .15, i*.13)
        for s, t in zip(KS, KS[1:]):
            p, q = P(s, 0), P(t, 0); xs = [S("red", s*L, 0)[0], S("red", t*L, 0)[0]]; f = lambda st, a, b: [S(st, s*L, a), S(st, t*L, a), S(st, t*L, b), S(st, s*L, b)]; i = o*-.05
            wp = lambda t: V(t*(wx+.5), wo+.5, wl[2]); mid = lambda t, p: (p-Z*.36+i+wp(t))/2; a, b, c, d = mid(s, p), mid(t, q), wp(s), wp(t); dz = Z*.17; xm, xw = (L+wx+.5)/2, wx+.5; g = lambda x0, x1: [S("rafter", s*x0, 0), S("rafter", t*x0, 0), S("rafter", t*x1, 1), S("rafter", s*x1, 1)]      # rafters run straight out
            B.add([p-Z*.11, q-Z*.11, q, p], f("pan", .2, .7), o); B.add([p-Z*.36+i, q-Z*.36+i, q-Z*.11, p-Z*.11], f("red", .1, .9), o)      # tile edge, red eave board
            B.add([p-Z*.36+i, q-Z*.36+i, b+dz, a+dz], g(L, xm), -Z); B.add([a, b, b+dz, a+dz], f("red", .1, .9), o); B.add([a, b, d, c], g(xm, xw), -Z)
        B.add([V(-wx-.5, wo+.5, wl[2]), V(wx+.5, wo+.5, wl[2]), V(wx, wo-.0, wl[2]), V(-wx, wo-.0, wl[2])], [S("bracket", -wx, 0), S("bracket", wx, 0), S("bracket", wx, 1), S("bracket", -wx, 1)], -Z)
        c0 = P(1, 0); h = P(1, 1)-c0; h.z = 0; h.normalize(); capbar([P(1, d)-Z*.10 for d in (.05, .25, .55, 1)], .2, .44); f = P(1, .05)      # hip ridge with a horn at its foot and a small one half way up
        for p, s in ((f+Z*.12, 1), (P(1, .5)+Z*.28, .75)): B.beam(p+h*.30*s, p-h*.22*s+Z*.10*s, (.34*s, .36*s), (.26*s, .28*s), strip="tile", caps="0"); B.beam(p-h*.14*s+Z*.05*s, p-h*.40*s+Z*.40*s, (.24*s, .26*s), (.09*s, .1*s), strip="tile")
def gable(k, a0, a1, w, zb, zr, sp, win, drop=.0, ridge=True, back=False):
    """gabled roof along the outward direction of side k, from a0 to its open end a1: half width w, foot zb, ridge zr. win = (half width, foot, height, bars across, bars up) of the glowing triangle"""
    V = at(k); e, o = SIDES[k]; pf = lambda s: (w*(1-s), zb+(zr-zb)*(.55*s+.45*s*s)); ss = [0, .33, .67, 1]; ty = a1-.42; n = int((a1-a0-.45)/sp)+1
    for g in (-1, 1):
        A = lambda s, a, up=0: V(g*pf(s)[0], a, pf(s)[1]+up); lens = [0]
        for s, t in zip(ss, ss[1:]):
            l = (A(t, 0)-A(s, 0)).length; q = lens[-1]; lens.append(q+l)
            B.add([A(s, a0), A(s, a1), A(t, a1), A(t, a0)], [S("pan", q, .2), S("pan", q, .8), S("pan", q+l, .8), S("pan", q+l, .2)], Z)
            B.add([A(s, a1, -.42), A(t, a1, -.42), A(t, a1), A(s, a1)], [S("red", q, .1), S("red", q+l, .1), S("red", q+l, .9), S("red", q, .9)], o)                                  # board along the edge
            B.add([A(s, a1, -.42), A(t, a1, -.42), A(t, ty, -.42), A(s, ty, -.42)], [S("red", q, .1), S("red", q+l, .1), S("red", q+l, .9), S("red", q, .9)], -Z)
            for y, m in ((ty, o), (a0, -o))[:1+back]: B.add([V(g*pf(s)[0], y, zb-drop), V(g*pf(t)[0], y, zb-drop), A(t, y), A(s, y)], [S("planks", g*pf(s)[0], 0), S("planks", g*pf(t)[0], 0), S("planks", g*pf(t)[0], 1), S("planks", g*pf(s)[0], 1)], m)
        for i in range(n): roll([A(s, a1-.62-i*sp) for s in ss], o, o=i*.17)
        capbar([A(s, a1-.16, .05) for s in ss], .2, .24)
        p = A(0, a1-.16, .1); B.beam(p-e*g*.2, p+e*g*.14+Z*.16, (.36, .36), (.3, .3), strip="tile"); B.beam(p+e*g*.05+Z*.05, p+e*g*.34+Z*.5, (.24, .24), (.09, .09), strip="tile")
    gw, gz, gh, nv, nh = win; d = ty+.03; W.add([V(-gw, d, gz), V(gw, d, gz), V(0, d, gz+gh)], [(0, 0)]*3, o); W.wire(V(0, d, gz+gh), Vector((0, 0, gz+gh)))
    for p, q in (((-gw-.12, gz-.04), (gw+.12, gz-.04)), ((-gw-.1, gz-.05), (0, gz+gh+.06)), ((gw+.1, gz-.05), (0, gz+gh+.06))): bar(k, ty, p, q, .16, .11)
    for i in range(1, nv): x = gw*(2*i/nv-1); t = gz+gh*(1-abs(x)/gw); B.add([V(x-.025, d+.03, gz), V(x+.025, d+.03, gz), V(x+.025, d+.03, t), V(x-.025, d+.03, t)], [S("planks", .1, .3), S("planks", .1, .6), S("planks", .2, .6), S("planks", .2, .3)], o)
    for i in range(1, nh): z = gz+gh*i/nh; x = gw*(1-i/nh); B.add([V(-x, d+.035, z-.025), V(x, d+.035, z-.025), V(x, d+.035, z+.025), V(-x, d+.035, z+.025)], [S("red", -x, .3), S("red", x, .3), S("red", x, .6), S("red", -x, .6)], o)
    B.beam(V(0, a1+.03, zr-1.15), V(0, a1+.03, zr-.3), (.34, .09), (.62, .09), strip="red", up=o)                                                                                # plain hanging board under the peak
    if ridge: top = [V(0, a, zr-.20+.10*((a-a0)/(a1-a0))**3) for a in (a0, (a0+a1)/2, a1-.05)]; capbar(top, .22, .62); horn(top[-1]+Z*.2, o)
def horn(p, o): B.beam(p-o*.1, p-o*.1+Z*.62, (.62, .3) if abs(o.y) > .5 else (.3, .62), (.42, .22) if abs(o.y) > .5 else (.22, .42), strip="tile", caps="1"); B.beam(p-o*.1+Z*.6, p+o*.02+Z*.92, (.2, .2), (.08, .08), strip="tile")

# ---- stone platform, steps
PX, PY, PZ, VX, VY, FZ = 13.9, 10.95, 1.0, 13.1, 10.2, 2.3
for k in SIDES:
    L, d = (PX, PY) if k in "FB" else (PY, PX); wall(k, -L+.07, L-.07, d-.07, 0, PZ-.2, "stone"); wall(k, -L, L, d, PZ-.2, PZ, "stone"); floor(k, -L, L, d-.07, d, PZ-.2, "stone", -Z)
    floor(k, -L, L, d-4.0, d, PZ, "stone") if k in "FB" else floor(k, -PY+4, PY-4, d-5.0, d, PZ, "stone")
def steps(k, hw, d0, n, rise, run, z0, strip, cheek=.38, foot=0):
    """n rises from z0; the top one ends at depth d0. cheek: side walls"""
    V = at(k); o = SIDES[k][1]
    for i in range(n):
        d = d0+run*(n-1-i); z = z0+rise*(i+1); B.add([V(-hw, d, z-rise), V(hw, d, z-rise), V(hw, d, z), V(-hw, d, z)], [S(strip, -hw, 0), S(strip, hw, 0), S(strip, hw, .6), S(strip, -hw, .6)], o)
        if i < n-1: B.add([V(-hw, d, z), V(hw, d, z), V(hw, d-run, z), V(-hw, d-run, z)], [S(strip, -hw, .2), S(strip, hw, .2), S(strip, hw, .7), S(strip, -hw, .7)], Z)
    if cheek:
        e = SIDES[k][0]; pr = [(d0+run*(n-1)+.1, z0), (d0+run*(n-1)+.1, z0+.38), (d0+.05, z0+rise*n+.1), (d0-.12, z0+rise*n+.1), (d0-.12, z0)]
        for s in (-1, 1):
            a, b = s*hw, s*(hw+cheek)
            for x, m in ((a, -e*s), (b, e*s)): B.add([V(x, *p) for p in pr], [S("stone", p, .1+.8*(z-z0)/(rise*n+.1)) for p, z in pr], m)
            for p, q, m in ((pr[0], pr[1], o), (pr[1], pr[2], Z+o), (pr[2], pr[3], Z), (pr[3], pr[4], -o)): B.add([V(a, *p), V(b, *p), V(b, *q), V(a, *q)], [S("stone", .3, .1), S("stone", .7, .1), S("stone", .7, .9), S("stone", .3, .9)], m)
steps("F", 2.9, PY, 4, .25, .32, 0, "stone"); steps("F", 2.8, 9.3, 5, .26, .3, PZ, "red", 0)
for k in "RL": steps(k, 3.4, VX+.015, 8, FZ/8, .29, 0, "stone")
# ---- veranda: floor, edge, posts, railing
for a, b in ((-VX, -2.8), (2.8, VX)): floor("F", a, b, 9.3, VY, FZ, "stone"); wall("F", a, b, VY, FZ-.34, FZ, "red"); floor("F", a, b, 7.5, VY, FZ-.34, "planks", -Z, 3)
floor("F", -VX, VX, 7.5, 9.3, FZ, "stone"); floor("B", -VX, VX, 7.5, VY, FZ, "stone"); wall("B", -VX, VX, VY, FZ-.34, FZ, "red"); floor("B", -VX, VX, 7.5, VY, FZ-.34, "planks", -Z, 3)
for s, k in ((-1, "F"), (1, "F")): B.add([(s*2.8, -9.3, PZ), (s*2.8, -VY, PZ), (s*2.8, -VY, FZ), (s*2.8, -9.3, FZ)], [S("red", 0, .1), S("red", .9, .1), S("red", .9, .9), S("red", 0, .9)], -X*s); B.add([(s*2.8, -10.52, PZ), (s*2.8, -VY, PZ), (s*2.8, -VY, PZ+.27)], [S("red", 0, .1), S("red", .3, .1), S("red", .3, .4)], X*s)
for k in "RL": floor(k, -7.5, 7.5, 9.2, VX, FZ, "stone"); wall(k, -VY, VY, VX, FZ-.34, FZ, "red"); floor(k, -7.5, 7.5, 9.2, VX, FZ-.34, "planks", -Z, 4)
for k in SIDES:
    V = at(k); L, d, bl, bd = (VX, VY, 9.2, 7.5) if k in "FB" else (VY, VX, 7.5, 9.2); wall(k, -bl, bl, bd-.02, PZ, FZ, "pan"); gap = {"F": 2.8, "R": 3.55, "L": 3.55}.get(k); n = 10 if k in "FB" else 8
    for i in range(n+1):
        x = -L+.12+(2*L-.24)*i/n
        if (gap and abs(x) < gap+.1) or (k in "RL" and i in (0, n)): continue
        B.beam(V(x, d-.14, PZ), V(x, d-.14, FZ-.34), (.24, .24), strip="red", caps="")
    r = L-.1; segs = [(-r, -gap-.12), (gap+.12, r)] if gap else [(-r, r)]
    for i, (a, b) in enumerate(segs): railing(k, d-.1, a, b, FZ, (k in "FB" or i == 1, k in "FB" or (i == 0 and gap)))
# ---- ground floor
G1 = (3.75, 5.45, 6.4); f = [-9.2, -6.05, -3.0, -1.75, 1.75, 3.0, 6.05, 9.2]; storey("F", 9.2, 7.5, FZ, *G1, f, "lllDlll"); storey("B", 9.2, 7.5, FZ, *G1, [-9.2, -6.2, -2.5, 0, 2.5, 6.2, 9.2], "llllll")
for k in "RL": storey(k, 7.5, 9.2, FZ, *G1, [-7.5, -4.6, -2.3, 2.3, 4.6, 7.5], "llRll")
for s in (-1, 1):                                                      # front porch pillars on white feet, tied back to the wall
    p = (s*3.1, -10.62); B.rev([(.36, PZ), (.36, PZ+.12), (.27, PZ+.24)], 8, c=p, strip="stone", uv=lambda t, z: S("stone", .3+t, .3+z*.2)); column(p, .24, PZ+.2, 6.05); B.beam((s*3.1, -10.62, 5.72), (s*3.1, -7.5, 5.95), (.2, .3), strip="red", caps="")
B.beam((-3.9, -10.62, 5.95), (3.9, -10.62, 5.95), (.24, .34), strip="red"); B.beam((-3.1, -10.62, 5.5), (3.1, -10.62, 5.5), (.14, .2), strip="red", caps="")
for s in (-1, 1): box("F", s*3.1-.6, s*3.1+.6, 10.4, 10.84, 6.1, 6.36, "red", "fsbt")
for k in "RL":                                                         # low porch roof over the side stairs
    V = at(k); e, o = SIDES[k]; U, a0, a1, z0, z1 = 5.7, 10.4, 13.75, 6.28, 5.32; Q = lambda x, f, up=0: V(x, a0+(a1-a0)*f, z0+(z1-z0)*f+up); l = 3.5
    B.add([Q(-U, 1), Q(U, 1), Q(U, 0), Q(-U, 0)], [S("pan", 0, .2), S("pan", 0, .8), S("pan", l, .8), S("pan", l, .2)], Z); B.add([Q(-U, 1, -.2), Q(U, 1, -.2), Q(U, 0, -.2), Q(-U, 0, -.2)], [S("rafter", -U, 0), S("rafter", U, 0), S("rafter", U, 1), S("rafter", -U, 1)], -Z)
    B.add([Q(-U, 1, -.2), Q(U, 1, -.2), Q(U, 1), Q(-U, 1)], [S("red", -U, .1), S("red", U, .1), S("red", U, .9), S("red", -U, .9)], o); B.add([Q(-U, 0, -.2), Q(U, 0, -.2), Q(U, 0), Q(-U, 0)], [S("red", -U, .1), S("red", U, .1), S("red", U, .9), S("red", -U, .9)], -o)
    for s in (-1, 1): B.add([Q(s*U, 0, -.2), Q(s*U, 1, -.2), Q(s*U, 1), Q(s*U, 0)], [S("red", 0, .1), S("red", l, .1), S("red", l, .9), S("red", 0, .9)], e*s); capbar([Q(s*(U-.12), 1, -.03), Q(s*(U-.12), 0, -.03)], .2, .24)
    for i in range(18): x = (i-8.5)*.6; roll([Q(x, 1.01), Q(x, 0)], e, o=i*.13)
    for s in (-1, 1): column(V(s*4.1, 12.9, 0).xy, .2, FZ, 5.42); B.beam(V(s*4.1, 12.9, 5.2), V(s*4.1, 9.2, 5.75), (.16, .24), strip="red", caps="")
    B.beam(V(-5.1, 12.9, 5.28), V(5.1, 12.9, 5.28), (.2, .26), strip="red")
# ---- roofs and upper floors
B = roofs
skirt((12.6, 10.9), (8.0, 6.2), 6.75, 8.6, .75, .69, (9.2, 7.5, 6.4), {"F": [(5.7, .2, 6.95, 10.5)], "R": [(4.9, .3, 7.1, 10.0)], "L": [(4.9, .3, 7.1, 10.0)]})
gable("F", 6.15, 10.35, 5.7, 6.95, 10.5, .76, (2.9, 7.75, 1.75, 16, 7), .3, back=True)
for k in "RL": gable(k, 7.95, 11.65, 4.9, 7.1, 10.0, .74, (2.5, 7.75, 1.45, 14, 6), .3, back=True)
def balcony(bx, by, z, hx, hy):
    for k in SIDES:
        L, d, i = (bx, by, hy) if k in "FB" else (by, bx, hx); V = at(k); B.add([V(-L, d, z), V(L, d, z), V(L, i, z), V(-L, i, z)], [S("planks", -L, 0), S("planks", L, 0), S("planks", L, 1), S("planks", -L, 1)], Z)
        wall(k, -L, L, d, z-.3, z, "red"); railing(k, d-.1, -L+.1, L-.1, z, (k in "FB",)*2, .8)
balcony(8.0, 6.2, 8.75, 6.8, 5.3); G2 = (9.75, 10.95, 11.8); p = [-6.8, -4.15, -1.75, 1.75, 4.15, 6.8]
for k in "FB": storey(k, 6.8, 5.3, 8.75, *G2, p, "sssss")
for k in "RL": storey(k, 5.3, 6.8, 8.75, *G2, [-5.3, -3.1, -1.05, 1.05, 3.1, 5.3], "sssss")
skirt((9.9, 8.2), (5.8, 4.4), 12.2, 13.7, .8, .68, (6.8, 5.3, 11.8))
balcony(5.8, 4.4, 13.85, 4.4, 3.0); G3 = (14.6, 15.75, 16.55)
for k in "FB": storey(k, 4.4, 3.0, 13.85, *G3, [-4.4, -1.9, 0, 1.9, 4.4], "rllr")
for k in "RL": storey(k, 3.0, 4.4, 13.85, *G3, [-3.0, -1.5, 0, 1.5, 3.0], "llll")
skirt((7.8, 6.1), (4.95, 3.6), 17.0, 18.0, .85, .58, (4.4, 3.0, 16.55))
for k in "RL": gable(k, 0, 5.37, 3.6, 18.0, 19.75, .58, (1.75, 18.22, .85, 12, 4), .0, ridge=False)
top = [Vector((x, 0, 19.54+.22*(abs(x)/5.3)**2.5)) for x in (-5.32, -3.6, -1.6, 1.6, 3.6, 5.32)]; capbar(top, .24, .66); horn(top[0]+X*.05+Z*.2, -X); horn(top[-1]-X*.05+Z*.2, X)
W.wire(*[Vector((0, 0, z)) for z in sorted({5.4, 10.9, 15.7, 9.5, 9.2, 19.07})])
def weld(F, name): o = F.obj(name); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(o.data); bm.free(); part(name, [o])
for F, name in ((body, "Body"), (roofs, "Roofs"), (W, "Windows")): weld(F, name)

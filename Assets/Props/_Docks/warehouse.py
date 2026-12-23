# Shared by Dock_Warehouse_B (closed; Dock_Warehouse is the owner's own model) and Dock_Warehouse_Drive (cars drive through the short ends): red brick dock warehouse after Maaz's picture.
# Sizes: Assets/City/Map/Docs/DOCKS_DIMENSIONS.md on map-v2 (check() at the end tests its fixed limits). x = along the road, front -Y, pivot in the middle of the walls.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriLamps"))
import kit
from kit import *
import bmesh
from math import hypot
BRICK, SHEET_D, N, BT, WIDE = "Dock_Brick.png", "Dock_Sheet.png", 1024, 4.48, 6.0      # BT: metres across the brick texture, WIDE: across the sheet
ROWS = {"base": (0, 208), "trim": (212, 84), "roof": (300, 192), "ceil": (496, 96), "door": (596, 176), "arch": (776, 56), "hazard": (836, 72), "iron": (912, 48), "white": (964, 24)}      # first pixel row from the bottom, height
def S(s, a, b): y, h = ROWS[s]; return (a/WIDE, (y+2+min(max(b, 0), 1)*(h-4))/N)
kit.S = S
Q4 = ((0, 0), (1, 0), (1, 1), (0, 1))

def textures():
    g = np.random.RandomState(8); u, v = np.meshgrid((np.arange(N)+.5)/N, (np.arange(N)+.5)/N)
    def soft(h, w, seed, a=6, b=3, n=12): r = np.random.RandomState(seed); x, y = np.meshgrid(np.arange(w)/w, np.arange(h)/h); s = sum(np.sin(2*pi*(r.randint(1, a+1)*x+r.randint(-b, b+1)*y)+r.uniform(0, 6))/(1+i*.2) for i in range(n)); return (s-s.min())/np.ptp(s)
    def joints(x, y, bw, bh, w): d = np.minimum(np.minimum(x % bw, bw-x % bw), np.minimum(y % bh, bh-y % bh)); return np.clip(w-d, 0, 1)
    # brick wall: 40 rows of 14, half a brick shifted every other row
    bw, bh = N/14, N/40; r = (v*40).astype(int); x = u*N+(r % 2)*bw/2; c = (x/bw).astype(int) % 14; k = joints(x, v*N, bw, bh, 2.2)
    tone, hue = g.uniform(.83, 1.12, (40, 14))[r, c], g.rand(40, 14)[r, c]
    col = np.array((.56, .245, .18))*(1-hue[..., None])+np.array((.50, .275, .21))*hue[..., None]; col = np.where((g.rand(40, 14) < .05)[r, c][..., None], np.array((.43, .21, .17)), col)
    col = col*(tone*(.93+.10*soft(N, N, 1, 9, 9)+.10*(g.rand(N, N)-.5)))[..., None]; col = col*(1-k[..., None])+np.array((.47, .40, .355))*k[..., None]
    px = np.ones((N, N, 4)); px[..., :3] = np.clip(col, 0, 1); maps(BRICK, px, np.clip(.8-.6*k+.12*g.rand(N, N), 0, 1), P["materials"]["brick"])
    px, H, R = np.ones((N, N, 4)), np.full((N, N), .5), np.full((N, N), .7)
    def row(n, c, rough, amt=.12, grain=.05):
        y, h = ROWS[n]; q = slice(y, y+h); px[q, :, :3] = np.array(c)*(1-amt/2+amt*soft(h, N, y+1, 9, 1)+grain*(g.rand(h, N)-.5)*2)[..., None]; R[q] = rough; return px[q][..., :3], H[q], *np.meshgrid(np.arange(N)+.5, np.arange(h)+.5), h
    STONE = (.66, .62, .555)
    C, Z_, x, y, h = row("base", STONE, .9, .16, .08); rr = (y/h*2).astype(int); x2 = x+rr*37; k = joints(x2, y, N/8, h/2, 2.6); C *= g.uniform(.86, 1.08, (2, 8))[rr, (x2/(N/8)).astype(int) % 8][..., None]; C *= (1-.45*k)[..., None]; Z_ -= .4*k; C *= (1-.22*np.clip(1-y/(h*.3), 0, 1))[..., None]      # two courses of blocks, a little dirt at the foot
    C, Z_, x, y, h = row("trim", STONE, .88, .10, .05); k = np.clip(2-np.abs((x % (N/7))-N/14), 0, 1); C *= (1-.35*k)[..., None]; Z_ -= .3*k
    C, Z_, x, y, h = row("roof", (.205, .235, .285), .48, .08, .012); p = N/9; d = np.abs(x % p-p/2); C *= g.uniform(.95, 1.05, 9)[(x/p).astype(int)][..., None]; C *= np.where(d < 5, 1.45, np.where(d < 11, .52, 1))[..., None]; Z_ += .45*np.clip(6-d, 0, 1)      # standing seams, 0.67 m apart
    C, Z_, x, y, h = row("ceil", (.27, .285, .30), .7, .08, .02); w = .5+.5*np.sin(2*pi*x/N*24); C *= (.72+.36*w)[..., None]; Z_ += .3*(w-.5)
    C, Z_, x, y, h = row("door", (.095, .205, .165), .6, .14, .05); p = N/24; d = np.minimum(x % p, p-x % p); C *= g.uniform(.88, 1.1, 24)[(x/p).astype(int)][..., None]; k = np.clip(2-d, 0, 1); C *= (1-.5*k)[..., None]; Z_ -= .4*k; C *= (1-.25*np.clip(1-y/(h*.12), 0, 1))[..., None]
    C, Z_, x, y, h = row("arch", (.55, .25, .185), .88, .12, .06); p = N/54; d = np.minimum(x % p, p-x % p); C *= g.uniform(.78, 1.15, 54)[(x/p).astype(int) % 54][..., None]; k = np.clip(1.8-d, 0, 1); C[:] = C*(1-k[..., None])+np.array((.47, .40, .355))*k[..., None]; Z_ -= .4*k      # bricks standing on end, round the arches
    C, Z_, x, y, h = row("hazard", (.93, .70, .07), .55, .06, .02); k = ((x+y*1.0) % (N/8) < N/16); C[k] = np.array((.055, .055, .06)); C *= (.92+.1*soft(h, N, 77, 12, 2))[..., None]
    row("iron", (.085, .09, .10), .5, .12, .02); row("white", (.86, .85, .80), .6, .03, .01)
    px[..., :3] = np.clip(px[..., :3], 0, 1); maps(SHEET_D, px, np.clip(H, 0, 1), P["materials"]["sheet"], rough=R)

# ---- sizes. The stone foot (0.1 thick) stands exactly on the biggest footprint the map allows, 36.40 x 21.84
XO, YO, T, FOOT = 18.10, 10.82, .45, .10
ZE, ZR, EAVE, VERGE, RT = 8.96, 13.50, .60, .40, .20                   # wall top, inside of the ridge, roof past the walls at the sides and the ends, roof thickness
K = (ZR-ZE)/YO; OW, OH, SW = 4.50, 5.90, .95                           # half width and height of the end opening, width of its stone frame
BAYS, DW, DH = (-10.64, 0, 10.64), 6.16, 5.04                          # loading doors: middles, width, height
soffit = lambda y: ZR-abs(y)*K

def build(drive):
    textures(); W, B, R, G, L, H = Faces(), Faces(), Faces(), Faces(), Faces(), Faces()      # Walls (brick), Trim, Roof, Windows, Lights, HallLights
    def brick(pts, n, F=W): F.add(pts, [((p[1] if abs(n[0]) > .5 else p[0])/BT, p[2]/BT) for p in pts], n)
    def bx(F, x0, x1, y0, y1, z0, z1, s, skip="", along=None):
        """box; the strip runs along its longest side unless `along` says so. skip: faces left out (x -X, X +X, y, Y, z, Z)"""
        lo, hi = (x0, y0, z0), (x1, y1, z1); m = along if along is not None else max(range(3), key=lambda i: hi[i]-lo[i])
        for ax in range(3):
            for e in (0, 1):
                if "xyz"[ax] in skip and not e or "XYZ"[ax] in skip and e: continue
                a, b = [i for i in range(3) if i != ax]; pts = []
                for q in Q4: p = [0, 0, 0]; p[ax] = (lo, hi)[e][ax]; p[a] = (lo, hi)[q[0]][a]; p[b] = (lo, hi)[q[1]][b]; pts.append(p)
                l = m if m != ax else a; o = b if l == a else a; n = [0, 0, 0]; n[ax] = 2*e-1
                if s == "brick": brick(pts, n) if ax < 2 else F.add(pts, [(p[0]/BT, p[1]/BT) for p in pts], n)
                else: F.add(pts, [S(s, p[l]+.37*ax, (p[o]-lo[o])/(hi[o]-lo[o])) for p in pts], n)
    def bar(hide, *a, **k):
        """B.beam without the side that faces `hide` (it lies against something)"""
        t = Faces(); t.n = B.n; B.n += 1; t.beam(*a, **k); i = 0
        for f in t.f:
            q = [t.v[j] for j in f]; m = (q[1]-q[0]).cross(q[-1]-q[0]).normalized()
            if m.dot(Vector(hide).normalized()) < .9: B.add(q, t.uv[i:i+len(f)], m)
            i += len(f)
    # ---- walls: outside, and for the drive-through also the inside and the edges of the openings
    ow, oh = OW+.04, OH+.04                                             # the stone frame lines the opening, 4 cm in front of the brick
    for sy in (1, -1):
        brick([(-XO, sy*YO, 0), (XO, sy*YO, 0), (XO, sy*YO, ZE), (-XO, sy*YO, ZE)], (0, sy, 0))
        if drive: y = sy*(YO-T); z = soffit(y); brick([(-XO+T, y, 0), (XO-T, y, 0), (XO-T, y, z), (-XO+T, y, z)], (0, -sy, 0))
    def end(x, y, z, n):
        if not drive: brick([(x, -y, 0), (x, y, 0), (x, y, z), (x, 0, ZR), (x, -y, z)], n); return
        for sy in (1, -1): brick([(x, sy*ow, 0), (x, sy*y, 0), (x, sy*y, oh), (x, sy*ow, oh)], n)
        brick([(x, -y, oh), (x, -ow, oh), (x, ow, oh), (x, y, oh), (x, y, z), (x, 0, ZR), (x, -y, z)], n)
    for sx in (1, -1):
        end(sx*XO, YO, ZE, (sx, 0, 0))
        if drive:
            end(sx*(XO-T), YO-T, soffit(YO-T), (-sx, 0, 0)); a, b = sx*XO, sx*(XO-T)
            for sy in (1, -1): W.add([(a, sy*ow, 0), (b, sy*ow, 0), (b, sy*ow, oh), (a, sy*ow, oh)], [(p/BT, q/BT) for p, q in ((0, 0), (T, 0), (T, oh), (0, oh))], (0, -sy, 0))
            W.add([(a, -ow, oh), (b, -ow, oh), (b, ow, oh), (a, ow, oh)], [(p/BT, q/BT) for p, q in ((0, 0), (0, T), (2*ow, T), (2*ow, 0))], -Z)
    # ---- stone: foot, cornice under the eaves, slanting edges of the gables, frames of the end openings
    XF, YF = XO+FOOT, YO+FOOT
    def foot(x0, x1, y0, y1, skip): bx(B, x0, x1, y0, y1, 0, 1.2, "base", "z"+skip, along=0 if x1-x0 > y1-y0 else 1)
    edges = [-XF]+[c+s*DW/2 for c in BAYS for s in (-1, 1)]+[XF]
    for a, b in zip(edges[::2], edges[1::2]): foot(a, b, -YF, -YO, "Y")
    foot(-XF, XF, YO, YF, "y")
    for sx in (1, -1):
        a, b = sorted((sx*XO, sx*XF))
        for sy in (1, -1): c, d = sorted((sy*(OW+SW), sy*YF)); foot(a, b, c, d, ("x" if sx > 0 else "X"))
        if drive:
            for sy in (1, -1): c, d = sorted((sx*(XO-T), sx*(XO-T-FOOT))); e, f = sorted((sy*(OW+SW), sy*(YO-T))); foot(c, d, e, f, "X" if sx > 0 else "x")
    if drive:
        for sy in (1, -1): c, d = sorted((sy*(YO-T), sy*(YO-T-FOOT))); foot(-XO+T, XO-T, c, d, "xX"+("Y" if sy > 0 else "y"))
    for sy in (1, -1): c, d = sorted((sy*YO, sy*(YF+.04))); bx(B, -XF-.04, XF+.04, c, d, 8.46, ZE, "trim", "Y" if sy < 0 else "y")
    for sx in (1, -1):
        for sy in (1, -1): bar((-sx, 0, 0), (sx*(XO+.05), sy*(YF+.02), soffit(YF+.02)-.24), (sx*(XO+.05), 0, ZR-.24), (.18, .44), strip="trim", caps="")
        a, b = sorted((sx*(XO-(T+.06 if drive else 0)), sx*(XF+.06))); back = "" if drive else ("x" if sx > 0 else "X")
        for sy in (1, -1):
            c, d = sorted((sy*OW, sy*(OW+SW))); bx(B, a, b, c, d, 0, 3.1, "hazard", "zZ"+back); bx(B, a, b, c, d, 3.1, OH, "trim", "zZ"+back)
        bx(B, a, b, -OW-SW, OW+SW, OH, OH+SW, "trim", back)
    # ---- sliding doors on a rail
    def door(O, ex, n, w, h, over, y0=.14):
        """two leaves hanging in front of the wall; O: foot of the door's middle on the wall, ex: to the right, n: out of the wall"""
        O, ex, n = Vector(O), Vector(ex), Vector(n); p = lambda a, z, d: O+ex*a+Z*z+n*d
        for s in (1, -1):
            a, b = 0, s*w/2; B.add([p(a, .05, y0), p(b, .05, y0), p(b, h, y0), p(a, h, y0)], [S("door", q, r) for q, r in ((a, 0), (b, 0), (b, 1), (a, 1))], n)
            for c, m in ((b, s),): B.add([p(c, .05, 0), p(c, .05, y0), p(c, h, y0), p(c, h, 0)], [S("iron", q, .5) for q in (0, .1, 2, 2.1)], ex*m)
            for q, r in ((.10, .16), (.90, .16)): x = a+(b-a)*q; bar(-n, p(x, h-.75, y0+.02), p(x, h+.33, y0+.02), (.14, .05), strip="iron", caps="", up=n)
            bar(-n, p(s*.2, 1.1, y0+.04), p(s*.2, 1.7, y0+.04), (.07, .08), strip="iron", caps="01", up=n)
        B.add([p(-.02, .05, y0+.01), p(.02, .05, y0+.01), p(.02, h, y0+.01), p(-.02, h, y0+.01)], [S("iron", q, .5) for q in (0, .1, 2, 2.1)], n)      # the gap between the leaves
        B.add([p(-w/2, h, 0), p(w/2, h, 0), p(w/2, h, y0), p(-w/2, h, y0)], [S("iron", q, r) for q, r in ((0, 0), (w, 0), (w, 1), (0, 1))], Z)
        if over: B.beam(p(-w/2-over, h+.30, .14), p(w/2+over, h+.30, .14), (.14, .17), strip="iron", up=Z)
    for x in BAYS: door((x, -YO, 0), X, -Y, DW, DH, 1.25)
    if not drive:
        for sx in (1, -1): door((sx*XO, 0, 0), Y*sx, X*sx, 2*OW, OH, 0, y0=.10)
    # ---- windows: glass and bars lie just in front of the brick, the brick arch stands out round them. Glass glows at night, so it is a part of its own
    def window(O, ex, n, out, bars, sill=True):
        """out: outline [(a, z)] anticlockwise from the right end of the sill; bars: ((a, z), (a, z))"""
        O, ex, n = Vector(O), Vector(ex), Vector(n); p = lambda a, z, d: O+ex*a+Z*z+n*d; ca, cz = sum(a for a, _ in out)/len(out), sum(z for _, z in out)/len(out)
        G.add([p(a, z, .02) for a, z in out], [(0, 0)]*len(out), n); m = [Vector((a-ca, z-cz)).normalized()*.32 for a, z in out]; t = 0; closed = not sill
        for i in range(len(out) if closed else len(out)-1):
            j = (i+1) % len(out); (a, z), (b, y) = out[i], out[j]; q = hypot(b-a, y-z); a2, z2, b2, y2 = a+m[i].x, z+m[i].y, b+m[j].x, y+m[j].y
            B.add([p(a, z, .11), p(b, y, .11), p(b2, y2, .11), p(a2, z2, .11)], [S("arch", *r) for r in ((t, 0), (t+q, 0), (t+q, 1), (t, 1))], n)
            for c, e, s in (((a, z), (b, y), -1), ((a2, z2), (b2, y2), 1)): v = ex*(m[i].x+m[j].x)*s+Z*(m[i].y+m[j].y)*s; B.add([p(*c, 0), p(*e, 0), p(*e, .11), p(*c, .11)], [S("arch", *r) for r in ((t, 0), (t+q, 0), (t+q, .3), (t, .3))], v)
            t += q
        for (a, z), (b, y) in bars: d = Vector((b-a, y-z)).normalized()*.035; B.add([p(a+d.y, z-d.x, .05), p(b+d.y, y-d.x, .05), p(b-d.y, y+d.x, .05), p(a-d.y, z+d.x, .05)], [S("iron", q, r) for q, r in ((0, 0), (1, 0), (1, 1), (0, 1))], n)
        if sill: a, z = out[0]; bar(-n, p(-a-.4, z-.13, .08), p(a+.4, z-.13, .08), (.18, .26), strip="trim", up=Z)
        return p(ca, cz, .02), p(ca, cz, -.2)
    w, z0, zs, rise, n = 1.6, 5.98, 6.75, .85, 6; arch = [(w, z0)]+[(w*cos(pi*i/n), zs+rise*sin(pi*i/n)) for i in range(n+1)]+[(-w, z0)]
    top = lambda a: zs+rise*(1-(a/w)**2)**.5-.04; bars = [((a, z0), (a, top(a))) for a in (-1.07, -.53, 0, .53, 1.07)]+[((-w, 6.72), (w, 6.72))]
    link = []                                                           # hidden slivers inside the walls keep all the glass one piece
    for sy in (-1, 1):
        r = [window((x, sy*YO, 0), X*-sy, Y*sy, arch, bars) for x in BAYS]
        for a, b in r: G.wire(a, b)
        G.wire(*[b for a, b in r]); link.append(r[2][1])
    rr, zc, m = .95, 9.75, 10; circ = [(rr*cos(2*pi*i/m), zc+rr*sin(2*pi*i/m)) for i in range(m)]; hb = lambda a: (rr*rr-a*a)**.5-.02
    cross = [((a, zc-hb(a)), (a, zc+hb(a))) for a in (-.32, .32)]+[((-hb(a), zc+a), (hb(a), zc+a)) for a in (-.32, .32)]
    ends = {sx: window((sx*XO, 0, 0), Y*sx, X*sx, circ, cross, sill=False) for sx in (1, -1)}
    c = lambda sx, sy, z: Vector((sx*(XO-.2), sy*(YO-.2), z)); f, k = link
    for sx in (1, -1): G.wire(*ends[sx])
    G.wire(f, c(1, -1, f.z), c(1, -1, 7.6), ends[1][1], c(1, 1, 7.6), c(1, 1, k.z), k); e = Vector((-10.64, -YO+.2, f.z)); G.wire(e, c(-1, -1, f.z), c(-1, -1, 7.6), ends[-1][1])
    # ---- lamps beside the loading doors
    chain = []
    for x in [b+s*3.95 for b in BAYS for s in (-1, 1)]:
        y, z = -YO-.42, 4.25; c = (x, y); B.beam((x, -YO, z+.42), (x, y-.03, z+.42), (.06, .07), strip="iron", caps="1"); B.beam((x, -YO-.03, z+.05), (x, -YO-.03, z+.60), (.16, .06), strip="iron", caps="01");
        L.rev([(.13, z-.42), (.20, z+.06)], 6, c, "white"); B.rev([(.27, z+.04), (.05, z+.40)], 6, c, "iron", cap0=True); B.beam((x, y, z-.46), (x, y, z-.40), (.24, .24), strip="iron"); B.beam((x, y+.19, z-.43), (x, y+.24, z+.06), (.03, .03), strip="iron", caps="")
        a = Vector((x+.20, y, z+.06)); b = Vector((x, y, z+.10)); d = Vector((x, -YO+.2, z+.42)); L.wire(a, b, Vector((x, y, z+.42)), d); chain.append(d)
    L.wire(*chain)
    # ---- rain pipes and gutters
    for sy in (1, -1):
        y = sy*(YO+EAVE+.02); B.beam((-XO-VERGE+.02, y, soffit(YO+EAVE)+.02), (XO+VERGE-.02, y, soffit(YO+EAVE)+.02), (.18, .20), strip="iron", up=Z)
        for x in (XO-.35, 5.32, -5.32, .35-XO) if sy < 0 else (XO-.35, .35-XO):
            y1 = sy*(YF+.13); B.beam((x, y1, .06), (x, y1, 7.75), (.17, .17), strip="iron", caps="0"); B.beam((x, y1, 7.70), (x, y, 8.62), (.17, .17), strip="iron", caps="")
            bx(B, x-.14, x+.14, *sorted((sy*YO, y1+sy*.11)), 4.6, 4.72, "iron", "Y" if sy < 0 else "y")
    # ---- roof: two slopes with a closed edge, a ridge cap
    xe, ye = XO+VERGE, YO+EAVE; ze = soffit(ye); sl = hypot(ye, ZR-ze)
    for sy in (1, -1):
        R.add([(-xe, sy*ye, ze+RT), (xe, sy*ye, ze+RT), (xe, 0, ZR+RT), (-xe, 0, ZR+RT)], [S("roof", a, b) for a, b in ((0, 0), (2*xe, 0), (2*xe, 1), (0, 1))], (0, sy, 1))
        R.add([(-xe, sy*ye, ze), (xe, sy*ye, ze), (xe, 0, ZR), (-xe, 0, ZR)], [S("ceil", a, b) for a, b in ((0, 0), (2*xe, 0), (2*xe, 1), (0, 1))], (0, -sy, -1))
        R.add([(-xe, sy*ye, ze), (xe, sy*ye, ze), (xe, sy*ye, ze+RT), (-xe, sy*ye, ze+RT)], [S("iron", a, b) for a, b in ((0, 0), (2*xe, 0), (2*xe, 1), (0, 1))], (0, sy, 0))
        for sx in (1, -1): R.add([(sx*xe, sy*ye, ze), (sx*xe, 0, ZR), (sx*xe, 0, ZR+RT), (sx*xe, sy*ye, ze+RT)], [S("iron", a, b) for a, b in ((0, 0), (sl, 0), (sl, 1), (0, 1))], (sx, 0, 0))
        R.add([(-xe, sy*.32, ZR+RT-.32*K+.05), (xe, sy*.32, ZR+RT-.32*K+.05), (xe, 0, ZR+RT+.07), (-xe, 0, ZR+RT+.07)], [S("iron", a, b) for a, b in ((0, 0), (2*xe, 0), (2*xe, .8), (0, .8))], (0, sy, 1))
    for sx in (1, -1): R.add([(sx*xe, -.32, ZR+RT-.32*K+.05), (sx*xe, .32, ZR+RT-.32*K+.05), (sx*xe, 0, ZR+RT+.07)], [S("iron", a, b) for a, b in ((0, .2), (.6, .2), (.3, .8))], (sx, 0, 0))
    # ---- inside the drive-through: steel frames under the roof, purlins, lamps along both walls
    if drive:
        yi = YO-T
        for x in (-15.6, -7.8, 0, 7.8, 15.6):
            for sy in (1, -1):
                bar((0, sy, 0), (x, sy*(yi-.09), 1.2), (x, sy*(yi-.09), soffit(yi)), (.24, .18), strip="iron", caps="0"); bar((0, sy*K, 1), (x, sy*yi, soffit(yi)-.16), (x, 0, ZR-.16), (.18, .32), strip="iron", caps="")
                B.beam((x, sy*(yi-.1), 7.7), (x, sy*(yi-1.5), soffit(yi-1.5)-.28), (.12, .16), strip="iron", caps="")
            B.beam((x, -3.2, soffit(3.2)-.3), (x, 3.2, soffit(3.2)-.3), (.12, .16), strip="iron", caps="")
        for y in (2.6, 5.2, 7.8):
            for sy in (1, -1): bar(Z, (-XO+T, sy*y, soffit(y)-.06), (XO-T, sy*y, soffit(y)-.06), (.12, .14), strip="iron", caps="")
        rows = []
        for sy in (1, -1):
            row = []
            for x in (-11.7, -3.9, 3.9, 11.7):
                y, z = sy*(yi-1.35), 6.35; B.beam((x, sy*yi, z+.75), (x, y-sy*.04, z+.75), (.08, .08), strip="iron", caps="1"); B.beam((x, y, z+.25), (x, y, z+.75), (.05, .05), strip="iron", caps="")
                B.rev([(.42, z), (.05, z+.30)], 8, (x, y), "iron"); B.add([(x+.42*cos(2*pi*j/8), y+.42*sin(2*pi*j/8), z) for j in range(8)], [S("white", .1*cos(2*pi*j/8), .5+.3*sin(2*pi*j/8)) for j in range(8)], -Z)
                H.add([(x+.30*cos(2*pi*j/8), y+.30*sin(2*pi*j/8), z-.03) for j in range(8)], [(0, 0)]*8, -Z); a = Vector((x+.30, y, z-.03)); b = Vector((x, y, z+.1)); d = Vector((x, sy*(YO-.2), z+.75)); H.wire(a, b, Vector((x, y, z+.75)), d); row.append(d)
            H.wire(Vector((.2-XO, row[0].y, row[0].z)), *row); rows.append(row)      # as far out at this end as at the other: the real light sits in the middle of the part
        a, b = rows[0][-1], rows[1][-1]; q = XO-.2; H.wire(a, Vector((q, a.y, a.z)), Vector((q, b.y, b.z)), b)
    check(W, B, R, L, H, drive)
    out = [("Walls", W), ("Trim", B), ("Roof", R), ("Windows", G), ("Lights", L)]+([("HallLights", H)] if drive else [])
    for name, F in out:
        o = part(name, [F.obj(name)])
        if F in (G, L, H): bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(o.data); bm.free()
        v = np.array(F.v); print("BUILT", name, sum(len(f)-2 for f in F.f), v.min(0).round(2), v.max(0).round(2))

def check(W, B, R, L, H, drive):
    """the fixed limits of DOCKS_DIMENSIONS.md"""
    v = lambda *F: np.abs(np.vstack([np.array(f.v) for f in F if f.v])); w = v(W); a = v(W, B, R, L, H); e = 1e-6
    assert w[:, 0].max() <= 18.2+e and w[:, 1].max() <= 10.92+e, "walls over 36.40 x 21.84"
    assert a[:, 0].max() <= 18.2+.84+e and a[:, 1].max() <= 10.92+.84+e and a[:, 2].max() <= 16.8, "roof or fittings too far out"
    if drive:                                                          # no face may reach into the lane: |y| < 3.92 below 5.04, over the whole length
        for F in (W, B, R, L, H):
            for f in F.f: p = np.array([F.v[i] for i in f]); assert not (p[:, 1].min() < 3.92 and p[:, 1].max() > -3.92 and p[:, 2].min() < 5.04), ("lane blocked", p)

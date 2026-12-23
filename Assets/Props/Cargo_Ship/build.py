# Cargo_Ship: container ship for the docks, after Maaz's pictures. Bow to -Y, 420 studs long so it lies between two piers (506 studs of water). It floats with the water at z 2.5 m, so a band of red shows.
# Side-view places are pixels of the side picture: PY(px) along the ship, PZ(py) up.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriParking"))
import parking
from parking import *
import bmesh, random
SHEET_C, WM, K = "Cargo_Sheet.png", 24.0, .12124                      # metres across the sheet; metres per picture pixel
PY, PZ = (lambda p: (p-490)*K), (lambda p: (498-p)*K)
ROWS = {"hull": (0, 176), "red": (176, 64), "deck": (240, 128), "white": (368, 112), "yellow": (480, 56), "dark": (536, 32), "navy": (568, 32), "steel": (600, 32), "bridge": (984, 40)}
COL = {"hull": (.50, .63, .67), "red": (.50, .055, .05), "deck": (.40, .41, .39), "white": (.80, .81, .80), "yellow": (.92, .62, .12), "dark": (.07, .075, .085), "navy": (.03, .07, .20), "steel": (.30, .31, .32), "bridge": (.80, .81, .80)}
CONT = [(.55, .07, .06), (.33, .07, .06), (.05, .40, .14), (.42, .54, .51), (.05, .14, .46), (.66, .68, .67), (.14, .20, .22), (.10, .29, .17)]      # container colours
def S(s, a, b): y, h = ROWS[s]; return (a/WM, (y+2+min(max(b, 0), 1)*(h-4))/1024)
def cont(k, face, a, b): x = (k % 2)*512+{"side": 0, "end": 206, "top": 296}[face]; w = 84 if face == "end" else 200; return ((x+2+a*(w-4))/1024, (632+(k//2)*88+2+b*80)/1024)
kit.S = parking.S = S

def sheet_c():
    n = 1024; col, hgt, rgh = np.ones((n, n, 4)), np.full((n, n), .5), np.full((n, n), .55); g = np.random.RandomState(4); X_ = (np.arange(n)+.5)[None]
    for s, (y, h) in ROWS.items():
        q = slice(y, y+h); v = ((np.arange(h)+.5)/h)[:, None]; c = np.array(COL[s])*(1+.05*(g.rand(h, n)-.5))[..., None]; line = np.zeros((h, n))
        if s in ("hull", "red", "deck", "white"):                       # welded plates
            px, py = {"hull": (128, 44), "red": (128, 32), "deck": (128, 32), "white": (64, 28)}[s]; line = np.maximum(X_ % px < 1.2, (np.arange(h)[:, None] % py) < 1.2)*1.0; c *= (1-.13*line)[..., None]
            c *= (1+.05*(g.rand(h//py+1, n//px)[np.arange(h)//py][:, np.arange(n)//px]-.5))[..., None]
        elif s != "bridge": e = np.clip(1-np.minimum(v, 1-v)*h/3, 0, 1); c = c*(1+.25*e)[..., None]
        if s == "hull": c = c*(.86+.14*np.clip(v*5, 0, 1))[..., None]; w = (v > .93)*1.0; c = c*(1-w[..., None])+np.array((.75, .77, .76))*w[..., None]
        if s == "bridge": w = ((v > .22) & (v < .82) & (X_ % 64 > 5))*1.0; c = c*(1-w[..., None])+np.array((.035, .06, .085))*w[..., None]; line = w
        col[q][..., :3] = c; hgt[q] = .5-.25*line; rgh[q] = {"deck": .8, "bridge": .3, "hull": .5}.get(s, .5)
    for k, base in enumerate(CONT):
        for face, w, x0 in (("side", 200, 0), ("end", 84, 206), ("top", 200, 296)):
            x, y = (k % 2)*512+x0, 632+(k//2)*88; u, v = np.meshgrid(np.arange(w)+.5, np.arange(84)+.5); e = np.minimum(np.minimum(u, w-u), np.minimum(v, 84-v)); rib = .5+.5*np.sin(2*pi*u/(8 if face != "top" else 10))
            sh, hh = .82+.22*rib, .3+.4*rib
            if face == "end": sh, hh = np.where(np.abs(u-42) < 1.2, .55, .98), np.full_like(u, .5); bar = np.minimum(np.abs(np.abs(u-42)-13), np.abs(np.abs(u-42)-28)) < 1.6; sh = np.where(bar, 1.3, sh); hh = np.where(bar, .8, hh)
            sh = np.where(e < 5, .68, sh); hh = np.where(e < 5, .7, hh); sh = np.where(e < 1.6, .38, sh); c = np.array(base)*sh[..., None]
            if face == "side" and k in (0, 2, 4): m = (np.abs(v-46) < 11) & (np.abs(u-w/2) < 62); c = np.where(m[..., None], np.array((.72, .73, .71))*sh[..., None], c)      # a plain light band, no names
            q = (slice(y, y+84), slice(x, x+w)); col[q][..., :3] = c; hgt[q] = hh; rgh[q] = .55
    maps(SHEET_C, np.clip(col, 0, 1), hgt, {"normal": .5}, rough=rgh)

def tube(F, pts, r, strip, n=6, caps=""):
    """round bar through the points; r: one radius or one per point"""
    pts = [Vector(p) for p in pts]; r = r if isinstance(r, (list, tuple)) else [r]*len(pts); D = [(b-a).normalized() for a, b in zip(pts, pts[1:])]; D = [D[0]]+[(a+b).normalized() for a, b in zip(D, D[1:])]+[D[-1]]; R = []; L = 0
    for p, d, q in zip(pts, D, r): w = d.cross(Y if abs(d.y) < .9 else X).normalized(); h = d.cross(w); R.append([p+(w*cos(2*pi*j/n)+h*sin(2*pi*j/n))*q for j in range(n)])
    for i, (A, B) in enumerate(zip(R, R[1:])):
        d = (pts[i+1]-pts[i]).length
        for j in range(n): m = (j+1) % n; F.add([A[j], A[m], B[m], B[j]], [S(strip, L+a*d, .1+.8*(j+b)/n) for a, b in ((0, 0), (0, 1), (1, 1), (1, 0))], (A[j]+A[m]+B[j]+B[m])/4-(pts[i]+pts[i+1])/2)
        L += d
    for e, ring, nn in (("0", R[0], -D[0]), ("1", R[-1], D[-1])):
        if e in caps: F.add(ring, [S(strip, .3*cos(2*pi*j/n), .5+.3*sin(2*pi*j/n)) for j in range(n)], nn)

# hull sections, bow to stern; at each: (pixel, half width) for the edge, half way, the waterline, the low side and the bottom, then heights of the edge, low side and bottom
FD, AD, WL = 11.9, 10.9, 3.4                                           # fore deck, aft deck, waterline
SEC = [((5, 0), (30, 0), (58, 0), (62, 0), (75, 0), 14.3, 1.2, 0), ((28, 4.2), (47, 2.2), (72, .9), (74, .8), (85, .5), 13.9, 1.2, 0), ((58, 7.3), (74, 4.9), (95, 2.6), (97, 2.2), (105, 1.4), 13.5, 1.2, 0), ((100, 9.7), (110, 7.7), (130, 5.2), (132, 4.6), (140, 3.2), 13.15, 1.2, 0),
       ((150, 11.4), (160, 10.3), (180, 8.4), (182, 7.6), (190, 6.0), 13.0, 1.2, 0), ((150, 11.4), (160, 10.3), (180, 8.4), (182, 7.6), (190, 6.0), 13.0, 1.2, 0), ((215, 11.95), (222, 11.7), (235, 11.0), (236, 10.4), (244, 8.9), FD, 1.2, 0), ((300, 12),)*5+(FD, 1.2, 0), ((568, 12),)*5+(FD, 1.2, 0),
       ((574, 12),)*5+(AD, 1.2, 0), ((800, 12),)*5+(AD, 1.2, 0), ((900, 12), (900, 12), (900, 11.6), (900, 10.7), (900, 8.4), AD, 2.0, 1.0), ((950, 11.7), (950, 11.4), (947, 10.6), (944, 9.2), (940, 6.8), AD, 2.7, 1.9), ((975, 10.7), (973, 10.2), (966, 8.8), (962, 7.6), (958, 5.6), AD, 3.0, 2.4)]
def ring(s): zs = (s[5], (s[5]+WL)/2, WL, s[6], s[7]); w = [s[i][1]-(1.4 if i == 4 and s[0][0] in (300, 568, 574, 800) else .3 if i == 3 and s[0][0] in (300, 568, 574, 800) else 0) for i in range(5)]; return [Vector((w[i], PY(s[i][0]), zs[i])) for i in range(5)]
mir = lambda p: Vector((-p.x, p.y, p.z))
def huv(p, k): return S("hull", p.y, (p.z-WL)/11) if k < 2 else S("red", p.y, .1+.8*p.z/WL)

if __name__ == "__main__":
    sheet_c(); random.seed(11); B, C, G = Faces(), Faces(), Faces(); R = [ring(s) for s in SEC]; R[5][0] = R[4][0]+(R[4][1]-R[4][0])*((13.0-FD)/(R[4][0].z-R[4][1].z))      # section 5 is section 4 cut off at the deck, where the bulwark ends
    for A, D in list(zip(R, R[1:]))[:4]+list(zip(R, R[1:]))[5:]:
        for k in range(4):
            for f in ((lambda p: p), mir):
                q = [f(A[k]), f(D[k]), f(D[k+1]), f(A[k+1])]; q = [p for i, p in enumerate(q) if (p-q[i-1]).length > 1e-4]; m = sum(q, Vector())/len(q); B.add(q, [huv(p, k) for p in q], (m.x*4, -14 if m.y < PY(150) else 6 if m.y > PY(900) else 0, -4 if k == 3 else 0))
        q = [A[4], D[4], mir(D[4]), mir(A[4])]; q = q[:3] if A[4].x == 0 else q; B.add(q, [S("red", p.y, .5+p.x/26) for p in q], -Z)
    T = R[-1]
    for k in range(4): q = [T[k], mir(T[k]), mir(T[k+1]), T[k+1]]; B.add(q, [S("hull", p.x, (p.z-WL)/11) if k < 2 else S("red", p.x, .1+.8*p.z/WL) for p in q], Y)
    # decks: the fore deck lies inside a bulwark at the bow
    duv = lambda p: S("deck", p.y, .5+p.x/25)
    fl = [a+(b-a)*((a.z-FD)/(a.z-b.z)) for a, b in [(r[0], r[1]) for r in R[:6]]]; inn = [Vector((max(p.x-.12, 0), p.y+(.25 if i == 0 else 0), FD)) for i, p in enumerate(fl)]; top = [Vector((max(r[0].x-.12, 0), r[0].y+(.25 if i == 0 else 0), r[0].z)) for i, r in enumerate(R[:5])]
    for i in range(4):
        for f in ((lambda p: p), mir):
            q = [f(inn[i]), f(inn[i+1]), f(top[i+1]), f(top[i])]; B.add(q, [S("steel", p.y, (p.z-FD)/2.4) for p in q], (-f(X).x*2, 1, 0)); q = [f(top[i]), f(top[i+1]), f(R[i+1][0]), f(R[i][0])]; B.add(q, [S("white", p.y, .5) for p in q], Z)
    for sg in (1, -1): f = (lambda p: p) if sg > 0 else mir; q = [f(R[4][0]), f(top[4]), f(inn[4]), f(fl[4])]; B.add(q, [S("steel", p.x, (p.z-FD)/2.4) for p in q], Y)
    line = inn[:5]+[r[0] for r in R[5:9]]
    for A, D in zip(line, line[1:]): q = [A, D, mir(D), mir(A)]; q = q[:3] if A.x == 0 else q; B.add(q, [duv(p) for p in q], Z)
    A, D = R[8][0], R[9][0]; y = D.y; B.add([(12, y, AD), (-12, y, AD), (-12, A.y, FD), (12, A.y, FD)], [S("steel", a*24, b) for a, b in Q4], (0, 1, .2))
    for A, D in zip(R[9:], R[10:]): q = [A[0], D[0], mir(D[0]), mir(A[0])]; B.add(q, [duv(p) for p in q], Z)
    bulb = [(26, .05, 1.75), (30, .8, 1.7), (40, 1.25, 1.6), (62, 1.35, 1.5), (110, 1.0, 1.4)]; O = [[Vector((r*.8*cos(2*pi*j/8), PY(p), z+r*sin(2*pi*j/8))) for j in range(8)] for p, r, z in bulb]
    for a, b, P0, P1 in zip(O, O[1:], bulb, bulb[1:]):
        for j in range(8): m = (j+1) % 8; q = [a[j], a[m], b[m], b[j]]; c = sum(q, Vector())/4; B.add(q, [S("red", p.y, p.z/WL) for p in q], (c.x, -.3, c.z-1.6))
    for sg in (1, -1):                                                  # anchors
        a, b, c, d = R[1][1], R[2][1], R[2][2], R[1][2]; m = (a+b)*.3+(c+d)*.2; n = (b-a).cross(d-a).normalized(); n = n if n.x > 0 else -n; t = (b-a).normalized(); u = n.cross(t); u = u if u.z > 0 else -u; f = (lambda p: p) if sg > 0 else mir
        B.add([f(m+n*.10+(t*cos(2*pi*j/10)+u*sin(2*pi*j/10))*1.15) for j in range(10)], [S("dark", cos(j), .5) for j in range(10)], f(n)); B.beam(f(m+u*.6), f(m+n*.35-u*1.0), (.3, .3), strip="steel", caps="1"); B.beam(f(m+n*.25-u*.95-t*.9), f(m+n*.25-u*.95+t*.9), (.35, .45), strip="steel")
    # railings
    rail = [r[0]-X*.12 for r in R[5:9]], [r[0]-X*.12 for r in R[9:]]
    for ln in rail:
        for f in ((lambda p: p), mir):
            for a, b in zip(ln, ln[1:]):
                a, b = f(a), f(b); k = max(1, round((b-a).length/3))
                for h in (.6, 1.15): B.beam(a+Z*h, b+Z*h, (.07, .07), strip="white", caps="")
                for i in range(k): p = a+(b-a)*(i/k); B.beam(p-Z*.03, p+Z*1.15, (.08, .08), strip="white", caps="")
    e = rail[1][-1]-Y*.15; [B.beam(e+Z*h, mir(e)+Z*h, (.07, .07), strip="white", caps="") for h in (.6, 1.15)]; [B.beam((x, e.y, AD-.03), (x, e.y, AD+1.15), (.08, .08), strip="white", caps="") for x in np.linspace(-e.x, e.x, 8)]
    # foremast, winches, bollards
    y = PY(110); B.rev([(.75, FD-.05), (.6, FD+1.2), (.42, FD+1.3), (.32, PZ(240))], 8, c=(0, y), strip="white", cap1=True); B.rev([(.35, PZ(296)), (1.2, PZ(293)), (1.2, PZ(289)), (.3, PZ(289))], 8, c=(0, y), strip="white"); box(B, (0, y, PZ(236)), (1.8, .18, .18), "white"); B.rev([(.09, PZ(243)), (.05, PZ(228))], 5, c=(0, y), strip="white", cap1=True)
    for sg in (1, -1):
        box(B, (sg*2.3, y-1, FD+.45), (2.0, 2.6, .95), "steel"); tube(B, [(sg*1.2, y-3.0, FD+.75), (sg*3.4, y-3.0, FD+.75)], .7, "white", 8, "01"); box(B, (sg*2.3, y-3, FD+.3), (.5, 1.3, .7), "steel"); tube(B, [(sg*2.3, y-3.4, FD+.8), (sg*2.0, PY(50), FD+.15)], .12, "dark", 4)
        for p in (60, 88, 960): w = 5.0 if p == 60 else 7.2 if p == 88 else 9.4; z = AD if p > 500 else FD; [B.rev([(.22, z-.02), (.22, z+.75)], 6, c=(sg*w, PY(p)+d), strip="dark", cap1=True) for d in (-.45, .45)]
    # deckhouse and bridge
    y0, y1, zt = PY(745), PY(822), PZ(283); ym, dy = (y0+y1)/2, y1-y0; box(B, (0, ym, (AD+zt)/2-.02), (17.2, dy, zt-AD+.04), "white", skip="b")
    zb, zh = PZ(309), PZ(288); w = 11.75; yb0, yb1 = y0-.6, y0+5.6
    for sg in (1, -1):                                                  # bridge wings with their slanted underside
        P_ = [(8.6, zb-2.2), (w, zb+.2), (w, zh+.35), (8.6, zh+.35)]; q = [(sg*x, z) for x, z in P_]
        for yy, n in ((yb0, -Y), (yb1, Y)): B.add([(x, yy, z) for x, z in q], [S("white", x, (z-AD)/18) for x, z in q], n)
        for a, b, n in ((0, 1, (sg*.6, 0, -1)), (1, 2, (sg, 0, 0)), (2, 3, Z)): B.add([(q[a][0], yb0, q[a][1]), (q[a][0], yb1, q[a][1]), (q[b][0], yb1, q[b][1]), (q[b][0], yb0, q[b][1])], [S("white", yb0, a*.3), S("white", yb1, a*.3), S("white", yb1, a*.3+.3), S("white", yb0, a*.3+.3)], n)
        B.beam((sg*w, yb0, zh+1.4), (sg*w, yb1, zh+1.4), (.08, .08), strip="white", caps=""); [B.beam((sg*w, yy, zh+.3), (sg*w, yy, zh+1.4), (.08, .08), strip="white", caps="") for yy in (yb0+.05, yb0+3, yb1-.05)]
    box(B, (0, (yb0+y0)/2, (zb-1+zh+.35)/2), (17.2, .6, zh+.35-zb+1), "white", skip="n")      # front bulge
    hw, hy0, hy1, hz0, hz1 = 9.4, yb0+.35, yb0+5.4, zh+.35, zh+2.9; box(B, (0, (hy0+hy1)/2, (hz0+hz1)/2), (2*hw, hy1-hy0, hz1-hz0), "bridge", skip="b", start=0); box(B, (0, (hy0+hy1)/2, hz1+.1), (2*hw+.7, hy1-hy0+.7, .3), "white")
    for i in range(5): x = -4+i*2; box(B, (x, y1+.06, (AD+zt)/2), (.35, .24, zt-AD-2.5), "steel", skip="b")
    yf = PY(797); fz = lambda a: PZ(283)+a; B.rev([(1.75, fz(-.05)), (1.65, fz(2.9))], 10, c=(0, yf), strip="white"); B.rev([(1.65, fz(2.9)), (1.62, fz(3.7))], 10, c=(0, yf), strip="navy"); B.rev([(1.62, fz(3.7)), (1.6, fz(4.3))], 10, c=(0, yf), strip="white"); B.rev([(1.6, fz(4.3)), (1.6, fz(5.9)), (1.25, fz(5.9)), (1.25, fz(5.2))], 10, c=(0, yf), strip="navy", cap1=True)
    yr = (hy0+hy1)/2; B.rev([(.4, hz1+.1), (.18, PZ(207))], 6, c=(0, yr), strip="white", cap1=True); box(B, (0, yr, PZ(222)), (3.4, .22, .22), "white"); box(B, (0, yr-.12, PZ(214)), (2.2, .4, .35), "white")      # radar mast
    for x in (-6.5, 6.5): B.rev([(.35, hz1+.2), (.35, hz1+.9), (.8, hz1+1.2), (.8, hz1+1.8), (.3, hz1+2.3)], 8, c=(x, yr), strip="white", cap1=True)
    for sg in (1, -1):                                                  # lifeboats
        yy = ym+1.6; zz = AD+5.4; pts = [(sg*9.9, yy+d, zz+(.25 if abs(d) > 2 else 0)) for d in (-2.9, -2.0, 2.0, 2.9)]; tube(B, pts, [.35, 1.05, 1.05, .35], "yellow", 8, "01"); [B.beam((sg*8.55, yy+d, zz+1.6), (sg*10.0, yy+d, zz+1.5), (.18, .25), strip="white") for d in (-1.6, 1.6)]; [B.beam((sg*9.9, yy+d, zz+.8), (sg*9.9, yy+d, zz+1.6), (.12, .12), strip="steel", caps="") for d in (-1.6, 1.6)]
    # crane: post, two bent legs, platform, two jibs spread over the bow, mast and stays
    yc = PY(351); zp = PZ(196); B.rev([(1.7, FD-.05), (1.7, FD+1.5), (1.05, FD+1.9), (.95, zp)], 10, c=(0, yc), strip="yellow"); box(B, (0, yc, zp+.9), (4.6, 4.6, 2.2), "yellow"); box(B, (0, yc+1.6, zp+.7), (12.6, 1.8, 1.5), "yellow"); [box(B, (sg*5.9, yc+1.8, zp+1.0), (2.2, 3.4, 2.4), "yellow") for sg in (1, -1)]
    AP = Vector((0, yc-1.0, PZ(92))); tube(B, [(0, yc-1.8, zp+1.8), AP], [.55, .38], "yellow", 6); box(B, AP, (2.0, 1.5, .8), "yellow"); tube(B, [AP, AP+Z*2.2], .07, "yellow", 4, "1")
    for sg in (1, -1):
        tube(B, [(sg*10.3, yc, FD-.05), (sg*10.2, yc, FD+7), (sg*9.0, yc+.6, FD+14.5), (sg*6.0, yc+1.6, zp+.2)], [.62, .55, .55, .6], "yellow", 8); box(B, (sg*10.3, yc, FD+.35), (1.9, 1.9, .75), "yellow"); tube(B, [(sg*6.0, yc+2.2, zp+1.8), AP], .22, "yellow", 5); tube(B, [(sg*.8, yc, FD+12), (sg*5.0, yc+1.4, zp)], .22, "yellow", 5)
        a, b = Vector((sg*1.4, yc-1.4, zp+.9)), Vector((sg*13.2, PY(92), PZ(166))); d = (b-a).normalized(); B.beam(a, b, (1.9, 2.7), (1.5, 2.0), strip="yellow", caps=""); e = b+d*1.0; B.beam(b-d*1.6, e+d*1.0, (2.7, 2.8), strip="yellow")
        for t in (.45, .72, .96): p = a+(b-a)*t; tube(B, [AP, p+Z*(1.25-.3*t)], .07, "dark", 4)
        h = b-d*.4; tube(B, [h, h-Z*8], .06, "dark", 4); box(B, h-Z*8.6, (.9, .9, 1.4), "yellow"); box(B, h-Z*9.8, (.35, .35, 1.1), "steel")
    box(B, (0, yc-3.1, FD+1.1), (6.5, 1.5, 2.3), "yellow"); box(B, (0, yc+3.1, FD+1.1), (6.5, 1.5, 2.3), "yellow")      # winch houses
    # containers: real 20-foot boxes, eight across; bays with the first pixel, deck height and rows up
    CL, CW, CH = 6.06, 2.46, 2.6; bays = [(155+i*56.1, FD, 2) for i in range(3)]+[(380+i*56.1, FD, 2) for i in range(3)]+[(578+i*56.1, AD, 2) for i in range(3)]+[(829+i*56.1, AD, 2) for i in range(2)]
    box(C, (0, (PY(156)+PY(548))/2, FD+.2), (5, PY(548)-PY(156), .5), "steel", skip="b"); box(C, (0, (PY(530)+PY(936))/2, AD+.2), (5, PY(936)-PY(530), .5), "steel", skip="b"); box(C, (0, PY(548)-.5, (FD+AD)/2), (2, 1, 1.4), "steel", skip="b")
    for bi, (p, dz, up) in enumerate(bays):
        y = PY(p)+.15; n = 6 if bi == 0 else 8; box(C, (0, y+CL/2, dz+.22), (n*CW+.3, CL+.2, .54), "steel", skip="b"); z0 = dz+.49; col = [[random.randrange(8) for _ in range(up)] for _ in range(n)]; hgt = [up if random.random() > .14 else 1 for _ in range(n)]
        for i in range(n):
            x0 = (i-n/2)*CW; x1 = x0+CW
            for t in range(hgt[i]):
                c = col[i][t]; a, b = z0+t*CH, z0+(t+1)*CH
                for yy, s in ((y, -1), (y+CL, 1)): C.add([(x0, yy, a), (x1, yy, a), (x1, yy, b), (x0, yy, b)], [cont(c, "end", u, v) for u, v in Q4], (0, s, 0))
                for xx, s, j in ((x0, -1, i-1), (x1, 1, i+1)):
                    if not 0 <= j < n or hgt[j] <= t: C.add([(xx, y, a), (xx, y+CL, a), (xx, y+CL, b), (xx, y, b)], [cont(c, "side", u, v) for u, v in Q4], (s, 0, 0))
                if t == hgt[i]-1: C.add([(x0, y, b), (x0, y+CL, b), (x1, y+CL, b), (x1, y, b)], [cont(c, "top", u, v) for u, v in Q4], Z)
    # lights: cabin windows, floodlights, mast and crane lamps; all joined by slivers hidden inside the house, the deck and the bars
    core = Vector((0, ym, 14))
    def lamp(c, r, up, w, h, *via):
        c, r, up = Vector(c), Vector(r), Vector(up); n = r.cross(up); q = [c-r*w/2-up*h/2, c+r*w/2-up*h/2, c+r*w/2+up*h/2, c-r*w/2+up*h/2]; G.add(q, [(0, 0)]*4, n); G.wire(q[0], q[0]-n*.35, *[Vector(v) for v in via], core)
    def bulb(F, c, s, *via):
        """small glowing box, joined to the rest through `via`"""
        c = Vector(c); v = [c+Vector((i, j, k))*s/2 for k in (-1, 1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for q in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (0, 3, 2, 1)): F.add([v[i] for i in q], [(0, 0)]*4, sum((v[i] for i in q), Vector())/4-c)
        F.wire(v[0], c, *[Vector(p) for p in via], core)
    def flood(c, n, *via):
        """floodlight: dark housing and a bright face looking along n (+y or -y)"""
        c = Vector(c); box(B, c, (1.7, .6, 1.0), "dark"); lamp(c+Vector((0, n*.33, 0)), X*-n, Z, 1.45, .75, c, *via)
    for k in range(4):                                                  # cabin windows
        for i in range(6 if k < 3 else 0): lamp((-7+i*2.8, y0-.03, AD+6.6+k*1.8), X, Z, 1.0, .9)
        for x in (-7.2, -5.6, 5.6, 7.2): lamp((x, y1+.03, AD+6.6+k*2.0), -X, Z, .9, .9)
        for sg in (1, -1):
            for i in range(3): lamp((sg*8.63, y0+1.6+i*3, AD+7.9+(k-1)*2.0) if k else (sg*8.63, y0+1.6+i*3, AD+2.2), (0, sg, 0), Z, .9, .9)
    zw = hz0+.52*(hz1-hz0); inside = (0, yr, zw)                        # lit bridge windows, on the painted panes
    pane = lambda i: (i+.54)*1.5
    for i in range(12): lamp((-hw+pane(i), hy0-.03, zw), X, Z, 1.3, 1.45, inside)
    lamp((hw-.42, hy0-.03, zw), X, Z, .55, 1.45, inside)
    for i in range(3):
        for sg in (1, -1): lamp((sg*(hw+.03), (hy0 if sg > 0 else hy1)+sg*pane(i), zw), (0, sg, 0), Z, 1.3, 1.45, inside)
    for x in (-7.5, 7.5): lamp((x, hy0-.4, hz1+.1), X, Z, 1.5, .22, (x, hy0+1, hz1-.2), inside)
    for sg in (1, -1):                                                  # floodlights: crane legs, foremast, front and back of the house
        for n in (1, -1): flood((sg*10.2, yc+n*.75, FD+6.6), n, (sg*10.2, yc, FD+6.6), (sg*10.3, yc, 8))
        flood((sg*5.6, y0-.25, AD+10.1), -1); flood((sg*4.9, y1+.2, AD+8.6), 1)
    ym1 = PY(110)
    for n in (1, -1): flood((0, ym1+n*.6, FD+7.5), n, (0, ym1, FD+7.5), (0, ym1, 8))
    for sg in (1, -1):                                                  # lamps on the railing posts
        for ln, dz in ((rail[0], FD), (rail[1], AD)):
            for a, b in zip(ln, ln[1:]):
                k = max(1, round((b-a).length/3))
                for i in range(0, k, 3): p = a+(b-a)*(i/k); bulb(G, (sg*p.x, p.y, dz+1.3), .42, (sg*p.x, p.y, dz+.3), (sg*(p.x-.6), p.y, dz-1), (0, p.y, 8))
    hub = (0, yc, zp), (0, yc, 8); H = Faces()
    for sg in (1, -1):                                                  # crane: lamps under the jibs, bulbs on the stays
        a, b = Vector((sg*1.4, yc-1.4, zp+.9)), Vector((sg*13.2, PY(92), PZ(166))); d = (b-a).normalized(); s_ = d.cross(Z).normalized(); u = s_.cross(d)
        for t in (.2, .4, .6, .8): p = a+(b-a)*t; lamp(p-u*(1.38-.35*t), d, s_*-1 if d.cross(s_*-1).z < 0 else s_, 1.6, .5, p, a, *hub)
        for t in (.45, .72, .96): e = a+(b-a)*t+Z*(1.25-.3*t); n = int((e-AP).length//3.2); [bulb(G, AP+(e-AP)*(i/n), .34, AP, (0, yc-1.8, zp+1.8), *hub) for i in range(1, n)]
        bulb(H, b+d*2.0+Z*1.55, .6, b+d*1.6, a, *hub)
        lamp((sg*1.2, yc-2.33, zp+.3), X, Z, .9, .5, *hub)
    bulb(H, AP+Z*2.2, .6, AP, (0, yc-1.8, zp+1.8), *hub); bulb(H, (0, ym1, PZ(228)), .5, (0, ym1, 8)); bulb(H, (0, yr, PZ(206)), .5, (0, yr, 14))      # red warning lights
    def weld(o): bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(o.data); bm.free(); return o
    for n, F in (("Body", B), ("Containers", C), ("Lights", G), ("Beacons", H)): part(n, [weld(F.obj(n))])
    v = np.array([p for F in (B, C, G, H) for p in F.v]); print("BUILT", v.min(0).round(2), v.max(0).round(2), {n: sum(len(f)-2 for f in F.f) for n, F in (("B", B), ("C", C), ("G", G), ("H", H))})

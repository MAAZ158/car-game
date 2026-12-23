# Tractor: small red Japanese farm tractor, after Maaz's tractor picture. Nose to -Y. Side-view shapes are given in the pixels of that picture's enlarged left view: P2(px, pz).
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriParking"))
import parking
from parking import *
import bmesh
SHEET_T, WM = "Tractor_Sheet.png", 2.0                                 # metres across the sheet
ROWS = ["red", "dark", "steel", "rubber", "cream", "pipe", "seat", "amber", "tail"]; RH = 48
COL = {"red": (.70, .10, .09), "dark": (.115, .12, .13), "steel": (.20, .205, .215), "rubber": (.075, .074, .072), "cream": (.80, .71, .53), "pipe": (.24, .20, .175), "seat": (.06, .062, .068), "amber": (.95, .45, .06), "tail": (.62, .05, .04)}
RGH = {"red": .32, "dark": .6, "steel": .55, "rubber": .9, "cream": .45, "pipe": .6, "seat": .65, "amber": .3, "tail": .3}
PICS = {"rear": (0, 704, 320, 320), "front": (324, 704, 320, 320), "grille": (648, 704, 372, 320), "engine": (0, 440, 560, 260), "floor": (564, 440, 200, 260)}      # x, y from the bottom, width, height
def S(s, a, b): y = ROWS.index(s)*RH; return (a/WM, (y+2+min(max(b, 0), 1)*(RH-4))/1024)
def pic(n, a, b): x, y, w, h = PICS[n]; return ((x+2+a*(w-4))/1024, (y+2+b*(h-4))/1024)
kit.S = parking.S = S; parking.pic = pic

def sheet_t():
    n = 1024; col, hgt, rgh = np.ones((n, n, 4)), np.full((n, n), .5), np.full((n, n), .6); g = np.random.RandomState(2)
    for i, s in enumerate(ROWS):
        q = slice(i*RH, (i+1)*RH); y = ((np.arange(RH)+.5)/RH)[:, None]; e = np.clip(1-np.minimum(y, 1-y)*RH/3, 0, 1); col[q][..., :3] = np.array(COL[s])*(1+.05*(g.rand(RH, n)-.5)+.25*e*(s not in ("rubber", "seat")))[..., None]; rgh[q] = RGH[s]      # a light edge on every bar
    def view(p):
        x, y, w, h = PICS[p]; q = (slice(y, y+h), slice(x, x+w)); u, v = np.meshgrid((np.arange(w)+.5)/w, (np.arange(h)+.5)/h); return col[q][..., :3], hgt[q], rgh[q], u, v, w, h
    def paint(V, m, c, h=None, r=None):
        C, H, R = V[:3]; m = np.clip(m, 0, 1); C[:] = C*(1-m[..., None])+np.array(c)*m[..., None]
        if h is not None: H[:] = H*(1-m)+h*m
        if r is not None: R[:] = R*(1-m)+r*m
    box_ = lambda V, x0, y0, x1, y1: .5+np.minimum(np.minimum(V[3]-x0, x1-V[3])*V[5], np.minimum(V[4]-y0, y1-V[4])*V[6])
    disc = lambda V, x, y, r: .5+(r-np.hypot(V[3]-x, V[4]-y))*V[5]
    cream = np.array(COL["cream"])
    for name, nb in (("rear", 8), ("front", 6)):                       # wheel discs: 0.5 = the inside of the rim
        V = view(name); r, t = np.hypot(V[3]-.5, V[4]-.5), np.arctan2(V[4]-.5, V[3]-.5); V[0][:] = cream*(.78+.22*np.clip((.5-r)*6, 0, 1))[..., None]; V[2][:] = .45
        if name == "rear": hole = .5+np.minimum(.47-r, r-(.42+.05*np.cos(6*(t-pi/2))))*320; paint(V, hole, (.05, .045, .04), .1, .9); ring = .27
        else: paint(V, .5+(.014-np.abs(r-.42))*320, cream*.6, .3); ring = .3
        paint(V, .5+(.012-np.abs(r-ring))*320, cream*.72, .4); paint(V, disc(V, .5, .5, ring-.012), np.minimum(1, cream*1.06), .65)
        for k in range(nb): a = 2*pi*k/nb+.2; x, y = .5+.165*cos(a), .5+.165*sin(a); paint(V, disc(V, x, y, .03), cream*.5, .4); paint(V, disc(V, x, y, .02), (.42, .38, .32), .9)
        if name == "rear":
            for k in range(6): a = 2*pi*k/6+pi/2; paint(V, disc(V, .5+.235*cos(a), .5+.235*sin(a), .009), (.1, .09, .08), .2)
        paint(V, disc(V, .5, .5, .105), (.10, .10, .11), .5); paint(V, disc(V, .5, .5, .085), (.24, .245, .26), .9)
    V = view("grille"); V[0][:] = COL["dark"]; V[2][:] = .5            # nose: black panel for the lamps, slats below
    paint(V, box_(V, .05, .06, .95, .60), (.03, .03, .032), .1, .8)
    for i in range(5): paint(V, box_(V, .035, .10+i*.105, .965, .155+i*.105), (.17, .175, .185), .9)
    paint(V, box_(V, .05, .66, .95, .95), (.075, .078, .085), .45); paint(V, box_(V, .42, .72, .58, .88), (.12, .125, .135), .6)
    V = view("engine"); V[0][:] = (.055, .056, .06); V[2][:] = .6      # engine side: big plain shapes
    for x0, y0, x1, y1, c in ((.02, .05, .98, .30, .13), (.05, .34, .46, .62, .12), (.50, .34, .72, .80, .16), (.76, .30, .97, .92, .11), (.06, .68, .46, .92, .15)): paint(V, box_(V, x0, y0, x1, y1), (c*.6,)*3, .3); paint(V, box_(V, x0+.01, y0+.02, x1-.01, y1-.02), (c, c*1.01, c*1.06), .75)
    for i in range(7): paint(V, box_(V, .08+i*.053, .38, .10+i*.053, .58), (.045,)*3, .2)
    for i in range(4): paint(V, box_(V, .08, .72+i*.045, .44, .735+i*.045), (.05,)*3, .3)
    for x, y, r in ((.61, .57, .06), (.865, .62, .075), (.865, .42, .04)): paint(V, disc(V, x, y*1, r), (.06,)*3, .3); paint(V, disc(V, x, y*1, r*.72), (.21, .215, .225), .9)
    V = view("floor"); V[0][:] = COL["steel"]; V[2][:] = .7
    for i in range(6):
        for j in range(8): paint(V, box_(V, .07+i*.15, .05+j*.118, .15+i*.15, .10+j*.118), (.29, .295, .30), .9)
    maps(SHEET_T, np.clip(col, 0, 1), hgt, {"normal": .5}, rough=np.clip(rgh, 0, 1))

s_ = .001811; YP, ZP = (lambda p: (p-845)*s_), (lambda p: (1092-p)*s_); P2 = lambda *q: [(YP(a), ZP(b)) for a, b in q]
def prism(F, pts, x0, x1, strip, side=None, ends="lr", skip=()):
    """a side-view outline pulled out between x0 and x1; side: a picture for its two faces; skip: numbers of the edges left open"""
    A = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(pts, pts[1:]+pts[:1])); pts = pts if A > 0 else pts[::-1]; F.n += 1; o = F.n*.37 % 1.5; ys, zs = [p[0] for p in pts], [p[1] for p in pts]; W, H = max(ys)-min(ys), max(zs)-min(zs)
    uv = lambda p: pic(side, (p[0]-min(ys))/W, (p[1]-min(zs))/H) if side else S(strip, o+p[0], .12+.76*(p[1]-min(zs))/H)
    for i, (a, b) in enumerate(zip(pts, pts[1:]+pts[:1])):
        if i in skip: continue
        n = Vector((0, b[1]-a[1], a[0]-b[0])); L = abs(x1-x0); e = Vector(b)-Vector(a)
        q = [(x0, *a), (x1, *a), (x1, *b), (x0, *b)]; F.add(q, [S(strip, o+u*L, v) for u, v in Q4] if L >= e.length else [S(strip, o+v*e.length, u) for u, v in Q4], n)
    for k, x, n in (("l", min(x0, x1), -X), ("r", max(x0, x1), X)):
        if k in ends: F.add([(x, *p) for p in pts], [uv(p) for p in pts], n)
def tube(F, pts, r, strip, n=6, cap=True):
    """round bar through the points"""
    o = tube_along(pts, r, n); v = [x.co.copy() for x in o.data.vertices]; c = [sum((v[i*n+j] for j in range(n)), Vector())/n for i in range(len(pts))]; L = 0
    for i in range(len(pts)-1):
        d = (c[i+1]-c[i]).length
        for j in range(n): m = (j+1) % n; q = [v[i*n+j], v[i*n+m], v[i*n+n+m], v[i*n+n+j]]; F.add(q, [S(strip, L+a*d, .1+.8*((j+b)/n)) for a, b in ((0, 0), (0, 1), (1, 1), (1, 0))], (q[0]+q[1]+q[2]+q[3])/4-(c[i]+c[i+1])/2)
        L += d
    if cap:
        for i, e in ((0, c[0]-c[1]), (len(pts)-1, c[-1]-c[-2])): F.add(v[i*n:i*n+n], [S(strip, .05*cos(2*pi*j/n), .5+.3*sin(2*pi*j/n)) for j in range(n)], e)
    bpy.data.objects.remove(o)

def weld(o):
    """neighbouring faces share their corners, so round shapes are shaded smooth"""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(o.data); bm.free(); return o
def wheel(F, x, y, R, rim, w, name, n, lugs, sg):
    """tyre with bar tread, rim and disc; sg = +1 right, -1 left (its outer side)"""
    at = lambda r, a, t: Vector((x+sg*a, y+r*sin(t), R+r*cos(t))); h = w/2; T = [2*pi*j/n for j in range(n+1)]; c = R*.935
    prof = [(rim*.93, h-.045, "cream"), (rim, h-.01, "cream"), (rim*1.05, h-.004, "rubber"), ((rim+c)/2, h, "rubber"), (c*.975, h*.86, "rubber"), (c, h*.45, "rubber"), (c, -h*.45, "rubber"), (c*.975, -h*.86, "rubber"), ((rim+c)/2, -h, "rubber"), (rim, -h+.01, "cream"), (rim*.93, -h+.05, "cream")]
    for (r0, a0, m), (r1, a1, m1) in zip(prof, prof[1:]):
        m = "rubber" if "rubber" in (m, m1) else "cream"
        for j in range(n):
            q = [at(r0, a0, T[j]), at(r0, a0, T[j+1]), at(r1, a1, T[j+1]), at(r1, a1, T[j])]; k = Vector((sg*(a0+a1)/2*.6, 0, 0)); mid = (T[j]+T[j+1])/2; out = Vector((0, sin(mid), cos(mid)))
            nn = (q[1]-q[0]).cross(q[3]-q[0]); want = out*(1 if m == "rubber" else -1)*abs(a1-a0)+X*sg*(1 if a0+a1 > 0 else -1)*(abs(r1-r0)+1e-4); F.add(q, [S(m, j*.2+u*.2, .1+.8*v) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))], want)
    for a, s1 in ((h-.045, 1), (-h+.05, -1)): F.add([at(rim*.93, a, t) for t in T[:-1]], [pic(name, .5+.5*sin(t), .5+.5*cos(t)) for t in T[:-1]], X*sg*s1)
    hub = [at(.07 if R > .4 else .045, h-.045, 2*pi*j/8) for j in range(8)]; top = [p+X*sg*.035 for p in hub]
    for j in range(8): F.add([hub[j], hub[(j+1) % 8], top[(j+1) % 8], top[j]], [S("steel", a*.05, b) for a, b in Q4], (hub[j]+hub[(j+1) % 8])/2-at(0, h-.045, 0))
    F.add(top, [S("steel", .03*sin(j), .5+.3*cos(j*pi/4)) for j in range(8)], X*sg)
    da = 2*pi/lugs                                                     # tread bars: two rows, from the middle back over the shoulder
    for i in range(lugs):
        for side in (1, -1):
            t0 = (i+(.5 if side < 0 else 0))*da; t1 = t0-da*.62; wd = da*.17; r0, r1 = c*.96, c*.82
            B_ = [at(r0, 0, t0-wd), at(r0, 0, t0+wd), at(r1, side*h*.93, t1+wd), at(r1, side*h*.93, t1-wd)]; U = [at(R*.998, side*.004, t0-wd*.7), at(R*.998, side*.004, t0+wd*.7), at(R*.975, side*h*.98, t1+wd*.7), at(R*.975, side*h*.98, t1-wd*.7)]; cc = sum(B_, Vector())/4; hub_ = at(0, 0, 0)
            F.add(U, [S("rubber", a*.2+i*.1, .3+.4*b) for a, b in Q4], cc-Vector((cc.x, hub_.y, hub_.z)))
            for a in (1, 2, 3): b = (a+1) % 4; F.add([B_[a], B_[b], U[b], U[a]], [S("rubber", u*.1+i*.1, .9*v) for u, v in Q4], (B_[a]+B_[b])/2-cc)

if __name__ == "__main__":
    sheet_t(); B, W, H = Faces(), Faces(), Faces()
    # bonnet: sections from the nose to the dash: (px, bottom, top, half width)
    SEC = [(138, 748, 512, .205), (160, 752, 482, .238), (230, 752, 450, .25), (335, 742, 432, .25), (378, 660, 428, .25), (432, 607, 423, .25), (655, 597, 415, .25)]; ring = []
    for px, b, t, w in SEC: y, zb, zt = YP(px), ZP(b), ZP(t); half = [(w, zb), (w, zb+(zt-zb)*.5), (w*.985, zt-.085), (w*.88, zt-.025), (w*.5, zt)]; ring.append([Vector((x, y, z)) for x, z in half]+[Vector((-x, y, z)) for x, z in half[::-1]])
    for A, C in zip(ring, ring[1:]):
        for j in range(9): q = [A[j], A[j+1], C[j+1], C[j]]; m = sum(q, Vector())/4; B.add(q, [S("red", p.y+1.4, .15+.7*(abs(p.x)/.25 if 3 <= j <= 5 else (p.z-.55)/.75)) for p in q], Vector((m.x, 0, m.z-.95)))
    for f, n in ((ring[0], -Y), (ring[-1], Y)): B.add(f, [S("red", p.x+.5, .15+.7*(p.z-.6)) for p in f], n)
    y0 = YP(138)-.006; zt, zb = ZP(520), ZP(712); fr = [(-.212, zb), (.212, zb), (.212, zt-.03), (.19, zt), (-.19, zt), (-.212, zt-.03)]      # grille, wrapped a little round both sides
    B.add([(x, y0, z) for x, z in fr], [pic("grille", .5+x/.43, (z-zb)/(zt-zb)) for x, z in fr], -Y)
    for sg in (1, -1):
        g0, g1 = [(sg*.212, y0, zb), (sg*.212, y0, zt-.03)], [(sg*.243, YP(160)-.002, ZP(508)), (sg*.243, YP(160)-.002, zb)]; g2 = [(sg*.254, YP(262), ZP(520)), (sg*.254, YP(226), zb)]
        B.add([g0[0], g0[1], g1[0], g1[1]], [S("dark", 0, .2), S("dark", .3, .2), S("dark", .3, .5), S("dark", 0, .5)], (sg, -1, 0)); B.add([g1[1], g1[0], g2[0], g2[1]], [S("dark", 0, .3), S("dark", .3, .3), S("dark", .3, .7), S("dark", 0, .7)], (sg, 0, 0))
        for i in range(4): z = zb+.05+i*.042; B.beam((sg*.247, YP(166), z), (sg*.255, YP(232+i*5), z), (.012, .018), strip="steel", caps="1")      # slats on the side
        B.beam((sg*.2515, YP(265), ZP(536)), (sg*.2515, YP(655), ZP(507)), (.006, .008), strip="dark", caps="")      # joint of the bonnet lid
    tube(B, [(0, YP(596), ZP(425)), (0, YP(596), ZP(407))], .03, "dark", 8)
    # dash, engine, chassis, floor
    prism(B, P2((652, 415), (690, 418), (738, 392), (828, 492), (782, 595), (652, 597)), -.235, .235, "dark"); prism(B, P2((640, 590), (785, 590), (752, 700), (640, 740)), -.13, .13, "dark")
    prism(B, P2((345, 600), (655, 590), (655, 870), (345, 870)), -.165, .165, "dark", side="engine"); prism(B, P2((620, 690), (1390, 690), (1390, 850), (1100, 868), (620, 868)), -.15, .15, "steel"); prism(B, P2((85, 757), (600, 757), (600, 818), (85, 818)), -.12, .12, "steel")
    box(B, (0, YP(85), ZP(790)), (.50, .045, .14), "steel"); tube(B, [(.20, YP(535), ZP(712)), (.20, YP(625), ZP(712))], .045, "steel", 8)
    box(B, (0, YP(815), ZP(772)), (.94, .33, .045), "steel", face={"t": "floor"})
    for sg in (1, -1):
        prism(B, P2((665, 685), (690, 685), (738, 762), (738, 785), (722, 785)), sg*.17, sg*.47, "steel")
        for px in (752, 872): B.beam((sg*.49, YP(px), ZP(772)), (sg*.52, YP(px), ZP(872)), (.02, .025), strip="steel", caps="")
        box(B, (sg*.52, YP(812), ZP(872)), (.09, .25, .02), "steel")
        # rear mudguard: a bent band over the wheel and a wall on its inner side
        band = [Vector((0, *p)) for p in P2((903, 792), (916, 700), (950, 612), (1012, 520), (1092, 452), (1360, 440), (1436, 506))]; x0, x1 = sg*.30, sg*.575; L = 0
        nm = [(b-a).cross(-X).normalized() for a, b in zip(band, band[1:])]; nm = [nm[0]]+nm+[nm[-1]]; nm = [(a+b)/(1+a.dot(b)) for a, b in zip(nm, nm[1:])]      # outward at each point, lengthened at the bends
        for a, b, na, nb in zip(band, band[1:], nm, nm[1:]):
            n = (na+nb).normalized(); d = (b-a).length
            for off, nn in ((0, n), (-.022, -n)):
                q = [Vector((x, p.y, p.z))+m*off for x, p, m in ((x0, a, na), (x1, a, na), (x1, b, nb), (x0, b, nb))]; B.add(q, [S("red", L+v*d, .15+.7*u) for u, v in Q4], nn)
            for x in (x0, x1): q = [Vector((x, p.y, p.z))+m*o for p, m, o in ((a, na, 0), (a, na, -.04), (b, nb, -.04), (b, nb, 0))]; B.add(q, [S("red", L+u*d, .6+.35*v) for u, v in ((0, 0), (0, 1), (1, 1), (1, 0))], (x-(x0+x1)/2, 0, 0))
            L += d
        q = [Vector((x, b.y, b.z))+nb*o for x, o in ((x0, 0), (x1, 0), (x1, -.04), (x0, -.04))]; B.add(q, [S("red", u*.27, .6+.35*v) for u, v in Q4], b-a)
        prism(B, P2((903, 792), (916, 700), (950, 612), (1012, 520), (1092, 452), (1360, 440), (1375, 560), (1340, 740), (1000, 792)), x0-sg*.012, x0+sg*.012, "red")
        box(B, (sg*.47, YP(1352), ZP(416)), (.10, .05, .075), "amber"); box(B, (sg*.47, YP(1352)-.032, ZP(416)), (.11, .02, .085), "dark"); box(B, (sg*.45, YP(1424), ZP(481)), (.16, .05, .055), "tail")
        tube(B, [(sg*.44, YP(p), ZP(q)) for p, q in ((1026, 512), (1036, 470), (1070, 428), (1160, 418), (1172, 452))], .011, "dark", 5)      # grab rail
        B.beam((sg*.15, YP(1330), ZP(850)), (sg*.24, YP(1606), ZP(912)), (.03, .06), strip="steel"); B.beam((sg*.13, YP(1385), ZP(660)), (sg*.19, YP(1450), ZP(875)), (.025, .025), strip="steel"); tube(B, [(sg*.225, YP(1597), ZP(911)), (sg*.27, YP(1597), ZP(911))], .034, "steel", 8)      # lift arms
    box(B, (0, YP(1325), ZP(500)), (.60, .03, .19), "red"); box(B, (0, YP(1240), ZP(705)), (.40, .40, .24), "steel"); box(B, (0, YP(1395), ZP(745)), (.20, .06, .22), "dark"); tube(B, [(0, YP(1400), ZP(745)), (0, YP(1440), ZP(745))], .025, "steel", 6)
    # seat, wheel, levers
    prism(B, P2((1010, 560), (1190, 560), (1190, 700), (1010, 700)), -.13, .13, "dark"); prism(B, P2((962, 520), (985, 505), (1170, 515), (1170, 562), (975, 562)), -.20, .20, "seat"); prism(B, P2((1140, 520), (1172, 365), (1190, 342), (1212, 350), (1205, 520)), -.185, .185, "seat")
    c = Vector((0, YP(849), ZP(388))); u = Vector((0, 162, -90)).normalized(); w = u.cross(X); R_ = .165; k = 12
    tube(B, [(0, YP(795), ZP(490)), c], .022, "dark", 6)
    M = [[c+(X*cos(t)+u*sin(t))*(R_+.014*cos(q))+w*.014*sin(q) for q in (pi/4, 3*pi/4, 5*pi/4, 7*pi/4)] for t in (2*pi*i/k for i in range(k))]
    for i in range(k):
        for j in range(4): A, C = M[i], M[(i+1) % k]; q = [A[j], A[(j+1) % 4], C[(j+1) % 4], C[j]]; mid = (sum(A, Vector())+sum(C, Vector()))/8; B.add(q, [S("seat", a*.09, .2+.6*b) for a, b in ((0, 0), (0, 1), (1, 1), (1, 0))], sum(q, Vector())/4-mid)
    for t in (pi/2, pi/2+2.1, pi/2-2.1): B.beam(c, c+(X*cos(t)+u*sin(t))*R_, (.022, .01), strip="dark", caps="", up=w)
    for a, b in (((.25, YP(1020), ZP(520)), (.27, YP(1000), ZP(442))), ((.20, YP(800), ZP(765)), (.22, YP(842), ZP(592))), ((-.25, YP(1020), ZP(520)), (-.27, YP(1000), ZP(442)))): tube(B, [a, b], .008, "steel", 4); box(B, b, (.032, .032, .035), "seat")
    box(B, (.27, YP(1020), ZP(540)), (.08, .10, .05), "dark"); box(B, (-.27, YP(1020), ZP(540)), (.08, .10, .05), "dark")
    # roll bar: a bent bar, leaning back a little
    i0 = len(B.v); zt = 1.96-.025; B.path([(-.33, 0, ZP(735)), (-.33, 0, zt-.14), (-.311, 0, zt-.07), (-.26, 0, zt-.019), (-.19, 0, zt), (.19, 0, zt), (.26, 0, zt-.019), (.311, 0, zt-.07), (.33, 0, zt-.14), (.33, 0, ZP(735))], .085, .05, strip="dark")
    for p in B.v[i0:]: p.y += YP(1283)+(p.z-ZP(440))*.10
    # exhaust on the tractor's right
    e = -.335; ye = YP(545); tube(B, [(-.15, ye, ZP(640)), (-.27, ye, ZP(640)), (e, ye, ZP(600)), (e, ye, ZP(515))], .026, "pipe", 6, False); tube(B, [(e, ye, ZP(522)), (e, ye, ZP(343))], .052, "pipe", 10); tube(B, [(e, ye, ZP(350)), (e, ye, ZP(245)), (e, YP(538), ZP(215)), (e, YP(518), ZP(192))], .023, "pipe", 8)
    # wheels on their axles, all one part
    yf, yr = YP(348), YP(1228)
    for sg in (1, -1): wheel(W, sg*.555, yr, .52, .325, .29, "rear", 22, 13, sg); wheel(W, sg*.52, yf, .325, .20, .18, "front", 18, 11, sg)
    tube(W, [(-.50, yr, .52), (.50, yr, .52)], .075, "steel", 8, False); tube(W, [(-.48, yf, .325), (.48, yf, .325)], .045, "steel", 6, False); box(W, (0, yf, .33), (.22, .16, .15), "steel"); W.wire((0, yf, .38), (0, yr, .56))
    for sg in (1, -1): x = sg*.105; q = [Vector((x+.052*cos(2*pi*j/12), y0-.012, ZP(560)+.052*sin(2*pi*j/12))) for j in range(12)]; H.add(q, [(0, 0)]*12, -Y); [B.beam(a+Y*.012, b+Y*.012, (.012, .03), strip="steel", caps="", up=-Y) for a, b in zip(q, q[1:]+q[:1])]
    H.wire(*[(x, y0+y, ZP(560)) for x, y in ((-.105, -.012), (-.105, .04), (.105, .04), (.105, -.012))])      # joined behind the grille
    for n, F in (("Body", B), ("Wheels", W), ("Headlights", H)): part(n, [weld(F.obj(n))])
    v = np.array([p for F in (B, W, H) for p in F.v]); print("BUILT", v.min(0).round(3), v.max(0).round(3), {n: sum(len(f)-2 for f in F.f) for n, F in (("B", B), ("W", W), ("H", H))})

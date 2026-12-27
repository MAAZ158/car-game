# Kita hair salon after Maaz's picture: old wooden house, wide window front, real pink room. All four sides are finished.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Kita"))
from kita import *
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Nishi")); from nishi import stroke
kita_sheet(); inside(); B, R, L = Wood("Body"), Wood("Rooms"), Wood("Lamps")
X, FG, FU, BU, BG = 4.01, -3.08, -2.29, 2.67, 3.40                      # half width; front of the shop, front and back upstairs, back of the lean-to
G0, BASE, HEAD, FL2, CZ, DZ = .10, .32, 2.66, 3.30, 4.50, 4.92          # paving, concrete foot, top of the doorway, floor beam, beam over the windows, beam under the gable
RY, RZ, SL = .19, 5.92, .335; top = lambda y: RZ-SL*abs(y-RY)           # ridge and slope of the main roof
F = Side(B, "f", X, -FG); U = Side(B, "f", X, -FU); K = Side(B, "k", X, BU); G_ = Side(B, "k", X, BG); LS = Side(B, "l", X, 3.4); RS = Side(B, "r", X, 3.4)      # left: a = -y, right: a = y
B.block("cement", (-4.76, -3.92, 0), (4.76, 3.92, G0))
# ================================================================ roofs
def shed(x, ye, ze, yt, zt, t=.14, cut=1):
    """one roof slope from its eave (ye, ze) up to (yt, zt), half width x, t: thickness"""
    s = 1 if ye < yt else -1; d = ((yt-ye)**2+(zt-ze)**2)**.5; n = max(1, round(d/2.16+.3)); f = []; P = lambda k: (ye+(yt-ye)*k, ze+(zt-ze)*k)
    for i in range(n): (a, za), (b, zb) = P(i/n), P((i+1)/n); f.append(B.st("tile", [(-x*s, a, za), (x*s, a, za), (x*s, b, zb), (-x*s, b, zb)], 2*x, (0, min(1, d/n/2.16))))
    f.append(B.st("eavetile", [(-x*s, ye, ze-t), (x*s, ye, ze-t), (x*s, ye, ze), (-x*s, ye, ze)], 2*x)); f.append(B.st("rafter", [(-x*s, yt, zt-t), (x*s, yt, zt-t), (x*s, ye, ze-t), (-x*s, ye, ze-t)], 2*x, (1, 1, 0, 0)))
    for g in (-1, 1): q = [(g*x, ye, ze-t-.05), (g*x, yt, zt-t-.05), (g*x, yt, zt), (g*x, ye, ze)]; q = q if g*s > 0 else [q[1], q[0], q[3], q[2]]; f.append(B.st("oak", q, d))
    B.skin(f)
    for g in (-1, 1): B.beam("ridge", (g*(x-.09), ye+s*.02, ze+.03), (g*(x-.09), yt, zt+.03), .18, .13)
    B.block("copper", (-x-.02, min(ye-s*.075, ye+s*.015), ze-t-.03), (x+.02, max(ye-s*.075, ye+s*.015), ze-t+.045), "")      # gutter
shed(4.52, -3.03, top(-3.03), RY, RZ); shed(4.52, 3.37, top(3.37), RY, RZ); shed(4.50, -3.80, 3.06, FU+.02, 3.54); shed(4.20, 3.80, 2.94, BU-.02, 3.32)
B.block("ridge", (-4.40, RY-.13, RZ-.05), (4.40, RY+.13, 6.09), "b"); B.block("ridge", (-4.52, FU-.14, 3.46), (4.52, FU+.04, 3.63), "b"); B.block("ridge", (-4.21, BU-.02, 3.26), (4.21, BU+.10, 3.38), "b")
for s in (-1, 1): r = .19; B.prism("tilecap", [(RY+r*cos(pi*i/6), 5.97+r*sin(pi*i/6)) for i in range(7)]+[(RY-r, 5.78), (RY+r, 5.78)], s*4.30, s*4.46, "x")
# ================================================================ walls: boards, plaster bands
f = []; q = lambda S, c, a0, a1, z0, z1, **k: f.append(S.quad(c, a0, a1, z0, z1, **k))
for S, yg, yh in ((LS, None, None), (RS, None, None)):
    s = -1 if S is LS else 1; A = lambda y: s*y; e = sorted
    for y0, y1 in ((FG, FU), (FU, .19), (.19, BU), (BU, BG)): a, b = e((A(y0), A(y1))); q(S, "cement", a, b, G0-.02, BASE) if 0 else f.append(B.art("cement", [S.at(a, 0, G0-.02), S.at(b, 0, G0-.02), S.at(b, 0, BASE), S.at(a, 0, BASE)])); q(S, "siding", a, b, BASE, 2.5)
    for y0, y1 in ((FU, .19), (.19, BU)):
        a, b = e((A(y0), A(y1))); q(S, "siding", a, b, 2.5, FL2, v=(0, .5)); q(S, "siding", a, b, FL2, CZ, v=(0, .8)); q(S, "stucco", a, b, CZ, DZ)
        f.append(B.st("stucco", [S.at(a, 0, DZ), S.at(b, 0, DZ), S.at(b, 0, top(s*b)-.10), S.at(a, 0, top(s*a)-.10)], b-a))
    zf = lambda y: 3.06+(y+3.80)*.48/1.53-.13; zb = lambda y: 2.94+(3.80-y)*.38/1.15-.13
    for y0, y1, z in ((FG, FU, zf), (BU, BG, zb)): a, b = e((A(y0), A(y1))); f.append(B.st("siding", [S.at(a, 0, 2.5), S.at(b, 0, 2.5), S.at(b, 0, z(s*b)), S.at(a, 0, z(s*a))], b-a, (0, .4)))
for a, b in ((-X, 0), (0, X)):
    f.append(B.art("cement", [G_.at(a, 0, G0-.02), G_.at(b, 0, G0-.02), G_.at(b, 0, BASE), G_.at(a, 0, BASE)])); q(G_, "siding", a, b, BASE, 2.96); q(K, "siding", a, b, 3.20, CZ, v=(0, .8)); q(K, "stucco", a, b, CZ, 5.05)
q(U, "siding", -X, X, 3.46, 3.70, v=(0, .3)); q(U, "stucco", -X, X, 3.70, CZ, v=(.1, .95)); q(U, "stucco", -X, X, CZ, 5.05); B.skin(f)
def bar(S, a0, a1, z, h=.10, o=.05): S.box("oak", a0, a1, -.01, o, z-h/2, z+h/2, "we")
def post(S, a, z0, z1, w=.13, o=.055): S.box("oak", a-w/2, a+w/2, -.01, o, z0, z1)
for S, s in ((LS, -1), (RS, 1)):
    a0, a1 = sorted((s*FU, s*BU)); g0, g1 = sorted((s*FG, s*BG)); bar(S, g0, g1, BASE+.03, .08); bar(S, g0, g1, 2.5); [bar(S, a0, a1, z) for z in (FL2, CZ, DZ)]
    for y in (BU-.07, 1.81, 1.0, -.61, -1.42, FU+.07): post(S, s*y, BASE, top(y)-.12, .14 if y in (BU-.07, FU+.07) else .10)
    post(S, s*RY, DZ, RZ-.15, .11); post(S, s*(BG-.07), BASE, zb(BG)); post(S, s*(FG+.07), G0, zf(FG))
for S, z0, z1, xs in ((U, 3.46, 5.0, (3.94, 2.72, .62)), (G_, BASE, 2.95, (3.94,))): [post(S, s*x, z0, z1, .14 if x > 3.9 else .11) for x in xs for s in (-1, 1)]
for x in (-3.94, -3.06, -.45, 1.27, 3.05, 3.94): post(K, x, 3.2, 5.0, .14 if abs(x) > 3.9 else .11)
bar(U, -X, X, CZ+.02, .11); bar(U, -X, X, 3.66, .08); bar(U, -X, X, 4.95, .10); bar(K, -X, X, CZ+.02, .11); bar(K, -X, X, 4.95, .10); bar(G_, -X, X, BASE+.03, .08)
# ================================================================ windows
def window(S, a0, a1, z0, z1, cells, hood=0, d=.06):
    S.box("oak", a0-.06, a1+.06, -.01, d, z0-.06, z1+.06, "w"); n = len(cells); w = (a1-a0)/n; B.skin([B.art(c.lstrip("-"), [S.at(a, d+.004, z) for a, z in ((a0+i*w, z0), (a0+(i+1)*w, z0), (a0+(i+1)*w, z1), (a0+i*w, z1))], c[0] == "-") for i, c in enumerate(cells)])
    if hood:                                                            # small tiled roof over the window
        a, b, z = a0-.20, a1+.20, z1+.10; p = [S.at(a, .38, z), S.at(b, .38, z), S.at(b, -.01, z+.15), S.at(a, -.01, z+.15)]; u = [S.at(a, .38, z-.05), S.at(b, .38, z-.05), S.at(b, -.01, z+.09), S.at(a, -.01, z+.09)]
        B.skin([B.st("tile", p, b-a, (0, .19)), B.fl("tilecap", [u[0], u[1], p[1], p[0]]), B.st("oak", u[::-1], b-a), B.fl("tilecap", [u[3], u[0], p[0], p[3]]), B.fl("tilecap", [u[1], u[2], p[2], p[1]])])
def balcony(S, a0, a1, z, h=.30, o=.24, n=4):
    """low railing in front of a window"""
    S.box("oak", a0, a1, -.01, o, z-.06, z, ""); S.box("oak", a0, a1, o-.04, o, z+h-.04, z+h, "e"); S.box("oak", a0, a1, o-.035, o-.005, z+h*.55, z+h*.55+.025, "bte")
    for i in range(n+1): a = a0+.025+(a1-a0-.05)*i/n; S.box("oak", a-.02, a+.02, o-.045, o+.005, z-.01, z+h+(.03 if i in (0, n) else -.01), "b" if i in (0, n) else "bt")
    for a in (a0+.025, a1-.025): S.box("oak", a-.015, a+.015, -.01, o-.02, z+h-.04, z+h, "we")
for s in (-1, 1):
    a, b = sorted((s*.74, s*2.62)); window(U, a, b, 3.76, 4.42, ["sash_lit", "-sash_lit"]); balcony(U, a-.10, b+.10, 3.70); a, b = sorted((s*2.71, s*3.90)); U.box("siding", a, b, -.01, .075, 3.62, 4.46, "wb"); U.box("oak", a-.02, b+.02, -.01, .10, 4.44, 4.50, "wb")      # shutter box beside the window
window(LS, -.89, .52, 3.74, 4.36, ["sash_lit", "-sash_lit"], 1); window(RS, -.52, .85, 3.66, 4.36, ["sash_lit", "-sash_lit"], 1); balcony(RS, -.62, .92, 3.60, .26, .20); RS.box("siding", .94, 1.72, -.01, .09, 3.55, 4.30, "wb")
window(RS, .28, 1.68, 1.35, 2.20, ["sash_dark", "-sash_dark"], 1); RS.box("oak", -2.95, -2.31, -.01, .035, .92, 2.44, "w"); B.skin([RS.quad("stucco", -2.90, -2.36, .97, 2.39, .040)])
window(K, -2.12, -.60, 3.76, 4.32, ["sash_dark", "-sash_dark"], 1); window(K, 1.42, 2.16, 3.72, 4.34, ["sash_dark", "-sash_dark"]); window(G_, -2.05, -.52, 1.35, 2.15, ["sash_bars", "-sash_bars"], 0, .09); window(G_, 1.20, 2.80, 1.35, 2.15, ["sash_bars", "-sash_bars_lit"], 0, .09)
# ================================================================ units, meters, pipes
def ac(S, a, z, w=.94, h=.72, o=.10, d=.36):
    S.box("unit", a-w/2, a+w/2, o, o+d, z, z+h, ""); B.skin([B.art("fan", [S.at(x, o+d+.005, y) for x, y in ((a-w/2+.02, z+.02), (a+w/2-.02, z+.02), (a+w/2-.02, z+h-.02), (a-w/2+.02, z+h-.02))])]); [S.box("iron", a+k*w*.32-.03, a+k*w*.32+.03, -.01, o+d-.03, z-.10, z+.01, "t") for k in (-1, 1)]
def tube(S, pts, r=.028, c="copper", n=3): B.tube(c, [S.at(*p) for p in pts], r, n)
ac(LS, -2.02, G0+.09); ac(K, 3.14, 3.55, .96, .56)
for a in (-2.10, -1.58): LS.box("meterbox", a-.14, a+.14, -.01, .15, 1.45, 1.95, "w"); LS.box("iron", a-.08, a+.08, .14, .156, 1.68, 1.86, "w")
tube(LS, [(-1.86, .07, .86), (-1.86, .07, 4.88)]); tube(LS, [(-1.60, .07, 1.93), (-1.60, .07, 3.10), (-1.86, .07, 3.10)])
RS.box("meterbox", -1.25, -.80, -.01, .20, .85, 1.55, "w"); RS.box("iron", -1.19, -.86, .19, .206, 1.42, 1.48, "w"); [tube(RS, [(a, .10, G0-.02), (a, .10, .87)]) for a in (-1.15, -1.02, -.90)]
RS.box("meterbox", 2.05, 2.30, -.01, .20, 2.72, 2.96, "w"); tube(RS, [(2.10, -.03, 2.32), (2.10, .16, 2.32), (2.98, .16, 2.32), (2.98, .16, 3.34)], .10, "unit", 6)
tube(K, [(-.17, .07, 4.88), (-.17, .07, 3.72), (.93, .07, 3.72), (.93, .07, 3.30)], .045, "unit", 4); tube(K, [(2.25, .07, 4.72), (2.62, .07, 4.72), (2.62, .14, 3.95), (2.70, .14, 3.80)], .03)
G_.box("unit", -3.47, -2.95, -.01, .22, 1.22, 1.92, "w"); G_.box("iron", -3.38, -3.04, .21, .226, 1.80, 1.85, "w"); [tube(G_, [(a, .08, G0-.02), (a, .08, 1.24)]) for a in (-3.32, -3.22)]; tube(G_, [(-3.08, .08, 1.24), (-3.08, .08, .58), (-.58, .08, .58), (-.58, .08, .80)])
for a, c in ((-2.52, "meterbox"), (.05, "unit")): G_.box(c, a-.16, a+.16, -.01, .20, 2.40, 2.64, "w")
for s in (-1, 1):                                                       # rain pipes from every gutter
    x = s*(X+.075)
    for ye, z, yw, z1 in ((-3.06, top(-3.03)-.14, FU+.10, 3.42), (3.40, top(3.37)-.14, BU-.10, 3.20), (-3.84, 2.92, FG+.10, G0-.02), (3.80, 2.80, BG-.10, G0-.02)): B.tube("copper", [(x, ye, z+.03), (x, ye, z-.07), (x, yw, z-.30), (x, yw, z1)], .045, 4)
y = 2.05; B.tube("unit", [(3.35, y, top(y)-.05), (3.35, y, top(y)+.45)], .09, 6); g = [B.circle(r, top(y)+z, 6, (3.35, y)) for r, z in ((.09, .36), (.14, .40), (.14, .50), (.02, .55))]; B.grid(g, lambda i, j: B.uvs("unit", *F0(4)))
# ================================================================ shop front: open frames, no glass; doorway DA..DB
WA, DA, DB, SILL = -3.87, .92, 2.38, .58; xs = np.linspace(WA, DA-.06, 5); D = .12
for i, x in enumerate(xs): F.box("oak", x-.06, x+.06, -D, .03, G0-.01, 3.02, "bt")
F.box("oak", DB, DB+.14, -D, .04, G0-.01, 3.02, "bt")
F.box("oak", WA, DB+.1, -D-.01, .045, HEAD, HEAD+.10, "e"); F.box("oak", -X, X, -D-.01, .05, 2.94, 3.10, "e"); F.box("oak", WA-.14, WA+.02, -D, .05, G0-.01, 3.02, "bt"); F.box("oak", 3.84, X, -D, .05, G0-.01, 3.02, "bt")
for a, b in zip(xs, xs[1:]): F.box("siding", a+.04, b-.04, -D+.03, 0, G0-.01, SILL, "be"); F.box("oak", a, b, -D-.02, .06, SILL-.03, SILL+.05, "e")
B.skin([F.quad("stucco", DB+.1, 3.90, G0-.01, 2.95)]); F.box("oak", DB+.1, 3.88, -.01, .04, HEAD, HEAD+.08, "we"); c = F.quad("in_pink", DB+.1, 3.90, G0, 2.95, -D); B.skin([(c[0][::-1], c[1][::-1])]); B.uv[-1] = B.art("in_pink", c[0])[1]
c, s_ = cos(radians(-72)), sin(radians(-72)); o = Vector((DB+.02, FG-.03, 0)); P = lambda a, t, z: o+Vector((a*c-t*s_, a*s_+t*c, z))      # open door leaf, w .78
def leaf(key, a0, a1, z0, z1, t=.025):
    v = [P(a, k, z) for z in (z0, z1) for a, k in ((a0, -t), (a1, -t), (a1, t), (a0, t))]; Fc = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]; out = []
    for n in Fc: p = [v[i] for i in n]; w, h = (p[1]-p[0]).length, (p[2]-p[1]).length; out.append((p, B.uvs(key, [0, 0, h, h], [0, w, w, 0]) if h > w and key != "siding" else B.uvs(key, [0, w, w, 0], [0, 0, h, h])))
    B.skin(out)
W_ = .76; leaf("oak", 0, .10, .13, 2.60); leaf("oak", W_-.10, W_, .13, 2.60); leaf("oak", .08, W_-.08, 2.46, 2.59); leaf("oak", .08, W_-.08, .95, 1.07); leaf("siding", .08, W_-.08, .14, .97, .015); leaf("iron", W_-.08, W_-.04, 1.12, 1.32, .06)
# hanging sign: "Nasreen parlour" in katakana, drawn with flat strokes (Maaz's wish); blank sign: leave out the line with KANA
SX, SZ, SW, SH = 3.19, 2.06, .98, .56; F.box("signboard", SX-SW/2, SX+SW/2, .03, .075, SZ-SH/2, SZ+SH/2, ""); F.box("iron", SX-.02, SX+.02, -.01, .07, 2.58, 2.62, "w")
for s in (-1, 1): B.beam("iron", F.at(SX+s*.30, .05, SZ+SH/2-.01), F.at(SX, .05, 2.60), .018)
KANA = {"na": (((.04, .66), (.96, .66)), ((.56, .97), (.52, .42), (.20, .03))), "su": (((.12, .88), (.86, .88)), ((.82, .91), (.56, .44), (.08, .05)), ((.58, .44), (.94, .06))), "ri": (((.22, .93), (.22, .38)), ((.78, .96), (.76, .42), (.38, .02))), "-": (((.06, .50), (.94, .50)),),
        "n": (((.10, .88), (.38, .70)), ((.08, .08), (.58, .28), (.94, .76))), "pa": (((.32, .72), (.05, .10)), ((.60, .74), (.93, .10)), ((.88, .99), (.99, .88), (.88, .77), (.77, .88), (.88, .99))), "ra": (((.20, .93), (.84, .93)), ((.08, .62), (.91, .62)), ((.88, .64), (.70, .26), (.26, .02)))}
f = []
for word, z in (("na su ri - n", SZ+.035), ("pa - ra -", SZ-.225)):
    word = word.split(); p = .185; x0 = SX-p*len(word)/2
    for i, k in enumerate(word):
        for line in KANA[k]:
            for q in stroke([(x0+p*i+.014+.157*a, z+.19*b) for a, b in line], .0065 if len(line) == 5 else .0115): f.append(B.fl("iron", [F.at(c.x, .083, c.y) for c in q]))
B.skin(f)
def plant(part, x, y, z, pot, r, h, n=9, greens=("leafa", "leafb"), seed=1, w=1.):
    """potted plant: leaves are folded diamonds seen from both sides; h: height of the whole plant"""
    q = np.random.RandomState(seed); ph = min(r*1.7, h*.4); g = [part.circle(k*r, z+a, 6, (x, y)) for k, a in ((.72, -.015), (1, ph))]; part.grid(g, lambda i, j: part.uvs(pot, *F0(4))); part.skin([part.fl(pot, g[1])]); m = Vector((x, y, z+ph-.03)); part.beam(greens[0], m, m+Vector((0, 0, (h-ph)*.62)), .03); out = []
    for i in range(n):
        a = i*2.4+q.rand(); t = i/(n-1); b = m+Vector((0, 0, (h-ph)*(.16+.44*t))); l = (h-ph)*(.52-.10*t)*w; d = Vector((cos(a), sin(a), .35+1.2*t)).normalized()*l; s = Vector((-sin(a), cos(a), 0))*l*.24; k = b+d*.55+Vector((0, 0, l*.10)); e = b+d-Vector((0, 0, l*.12*(1-t)))
        for p in ([b, k-s, e], [b, e, k+s]): c = greens[i % 2]; out += [part.fl(c, p), part.fl(c, p[::-1])]
    part.skin(out)
plant(B, -3.56, -3.48, G0, "terracotta", .21, 1.42, 9, seed=2); plant(B, -3.02, -3.60, G0, "potwhite", .15, .72, 8, seed=3, w=1.3); plant(B, 3.50, -3.44, G0, "terracotta", .20, 1.25, 9, seed=4); plant(B, 3.02, -3.34, G0, "terracotta", .15, .85, 8, seed=5)
# ================================================================ the room
IX, Y0, Y1, FZ, CE = 3.86, FG+D, 1.55, G0+.04, 2.96
for lo, hi, sk in (((-IX, Y1, G0), (IX, Y1+.10, CE+.02), "bt"), ((-IX-.10, Y0-.02, G0), (-IX, Y1, CE+.02), "btk"), ((IX, Y0-.02, G0), (IX+.10, Y1, CE+.02), "btk")):
    k = len(B.uv); B.block("in_pink", lo, hi, sk)
    for j in range(k, len(B.uv)): B.uv[j] = B.art("in_pink", [(0, 0, 0)]*4)[1]
bx = lambda c, x0, x1, y0, y1, z0, z1, skip="b": R.block(c, (x0, y0, z0), (x1, y1, z1), skip)
bx("wood", -IX, IX, FG, Y1, G0-.03, FZ-.012, "b"); bx("ceiling", -IX, IX, Y0-.02, Y1, CE, CE+.06, "")
for i, (a, b) in enumerate(zip(np.linspace(FG, Y1, 5), np.linspace(FG, Y1, 5)[1:])): p = [Vector((-IX, a, FZ)), Vector((IX, a, FZ)), Vector((IX, b, FZ)), Vector((-IX, b, FZ))]; R.skin([(p, R.uvs("boards", [c.x+i*1.3 for c in p], [c.y for c in p]))])
bx("wood", -IX, IX, Y1-.03, Y1, FZ-.01, FZ+.12, "bklr"); bx("wood", -IX, IX, Y1-.05, Y1, CE-.09, CE+.01, "ktlr")
for s in (-1, 1): bx("wood", *sorted((s*IX, s*(IX-.03))), Y0, Y1, FZ-.01, FZ+.12, "bfk"); bx("wood", *sorted((s*IX, s*(IX-.05))), Y0, Y1, CE-.09, CE+.01, "tfk")
def round_(part, key, x, y, z, r, n=14, art=False): p = [(x+r*sin(2*pi*(i+.5)/n)*-1, y, z+r*cos(2*pi*(i+.5)/n)) for i in range(n)][::-1]; p = p if (Vector(p[1])-Vector(p[0])).cross(Vector(p[2])-Vector(p[0])).y < 0 else p[::-1]; _, cx, cy, w, h, _ = REG[key]; return [Vector(c) for c in p], [((cx+w/2+(c[0]-x)/r*(w/2-1))/G, (cy+h/2+(c[2]-z)/r*(h/2-1))/G) for c in p]
def bottles(x, y, z, k, along="x", seed=0, back="k"):
    q = np.random.RandomState(seed)
    for i in range(k): d = (i-(k-1)/2)*.125; a, b = (x+d, y) if along == "x" else (x, y+d); h = q.uniform(.13, .23); bx(("teal", "white", "cognac", "leaf", "cream", "glass")[q.randint(6)], a-.035, a+.035, b-.035, b+.035, z-.005, z+h, "b"+back)
def bulb(x, y, z, r=.075): L.grid([L.circle(r*k, z+r*a, 6, (x, y)) for k, a in ((.55, -1.1), (1, 0), (.45, 1.5))], lambda i, j: [(.5, .5)]*4); n = len(L.v); L.f += [list(range(n-18, n-12))[::-1], list(range(n-6, n))]; L.uv += [[(.5, .5)]*6]*2; L.solids[-1] = (L.solids[-1][0], len(L.f))
CX = (-1.20, .20, 1.60)
for i, x in enumerate(CX):                                              # three places: round mirror, shelf, chair
    z = 1.62; r = .47; fr = [Vector(c) for c in round_(R, "wood", x, Y1-.06, z, r)[0]]; n = len(fr); R.skin([(fr, R.uvs("wood", *F0(n)))]+[([c+Vector((0, .07, 0)), d+Vector((0, .07, 0)), d, c], R.uvs("wood", *F0(4))) for c, d in zip(fr, fr[1:]+fr[:1])]); B.skin([round_(B, "mirror", x, Y1-.066, z, .415)])
    bx("wood", x-.55, x+.55, Y1-.26, Y1, .98, 1.04, "k"); bottles(x-.42, Y1-.12, 1.04, 1, seed=i); bottles(x+.40, Y1-.12, 1.04, 2, seed=i+5); y = Y1-1.02
    R.cyl("silver", (x, y, FZ-.02), (x, y, FZ+.05), .27, 8); R.cyl("silver", (x, y, FZ+.03), (x, y, .52), .055, 5); bx("wood", x-.27, x+.27, y-.26, y+.26, .50, .64, ""); bx("wood", x-.25, x+.25, y-.32, y-.20, .60, 1.14, ""); bx("wood", x-.13, x+.13, y-.31, y-.22, 1.12, 1.27)
    for s in (-1, 1): bx("dark", x+s*.295-.04, x+s*.295+.04, y-.24, y+.18, .78, .83, ""); bx("silver", x+s*.275-.02, x+s*.275+.025, y-.05, y+.0, .58, .80, "bt")
for x in (-.50, .90):                                                   # trolleys, wall lamps
    for z in (.22, .46, .72): bx("wood", x-.17, x+.17, Y1-.50, Y1-.16, z+.0, z+.05, "")
    for a in (-.16, .16):
        for b in (-.49, -.17): bx("wood", x+a-.018, x+a+.018, Y1+b-.018, Y1+b+.018, FZ-.01, .86, "bt")
    bx("gold", x-.04, x+.04, Y1-.10, Y1, 1.74, 1.80, "k"); bulb(x, Y1-.09, 1.64, .07)
bx("white", -3.30, -2.60, Y1-.62, Y1-.12, .84, 1.02, ""); bx("grey", -3.22, -2.68, Y1-.56, Y1-.18, 1.021, 1.026, "b"); bx("dark", -3.18, -2.72, Y1-.50, Y1, FZ-.01, .86, "b"); bx("silver", -2.97, -2.93, Y1-.20, Y1-.16, 1.0, 1.24, "b"); bx("silver", -2.97, -2.93, Y1-.36, Y1-.16, 1.20, 1.24, "")      # wash basin
bx("wood", -2.60, -1.95, Y1-.42, Y1, FZ-.01, .96); bottles(-2.28, Y1-.20, .96, 4, seed=9)
x, y = -2.95, Y1-1.18; bx("dark", x-.26, x+.26, y-.30, y+.30, FZ-.01, .40); bx("wood", x-.29, x+.29, y-.38, y+.30, .38, .54, ""); R.beam("wood", (x, y+.20, .50), (x, y+.56, .98), .54, .13); R.beam("wood", (x, y-.36, .48), (x, y-.62, .22), .50, .10); [bx("wood", x+s*.31-.05, x+s*.31+.05, y-.26, y+.24, .40, .68) for s in (-1, 1)]      # chair in front of it, leaning back
bx("wood", -3.35, -2.05, Y1-.34, Y1, 1.98, 2.46, "k"); bx("dark", -2.71, -2.69, Y1-.346, Y1-.30, 2.0, 2.44, "bk"); bx("wood", -3.30, -2.10, Y1-.24, Y1, 1.60, 1.65, "k"); bottles(-2.90, Y1-.12, 1.65, 3, seed=11); bottles(-2.35, Y1-.12, 1.65, 2, seed=13)
sx, sy = -3.40, -1.15; bx("cream", sx-.36, sx+.38, sy-.78, sy+.78, .34, .50, ""); bx("cream", sx-.42, sx-.20, sy-.78, sy+.78, .46, .96, ""); [bx("wood", sx-.42, sx+.40, sy+s*.83-.045, sy+s*.83+.045, .62, .68, "") for s in (-1, 1)]; [bx("wood", sx+a-.035, sx+a+.035, sy+s*.83-.035, sy+s*.83+.035, FZ-.01, .63, "bt") for s in (-1, 1) for a in (-.36, .35)]; bx("wood", sx-.38, sx+.38, sy-.80, sy+.80, .27, .35, "t"); bx("orange", sx-.20, sx-.06, sy+.28, sy+.66, .50, .84)      # sofa
bx("wood", -2.62, -2.02, -1.62, -.68, .42, .48, ""); [bx("wood", a-.03, a+.03, b-.03, b+.03, FZ-.01, .43, "bt") for a in (-2.56, -2.08) for b in (-1.55, -.75)]; bx("cream", -2.42, -2.20, -1.10, -.86, .475, .50); bottles(-2.36, -1.38, .48, 2, seed=15)
GR = ("leaf", "leaf2"); plant(R, -3.42, -2.42, FZ, "white", .21, 1.45, 9, GR, 6, 1.1); plant(R, 2.98, Y1-.42, FZ, "white", .20, 1.75, 9, GR, 7)
bx("wood", 2.75, 3.22, -.95, .30, FZ-.01, 1.10); bx("cognac", 2.70, 3.27, -1.0, .35, 1.10, 1.16, ""); bx("slats", 2.735, 2.76, -.88, .23, .24, 1.02, "br"); plant(R, 2.98, .12, 1.15, "teal", .07, .42, 6, GR, 8)      # reception desk
bx("wood", IX-.42, IX, -2.35, -1.35, FZ-.01, 1.0, "br"); bx("cognac", IX-.45, IX, -2.38, -1.32, 1.0, 1.05, "r"); bottles(IX-.2, -1.85, 1.05, 4, "y", 17, "r")
for z, k in ((1.50, 4), (1.92, 4)): bx("wood", IX-.22, IX, -2.25, -1.45, z, z+.04, "r"); bottles(IX-.11, -1.85, z+.04, k, "y", int(z*10), "r")
bx("wood", IX-.05, IX, .35, 1.25, FZ-.01, 2.30, "br"); bx("cognac", IX-.07, IX, .43, 1.17, FZ, 2.22, "br"); bx("cream", IX-.076, IX, .56, 1.04, 1.15, 2.05, "br"); bx("gold", IX-.13, IX-.06, .48, .52, 1.05, 1.10, "")      # inner door
for z in (1.50, 2.0): bx("wood", -IX, -IX+.24, -2.55, -1.75, z, z+.04, "l")
bottles(-IX+.12, -2.15, 1.54, 4, "y", 23, "l"); plant(R, -IX+.14, -2.35, 2.03, "white", .09, .42, 6, GR, 9, 1.3); plant(R, -IX+.14, -1.95, 2.03, "white", .08, .34, 5, GR, 10, 1.3); plant(R, -2.20, Y1-.17, 2.45, "white", .09, .36, 6, GR, 12, 1.5)
bx("wood", -IX, -IX+.05, .02, .62, 1.10, 2.35, "l"); c = [Vector((-IX+.056, y, z)) for y, z in ((.10, 1.18), (.10, 2.27), (.54, 2.27), (.54, 1.18))]; R.skin([(c, R.uvs("lit", *F0(4)))]) if (c[1]-c[0]).cross(c[2]-c[0]).x > 0 else R.skin([(c[::-1], R.uvs("lit", *F0(4)))])
for x, y, z in ((-3.0, -1.9, 2.25), (-2.15, .55, 2.40), (-1.2, .15, 2.30), (.20, .15, 2.30), (1.60, .15, 2.30), (2.95, -.35, 2.24), (1.65, -2.0, 2.63)): bulb(x, y, z); bx("black", x-.014, x+.014, y-.014, y+.014, z+.09, CE+.02, "bt")
print("PARTS", {p.name: sum(len(f)-2 for f in p.f) for p in (B, R, L)}); finish(B, R, L, box=[((DA+.02, -3.9, .20), (DB-.02, .0, 2.50))])

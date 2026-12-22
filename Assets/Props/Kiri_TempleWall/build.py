# Kiri_TempleWall: temple boundary wall. V1 long section, V2 short section, V3 pillar. Front and back look the same.
# The lowest BURY metres of stone go into the ground: neighbours can then step up and down a slope without a gap under them. Everything is drawn here; no photo is used.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriLamps"))
import kit
from kit import *
SHEET = "Kiri_TempleWall_Sheet.png"; N = 1024; BURY = .40
ROW = {"roll": (864, 160), "pan": (768, 96), "ridge": (672, 96), "wood": (544, 128), "rail": (480, 64), "plaster": (320, 160), "stone": (160, 160), "pics": (32, 128), "blue": (0, 32)}      # first row from the bottom, height
PIC = ["disc", "foot", "grain", "foot2"]
NAVY, WOOD, CREAM, GREY = np.array((.125, .185, .285)), np.array((.86, .47, .17)), np.array((.93, .85, .74)), np.array((.47, .49, .52))
def wall_sheet():
    col, hgt, rgh = np.ones((N, N, 4)), np.full((N, N), .5), np.full((N, N), .6); g = np.random.RandomState(8)
    def soft(h, w, seed, a=6, b=2, n=10):                              # smooth noise 0..1, periodic sideways
        r = np.random.RandomState(seed); u, y = np.meshgrid(np.arange(w)/w, np.arange(h)/h); s = sum(np.sin(2*pi*(r.randint(1, a+1)*u+r.uniform(-b, b)*y)+r.uniform(0, 6))/(1+i*.25) for i in range(n)); return (s-s.min())/np.ptp(s)
    def view(name, i=None): y, h = ROW[name]; x = slice(None) if i is None else slice(i*128, i*128+128); return col[y:y+h, x, :3], hgt[y:y+h, x], rgh[y:y+h, x]
    def grid(h, w): return np.meshgrid(np.arange(w)+.5, np.arange(h)+.5)
    def chips(V, n, seed, c=GREY):                                     # rock face: flat facets with light edges
        C, H, R = V; h, w = H.shape; r = np.random.RandomState(seed); p = r.rand(n, 2)*(w, h); x, y = grid(h, w); d = np.stack([np.hypot(np.minimum(abs(x-a), w-abs(x-a)), (y-b)*1.25) for a, b in p]); i = d.argmin(0); s = np.sort(d, 0); e = np.clip(1-(s[1]-s[0])/3, 0, 1)
        t = r.uniform(.68, 1.16, n)[i]; C[:] = c*(t*(.94+.12*soft(h, w, seed+1, 9, 5))+.11*e)[..., None]; H[:] = .45+.25*(t-.68)+.08*e; R[:] = .82
    def edges(V, k=.14, amt=.16): h = V[1].shape[0]; t = (np.arange(h)+.5)/h; V[0][:] += (amt*np.clip(1-np.minimum(t, 1-t)/k, 0, 1))[:, None, None]      # worn light edges
    def wood(V, seed, c=WOOD):
        C, H, R = V; h, w = H.shape; f = soft(h, w, seed, 3, 9, 9); s = soft(h, w, seed+1, 7, 1.5); C[:] = c*(.84+.16*s+.10*np.sin(f*42)*.5+.05)[..., None]; H[:] = .5+.06*np.sin(f*42); R[:] = .6; x, y = grid(h, w); r = np.random.RandomState(seed+2)
        for _ in range(w//170):                                        # knots
            a, b, l = r.uniform(30, w-30), r.uniform(.3, .7)*h, r.uniform(10, 17); d = np.hypot((x-a)/l, (y-b)/l/.5); C *= (1-.42*np.clip(1.15-d, 0, 1)**.6)[..., None]; C *= (1-.18*np.clip(1-np.abs(d-1.45)/.22, 0, 1))[..., None]
        edges(V)
    def glaze(V, along, joints, crest):                                # dark blue tile: crest = brightness across it, joints: raised collars at these places (px)
        C, H, R = V; h, w = H.shape; s = soft(h, w, joints[0]+3, 9, 3); x, y = grid(h, w); C[:] = NAVY*(.72+.62*crest[:, None]+.22*s)[..., None]; C[:] += np.array((.09, .105, .12))*(crest[:, None]**4*(.4+.6*s))[..., None]; H[:] = .35+.3*crest[:, None]; R[:] = .50
        for j in joints:
            d = np.minimum(np.abs(x-j), w-np.abs(x-j)); k = np.clip((along-d)/2, 0, 1); C[:] = C*(1+.18*k)[..., None]; e = np.clip(1-np.abs(d-along)/2.5, 0, 1); C[:] = C*(1-.5*e)[..., None]+np.array((.24, .29, .36))*(.45*np.clip(1-np.abs(d-along+4)/2.5, 0, 1))[..., None]; H[:] += .15*k-.1*e
    t = lambda h: (np.arange(h)+.5)/h
    glaze(view("roll"), 34, (20, 265, 532, 777), np.sin(pi*t(160))**1.3); glaze(view("ridge"), 12, tuple(range(0, 1024, 128)), np.sin(pi*t(96))**1.3)      # roll: 512 px = one run from the eave to the ridge
    C, H, R = view("pan"); x, y = grid(96, N); q = (x/128) % 1; C[:] = NAVY*(.42+.42*q+.12*soft(96, N, 5, 9, 3))[..., None]; C[:] += .14*np.clip(1-np.abs(q-.93)/.05, 0, 1)[..., None]; H[:] = .3+.4*q; R[:] = .45
    V = view("blue"); V[0][:] = NAVY*(.95+.35*soft(32, N, 6, 9, 2))[..., None]; edges(V, .3, .12); V[2][:] = .55
    wood(view("wood"), 11); V = view("rail"); wood(V, 14); C, H, R = V; x, y = grid(64, N); j = np.abs((x % 256)-128); k = (j > 26)*1.; C[:] *= (1-.50*k*(y > 6))[..., None]; H[:] -= .3*k; C[:] *= (1-.5*np.clip(1-np.abs(j-26)/2.5, 0, 1))[..., None]      # lower rail set back, with small blocks
    C, H, R = view("plaster"); C[:] = CREAM*(.95+.05*soft(160, N, 21, 8, 3)+.03*soft(160, N, 22, 30, 12))[..., None]; y = t(160)[:, None]; C[:] *= (1-.13*np.clip(1-y/.12, 0, 1)-.16*np.clip((y-.93)/.07, 0, 1))[..., None]; R[:] = .9      # soft dirt at the foot, shade under the beam
    V = view("stone"); chips(V, 90, 31); C, H, R = V; x, y = grid(160, N); cut = np.array((0, 196, 420, 610, 826, 1024))
    for a, b in zip(cut, cut[1:]): m = slice(a, b); d = np.minimum(np.minimum(x[:, m]-a, b-x[:, m]), np.minimum(y[:, m]+20, 160-y[:, m])); C[:, m] *= (g.uniform(.88, 1.1)*(1-.65*np.clip(1-(d-1)/4, 0, 1)+.22*np.clip(1-np.abs(d-9)/4, 0, 1)))[..., None]; H[:, m] -= .4*np.clip(1-d/5, 0, 1)
    C[:40] *= (.80+.2*np.linspace(0, 1, 40))[:, None, None]
    x, y = grid(128, 128); r = np.hypot(x-64, y-64)/64; V = view("pics", 0); V[0][:] = NAVY*(1.05+.35*np.clip(1-np.abs(r-.88)/.1, 0, 1)*2-.55*np.clip(1-np.abs(r-.70)/.08, 0, 1)+.5*np.clip((.34-r)/.05, 0, 1)-.4*np.clip(1-np.abs(r-.38)/.06, 0, 1))[..., None]; V[1][:] = .5+.3*(r > .78)+.25*(r < .34); V[2][:] = .4      # plain tile end: a rim and a round knob
    for i, s in ((1, 41), (3, 47)):
        V = view("pics", i); chips(V, 17, s); d = np.minimum(np.minimum(x, 128-x), np.minimum(y+30, 128-y)); V[0][:] *= (1+.25*np.clip(1-np.abs(d-5)/5, 0, 1)-.25*np.clip(1-d/3, 0, 1))[..., None]
    V = view("pics", 2); wood(V, 51); d = np.minimum(np.minimum(x, 128-x), np.minimum(y, 128-y)); V[0][:] *= (1-.35*np.clip(1-d/4, 0, 1))[..., None]
    maps(SHEET, np.clip(col, 0, 1), hgt, P["materials"]["sheet"], rough=np.clip(rgh, 0, 1))
def S(strip, a, b, span=2): y, h = ROW[strip]; return (a/span, (y+1.5+min(max(b, 0), 1)*(h-3))/N)      # a: metres along the strip (span m across the sheet), b: 0..1 across it
def pic(name, a, b): i = PIC.index(name); return ((i*128+2+a*124)/N, (ROW["pics"][0]+2+b*124)/N)
kit.S = S; Q4 = ((0, 0), (1, 0), (1, 1), (0, 1))
def box(B, c, s, strip="wood", skip="", face=None, taper=1, span=2):
    """box round c, size s; the grain runs along the longer side of each face; face: a picture on all four sides; skip: faces left out (n s e w t b); taper: how wide the top is against the foot"""
    c, h = Vector(c), Vector(s)/2; q = lambda i, j, k: c+Vector((i*h.x*(taper if k > 0 else 1), j*h.y*(taper if k > 0 else 1), k*h.z)); B.n += 1; o = B.n*.377 % 2
    for k, p, n, L, H in (("s", (q(-1, -1, -1), q(1, -1, -1), q(1, -1, 1), q(-1, -1, 1)), -Y, s[0], s[2]), ("n", (q(1, 1, -1), q(-1, 1, -1), q(-1, 1, 1), q(1, 1, 1)), Y, s[0], s[2]), ("e", (q(1, -1, -1), q(1, 1, -1), q(1, 1, 1), q(1, -1, 1)), X, s[1], s[2]),
                          ("w", (q(-1, 1, -1), q(-1, -1, -1), q(-1, -1, 1), q(-1, 1, 1)), -X, s[1], s[2]), ("t", (q(-1, -1, 1), q(1, -1, 1), q(1, 1, 1), q(-1, 1, 1)), Z, s[0], s[1]), ("b", (q(-1, 1, -1), q(1, 1, -1), q(1, -1, -1), q(-1, -1, -1)), -Z, s[0], s[1])):
        if k in skip: continue
        if face: uv = [pic(face, a, b) for a, b in Q4]
        elif L >= H or strip != "wood": uv = [S(strip, o+a*L, b, span) for a, b in Q4]
        else: uv = [S(strip, o+b*H, a, span) for a, b in Q4]
        B.add(p, uv, n)
def roll(B, a, b, up, r, strip="roll", disc=True, run=(0, 1), seg=4, spread=145):
    """round roof tile from a (eave) to b; the sides sink into the roof; run: which part of the painted tile; disc: the round end at a"""
    a, b, up = Vector(a), Vector(b), Vector(up); d = (b-a).normalized(); w = d.cross(up).normalized(); up = w.cross(d); t = [radians(90-spread/2+spread*i/seg) for i in range(seg+1)]; o = [w*cos(k)*r+up*sin(k)*r for k in t]
    for i in range(seg): B.add([a+o[i], a+o[i+1], b+o[i+1], b+o[i]], [S(strip, x, y, 2) for x, y in ((run[0], i/seg), (run[0], (i+1)/seg), (run[1], (i+1)/seg), (run[1], i/seg))], o[i]+o[i+1])
    if disc:
        n = Vector((-d.x, -d.y, 0)).normalized(); w = Z.cross(n); R = r*1.10; B.add([a+n*.012+(w*cos(k)+Z*sin(k))*R for k in np.linspace(0, 2*pi, 9)[:-1]], [pic("disc", .5+.49*cos(k), .5+.49*sin(k)) for k in np.linspace(0, 2*pi, 9)[:-1]], n)
def section(B, L):
    z = lambda v: v+BURY; e = L/2; EY, EZ, TY, TZ = .80, z(1.99), .07, z(2.50)                              # eave and top of the roof slope
    for s in (-1, 1):
        box(B, (s*(e-.25), 0, z(.50)/2), (.50, .80, z(.50)), face="foot" if s < 0 else "foot2", skip="b", taper=.88)
        box(B, (s*(e-.19), 0, z(1.29)), (.38, .42, 1.66), skip="tb"); box(B, (s*(e-.21), 0, z(1.80)), (.42, 1.02, .22), face="grain"); box(B, (s*(e-.21), 0, z(1.99)), (.36, .72, .18), skip="b")
    I = L-.72; box(B, (0, 0, z(.38)/2), (I, .56, z(.38)), "stone", skip="bew", span=4); box(B, (0, 0, z(.45)), (I, .30, .16), "rail", skip="tbew", span=3); box(B, (0, 0, z(.61)), (I, .40, .18), skip="ew"); box(B, (0, 0, z(1.22)), (I, .26, 1.06), "plaster", skip="tbew", span=5); box(B, (0, 0, z(1.84)), (I, .40, .22), skip="tew")
    for s in (-1, 1):                                                  # roof: slope, eave edge, boards underneath, gable ends
        V_ = lambda x, y, h: Vector((x, s*y, h)); n = Vector((0, s*(TZ-EZ), EY-TY))
        B.add([V_(-e, EY, EZ), V_(e, EY, EZ), V_(e, TY, TZ), V_(-e, TY, TZ)], [S("pan", a, b, 1) for a, b in ((0, 0), (0, 1), (.62, 1), (.62, 0))], n); B.add([V_(-e, EY, EZ-.07), V_(e, EY, EZ-.07), V_(e, EY, EZ), V_(-e, EY, EZ)], [S("blue", a*L, b) for a, b in Q4], Y*s)
        B.add([V_(-e, EY, EZ-.07), V_(e, EY, EZ-.07), V_(e, EY-.05, EZ-.15), V_(-e, EY-.05, EZ-.15)], [S("wood", a*L, .8+.2*b) for a, b in Q4], Vector((0, s, -.3))); B.add([V_(-e, EY-.05, EZ-.15), V_(e, EY-.05, EZ-.15), V_(e, .18, z(2.07)), V_(-e, .18, z(2.07))], [S("wood", a*L, .1+.6*b) for a, b in Q4], -Z)
        for t in (-1, 1):
            B.add([V_(t*e, *p) for p in ((EY, EZ), (TY, TZ), (0, TZ), (0, z(2.07)), (.18, z(2.07)), (EY-.05, EZ-.15), (EY, EZ-.07))], [S("wood", a, b) for a, b in ((0, .8), (.9, .9), (.97, .9), (.97, .1), (.8, .1), (.05, .3), (0, .5))], X*t)
            B.beam(V_(t*(e-.05), EY+.02, EZ+.02), V_(t*(e-.05), TY, TZ+.03), (.10, .14), strip="blue", caps="0")
        for i in range(k := round(L/.3733)): x = -e+(i+.5)*L/k; roll(B, V_(x, EY+.03, EZ+.035), V_(x, TY, TZ+.03), n, .118, run=(i % 2, i % 2+1))
    box(B, (0, 0, z(2.55)), (L, .24, .14), "blue", skip="b"); roll(B, (-e, 0, z(2.66)), (e, 0, z(2.66)), Z, .125, "ridge", disc=False, run=(0, L*.72), seg=5, spread=200)
    for s in (-1, 1):                                                  # round ends of the ridge
        a = [2*pi*i/10 for i in range(10)]; q = lambda t, k: Vector((s*(e-t), cos(k)*.17, z(2.735)+sin(k)*.17)); B.add([q(0, k) for k in a], [pic("disc", .5+.49*cos(k), .5+.49*sin(k)) for k in a], X*s); B.add([q(.17, k) for k in a], [pic("disc", .5+.49*cos(k), .5+.49*sin(k)) for k in a], -X*s)
        for i in range(10): k, m = a[i], a[(i+1) % 10]; B.add([q(0, k), q(0, m), q(.17, m), q(.17, k)], [S("blue", x, y) for x, y in ((i*.1, 0), (i*.1+.1, 0), (i*.1+.1, 1), (i*.1, 1))], Vector((0, cos((k+a[i]+.63)/2), sin((k+a[i]+.63)/2))))
def pillar(B):
    z = lambda v: v+BURY; box(B, (0, 0, z(.62)/2), (1.04, 1.04, z(.62)), face="foot", skip="b", taper=.88); box(B, (0, 0, z(1.46)), (.58, .58, 1.72), skip="tb")
    for h, w, t in ((2.20, .96, .16), (2.34, 1.24, .14)): box(B, (0, 0, z(h)), (w, w, t))
    EH, EZ, TH, TZ = .96, z(2.46), .10, z(3.06)
    for k in range(4):
        n = Matrix.Rotation(k*pi/2, 3, 'Z')@-Y; r = Vector((-n.y, n.x, 0)); q = lambda t, h, zz: n*h+r*t+Z*zz; up = n*(TZ-EZ)+Z*(EH-TH)
        B.add([q(-EH, EH, EZ), q(EH, EH, EZ), q(TH, TH, TZ), q(-TH, TH, TZ)], [S("pan", a, b, 1) for a, b in ((0, 0), (0, 1), (.7, .55), (.7, .45))], up); B.add([q(-EH, EH, EZ-.08), q(EH, EH, EZ-.08), q(EH, EH, EZ), q(-EH, EH, EZ)], [S("blue", a*2, b) for a, b in Q4], n)
        B.add([q(-EH, EH, EZ-.08), q(EH, EH, EZ-.08), q(.60, .60, z(2.41)), q(-.60, .60, z(2.41))], [S("wood", a*2, b) for a, b in Q4], -Z)
        for t in (-.60, -.20, .20, .60): m = max(abs(t), .12); f = (EH-m)/(EH-TH); roll(B, q(t, EH+.03, EZ+.035), q(t, m, EZ+(TZ-EZ)*f+.03), up, .115, run=(t > 0, (t > 0)+f))
        c = n+r; roll(B, c*(EH+.01)+Z*(EZ+.04), c*TH+Z*(TZ+.04), up+Matrix.Rotation(pi/2, 3, 'Z')@Vector((up.x, up.y, 0))+Z*up.z, .12)
    B.rev([(.21, z(2.98)), (.21, z(3.12)), (.12, z(3.17)), (.17, z(3.26)), (.17, z(3.34)), (.03, z(3.46))], 10, strip="blue", cap1=True)
if __name__ == "__main__": wall_sheet(); B = Faces(); pillar(B) if VARIANT == 3 else section(B, (4.48, 2.24)[VARIANT-1]); part("Body", [B.obj("Body")])

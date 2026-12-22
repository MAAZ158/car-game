# Shared by Kiri_Torii and Kiri_Lamp_Torii: one painted 1024 px sheet (blue shingles, red wood with gold clouds, stone blocks, small pictures) and its uv helpers. Everything is drawn here; no photo is used.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriLamps"))
import kit
from kit import *
SHEET = "Kiri_Torii_Sheet.png"; N = 1024
ROW = {"shingle": (704, 320), "beam": (576, 128), "pillar": (448, 128), "blocks": (320, 128), "pics": (192, 128), "red": (128, 64), "teal": (72, 56), "gold": (24, 48), "moss": (0, 24)}   # first row from the bottom, height
PIC = ["tree", "swirl", "stud", "stone", "wave", "petal", "scales", "leaf"]       # 128 px squares in the row "pics"
RED, GOLD, STONE = np.array((.80, .115, .075)), np.array((.86, .58, .24)), np.array((.66, .60, .52)); DARKGOLD = np.array((.40, .20, .07))
def gate_sheet():
    col, hgt, rgh = np.ones((N, N, 4)), np.full((N, N), .5), np.full((N, N), .6); g = np.random.RandomState(5)
    def soft(h, w, seed, a=6, b=2, n=10):                             # smooth noise 0..1, periodic sideways
        r = np.random.RandomState(seed); u, y = np.meshgrid(np.arange(w)/w, np.arange(h)/h); s = sum(np.sin(2*pi*(r.randint(1, a+1)*u+r.uniform(-b, b)*y)+r.uniform(0, 6))/(1+i*.25) for i in range(n)); return (s-s.min())/np.ptp(s)
    def view(name, i=None): y, h = ROW[name]; x = slice(None) if i is None else slice(i*128, i*128+128); return col[y:y+h, x, :3], hgt[y:y+h, x], rgh[y:y+h, x]
    def stroke(V, pts, w, c=GOLD, edge=DARKGOLD, up=.3):              # painted line with a dark outline, raised in the normal map
        C, H, R = V; h, W = H.shape; p = np.array(pts, float); lo = np.maximum(np.floor(p.min(0)-w-3), 0).astype(int); hi = np.minimum(np.ceil(p.max(0)+w+4), (W, h)).astype(int)
        if (hi <= lo).any(): return
        X_, Y_ = np.meshgrid(np.arange(lo[0], hi[0])+.5, np.arange(lo[1], hi[1])+.5); d = np.full(X_.shape, 1e9); q = p if len(p) > 1 else np.vstack([p, p+.01])
        for a, b in zip(q, q[1:]): e = b-a; t = np.clip(((X_-a[0])*e[0]+(Y_-a[1])*e[1])/max(e@e, 1e-9), 0, 1); d = np.minimum(d, np.hypot(X_-a[0]-t*e[0], Y_-a[1]-t*e[1]))
        s = (slice(lo[1], hi[1]), slice(lo[0], hi[0])); o, i = np.clip(w+2-d, 0, 1), np.clip(w-d+.5, 0, 1); lit = (.86+.28*np.clip(1-d/w, 0, 1))[..., None]
        C[s] = C[s]*(1-o[..., None]*.75)+edge*o[..., None]*.75; C[s] = C[s]*(1-i[..., None])+np.array(c)*lit*i[..., None]; H[s] = np.maximum(H[s], .5+up*np.sqrt(np.clip(1-(d/(w+1))**2, 0, 1))); R[s] = R[s]*(1-i)+.42*i
    spiral = lambda x, y, r, turn=1, start=0, n=1.6: [(x+r*(1-.85*t)*cos(start+turn*2*pi*n*t), y+r*(1-.85*t)*sin(start+turn*2*pi*n*t)) for t in np.linspace(0, 1, 26)]
    arc = lambda x, y, r, a, b: [(x+r*cos(t), y+r*sin(t)) for t in np.linspace(a, b, 14)]
    def cloud(V, x, y, r, d=1, w=3.2):                                # curls with a trailing tail; d: which way the tail runs
        stroke(V, spiral(x, y, r, d, pi/2), w); stroke(V, spiral(x+d*r*1.75, y-r*.25, r*.72, -d, pi/2), w); stroke(V, arc(x+d*r*.9, y+r*.35, r*.8, pi*.1, pi*.9), w)
        stroke(V, [(x+d*r*(2.3+t*1.7), y-r*(.35+.3*sin(t*5))) for t in np.linspace(0, 1, 12)], w*.8); stroke(V, [(x-d*r*.6, y-r*1.05), (x+d*r*1.2, y-r*1.15), (x+d*r*2.6, y-r*1.0)], w*.7)
    def wood(V, k, c=RED):
        C, H, R = V; h, W = H.shape; s = soft(h, W, k, 5, 1.5); f = soft(h, W, k+1, 3, 14, 8); C[:] = c*(.90+.12*s+.10*f)[..., None]; C += np.array((.10, .06, .02))*np.clip(s*2.2-1.35, 0, 1)[..., None]; H[:] = .5+.05*f; R[:] = .48+.08*(1-s)      # brushed paint, a little orange where it catches the light
    # ---- shingles: 13 courses of uneven tiles, light to deep blue, a few mossy ones; the lower edge of every tile is lit, the joints are dark
    C, H, R = view("shingle"); h = H.shape[0]; rows = 13; T = np.array([(.18, .53, .63), (.25, .61, .69), (.13, .45, .57), (.36, .67, .72), (.10, .39, .50), (.20, .56, .60)]); yy = np.arange(h)
    for r in range(rows):
        a, b = round(r*h/rows), round((r+1)*h/rows); x = off = g.randint(0, 40); t = np.linspace(0, 1, b-a)[:, None]
        while x < off+N:
            w = g.randint(34, 92); w = w if off+N-x-w > 34 else off+N-x; ix = np.arange(x, x+w) % N; q = np.linspace(0, 1, w)[None]; c = (T[g.randint(6)]*.5+T.mean(0)*.5)*g.uniform(.90, 1.10); m = g.rand() < .025; c = np.array((.46, .47, .20)) if m else c; low = g.randint(0, 4)
            px = np.minimum(q, 1-q)*w; gap = np.clip(1-px/2.2, 0, 1); lit = np.clip(1-np.abs(t*(b-a)-3-low)/2.5, 0, 1); shade = np.clip((t-.80)*4, 0, 1); under = (t*(b-a) < low+.5)
            f = (.90+.10*np.sin(q*w*.35+r)*.4+.14*(1-t))*(1-.55*gap)*(1-.45*shade)*(1-.6*under)+.16*lit*(1-gap); C[a:b][:, ix] = c*f[..., None]; H[a:b][:, ix] = np.clip(.75-.45*t-.3*gap-.3*under, 0, 1); R[a:b][:, ix] = .5; x += w
    X_, Y_ = np.meshgrid(np.arange(N), yy); nz = soft(h, N, 31, 24, 12, 14)
    for x, y, a, b in ((150, 46, 66, 15), (415, 26, 58, 13), (640, 60, 40, 11), (880, 34, 72, 16), (300, 118, 20, 8), (760, 130, 22, 8)):      # moss
        d = np.hypot(((X_-x+N/2) % N-N/2)/a, (Y_-y)/b)+(nz-.5)*.7; k = np.clip((1-d)*5, 0, 1)[..., None]; C[:] = C*(1-k)+np.array((.47, .49, .15))*(.65+.6*nz[..., None])*k; R[:] = R+(.85-R)*k[..., 0]
    # ---- half a cross beam, middle of the gate at the left, gold end at the right (3.4 m = 1024 px)
    V = view("beam"); wood(V, 11); px = lambda m: m/3.4*N
    C, H, R = V; X_, Y_ = np.meshgrid(np.arange(N), np.arange(128)); tooth = px(3.02)+22*np.abs(((Y_/128*3) % 1)-.5)*2+26*np.abs(Y_/64-1); k = np.clip(X_-tooth, 0, 1)[..., None]; e = np.clip(1-np.abs(X_-tooth)/3, 0, 1)[..., None]
    C[:] = C*(1-k)+GOLD*(.9+.12*soft(128, N, 13))[..., None]*k; C[:] = C*(1-.8*e)+DARKGOLD*.8*e; H[:] = H+.2*k[..., 0]; R[:] = R+(.42-R)*k[..., 0]; stroke(V, spiral(px(3.24), 64, 17, 1, 0), 2.6, c=GOLD*.72)
    cloud(V, px(1.22), 70, 38, -1, 4.4); cloud(V, px(2.44), 70, 34, 1, 4.2)
    for y in (5, 123): stroke(V, [(0, y), (px(3.0), y)], 1.6, c=GOLD*.9)
    # ---- pillar: height along u (0 = foot, 4.9 m = 1024 px), half way round across it, front at the lower edge
    V = view("pillar"); wood(V, 21); up = lambda m: m/4.9*N
    for m, r, y, d in ((.36, 34, 40, 1), (.92, 26, 46, -1), (1.34, 17, 36, 1), (4.02, 20, 30, -1), (3.72, 13, 34, 1)): stroke(V, spiral(up(m), y, r, d, -pi/2), 3.8)      # curls climbing the pillar
    for a, b, y in ((.10, .52, 6), (.52, 1.02, 8), (1.0, 1.5, 6), (3.6, 4.15, 7)): stroke(V, [(up(a+(b-a)*t), y+16*sin(pi*t)) for t in np.linspace(0, 1, 14)], 3)
    for m in (.36, .9): stroke(V, spiral(up(m), 104, 20, -1, pi/2), 3.4)
    # ---- stone blocks: two courses, rounded edges, moss in the joints (2 m = 1024 px)
    def rock(V, k, c=STONE): C, H, R = V; s = soft(*H.shape, k, 7, 5, 14); f = g.rand(*H.shape); C[:] = c*(.86+.20*s+.07*f)[..., None]; H[:] = .55+.10*s+.04*f; R[:] = .85
    V = view("blocks"); rock(V, 41); C, H, R = V; mo = soft(128, N, 43, 14, 8, 12)
    for (a, b), cut in (((0, 66), (0, 210, 395, 640, 850, 1024)), ((66, 128), (0, 130, 330, 545, 720, 930, 1024))):
        for x0, x1 in zip(cut, cut[1:]):
            q, t = np.arange(x1-x0)[None]+.5, np.arange(b-a)[:, None]+.5; dx, dy = np.minimum(q, x1-x0-q), np.minimum(t, b-a-t); r = 14.; d = np.where((dx < r) & (dy < r), r-np.hypot(r-np.minimum(dx, r), r-np.minimum(dy, r)), np.minimum(dx, dy)); j = np.clip(1-(d-1)/6, 0, 1)
            C[a:b, x0:x1] *= (g.uniform(.86, 1.10)*(1-.62*j)*(1+.10*np.clip(1-np.abs(d-10)/5, 0, 1)))[..., None]; H[a:b, x0:x1] -= .4*j; k = (np.clip(1-d/11, 0, 1)*np.clip(mo[a:b, x0:x1]*3-1.5, 0, 1))[..., None]; C[a:b, x0:x1] = C[a:b, x0:x1]*(1-k)+np.array((.33, .38, .15))*k
    # ---- small pictures
    q, t = np.meshgrid((np.arange(128)+.5)/128, (np.arange(128)+.5)/128); V = view("pics", 0); V[0][:] = np.array((.16, .15, .08))+(.12*t)[..., None]      # an old tree on the name board, instead of writing
    for x, y, r in ((34, 84, 21), (62, 98, 23), (94, 86, 22), (24, 60, 14), (103, 60, 15), (64, 14, 30), (30, 12, 18), (100, 12, 18)):
        for i in range(7): a = g.uniform(0, 6.3); s = r*.45; stroke(V, [(x+s*cos(a), y+s*sin(a)*.8)], r*.5, c=np.array((.33, .47, .13))*g.uniform(.65, 1.25), edge=(.10, .15, .04), up=.2)
    for p, w in (([(64, 16), (60, 40), (66, 58), (62, 74)], 7), ([(64, 50), (44, 70), (30, 88)], 3.6), ([(64, 56), (84, 74), (98, 90)], 3.6), ([(62, 70), (56, 88), (60, 104)], 3), ([(64, 68), (74, 88), (72, 102)], 2.6), ([(61, 40), (42, 50), (26, 60)], 2.8), ([(65, 44), (86, 52), (102, 62)], 2.8), ([(62, 20), (46, 12)], 3.6), ([(66, 20), (82, 12)], 3.6)): stroke(V, p, w, c=(.80, .60, .36), edge=(.22, .12, .05))
    gold = lambda V, k: (V[0].__setitem__(slice(None), GOLD*(.88+.16*soft(*V[1].shape, k, 4, 3))[..., None]), V[2].__setitem__(slice(None), .42))
    V = view("pics", 1); gold(V, 51); stroke(V, spiral(64, 60, 40, 1, pi/2, 1.9), 6, c=GOLD*1.08); stroke(V, arc(64, 60, 55, -.3, pi*1.2), 4, c=GOLD*1.05)
    V = view("pics", 2); gold(V, 53); [stroke(V, [(x, y)], 11, c=GOLD*1.05) for x in (36, 92) for y in (36, 92)]; stroke(V, [(8, 8), (120, 8), (120, 120), (8, 120), (8, 8)], 3, c=GOLD*.95)      # plain studs
    V = view("pics", 3); rock(V, 55)
    V = view("pics", 4); rock(V, 57); [stroke(V, arc(x, 34, r, 0, pi), 5, c=c) for x in (46, 82) for r, c in ((30, GOLD), (20, (.16, .42, .50)), (10, GOLD))]; stroke(V, arc(64, 58, 26, 0, pi), 5); stroke(V, [(14, 32), (114, 32)], 4)
    V = view("pics", 5); V[0][:] = np.array((.96, .72, .76))-(np.clip(1-t*2.6, 0, 1)[..., None]*np.array((.10, .38, .28)))
    V = view("pics", 6); V[0][:] = (.30, .05, .03)                   # red fish scale tiles, for the lantern's gable
    for r in range(8, -2, -1):
        for i in range(-1, 8): stroke(V, [(i*18+(r % 2)*9, r*16+10)], 9, c=np.array((.86, .26, .18))*g.uniform(.88, 1.1), edge=(.35, .05, .03), up=.2)
    V = view("pics", 7); V[0][:] = np.array((.20, .34, .10))+(t[..., None]*np.array((.24, .24, .06))); V[2][:] = .8
    # ---- plain strips
    wood(view("red"), 61); V = view("gold"); gold(V, 63); V = view("moss"); V[0][:] = np.array((.36, .42, .15))*(.7+.5*soft(24, N, 65, 20, 2))[..., None]; V[2][:] = .85
    C, H, R = view("teal"); y = np.linspace(0, 1, 56)[:, None]; s = soft(56, N, 67, 6, 1.5); j = np.clip(1-np.abs((np.arange(N)/N*8) % 1-.5)*2/.05, 0, 1)[None]; C[:] = np.array((.115, .40, .48))*(.82+.22*s+.26*np.clip(1-np.abs(y-.72)/.2, 0, 1))[..., None]*(1-.35*j)[..., None]; H[:] = .6-.3*j; R[:] = .45
    maps(SHEET, np.clip(col, 0, 1), hgt, P["materials"]["sheet"], rough=np.clip(rgh, 0, 1))
def S(strip, a, b, span=2):                                            # a: metres along the strip (span m across the sheet), b: 0..1 across it
    y, h = ROW[strip]; return (a/span, (y+1.5+min(max(b, 0), 1)*(h-3))/N)
def pic(name, a, b): i = PIC.index(name); return ((i*128+2+a*124)/N, (ROW["pics"][0]+2+b*124)/N)
kit.S = S
def block(B, c, s, strip="red", front=None, skip="", back=None, taper=1):
    """box round c, size s; front/back: a picture on the -Y / +Y face; skip: faces left out (n s e w t b); taper: how wide the top is against the foot"""
    c, h = Vector(c), Vector(s)/2; q = lambda i, j, k: c+Vector((i*h.x*(taper if k > 0 else 1), j*h.y*(taper if k > 0 else 1), k*h.z)); o = c.x*.7+c.z*.4
    for k, pts, n, L, p in (("s", (q(-1, -1, -1), q(1, -1, -1), q(1, -1, 1), q(-1, -1, 1)), -Y, s[0], front), ("n", (q(1, 1, -1), q(-1, 1, -1), q(-1, 1, 1), q(1, 1, 1)), Y, s[0], back), ("e", (q(1, -1, -1), q(1, 1, -1), q(1, 1, 1), q(1, -1, 1)), X, s[1], None),
                            ("w", (q(-1, 1, -1), q(-1, -1, -1), q(-1, -1, 1), q(-1, 1, 1)), -X, s[1], None), ("t", (q(-1, -1, 1), q(1, -1, 1), q(1, 1, 1), q(-1, 1, 1)), Z, s[0], None), ("b", (q(-1, 1, -1), q(1, 1, -1), q(1, -1, -1), q(-1, -1, -1)), -Z, s[0], None)):
        if k not in skip: B.add(pts, [pic(p, a, b) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))] if p else [S(strip, a, b) for a, b in ((o, .08), (o+L, .08), (o+L, .92), (o, .92))], n)
def weld(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(o.data); bm.free(); return o

# Street clutter, one mesh and one surface for each thing (a pole has two: the shaft collides, the top doesn't). Metres, front = -Y, foot = 0.
import bpy, math, json, random
CELL = json.load(open('/home/claude/clutter/cells.json')); S = 2048; V = lambda *a: tuple(a)
class M:
    def __init__(s): s.v, s.f, s.u = [], [], []
    def uv(s, k, a=0, b=1, c=0, d=1): x, y, w, h = CELL[k]; e = 2; X = lambda t: (x + e + t * (w - 2 * e)) / S; Y = lambda t: 1 - (y + h - e - t * (h - 2 * e)) / S; return [(X(a), Y(c)), (X(b), Y(c)), (X(b), Y(d)), (X(a), Y(d))]
    def q(s, P, k, *r): i = len(s.v); s.v += P; s.f.append((i, i + 1, i + 2, i + 3)); s.u += s.uv(k, *r)
    def box(s, x0, x1, y0, y1, z0, z1, k, front=None, T=None):
        P = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]; P = [T(p) for p in P] if T else P
        for n, f in enumerate(((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0))): s.q([P[i] for i in f], front if front and n in (0, 2) else k)
    def tube(s, P, r, k, n=6, caps=False):  # along points
        R = []
        for i, p in enumerate(P):
            a, b = P[max(i - 1, 0)], P[min(i + 1, len(P) - 1)]; d = [b[j] - a[j] for j in range(3)]; L = math.sqrt(sum(t * t for t in d)); d = [t / L for t in d]; h = (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0); u = (d[1] * h[2] - d[2] * h[1], d[2] * h[0] - d[0] * h[2], d[0] * h[1] - d[1] * h[0]); l = math.sqrt(sum(t * t for t in u)); u = [t / l for t in u]; w = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]); rr = r[i] if isinstance(r, (list, tuple)) else r
            R.append([tuple(p[j] + rr * (math.cos(t) * u[j] + math.sin(t) * w[j]) for j in range(3)) for t in (2 * math.pi * m / n for m in range(n))])
        for i in range(len(P) - 1):
            for m in range(n): m2 = (m + 1) % n; s.q([R[i][m], R[i][m2], R[i + 1][m2], R[i + 1][m]], k, m / n, (m + 1) / n, i / (len(P) - 1), (i + 1) / (len(P) - 1))
        if caps: c = P[-1]; [s.q([R[-1][m], R[-1][(m + 1) % n], c, c], k, .4, .6, .4, .6) for m in range(0, n)]
    def ring(s, c, r, t, k, n=14):  # a wheel standing along x
        s.tube([(c[0] + r * math.cos(a), c[1], c[2] + r * math.sin(a)) for a in (2 * math.pi * i / n for i in range(n + 1))], t, k, 4)
    def add(s, o, dx=0, dy=0, dz=0, rot=0, sc=1): c, n = math.cos(rot), math.sin(rot); i = len(s.v); s.v += [((x * c - y * n) * sc + dx, (x * n + y * c) * sc + dy, z * sc + dz) for x, y, z in o.v]; s.f += [tuple(j + i for j in f) for f in o.f]; s.u += o.u
    def obj(s, name, mat): me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); l = me.uv_layers.new(name='UVMap'); [setattr(l.data[i], 'uv', u) for i, u in enumerate(s.u)]; me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
K = {}
def new(n): K[n] = M(); return K[n]
# ---- power poles: 11 m. Wires run along x
m = new('Pole_Shaft'); m.tube([(0, 0, 0), (0, 0, 11)], [.19, .12], 'concrete', 10); [m.box(sd * .15 - .02, sd * .15 + .14, -.02, .02, z, z + .03, 'steel') for i, z in enumerate([2.2 + .45 * j for j in range(16)]) for sd in ((1,) if i % 2 else (-1,)) if sd == 1]
def top(n, trafo, ad, seed):
    m = new(n); r = random.Random(seed)
    for z, far in ((10.2, -1.6), (9.3, -1.35)): m.box(-.05, .05, far, .15, z, z + .09, 'steel'); [m.tube([(0, y, z + .09), (0, y, z + .26)], [.05, .035], 'white', 6, True) for y in (far + .1, far * .68, far * .36, .05)]
    if trafo:
        m.box(-.04, .04, -1.15, 0, 7.72, 7.8, 'steel')
        for y in (-.42, -1.0): m.tube([(0, y, 7.8), (0, y, 8.75)], .25, 'silver', 12, True); m.tube([(0, y, 8.75), (.12, y, 8.9)], .04, 'white', 5)
    m.box(-.18, .18, -.42, -.16, 5.7, 6.35, 'silver'); m.box(-.14, .14, .16, .36, 5.2, 5.6, 'dark'); m.tube([(.16, .1, 0), (.15, .1, 7.5)], .035, 'silver', 5); m.tube([(-.12, .16, 2.6), (-.1, .14, 7.5)], .025, 'cable', 4)
    m.tube([(0, -.3, 7.45), (.4, -.3, 7.42), (.7, -.3, 7.45)], .09, 'cable', 6); m.tube([(.25 + .22 * math.cos(a / 10 * 2 * math.pi), -.2, 7.1 + .22 * math.sin(a / 10 * 2 * math.pi)) for a in range(11)], .03, 'cable', 4)
    m.box(-.22, .22, -.30, -.24, 1.75, 1.76, 'steel')
    if ad is not None: m.box(.22, .62, -.03, .03, 3.3, 4.5, 'steel', 'polead%d' % ad); m.box(.0, .24, -.02, .02, 3.45, 3.49, 'steel'); m.box(.0, .24, -.02, .02, 4.3, 4.34, 'steel')
    m.box(-.07, .07, -.215, -.20, 1.7, 2.3, 'steel', 'chome'); m.tube([(0, 0, .9), (0, 0, 1.45)], .195, 'yellow', 10)
    return m
top('Pole_Top_1', True, 0, 1); top('Pole_Top_2', False, 1, 2); m = top('Pole_Top_3', False, 2, 3); m.tube([(0, -.1, 6.1), (0, -.9, 6.4)], .035, 'steel', 6); m.box(-.11, .11, -1.45, -.85, 6.36, 6.48, 'silver'); m.q([(-.09, -1.42, 6.355), (-.09, -.88, 6.355), (.09, -.88, 6.355), (.09, -1.42, 6.355)], 'lampwarm')
# wires from x = 0 to x = 24, ends at their insulators, sag in the middle (stretched to the real span)
m = new('Wires'); r = random.Random(4)
for y, z, sg, t in [(-1.5, 10.46, .55, .014), (-1.09, 10.46, .5, .014), (-.58, 10.46, .6, .014), (.05, 10.46, .52, .014), (-1.25, 9.56, .7, .016), (-.92, 9.56, .62, .016), (-.49, 9.56, .68, .016), (-.25, 8.2, .8, .022), (-.3, 7.45, .9, .038), (-.42, 7.3, 1.05, .022)]: m.tube([(24 * i / 10, y, z - sg * 4 * (i / 10) * (1 - i / 10)) for i in range(11)], t, 'cable', 3)
m = new('Wires_House'); [m.tube([(10 * i / 6, y, 8.1 + dz * i / 6 - sg * 4 * (i / 6) * (1 - i / 6)) for i in range(7)], t, 'cable', 3) for y, dz, sg, t in ((0, -1.3, .35, .016), (.12, -1.9, .5, .02), (-.1, -1.0, .28, .012))]
# ---- bicycles
def bike(col, basket=True):
    m = M(); w = .33
    for x in (-.53, .53): m.ring((x, 0, w), w - .02, .022, 'rubber'); m.ring((x, 0, w), w - .05, .01, 'chrome', 12); [m.tube([(x - .3 * math.cos(a), 0, w - .3 * math.sin(a)), (x + .3 * math.cos(a), 0, w + .3 * math.sin(a))], .003, 'chrome', 3) for a in (.3, 1.35, 2.4)]; m.tube([(x + (w + .03) * math.cos(a), 0, w + (w + .03) * math.sin(a)) for a in (i * math.pi / 6 + .15 for i in range(6))], .025, col, 4)
    fr = [((-.53, 0, w), (-.12, 0, .28)), ((-.12, 0, .28), (-.27, 0, .84)), ((-.53, 0, w), (-.22, 0, .66)), ((-.12, 0, .28), (.36, 0, .78)), ((-.2, 0, .55), (.38, 0, .68)), ((.53, 0, w), (.34, 0, .98))]; [m.tube(list(p), .02, col, 5) for p in fr]; m.box(-.40, -.16, -.08, .08, .84, .90, 'rubber'); m.tube([(.20, -.27, 1.0), (.33, -.1, 1.02), (.33, .1, 1.02), (.20, .27, 1.0)], .014, 'chrome', 5); m.box(-.78, -.42, -.07, .07, .70, .72, 'chrome'); m.tube([(-.12, -.09, .28), (-.12, .09, .28)], .09, 'chrome', 8)
    if basket: [m.box(.40, .68, y, y + .012, .72, .94, 'dark') for y in (-.15, .14)]; [m.box(x, x + .012, -.15, .15, .72, .94, 'dark') for x in (.40, .67)]; m.box(.40, .68, -.15, .15, .72, .73, 'dark')
    m.tube([(-.30, .04, .3), (-.36, .16, .02)], .01, 'chrome', 4); return m
def row(n, cols, seed):
    m = new(n); r = random.Random(seed)
    for i, c in enumerate(cols): m.add(bike(c, r.random() < .75), dx=(i - (len(cols) - 1) / 2) * .52, dy=r.uniform(-.08, .08), rot=math.pi / 2 + r.uniform(-.12, .12))
row('Bikes_1', ['silver', 'dark', 'red'], 1); row('Bikes_2', ['cream', 'silver', 'green', 'silver', 'dark'], 2); m = new('Bikes_3'); m.add(bike('silver')); 
# ---- pavement things
m = new('Railing'); [(m.tube([(x - 1, 0, 0), (x - 1, 0, .72), (x - .9, 0, .82), (x + .9, 0, .82), (x + 1, 0, .72), (x + 1, 0, 0)], .038, 'steel', 6), m.tube([(x - 1, 0, .45), (x + 1, 0, .45)], .025, 'steel', 5)) for x in (-2.2, 0, 2.2)]
for i in range(6): m = new('Board_%d' % (i + 1)); a = .10; T = lambda p: p; m.box(-.30, .30, -.13, .13, .08, 1.08, 'dark'); m.q([(-.275, -.134, .12), (.275, -.134, .12), (.275, -.134, 1.04), (-.275, -.134, 1.04)], 'board%d' % i); m.q([(.275, .134, .12), (-.275, .134, .12), (-.275, .134, 1.04), (.275, .134, 1.04)], 'board%d' % i); [m.box(x - .05, x + .05, -.18, .18, 0, .08, 'rubber') for x in (-.24, .24)]; m.tube([(.2, .1, .05), (.5, .35, .012), (.45, .75, .012)], .009, 'cable', 4)
def lantern(m, x, y, z, k, h=.52, r=.20):
    n = 12; L = 7; P = [[(x + r * (.45 + .55 * math.sin(math.pi * (.12 + .76 * j / L)) ** .7) * math.sin(-2 * math.pi * i / n) * -1, y - r * (.45 + .55 * math.sin(math.pi * (.12 + .76 * j / L)) ** .7) * math.cos(2 * math.pi * i / n), z + h * j / L) for i in range(n + 1)] for j in range(L + 1)]
    for j in range(L): [m.q([P[j][i], P[j][i + 1], P[j + 1][i + 1], P[j + 1][i]], k, ((i / n) + .25) % 1, ((i / n) + .25) % 1 + 1 / n, j / L, (j + 1) / L) for i in range(n)]
    m.tube([(x, y, z + h), (x, y, z + h + .05)], r * .5, 'dark', 8, True); m.tube([(x, y, z + .0), (x, y, z - .04)], r * .5, 'dark', 8, True)
for i in range(4): m = new('Lantern_%d' % (i + 1)); lantern(m, 0, -.34, 2.15, 'lantern%d' % i); m.tube([(0, 0, 2.86), (0, -.36, 2.86)], .016, 'dark', 5); m.tube([(0, -.34, 2.72), (0, -.34, 2.86)], .006, 'dark', 4)
for i in range(2): m = new('Lanterns_Row_%d' % (i + 1)); [lantern(m, x, 0, -.50, 'lantern%d' % (i * 2), .42, .17) for x in (-4.2, -3, -1.8, -.6, .6, 1.8, 3, 4.2)]; m.tube([(-5.7, 0, .5), (-4.2, 0, .1), (-2, 0, .0), (2, 0, .0), (4.2, 0, .1), (5.7, 0, .5)], .01, 'cable', 4)
m = new('Crates'); r = random.Random(3)
for x, y, n, c in ((-.45, 0, 4, 'yellow'), (-.02, .02, 3, 'red'), (.42, -.02, 2, 'yellow')):
    for j in range(n): a = r.uniform(-.06, .06); z = j * .31; m.box(-.2, .2, -.17, .17, z + .005, z + .30, c, T=lambda p: (x + p[0] * math.cos(a) - p[1] * math.sin(a), y + p[0] * math.sin(a) + p[1] * math.cos(a), p[2])); m.box(-.11, .11, -.172, -.168, z + .17, z + .24, 'dark', T=lambda p: (x + p[0] * math.cos(a) - p[1] * math.sin(a), y + p[0] * math.sin(a) + p[1] * math.cos(a), p[2]))
[m.tube([(x, .02, 0), (x, .02, 1.0), (x, .02, 1.12), (x, .02, 1.22)], [.17, .17, .1, .06], 'silver', 10, True) for x in (.86, 1.24)]
def plant(m, x, y, sc, seed, kind):
    r = random.Random(seed); m.tube([(x, y, 0), (x, y, .30 * sc)], [.13 * sc, .17 * sc], ('pot', 'brown', 'white')[kind], 9, True)
    for i in range(16): a, t = r.uniform(0, 6.28), r.uniform(.25, 1.1); h = r.uniform(.25, .75) * sc; d = (math.cos(a), math.sin(a)); b = (x + d[0] * .05, y + d[1] * .05, .28 * sc); c = (x + d[0] * .22 * sc * t, y + d[1] * .22 * sc * t, .30 * sc + h * .7); e = (x + d[0] * .36 * sc * t, y + d[1] * .36 * sc * t, .30 * sc + h * .72); w = .055 * sc; n = (-d[1] * w, d[0] * w); L = lambda p, q: [(p[0] - n[0], p[1] - n[1], p[2]), (p[0] + n[0], p[1] + n[1], p[2]), (q[0] + n[0], q[1] + n[1], q[2]), (q[0] - n[0], q[1] - n[1], q[2])]; [m.q(Q, 'leaf', .1, .9, .1, .9) or m.q(Q[::-1], 'leaf', .1, .9, .1, .9) for Q in (L(b, c), L(c, e))]
m = new('Plants_1'); [plant(m, x, y, sc, i, i % 3) for i, (x, y, sc) in enumerate(((-.9, 0, 1), (-.45, .05, .7), (-.05, 0, 1.3), (.45, .04, .8), (.85, 0, 1.1)))]; m = new('Plants_2'); plant(m, 0, 0, 1.9, 9, 1); plant(m, .5, -.1, .8, 10, 0)
def blob(m, x, y, r_, h, k): m.tube([(x, y, 0), (x, y, h * .35), (x, y, h * .75), (x + .03, y, h)], [r_ * .85, r_, r_ * .7, .03], k, 8)
m = new('Bags'); [blob(m, x, y, r_, h, k) for x, y, r_, h, k in ((-.5, 0, .28, .55, 'bag'), (0, .06, .32, .62, 'bag'), (.5, -.03, .27, .5, 'bag'), (.25, -.3, .24, .42, 'bag'), (-.25, -.28, .25, .46, 'bag'))]; m.tube([(-.85, -.05, .0), (-.4, -.05, .52), (0, 0, .70), (.45, -.03, .56), (.9, -.05, .0)], [.05, .36, .40, .34, .05], 'net', 9); m.box(.9, 1.3, -.2, .2, 0, .32, 'card')
m = new('Bins'); 
for i, c in enumerate(('blue', 'green', 'silver')): x = -.55 + i * .55; m.box(x - .23, x + .23, -.24, .24, .03, .86, c); m.box(x - .25, x + .25, -.26, .26, .86, .95, 'dark'); m.tube([(x, -.245, .70), (x, -.262, .70)], .09, 'rubber', 10, True)
m = new('Cabinet'); m.box(-.55, .55, -.22, .22, .12, 1.45, 'silver', 'cabinet'); m.box(-.6, .6, -.27, .27, 0, .12, 'concrete'); m.box(-.58, .58, -.25, .25, 1.45, 1.5, 'silver')
for i in range(6): m = new('Flag_%d' % (i + 1)); m.tube([(-.32, 0, 0), (-.32, 0, 2.5)], .014, 'white', 5, True); m.tube([(-.34, 0, 2.38), (.30, 0, 2.38)], .01, 'white', 4); m.tube([(-.32, 0, 0), (-.32, 0, .12)], [.2, .16], 'blue', 9, True); C_ = [(-.29 + .6 * j / 4, .05 * math.sin(j * 1.3) * (1)) for j in range(5)]; [(m.q([(a[0], a[1], .62), (b[0], b[1], .62), (b[0], b[1] * .3, 2.37), (a[0], a[1] * .3, 2.37)], 'flag%d' % i, j / 4, (j + 1) / 4), m.q([(b[0], b[1] + .004, .62), (a[0], a[1] + .004, .62), (a[0], a[1] * .3 + .004, 2.37), (b[0], b[1] * .3 + .004, 2.37)], 'flag%d' % i, 1 - (j + 1) / 4, 1 - j / 4)) for j, (a, b) in enumerate(zip(C_, C_[1:]))]
m = new('Sign_NoParking'); m.tube([(0, 0, 0), (0, 0, 2.9)], .032, 'steel', 7, True); m.tube([(0, -.05, 2.5), (0, -.065, 2.5)], .30, 'steel', 18); n = 18; [m.v.extend([(0, -.066, 2.5), (.3 * math.sin(a), -.066, 2.5 + .3 * math.cos(a)), (.3 * math.sin(b), -.066, 2.5 + .3 * math.cos(b))][::-1]) or m.f.append((len(m.v) - 3, len(m.v) - 2, len(m.v) - 1)) or m.u.extend([((CELL['noparking'][0] + 96 + 94 * p) / S, 1 - (CELL['noparking'][1] + 96 - 94 * q_) / S) for p, q_ in ((math.sin(b), math.cos(b)), (math.sin(a), math.cos(a)), (0, 0))]) for a, b in ((2 * math.pi * i / n, 2 * math.pi * (i + 1) / n) for i in range(n))]
# ---- traffic signal: pole at the kerb, arm over the road to the driver's right, three lamps side by side (red is the one over the road's middle)
m = new('Signal_Shaft'); m.tube([(0, 0, 0), (0, 0, 6.6)], [.11, .09], 'steel', 9, True); m.box(-.16, .16, -.30, -.09, 1.1, 1.7, 'silver')
m = new('Signal_Arm'); m.tube([(0, 0, 5.2), (.9, 0, 5.75), (2.2, 0, 5.95), (4.6, 0, 6.0)], .05, 'steel', 7, True); m.box(3.2, 4.5, -.14, .06, 5.45, 5.9, 'silver'); [m.tube([(x, -.15, 5.675), (x, -.36, 5.69)], .165, 'dark', 12) for x in (3.43, 3.85, 4.27)]; [m.q([(x - .15, -.145, 5.525), (x + .15, -.145, 5.525), (x + .15, -.145, 5.825), (x - .15, -.145, 5.825)], 'off') for x in (3.43, 3.85, 4.27)]; m.box(-.05, .05, -.1, .1, 4.3, 4.6, 'silver'); m.box(.10, .42, -.14, .08, 2.6, 3.25, 'silver')
for n_, x, k in (('Signal_Green', 3.43, 'lgreen'), ('Signal_Amber', 3.85, 'lamber'), ('Signal_Red', 4.27, 'lred')): m = new(n_); m.q([(x - .15, -.155, 5.525), (x + .15, -.155, 5.525), (x + .15, -.155, 5.825), (x - .15, -.155, 5.825)], k)
COLLIDE = {'Pole_Shaft', 'Signal_Shaft'}
def material():
    m = bpy.data.materials.new('Clutter'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; P = N['Principled BSDF']
    def T(f, c=False): t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load('/home/claude/clutter/tex/' + f + '.png', check_existing=True); t.image.colorspace_settings.name = 'sRGB' if c else 'Non-Color'; return t
    c = T('Clutter', True); L.new(c.outputs[0], P.inputs['Base Color']); L.new(c.outputs[0], P.inputs['Emission Color']); L.new(T('Clutter_Rough').outputs[0], P.inputs['Roughness']); L.new(T('Clutter_Metal').outputs[0], P.inputs['Metallic']); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 1.6; L.new(T('Clutter_Glow').outputs[0], mu.inputs[0]); L.new(mu.outputs[0], P.inputs['Emission Strength']); return m

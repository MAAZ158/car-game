import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from quick import *
colours(silver=(176, 179, 184, "gloss"), door=(192, 195, 199, "gloss"), pink=(200, 22, 138, "gloss"), glass=(34, 38, 44, "gloss"), pane=(58, 64, 72, "gloss"), black=(30, 31, 34),
        under=(52, 54, 58, "metal"), wheel=(84, 78, 74, "metal"), roof=(150, 153, 158, "metal"), grille=(84, 87, 92, "slats"), seat=(96, 62, 44))
for f, t, m in (("screens.png", "Rail_Train_Screen.png", "screen"), ("livery.png", "Rail_Train_Art.png", "art")):      # drawn by art.py
    im = bpy.data.images.load(os.path.join(ROOT, f)); im.colorspace_settings.name = 'Non-Color'; px = np.array(im.pixels[:]).reshape(1024, 1024, 4)[..., :3]; maps(t, px, None, P["materials"][m])
    glow = np.ones((1024, 1024, 1)) if m == "screen" else .15+.85*np.clip(np.abs(px-np.array((182, 185, 190))/255).max(2, keepdims=True)/.12, 0, 1)      # the drawing glows, the silver only a little
    write_png(os.path.join(ROOT, "Build", t.replace(".png", "_Emissive.png")), glow)      # goes to Export/ with the rest
# Track along y, front at -y, rails at x -.53 and .53 as on Rail_Track, z 0 = top of the rails. A car is 16.0 m from coupling to coupling.
HW, R, FL, EV = 1.36, 7.72, .84, 3.02                                  # half width, rear wall, floor, where the roof starts to curve
END = VARIANT == 1; F = -7.02 if END else -R                           # the cab stands in front of -7.02
B = Piece("Body"); C = {k: [] for k in ("Art", "Screen", "Windows", "Lamps", "TailLamps", "Neon_A", "Neon_B", "Neon_C")}      # C: single faces (corners, uvs)
def card(k, q, uv=None): C[k].append((q, uv or [(.5, .5)]*len(q)))
def sb(c, s, y0, y1, z0, z1, d): B.box(c, (s*(HW-.02), y0, z0), (s*(HW+d), y1, z1))
def on(s, y0, y1, z0, z1, d): q = [(s*(HW+d), y, z) for y, z in ((y0, z0), (y1, z0), (y1, z1), (y0, z1))]; return q if s > 0 else [q[1], q[0], q[3], q[2]]      # seen from outside: left to right, bottom to top
def flat(c, s, y0, y1, z0, z1, d):
    """flat coloured patch on a side, d in front of the wall, held by one hidden triangle: 3 instead of 12 triangles"""
    y, x = divmod(NAMES[c], N//CELL); q = [Vector(p) for p in on(s, y0, y1, z0, z1, d)]; u = [((x+a)*CELL/N, (y+b)*CELL/N) for a, b in ((.3, .3), (.7, .3), (.7, .7), (.3, .7))]; k = len(B.v)
    m = Vector((s*(HW-.10), q[0].y, q[0].z)); B.v += q+[m, m+Vector((0, .004, 0))]; B.f += [[k, k+1, k+2, k+3], [k, k+4, k+5]]; B.uv += [u, u[:3]]
def pic(n):
    """uv of a screen: 0..3 the strips, "front", "square"; pixels from the upper left of screens.png"""
    x, y, w, h = {"front": (0, 620, 576, 132), "square": (600, 620, 392, 336), "03": (0, 780, 150, 90), "panel": (1, 601, 638, 155), "corner": (661, 601, 238, 156)}.get(n) or (0, n*152, 1020, 144); return [((x+a*w)/1024, 1-(y+(1-b)*h)/1024) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
def screen(s, y0, y1, z0, z1, n): flat("black", s, y0-.04, y1+.04, z0-.03, z1+.03, .018); card("Screen", on(s, y0, y1, z0, z1, .029), pic(n))
# ---- body with round roof edges
sec = [(-HW, FL), (HW, FL), (HW, EV), (HW-.12, 3.26), (HW-.38, 3.39), (-HW+.38, 3.39), (-HW+.12, 3.26), (-HW, EV)]; n = len(sec); loft = [tuple(range(n)), tuple(range(n, 2*n))]+[(i, (i+1) % n, (i+1) % n+n, i+n) for i in range(n)]
B.solid("silver", [(x, y, z) for y in (F, R) for x, z in sec], loft)
B.box("under", (-1.22, F+.1, .60), (1.22, R-.02, FL+.02))
for s in (1, -1):                                                      # artwork: the same picture on both sides, read from left to right
    lo, hi = sorted((s*F, s*R))
    for h, a, b in ((0, max(lo, -R), 0), (1, 0, hi)):
        q = on(s, *sorted((s*a, s*b)), FL+.005, EV, .008); u = [((t-(h-1)*R)/R*1022/1024+1/1024, 1-(300*h+1+(1-w)*288)/1024) for t, w in ((a, 0), (b, 0), (b, 1), (a, 1))]; card("Art", q, u)
def door(y):
    for s in (1, -1):
        for e in (-.62, .62): flat("black", s, y+e-.008, y+e+.008, FL+.02, 2.68, .020)
        flat("black", s, y-.012, y+.012, FL+.02, 2.68, .022)
        for e in (-.66, .66): card("Neon_C", on(s, y+e-.022, y+e+.022, FL+.03, 2.67, .024))      # light lines beside the door
        for a, b in ((y-.50, y-.12), (y+.12, y+.50)): flat("glass", s, a-.04, b+.04, 1.66, 2.58, .018); card("Windows", on(s, a, b, 1.70, 2.54, .027))
        card("Lamps", on(s, y-.10, y+.10, 2.72, 2.77, .022)); flat("black", s, y-.13, y+.13, 2.70, 2.79, .015)
def window(y0, y1, sign):
    for s, k in zip((1, -1), sign):
        flat("glass", s, y0-.05, y1+.05, 1.66, 2.62, .017); card("Windows", on(s, y0, y1, 1.71, 2.57, .025)); m = max(2, round((y1-y0)/.9))
        for i in range(1, m): t = y0+(y1-y0)*i/m; flat("glass", s, t-.02, t+.02, 1.70, 2.58, .032)
        flat("glass", s, y0, y1, 2.33, 2.36, .031); flat("seat", s, y0+.12, y1-.12, 1.70, 1.92, .029)
        t = (y0+y1)/2; screen(s, t-1.24, t+1.24, 2.70, 3.05-.005, k)
    # the screens stand above the windows, where the wall is still upright
for y in ((-4.2, 1.52, 6.5) if END else (-6.2, -2.1, 2.1, 6.2)): door(y)
for w in (((-3.1, .45, (1, 0)), (2.6, 5.5, (0, 2))) if END else ((-5.3, -3.0, (0, 1)), (-1.2, 1.2, (1, 3)), (3.0, 5.3, (3, 0)))): window(*w)
# ---- rear wall, gangway, coupling
for e in ((1,) if END else (1, -1)):
    B.box("black", (-.58, e*(R-.02), .90), (.58, e*7.99, 2.90)); B.box("under", (-.16, e*(R-.3), .56), (.16, e*8.0, .80)); B.box("pink", (-HW-.019, e*(R-.03), 1.30), (HW+.019, e*(R+.012), 1.53))
    for x in (-.95, .95):
        q = [(x-.13, 1.36), (x+.13, 1.36), (x+.13, 1.47), (x-.13, 1.47)]; q = q if e < 0 else q[::-1]
        if not END: card("TailLamps", [(a, e*(R+.021), z) for a, z in q])
# ---- bogies, boxes under the floor
for y in (-4.8, 4.8):
    B.box("under", (-.80, y-.35, .32), (.80, y+.35, .66))
    for s in (1, -1):
        B.prism("under", [(y-1.45, .34), (y+1.45, .34), (y+1.45, .56), (y+.5, .68), (y-.5, .68), (y-1.45, .56)], s*.80, s*.95, axis="x")
        for a in (-1, 1): B.cyl("wheel", (s*.46, y+a*.95, .43), (s*.60, y+a*.95, .43), .43, 12); B.box("black", (s*.93, y+a*.95-.14, .30), (s*1.02, y+a*.95+.14, .56))
    for a in (-1, 1): B.box("under", (-.82, y+a*.95-.06, .37), (.82, y+a*.95+.06, .49))
for s, y0, y1, z in ((1, -2.9, -1.2, .24), (1, -.9, 1.3, .30), (1, 1.6, 2.9, .26), (-1, -2.8, -.4, .28), (-1, .0, 1.2, .24), (-1, 1.5, 2.9, .30)): B.box("under", (s*.35, y0, z), (s*1.18, y1, .62))
# ---- roof units
def unit(c, y0, y1, x, h): B.solid(c, [(a*x*k, y, z) for z, k, p, q in ((3.36, 1, y0, y1), (h, .90, y0+.10, y1-.10)) for a, y in ((-1, p), (1, p), (1, q), (-1, q))], [(0, 1, 2, 3), (4, 5, 6, 7)]+[(i, (i+1) % 4, (i+1) % 4+4, i+4) for i in range(4)])
unit("roof", -2.0, 1.5, .85, 3.59); B.box("grille", (-.62, -1.6, 3.57), (.62, -.5, 3.60)); B.box("grille", (-.62, .0, 3.57), (.62, 1.1, 3.60)); unit("roof", 3.6, 5.0, .62, 3.50); unit("roof", -5.6, -4.2, .62, 3.50)

if END:                                                                # ---- cab: slanted front, a little narrower than the car
    K, Y0, Y1 = .90, -7.90, -7.30; fy = lambda z: Y0+(Y1-Y0)*max(0, z-1.45)/(3.30-1.45)
    up = [(-HW, 1.45), (HW, 1.45), (HW, EV), (HW-.12, 3.26), (HW-.38, 3.39), (-HW+.38, 3.39), (-HW+.12, 3.26), (-HW, EV)]; nz = lambda z: z-.10*max(0, z-2.6)/.79
    B.solid("silver", [(x, F+.01, z) for x, z in up]+[(x*K, fy(nz(z)), nz(z)) for x, z in up], loft)
    plan = [(-HW, F+.01), (-HW*K, Y0), (HW*K, Y0), (HW, F+.01)]; B.prism("silver", plan, FL, 1.46, axis="z")
    B.solid("silver", [(x, y, FL+.01) for x, y in plan]+[(x*.94, y+(.16 if y < -7.5 else 0), .30) for x, y in plan], [(0, 1, 2, 3), (4, 5, 6, 7)]+[(i, (i+1) % 4, (i+1) % 4+4, i+4) for i in range(4)])      # skirt
    B.box("black", (-1.0, Y0+.05, .80), (1.0, Y0-.012, .90)); B.box("black", (-.42, Y0-.01, .50), (.42, Y0+.3, .84)); B.box("under", (-.14, -8.0, .56), (.14, Y0+.2, .78))      # gap above the skirt, coupling
    B.box("black", (-1.1, F-.2, .95), (1.1, F+.2, 1.40))               # hidden, inside
    def slab(c, x0, x1, z0, z1, d):
        q = [Vector((x, fy(z), z)) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]; m = (q[1]-q[0]).cross(q[3]-q[0]).normalized(); B.solid(c, [p-m*.02 for p in q]+[p+m*d for p in q], [(0, 1, 2, 3), (4, 5, 6, 7)]+[(i, (i+1) % 4, (i+1) % 4+4, i+4) for i in range(4)]); return [p+m*(d+.009) for p in q]
    slab("glass", -1.14, 1.14, 1.60, 3.04, .010)
    for a, b in ((-1.06, -.44), (.44, 1.06)): slab("pane", a, b, 1.72, 2.66, .018)
    slab("pane", -.34, .34, 1.72, 2.62, .018)
    for x in (-.40, .40): slab("black", x-.012, x+.012, 1.62, 2.68, .024)
    card("Screen", slab("black", -.62, .62, 2.70, 2.985, .020), pic("front"))
    card("Art", [(x, Y0-.010, z) for x, z in ((-HW*K, .91), (HW*K, .91), (HW*K, 1.455), (-HW*K, 1.455))], pic("panel")); q = slab("pane", .84, 1.05, 1.74, 1.86, .020); card("Screen", q, pic("03"))
    for s in (1, -1):
        B.box("black", (s*.58, Y0-.024, 1.18), (s*1.17, Y0+.05, 1.44)); a, b = sorted((s*.80, s*1.13)); y = Y0-.033; card("Lamps", [(a, y, 1.23), (b, y, 1.23), (b, y, 1.39), (a, y, 1.39)])
        a, b = sorted((s*.62, s*.75)); card("TailLamps", [(a, y, 1.25), (b, y, 1.25), (b, y, 1.37), (a, y, 1.37)])
        o = Vector((s*.88, -.136, 0)).normalized()*.010; e0, e1 = Vector((s*HW, F+.01, 0))+o, Vector((s*HW*K, Y0, 0))+o; e0, e1 = (e1, e0) if s > 0 else (e0, e1)      # artwork round the corner of the cab
        card("Art", [e0+Vector((0, 0, FL+.005)), e1+Vector((0, 0, FL+.005)), e1+Vector((0, 0, 1.455)), e0+Vector((0, 0, 1.455))], pic("corner"))
        [flat("black", s, e-.008, e+.008, FL+.02, 2.62, .020) for e in (-6.72, -6.12)]; flat("glass", s, -6.60, -6.24, 1.62, 2.52, .018)                   # cab door
        screen(s, -5.98, -5.02, 1.72, 2.54, "square")
        q = Vector((s*.75, fy(1.70)-.03, 1.70)); B.bar("black", q, (s*.95, fy(2.30)-.03, 2.30), .02)                       # wipers
# ---- light lines: along the roof edge, along the foot of the walls (also seen from the street below), round the windscreen
for s in (1, -1):
    a, b = Vector((s*HW, 0, EV)), Vector((s*(HW-.12), 0, 3.26)); d, o = b-a, Vector((s*.24, 0, .12)).normalized()*.014; lo, hi = (F, R) if s > 0 else (R, F)
    q = [a+d*k+o+Vector((0, y, 0)) for k, y in ((.30, lo), (.30, hi), (.62, hi), (.62, lo))]; card("Neon_A", q)
    x = s*(HW+.022); y0, y1 = (F, R) if s > 0 else (R, F); card("Neon_B", [(x, y0, .755), (x, y1, .755), (x, y1, .83), (x, y0, .83)]); card("Neon_B", [(s*1.20, y1, .755), (x, y1, .755), (x, y0, .755), (s*1.20, y0, .755)])
    B.box("black", (s*1.20, F, .757), (s*(HW+.012), R, FL+.02))        # holder of the lower line
if END:
    for x0, x1, z0, z1 in ((-1.17, 1.17, 3.04, 3.075), (-1.17, 1.17, 1.555, 1.59), (-1.17, -1.135, 1.59, 3.04), (1.135, 1.17, 1.59, 3.04)): card("Neon_A", [Vector((x, fy(z)-.026, z)) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))])
    card("Neon_B", [(-HW*K, Y0-.014, .915), (HW*K, Y0-.014, .915), (HW*K, Y0-.014, .955), (-HW*K, Y0-.014, .955)])
def tie(k):
    """thin hidden triangles inside the body from every face of a part to one line, so the part is one piece"""
    o = [((p := Vector(q[0])), Vector((0, max(-6.6, min(7.3, p.y)), 1.7))) for q, _ in C[k]]
    for p, m in o: card(k, [p, m, m+Vector((0, 0, .004))], [(.999, .001)]*3)
    y = sorted({round(m.y, 4) for _, m in o}); card(k, [(0, y[0], 1.7), (0, y[-1], 1.7), (0, y[-1], 1.71)], [(.999, .001)]*3)
for k in C: tie(k)
finish(B)
for k, Q in C.items():
    vs, fs = [], []
    for q, _ in Q: fs.append(list(range(len(vs), len(vs)+len(q)))); vs += q
    o = mesh(k, vs, fs); o.data.uv_layers[0].data.foreach_set("uv", [c for _, u in Q for t in u for c in t]); part(k, [o]); bpy.data.objects[k].data.shade_flat()
bpy.data.objects["Body"].data.set_sharp_from_angle(angle=radians(32))

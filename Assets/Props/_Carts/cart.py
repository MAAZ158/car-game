# Shared by the Cart_* food carts: one 1024 px sheet for all of them (painted by cart_art.py, byte-identical in every prop; _Plain = without words) and the pieces they have in common. The two cart_art PNGs are not in git: run cart_art.py first (needs Pillow).
# Metres, customers at -Y. Every cart: Base (cabinet, the only solid part), Top (posts, roof, food), Light (glows). After Maaz's cart pictures.
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "_KiriLamps")]
import kit, bmesh, cart_art
from kit import *
from cart_art import STRIPS, FLAT, PIC, FY, FS
N = 1024; SHEET_C = "Cart_Sheet.png"; FL = list(FLAT)
def S(strip, a, b):
    if strip in FLAT: return ((FL.index(strip)+.5+.2*sin(a*9))*FS/N, 1-(FY+FS*.5)/N)
    y0, h = STRIPS[strip][:2]; return (a/2, 1-(y0+h-1.5-min(max(b, 0), 1)*(h-3))/N)      # a: metres along the strip, b: 0..1 across it
def pic(n, a, b): x, y, w, h = PIC[n]; return ((x+1.5+a*(w-3))/N, 1-(y+h-1.5-b*(h-3))/N)
kit.S = S; Q4 = ((0, 0), (1, 0), (1, 1), (0, 1)); UPRIGHT = ("planks", "tiles", "ribs", "canvas", "weave")
def sheet_c():
    for f, name in (("cart_art.png", SHEET_C), ("cart_art_plain.png", "Cart_Sheet_Plain.png")):
        im = bpy.data.images.load(os.path.join(HERE, f)); im.colorspace_settings.name = "Non-Color"; px = np.array(im.pixels[:]).reshape(N, N, 4); bpy.data.images.remove(im)
        if name != SHEET_C: write_png(os.path.join(TEX, name), px); continue
        hgt = px[..., :3].mean(2); rgh = np.full((N, N), .75); met = np.zeros((N, N)); hgt[:N-704] = .5
        for s, r, m in (("metal", .32, .85), ("iron", .5, .5), ("rubber", .85, 0)): y0, h = STRIPS[s][:2]; q = slice(N-y0-h, N-y0); rgh[q] = r; met[q] = m
        rgh[N-FY-FS:N-FY] = .5; maps(name, px, hgt, P["materials"]["sheet"], rough=rgh, metal=met)
F = {}                                                                 # part name: Faces
def on(name): return F.setdefault(name, Faces())

def bx(B, x0, x1, y0, y1, z0, z1, s="brown", skip="", face={}, taper=1):
    """box; skip: sides left out (w e s n b t); face: {side: picture}; taper: size of the top against the bottom"""
    cx, cy = (x0+x1)/2, (y0+y1)/2; q = lambda i, j, k: Vector((cx+(i*2-1)*(x1-x0)/2*(taper if k else 1), cy+(j*2-1)*(y1-y0)/2*(taper if k else 1), z1 if k else z0)); B.n += 1; o = B.n*.377 % 2
    for k, c, n, L, H in (("s", (q(0, 0, 0), q(1, 0, 0), q(1, 0, 1), q(0, 0, 1)), -Y, x1-x0, z1-z0), ("n", (q(1, 1, 0), q(0, 1, 0), q(0, 1, 1), q(1, 1, 1)), Y, x1-x0, z1-z0), ("e", (q(1, 0, 0), q(1, 1, 0), q(1, 1, 1), q(1, 0, 1)), X, y1-y0, z1-z0),
                          ("w", (q(0, 1, 0), q(0, 0, 0), q(0, 0, 1), q(0, 1, 1)), -X, y1-y0, z1-z0), ("t", (q(0, 0, 1), q(1, 0, 1), q(1, 1, 1), q(0, 1, 1)), Z, x1-x0, y1-y0), ("b", (q(0, 1, 0), q(1, 1, 0), q(1, 0, 0), q(0, 0, 0)), -Z, x1-x0, y1-y0)):
        if k not in skip: B.add(c, [pic(face[k], a, b) for a, b in Q4] if k in face else [S(s, o+a*L, b) for a, b in Q4] if L >= H or s in UPRIGHT else [S(s, o+b*H, a) for a, b in Q4], n)
def bm_(B, p, q, w, h=None, s="brown", caps="01"): B.beam(p, q, (w, h or w), strip=s, caps=caps)
def cyl(B, p, q, r, s, n=8, r1=None, caps="01"):
    """round bar from p to q"""
    p, q = Vector(p), Vector(q); d = (q-p); L = d.length; d.normalize(); a = d.orthogonal().normalized(); b = d.cross(a); r1 = r if r1 is None else r1; B.n += 1; o = B.n*.377 % 2
    C = [a*cos(2*pi*j/n)+b*sin(2*pi*j/n) for j in range(n)]; v = lambda j: abs(2*j/n-1)
    for j in range(n): k = (j+1) % n; B.add([p+C[j]*r, p+C[k]*r, q+C[k]*r1, q+C[j]*r1], [S(s, o, v(j)), S(s, o, v(j+1)), S(s, o+L, v(j+1)), S(s, o+L, v(j))], C[j]+C[k])
    for e, c, R, m in (("0", p, r, -d), ("1", q, r1, d)):
        if e in caps and R > 0: B.add([c+x*R for x in C], [S(s, o+.03*cos(j), .5+.3*sin(j)) for j in range(n)], m)
def turn(B, x, y, z, prof, s, n=8, cap0=False, cap1=True): B.rev([(r, z+h) for r, h in prof], n, c=(x, y), strip=s, cap0=cap0, cap1=cap1)
def ball(B, c, r, s, n=6, m=3, half=False):
    """ellipsoid with radii r; half: only its upper half"""
    c = Vector(c); r = Vector((r,)*3 if isinstance(r, (int, float)) else r); f0 = 0 if half else -pi/2; P_ = lambda i, j: c+Vector((r.x*cos(f0+(pi/2-f0)*j/m)*cos(2*pi*i/n), r.y*cos(f0+(pi/2-f0)*j/m)*sin(2*pi*i/n), r.z*sin(f0+(pi/2-f0)*j/m)))
    for i in range(n):
        for j in range(m):
            q = [P_(i, j), P_(i+1, j), P_(i+1, j+1), P_(i, j+1)]; q = q[:3] if j == m-1 else [q[0], q[2], q[3]] if j == 0 and not half else q; e = sum(q, Vector())/len(q)-c; B.add(q, [S(s, i/n, j/m)]*len(q), Vector((e.x/r.x**2, e.y/r.y**2, e.z/r.z**2)))
def two(B, pts, uvs, n, t=.008):
    """a thin sheet seen from both sides"""
    n = Vector(n).normalized(); pts = [Vector(p) for p in pts]; B.add([p+n*t/2 for p in pts], uvs, n); B.add([p-n*t/2 for p in pts], uvs, -n)
def cloth(B, x0, x1, y, z0, z1, face=None, s="navy", gap=.012, k=1):
    """k curtain panels side by side in the plane y"""
    w = (x1-x0)/k
    for i in range(k): a, b = x0+i*w+gap/2, x0+(i+1)*w-gap/2; d = .012*(-1)**i; two(B, [(a, y+d, z0), (b, y-d, z0), (b, y, z1), (a, y, z1)], [pic(face, u, v) for u, v in Q4] if face else [S(s, u*w, v) for u, v in Q4], -Y)
def wheel(B, c, R, w=.06, spokes=10, tyre=.045, ts="rubber", rs="metal", rim=.03, n=16, hub=.05, sp=.016, along=False):
    """spoked wheel, its axle along x; along: axle along y, for a cart that rolls sideways to its counter"""
    v0 = len(B.v); c = Vector(c); D = [Vector((0, cos(2*pi*j/n), sin(2*pi*j/n))) for j in range(n)]
    def band(r0, x0, r1, x1, s, nn):
        for j in range(n): k = (j+1) % n; m = (D[j]+D[k])/2; B.add([c+D[j]*r0+X*x0, c+D[k]*r0+X*x0, c+D[k]*r1+X*x1, c+D[j]*r1+X*x1], [S(s, a, b) for a, b in ((j*.1, .1), (j*.1+.1, .1), (j*.1+.1, .9), (j*.1, .9))], nn(m))
    h, a, b = w/2, R-tyre, R-tyre-rim; band(R, -h, R, h, ts, lambda m: m)
    for q in (-1, 1): band(R, q*h, a, q*h, ts, lambda m: X*q); band(a, q*h, b, q*h*.6, rs, lambda m: X*q-m*.3)
    band(b, -h*.6, b, h*.6, rs, lambda m: -m)
    for j in range(spokes): d = Vector((0, cos(2*pi*(j+.5)/spokes), sin(2*pi*(j+.5)/spokes))); B.beam(c+d*hub*.7, c+d*(b+.004), (sp, sp), strip=rs, caps="", up=X)
    cyl(B, c-X*(h+.015), c+X*(h+.015), hub, "iron" if rs != "metal" else "metal", 8)
    if along: aside(B, v0, c)
def aside(B, v0, c):
    """quarter turn about the upright line through c for everything added since corner v0"""
    for i in range(v0, len(B.v)): x, y, z = B.v[i]; B.v[i] = Vector((c[0]-(y-c[1]), c[1]+(x-c[0]), z))
def caster(B, x, y, z, r=.09): v0 = len(B.v); bm_(B, (x, y, r), (x, y, z), .05, .07, "metal", "1"); cyl(B, (x-.03, y, r), (x+.03, y, r), r, "rubber", 10); cyl(B, (x-.036, y, r), (x+.036, y, r), r*.5, "metal", 8); aside(B, v0, (x, y))
def awning(B, x0, x1, y0, z0, y1, z1, cols, k, drop=.12, m=4):
    """striped cloth from (y0, z0) at the cart to (y1, z1) with a round-ended flap under every stripe"""
    w = (x1-x0)/k; n = Vector((0, -(z0-z1), abs(y0-y1))) if y1 < y0 else Vector((0, z0-z1, abs(y0-y1))); f = -Y if y1 < y0 else Y
    for i in range(k):
        a, b, c = x0+i*w, x0+(i+1)*w, cols[i*len(cols)//k] if isinstance(cols[0], tuple) else cols[i % len(cols)]; c = c[i % len(c)] if isinstance(c, tuple) else c
        two(B, [(a, y1, z1), (b, y1, z1), (b, y0, z0), (a, y0, z0)], [S(c, 0, .5)]*4, n, .01); q = [(a, y1, z1+.004), (b, y1, z1+.004)]+[((a+b)/2+w/2*cos(pi*j/m), y1, z1-drop*.45-drop*.55*sin(pi*j/m)) for j in range(m+1)]; two(B, q, [S(c, 0, .5)]*len(q), f, .01)
def gable(B, x0, x1, y0, y1, z, ridge, s, under="light", t=.035, ends=None):
    """roof with its ridge along x: eaves at height z, ends closed with strip `ends`"""
    ym = (y0+y1)/2
    for a in (y0, y1):
        n = Vector((0, (a-ym)*(ridge-z)*0+(ridge-z)*(1 if a > ym else -1), abs(a-ym))).normalized(); q = [Vector(p) for p in ((x0, a, z), (x1, a, z), (x1, ym, ridge), (x0, ym, ridge))]; L = x1-x0
        B.add([p+Z*t for p in q], [S(s, u*L, v) for u, v in Q4], n); B.add(q, [S(under, u*L, v) for u, v in Q4], -n); B.add([q[0], q[1], q[1]+Z*t, q[0]+Z*t], [S("dark", u*L, v) for u, v in Q4], n*0+Y*(a-ym))
        for x, m in ((x0, -X), (x1, X)): i = 0 if x == x0 else 1; j = 3-i; B.add([q[i], q[j], q[j]+Z*t, q[i]+Z*t], [S("dark", u, v) for u, v in Q4], m)
    if ends:
        for x, m in ((x0+.05, -X), (x1-.05, X)): p = [(x, y0+.05, z+.01), (x, y1-.05, z+.01), (x, ym, ridge-.005)]; two(B, p, [S(ends, 0, .1), S(ends, y1-y0, .1), S(ends, (y1-y0)/2, .9)], m)
def bulbs(pts, r=.024, sag=.06, k=4):
    """string of k bulbs per span through pts: black wire on Top, glowing bulbs on Light"""
    T, L = on("Top"), on("Light"); prev = None
    for p, q in zip(pts, pts[1:]):
        p, q = Vector(p), Vector(q); w = [p.lerp(q, i/k)-Z*sag*4*(i/k)*(1-i/k) for i in range(k+1)]
        for a, b in zip(w, w[1:]): T.beam(a, b, (.01, .01), strip="black", caps="")
        for a in w[:-1]: ball(L, a-Z*(r+.002), (r, r, r*1.2), "white", 5, 2); prev and L.wire(prev, a-Z*.002); prev = a-Z*.002
def lantern(x, y, z, top, h=.4, r=.135, *wire, hoops=(1, 2, 3)):
    """glowing paper lantern (part Lantern) with black caps and hoops, body from z up, its cord up to `top`; wire: where its hidden sliver goes on from there"""
    T, L = on("Top"), on("Lantern"); pr = [(.5, 0), (.93, .2), (1, .5), (.93, .8), (.5, 1)]; turn(L, x, y, z, [(r*a, h*b) for a, b in pr], "red", 9, True)
    for a, b in [pr[i] for i in hoops]: turn(T, x, y, z, [(r*a+.004, h*b-.006), (r*a+.004, h*b+.006)], "black", 9, cap1=False); T.wire((x, y, z+h*b), (x+r*a+.004, y, z+h*b))
    for b in (-.03, h-.005): turn(T, x, y, z+b, [(r*.56, 0), (r*.56, .035)], "black", 7, True)
    bm_(T, (x, y, z), (x, y, top), .016, s="black", caps=""); L.wire((x, y, z+h-.01), (x, y, top), *wire)
def lamp(x, y, z, r=.11, top=None):
    """hanging shade lamp, its cord up to `top`; the glowing disc joins the part Light"""
    T, L = on("Top"), on("Light"); turn(T, x, y, z, [(r, 0), (r*.85, r*.45), (r*.3, r*.8)], "dark", 8); L.add([(x+r*.9*cos(j*pi/4), y+r*.9*sin(j*pi/4), z+.006) for j in range(8)], [(0, 0)]*8, -Z); T.beam((x, y, z+r*.75), (x, y, top or z+.4), (.012, .012), strip="black", caps="")

def tie(z, *pts):
    """dishes on the counter are pieces of Top without a neighbour: a hidden sliver 12 mm under the counter (height z) joins the ones at pts (x, y)"""
    T = on("Top"); q = [Vector((x, y, z-.012)) for x, y in pts]; T.wire(*q); [T.wire(p, p+Z*.016) for p in q]

# ---- food and dishes; z = the surface they stand on
def bottle(B, x, y, z, h=.26, r=.035, c="amber", cap="black", label="white"):
    for s, pr in ((c, [(r, 0), (r, h*.14)]), (label, [(r*1.03, h*.14), (r*1.03, h*.46)]), (c, [(r, h*.46), (r*.95, h*.55), (r*.42, h*.74), (r*.38, h*.9)]), (cap, [(r*.46, h*.9), (r*.46, h)])): turn(B, x, y, z, pr, s, 7, cap1=s == cap)
def cup(B, x, y, z, h=.085, r=.034, s="white", fill="tea"): turn(B, x, y, z, [(r*.82, 0), (r, h)], s, 7, cap1=False); B.add([(x+r*.97*cos(j*2*pi/7), y+r*.97*sin(j*2*pi/7), z+h*.9) for j in range(7)], [S(fill, 0, 0)]*7, Z)
def bowl(B, x, y, z, r=.075, h=.055, s="white", fill="orange", heap=.03, n=8): turn(B, x, y, z, [(r*.5, 0), (r*.85, h*.5), (r, h)], s, n, cap1=False); ball(B, (x, y, z+h*.8), (r*.95, r*.95, heap+h*.1), fill, n, 2, True)
def nigiri(B, x, y, z, top="salmon", l=.085, w=.04): bx(B, x-w/2, x+w/2, y-l/2, y+l/2, z, z+.024, "rice", "bt"); bx(B, x-w*.56, x+w*.56, y-l*.58, y+l*.58, z+.022, z+.044, top, "b", taper=.8)
def gunkan(B, x, y, z, top="yellow", r=.05, h=.05): turn(B, x, y, z, [(r, 0), (r, h)], "nori", 8, cap1=False); ball(B, (x, y, z+h*.85), (r*.96, r*.96, r*.7), top, 8, 2, True)
def board(B, x0, x1, y0, y1, z, s="light", h=.018): bx(B, x0, x1, y0, y1, z, z+h, s, "b"); return z+h
def pot(B, x, y, z, r=.17, h=.24, lid=True, s="metal"):
    turn(B, x, y, z, [(r, 0), (r, h)], s, 12, cap1=False)
    if lid: turn(B, x, y, z+h, [(r*1.04, 0), (r*1.04, .012), (r*.6, .035), (r*.14, .042)], s, 12, cap0=True); turn(B, x, y, z+h+.04, [(r*.12, 0), (r*.17, .035)], "black", 6)
    for q in (-1, 1): bx(B, *sorted((x+q*r*.97, x+q*(r+.05))), y-.05, y+.05, z+h*.7, z+h*.78, s)
def skewer(B, x, y, z, cols, h=.2, dx=.03, dy=0):
    p, q = Vector((x, y, z)), Vector((x+dx, y+dy, z+h)); B.beam(p, q, (.007, .007), strip="light", caps="1")
    for i, c in enumerate(cols): ball(B, p.lerp(q, .3+.24*i), (.03, .03, .026), c, 5, 2)
def steamer(B, x, y, z, k=2, r=.13, buns=True):
    for i in range(k): turn(B, x, y, z+i*.075, [(r, 0), (r, .056), (r*1.05, .075)], "bamboo", 9, cap1=i == k-1)
    for a in range(4 if buns else 0): ball(B, (x+r*.52*cos(a*pi/2+.5), y+r*.52*sin(a*pi/2+.5), z+k*.075-.004), (r*.36, r*.36, r*.36), "rice", 6, 2, True)
def hotdog(B, x, y, z, l=.15, sauce="yellow", ax=Y, k=1):
    ax = Vector(ax); sd = Vector((ax.y, -ax.x, 0)); c = Vector((x, y, z)); r = l*.16
    for q in (-1, 1): cyl(B, c+sd*r*.75*q-ax*l/2+Z*r, c+sd*r*.75*q+ax*l/2+Z*r, r, "bun", 6)
    cyl(B, c-ax*l*.58+Z*r*1.75, c+ax*l*.58+Z*r*1.75, r*.78, "sausage", 6); m = 6*k; w = [c+ax*(l*.5*(2*i/m-1))+sd*r*.4*(-1)**i+Z*(r*2.5) for i in range(m+1)]
    for a, b in zip(w, w[1:]): B.beam(a, b, (r*.3, r*.24), strip=sauce, caps="01")
def cone(B, x, y, z, h=.16, r=.04, cream=("lightpink",), swirl=3):
    turn(B, x, y, z, [(r*.12, 0), (r, h*.62)], "waffle", 8, cap0=True, cap1=False); c = cream[0]
    turn(B, x, y, z, [(r, h*.62)]+[(r*(1.12-.32*i)*(1 if j else .86), h*(.62+.2*i+.1*j)) for i in range(swirl) for j in (0, 1)]+[(0.004, h*(.66+.2*swirl))], c, 8, cap1=False)
def stool(k, x, y, w, d, h=.55, s="dark"):
    """bench on four spread legs, a part of its own (Seat_k), so it can become a real seat"""
    B = on("Seat_%d" % k); bx(B, x-w/2, x+w/2, y-d/2, y+d/2, h-.045, h, s)
    for i in (-1, 1):
        for j in (-1, 1): bm_(B, (x+i*(w/2-.02), y+j*(d/2+.02), 0), (x+i*(w/2-.09), y+j*(d/2-.05), h-.03), .045, s=s, caps="0")
    if w > d: [bm_(B, (x+i*(w/2-.045), y-d/2, h*.35), (x+i*(w/2-.045), y+d/2, h*.35), .03, s=s, caps="") for i in (-1, 1)]; bm_(B, (x-w/2+.04, y, h*.35), (x+w/2-.04, y, h*.35), .03, s=s, caps="")
    else: [bm_(B, (x-w/2, y+j*(d/2-.0), h*.35), (x+w/2, y+j*(d/2-.0), h*.35), .03, s=s, caps="") for j in (-1, 1)]; bm_(B, (x, y-d/2, h*.35), (x, y+d/2, h*.35), .03, s=s, caps="")

def done():
    """every part of prop.json from its faces: corners welded, round pieces smooth, box edges sharp"""
    sheet_c(); n = {}
    for name, f in F.items():
        o = f.obj(name); m = bmesh.new(); m.from_mesh(o.data); bmesh.ops.remove_doubles(m, verts=m.verts, dist=1e-4); m.to_mesh(o.data); m.free(); part(name, [o]); o.data.set_sharp_from_angle(angle=radians(62)); n[name] = sum(len(p.vertices)-2 for p in o.data.polygons)
    v = np.array([x.co for o in bpy.context.scene.objects if o.type == "MESH" for x in o.data.vertices]); print("BUILT natural %.3f x %.3f x %.3f m, %d triangles %s" % (*np.ptp(v, 0), sum(n.values()), n))

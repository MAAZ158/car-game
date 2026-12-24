import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from quick import *
PAINT = [(230, 40, 140), (30, 110, 220), (240, 185, 25), (140, 60, 190), (60, 170, 50), (245, 120, 20)]
colours(**{"c%d" % i: c+("gloss",) for i, c in enumerate(PAINT)}, dark=(48, 48, 52), silver=(190, 190, 196, "metal"), hole=(22, 18, 22), glass=(205, 220, 230, "gloss"))

def capsules():
    """our own window picture: shaded two-colour capsules behind glass, 256 x 256"""
    W = 256; y, x = np.mgrid[0:W, 0:W]+.5; c = np.zeros((W, W, 3))+np.array([.80, .86, .90]); rng = np.random.default_rng(7)
    pal = np.array([(.95, .3, .5), (.3, .6, 1), (1, .85, .2), (.65, .4, .95), (.4, .85, .4), (1, .55, .2), (.35, .9, .9)])
    for k in range(120):
        cx, cy, r = rng.uniform(0, W), rng.uniform(0, W*1.05), rng.uniform(15, 21); d = np.hypot(x-cx, y-cy); m = d < r
        top = pal[rng.integers(7)] if True else 0; bot = np.array([.95, .95, .97]); t = (y < cy)[..., None]
        shade = (1-.45*(d/r)**2)[..., None]; hi = np.clip(1-np.hypot(x-cx+r*.35, y-cy-r*.35)/(r*.35), 0, 1)[..., None]
        c[m] = (np.where(t, bot, top)*shade+hi*.6)[m]
    c[np.abs(x-W*.18) < 6] = c[np.abs(x-W*.18) < 6]*.6+.4                    # glass shine stripe
    maps("Shin_Capsule_Capsules.png", np.clip(c, 0, 1), None, P["materials"]["capsules"], rough=np.full((W, W), .2))
capsules()
B, C, L = Piece("Body"), Piece("Capsules"), Piece("Lamps")
def loft(p, colour, rings):
    """closed solid through rings of equal point count [(z, [(x, y), ...]), ...], bottom up"""
    n = len(rings[0][1]); v = [(x, y, z) for z, r in rings for x, y in r]
    f = [tuple(range(n))[::-1], tuple(range(n*(len(rings)-1), n*len(rings)))]
    f += [(k*n+j, k*n+(j+1) % n, (k+1)*n+(j+1) % n, (k+1)*n+j) for k in range(len(rings)-1) for j in range(n)]
    p.solid(colour, v, f)
def flat(p, colour, pts, y):
    """flat face just in front of a body, points counter-clockwise seen from the front (x, z)"""
    n0, f0 = len(p.v), len(p.f); p.v += [Vector((x, y, z)) for x, z in pts]; p.f.append(list(range(n0, n0+len(pts))))
    gy, gx = divmod(NAMES[colour], N//CELL); c = ((gx+.5)*CELL/N, (gy+.5)*CELL/N); p.uv.append([c]*len(pts)); p.solids.append((f0, f0+1))
def window(p, cx, u0):
    """curved capsule window, open at the back (inside the tall back) and at top and bottom (under the cap, on the body)"""
    r = [(-.13, .06), (-.13, -.17), (-.09, -.235), (.09, -.235), (.13, -.17), (.13, .06)]
    rings = [(.80, r), (1.10, [(x*1.06, .06+(y-.06)*1.07) for x, y in r]), (1.41, r)]
    s = [0]; [s.append(s[-1]+((r[j+1][0]-r[j][0])**2+(r[j+1][1]-r[j][1])**2)**.5) for j in range(5)]
    for k in range(2):
        (za, ra), (zb, rb) = rings[k], rings[k+1]
        for j in range(5):
            n0, f0 = len(p.v), len(p.f); p.v += [Vector((cx+a[0], a[1], z)) for a, z in ((ra[j], za), (ra[j+1], za), (rb[j+1], zb), (rb[j], zb))]
            p.f.append([n0, n0+1, n0+2, n0+3]); ua, ub = u0+s[j]/.6, u0+s[j+1]/.6
            p.uv.append([(ua, (za-.8)/.61), (ub, (za-.8)/.61), (ub, (zb-.8)/.61), (ua, (zb-.8)/.61)]); p.solids.append((f0, f0+1))
B.box("dark", (-.9, -.3, 0), (.9, .3, .09))                                # plinth
for i in range(6):
    cx, k = -.75+.3*i, "c%d" % i
    body = [(-.14, .28), (-.14, -.19), (-.10, -.25), (.10, -.25), (.14, -.19), (.14, .28)]
    loft(B, k, [(z, [(cx+x, y) for x, y in body]) for z in (.08, .81)])  # lower body, rounded front corners
    B.box(k, (cx-.135, .04, .79), (cx+.135, .275, 1.41))                  # tall back
    cap = [(-.145, .29), (-.145, -.17), (-.125, -.245), (-.07, -.275), (.07, -.275), (.125, -.245), (.145, -.17), (.145, .29)]
    loft(B, k, [(1.39, [(cx+x, y) for x, y in cap]), (1.60, [(cx+x*.85, .02+(y-.02)*.88) for x, y in cap])])   # rounded cap
    dc = [(cx+.03+.065*cos(2*pi*(j+.5)/6), .62+.065*sin(2*pi*(j+.5)/6)) for j in range(6)]
    flat(B, "silver", dc, -.257)                                          # turn dial
    flat(B, "dark", [(cx-.02, .605), (cx+.08, .605), (cx+.08, .635), (cx-.02, .635)], -.262)   # dial handle
    flat(B, "silver", [(cx-.10, .58), (cx-.06, .58), (cx-.06, .67), (cx-.10, .67)], -.256)    # coin slot
    flat(B, "hole", [(cx-.08, .17), (cx+.08, .17), (cx+.08, .40), (cx-.08, .40)], -.256)   # prize chute
    window(C, cx, .17*i)
L.box(None, (-.87, -.262, 1.375), (.87, -.248, 1.40))                     # warm strip under the cap fronts
finish(B, C, L)

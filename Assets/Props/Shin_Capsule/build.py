import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from quick import *
PAINT = [(230, 40, 140), (30, 110, 220), (240, 185, 25), (140, 60, 190), (60, 170, 50), (245, 120, 20)]
colours(**{"c%d" % i: c+("gloss",) for i, c in enumerate(PAINT)}, dark=(48, 48, 52), silver=(190, 190, 196, "metal"), hole=(22, 18, 22), glass=(205, 220, 230, "gloss"))

def capsules():
    """our own window picture: shaded two-colour capsules behind glass, 256 x 256"""
    W = 256; y, x = np.mgrid[0:W, 0:W]+.5; c = np.zeros((W, W, 3))+np.array([.80, .86, .90]); rng = np.random.default_rng(7)
    pal = np.array([(.95, .3, .5), (.3, .6, 1), (1, .85, .2), (.65, .4, .95), (.4, .85, .4), (1, .55, .2), (.35, .9, .9)])
    for k in range(70):
        cx, cy, r = rng.uniform(0, W), rng.uniform(0, W*1.05), rng.uniform(20, 28); d = np.hypot(x-cx, y-cy); m = d < r
        top = pal[rng.integers(7)] if True else 0; bot = np.array([.95, .95, .97]); t = (y < cy)[..., None]
        shade = (1-.45*(d/r)**2)[..., None]; hi = np.clip(1-np.hypot(x-cx+r*.35, y-cy-r*.35)/(r*.35), 0, 1)[..., None]
        c[m] = (np.where(t, bot, top)*shade+hi*.6)[m]
    c[np.abs(x-W*.18) < 6] = c[np.abs(x-W*.18) < 6]*.6+.4                    # glass shine stripe
    maps("Shin_Capsule_Capsules.png", np.clip(c, 0, 1), None, P["materials"]["capsules"], rough=np.full((W, W), .2))
capsules()

B, C, L = Piece("Body"), Piece("Capsules"), Piece("Lamps")
def quad(p, x0, x1, y, z0, z1, u=0):
    n0, f0 = len(p.v), len(p.f); p.v += [Vector(q) for q in ((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1))]; p.f.append([n0, n0+1, n0+2, n0+3])
    w = (x1-x0)/(z1-z0); p.uv.append([(u, 0), (u+w, 0), (u+w, 1), (u, 1)]); p.solids.append((f0, f0+1))      # square capsules: a strip of the picture
B.box("dark", (-.9, -.3, 0), (.9, .3, .09))                                # plinth
for i in range(6):
    cx, k = -.75+.3*i, "c%d" % i
    B.box(k, (cx-.14, -.25, .08), (cx+.14, .28, .81))                     # lower body
    B.box(k, (cx-.135, .04, .79), (cx+.135, .275, 1.41))                  # tall back
    B.box("glass", (cx-.13, -.24, .79), (cx+.13, .06, 1.41))              # window
    B.box(k, (cx-.145, -.27, 1.40), (cx+.145, .29, 1.60))                 # cap
    B.cyl("silver", (cx+.03, -.24, .62), (cx+.03, -.27, .62), .06, 8)     # turn dial
    B.box("hole", (cx-.075, -.258, .18), (cx+.075, -.24, .40))            # prize chute
    quad(C, cx-.12, cx+.12, -.241, .83, 1.38, .1*i)
L.box(None, (-.88, -.262, 1.37), (.88, -.25, 1.41))                       # warm strip under the caps
finish(B, C, L)

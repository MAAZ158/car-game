# Shared by the Street_*/build.py files: one 1024 px sheet (the same file for every model) with rows of material above and the signs of street_art.png below, and the pieces they have in common. Metres, front -Y.
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "_Beach"))
import beach, kit
from beach import *
N, RH = 1024, 48; SHEET = "Street_Sheet.png"; Q4 = ((0, 0), (1, 0), (1, 1), (0, 1))
COL = {"steel": (.60, .62, .64), "head": (.80, .81, .81), "brown": (.235, .17, .145), "green": (.075, .25, .17), "wood": (.66, .38, .19), "concrete": (.60, .60, .57), "stone": (.115, .12, .13), "dark": (.055, .057, .062), "white": (.90, .90, .87), "alu": (.70, .71, .72)}
PIC = {"name": (0, 0, 256, 96), "place": (0, 100, 420, 64), "stop": (440, 0, 240, 208), "sign": (700, 0, 176, 420), "button": (880, 0, 64, 96)}
def S(s, a, b): return (min(max(a/8, 0), 1)*.98+.01, 1-(list(COL).index(s)*RH+4+min(max(b, 0), 1)*(RH-8))/N)
beach.S = kit.S = S                                                    # the helpers take their pattern from this sheet
def pic(n, a, b): x, y, w, h = PIC[n]; return ((x+1+a*(w-2))/N, 1-(512+y+1+(1-b)*(h-2))/N)      # b: 0 bottom, 1 top
def load(f):
    im = bpy.data.images.load(os.path.join(HERE, f)); im.colorspace_settings.name = 'Non-Color'; a = np.array(im.pixels[:]).reshape(im.size[1], im.size[0], 4); bpy.data.images.remove(im); return a
def sheet():
    r = np.random.RandomState(8); px, hgt, rgh = np.ones((N, N, 4)), np.full((N, N), .5), np.full((N, N), .55); px[..., :3] = .5; px[:512] = load("street_art.png")
    for i, (s, c) in enumerate(COL.items()):
        q = slice(N-(i+1)*RH, N-i*RH); f = r.rand(RH, N); g = np.interp(np.arange(N), np.linspace(0, N, 60), r.rand(60))[None]; k = .95+.05*g+.03*f
        if s == "wood": y = np.arange(RH)[:, None]; k = .80+.16*(.5+.5*np.sin(y*1.3+3*g+2*np.sin(y*.35)))+.08*g; hgt[q] = .4+.2*k
        if s == "steel": k = .88+.14*g+.06*f                             # zinc
        if s == "concrete": k = .86+.10*g+.08*f; hgt[q] = .46+.03*f
        if s == "stone": k = .85+.25*f+1.1*(f > .965); hgt[q] = .48+.01*f    # speckles
        px[q, :, :3] = np.clip(np.array(c)*k[..., None], 0, 1); rgh[q] = {"stone": .3, "steel": .42, "alu": .38, "brown": .42, "green": .4, "wood": .65, "concrete": .85}.get(s, .5)
    maps(SHEET, px, hgt, {"normal": .35}, rough=rgh)
def face(F, c, u, v, w, h, n, name=None, uv=None, pts=None):
    """flat picture: centre c, u to the right, v up, w x h; pts: other outline, as (a, b) from 0 to 1"""
    c, u, v = Vector(c), Vector(u), Vector(v); p = pts or Q4; F.add([c+u*((a-.5)*w)+v*((b-.5)*h) for a, b in p], [pic(name, a, b) if name else uv(a, b) if uv else (0, 0) for a, b in p], n)
def disc(F, c, u, v, r, n, k=12, strip=None): c, u, v = Vector(c), Vector(u), Vector(v); F.add([c+u*(r*cos(2*pi*i/k))+v*(r*sin(2*pi*i/k)) for i in range(k)], [S(strip, .1+.05*cos(2*pi*i/k), .5+.3*sin(2*pi*i/k)) if strip else (0, 0) for i in range(k)], n)
def pole(F, c, r, z0, z1, strip, sides=10, cap=True): F.rev([(r, z0), (r, z1)], sides, c, strip, cap1=cap, uv=lambda a, z: S(strip, (z-z0)*.9+a*.4, .1+.8*a))
def prism(F, P, y0, y1, strip, back=True):
    """outline P [(x, z)] counter-clockwise from the front, between y0 (front) and y1"""
    m = sum((Vector((x, 0, z)) for x, z in P), Vector())/len(P); uv = lambda x, z: S(strip, .5+(x-m.x)*.5, .5+(z-m.z)*.8)
    F.add([(x, y0, z) for x, z in P], [uv(x, z) for x, z in P], -Y)
    if back: F.add([(x, y1, z) for x, z in P], [uv(x, z) for x, z in P], Y)
    for (a, b), (c, d) in zip(P, P[1:]+P[:1]): e = Vector((d-b, 0, a-c)); F.add([(a, y0, b), (c, y0, d), (c, y1, d), (a, y1, b)], [S(strip, i*.2, .2+.6*j) for i, j in Q4], e)
def bench(F, c, L=1.68, legs="concrete"):
    """wooden bench, seat to -Y: three seat boards, two back boards, metal arms; legs: concrete blocks or metal frames"""
    cx, cy, _ = c; h = .42; slope = Matrix.Rotation(radians(-12), 3, 'X')
    for i in range(4): slab(F, (cx, cy-.235+i*.13, h-.025), (L, .122, .05), "wood")
    for z in (.18, .335): slab(F, Vector((cx, cy+.24, h))+slope@Vector((0, 0, z)), (L, .04, .135), "wood", slope)
    for s in (-1, 1):
        x = cx+s*(L/2-.13)
        if legs == "concrete": slab(F, (x, cy-.04, (h-.05)/2), (.14, .46, h-.05), legs, skip="z")
        else:
            for y in (cy-.22, cy+.20): F.beam((x, y, 0), (x, y, h-.04), (.05, .05), strip=legs, caps="")
            F.beam((x, cy-.24, h-.07), (x, cy+.24, h-.07), (.05, .05), strip=legs)
        F.beam(Vector((x, cy+.265, h-.06)), Vector((x, cy+.265, h))+slope@Vector((0, 0, .38)), (.05, .025), strip="alu")
        P_ = [(x, cy-.19, h-.02), (x, cy-.19, h+.20), (x, cy+.27, h+.22)]; F.beam(P_[0], P_[1], (.05, .025), strip="alu", caps=""); F.beam(P_[1], P_[2], (.05, .025), strip="alu")

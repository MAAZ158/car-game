# Shared by the Deal_* build.py files (DEALERSHIP_INTERIOR.md): one 1024 px sheet, byte-identical for every model (fixed seeds, nothing from prop.json), with normal, roughness and metal maps.
# Locked once the first model is exported: only new textures of a model's own after that. No pictures in here.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Beach"))
import beach, kit
from beach import *
N, SHEET = 1024, "Deal_Sheet.png"; Q4 = ((0, 0), (1, 0), (1, 1), (0, 1))
# strips repeat sideways and take metres (across, up); cells take 0..1. name: x, y from the bottom left, width, height in px, metres across (None = cell)
CELL = {"marble": (0, 576, 1024, 448, 6.0), "white": (0, 320, 512, 256, None), "grey": (512, 320, 512, 256, None), "stone": (0, 192, 1024, 128, 6.0), "bronze": (0, 128, 1024, 64, 4.0),
        "steps": (0, 0, 192, 128, None), "teal": (192, 0, 192, 128, None), "fabric": (384, 0, 192, 128, None), "leather": (576, 0, 192, 128, None), "wood": (768, 0, 128, 128, None)}
FLAT = {"dark": (.045, .04, .036), "black": (.015, .015, .016), "cream": (.86, .80, .71), "taupe": (.62, .53, .44), "gold": (.70, .47, .20), "green": (.17, .30, .13), "petal": (.93, .88, .80), "rug": (.66, .60, .53),
        "stem": (.24, .15, .09), "clear": (.80, .87, .87), "grout": (.33, .28, .24), "pale": (.93, .92, .90), "rope": (.10, .075, .06), "pink": (.86, .62, .62), "teal_dark": (.04, .16, .16), "mid": (.5, .5, .5)}      # 4 x 4 swatches of 32 px, x from 896
METAL = {"bronze": .6, "gold": .6}
for i, k in enumerate(FLAT): CELL[k] = (896+i % 4*32, i//4*32, 32, 32, None)
def S(s, a, b):
    x, y, w, h, m = CELL[s]; b = min(max(b, 0), 1)
    return (a/m, (y+1.5+b*(h-3))/N) if m else ((x+1.5+min(max(a, 0), 1)*(w-3))/N, (y+1.5+b*(h-3))/N)
def M(s, a, b): return S(s, a, b/(CELL[s][4]*CELL[s][3]/N))              # strip uv with the height in metres too
beach.S = kit.S = S                                                    # the helpers take their pattern from this sheet
def soft(w, h, nu, nv, seed):
    """smooth noise 0..1, nu x nv patches, periodic both ways"""
    r = np.random.RandomState(seed).rand(nv, nu); y, x = np.mgrid[0:h, 0:w]; x, y = x*nu/w, y*nv/h; i, j = x.astype(int), y.astype(int); f, g = x-i, y-j; f, g = f*f*(3-2*f), g*g*(3-2*g)
    a = lambda dj, di: r[(j+dj) % nv, (i+di) % nu]; return (a(0, 0)*(1-f)+a(0, 1)*f)*(1-g)+(a(1, 0)*(1-f)+a(1, 1)*f)*g
def veins(w, h, k, seed, density=1.):
    """0..1 marble veins: broken diagonal lines, about k of them across, bent by noise that is too weak to close them into loops; even line width; periodic sideways"""
    q = max(1, round(k*h/w)); n = lambda f, s: soft(w, h, max(2, round(f*k)), max(2, round(f*k*h/w)), seed+s)-.5; y, x = np.mgrid[0:h, 0:w]; x, y = x/w, y/h; out = np.zeros((h, w))
    for a, b, s, wd, amt in ((k, -q, 0, 1.5, 1), (k, -2*q, 5, 1.0, .65), (2*k, q, 9, .8, .5), (2*k, -3*q, 13, .7, .4)):
        p = a*x+b*y+1.0*n(1, 1+s)+.55*n(2.5, 2+s)+.24*n(6, 3+s)+.10*n(15, 4+s)+s*.137; gy, gx = np.gradient(p); t = np.abs(p % 1-.5)/np.maximum(np.hypot(gx, gy), .4*a/w)      # distance to the line in px
        m = .6*soft(w, h, max(2, round(1.3*k)), max(2, round(1.3*q)), seed+20+s)+.4*soft(w, h, 4*k, 4*q, seed+30+s); g = np.clip((m-.47/density)*4.5, 0, 1)      # g: where the vein shows
        out = np.maximum(out, amt*g*(.85*np.exp(-(t/wd)**2)+.32*np.exp(-(t/(wd*6))**2)))
    return np.clip(out, 0, 1)
def sheet():
    r = np.random.RandomState(5); px, hgt, rgh, mtl = np.ones((N, N, 4)), np.full((N, N), .5), np.full((N, N), .5), np.zeros((N, N))
    def put(s, c, rough, h=.5): x, y, w, k, _ = CELL[s]; q = (slice(y, y+k), slice(x, x+w)); px[q][..., :3] = np.clip(c, 0, 1); rgh[q] = rough; hgt[q] = h; mtl[q] = METAL.get(s, 0)
    def rock(s, base, dark, k, seed, cloud, rough, density=1.):
        _, _, w, h, _ = CELL[s]; v = veins(w, h, k, seed, density)[..., None]; c = (.6*soft(w, h, 5, 3, seed+40)+.4*soft(w, h, 14, 8, seed+41))[..., None]; base = np.array(base)
        put(s, (base*(1-cloud*c)+(r.rand(h, w, 1)-.5)*.012)*(1-.8*v)+np.array(dark)*.8*v, rough)
    rock("marble", (.90, .845, .765), (.50, .44, .39), 5, 11, .10, .16); rock("white", (.92, .91, .89), (.50, .50, .51), 3, 61, .08, .20); rock("grey", (.60, .59, .58), (.33, .32, .32), 3, 91, .16, .35); rock("stone", (.80, .70, .59), (.66, .55, .45), 6, 131, .10, .45, .85)
    w, h = 1024, 64; g = np.repeat(r.rand(h, 32), 32, 1); g = .5*g+.5*r.rand(h, 1); put("bronze", np.array((.62, .465, .275))*(.88+.14*soft(w, h, 9, 2, 7)+.10*g)[..., None], .30+.08*g)      # brushed lengthwise
    y, x = np.mgrid[0:128, 0:192]; rib = (x % 8 < 3); put("steps", np.array((.12, .115, .11))*(1.25-.65*rib+.06*r.rand(128, 192))[..., None], .5, .5-.4*rib)
    weave = .5+.25*np.sin(2*pi*x/4)*np.sin(2*pi*y/4)+.25*r.rand(128, 192); cl = soft(192, 128, 6, 4, 9)
    for s, c in (("teal", (.13, .33, .32)), ("fabric", (.86, .83, .78))): put(s, np.array(c)*(.80+.22*weave+.10*cl)[..., None], .92, .4+.2*weave)
    put("leather", np.array((.52, .235, .095))*(.84+.16*cl+.10*r.rand(128, 192))[..., None], .5, .48+.04*r.rand(128, 192))
    gr = .5+.5*np.sin(x[:, :128]*.9+5*soft(128, 128, 3, 2, 3)); put("wood", np.array((.20, .115, .065))*(.75+.3*gr+.1*r.rand(128, 128))[..., None], .5, .45+.1*gr)
    for s, c in FLAT.items(): put(s, np.array(c), .3 if s == "gold" else .15 if s == "clear" else .7)
    maps(SHEET, px, hgt, {"normal": .35}, rough=rgh, metal=mtl)
def quad(F, pts, strip, n, u0=0., v0=0.):
    """flat piece pts = [lower left, lower right, upper right, upper left] with the pattern in metres: u along the first side, v along the last one"""
    p = [Vector(q) for q in pts]; e = (p[1]-p[0]).normalized(); f = (p[3]-p[0]).normalized(); F.add(p, [M(strip, u0+(q-p[0]).dot(e), v0+(q-p[0]).dot(f)) for q in p], n)
def block(F, a, b, strip, skip="", v0=0.):
    """box between the corners a and b, the pattern in metres along its longer sides; skip as in slab()"""
    a, b = Vector(a), Vector(b)
    for k in range(3):
        i, j = [q for q in range(3) if q != k]
        if b[i]-a[i] < b[j]-a[j]: i, j = j, i
        for sg, nm, at in ((-1, "xyz"[k], a), (1, "XYZ"[k], b)):
            if nm in skip: continue
            n = Vector(); n[k] = sg; o = a.copy(); o[k] = at[k]; e, f = Vector(), Vector(); e[i] = b[i]-a[i]; f[j] = b[j]-a[j]; quad(F, [o, o+e, o+e+f, o+f], strip, n, (k*1.7+(sg > 0)*2.3), v0+.31*k)

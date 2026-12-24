# Shared by the Beach_* build.py files: a small colour sheet (rows of plain, slightly worn colour, plus the striped lounger cloth) and its colour versions.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriLamps"))
from kit import *
import kit, bmesh
N, RH = 512, 24; ROWS = []                                             # sheet size, row height; rows run from the top down, the cloth fills the lowest 128 px
def S(s, a, b): i = ROWS.index(s); return (min(max(a/8, 0), 1)*.98+.01, 1-(i*RH+3+min(max(b, 0), 1)*(RH-6))/N)
kit.S = S
def cloth(a, b): return (.01+.98*a, (3+122*b)/N)                       # a across the lounger, b along it
def sheets(versions, wood=(), stripes=None):
    """versions: {file ending: {row: colour}}, the first one is the main sheet; wood: rows with boards; stripes: (row, row, row) slats, gaps, coloured band"""
    r = np.random.RandomState(4); ROWS[:] = list(next(iter(versions.values()))); shade, hgt = np.ones((N, N)), np.full((N, N), .5); own = {}
    for i, s in enumerate(ROWS):
        q = slice(N-(i+1)*RH, N-i*RH); e = np.minimum(np.arange(RH)+.5, RH-np.arange(RH)-.5)[:, None]; g = np.interp(np.arange(N), np.linspace(0, N, 40), r.rand(40))[None]
        shade[q] = .94+.07*g+.03*r.rand(RH, N)
        if s in wood: k = (np.arange(RH) % 8 < 1)[:, None]; shade[q] = shade[q]*(1-.35*k)*(.88+.16*r.rand(RH, 1)); hgt[q] -= .4*k
    v = np.arange(128)+.5; gap = (v % 9 < 2.2)[:, None]*np.ones((1, N)); band = ((np.abs(v-100) < 7) | (np.abs(v-30) < 4))[:, None]*np.ones((1, N))
    if stripes: shade[:128] = .93+.08*r.rand(128, 1); hgt[:128] -= .4*gap
    for tag, c in versions.items():
        px = np.ones((N, N, 4)); px[..., :3] = .5
        for i, s in enumerate(ROWS): px[N-(i+1)*RH:N-i*RH, :, :3] = c[s]
        if stripes: a, b, d = (np.array(c[s]) for s in stripes); px[:128, :, :3] = np.where(gap[..., None] > 0, b, np.where(band[..., None] > 0, d, a))
        px[..., :3] = np.clip(px[..., :3]*shade[..., None], 0, 1); name = PROP+tag+".png"
        if tag: write_png(os.path.join(TEX, name), px)
        else: maps(name, px, np.clip(hgt, 0, 1), {"normal": .5, "rough": .6})
def slab(F, c, s, strip, M=None, skip=""):
    """box: centre c, size s, turned by M; skip: faces to leave out (x X y Y z Z, small = minus side)"""
    c, h = Vector(c), [q/2 for q in s]; M = M or Matrix.Identity(3)
    for k in range(3):
        for sg, nm in ((-1, "xyz"[k]), (1, "XYZ"[k])):
            if nm in skip: continue
            i, j = [q for q in range(3) if q != k]
            if s[i] < s[j]: i, j = j, i                                # the pattern runs along the longer side
            q = []
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): v = [0, 0, 0]; v[k] = sg*h[k]; v[i] = a*h[i]; v[j] = b*h[j]; q.append(c+M@Vector(v))
            n = [0, 0, 0]; n[k] = sg; F.add(q, [S(strip, s[i]*a, b) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], M@Vector(n))
def weld(name, F): 
    o = F.obj(name); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(o.data); bm.free(); part(name, [o]); print("BUILT", name, sum(len(f)-2 for f in F.f))

# Flat walls for Shin_GlassTower and Shin_DiamondGlass: pieces are placed on a wall by u (right, seen from outside), z (up) and d (in front of it). Metres.
from tower import *
class Wall:
    def __init__(s, mid, n): s.m, s.n = Vector(mid), Vector(n).normalized(); s.r = Z.cross(s.n)
    def __call__(s, u, z, d=0): return s.m+s.r*u+s.n*d+Z*z
def square(h): return [Wall(n*h, n) for n in (-Y, X, Y, -X)]           # 0 front, 1 right, 2 back, 3 left
def quad(F, w, u0, u1, z0, z1, d=0, name=None, uv=(0, 0, 1, 1)):
    if uv[0] == 0 and uv[2] == 1 and len(spans(name, u0, u1)) > 1: return [quad(F, w, a, b, z0, z1, d, name, uv) for a, b in spans(name, u0, u1)][0]
    q = [w(u0, z0, d), w(u1, z0, d), w(u1, z1, d), w(u0, z1, d)]
    F.add(q, [cell(name, uv[0]+(uv[2]-uv[0])*a, uv[1]+(uv[3]-uv[1])*b) for a, b in Q4] if name else Q4, w.n); return q
def glow(F, *a): q = quad(F, *a); F.hub(q[0], q[0]+Z*.006)
def box(F, w, u0, u1, z0, z1, d0, d1, name="dark", skip="", front=None):
    """no back; skip: l r b t (left, right, bottom, top)"""
    quad(F, w, u0, u1, z0, z1, d1, front or name, (0, 0, 1, 1) if front else (0, 0, min(1, (u1-u0)/8), min(1, (z1-z0)/4)))
    for c, q, n in (("l", ((u0, z0, d0), (u0, z0, d1), (u0, z1, d1), (u0, z1, d0)), -w.r), ("r", ((u1, z0, d0), (u1, z0, d1), (u1, z1, d1), (u1, z1, d0)), w.r),
                    ("b", ((u0, z0, d0), (u1, z0, d0), (u1, z0, d1), (u0, z0, d1)), -Z), ("t", ((u0, z1, d0), (u1, z1, d0), (u1, z1, d1), (u0, z1, d1)), Z)):
        if c not in skip: F.add([w(*p) for p in q], [cell(name, a*.5, b*.1) for a, b in Q4], n)
def tube(F, w, u0, u1, z0, z1, d0, d1): box(F, w, u0, u1, z0, z1, d0, d1); p = w(u0, z0, d0); F.hub(p, p+Z*.006)
def ring(F, h, z0, z1, d0, d1, name="metal", top=True, bot=True):
    """mitred band round a square of half width h, from d0 to d1 in front of it"""
    for w in square(h):
        a, b = h+d0, h+d1; F.add([w(-b, z0, d1), w(b, z0, d1), w(b, z1, d1), w(-b, z1, d1)], [cell(name, i, j*.4) for i, j in Q4], w.n)
        for z, s, on in ((z0, -Z, bot), (z1, Z, top)):
            if on: F.add([w(-a, z, d0), w(a, z, d0), w(b, z, d1), w(-b, z, d1)], [cell(name, i, j*.1) for i, j in Q4], s)
def deck(F, h, z, up, hole=0):
    """roof floor at z inside a low wall that is up high; hole: half width of the storey standing on it"""
    if hole:
        for w in square(0): F.add([w(-hole, z, hole), w(hole, z, hole), w(h, z, h), w(-h, z, h)], [cell("roof", a, b*.25) for a, b in Q4], Z)
    else: F.add([(-h, -h, z), (h, -h, z), (h, h, z), (-h, h, z)], [cell("roof", *a) for a in Q4], Z)
    for w in square(h): F.add([w(-h, z), w(h, z), w(h, z+up), w(-h, z+up)], [cell("stone", a, b*.15) for a, b in Q4], -w.n)
def unit(F, x0, x1, y0, y1, z, h, top="metal"):
    c = [Vector(p) for p in ((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z))]; m = sum(c, Vector())/4
    for p, q in zip(c, c[1:]+c[:1]): F.add([p, q, q+Z*h, p+Z*h], [cell("metal", a*.5, b*.6) for a, b in Q4], (p+q)/2-m)
    F.add([p+Z*h for p in c], [cell(top, *a) for a in Q4], Z)

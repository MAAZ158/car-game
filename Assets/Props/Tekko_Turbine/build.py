# Tekko turbine hall after Maaz's picture: long power station hall, rust-red sheet walls between grey steel piers, tall lit factory windows,
# a big door in the middle of the front, gabled roof with a railing, three short stacks with red lamps, platforms and pipes at both ends.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Tekko"))
from tekko import *
tekko_sheet(); B, L = Plant("Body"), Plant("Lamps")
WX, WY = 25.0, 10.2; EAVE, PEAK, TOP = 17.5, 20.5, 26.0                # walls, foot and ridge of the roof, top of the red lamps
w = []
def wall(A, Bp, bays, door=None):
    """a wall from A to Bp (left to right seen from outside) in equal bays: lit low windows, tall windows, rust panels"""
    A, Bp = Vector((*A, 0)), Vector((*Bp, 0)); Lw = (Bp-A).length; d = (Bp-A)/Lw; at = lambda u: tuple((A+d*u)[:2])
    def P(c, u0, u1, z0, z1, **k): w.append(B.sheet(c, at(u0), at(u1), z0, z1, **k))
    s = Lw/bays
    for i in range(bays):
        u0, u1 = i*s, (i+1)*s; a, b = u0+s*.18, u1-s*.18
        P("sheet", u0, u1, 0, 1.0)
        if i == door:
            P("sheet", u0, a-.3, 1.0, 6.5); P("girder", a-.3, b+.3, 1.0, 6.5, v=(.2, .8)); P("sheet", b+.3, u1, 1.0, 6.5); P("rust", u0, u1, 6.5, 7.6); P("rust", u0, a, 7.6, 14.5); P("win", a, b, 7.6, 14.5); P("rust", b, u1, 7.6, 14.5)
        else:
            P("sheet", u0, a, 1.0, 3.0); P("win", a, b, 1.0, 3.0); P("sheet", b, u1, 1.0, 3.0); P("rust", u0, u1, 3.0, 4.5)
            P("rust", u0, a, 4.5, 14.5); P("win", a, b, 4.5, 14.5); P("rust", b, u1, 4.5, 14.5)
        P("rust", u0, u1, 14.5, EAVE)
    return [at(i*s) for i in range(bays+1)], d
fronts = [wall((-WX, -WY), (WX, -WY), 7, door=3), wall((WX, WY), (-WX, WY), 7), wall((WX, -WY), (WX, WY), 3), wall((-WX, WY), (-WX, -WY), 3)]
for A, Bp in (((WX, -WY), (WX, WY)), ((-WX, WY), (-WX, -WY))):            # gables
    m = ((A[0]+Bp[0])/2, (A[1]+Bp[1])/2); w.append(B.sheet("rust", A, m, EAVE, PEAK, top=(EAVE, PEAK))); w.append(B.sheet("rust", m, Bp, EAVE, PEAK, top=(PEAK, EAVE)))
w.append(B.slope("roofing", [(-WX-.2, -WY-.2, EAVE-.05), (WX+.2, -WY-.2, EAVE-.05), (WX+.2, 0, PEAK), (-WX-.2, 0, PEAK)]))
w.append(B.slope("roofing", [(WX+.2, WY+.2, EAVE-.05), (-WX-.2, WY+.2, EAVE-.05), (-WX-.2, 0, PEAK), (WX+.2, 0, PEAK)]))
B.skin(w)
# ---- steel piers with a lamp each, belt beam, cornice with a railing on the long sides
for pts, d in fronts:
    o = Vector((d.y, -d.x, 0))
    for p in pts:
        c = Vector((*p, 0))+o*.15; lo, hi = c-d*.35-o*.17, c+d*.35+o*.17; B.block("sheet", (min(lo.x, hi.x), min(lo.y, hi.y), 0), (max(lo.x, hi.x), max(lo.y, hi.y), EAVE+.4), "b")
        q = Vector((*p, 0))+o*.40; L.block(None, (q.x-.16-abs(o.x)*.06, q.y-.16-abs(o.y)*.06, 3.45), (q.x+.16+abs(o.x)*.06, q.y+.16+abs(o.y)*.06, 3.75), "")
for y in (-1, 1):
    B.block("girder", (-WX-.25, y*WY-.30, 3.0), (WX+.25, y*WY+.30, 3.25), "")                                   # belt beam
    B.block("girder", (-WX-.30, y*(WY+.30)-.20 if y < 0 else y*WY-.30, EAVE-.35), (WX+.30, y*WY+.30 if y < 0 else y*(WY+.30)+.20, EAVE+.30), "")   # cornice
    B.rail([(-WX, y*(WY+.12), EAVE+.30), (WX, y*(WY+.12), EAVE+.30)], 1.0, 3.6)
for x in (-WX, WX): B.block("girder", (x-.30, -WY-.30, 3.0), (x+.30, WY+.30, 3.25), "")
B.block("girder", (-4.0, -WY-.42, 6.5), (4.0, -WY+.05, 6.9), "")                                                # beam over the door
# ---- three stacks with red lamps
for x in (-12.0, 0.0, 12.0):
    B.cyl("iron", (x, 0, PEAK-1.0), (x, 0, 24.9), 1.0, 10); B.cyl("girder", (x, 0, 23.6), (x, 0, 24.0), 1.18, 10)
    B.block("iron", (x-.45, -.45, 24.85), (x+.45, .45, 25.15), ""); B.block("beacon", (x-.22, -.22, 25.13), (x+.22, .22, TOP), "b")
# ---- platforms, ladders and pipes at both ends
for s in (-1, 1):
    X = s*WX
    for y in (-6.2, -5.3): B.cyl("steelbare", (X+s*.65, y, 0), (X+s*.65, y, EAVE-.4), .32, 8); B.beam("girder", (X, y, EAVE-.8), (X+s*.75, y, EAVE-.8), .2)
    B.block("roofing", (min(X, X+s*1.5), 2.0, 9.4), (max(X, X+s*1.5), 7.0, 9.55), ""); B.rail([(X+s*1.45, 2.05, 9.55), (X+s*1.45, 6.95, 9.55)], 1.0, 2.5)
    for y in (2.6, 3.1): B.beam("ochre", (X+s*1.3, y, 0), (X+s*1.3, y, 9.56), .06)
    for z in (3.0, 6.0): B.beam("ochre", (X+s*1.3, 2.55, z), (X+s*1.3, 3.15, z), .05)
    B.post("ochre", X+s*1.1, 6.6, 9.53, 11.0, .08); L.block(None, (X+s*1.1-.13, 6.47, 10.97), (X+s*1.1+.13, 6.73, 11.2), "")     # lamp on a post
n = sum(len(f)-2 for p in (B, L) for f in p.f); assert n <= 3500, n
finish(B, L)

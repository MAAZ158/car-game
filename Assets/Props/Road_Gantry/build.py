import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from quick import *
colours(steel=(130, 134, 140, "metal"), concrete=(160, 158, 152), frame=(170, 172, 174, "metal"), green=(22, 92, 58))
P_, B, S = Piece("Posts"), Piece("Beam"), Piece("Sign")
V1 = VARIANT == 1
H = 7.5 if V1 else 7.0                        # top of the signs
zb, zt = H-1.45, H-.15                        # beam bottom and top chords
C, D = .12, .07                               # column and brace thickness

def tower(xc):
    P_.box("concrete", (xc-.45, -.38, 0), (xc+.45, .38, .6))
    cs = [(xc+a, b) for a in (-.25, .25) for b in (-.25, .25)]
    for x, y in cs: P_.box("steel", (x-C/2, y-C/2, .55), (x+C/2, y+C/2, H-.05))
    for z in (.6+.06, zb-.05, zt+.05):        # rings round the tower
        for y in (-.25, .25): P_.bar("steel", (xc-.25, y, z), (xc+.25, y, z), D)
        for x in (xc-.25, xc+.25): P_.bar("steel", (x, -.25, z), (x, .25, z), D)
    L = [.66, (zb-.05-.66)/3+.66, 2*(zb-.05-.66)/3+.66, zb-.05, zt+.05]
    for i in range(4):                        # zigzag braces on all four faces, up to the top ring
        a, b = (-.25, .25) if i % 2 else (.25, -.25)
        for y in (-.25, .25): P_.bar("steel", (xc+a, y, L[i]), (xc+b, y, L[i+1]), D)
        for x in (xc-.25, xc+.25): P_.bar("steel", (x, a, L[i]), (x, b, L[i+1]), D)

def beam(x0, x1, n):
    for y in (-.2, .2):
        for z in (zb, zt): B.box("steel", (x0, y-.06, z-.06), (x1, y+.06, z+.06))
    xs = [x0+(x1-x0)*k/n for k in range(n+1)]
    for k in range(n):
        a, b = (-.2, .2) if k % 2 else (.2, -.2)
        B.bar("steel", (xs[k], a, zb), (xs[k+1], b, zb), D)                       # underside, seen from the road
        B.bar("steel", (xs[k], .2, zb if k % 2 else zt), (xs[k+1], .2, zt if k % 2 else zb), D)   # back face

def sign(x0, x1):
    B.box("frame", (x0, -.36, zb), (x1, -.25, H))                                   # light frame behind the sign, bolted to the front chords
    S.box("green", (x0+.05, -.40, zb+.06), (x1-.05, -.35, H-.04))

if V1:
    for xc in (-8.8, 8.8): tower(xc)
    beam(-8.8, 8.8, 10)
    sign(-8.05, -.1); sign(.1, 8.05)
    way = [((-8.3, -.5, .05), (8.3, .5, zb-.2))]                                    # free passage under the beam
else:
    tower(-2.55)
    beam(-2.55, 3.0, 4)
    sign(-2.1, 3.0)
    way = [((-2.0, -.5, .05), (3.0, .5, zb-.2))]
n = sum(len(f)-2 for p in (P_, B, S) for f in p.f); assert n <= (1200 if V1 else 600), n
finish(P_, B, S, box=way)

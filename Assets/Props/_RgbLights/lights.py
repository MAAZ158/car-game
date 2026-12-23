# Shared by Tunnel_Panel, Tunnel_Lamp and Neon_Strip: plain-coloured lights after Maaz's two pictures, sizes in studs from the pictures (1 stud = 0.28 m).
# Front -Y, back against the wall. The glow is a part of its own without a texture, so one mesh takes every colour in COLOURS (NOTES.md lists them).
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriLamps"))
from kit import *
ST = .28
COLOURS = {"white": (255, 244, 225), "cool white": (225, 244, 255), "orange": (255, 150, 50), "pink": (255, 60, 150), "purple": (165, 70, 255), "blue": (50, 125, 255), "cyan": (60, 215, 255), "green": (70, 240, 95), "red": (255, 45, 45)}

def put(F, pts, n): F.add([Vector(p)*ST for p in pts], [(0, 0)]*len(pts), n)
def skin(F, rings, out=None):
    """closed rings of equal length joined by quads, facing away from the middle line of the two rings (or towards out)"""
    for A, B in zip(rings, rings[1:]):
        for i in range(len(A)):
            j = (i+1) % len(A); q = [A[i], A[j], B[j], B[i]]; q = [Vector(p) for p in q]; c = (sum(map(Vector, A), Vector())/len(A)+sum(map(Vector, B), Vector())/len(B))/2
            put(F, q, out or sum(q, Vector())/4-c)
def octagon(w, h, c, y, inset=0):
    """rectangle w x h round the origin with cut corners, at depth y"""
    x, z = w/2-inset, h/2-inset; c = max(c-inset*.6, .01); return [(x, y, -z+c), (x, y, z-c), (x-c, y, z), (-x+c, y, z), (-x, y, z-c), (-x, y, -z+c), (-x+c, y, -z), (x-c, y, -z)]
def box(F, x0, x1, y0, y1, z0, z1, skip=""):
    v = lambda a, b, c: ((x0, x1)[a], (y0, y1)[b], (z0, z1)[c])
    for k, q, n in (("x", [v(0, 0, 0), v(0, 1, 0), v(0, 1, 1), v(0, 0, 1)], -X), ("X", [v(1, 0, 0), v(1, 1, 0), v(1, 1, 1), v(1, 0, 1)], X), ("y", [v(0, 0, 0), v(1, 0, 0), v(1, 0, 1), v(0, 0, 1)], -Y),
                    ("Y", [v(0, 1, 0), v(1, 1, 0), v(1, 1, 1), v(0, 1, 1)], Y), ("z", [v(0, 0, 0), v(1, 0, 0), v(1, 1, 0), v(0, 1, 0)], -Z), ("Z", [v(0, 0, 1), v(1, 0, 1), v(1, 1, 1), v(0, 1, 1)], Z)):
        if k not in skip: put(F, q, n)
def face(B, G, w, h, c, front, back, rim):
    """frame with bevelled edges, a flat rim and the glowing pane set back in it"""
    o = lambda y, i: octagon(w, h, c, y, i); e = .05
    skin(B, [o(back, e), o(back-e, 0), o(front+e, 0), o(front, e)]); skin(B, [o(front, e), o(front, rim)], -Y); put(B, o(back, e), Y)
    a, b = o(front, rim), o(front+.07, rim+.02)
    for i in range(8): j = (i+1) % 8; q = [Vector(p) for p in (a[i], a[j], b[j], b[i])]; m = sum(q, Vector())/4; put(B, q, Vector((-m.x, -.01, -m.z)))
    put(G, b, -Y)
def done(**parts):
    for n, F in parts.items():
        o = part(n, [F.obj(n)]); v = np.array(F.v)/ST; print("BUILT", n, sum(len(f)-2 for f in F.f), v.min(0).round(2), v.max(0).round(2))

def panel():
    B, G = Faces(), Faces(); face(B, G, 4, 1, .12, -.25, .19, .14)
    for x in (-1.1, 1.1):                                              # four clips that hold it on the wall or the roof
        for s in (1, -1): a, b = sorted((s*.30, s*.60)); box(B, x-.13, x+.13, .19, .25, a, b); a, b = sorted((s*.49, s*.56)); box(B, x-.13, x+.13, -.02, .19, a, b, "Y"+("z" if s > 0 else "Z"))
    done(Body=B, Glow=G)
def lamp():
    B, G = Faces(), Faces(); face(B, G, 1.5, 1, .10, -.5, -.30, .13)
    o = lambda y, i: octagon(1.3, .84, .08, y, i); skin(B, [o(-.30, 0), o(.16, 0), o(.22, .06)]); put(B, o(.22, .06), Y)
    for s in (1, -1):
        a, b = sorted((s*.65, s*.71)); box(B, a, b, -.12, .44, -.13, .13); a, b = sorted((s*.71, s*.78)); box(B, a, b, -.09, .09, -.09, .09, "X" if s < 0 else "x")      # bracket arm, bolt
    box(B, -.71, .71, .44, .5, -.13, .13); done(Body=B, Glow=G)

# strip: cross-section (up, out from the wall), 0.5 x 0.25 studs: a dark channel at the back, the glowing cover in front with round edges
CHANNEL = [(-.25, .06), (-.25, 0), (.25, 0), (.25, .06)]; COVER = [(-.25, .06), (-.25, .17), (-.227, .227), (-.17, .25), (.17, .25), (.227, .227), (.25, .17), (.25, .06)]
def strip(v):
    B, G = Faces(), Faces()
    if v == 1: P = [((-2, 0, 0), -Y, Z), ((2, 0, 0), -Y, Z)]            # straight, 4 studs; may be stretched along x
    elif v == 2: P = [((-2, 0, 0), -Y, Z), ((0, 0, 0), -X-Y, Z), ((0, -2, 0), -X, Z)]      # inside corner of a room, 2 studs along each wall
    elif v == 3: P = [((-2, 0, 0), -Y, Z), ((0, 0, 0), X-Y, Z), ((0, 2, 0), X, Z)]         # outside corner of a building
    elif v == 4: P = [((2*cos(a), 0, 2*sin(a)), -Y, Vector((cos(a), 0, sin(a)))) for a in (pi/2*i/12 for i in range(13))]      # quarter circle flat on the wall, radius 2 to the middle
    else: P = [((-.5, 0, 0), -Y, Z), ((.42, 0, 0), -Y, Z)]             # end piece, 1 stud, closed on the right
    ring = lambda prof, f: [Vector(f[0])+f[2]*u+f[1]*d for u, d in prof]
    for F, prof in ((B, CHANNEL), (G, COVER)):
        R = [ring(prof, f) for f in P]
        for i, (a, b) in enumerate(zip(R, R[1:])):
            c = sum((ring([(0, .1)], f)[0] for f in P[i:i+2]), Vector())/2
            for k in range(len(prof)-1): q = [a[k], a[k+1], b[k+1], b[k]]; put(F, q, sum(q, Vector())/4-c)
        for e, o in ((0, 1), (-1, -2)):
            if v == 5 and e == -1: continue
            t = Vector(P[e][0])-Vector(P[o][0]); put(F, R[e], t)
    if v == 5: box(B, .42, .5, -.27, 0, -.27, .27)
    done(Back=B, Glow=G)

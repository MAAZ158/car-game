# Kiri_ParkingSign: blue parking sign with a white plate under it on two steel posts, after Maaz's close-up; same on both sides. The P is a flat glowing shape. The lowest BURY metres go into the ground.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriParking"))
from parking import *
W, D = .94, .08; LOW, MID, TOP = BURY+1.95, BURY+2.37, BURY+3.42
def letter(G, turn):
    """the letter P as one welded sheet: stem, two bars and a half ring"""
    c = (LOW+.42+TOP)/2; h, w, R = .40, .15, .25; x0, xm = -.27, .04; cz = c+h-R; M = Matrix.Rotation(turn, 3, 'Z'); p = lambda x, z: M@Vector((x, -D/2-.012, z)); n = M@-Y
    face = lambda *q: G.add([p(*k) for k in q], [(0, 0)]*len(q), n); r = R-w; xs = x0+w
    face((x0, c-h), (xs, c-h), (xs, cz-R), (x0, cz-R)); face((x0, cz-R), (xs, cz-R), (xs, cz-r), (x0, cz-r)); face((x0, cz-r), (xs, cz-r), (xs, cz+r), (x0, cz+r)); face((x0, cz+r), (xs, cz+r), (xs, cz+R), (x0, cz+R))
    for s in (-1, 1): a, b = sorted((cz+s*r, cz+s*R)); face((xs, a), (xm, a), (xm, b), (xs, b))
    t = [pi*i/10-pi/2 for i in range(11)]; k = lambda a, q: (xm+cos(a)*q, cz+sin(a)*q)
    for a, b in zip(t, t[1:]): face(k(a, r), k(a, R), k(b, R), k(b, r))
    return p(x0+.05, c)
if __name__ == "__main__":
    parking_sheet(); B, G = Faces(), Faces()
    box(B, (0, 0, (MID+TOP)/2), (W, D, TOP-MID), "galv", face={"s": "blue", "n": "blue"}, skip="b"); box(B, (0, 0, (LOW+MID)/2), (W, D, MID-LOW), "galv", face={"s": "plate", "n": "plate"}, skip="t")
    B.beam((.20, 0, 0), (.20, 0, LOW+.01), (.09, .09), strip="galv", caps="", up=Y); B.beam((W/2+.04, 0, 0), (W/2+.04, 0, TOP+.06), (.08, .08), strip="galv", caps="1", up=Y)      # one post under the sign, one beside it
    for x, w in ((.20, .20), (W/2+.04, .18)): box(B, (x, 0, BURY+.01), (w, .18, .03), "galv", skip="b")
    a, b = letter(G, 0), letter(G, pi); G.wire(a, b)
    part("Body", [B.obj("Body")]); o = part("Letter", [G.obj("Letter")]); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(o.data); bm.free()

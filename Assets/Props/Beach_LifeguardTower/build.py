# Lifeguard tower after Maaz's picture: raised deck on four posts, railing, ladder in front, two life rings, slanting roof, two lamps under it. One mesh, colours are versions of the sheet. Metres, ladder to -Y.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Beach"))
from beach import *
W_, RED, DK = (.90, .90, .87), (.86, .16, .07), (.07, .07, .075)
row = lambda paint, edge, roof: {"paint": paint, "edge": edge, "roof": roof, "ring": RED, "band": (.95, .94, .90), "dark": DK}
sheets({"": row(W_, W_, (.50, .40, .28)), "_Red": row(W_, (.80, .10, .08), (.80, .10, .08)), "_Blue": row(W_, (.10, .52, .70), (.10, .52, .70)), "_Yellow": row((.96, .78, .24), W_, (.93, .92, .88))}, wood=("roof",))
B, L = Faces(), Faces(); D, R, FL = 1.30, 1.05, 2.10                   # half deck, posts, top of the deck
roof = lambda y: 4.42-.13*y                                            # underside of the roof, higher in front
for x in (-R, R):
    for y in (-R, R): B.beam((x, y, 0), (x, y, roof(y)+.03), (.13, .13), strip="paint", caps="")
for s in (-1, 1):                                                      # crossed braces under the deck
    for a, b in ((-R, R), (R, -R)):
        B.beam((a, s*R, .55), (b, s*R, FL-.2), (.07, .07), strip="paint", caps="") if s > 0 else None; B.beam((s*R, a, .55), (s*R, b, FL-.2), (.07, .07), strip="paint", caps="")
slab(B, (0, 0, FL-.07), (2*D, 2*D, .14), "paint")
# railing: open where the ladder comes up
def rail(p, q, n):
    p, q = Vector(p), Vector(q); B.beam(p+Z*1.0, q+Z*1.0, (.09, .07), strip="edge"); B.beam(p+Z*.16, q+Z*.16, (.05, .05), strip="paint", caps="")
    for i in range(n+1): a = p.lerp(q, i/n); e = i in (0, n); B.beam(a-Z*.02, a+Z*(.98), (.08, .08) if e else (.05, .035), strip="paint", caps="")
k = D-.06; G0, G1 = -k, -.30                                           # gap in the front railing, on the left like in the picture
rail((k, -k, FL), (k, k, FL), 8); rail((k, k, FL), (-k, k, FL), 8); rail((-k, k, FL), (-k, -k, FL), 8); rail((G1+.02, -k, FL), (k, -k, FL), 5)
# ladder
x0, x1 = G0+.02, G1-.05; foot, head = Vector((0, -2.35, 0)), Vector((0, -D+.02, FL-.02)); d = head-foot
for x in (x0, x1): B.beam((x, foot.y, .0), (x, head.y, head.z), (.06, .15), strip="paint", caps="0")
for i in range(1, 8): c = foot+d*(i/8); slab(B, ((x0+x1)/2, c.y, c.z), (x1-x0-.05, .17, .045), "paint", skip="xX")
# life rings on the railing, white bands
def ring(c, n, r=.30, t=.075, m=12, s=5):
    c, n = Vector(c), Vector(n); u = Z.cross(n); P_ = lambda i, j: c+(u*cos(2*pi*i/m)+Z*sin(2*pi*i/m))*(r+t*cos(2*pi*j/s))+n*(t*sin(2*pi*j/s))
    B.beam(c+Z*r, c-n*.10+Z*(FL+.99-c.z), (.05, .02), strip="band", caps="")      # strap to the handrail
    for i in range(m):
        for j in range(s): q = [P_(i, j), P_(i+1, j), P_(i+1, j+1), P_(i, j+1)]; B.add(q, [S("band" if i % 3 == 0 else "ring", a*.2, b) for a, b in ((0, .3), (1, .3), (1, .7), (0, .7))], sum(q, Vector())/4-(c+(u*cos(2*pi*(i+.5)/m)+Z*sin(2*pi*(i+.5)/m))*r))
ring((.55, -k-.10, FL+.62), -Y); ring((k+.10, .15, FL+.62), X)
# roof: board edge, wooden boards on top, two lamps under it
a = np.arctan(.13); M = Matrix.Rotation(-a, 3, 'X'); O = 1.62; c = Vector((0, 0, roof(0))); slab(B, c+M@Vector((0, 0, .10)), (2*O, 2*O, .20), "edge", M, skip="Z"); slab(B, c+M@Vector((0, 0, .215)), (2*O+.08, 2*O+.08, .07), "roof", M)
for x in (-.62, .62):
    p = Vector((x, -.75, roof(-.75))); slab(B, p-Z*.09, (.16, .16, .20), "dark", skip="Z"); q = [p+Vector((i*.06, j*.06, -.196)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; L.add(q, [(0, 0)]*4, -Z); L.wire(q[0], p+Z*.08, Vector((0, -.75, roof(-.75)+.08)))
weld("Body", B); weld("Light", L)

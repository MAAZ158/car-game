# Meadow_Tuft: a patch of longer grass for the lawns. Tufts at golden-angle spots, shorter towards the edge, each blade bends with its length; small open flowers stand between them.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from lib import *; from math import sqrt
R = seeded("meadow"); green, bloom = [], []; H = SIZE[2]; n = (13, 17)[VARIANT-1]
def blade(p, a, h, w, b):
    out = Vector((cos(a), sin(a), 0)); s = Vector((-sin(a), cos(a), 0))*w/2; m = p+out*b*h*.3+Vector((0, 0, h*.62)); t = p+out*b*h+Vector((0, 0, h*(1-.25*b)))
    return mesh("b", [p-s, p+s, m+s*.75, m-s*.75, t], [(0, 1, 2, 3), (3, 2, 4)])
def flower(p, a, r):                                       # five petals as one open star, a little tilted
    q = Vector((cos(a), sin(a), 0))*.35+Vector((0, 0, 1)); q.normalize(); x = q.cross(Vector((0, 1, 0))).normalized(); y = q.cross(x)
    v = [p]+[p+(x*cos(k*pi/5)+y*sin(k*pi/5))*r*(1 if k % 2 == 0 else .55)+q*r*.22*(k % 2 == 0) for k in range(10)]
    return mesh("f", v, [(0, k+1, (k+1) % 10+1) for k in range(10)])
for i in range(n):
    a = i*2.39996+R.gauss(0, .2); r = sqrt((i+.4)/n)*SIZE[0]*.44*R.uniform(.8, 1.1); c = Vector((r*cos(a), r*sin(a), 0)); h = H*R.uniform(.55, 1)*(1-.55*(r/SIZE[0]*2)**2)
    for k in range(8):
        b = a+k*.785+R.gauss(0, .4); green.append(blade(c+Vector((cos(b), sin(b), 0))*R.uniform(.01, .11), b, h*R.uniform(.5, 1.1), R.uniform(.02, .034), R.uniform(.25, .7)))
for i in range(15 if VARIANT == 1 else 3):
    a = R.uniform(0, 6.28); r = SIZE[0]*.42*sqrt(R.random()); q = Vector((r*cos(a), r*sin(a), 0)); t = q+Vector((R.gauss(0, .04), R.gauss(0, .04), H*R.uniform(.45, .8))); green.append(blade(q, a, t.z*1.1, .02, .1)); bloom.append(flower(t, a, R.uniform(.05, .07)))
A, B = part("Blades", green), part("Flowers", bloom); v = np.array([x.co for o in (A, B) for x in o.data.vertices]); lo, hi = v.min(0), v.max(0)
for o in (A, B): o.data.transform(Matrix.Diagonal((SIZE[0]/(hi[0]-lo[0]), SIZE[1]/(hi[1]-lo[1]), SIZE[2]/hi[2], 1)))
print("BUILT", sum(len(p.vertices)-2 for o in (A, B) for p in o.data.polygons), "triangles")

# Shore_Reeds: a tuft grown by a rule: golden-angle spots, every blade bends with its length; V1 has cattails.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from lib import *
R = seeded("reeds"); green, dry = [], []; n = (62, 58)[VARIANT-1]; H = SIZE[2]
def blade(p, a, h, w, b):
    pts = [p+Vector((cos(a), sin(a), 0))*b*h*t**2+Vector((0, 0, h*(t-.12*b*t**2))) for t in (0, .5, 1)]; s = Vector((-sin(a+.5), cos(a+.5), 0))*w/2; return mesh("b", [pts[0]-s, pts[0]+s, pts[1]+s*.9, pts[1]-s*.9, pts[2]], [(0, 1, 2, 3), (3, 2, 4)])
for i in range(n):
    a = i*2.39996; r = (i/n)**.5*.62*SIZE[0]/2*R.uniform(.8, 1.15); h = H*R.uniform(.5, 1)*(1-.3*i/n); o = blade(Vector((r*cos(a), r*sin(a), 0)), a+R.gauss(0, .7), h, R.uniform(.05, .085), R.uniform(.1, .45)); (dry if R.random() < .16 else green).append(o)
for i in range(7 if VARIANT == 1 else 0):
    a = R.uniform(0, 6.28); r = R.uniform(.1, .55); q = Vector((r*cos(a), r*sin(a), 0)); t = q+Vector((R.gauss(0, .08), R.gauss(0, .08), H*R.uniform(.72, .9))); green.append(tube_along([q, t], .012, 3)); dry.append(tube_along([t-Vector((0, 0, .02)), t+Vector((0, 0, .02)), t+Vector((0, 0, .2)), t+Vector((0, 0, .24))], [.01, .035, .035, .006], 5))
A, B = part("Blades", green), part("Dry", dry); v = np.array([x.co for o in (A, B) for x in o.data.vertices]); lo, hi = v.min(0), v.max(0)
for o in (A, B): o.data.transform(Matrix.Diagonal((*[SIZE[i]/(hi[i]-lo[i]) for i in range(3)], 1)))
print("BUILT", sum(len(p.vertices)-2 for o in (A, B) for p in o.data.polygons), "triangles")

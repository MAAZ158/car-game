# Water_Lilies: round leaves with a cut, packed by trying free spots; a few flowers. Lies on the water (z = 0).
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from lib import *
R = seeded("lily"); L, F, spots = [], [], []
for _ in range(900):
    r = R.uniform(.13, .31); a, q = R.uniform(0, 6.28), R.random()**.6*1.55; x, y = q*cos(a), q*sin(a)*.88
    if len(spots) < 24 and all((x-u)**2+(y-v)**2 > (r+s)**2*.92 for u, v, s in spots):
        spots.append((x, y, r)); a0 = R.uniform(0, 6.28); z = .012+.006*(len(spots) % 4); m = 10; pt = [(x, y, z)]+[(x+r*cos(a0+.22+(6.28-.44)*i/m), y+r*sin(a0+.22+(6.28-.44)*i/m), z+.012*(i % 2)) for i in range(m+1)]; L.append(mesh("l", pt, [(0, i, i+1) for i in range(1, m+1)]))
for x, y, r in spots[2:12:3]:
    for ring, n, rr, up in ((0, 6, .15, .06), (1, 5, .09, .12)):
        for i in range(n): a = i*6.28/n+ring*.5; w = .3; F.append(mesh("p", [(x+.02*cos(a), y+.02*sin(a), .03), (x+rr*.6*cos(a-w), y+rr*.6*sin(a-w), .03+up*.6), (x+rr*cos(a), y+rr*sin(a), .03+up), (x+rr*.6*cos(a+w), y+rr*.6*sin(a+w), .03+up*.6)], [(0, 1, 2, 3)]))
A, B = part("Leaves", L), part("Flowers", F); v = np.array([q.co for o in (A, B) for q in o.data.vertices]); lo, hi = v.min(0), v.max(0)
for o in (A, B): o.data.transform(Matrix.Diagonal((*[SIZE[i]/(hi[i]-lo[i]) for i in range(3)], 1)))
print("BUILT", sum(len(p.vertices)-2 for o in (A, B) for p in o.data.polygons), "triangles")

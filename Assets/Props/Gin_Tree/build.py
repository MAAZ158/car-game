# Ginmon gold ginkgo after the owner's picture: marble planter with bronze rim and glowing base line, hedge, trunk with six limbs and nine twigs,
# crown of 128 leaf cards (6 round every twig end and limb point, all through that end so they hang on the twig); the card picture is many small fan leaves.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from quick import *
colours(marble=(232, 225, 212), bronze=(170, 120, 55, "metal"), hedge=(60, 88, 34, "cloth"), bark=(95, 70, 45, "wood"))

def leaves():
    """our own clump of ginkgo fan leaves: gold shades, alpha outside the leaves, height = a soft dome per leaf"""
    W = 256; y, x = (np.mgrid[0:W, 0:W]+.5)/W; img = np.zeros((W, W, 4)); img[..., :3] = (.85, .62, .12); h = np.zeros((W, W)); g = np.random.RandomState(5)
    gold = np.array([(1, .80, .18), (1, .87, .34), (.94, .68, .10), (.98, .75, .22)])
    for _ in range(170):
        r, a = .42*np.sqrt(g.rand()), g.rand()*2*pi; cx, cy = .5+r*cos(a), .5+r*sin(a); R, t = g.uniform(.045, .075), g.rand()*2*pi
        d = np.hypot(x-cx, y-cy); ang = (np.arctan2(y-cy, x-cx)-t+pi) % (2*pi)-pi                 # fan opens towards angle t
        fan = (d < R)&(np.abs(ang) < .95)&~((np.abs(ang) < .07)&(d > .55*R))                       # wide fan, notch in the middle of its edge
        stalk = (np.abs((x-cx)*np.sin(t)-(y-cy)*np.cos(t)) < .004)&((x-cx)*np.cos(t)+(y-cy)*np.sin(t) < 0)&(d < .55*R)
        c = gold[g.randint(4)]*(.8+.25*d/R)[..., None]*(1-.18*(np.cos(ang*14) > .7))[..., None]    # fine vein lines
        img[fan] = np.concatenate([np.clip(c[fan], 0, 1), np.ones((fan.sum(), 1))], 1); h[fan] = .4+.6*(1-d[fan]/R)
        img[stalk] = (.45, .32, .12, 1)
    maps("Gin_Tree_Leaves.png", img, h, P["materials"]["leaves"])
leaves()

B, Lv, L = Piece("Body"), Piece("Leaves"), Piece("Lamps")
B.box("bronze", (-1.0, -1.0, 0), (1.0, 1.0, .06))                          # bronze base band
L.box(None, (-.99, -.99, .055), (.99, .99, .085))                           # glowing line above it
D = Piece("Glow"); D.box(None, (-.99, -.99, .60), (.99, .99, .645))           # dim LED strip hidden under the bronze rim
B.box("marble", (-.98, -.98, .04), (.98, .98, .66))                         # marble planter
B.box("bronze", (-1.0, -1.0, .64), (1.0, 1.0, .70))                         # bronze rim
B.box("hedge", (-.92, -.92, .66), (.92, .92, .93))                          # clipped hedge
B.cyl("bark", (0, 0, .6), (0, 0, 2.6), .14, 8, .10)                         # trunk
B.cyl("bark", (0, 0, 2.5), (0, 0, 5.75), .075, 5, .03)                      # leader to the top
hubs = [(0, 0, 5.75)]; low = []
for i in range(6):                                                          # six limbs, each with a twig
    a = i*pi/3+pi/12; end = Vector((1.6*cos(a), 1.6*sin(a), 3.55 if i % 2 else 4.25)); start = Vector((0, 0, 2.3+.05*i))
    B.cyl("bark", start, end, .065, 5, .03); mid = start.lerp(end, .55)
    tw = Vector((.9*cos(a+pi/6), .9*sin(a+pi/6), 4.95)); B.cyl("bark", mid, tw, .035, 4, .02); hubs += [tuple(end), tuple(tw)]; low.append(tuple(start.lerp(end, .6)))       # leaves along the limb too, so the crown is full from below
for i in range(3):                                                          # three top twigs from the leader
    a = i*2*pi/3+.4; tw = Vector((.5*cos(a), .5*sin(a), 5.5)); B.cyl("bark", (0, 0, 4.6), tw, .035, 4, .02); hubs.append(tuple(tw))
g = np.random.RandomState(9)
top = hubs[:1]+hubs[-3:]
for p in hubs+low:                                                          # 6 cards round every twig end and limb point (5 at the top), each passing through it
    k_ = 5 if p in top else 6; p = Vector(p)
    for k in range(k_):
        for t in range(200):                                                 # try until the card lies inside the list's crown limits; smaller after many tries
            s = .5*(1-t/250); n = Vector(g.normal(size=3)).normalized(); a = n.orthogonal().normalized(); b = n.cross(a); c = p+a*g.uniform(-.3, .3)*s/.5+b*g.uniform(-.3, .3)*s/.5
            q = [c-a*s-b*s, c+a*s-b*s, c+a*s+b*s, c-a*s+b*s]
            if all(abs(v.x) <= 2.1 and abs(v.y) <= 2.1 and 2.4 <= v.z <= 6.5 for v in q): break
        n0, f0 = len(Lv.v), len(Lv.f); Lv.v += q; Lv.f.append([n0, n0+1, n0+2, n0+3])
        Lv.uv.append([(0, 0), (1, 0), (1, 1), (0, 1)]); Lv.solids.append((f0, f0+1))
v = np.array([tuple(q) for q in Lv.v]); assert np.abs(v[:, :2]).max() <= 2.1 and v[:, 2].min() >= 2.4 and v[:, 2].max() <= 6.5, "crown outside the list's limits"
finish(B, Lv, L, D, clear=(Lv,))

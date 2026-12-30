# Sakura_Fractal: a cherry tree grown by fractal branching. One rule for every order of branch: run on, bend, fork into two or three thinner ones, again.
#   thickness: the children's cross sections add up to the parent's (da Vinci's rule, exponent 2.3)     length: each order about 0.75 of the last
#   bend: a smooth noise field displaces every point, old limbs sag, young shoots turn to the light     room: a fork takes the free direction
# Blossoms only at the ends, as sprays along the last two orders, so that the branches show from below. Textures: those of Sakura_Tree_B.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Trees"))
import kit; from kit import *
SEED = int(os.environ.get("SEED", "0")) or {1: 21, 2: 0, 3: 0}[VARIANT]; R = seeded("fractal%s" % (SEED or "")); V = VARIANT; ORDERS = 6      # SEED: the one whose crown is the most even
G = np.random.RandomState(40+V).randn(3, 12, 12, 12)
def field(p, scale=1.5):
    """smooth noise vector at p (three octaves)"""
    out = np.zeros(3)
    for o in range(3):
        q = np.array(p)/scale*2**o+o*3.7; i = np.floor(q).astype(int); f = q-i; f = f*f*(3-2*f)
        for c in range(8):
            b = np.array([c & 1, c >> 1 & 1, c >> 2 & 1]); w = np.prod(np.where(b, f, 1-f)); j = (i+b) % 12; out += w*G[:, j[0], j[1], j[2]]*.5**o
    return Vector(out)
POW = 2.3; nodes = []; tubes = []; tips = []; SPREAD, SAG, LIFT = ((.95, .06, .42), (1, .10, .30), (1, .2, .3))[V-1]
def free(p, d, L, away):
    """how good a direction is: far from what is there, outwards, not down"""
    q = p+d*L; m = min(((q-n).length for n in nodes[:-3]), default=3); o = Vector((q.x-away.x, q.y-away.y, 0)); return min(m, 1.6)*1.1+.30*o.length/3+.35*min(.4, d.z)-(1.2 if q.z < 2.5 else 0)-(max(0, d.z-.75)*2)
def branch(p, d, L, r, order, away, bias=None):
    n = 4 if order < 3 else 3 if order < 5 else 2; pts, rr = [p.copy()], [r]; end = r*(.80 if order < 4 else .7)
    for i in range(1, n+1):
        t = i/n; d = (d+field(p, 1.4)*(.20+.05*order)+UP*((LIFT if t > .5 else -SAG*(order in (1, 2))) if order > 0 else 0)*.5+(bias*.22 if bias and order < 4 else Vector())).normalized(); d = (d+UP*.5*max(0, (4.3 if V == 1 else 3.1)-p.z)*(order > 0 and d.z < .25)).normalized(); p = p+d*L/n; pts.append(p.copy()); rr.append(r+(end-r)*t); nodes.append(p.copy())
    tubes.append((order, pts, rr))
    if order >= ORDERS-1: tips.append((pts[-1], d, order)); return
    if order >= ORDERS-3: tips.append((pts[len(pts)//2], d, order))
    k = 3 if order == 0 or R.random() < (.42, .5, .34, .22, .15, 0)[order] else 2
    share = sorted((R.uniform(.55, 1) for _ in range(k)), reverse=True); tot = sum(share); base = R.uniform(0, 6); side = d.orthogonal().normalized(); done = []
    for i in range(k):
        rc = end*(share[i]/tot)**(1/POW); ang = {0: (.75, 1.1), 1: (.5, .85)}.get(order, (.38, .8)); best = None
        for _ in range(14):
            a = R.uniform(*ang)*(.7 if i == 0 and order else 1)*SPREAD; e = d*cos(a)+(Matrix.Rotation(R.uniform(0, 2*pi), 3, d)@side)*sin(a); e = (e+(bias*.3 if bias and order < 3 else Vector())).normalized(); s = free(p, e, L*.7, away)-1.2*sum(max(0, e.dot(q)-.55) for q in done)
            if best is None or s > best[0]: best = (s, e)
        done.append(best[1]); branch(p.copy(), best[1], L*R.uniform(.68, .84)*(1.06 if i == 0 else .94), rc, order+1, away, bias)
        if order in (1, 2) and i == 0 and R.random() < .7:                         # a shoot halfway along the limb
            m = pts[len(pts)//2]; e = (d+(Matrix.Rotation(R.uniform(0, 6.28), 3, d)@side)*1.2+UP*.3).normalized(); branch(m.copy(), e, L*.6, rc*.62, min(ORDERS-1, order+2), away, bias)
low = []
def trunk(c, lean, H, r, bias=None, L=2.5):
    zs = [0, .22, .55, 1.0, 1.55, H]; pts = [c+Vector((lean.x*(z/H)**1.5*H, lean.y*(z/H)**1.5*H, z))+(field(Vector((c.x, c.y, z)), 1.1)*.07*(z > .3)) for z in zs]; pts[0].z = 0
    rr = [r*f for f in (1.12, 1, .92, .87, .83, .8)]; k = Skeleton(pts, rr, 1.9, .62, 6, "trunk%.1f" % c.x); k.roots(9, r*2.1, r*.3); low.append(k); d = (pts[-1]-pts[-2]).normalized(); n = len(tubes)
    for a in (range(4) if V != 2 else range(3)):                                    # the first fork: three or four great limbs
        az = 2*pi*(a+R.uniform(-.2, .2))/(4 if V != 2 else 3)+R.uniform(0, .4); e = (d*(1.0 if V == 1 else .75)+rad(az)*R.uniform(.7, 1.0)+(bias*(.75 if V == 2 else .55) if bias else Vector())).normalized(); branch(pts[-1]-d*r*.5, e, L*R.uniform(.88, 1.1), rr[-1]*.60, 1, c, bias)
if V == 1: trunk(Vector((0, 0, 0)), Vector((.10, .06, 0)), 3.1, .40, None, 2.35)
elif V == 2: trunk(Vector((0, 0, 0)), Vector((.55, .06, 0)), 1.9, .42, Vector((1, 0, .1)), 2.45)
else: trunk(Vector((0, 0, 0)), Vector((-.16, -.05, 0)), 2.4, .62, None, 2.9); trunk(Vector((.95, .45, 0)), Vector((.34, .12, 0)), 2.1, .42, Vector((.5, .2, 0)), 2.4)
_c = sum((p for p, *_ in tips), Vector())/len(tips); _h = sorted(p.z for p, *_ in tips); _q = {(int((atan2(p.y-_c.y, p.x-_c.x)+pi)/2/pi*12) % 12, int((p-_c).xy.length > 2.4), sum(p.z > _h[len(_h)*k//3] for k in (1, 2))) for p, *_ in tips}
print("EVEN seed %d: %d of 72 cells, middle %.2f m beside the trunk" % (SEED, len(_q), _c.xy.length))
if os.environ.get("ONLY"): sys.exit()
drop = 4 if LOD else 6
SD = (0, 7, 5, 3, 3, 3, 3) if LOD else (0, 10, 7, 5, 3, 3, 3); hi = [o for k in low for o in k.high]
for order, pts, rr in tubes:
    if order >= drop: continue
    if LOD or order >= 4: pts, rr = pts[::2]+([pts[-1]] if len(pts) % 2 == 0 else []), rr[::2]+([rr[-1]] if len(rr) % 2 == 0 else [])
    hi.append(tube_along([pts[0]-(pts[1]-pts[0]).normalized()*rr[0]*.7]+pts[1:], rr, SD[order]))
# ambient occlusion by counting: how much of the sky above a spray is filled by other blossom. The most hidden 34 % take the dark row of the picture
def occlusion(c, all_):
    v = np.array([(q.x, q.y, q.z) for q in all_])-np.array((c.x, c.y, c.z)); d = np.linalg.norm(v, axis=1)+1e-6; k = (d > .25)&(d < 3.2); u = v[k]/d[k][:, None]; w = np.clip(u[:, 2]+.25, 0, 1)/d[k]**1.2; return w.sum()
# blossom: small twigs in clusters round every end. In a cluster they point all ways like the hairs of a brush, so that from any side some are seen flat and none forms a
# sheet with its neighbour; light falls on them as on a ball (normals from the middle of the cluster, mixed with those of the crown)
lv = Leaves(); cards = []; cen = sum((p for p, *_ in tips), Vector())/len(tips); want, SZ = (760, 1.22) if LOD else ((2300, .77) if V < 3 else (3300, .79)); acc = 0; C_ = seeded("cards")
room = [1/sum(1 for q, *_ in tips if (q-p).length < .8)**.7 for p, *_ in tips]; per = want/sum(room)
for (p, d, order), w in zip(tips, room):
    acc += per*w; n = int(acc); acc -= n; out = (p-cen); out = Vector((out.x, out.y, out.z*1.3+.4)).normalized(); a0 = C_.uniform(0, 6.28); axis = (d*.6+out*.7+UP*.25).normalized(); s1 = axis.orthogonal().normalized(); s2 = axis.cross(s1); rad_ = .30+.045*n**.5*(2 if LOD else 1)
    for j in range(n):
        t = 1-(j+.5)/n*1.55; a = a0+j*GOLD+C_.uniform(-.3, .3); q = sqrt(max(0, 1-t*t)); u = (axis*t+(s1*cos(a)+s2*sin(a))*q).normalized()                  # even over a ball, open towards the branch
        e = (u*Vector((1, 1, 1)).length/1.732+Vector((C_.gauss(0, .38), C_.gauss(0, .38), C_.gauss(.05, .45)))).normalized(); s = SZ*C_.uniform(.75, 1.2); m = p+u*rad_*C_.uniform(.35, 1.0)
        cards.append((m-e*s*.5, e, s, .35*C_.uniform(.2, 1.3), facing(e, seen(m, u), C_, 4), (u*.9+out*.8+UP*.45).normalized(), False))
mid = [b+e*s*.5 for b, e, s, *_ in cards]; oc = [occlusion(m, mid) for m in mid]; lim = sorted(oc)[int(len(oc)*.68)]
for (b, e, s, dr, ro, nn, bent), o in zip(cards, oc):
    lv.spray(b, e, s, s*C_.uniform(.9, 1.1), dr, ro, o > lim, nn, bent); up = max(0, (3.5 if V == 1 else 1.9)-min(q.z for q in lv.v[-4:]))        # no spray lower than this: V1 stands beside roads
    for q in lv.v[-4:]: q.z += up*C_.uniform(1, 1.15) if up else 0
print("FRACTAL: %d branches in %d orders, %d ends, %d sprays" % (len(tubes), ORDERS, len(tips), len(lv.f)))
class S: pass
sk = S(); sk.low = [o for k in low for o in k.low]; sk.high = hi
finish(sk, lv, "Blossom")

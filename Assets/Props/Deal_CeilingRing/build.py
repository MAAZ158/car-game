# Ceiling ring: bronze rim, a hollow (Cove) with the light painted on it, a thin glowing line hidden behind the rim, five blossom branches on cards. The ceiling is at z = H; the factory puts the pivot at the bottom.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Trees")); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Deal"))
from kit import Art; Art = Art; del sys.modules["kit"]; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriLamps"))      # two helpers share the name kit
from deal import *
sheet(); H = SIZE[2]; K = 64
a = Art(4, (.93, .89, .82)); g = a.g; TW = (.40, .28, .16)
def flower(x, y, r):
    a.shade(x, y-.15*r, r*.8, .12); t = g.rand()*6; sq = g.uniform(.62, 1); tl = g.rand()*3; c = np.array(((.98, .955, .91), (.96, .92, .85), (.985, .94, .90))[g.randint(3)])
    for i in range(5): an = t+i*2*pi/5+g.uniform(-.1, .1); l = r*(sq+(1-sq)*abs(cos(an-tl))); a.blade(x, y, an, l, l*.33, c*np.array((.86, .76, .62)), c, 1.25, .07, .4, .16)
    for i in range(5): an = t+.6+i*2*pi/5; a.blade(x, y, an, r*.30, r*.05, (.72, .52, .22), (.84, .62, .22), 1, 0)
for a.t in (0, 1):
    sg = 1-2*a.t; p = [(.5, 0, pi/2+.20*sg)]; tips = []
    for i in range(7):                                                 # zigzag stem, twigs at every bend, shorter towards the end
        x, y, an = p[-1]; q = a.twig(x, y, an, .135, .0080*(1-.09*i), TW, .10*sg, 4); x, y, an = q[-1]; s = sg*(1 if i % 2 else -1); p.append((x, y, pi/2+.34*s*g.uniform(.6, 1.2)))
        if i < 6:
            for sd, l in ((s, .36-.038*i), (-s, .24-.02*i)):
                w = a.twig(x, y, pi/2-sd*g.uniform(.75, 1.05), l*g.uniform(.85, 1.1), .0048, TW, sd*.5); tips.append(w[-1])
                for m in (3, 5): u = a.twig(*w[m][:2], w[m][2]+(1 if m == 3 else -1)*sd*g.uniform(.6, .95), l*.34, .0038, TW, 0, 4); tips.append(u[-1])
    for x, y, an in sorted(tips+[p[-1]]+p[3:7:2], key=lambda q: q[1]):
        if g.rand() < .12: a.blade(x, y, an, .024, .010, (.80, .66, .52), (.97, .93, .88), 1, 0)      # a bud
        else: flower(min(max(x, .07), .93), min(y, .94), g.uniform(.037, .050))
a.t = 0
a.save("Deal_CeilingRing_Blossom.png", (.93, .92, .90)); m = 512
v = ((np.arange(64)+.5)/64)[:, None]*np.ones((1, 64)); k = v**1.6; c = np.array((.88, .79, .66))*(1-k[..., None])+np.array((1, .90, .72))*k[..., None]
maps("Deal_CeilingRing_Cove.png", np.dstack([c, np.ones((64, 64))]), None, {"rough": .8})      # v: 0 inside .. 1 beside the light
R, C, L, B = Faces(), Faces(), Faces(), Faces()
def band(F, r0, z0, r1, z1, up, out, uv):
    """ring surface from (r0, z0) to (r1, z1); up, out: which way it faces"""
    for j in range(K):
        q = [Vector((r*cos(t), r*sin(t), H+z)) for r, z, t in ((r0, z0, 2*pi*j/K), (r0, z0, 2*pi*(j+1)/K), (r1, z1, 2*pi*(j+1)/K), (r1, z1, 2*pi*j/K))]; F.add(q, [uv(i+j, e) for i, e in Q4], Vector((q[0].x+q[1].x, q[0].y+q[1].y, 0)).normalized()*out+Z*up)
br = lambda b0, b1: (lambda j, e: S("bronze", j*13.2/K, b0+(b1-b0)*e))
W = SIZE[0]/2; IN = 1.66
band(R, W, 0, W, -.115, 0, 1, br(.30, .75)); band(R, W, -.115, W-.035, -.125, -1, 0, br(.40, .60)); band(R, W-.035, -.125, W-.035, -.072, 0, -1, br(.40, .60))      # rim
band(R, IN, -.052, IN-.022, -.052, -1, 0, br(.42, .58)); band(R, IN-.022, -.052, IN-.022, 0, 0, -1, br(.40, .60))      # inner edge
band(L, W-.034, -.072, W-.090, -.050, -1, -.3, lambda j, e: (0, 0)); cv = lambda lo, hi: (lambda j, e: ((j+.5)/64 % 1, lo+(hi-lo)*e))
band(C, W-.090, -.050, W-.24, -.020, -1, -.2, cv(.99, .55)); band(C, W-.24, -.020, IN, -.052, -1, .1, cv(.55, .02))      # the hollow
r = np.random.RandomState(6)
def uv(t, x, y): return ((t+min(max(x, .004), .996))/2, .5+min(max(y, .004), .996)/2)
def card(top, h, w, az, t, tilt, bend, flip):
    """hanging spray: its base at `top`, h long, w wide, bent once more towards the end"""
    e = Vector((cos(az), sin(az), 0)); n = Vector((-sin(az), cos(az), 0)); row = [Vector(top)+(-Z*h*s+n*(tilt*h*s+bend*h*s*s)) for s in (0, .34, .67, 1)]
    for i in range(3):
        q = [row[i]-e*w/2, row[i]+e*w/2, row[i+1]+e*w/2, row[i+1]-e*w/2]; s0, s1 = i/3, (i+1)/3; B.add(q, [uv(t, (1-x if flip else x), y) for x, y in ((0, s0), (1, s0), (1, s1), (0, s1))],  n if tilt < .5 else -Z)
wood = [uv(0, .5, .02)]*4; none = [uv(0, .03, .03)]*4; tops = []
for k, (az, rr, dz, h) in enumerate(((1.45, 1.12, .10, .92), (2.75, 1.25, .28, .72), (4.05, 1.05, .20, 1.00), (5.05, .62, .34, .84), (6.10, 1.22, .16, .78))):
    c = Vector((rr*cos(az), rr*sin(az), H-dz)); a0 = r.uniform(0, 3); card(c, h, h*.80, a0, k % 2, .03, .05, k % 3 == 0); card(c, h*.94, h*.76, a0+pi/2, (k+1) % 2, -.03, .04, k % 2); tops.append(c)
    for m in range(3): z = h*(.16+.22*m); l = h*(.52-.07*m); card(c-Z*z, l*.72, l*.85, a0+.5+m*2.2, (k+m) % 2, .85, .10, m % 2)      # side sprays, so that it has body from below too
    for e in (X*.004, Y*.004): B.add([c-e-Z*.02, c+e-Z*.02, Vector((c.x, c.y, H-.001))+e, Vector((c.x, c.y, H-.001))-e], wood, e.cross(Z))      # thin wire up to the ceiling
for p, q in zip(tops, tops[1:]): p, q = Vector((p.x, p.y, H-.001)), Vector((q.x, q.y, H-.001)); s = (q-p).cross(Z).normalized()*.004; B.add([p-s, q-s, q+s, p+s], none, -Z)      # see-through strips: one connected part
for n, F in (("Rim", R), ("Cove", C), ("Light", L), ("Blossom", B)): weld(n, F)
lo = min(v.co.z for v in bpy.data.objects["Blossom"].data.vertices); print("LOWEST %.3f" % lo)
bpy.data.objects["Rim"].data.set_sharp_from_angle(angle=radians(40))
me = bpy.data.objects["Blossom"].data; nn = [Vector((0, 0, 1))]*len(me.loops)      # the sprays take their light from the side and a little from above, or the hanging ones go dark
for p in me.polygons:
    q = Vector((p.normal.x, p.normal.y, 0)); q = (q.normalized() if q.length > .05 else Vector())+Z*.45
    for l in p.loop_indices: nn[l] = q.normalized()
me.normals_split_custom_set(nn)

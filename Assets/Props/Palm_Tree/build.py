# Coconut palm for the beach after Maaz's photos: ringed trunk with a thick foot, arching fronds, coconuts under the crown. V1 soft bend,
# V2 leaning far, V3 tall and nearly straight. A frond is one bent strip folded along its rib. Leaf painter and finish: ../_Trees/kit.py
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Trees"))
from kit import *
from math import hypot
FL, FW = 4.0, 1.6                                                      # length and width of a frond, metres

if PAINT:
    a = Art(4, (.36, .5, .16)); g = a.g; TONES = [((.29, .43, .07), (.52, .65, .15)), ((.48, .50, .09), (.80, .72, .20))]          # green, yellow-green
    for a.t in (0, 1):
        lo, hi = (np.array(c) for c in TONES[a.t]); N = 56
        for i in range(N):                                             # leaflets from the stem to the tip, both sides of the rib
            y = .07+.86*i/(N-1); prof = min(1, .35+(y-.07)*4)*(1-max(0, y-.55)/.45*.62); an = radians(66-34*y)
            for sd in (-1, 1):
                l = .74*prof*g.uniform(.86, 1.06); t = an+g.normal(0, .05); dx, dy = l*sin(t)/FW, l*cos(t)/FL; c = g.uniform(.82, 1.12); m = g.uniform(0, .35)
                dx = min(dx, .485); a.blade(.5, y, atan2(dy, sd*dx), hypot(dx, dy), .0105, np.minimum(1, (lo*(1-m)+hi*m)*c), np.minimum(1, hi*c), .7, .16, .4)
        for w, c in ((.017, (.52, .52, .20)), (.009, (.80, .74, .38))): a.twig(.5, 0, pi/2, .95, w, c, 0, 12)
    a.save("Palm_Leaves.png", (.66, .68, .62))
def f(n):
    y, x = np.mgrid[0:n, 0:n]/n; q = y*9+.35*(noise(n, 5, 3, 3)-.5); t = q % 1; fib = noise(n, 90, 6, 5)
    h = np.clip(.95-.55*t-1.0*np.exp(-(np.minimum(t, 1-t)/.09)**2)+.25*(fib-.5), 0, 1); return h, (.17, .125, .085), (.66, .56, .43), .80+.35*noise(n, 7, 9, 8)
bark("Palm_Bark.png", f)

R = seeded("palm"); V = VARIANT-1; SOLID = (2.4, 1.7, 3.6)[V]
H, reach = ((6.6, 1.7), (5.7, 2.9), (9.0, 1.0))[V]
at = lambda t: Vector((reach*sin(max(0, t-.16/H)/(1-.16/H)*pi/2), .12*sin(t*pi*1.4) if t > .16/H else 0, H*t))      # stands straight on its foot, leans out, rises again at the top
ts = [0, .16/H, .42/H, .8/H, SOLID/H]+[SOLID/H+(1-SOLID/H)*k/(3 if LOD else 5) for k in range(1, (4 if LOD else 6))]; rr = [.50, .43, .30, .25, .205]+[.205-.075*k/(3 if LOD else 5) for k in range(1, (4 if LOD else 6))]
if LOD: ts, rr = ts[:3]+ts[4:], rr[:3]+rr[4:]
class Trunk: low, high = [], []
m = 5 if LOD else 9; o = tube_along([at(t) for t in ts], rr, m); o["sides"] = m; a, b = cut(o, 3 if LOD else 4); Trunk.low.append(a); Trunk.high.append(b)
top = at(1)

lv = Leaves()

def frond(az, e, bend, L, tile, dark, rows):
    """one frond from the top of the trunk towards az: starts e rad above level and bends down by `bend` rad on its way"""
    g = rad(az); side = rad(az+pi/2); tw = R.uniform(-.35, .35); p = top+g*.05+UP*.04; i0 = len(lv.v); u0, v0 = .5*tile, 0 if dark else .5
    for k in range(rows+1):
        t = k/rows; q = e-bend*t**1.25; d = g*cos(q)+UP*sin(q); n = UP*cos(q)-g*sin(q)
        if k: q0 = e-bend*((k-.5)/rows)**1.25; p = p+(g*cos(q0)+UP*sin(q0))*L/rows
        s = side*cos(tw*t)+n*sin(tw*t); n = d.cross(s) if d.cross(s).dot(n) > 0 else s.cross(d); fold = .38+.45*t
        for x in (-1, 0, 1):
            lv.v.append(p+(s*x*cos(fold)-n*abs(x)*sin(fold))*FW/2*L/FL); lv.uv.append((u0+.25+x*.246, v0+.004+.492*t)); lv.n.append((n*.8+UP*.9+s*x*.45+g*.3).normalized())
    for k in range(rows):
        i = i0+3*k; lv.f += [(i+j, i+j+1, i+j+4, i+j+3) for j in (0, 1)]
n = 13 if LOD else 23
for i in range(n):                                                     # from the young upright ones in the middle to the old hanging ones
    s = i/(n-1); frond(i*GOLD+R.uniform(-.2, .2), 1.35-1.65*s**.85+R.uniform(-.1, .1), .75+1.0*sin(pi*min(1, s*1.15+.1))+R.uniform(-.12, .15), FL*(.72+.28*sin(pi*min(.75, .2+s)))*R.uniform(.92, 1.06), int(s > .72 or R.random() < .2), s > .55 and R.random() < .3, 3 if LOD else 7)
nuts = []
for i in range(4 if LOD else 9):
    a = i*GOLD; bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=.17, location=top+rad(a, .20+.05*(i % 2), -.16-.13*(i % 3))); q = bpy.context.object; q.scale = (1, 1, 1.2); nuts.append(q)
finish(Trunk, lv, extra=[("Coconuts", nuts)])
bpy.data.objects["Trunk"].data.attributes.remove(bpy.data.objects["Trunk"].data.attributes["sharp_edge"]) if "sharp_edge" in bpy.data.objects["Trunk"].data.attributes else None

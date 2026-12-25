# Door and tailgate seam lines from car.json (metres; doors (y, z), tailgate (x, z) / (x, y)).
import numpy as np
from common import C
D, T = C["doors"], C.get("tailgate"); side = lambda s: "L" if s < 0 else "R"; REAR = "rear" in D                                  # no "rear": a two-door car
tup = lambda q: [tuple(p) for p in q]
def mid(s): return tup(D["mid"][side(s)])
def doors(s):
    """{name: (polygon for the paint, polygon for glass + black trim)}; the belt and the roof rail stay on the texture's own colour border"""
    n = side(s); F, MID = tup(D["front"][n]), mid(s); up = [MID[0]]+tup(D["pillar"])                                           # up: through the B-pillar
    r = {"DoorF"+n: (F+MID[::-1]+tup(D["belt_front"]), F+MID[::-1]+up[1:]+tup(D["window_front"]))}
    if REAR: R = tup(D["rear"][n]); r["DoorR"+n] = (MID+R+tup(D["belt_rear"]), MID+R+tup(D["window_rear"])+up[:0:-1])
    return r
def sdf(p, poly):
    """signed distance to a closed polygon, positive inside; in blocks that fit the processor's cache, which is several times faster on a whole body"""
    p = np.asarray(p, float); v = np.array(poly, float); r = np.empty(len(p)); edges = [(a, b-a, max((b-a)@(b-a), 1e-300), (b[0]-a[0])/(b[1]-a[1]+1e-30), b[1]) for a, b in zip(v, np.roll(v, -1, 0))]
    for i in range(0, len(p), 8192):
        x, y = p[i:i+8192].T.copy(); d = np.full(len(x), 1e18); ins = np.zeros(len(x), bool)
        for a, e, l, k, b1 in edges:
            wx, wy = x-a[0], y-a[1]; t = (wx*e[0]+wy*e[1])/l; np.maximum(t, 0, out=t); np.minimum(t, 1, out=t); c = ((a[1] > y) != (b1 > y)) & (x < k*wy+a[0]); ins ^= c
            wx -= t*e[0]; wy -= t*e[1]; wx *= wx; wy *= wy; wx += wy; np.minimum(d, wx, out=d)
        d = np.sqrt(d); r[i:i+8192] = np.where(ins, d, -d)
    return r
def rounded(poly, n=3):
    """a closed polygon with its corners cut n times: a smooth curve"""
    v = np.array(poly, float)
    for _ in range(n): w = np.roll(v, -1, 0); v = np.stack([.75*v+.25*w, .25*v+.75*w], 1).reshape(-1, 2)
    return v
def near(p, poly, m=.1):
    """sdf, but only within m of the polygon's box (everything else: far outside); much faster on a whole body"""
    k = ((p > poly.min(0)-m) & (p < poly.max(0)+m)).all(1); d = np.full(len(p), -9.); d[k] = sdf(p[k], poly); return d
def hatch(P):
    ax = abs(P[:, 0]); top, sd = np.array(T["top"], float), np.array(T["side"], float); low = tup(T["low"]); low = low+[(-x, z) for x, z in low[::-1]]
    up = np.minimum.reduce([np.interp(P[:, 1], sd[:, 0], sd[:, 1])-ax, np.interp(ax, top[:, 0], top[:, 1])-P[:, 1], P[:, 2]-T["split_z"]]+([P[:, 1]-T["rear"]] if "rear" in T else []))          # rear: the lid ends in a straight line there
    return np.maximum(up, np.where(P[:, 1] < T["low_y"], sdf(P[:, [0, 2]], low), -1))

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
    """signed distance to a closed polygon, positive inside"""
    v = np.array(poly, float); d = np.full(len(p), 1e9); ins = np.zeros(len(p), bool)
    for a, b in zip(v, np.roll(v, -1, 0)):
        e = b-a; w = p-a; t = np.clip(w@e/(e@e), 0, 1); d = np.minimum(d, np.hypot(*(w-t[:, None]*e).T))
        c = (a[1] > p[:, 1]) != (b[1] > p[:, 1]); ins ^= c & (p[:, 0] < (b[0]-a[0])*(p[:, 1]-a[1])/(b[1]-a[1]+1e-30)+a[0])
    return np.where(ins, d, -d)
def hatch(P):
    ax = abs(P[:, 0]); top, sd = np.array(T["top"], float), np.array(T["side"], float); low = tup(T["low"]); low = low+[(-x, z) for x, z in low[::-1]]
    up = np.minimum.reduce([np.interp(P[:, 1], sd[:, 0], sd[:, 1])-ax, np.interp(ax, top[:, 0], top[:, 1])-P[:, 1], P[:, 2]-T["split_z"]])
    return np.maximum(up, np.where(P[:, 1] < T["low_y"], sdf(P[:, [0, 2]], low), -1))

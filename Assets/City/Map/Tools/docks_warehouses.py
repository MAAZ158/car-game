"""docks.json v2: eight warehouses with a paved strip west of Docks Road, two cranes, the quay wall. Run by the map Claude in chat."""
import json, numpy as np, os
from shapely.geometry import Polygon, LineString, Point, box
H = os.path.dirname(os.path.abspath(__file__)); D = H + '/../Data/'
R = {r['id']: r for r in json.load(open(D + 'roads.json'))['roads']}
d = json.load(open(D + 'docks.json'))
P = np.array(R['docks_rd']['points']); P = P[np.argsort(P[:, 2])]
cx = lambda z: float(np.interp(z, P[:, 2], P[:, 0])); cy = lambda z: float(np.interp(z, P[:, 2], P[:, 1]))
slope = lambda z: (cx(z + 70) - cx(z - 70)) / 140
edge = lambda z: cx(z) - 32 * np.hypot(1, slope(z))                    # west edge of the asphalt
BACK = 3624  # eight: a ninth would stand where road and ground rise
W = []
# three open halls in a row (one long lane for chases), then room to turn, then five closed ones
ZS = [992, 1164, 1336, 1552, 1715, 1878, 2041, 2204]
for i, z in enumerate(ZS):
    s = slope(z); n = np.array([-1, s]) / np.hypot(1, s)      # away from the road, to the west
    # the road bends a little along the 130 studs: put the front 16 from the nearest asphalt
    c = np.array([cx(z), z]) + n * 87
    W.append([round(c[0], 2), round(c[1], 2), round(-n[0], 5), round(-n[1], 5), 'Dock_Warehouse_Drive' if i < 3 else 'Dock_Warehouse'])
za, zb = 912, 2284
zz = list(np.arange(za, zb, 48)) + [zb]
strip = [[round(edge(z), 2), float(z)] for z in zz]
lamps = [[round(edge(z) - 5, 1), z, -1] for z in ((a + b) / 2 - 11 for a, b in zip(ZS, ZS[1:]))]
d.update(version='v2', note=d['note'].split(' v2:')[0] + ' v2: warehouses x, z, look x, look z, model; west = asphalt edge of the paved strip beside Docks Road.',
         warehouses=W, west=strip, west_back=BACK, west_lamps=lamps, crane_x=3919.5)
json.dump(d, open(D + 'docks.json', 'w'), separators=(',', ':'))
# checks
road = LineString([(p[0], p[2]) for p in P]).buffer(32); S = Polygon([*strip, *[(BACK, z) for z in zz[::-1]]])
def foot(w, a=66.05, b=41.2):
    c, f = np.array(w[:2]), np.array(w[2:4]); s = np.array([-f[1], f[0]]); return Polygon([c + s * i * a + f * j * b for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
F = [foot(w) for w in W]
print('height of the road', min(cy(z) for z in zz), max(cy(z) for z in zz))
print('front to asphalt', [round(f.distance(road), 1) for f in F]); print('roof past the paving', [round(f.difference(S).area, 1) for f in F])
print('gaps', [round(a.distance(b), 1) for a, b in zip(F, F[1:])]); print('back to the ring edge 3613', [round(f.bounds[0] - 3613) for f in F])
import cv2
h = cv2.imread(D + 'heightmap_16bit.png', -1).astype(float) / 65535 * 1000 - 40
g = np.array([[h[int((z + 4750) / 4), int((x + 4750) / 4)] for x in range(3600, int(edge(z)), 8)] for z in range(912, 2456, 8) for _ in [0]], dtype=object)
v = [q for r in g for q in r]; print('ground under the strip', round(min(v), 1), round(max(v), 1), 'south end', [round(h[int((2456 + 4750) / 4), int((x + 4750) / 4)], 1) for x in (3630, 3700, 3760)], 'north', [round(h[int((912 + 4750) / 4), int((x + 4750) / 4)], 1) for x in (3630, 3700, 3730)])
for k, r in R.items():
    if k in ('docks_rd',): continue
    l = LineString([(p[0], p[2]) for p in r['points']]).buffer(r['width'] / 2)
    if l.intersects(S.buffer(24)): print('touches strip', k, round(l.intersection(S).area))
print('lamps to warehouses', [round(min(f.distance(Point(l[:2])) for f in F), 1) for l in lamps])
con = [box(c[0] - 4.35, c[2] - 10.85, c[0] + 4.35, c[2] + 10.85) for c in d['containers']]
for z in d['cranes']:
    q = [box(3919.5 + s * 29.5 - 5, z - 15.7, 3919.5 + s * 29.5 + 5, z + 15.7) for s in (-1, 1)]
    print('crane', z, 'feet to containers', round(min(a.distance(c) for a in q for c in con), 1), 'to lamps', round(min(a.distance(Point(l[:2])) for a in q for l in d['lamps']), 1), 'front foot ends at', q[1].bounds[2])
# one straight lane 9 wide through all three halls (openings 32 wide)
C = np.array([w[:2] for w in W[:3]]); a, b = C[0], C[2]; u = (b - a) / np.hypot(*(b - a)); lane = LineString([a - u * 95, b + u * 95])
for w in W[:3]:
    c, f = np.array(w[:2]), np.array(w[2:4]); s = np.array([-f[1], f[0]])
    for k in (-1, 1): q = c + s * k * 65; print('lane off the middle of the opening', round(lane.distance(Point(q)), 1), end='; ')

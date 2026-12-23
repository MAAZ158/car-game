"""docks.json v3: the rest of the waterfront (z 206 to 2720) on sloping ground, both sides of Docks Road. Run by the map Claude in chat, after docks_warehouses.py."""
import json, os, random, sys, numpy as np, cv2
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely.affinity import rotate
random.seed(21)
H = os.path.dirname(os.path.abspath(__file__)); D = H + '/../Data/'
R = {r['id']: r for r in json.load(open(D + 'roads.json'))['roads']}; d = json.load(open(D + 'docks.json'))
hm = cv2.imread(D + 'heightmap_16bit.png', -1).astype(float) / 65535 * 1000 - 40
ground = lambda x, z: float(np.mean([hm[int((z + a + 4750) / 4), int((x + b + 4750) / 4)] for a in (-6, 0, 6) for b in (-6, 0, 6)]))
def road(i):
    p = np.array(R[i]['points']); return p[np.argsort(p[:, 2], kind='stable')]
P, Q = road('docks_rd'), np.array(d['quay'])
rx = lambda z: float(np.interp(z, P[:, 2], P[:, 0])); ry = lambda z: float(np.interp(z, P[:, 2], P[:, 1]))
qy = lambda z: float(np.interp(z, Q[:, 0], Q[:, 1])); QX, BACK = 3956, 3624; QR = road('quay_rd'); qr = lambda z: float(np.interp(z, QR[:, 2], QR[:, 1]))
tilt = lambda z: np.hypot(1, (rx(z + 20) - rx(z - 20)) / 40)
east, west = (lambda z: rx(z) + 32 * tilt(z)), (lambda z: rx(z) - 32 * tilt(z))
# ---- paving: tiles [x0, x1, z0, z1, y at (x0,z0), (x1,z0), (x0,z1), (x1,z1), thickness]
tiles = []
def rows(z0, z1, n): e = np.linspace(z0, z1, n + 1); return list(zip(e, e[1:]))
class Yard:                                   # east side; ends: height at the pier roads, reached over 28 studs
    def __init__(s, z0, z1, q, a=None, b=None): s.z0, s.z1, s.q, s.a, s.b = z0, z1, q, a, b   # q: west of Quay Road; from there on the paving is level across
    def side(s, z):
        n, f = ry(z) - .08, max(qy(z) + .08, qr(z) + .1)
        for h, t in ((s.a, (z - s.z0) / 28), (s.b, (s.z1 - z) / 28)):
            if h is not None and t < 1: t = max(t, 0); f = h + (f - h) * t; n = (h + n) / 2 + (n - (h + n) / 2) * t
        return n, max(f, qr(z) + .08)            # Quay Road must stay under the paving
    def y(s, x, z): n, f = s.side(z); e = east(z); return n + (f - n) * np.clip((x - e) / (s.q - e), 0, 1)
    def tile(s):
        cuts = [s.z0] + ([s.z0 + 28] if s.a else []); end = [s.z1 - 28, s.z1] if s.b else [s.z1]
        m = max(1, round((end[0] - cuts[-1]) / 32)); cuts = cuts[:-1] + list(np.linspace(cuts[-1], end[0], m + 1)) + end[1:]
        for a, b in zip(cuts, cuts[1:]):
            x0 = min(east(a), east(b)); xs = [x0, (x0 + s.q) / 2, s.q, (s.q + QX) / 2, QX]        # tucked a little under the road, never beside it
            for u, v in zip(xs, xs[1:]): tiles.append([u, v, a, b, s.y(u, a), s.y(v, a), s.y(u, b), s.y(v, b), 3])
look, north, south = Yard(206, 338, 3898, None, 18.45), Yard(382, 892, 3898, 18.47, None), Yard(2046, 2540, 3890)
for k in (look, north, south): k.tile()
class Strip:                                  # west side: road height in front, natural ground at the back
    def __init__(s, z0, z1): s.z0, s.z1 = z0, z1; s.k = np.linspace(z0, z1, max(3, round((z1 - z0) / 64)) + 1); s.g = np.array([ground(BACK, z) + .15 for z in s.k])
    def y(s, x, z):
        b = float(np.interp(z, s.k, s.g)); n = ry(z) - .08; e = west(z); return n + (b - n) * np.clip((e - x) / (e - BACK), 0, 1)
    def tile(s):
        for a, b in rows(s.z0, s.z1, round((s.z1 - s.z0) / 32)):
            x1 = max(west(a), west(b)); xs = np.linspace(BACK, x1, 4)
            for u, v in zip(xs, xs[1:]): tiles.append([u, v, a, b, s.y(u, a), s.y(v, a), s.y(u, b), s.y(v, b), 6])
wn, wm, ws = Strip(96, 738), Strip(846, 912), Strip(2284, 2724)
wm.g[-1] = ws.g[0] = 8.05
wm.k = np.array([846, 868, 890, 912.]); wm.g = np.array([ground(BACK, z) + .15 for z in wm.k]); wm.g[-1] = 8.05
for k in (wn, wm, ws): k.tile()
class Patch:                                  # between two edges that are not straight: tucked a little under the road beside it
    def __init__(s, z0, z1, l, h, yl, yh, n): s.z0, s.z1, s.l, s.h, s.yl, s.yh, s.n = z0, z1, l, h, yl, yh, n
    def y(s, x, z): a, b = s.l(z), s.h(z); return s.yl(z) + (s.yh(z) - s.yl(z)) * np.clip((x - a) / max(b - a, 1), 0, 1)
    def tile(s):
        for a, b in rows(s.z0, s.z1, s.n):
            x0, x1 = min(s.l(a), s.l(b)), max(s.h(a), s.h(b)); m = (x0 + x1) / 2
            for u, v in ((x0, m), (m, x1)): tiles.append([u, v, a, b, s.y(u, a), s.y(v, a), s.y(u, b), s.y(v, b), 3])
qx = lambda z: float(np.interp(z, QR[:, 2], QR[:, 0])); qt = lambda z: np.hypot(1, (qx(z + 8) - qx(z - 8)) / 16)
wedge = Patch(70, 206, east, lambda z: qx(z) - 24 * qt(z), lambda z: ry(z) - .08, lambda z: qr(z) - .08, 6)          # between the two roads in the north
corner = Patch(2540, 2664, lambda z: qx(z) + 24 * qt(z), lambda z: QX, lambda z: qr(z) - .08, lambda z: qy(z) + .08, 10)  # beside the bend of Quay Road in the south
wedge.tile(); corner.tile()
# ---- warehouses on level bases, petrol station
items, bases = [], []
def stand(model, z, w, dp, gap, strip, plinth=2.0):
    s = (rx(z + 65) - rx(z - 65)) / 130; n = np.array([-1, s]) / np.hypot(1, s); c = np.array([rx(z), z]) + n * (32 + gap + dp / 2); f = -n; t = np.array([-f[1], f[0]])
    co = [c + t * i * w / 2 + f * j * dp / 2 for i in (-1, 1) for j in (-1, 1)]; ys = [strip.y(*q) for q in co]; y = max(ys) + (.05 if plinth else .1)
    items.append([model, round(c[0], 2), round(y, 2), round(z + n[1] * (32 + gap + dp / 2), 2), round(f[0], 5), round(f[1], 5)])
    bases.append([round(c[0], 2), round(y, 2), round(c[1], 2), round(f[0], 5), round(f[1], 5), w, dp, round(y - min(ys) + 3, 2)]); return Polygon([co[0], co[1], co[3], co[2]]), y - min(ys)
F = []
for z in (178, 344, 510, 664): F.append((z, *stand('Dock_Warehouse', z, 132, 80, 16, wn)))
F.append((2350, *stand('Dock_Warehouse', 2350, 132, 80, 16, ws)))
for z in (2497, 2652): F.append((z, *stand('Dock_Warehouse', z, 132, 80, 16, ws)))
# petrol station: in the open beside the containers, at Pier 2, across from the road into the city; it lies on the paving (1 % slope), cars roll on from every side
SX, SZ, FX, FZ = 3870, 828, 59, 52     # FX, FZ: half size of its clean forecourt, one smooth slab (owner: clean paved ground under every petrol station)
g = [(a, b, north.y(SX + a, SZ + b)) for a in np.linspace(-FX, FX, 9) for b in np.linspace(-FZ, FZ, 9)]
A = np.array([[1, a, b] for a, b, _ in g]); k0, kx, kz = np.linalg.lstsq(A, np.array([h for *_, h in g]), rcond=None)[0]; off = np.array([h for *_, h in g]) - A @ [k0, kx, kz]
top = k0 + max(off.max(), 0) + .04; forecourt = [SX, round(top, 3), SZ, round(kx, 5), round(kz, 5), FX * 2, FZ * 2]
items.append(['Petrol_Station', SX, round(top + .02, 3), SZ, -1, 0, round(kx, 5), round(kz, 5)]); station = box(SX - 46.5, SZ - 36, SX + 46.5, SZ + 36)
print('forecourt: over the paving at most', round(top - k0 - off.min(), 2), 'to Docks Road', round(SX - FX - max(east(SZ - FZ), east(SZ + FZ)), 1))
print('station: paving off its plane', off.min().round(2), off.max().round(2), 'slope', round(kx, 3), round(kz, 3), 'to Docks Road', round(SX - 46.5 - east(SZ), 1), 'to the quay', QX - SX - 46.5, 'to Pier 2', round(LineString([(p[0], p[2]) for p in R['pier_2']['points']] + [(q[0], q[2]) for q in R['pier_2_br1']['points']]).buffer(24).distance(station), 1))
# ---- containers: the same rows as in the approved yard
cont, blocks = [], []
CR = [(2160,), (2420,)]; cranes = []
for (z,) in CR: y = min(south.y(x, zz) for x in (3885, 3954) for zz in (z - 15, z + 15)) - .05; cranes.append([3919.5, round(y, 2), z])
legs = unary_union([box(x - 5, z - 15.7, x + 5, z + 15.7) for _, _, z in cranes for x in (3890, 3949)])
spawns = [(3909, 2502)]
def fill(yard, za, zb, xs, keep, left=None):
    for r, x in enumerate(xs):
        z = za + (r % 2) * 24 + random.uniform(0, 10)
        while z < zb - 21:
            m = random.choices((1, 2, 3, 4), (12, 34, 34, 20))[0]; ok = False
            while m and not ok:
                for n in ((2, 1) if random.random() < .8 else (1,)):
                    l, w = m * 22 - .3, n * 9.1 - .4; b = box(x - w / 2, z, x + w / 2, z + l)
                    if b.bounds[3] < zb and b.bounds[0] > (left(z, z + l) if left else max(east(z), east(z + l)) + 14) and b.distance(legs) >= 15 and b.distance(keep) > 0:
                        blocks.append(b); ok = True
                        for i in range(n):
                            for j in range(m):
                                cx_, cz = x + (i - (n - 1) / 2) * 9.1, z + l / 2 + (j - (m - 1) / 2) * 22
                                sx = (yard.y(cx_ + 4, cz) - yard.y(cx_ - 4, cz)) / 8; sz = (yard.y(cx_, cz + 10) - yard.y(cx_, cz - 10)) / 20
                                h = random.choices((1, 2, 3), (50, 43, 7))[0]
                                for q in range(h): cont.append([round(cx_, 2), round(yard.y(cx_, cz), 3), round(cz, 2), q, random.randrange(2), random.randrange(1, 5), round(sx, 5), round(sz, 5)])
                        z += l + random.choice((15, 16, 18, 20)); break
                if not ok: m -= 1
            if not ok: z += 4
nokeep = Point(0, 0)
fill(north, 418, 764, (3926, 3892, 3858, 3824), nokeep)
fill(look, 222, 322, (3926, 3866), nokeep)
fill(south, 2066, 2528, (3926, 3892), unary_union([Point(p).buffer(24) for p in spawns]))
fill(corner, 2546, 2650, (3938,), nokeep, lambda a, b: max(corner.l(a), corner.l(b)) + 4)
fill(wedge, 128, 196, (3862,), nokeep)
# ---- lamps, second ship
lamps = []
for k, zs in ((look, (214, 330)), (north, range(400, 890, 96)), (south, range(2070, 2540, 96))):
    for z in zs:
        if Point(3952.5, z).distance(legs) > 4: lamps.append([3952.5, round(k.y(3952.5, z), 2), z, -1])
for z in range(448, 880, 96): lamps.append([round(east(z) + 5, 1), round(north.y(east(z) + 5, z), 2), z, 1])
for (a, _, _), (b, _, _) in zip(F[:3], F[1:4]): z = (a + b) / 2; lamps.append([round(west(z) - 5, 1), round(wn.y(west(z) - 5, z), 2), z, -1])
for z in (2275, 2574): lamps.append([round(west(z) - 5, 1), round(ws.y(west(z) - 5, z), 2), z, -1])
d.update(version='v3', more=dict(tiles=[[round(float(v), 3) for v in t] for t in tiles], containers=cont, items=items, bases=bases, forecourts=[forecourt], cranes=cranes, ships=[[4012, -9, 640]], lamps=lamps, wall=[206, 2692], rails=[206, 2540], west_rails=[[96, 738], [846, 912], [2284, 2724]]))
# two tight spots found in M6b
old = len(d['containers']); d['containers'] = [c for c in d['containers'] if not (c[0] > 3930 and 1550 < c[2] < 1640)]
for l in d['lamps']:
    if l[1] == 1872: l[0] = round(east(1872) + 2.5, 1)
json.dump(d, open(D + 'docks.json', 'w'), separators=(',', ':'))
# ---- checks
U = unary_union(blocks); print('tiles', len(tiles), 'containers', len(cont), 'in yard before/after', old, len(d['containers']), 'lamps', len(lamps), 'file KB', os.path.getsize(D + 'docks.json') // 1024)
T = np.array(tiles); print('twist in a tile max', np.abs(T[:, 4] + T[:, 7] - T[:, 5] - T[:, 6]).max().round(2), 'steepest', max(abs(t[6] - t[4]) / (t[3] - t[2]) for t in tiles).__round__(3))
print('paving over Quay Road', [(round(min(k.y(x, z) - float(np.interp(z, road('quay_rd')[:, 2], road('quay_rd')[:, 1])) for x in (3904, 3930, 3952) for z in range(int(k.z0), int(k.z1), 8)), 2)) for k in (look, north, south)])
print('base heights over the paving', [(z, round(h, 1)) for z, _, h in F]); print('gaps', [round(a[1].distance(b[1]), 1) for a, b in zip(F, F[1:])], 'to road', [round(f.distance(LineString(P[:, [0, 2]]).buffer(32)), 1) for _, f, _ in F], 'behind', [round(f.bounds[0] - BACK) for _, f, _ in F])
print('last old warehouse to the new one', round(F[4][1].bounds[1] - 2204 - 66, 1)); print('containers to station', round(unary_union(blocks).distance(station), 1), 'warehouses to station', round(min(f.distance(station) for _, f, _ in F)), 'lamps to station', round(min(station.distance(Point(l[0], l[2])) for l in lamps), 1))
car = 4.7
for nm, k in (('north', north), ('south', south)):
    A = Polygon([(east(z) - 10, z) for z in np.arange(k.z0, k.z1, 8)] + [(3955 - car, z) for z in np.arange(k.z0, k.z1, 8)[::-1]]); lp = unary_union([Point(l[0], l[2]).buffer(.8) for l in lamps]); fr = A.difference(unary_union([U, legs, lp]).buffer(car)); g = sorted(getattr(fr, 'geoms', [fr]), key=lambda g: -g.area); print(nm, 'free for cars joined', round(g[0].area / fr.area, 3), 'cut off', [(round(q.area), [round(v) for v in q.representative_point().coords[0]]) for q in g[1:] if q.area > 20])
print('lamps to containers', round(min(U.distance(Point(l[0], l[2])) for l in lamps), 1), 'spawn to container', round(U.distance(Point(spawns[0])), 1), 'overlap', round(sum(b.area for b in blocks) - U.area, 2))
s = box(3957.5, 430, 4066.5, 850); print('ship to pier roads', [(i, round(s.distance(LineString([(p[0], p[2]) for p in R[i]['points']]).buffer(24)), 1)) for i in ('pier_1_br1', 'pier_2_br1')])
for i, r in R.items():
    if i in ('docks_rd', 'quay_rd'): continue
    l = LineString([(p[0], p[2]) for p in r['points']]).buffer(r['width'] / 2)
    for t0, t1 in ((96, 738), (846, 912), (2284, 2724)):
        a = l.intersection(box(BACK, t0, 3730, t1)).area
        if a > 1 and r['mode'] != 'elevated': print('road on strip', i, round(a), t0)
print('containers to forecourt', round(unary_union(blocks).distance(box(SX - FX, SZ - FZ, SX + FX, SZ + FZ)), 1), 'lamps in it', [l for l in lamps if abs(l[0] - SX) < FX + 1 and abs(l[2] - SZ) < FZ + 1])

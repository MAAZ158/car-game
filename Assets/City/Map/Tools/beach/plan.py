import numpy as np, json, math
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP, Circle
from scipy.interpolate import PchipInterpolator, splprep, splev
from scipy.ndimage import gaussian_filter
from shapely.geometry import LineString, Polygon, Point, box, MultiPolygon
from shapely.ops import unary_union
from shapely.prepared import prep
from shapely import affinity
from shapely.geometry.polygon import orient
from matplotlib.path import Path
from matplotlib.patches import PathPatch
rng = np.random.default_rng(11)
D = '/home/claude/car-game/Assets/City/Map/Data/'
R = json.load(open(D + 'roads.json')); R = R['roads'] if isinstance(R, dict) else R
def spl(P, n=160):
    P = np.array(P, float); t, _ = splprep(P.T, s=0, k=min(3, len(P) - 1)); return np.array(splev(np.linspace(0, 1, n), t)).T
base = PchipInterpolator([-4760, -4000, -3500, -3000, -2500, -2000, -1500, -1250, -1120], [4225, 4285, 4312, 4368, 4436, 4520, 4600, 4650, 4700])
xs = np.arange(-4760, -1118, 10.)
sh = base(xs) + 14 * np.sin(xs / 210) + 8 * np.sin(xs / 83 + 1) + 5 * np.sin(xs / 37)
shore = list(zip(xs, sh))
cove = spl([(-1120, 4700), (-1085, 4610), (-1030, 4545), (-950, 4530), (-880, 4560), (-850, 4640), (-845, 4790)], 50)
sea = Polygon(shore + [tuple(p) for p in cove[1:]] + [(-845, 4790), (-4760, 4790)]).buffer(0)
isle = affinity.rotate(affinity.scale(Point(-2760, 4650).buffer(1, 40), 78, 52), -12); isle = Polygon([(x + rng.normal(0, 4), z + rng.normal(0, 4)) for x, z in isle.exterior.coords[:-1]]).buffer(6).buffer(-3)
street = spl([(-950, 4354), (-1120, 4392), (-1330, 4372), (-1620, 4300), (-2000, 4222), (-2450, 4140), (-2950, 4088), (-3450, 4046), (-3900, 4052), (-4200, 4010), (-4370, 3900), (-4425, 3760), (-4433, 3650)], 400)
St = LineString(street)
links = [spl([(-2830, 4098), (-2838, 4040), (-2872, 3985), (-2880, 3900), (-2850, 3800), (-2835, 3690)]), spl([(-1690, 4284), (-1700, 4200), (-1665, 4080), (-1690, 3960), (-1745, 3905)])]
lanes = [spl(p) for p in ([(-950, 4350), (-840, 4395), (-700, 4380), (-560, 4415), (-400, 4390), (-230, 4410), (-80, 4378), (80, 4360), (215, 4335)],
    [(-905, 4215), (-800, 4185), (-650, 4205), (-500, 4180), (-330, 4210), (-170, 4190), (-20, 4230), (60, 4300), (80, 4360)],
    [(-880, 4520), (-760, 4505), (-640, 4530), (-480, 4500), (-330, 4525), (-170, 4495), (-30, 4470), (-20, 4420), (-35, 4382)],
    [(-845, 4625), (-700, 4640), (-540, 4625), (-370, 4655), (-210, 4625), (-120, 4560), (-110, 4494)],
    [(-800, 4186), (-815, 4290), (-790, 4390)], [(-650, 4205), (-620, 4300), (-648, 4390)], [(-470, 4184), (-500, 4290), (-470, 4398)], [(-330, 4210), (-300, 4310), (-318, 4398)], [(-150, 4192), (-175, 4300), (-150, 4394)],
    [(-700, 4381), (-725, 4450), (-700, 4512)], [(-560, 4415), (-540, 4460), (-565, 4514)], [(-400, 4390), (-425, 4450), (-400, 4510)], [(-230, 4410), (-250, 4460), (-225, 4505)],
    [(-620, 4528), (-645, 4580), (-620, 4634)], [(-480, 4500), (-455, 4570), (-475, 4632)], [(-320, 4524), (-345, 4590), (-325, 4650)],
    [(-905, 4215), (-900, 4160), (-912, 4130)], [(-950, 4354), (-905, 4440), (-880, 4520), (-845, 4625)])]
LN = unary_union([LineString(l).buffer(13) for l in lanes])
old = unary_union([LineString([(q[0], q[-1]) for q in r['points']]).buffer(r['width'] / 2, cap_style=2) for r in R if any(q[-1] > 3500 and q[0] < 500 for q in r['points'])])
drive = [(x, z - 34) for x, z in zip(xs, gaussian_filter(sh, 6)) if -4420 < x < -1330]
pier = box(-3872, 4070, -3828, 4625); head = box(-3925, 4600, -3775, 4680)
cause = LineString(spl([(-2660, 4098), (-2675, 4250), (-2690, 4400), (-2715, 4520), (-2745, 4605)])).buffer(14)
parking = Polygon([(-3330, 4075), (-3010, 4106), (-3016, 4176), (-3336, 4146)])
ALL = prep(unary_union([St.buffer(36), LN.buffer(3), old.buffer(8), parking.buffer(8), pier.buffer(10), cause.buffer(10)] + [LineString(l).buffer(28) for l in links]))
f, a = plt.subplots(figsize=(26, 8), dpi=100); f.patch.set_facecolor('#f4efe4')
def poly(P, c, z=1, **k):
    for g in getattr(P, 'geoms', [P]):
        if g.is_empty: continue
        g = orient(g); rs = [np.array(g.exterior.coords)] + [np.array(h.coords) for h in g.interiors]
        cd = np.concatenate([[1] + [2] * (len(q) - 2) + [79] for q in rs]); a.add_patch(PathPatch(Path(np.concatenate([q[:, :2] for q in rs]), cd), fc=c, ec=k.get('ec', 'none'), lw=k.get('lw', 0), zorder=z, alpha=k.get('alpha', 1)))
a.add_patch(MP([(-4760, 3560), (420, 3560), (420, 4800), (-4760, 4800)], fc='#b9c08a', zorder=0))
poly(box(-4760, 3560, -2050, 3965), '#a9a599', .5)  # factories
n = 260; X, Z = np.meshgrid(np.linspace(-4760, 420, 2600), np.linspace(3560, 4800, 620)); tex = gaussian_filter(rng.normal(size=X.shape), (3, 7)) * 6
sand = Polygon([(-4760, 4000)] + [(x, z + 22) for x, z in street[::-1] if x > -4350] + [(-985, 4385), (-960, 4470), (-1010, 4560), (-1120, 4710)] + shore[::-1]).buffer(0)
poly(sand, '#ead7a8', 1)
for k in range(1500):
    x = rng.uniform(-4740, -1120); z = rng.uniform(4000, 4680)
    if sand.contains(Point(x, z)): a.plot([x, x + rng.uniform(15, 50)], [z, z + rng.uniform(-3, 5)], color='#d9c08a', lw=.7, zorder=1.1, alpha=.6)
poly(sea, '#1f6f8f', 2)
for d, c in ((150, '#2a8aa3'), (110, '#3a9fb0'), (75, '#56b5bd'), (45, '#7fcdcb'), (22, '#ade0d6')):
    poly(sea.intersection(unary_union([LineString(shore).buffer(d), LineString(cove).buffer(d * .45), isle.buffer(d * .5)])), c, 2.1 + (150 - d) / 1000)
wet = LineString(shore).buffer(62).difference(sea).intersection(sand.buffer(5)); poly(wet, '#c9ac78', 1.5); poly(LineString(shore).buffer(22).difference(sea), '#b2956a', 1.6)
for d, w, al in ((4, 3, .95), (30, 2, .75), (62, 1.6, .55)):
    for s in range(0, len(xs) - 30, 26):
        L = int(rng.integers(14, 25)); a.plot(xs[s:s + L], sh[s:s + L] + d + 4 * np.sin(np.arange(L) / 3 + s), color='white', lw=w, alpha=al, zorder=2.5)
poly(isle.buffer(8), '#6f6a62', 3); poly(isle, '#8d9a63', 3.1); poly(cause, '#c9c1b1', 3.2, ec='#7b7468', lw=1)
poly(old, '#5a5d63', 4)
for l in links: poly(LineString(l).buffer(22), '#6a6d72', 4)
poly(St.buffer(27), '#e4dccb', 4); poly(St.buffer(20), '#6a6d72', 4.1); a.plot(*street.T, color='#f0e6c8', lw=1, ls=(0, (8, 8)), zorder=4.2)
poly(LN, '#8b8378', 4.05)
p = np.array(drive); a.plot(*(p + [0, -9]).T, color='#7d6242', lw=1.4, zorder=3, alpha=.8); a.plot(*(p + [0, 3]).T, color='#7d6242', lw=1.4, zorder=3, alpha=.8)
for x in (-4330, -3560, -2380, -1400):
    i = np.argmin(abs(street[:, 0] - x)); q = min(drive, key=lambda t: abs(t[0] - x)); g = spl([street[i], ((street[i][0] + q[0]) / 2 + 14, (street[i][1] + q[1]) / 2), q], 30); a.plot(*g.T, color='#8b6f4a', lw=7, zorder=2.9, alpha=.55, solid_capstyle='round')
poly(pier, '#9a7650', 5, ec='#5c432b', lw=1); poly(head, '#9a7650', 5, ec='#5c432b', lw=1)
for z in range(4230, 4620, 14): a.plot([-3872, -3828], [z, z], color='#7d5d3c', lw=.6, zorder=5.1)
poly(parking, '#77797c', 4.3)
for t in np.linspace(.03, .97, 34):
    for o in (6, 62): x = -3330 + 320 * t; z = 4075 + 31 * t + o; a.plot([x, x - 1], [z - 8, z + 8], color='white', lw=.8, zorder=4.4)
for t in np.linspace(.08, .92, 6): a.add_patch(MP(np.array(affinity.rotate(box(-3330 + 320 * t - 12, 4075 + 31 * t + 30, -3330 + 320 * t + 12, 4075 + 31 * t + 41), 5).exterior.coords), fc=['#d9703e', '#e7b04a', '#4f8f8b'][int(t * 9) % 3], ec='k', lw=.4, zorder=5))
# trees
def trees(n, x0, x1, z0, z1, test, cols, r=(7, 13), gap=13):
    out = []
    for _ in range(n * 12):
        x, z = rng.uniform(x0, x1), rng.uniform(z0, z1); q = Point(x, z)
        if ALL.intersects(q.buffer(7)) or not test(x, z) or any((x - u) ** 2 + (z - v) ** 2 < gap * gap for u, v in out): continue
        out.append((x, z)); s = rng.uniform(*r); a.add_patch(Circle((x + 3, z + 3), s, fc='k', alpha=.18, zorder=5.5)); a.add_patch(Circle((x, z), s, fc=cols[rng.integers(len(cols))], ec='#2c3b22', lw=.3, zorder=5.6))
        if len(out) >= n: break
    return len(out)
sz = PchipInterpolator(*np.array(sorted({round(x): z for x, z in street if x > -4360}.items())).T)
P = ['#3f5d34', '#4a6a3b', '#37522f', '#567545']
def belt(x, z): return -4340 < x < -1500 and sz(x) - (78 + 26 * math.sin(x / 130)) < z < sz(x) - 30 and z > 3960
c1 = trees(430, -4340, -1500, 3955, 4300, belt, P)
trees(60, -1480, -1010, 4110, 4350, lambda x, z: z < sz(x) - 32, P, gap=22)
# town
H = []; roofs = ['#4b5563', '#5b6472', '#6e4b3a', '#7b5a45', '#3f4a52', '#8a8f94', '#59493f']
def house(x, z, w, d, ang):
    b = affinity.rotate(affinity.translate(box(-w / 2, -d / 2, w / 2, d / 2), x, z), ang)
    if LN.buffer(3).intersects(b) or old.buffer(6).intersects(b) or sea.buffer(16).intersects(b) or any(b.buffer(4).intersects(h) for h in H): return
    H.append(b); q = np.array(b.exterior.coords); a.add_patch(MP(q + 4, fc='k', alpha=.2, zorder=5.2)); a.add_patch(MP(q, fc=roofs[rng.integers(7)], ec='#2b2b2b', lw=.5, zorder=5.3)); m = (q[0] + q[1]) / 2, (q[2] + q[3]) / 2; a.plot([(q[0][0] + q[3][0]) / 2, (q[1][0] + q[2][0]) / 2], [(q[0][1] + q[3][1]) / 2, (q[1][1] + q[2][1]) / 2], color='#ffffff55', lw=.8, zorder=5.4)
gz = Point(-560, 4300).buffer(48)
for l in lanes:
    L = LineString(l); t = 22
    while t < L.length - 14:
        q, r = L.interpolate(t), L.interpolate(t + 2); dx, dz = (r.x - q.x) / 2, (r.y - q.y) / 2; w = rng.uniform(26, 40); d = rng.uniform(26, 36)
        for s in (1, -1):
            x, z = q.x - dz * s * (18 + d / 2), q.y + dx * s * (18 + d / 2)
            if -900 < x < 50 and 4120 < z < 4700 and not gz.contains(Point(x, z)) and rng.random() < .97: house(x, z, w, d, math.degrees(math.atan2(dz, dx)) + rng.normal(0, 2))
        t += w + rng.uniform(4, 10)
HU = unary_union(H).buffer(5)
trees(150, -900, 190, 4090, 4745, lambda x, z: not HU.contains(Point(x, z)) and not sea.buffer(14).contains(Point(x, z)), ['#6c8a48', '#55753c', '#7d9a55', '#47663a'], r=(5, 10), gap=20)
trees(120, 60, 420, 4050, 4760, lambda x, z: x > 90, ['#f0c9d3', '#f6dde2', '#e7b3c2'], r=(9, 15), gap=22)
# beach houses, umbrellas, rocks, boats
for i, x in enumerate(np.linspace(-2420, -1800, 8)):
    z = sz(x) + 52; b = affinity.rotate(affinity.translate(box(-26, -15, 26, 15), x, z), 9); q = np.array(b.exterior.coords); a.add_patch(MP(q, fc=['#c96f4a', '#e0c27a', '#5f9a9a', '#d8d0bd'][i % 4], ec='#4a3626', lw=.8, zorder=5.3)); q2 = np.array(affinity.translate(b, 2, 24).exterior.coords); a.add_patch(MP(q2, fc='#b08a5c', ec='#6b4f30', lw=.6, zorder=5.2))
def clear(x, z): return sand.contains(Point(x, z)) and wet.distance(Point(x, z)) > 8 and not ALL.intersects(Point(x, z).buffer(5))
k = 0
while k < 85:
    x = rng.normal(-2080, 260); z = sz(min(max(x, -4300), -960)) + rng.uniform(105, 190)
    if clear(x, z): a.add_patch(Circle((x, z), 5, fc=['#d8574a', '#f2f0e6', '#e9b64d', '#3f8f9c'][rng.integers(4)], ec='#333', lw=.3, zorder=5.4)); k += 1
for x in (-3560, -3080, -2530, -1950, -1480): z = np.interp(x, xs, sh) - 95; a.add_patch(MP([(x - 7, z - 7), (x + 7, z - 7), (x + 7, z + 7), (x - 7, z + 7)], fc='#d8573c', ec='k', lw=.6, zorder=5.5))
def rocks(cx, cz, rx, rz, n):
    for _ in range(n):
        x, z, s = rng.normal(cx, rx), rng.normal(cz, rz), rng.uniform(4, 15); an = np.sort(rng.uniform(0, 6.28, 7)); a.add_patch(MP([(x + s * rng.uniform(.7, 1.1) * math.cos(t), z + s * .8 * math.sin(t)) for t in an], fc=['#6d6a65', '#827d75', '#58564f'][rng.integers(3)], ec='#3a3833', lw=.4, zorder=4.8))
rocks(-1235, 4655, 55, 28, 85); rocks(-2760, 4650, 80, 50, 36); rocks(-4680, 4225, 45, 22, 30)
for i in range(4): r = 40 + 10 * i; poly(affinity.scale(Point(-4560 + 150 * i, 4075 + 12 * (-1) ** i).buffer(1), 72, 30), '#dcc48f', 1.3, ec='#b79d66', lw=.8); poly(affinity.scale(Point(-4570 + 150 * i, 4068 + 12 * (-1) ** i).buffer(1), 42, 15), '#f3e4bd', 1.35)
for _ in range(260):
    x, z = rng.uniform(-4740, -4040), rng.uniform(4010, 4130)
    if not St.buffer(32).contains(Point(x, z)): a.plot([x, x + 3], [z, z - 9], color='#8b9a52', lw=1, zorder=1.45)
w = affinity.rotate(affinity.translate(Polygon([(-60, -11), (35, -13), (66, 0), (35, 13), (-60, 11)]), -4520, 4232), 14); poly(w, '#7c3f28', 5, ec='#3a1c12', lw=1)
for i, (x, z, r) in enumerate([(-1040, 4605, 80), (-1010, 4650, 70), (-965, 4590, 95), (-925, 4655, 88), (-975, 4700, 100)]): poly(affinity.rotate(affinity.translate(Polygon([(-17, -5), (10, -5), (19, 0), (10, 5), (-17, 5)]), x, z), r), ['#f2f2ee', '#3f7f94', '#c65a44'][i % 3], 5, ec='#333', lw=.6)
poly(LineString([(-1118, 4690), (-1092, 4740)]).buffer(7), '#a9a59c', 5)
a.add_patch(Circle((-2770, 4655), 13, fc='white', ec='#b23b2e', lw=4, zorder=6)); a.add_patch(Circle((-560, 4300), 20, fc='#a8b47e', ec='#b23b2e', lw=2, zorder=5.3))
for x, z in [(-3420, 4215), (-2950, 4240), (-2600, 4270), (-1700, 4440)]: a.add_patch(Circle((x, z), 15, fc='#ffb35544', ec='none', zorder=5)); a.add_patch(Circle((x, z), 5, fc='#e5642e', ec='#4a2a17', lw=1, zorder=5.2))
def num(n, x, z): a.add_patch(Circle((x, z), 25, fc='#1e2533', ec='white', lw=2, zorder=9)); a.text(x, z + 1, str(n), color='white', ha='center', va='center', fontsize=14, weight='bold', zorder=10)
for n, x, z in ((1, -3250, 4268), (2, -3850, 4640), (3, -2690, 4700), (4, -3170, 4045), (5, -2110, 4200), (6, -400, 4300), (7, -1010, 4500), (8, -4400, 4130), (9, -4610, 4265), (10, -1330, 4590), (11, -2230, 4182), (12, -3500, 4010)): num(n, x, z)
for t, x, z, r in (('Sakura Coast Highway', -3600, 3643, 0), ('NEW beach street', -2640, 4119, 6), ('Tekko Yard', -3350, 3790, 0), ('Yuhi town', -450, 4088, 0), ('Hanamori', 320, 4560, 0), ('SEA', -3250, 4560, 0), ('Beach Road', 238, 4130, 90)):
    a.text(x, z, t, fontsize=11 if t in ('Beach Road', 'NEW beach street') else 14, rotation=r if r == 90 else -r, ha='center', va='center', color='white' if t in ('Beach Road', 'SEA', 'Sakura Coast Highway', 'NEW beach street') else '#2b2b2b', weight='bold', style='italic' if t == 'SEA' else 'normal', zorder=9)
a.plot([-1450, -950], [3600, 3600], color='k', lw=4, zorder=9); a.text(-1200, 3625, '500 studs', ha='center', va='top', fontsize=12, zorder=9)
a.set_xlim(-4740, 420); a.set_ylim(4755, 3565); a.set_aspect('equal'); a.axis('off'); a.set_title('Yuhi Beach: first plan (drawing, nothing is built)', fontsize=24, weight='bold', loc='left', color='#1e2533', pad=12)
leg = ['1  Sand drive along the water (3,000 studs)', '2  Long wooden pier, cars allowed', '3  Lighthouse island with causeway', '4  Sunset car meet with food trucks', '5  Beach huts, umbrellas, volleyball', '6  Small fishing town, web of narrow lanes', '7  Little harbour', '8  Dunes with jumps', '9  Rusty shipwreck', '10  Rocks and tide pools', '11  New beach street', '12  Pine belt that hides the factories']
for i, t in enumerate(leg): f.text(.02 + .245 * (i // 3), .108 - .04 * (i % 3), t, fontsize=14.5, color='#1e2533')
plt.subplots_adjust(left=.01, right=.99, top=.93, bottom=.155); plt.savefig('plan.png'); print('houses', len(H), 'pines', c1, 'street', round(St.length), 'drive', round(LineString(drive).length), 'lanes', round(sum(LineString(l).length for l in lanes)))

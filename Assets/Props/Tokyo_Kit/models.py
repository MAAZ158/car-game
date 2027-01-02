# Tokyo fronts: new looks for the seven common Shinbaya buildings, same footprint, same height. Each has three meshes:
# Walls (stays inside the footprint, box collision), Details (pipes, AC units, rails, sign boxes: no collision, hidden far away), Lit (windows, shops, signs: one picture with a glow mask).
# Blender metres, front = -Y, foot = 0.
import bpy, math, json, random
J = json.load(open('/home/claude/tokyo/cells.json')); CELL, WALL = J['cells'], {n: i for i, n in enumerate(J['walls'])}
S = 2048; BAY, FL = 3.3, 3.1
class M:
    def __init__(s): s.v = []; s.f = []; s.u = []
    def q(s, p, uv): i = len(s.v); s.v += p; s.f.append((i, i + 1, i + 2, i + 3)); s.u += uv
    def obj(s, name, mat):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); l = me.uv_layers.new(name='UVMap'); [setattr(l.data[i], 'uv', u) for i, u in enumerate(s.u)]; o = bpy.data.objects.new(name, me); me.materials.append(mat); bpy.context.scene.collection.objects.link(o); return o
class House:
    def __init__(s, w, d, h, seed): s.w, s.d, s.h = w, d, h; s.W, s.D, s.L = M(), M(), M(); s.r = random.Random(seed)
    # a side is (origin x, y, direction along, outward normal); u runs to the right seen from outside, z up, o = outwards
    def side(s, k): w, d = s.w / 2, s.d / 2; return {'F': ((-w, -d), (1, 0), (0, -1), s.w), 'R': ((w, -d), (0, 1), (1, 0), s.d), 'B': ((w, d), (-1, 0), (0, 1), s.w), 'L': ((-w, d), (0, -1), (-1, 0), s.d)}[k]
    def P(s, k, u, z, o=0): (x, y), a, n, _ = s.side(k); return (x + a[0] * u + n[0] * o, y + a[1] * u + n[1] * o, z)
    def wuv(s, m, a, b, c, d):  # part of a wall field, 0..1 of a bay and a floor
        i = WALL[m]; cx, cy = i % 4 * 512, i // 4 * 512; e = 3; X = lambda t: (cx + e + t * (512 - 2 * e)) / S; Y = lambda t: 1 - (cy + 512 - e - t * (512 - 2 * e)) / S; return [(X(a), Y(c)), (X(b), Y(c)), (X(b), Y(d)), (X(a), Y(d))]
    def luv(s, key): x, y, w, h = CELL[key]; e = 2; return [((x + e) / S, 1 - (y + h - e) / S), ((x + w - e) / S, 1 - (y + h - e) / S), ((x + w - e) / S, 1 - (y + e) / S), ((x + e) / S, 1 - (y + e) / S)]
    def wall(s, k, u0, u1, z0, z1, m, o=0, mesh=None):  # cut at the bays so that the picture repeats
        if u1 - u0 < .01 or z1 - z0 < .01: return
        us = [u0] + [i * BAY for i in range(1, 40) if u0 + .02 < i * BAY < u1 - .02] + [u1]; zs = [z0] + [i * FL for i in range(1, 60) if z0 + .02 < i * FL < z1 - .02] + [z1]
        for a, b in zip(us, us[1:]):
            for c, d in zip(zs, zs[1:]): i, j = math.floor((a + b) / 2 / BAY), math.floor((c + d) / 2 / FL); (mesh or s.W).q([s.P(k, a, c, o), s.P(k, b, c, o), s.P(k, b, d, o), s.P(k, a, d, o)], s.wuv(m, a / BAY - i, b / BAY - i, c / FL - j, d / FL - j))
    def lit(s, k, u0, u1, z0, z1, key, o): s.L.q([s.P(k, u0, z0, o), s.P(k, u1, z0, o), s.P(k, u1, z1, o), s.P(k, u0, z1, o)], s.luv(key))
    def box(s, k, u0, u1, z0, z1, o0, o1, m, mesh=None, back=False):
        me = mesh or s.D; P = lambda u, z, o: s.P(k, u, z, o); c = lambda a, b: s.wuv(m, 0, min(1, a / BAY), 0, min(1, b / FL)); w, h, t = u1 - u0, z1 - z0, o1 - o0
        me.q([P(u0, z0, o1), P(u1, z0, o1), P(u1, z1, o1), P(u0, z1, o1)], c(w, h)); me.q([P(u1, z0, o1), P(u1, z0, o0), P(u1, z1, o0), P(u1, z1, o1)], c(t, h)); me.q([P(u0, z0, o0), P(u0, z0, o1), P(u0, z1, o1), P(u0, z1, o0)], c(t, h)); me.q([P(u0, z1, o1), P(u1, z1, o1), P(u1, z1, o0), P(u0, z1, o0)], c(w, t)); me.q([P(u0, z0, o0), P(u1, z0, o0), P(u1, z0, o1), P(u0, z0, o1)], c(w, t))
        if back: me.q([P(u1, z0, o0), P(u0, z0, o0), P(u0, z1, o0), P(u1, z1, o0)], c(w, h))
    def window(s, k, u0, u1, z0, z1, key, m, deep=.22):  # set back, with reveals and a sill; high up flat, nobody sees the depth there
        P = s.P
        if z0 > 26: s.lit(k, u0, u1, z0, z1, key, 0); return
        c = s.wuv(m, 0, .1, .1, .5); s.lit(k, u0, u1, z0, z1, key, -deep)
        s.W.q([P(k, u0, z0, 0), P(k, u0, z0, -deep), P(k, u0, z1, -deep), P(k, u0, z1, 0)], c); s.W.q([P(k, u1, z0, -deep), P(k, u1, z0, 0), P(k, u1, z1, 0), P(k, u1, z1, -deep)], c); s.W.q([P(k, u0, z1, -deep), P(k, u1, z1, -deep), P(k, u1, z1, 0), P(k, u0, z1, 0)], c); s.W.q([P(k, u0, z0, 0), P(k, u1, z0, 0), P(k, u1, z0, -deep), P(k, u0, z0, -deep)], c)
    def holes(s, k, z0, z1, hs, m):  # wall of one floor with openings hs = [(u0, u1, z0, z1, key)]
        u = 0; W = s.side(k)[3]
        if z0 > 26: s.wall(k, 0, W, z0, z1, m); [s.lit(k, a, b, c, d, key, .03) for a, b, c, d, key in hs]; return
        for a, b, c, d, key in hs: s.wall(k, u, a, z0, z1, m); s.wall(k, a, b, z0, c, m); s.wall(k, a, b, d, z1, m); s.window(k, a, b, c, d, key, m); u = b
        s.wall(k, u, W, z0, z1, m)
    def win(s, mood): return "win%d" % s.r.choices(range(16), [(1.7, .2, .6)[mood]] * 3 + [(.5, 2.4, .5)[mood]] * 3 + [(.3, .2, 2.4)[mood]] * 3 + [(1.9, 2.0, 1.0)[mood]] * 5 + [(1.7, .2, .6)[mood], (.5, 2.4, .5)[mood]])[0]
    def ac(s, k, u, z, o=0): s.box(k, u, u + .85, z, z + .62, o + .06, o + .40, 'white_panel'); s.D.q([s.P(k, u + .08, z + .05, o + .405), s.P(k, u + .60, z + .05, o + .405), s.P(k, u + .60, z + .57, o + .405), s.P(k, u + .08, z + .57, o + .405)], s.wuv('black_metal', .1, .4, .1, .5))
    def pipe(s, k, u, z0, z1, t=.11, m='metal'): s.box(k, u, u + t, z0, z1, .03, .03 + t, m)
    def blade(s, k, u, z0, h, i, out=1.0):  # a sign box standing out from the wall, lit on both sides
        w = h * .32; a, b = .18, .18 + w; s.box(k, u, u + .24, z0 - .05, z0 + h + .05, a - .04, b + .04, 'black_metal', back=True); key = s.luv('blade%d' % (i % 16)); P = s.P
        s.L.q([P(k, u - .012, z0, a), P(k, u - .012, z0, b), P(k, u - .012, z0 + h, b), P(k, u - .012, z0 + h, a)], key); s.L.q([P(k, u + .252, z0, b), P(k, u + .252, z0, a), P(k, u + .252, z0 + h, a), P(k, u + .252, z0 + h, b)], key)
        for z in (z0 + .25, z0 + h - .3): s.box(k, u + .07, u + .17, z, z + .08, 0, a, 'metal')
    def rail(s, k, u0, u1, z, o, solid):
        s.box(k, u0, u1, z - .16, z, 0, o, 'slab_edge')
        if solid: s.box(k, u0, u1, z, z + 1.05, o - .09, o, solid); [s.box(k, u, u + .09, z, z + 1.05, 0, o, solid) for u in (u0, u1 - .09)]
        else:
            s.box(k, u0, u1, z + 1.0, z + 1.07, o - .07, o, 'metal'); n = max(3, int((u1 - u0) / (.55 if s.h < 30 else 1.1))); [s.box(k, u0 + (u1 - u0 - .04) * i / n, u0 + (u1 - u0 - .04) * i / n + .04, z, z + 1.0, o - .055, o - .015, 'metal') for i in range(n + 1)]
    WORD = {0: [0, 6, 15], 1: [1, 11], 2: [9, 13], 3: [5, 12], 4: [7], 5: [4, 14], 6: [8], 7: [3, 15]}  # boards that fit the shop behind them
    def shopfront(s, k, kinds, m, fasc):  # the ground floor: shopfronts side by side, sign band above, awnings
        W = s.side(k)[3]; n = len(kinds); g = .32; z1 = 3.15; cw = (W - g * (n + 1)) / n; u = g; s.wall(k, 0, g, 0, 4.1, m); 
        for i, c in enumerate(kinds):
            s.wall(k, u, u + cw, 0, .10, 'dark_stone'); s.wall(k, u, u + cw, z1, 4.1, m); s.window(k, u, u + cw, .10, z1, 'shop%d' % c, 'black_metal', .30); s.wall(k, u + cw, u + cw + g, 0, 4.1, m)
            f = s.r.choice(s.WORD[c]); s.box(k, u + .05, u + cw - .05, 3.28, 3.28 + min(.95, cw / 5.8), 0, .20, 'black_metal'); s.lit(k, u + .10, u + cw - .10, 3.33, 3.23 + min(.95, cw / 5.8), 'fascia%d' % f, .212)
            if s.r.random() < .55: aw = s.r.choice(['black_metal', 'green_tile', 'brown_tile', 'metal']); z = z1 + .08; P = s.P; c_ = s.wuv(aw, 0, 1, 0, .4); s.D.q([P(k, u, z - .42, .95), P(k, u + cw, z - .42, .95), P(k, u + cw, z + .04, 0), P(k, u, z + .04, 0)], c_); s.D.q([P(k, u + cw, z - .42, .95), P(k, u, z - .42, .95), P(k, u, z + .02, 0), P(k, u + cw, z + .02, 0)], c_); s.box(k, u, u + cw, z - .58, z - .42, .92, .95, aw)
            u += cw + g
        return 4.1
    def roof(s, top, m, kit=True):
        w, d, r = s.w, s.d, s.r; s.W.q([(-w / 2, -d / 2, top), (w / 2, -d / 2, top), (w / 2, d / 2, top), (-w / 2, d / 2, top)], s.wuv('roof', 0, 1, 0, 1)); pz = min(1.0, s.h - top) 
        for k in 'FRBL': L = s.side(k)[3]; s.wall(k, 0, L, top, top + pz, m); P = s.P; s.W.q([P(k, L, top, -.18), P(k, 0, top, -.18), P(k, 0, top + pz, -.18), P(k, L, top + pz, -.18)], s.wuv('concrete', 0, 1, 0, .3)); s.W.q([P(k, 0, top + pz, 0), P(k, L, top + pz, 0), P(k, L, top + pz, -.18), P(k, 0, top + pz, -.18)], s.wuv('metal', 0, 1, 0, .06))
        if not kit: return
        B = lambda x0, x1, y0, y1, z0, z1, mm: s.box('F', x0 + w / 2, x1 + w / 2, z0, z1, -y1 - d / 2, -y0 - d / 2, mm, back=True)
        a = r.choice([-1, 1]); B(*sorted((a * w * .06, a * w * .40)), d * .05, d * .40, top, top + 2.7, 'concrete'); n = max(2, int(w * d / 45))
        for i in range(n): x, y = -a * w * r.uniform(.1, .30), d * r.uniform(-.36, .36); B(x - .5, x + .5, y - .4, y + .4, top + .15, top + r.uniform(1.0, 1.7), r.choice(['white_panel', 'metal', 'white_panel']))
        if r.random() < .6: x, y = a * w * .22, d * .22; B(x - .9, x + .9, y - .9, y + .9, top + 3.2, top + 5.0, r.choice(['metal', 'white_panel'])); [B(x + i * .7 - .06, x + i * .7 + .06, y + j * .7 - .06, y + j * .7 + .06, top + 2.7, top + 3.2, 'black_metal') for i in (-1, 1) for j in (-1, 1)]
        if r.random() < .7: x, y = -a * w * .3, d * .3; B(x - .03, x + .03, y - .03, y + .03, top, top + 5.5, 'metal'); [B(x - .5 + i * .1, x + .5 - i * .1, y - .02, y + .02, top + 4.2 + i * .35, top + 4.24 + i * .35, 'metal') for i in range(4)]
# ---- the looks
def common_sides(b, floors, z, fh, m, mood, sides='RBL', dens=.5):
    for k in sides:
        W = b.side(k)[3]; b.wall(k, 0, W, 0, z, 'concrete' if m not in ('dark_stone', 'glass_dark') else m); n = int(W // BAY)
        for f in range(floors):
            hs = []
            for i in range(n):
                if b.r.random() < dens: u = (i + .5) * W / n; ww = b.r.choice([.9, 1.3, 1.6]); hs.append((u - ww / 2, u + ww / 2, z + f * fh + 1.0, z + f * fh + 2.35, b.win(mood)))
            b.holes(k, z + f * fh, z + (f + 1) * fh, hs, m)
            for i in range(n):
                if b.r.random() < (.42 if f < 7 else .1): b.ac(k, (i + .1) * W / n, z + f * fh + .15)
        for _ in range(3 if W > 9 else 2): b.pipe(k, b.r.uniform(.2, W - .4), .1, z + floors * fh, b.r.choice([.09, .13, .17]))
        if k == 'B' or (k == 'R' and W > 9 and b.r.random() < .5):  # duct of a kitchen, up the wall
            u = b.r.uniform(W * .55, W * .8); b.box(k, u, u + .55, 2.6, z + floors * fh + .6, .08, .55, 'metal')
def build(kind, v, w, d, h):
    b = House(w, d, h, (sum(map(ord, kind)) * 31 + v * 7)); r = b.r; tower = h > 60
    look = {'Slim': ['tenants', 'flats', 'tenants', 'strips', 'flats', 'tenants'], 'Shops': ['tenants', 'strips', 'flats', 'tenants', 'glass'], 'Corner': ['glass', 'tenants', 'strips', 'tenants'], 'Hotel': ['flats', 'hotel', 'hotel'], 'Office': ['strips', 'glass', 'office'], 'Tower': ['office', 'glass', 'strips'], 'High': ['glass', 'office']}[kind][v]
    walls = {'tenants': ['grey_tile', 'concrete', 'brown_tile', 'white_panel', 'dark_stone', 'red_brick'], 'flats': ['cream_tile', 'sand_tile', 'brown_tile', 'beige_plaster', 'white_panel'], 'strips': ['white_panel', 'concrete', 'grey_tile', 'green_tile'], 'glass': ['glass_dark'], 'hotel': ['brown_tile', 'cream_tile', 'dark_stone'], 'office': ['concrete', 'white_panel', 'grey_tile', 'dark_stone']}[look]; m = walls[(v * 2 + len(kind)) % len(walls)]; lobby = 'dark_stone' if look in ('glass', 'office', 'hotel') else m
    n = max(1, round(w / 6.3)); ks = [0, 1, 3, 7, 2, 4, 5, 6]; r.shuffle(ks); ks = ks if ks[0] != 6 else ks[1:] + [6]; first = [0, 3, 1, 4, 7, 2, 5][(v + len(kind)) % 7]; ks.remove(first); ks.insert(0, first); shops = [ks[i % 8] for i in range(n)]; fa = [r.randrange(16) for _ in range(n)]; z = b.shopfront('F', shops, lobby, fa); corner = kind in ('Corner', 'Office', 'Tower', 'High', 'Hotel')
    sides = 'RBL'
    if corner: ns = max(1, round(d / 6.3)); b.shopfront('R', [ks[(i + 3) % 8] for i in range(ns)], lobby, [r.randrange(16) for _ in range(ns)]); b.shopfront('L', [ks[(i + 5) % 8] for i in range(ns)], lobby, [r.randrange(16) for _ in range(ns)])
    top = h - 1.0; floors = int((top - z) / 3.15); fh = (top - z) / floors; mood = {'tenants': 2, 'flats': 1, 'hotel': 1}.get(look, 0); nb = max(2, int(w // 2.9)) 
    def front(k):
        W = b.side(k)[3]; nb = max(2, int(W // 2.9))
        for f in range(floors):
            z0, z1 = z + f * fh, z + (f + 1) * fh
            if look == 'glass':
                a = .0; nn = max(2, round(W / BAY)); 
                if f % 2 == 0:
                    zt = z0 + 2 * fh if f + 1 < floors else z1
                    for i in range(nn): u0, u1 = W * i / nn, W * (i + 1) / nn; b.lit(k, u0 + .05, u1 - .05, z0 + .10, zt - .06, 'curtain%d' % r.randrange(8), -.02); b.box(k, u0 - .0, u0 + .10, z0, zt, -.03, .10 if not tower else .16, 'metal', b.D)
                    b.box(k, 0, W, z0 - .06, z0 + .10, -.03, .06, 'metal', b.D); b.wall(k, 0, W, z0, zt, 'glass_dark', -.05)
            elif look in ('strips', 'office'):
                hs = []; g = .18 if look == 'strips' else .55
                for i in range(nb): u0, u1 = .35 + (W - .7) * i / nb, .35 + (W - .7) * (i + 1) / nb; hs.append((u0 + g / 2, u1 - g / 2, z0 + (.95 if look == 'strips' else .55), z1 - .45, b.win(mood)))
                b.holes(k, z0, z1, hs, m)
                if look == 'office' and (f % 1 == 0): [b.box(k, .35 + (W - .7) * i / nb - .14, .35 + (W - .7) * i / nb + .14, z0, min(top, z0 + 4 * fh), 0, .28, m, b.D) for i in range(nb + 1)] if f % 4 == 0 else 0
                elif look == 'strips': b.box(k, .1, W - .1, z0 + .78, z0 + .92, 0, .14, 'slab_edge', b.D)
            elif look in ('flats', 'hotel'):
                hs = []; bal = look == 'flats'
                for i in range(nb): u0, u1 = .3 + (W - .6) * i / nb, .3 + (W - .6) * (i + 1) / nb; hs.append((u0 + .45, u1 - .45, z0 + (.10 if bal else .85), z0 + 2.25, b.win(mood)))
                b.holes(k, z0, z1, hs, m)
                if bal:
                    b.rail(k, .25, W - .25, z0 + .05, .95, [None, 'white_panel', None, 'metal'][v % 4])
                    for i in range(nb):
                        if r.random() < (.6 if h < 30 else .25): b.ac(k, .35 + (W - .6) * i / nb, z0 + .12, .25)
                else: [b.ac(k, .3 + (W - .6) * (i + .5) / nb - .42, z0 + .12) for i in range(nb) if r.random() < (.45 if f < 7 else .12)]; b.box(k, 0, W, z1 - .12, z1 + .02, 0, .10, 'slab_edge', b.D)
            else:  # tenants: every floor another shop, big window, a board under it
                e = 1.75 if W > 6 else .4; mm = m; kk = r.random(); nn = max(1, round((W - e - .4) / 2.6)); hs = [(.35 + (W - e - .5) * i / nn + .06, .35 + (W - e - .5) * (i + 1) / nn - .06, z0 + .98, z1 - .28, b.win(mood)) for i in range(nn)]; b.holes(k, z0, z1, hs, mm)
                if kk < .62 and f < 9: b.box(k, .30, W - e - .1, z0 + .16, z0 + .86, 0, .16, 'black_metal', b.D); b.lit(k, .34, .34 + min(W - e - .5, 3.5), z0 + .20, z0 + .82, 'fascia%d' % r.randrange(16), .172)
                elif kk < .9: b.ac(k, r.uniform(.4, W - e - 1.2), z0 + .14)
    fs = 'F' + ('RL' if corner else ''); [front(k) for k in fs]
    common_sides(b, floors, z, fh, 'concrete' if look in ('tenants', 'strips') and not corner else ('dark_stone' if look == 'glass' else m), mood, [k for k in 'RBL' if k not in fs], .35 if not corner else .45)
    if corner: pass
    # upright signs at the left and right edge of the front
    if not tower:
        u = b.w - .55; zz = z + .5; cnt = {'tenants': 4, 'strips': 2, 'glass': 2, 'flats': 1, 'hotel': 1, 'office': 1}[look]
        for i in range(cnt):
            hh = r.choice([2.2, 2.8, 3.4]) if look != 'hotel' else 5.5
            if zz + hh > top: break
            b.blade('F', u, zz, hh, r.randrange(16)); zz += hh + .22
        if look == 'tenants':  # the list of tenants beside the door
            for i in range(min(6, floors)): b.box('F', b.w - 1.62, b.w - .72, z + .35 + i * .95, z + 1.22 + i * .95, 0, .14, 'black_metal'); b.lit('F', b.w - 1.58, b.w - .76, z + .39 + i * .95, z + 1.18 + i * .95, 'panel%d' % r.randrange(16), .152)
    else: b.blade('F', b.w - .7, z + 1, 9.0, r.randrange(16))
    b.roof(top, 'metal' if look == 'glass' else m)
    return b
SIZES = {'Slim': (26, 38, 72, 6), 'Shops': (34, 46, 100, 5), 'Corner': (44, 44, 125, 4), 'Hotel': (46, 46, 150, 3), 'Office': (60, 56, 190, 3), 'Tower': (64, 64, 280, 3), 'High': (80, 80, 380, 2)}
def mats():
    out = {}
    for n, base in (('Walls', 'Tokyo_Wall'), ('Lit_A', 'Tokyo_Lit_A'), ('Lit_B', 'Tokyo_Lit_B')):
        m = bpy.data.materials.new(n); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']; T = lambda f, c=True: (lambda t: (setattr(t, 'image', bpy.data.images.load('/home/claude/tokyo/tex/' + f + '.png', check_existing=True)), setattr(t.image.colorspace_settings, 'name', 'sRGB' if c else 'Non-Color'), t)[-1])(N.new('ShaderNodeTexImage')); t = T(base); L.new(t.outputs[0], P.inputs['Base Color'])
        if n == 'Walls': L.new(T('Tokyo_Wall_Rough', False).outputs[0], P.inputs['Roughness']); nm = N.new('ShaderNodeNormalMap'); L.new(T('Tokyo_Wall_Normal', False).outputs[0], nm.inputs[1]); L.new(nm.outputs[0], P.inputs['Normal'])
        else: L.new(T('Tokyo_Lit_Rough', False).outputs[0], P.inputs['Roughness']); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 1.5; L.new(T(base + '_Glow', False).outputs[0], mu.inputs[0]); L.new(mu.outputs[0], P.inputs['Emission Strength']); L.new(t.outputs[0], P.inputs['Emission Color'])
        out[n] = m
    return out
def all_models(ms):
    K = {}
    for kind, (w, d, h, n) in SIZES.items():
        for v in range(n): b = build(kind, v, w * .28, d * .28, h * .28); K[kind, v] = [b.W.obj('Walls', ms['Walls']), b.D.obj('Details', ms['Walls']), b.L.obj('Lit', ms['Lit_A'])]; b_ = [max(abs(p[i]) for p in b.W.v) * 2 for i in (0, 1)]; print('MODEL', kind, v, 'tris', [len(x.f) * 2 for x in (b.W, b.D, b.L)], 'walls %.2f x %.2f of %.2f x %.2f' % (*b_, w * .28, d * .28))
    return K

import sys; sys.path.insert(0, '/home/claude/tokyo'); sys.path.insert(0, '/home/claude/street'); import bpy, math, mathutils, json, random
a = sys.argv[1:]; RID, AT, OUT, QUICK = a[0], float(a[1]), a[2], a[3] == 'q'; REV = len(a) > 4 and a[4] == 'r'
bpy.ops.wm.read_factory_settings(use_empty=True); from models import *
ms = mats(); K = all_models(ms); R = random.Random(5); s = bpy.context.scene; C = s.collection
D = '/home/claude/car-game/Assets/City/Map/Data/'; B = json.load(open(D + 'shinbaya_buildings.json')); RD = json.load(open(D + 'roads.json'))['roads']
road = [r for r in RD if r['id'] == RID][0]; P = [mathutils.Vector((p[0] * .28, -p[2] * .28, 0)) for p in road['points']]; P = P[::-1] if REV else P; n = int(AT * (len(P) - 1)); cam = P[n]; ahead = P[min(len(P) - 1, n + 6)]; fwd = (ahead - cam).normalized(); right = mathutils.Vector((fwd.y, -fwd.x, 0))
NAME = {'Shin_SlimShops': 'Slim', 'Shin_NeonShops': 'Shops', 'Shin_NeonCorner': 'Corner', 'Shin_Hotel': 'Hotel', 'Shin_Office': 'Office', 'Shin_NeonTower': 'Tower', 'Shin_GlassTower': 'High'}; cnt = 0
for i, b in enumerate(B['buildings']):
    k = NAME.get(b[0]); p = mathutils.Vector((b[1] * .28, -b[3] * .28, 0)); d = (p - cam).length
    if not k or d > (900 if k in ('Tower', 'High', 'Office') else 260) or (p - cam).dot(fwd) < -60: continue
    v = (i * 7919 + int(b[1]) * 31 + int(b[3]) * 17) % SIZES[k][3]; rot = math.atan2(-b[5], b[4]) + math.pi / 2; cnt += 1
    for o in K[k, v]:
        if o.name.startswith('Details') and d > 180: continue
        q = bpy.data.objects.new('b', o.data); q.location = p; q.rotation_euler[2] = rot; C.objects.link(q)
        if o.name.startswith('Lit') and i % 2: q.material_slots[0].link = 'OBJECT'; q.material_slots[0].material = ms['Lit_B']
for os_ in K.values(): [bpy.data.objects.remove(o) for o in os_]
print('buildings', cnt)
def mat(n, col, rough, bump=0, scale=40, wet=0, tile=None):
    m = bpy.data.materials.new(n); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N['Principled BSDF']; g = N.new('ShaderNodeNewGeometry'); no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = scale; no.inputs['Detail'].default_value = 8; L.new(g.outputs['Position'], no.inputs['Vector']); big = N.new('ShaderNodeTexNoise'); big.inputs['Scale'].default_value = .22; big.inputs['Detail'].default_value = 5; L.new(g.outputs['Position'], big.inputs['Vector'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (*[c * .80 for c in col], 1); mx.inputs[7].default_value = (*[c * 1.18 for c in col], 1); L.new(no.outputs[0], mx.inputs[0]); last = mx.outputs[2]; h = no.outputs[0]
    if tile: br = N.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 1; br.inputs['Brick Width'].default_value, br.inputs['Row Height'].default_value, br.inputs['Mortar Size'].default_value = tile; br.inputs['Color1'].default_value = (1, 1, 1, 1); br.inputs['Color2'].default_value = (.72, .70, .68, 1); br.inputs['Mortar'].default_value = (.35, .35, .35, 1); L.new(g.outputs['Position'], br.inputs['Vector']); mu = N.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = 1; L.new(last, mu.inputs[6]); L.new(br.outputs[0], mu.inputs[7]); last = mu.outputs[2]
    L.new(last, p.inputs['Base Color']); cr = N.new('ShaderNodeMapRange'); cr.inputs[1].default_value, cr.inputs[2].default_value = .50, .62; cr.inputs[3].default_value, cr.inputs[4].default_value = rough, wet or rough; L.new(big.outputs[0], cr.inputs[0]); L.new(cr.outputs[0], p.inputs['Roughness']); bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .01; L.new(h, bp.inputs['Height']); L.new(bp.outputs[0], p.inputs['Normal']); return m
AS = mat('asphalt', (.050, .051, .056), .58, .25, 60); AS.node_tree.nodes['Noise Texture'].inputs['Detail'].default_value = 2; PA = mat('pave', (.13, .125, .12), .62, .25, 30, .22, (.6, .3, .006)); KE = mat('kerb', (.20, .20, .195), .7, .2); WH = mat('white', (.42, .42, .40), .55, .2, 20); YE = mat('tactile', (.40, .27, .05), .6, .2); PT = mat('patch', (.017, .018, .020), .42, .4, 60, .1); IR = mat('iron', (.05, .048, .045), .38, .3); GP = mat('pole', (.20, .20, .195), .8, .2); BL = mat('black', (.012, .012, .013), .5)
import sets
def pic(n, tile=None, alpha=False, tint=1):
    m = bpy.data.materials.new(n); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N['Principled BSDF']
    def T(f, c):
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load('/home/claude/street/tex/' + f + '.png', check_existing=True); t.image.colorspace_settings.name = 'sRGB' if c else 'Non-Color'; return t
    c, no, r = T(n, True), T(n + '_Normal', False), T(n + '_Rough', False); L.new(c.outputs[0], p.inputs['Base Color']); L.new(r.outputs[0], p.inputs['Roughness']); nm = N.new('ShaderNodeNormalMap'); L.new(no.outputs[0], nm.inputs[1]); L.new(nm.outputs[0], p.inputs['Normal'])
    if alpha: L.new(c.outputs[1], p.inputs['Alpha']); me_ = T(n + '_Metal', False); L.new(me_.outputs[0], p.inputs['Metallic'])
    return m
WEAR, PAVE, TACT = pic('Road_Wear', alpha=True), pic('Street_Pavers'), pic('Street_Tactile')
def ribbon(Q, o0, o1, z, m, tile):
    v, f, u, L_ = [], [], [], 0
    for i, p in enumerate(Q): t = (Q[min(i + 1, len(Q) - 1)] - Q[max(i - 1, 0)]).normalized(); r = mathutils.Vector((t.y, -t.x, 0)); L_ += (p - Q[i - 1]).length if i else 0; a_, b_ = p + r * o0, p + r * o1; v += [(a_.x, a_.y, z), (b_.x, b_.y, z)]; u.append((L_ / tile, abs(o1 - o0) / tile))
    sgn = o1 > o0
    for i in range(len(Q) - 1): f.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) if sgn else (2 * i + 1, 2 * i, 2 * i + 2, 2 * i + 3))
    me = bpy.data.meshes.new('r'); me.from_pydata(v, [], f); l = me.uv_layers.new(name='UVMap'); k = 0
    for i in range(len(Q) - 1):
        q = [(0, u[i][0]), (u[i][1], u[i][0]), (u[i + 1][1], u[i + 1][0]), (0, u[i + 1][0])]; q = q if sgn else [q[1], q[0], q[3], q[2]]
        for w_ in q: l.data[k].uv = w_; k += 1
    me.materials.append(m); C.objects.link(bpy.data.objects.new('r', me))
def mesh(v, f, m): me = bpy.data.meshes.new('m'); me.from_pydata(v, [], f); me.materials.append(m); o = bpy.data.objects.new('m', me); C.objects.link(o); return o
def strip(Q, o0, o1, z, m, z2=None):
    v = []; f = []
    for i, p in enumerate(Q): t = (Q[min(i + 1, len(Q) - 1)] - Q[max(i - 1, 0)]).normalized(); r = mathutils.Vector((t.y, -t.x, 0)); a_, b_ = p + r * o0, p + r * o1; v += [(a_.x, a_.y, z), (b_.x, b_.y, z if z2 is None else z2)]
    f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(Q) - 1)]; mesh(v, f, m)
bpy.ops.mesh.primitive_plane_add(size=3000, location=(cam.x, cam.y, 0)); bpy.context.object.data.materials.append(PA)
for r in RD:
    if not r['id'].startswith('sb_'): continue
    Q = [mathutils.Vector((p[0] * .28, -p[2] * .28, 0)) for p in r['points']]
    if min((q - cam).length for q in Q) > 260: continue
    w = r['width'] * .14; strip(Q, -w, w, (.012 if r['id'] == RID else .008 - (r['width'] > 30) * .003), AS)
    for sg in (-1, 1):
        if r['width'] == 28 or r['id'] == RID: strip(Q, sg * (w - .47) - .07, sg * (w - .47) + .07, .020, WH)
        if (Q[0] - cam).length < 999 and r['id'] == RID: strip(Q, sg * w, sg * (w + .28), .12, KE); strip(Q, sg * w, sg * w + .001, .012, KE, .12); ribbon(Q, sg * (w + .28), sg * (w + 1.75), .12, PAVE, 2.24); (ribbon(Q, sg * (w + .78), sg * (w + 1.08), .126, TACT, .3) if r['width'] > 40 else None)
    if r['width'] > 40: [strip([Q[0].lerp(Q[0], 0), Q[0]], 0, 0, 0, WH) for _ in ()]
w = road['width'] * .14; at = lambda d, o, z=0: cam + fwd * d + right * o + mathutils.Vector((0, 0, z)); ang = math.atan2(fwd.y, fwd.x)
def box(d, o, z, l, wd, h, m, tilt=0): bpy.ops.mesh.primitive_cube_add(size=1, location=at(d, o, z + h / 2), rotation=(0, 0, ang + tilt)); q = bpy.context.object; q.scale = (l, wd, h); q.data.materials.append(m); return q
def cyl(d, o, z, rad, h, m, rot=None): bpy.ops.mesh.primitive_cylinder_add(radius=rad, depth=h, location=at(d, o, z + h / 2), rotation=rot or (0, 0, 0), vertices=20); bpy.context.object.data.materials.append(m)
ITEMS = json.load(open(D + 'shinbaya_streets.json'))['items']; MS = {}
for k_, Q_ in sets.SETS.items():
    v, f, u = [], [], []
    for P_, uv in Q_: i = len(v); v += [(-p[0] * .28, -p[1] * .28, p[2] * .28) for p in P_]; f.append((i, i + 1, i + 2, i + 3)); u += uv
    me = bpy.data.meshes.new(k_); me.from_pydata(v, [], f); l = me.uv_layers.new(name='UVMap'); [setattr(l.data[i], 'uv', q) for i, q in enumerate(u)]; me.materials.append(WEAR); MS[k_] = me
def sheet(k_, p, dx, dy, sc): q = bpy.data.objects.new('s', MS[k_]); q.location = (p.x, p.y, .024); q.rotation_euler[2] = math.atan2(dy, dx) + math.pi / 2; q.scale = (sc, sc, 1); C.objects.link(q)
DM = bpy.data.meshes.new('dash'); DM.from_pydata([(-2.1, -.07, 0), (2.1, -.07, 0), (2.1, .07, 0), (-2.1, .07, 0)], [], [(0, 1, 2, 3)]); DM.materials.append(WH)
for k_, x, y, z, dx, dz, sc in ITEMS:
    p = mathutils.Vector((x * .28, -z * .28, 0))
    if k_ == 'Dash': (box_ := bpy.data.objects.new('d', DM), setattr(box_, 'location', (p.x, p.y, .021)), box_.rotation_euler.__setitem__(2, math.atan2(-dz, dx)), C.objects.link(box_)) if (p - cam).length < 230 else None; continue
    if (p - cam).length < 230: sheet(k_, p, dx, -dz, sc)
for d in range(-8, 120, 17):
    for sg in (-1, 1): q = at(d, sg * (w - .22)); sheet('Grate', q, fwd.x, fwd.y, 1)
sys.path.insert(0, '/home/claude/clutter'); sys.modules.pop('models', None); import importlib.util as iu; sp_ = iu.spec_from_file_location('clutter_models', '/home/claude/clutter/models.py'); CM = iu.module_from_spec(sp_); sp_.loader.exec_module(CM); cmt = CM.material(); CO = {k: m.obj(k, cmt) for k, m in CM.K.items()}; [C.objects.unlink(o) for o in CO.values()]; cn = 0
def stand(k, x, y, lx, lz, z=.14, sx=1): q = bpy.data.objects.new('c', CO[k].data); q.location = (x * .28, -y * .28, z); q.rotation_euler[2] = math.atan2(-lz, lx) + math.pi / 2; q.scale[0] = sx; C.objects.link(q)
for q in json.load(open(D + 'shinbaya_clutter.json'))['items']:
    k, x, z, lx, lz = q[0], q[1], q[3], q[4], q[5]
    if (mathutils.Vector((x * .28, -z * .28, 0)) - cam).length > 210: continue
    cn += 1
    if k.startswith('Pole'):
        stand('Pole_Shaft', x, z, lx, lz); stand('Pole_Top_' + k[-1], x, z, lx, lz)
        if k[-1] == '3' or cn % 2: l = bpy.data.lights.new('l', 'AREA'); l.energy = 130; l.size = .5; l.color = (1, .76, .50); o_ = bpy.data.objects.new('l', l); o_.location = (x * .28 + lx * 1.2, -z * .28 - lz * 1.2, 6.2); C.objects.link(o_)
    elif k == 'Wires':
        p_, q_ = mathutils.Vector((x * .28, -z * .28, .14)), mathutils.Vector((q[6] * .28, -q[8] * .28, .14)); d_ = q_ - p_; o_ = bpy.data.objects.new('w', CO['Wires'].data); o_.location = p_; n_ = mathutils.Vector((lx, -lz)); t_ = d_.normalized(); fl = 1 if (t_.y * n_.x - t_.x * n_.y) > 0 else -1; o_.rotation_euler[2] = math.atan2(t_.y, t_.x); o_.scale = (d_.length / 24, fl, 1); C.objects.link(o_)
    elif k == 'House': q = bpy.data.objects.new('w', CO['Wires_House'].data); q.location = (x * .28, -z * .28, .14); q.rotation_euler[2] = math.atan2(-lz, lx); C.objects.link(q)
    elif k == 'Signal': [stand(n_, x, z, lx, lz) for n_ in ('Signal_Shaft', 'Signal_Arm', 'Signal_Green' if q[6] else 'Signal_Red')]
    elif k == 'Steam': pass
    elif k.startswith('Lanterns'): stand(k, x, z, lx, lz, 5.4)
    else: stand(k, x, z, lx, lz)
print('clutter', cn)
W_ = bpy.data.worlds.new('w'); s.world = W_; W_.use_nodes = True; N, L = W_.node_tree.nodes, W_.node_tree.links; bg = N['Background']; g = N.new('ShaderNodeTexCoord'); se = N.new('ShaderNodeSeparateXYZ'); cr = N.new('ShaderNodeValToRGB'); L.new(g.outputs['Generated'], se.inputs[0]); L.new(se.outputs[2], cr.inputs[0]); L.new(cr.outputs[0], bg.inputs[0]); E = cr.color_ramp.elements; E[0].color = (.085, .075, .085, 1); E[1].position = .5; E[1].color = (.006, .011, .030, 1); e = cr.color_ramp.elements.new(.14); e.color = (.030, .036, .066, 1); bg.inputs[1].default_value = 6.5
fog = mat('x', (1, 1, 1), 1); fm = bpy.data.materials.new('fog'); fm.use_nodes = True; N, L = fm.node_tree.nodes, fm.node_tree.links; N.remove(N['Principled BSDF']); vs = N.new('ShaderNodeVolumePrincipled'); vs.inputs['Density'].default_value = .0016; vs.inputs['Color'].default_value = (.75, .82, 1, 1); vs.inputs['Anisotropy'].default_value = .3; L.new(vs.outputs[0], N['Material Output'].inputs['Volume']); bpy.ops.mesh.primitive_cube_add(size=1, location=(cam.x, cam.y, 60)); bpy.context.object.scale = (1900, 1900, 130); bpy.context.object.data.materials.append(fm)
c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); C.objects.link(o); s.camera = o; c.lens = 24; A = at(0, .6, 3.0); o.location = A; o.rotation_euler = (at(30, .4, 2.4) - A).to_track_quat('-Z', 'Y').to_euler(); c.clip_end = 3000
DAY = 'day' in a
if DAY: bpy.data.objects.remove([o_ for o_ in C.objects if o_.data and o_.type == 'MESH' and o_.data.materials and o_.data.materials[0] and o_.data.materials[0].name == 'fog'][0]); E[0].color = (.55, .66, .80, 1); e.color = (.42, .58, .85, 1); E[2].color = (.14, .30, .68, 1); bg.inputs[1].default_value = .9; su = bpy.data.lights.new('s', 'SUN'); su.energy = 3.2; su.angle = .01; q = bpy.data.objects.new('s', su); q.rotation_euler = (math.radians(38), 0, math.radians(200)); C.objects.link(q); [setattr(n.inputs[1], 'default_value', .2) for k_ in ('Lit_A', 'Lit_B') for n in ms[k_].node_tree.nodes if n.type == 'MATH']
if 'top' in a: o.location = at(26, 0, 30); c.lens = 26; o.rotation_euler = (0, 0, ang - math.pi / 2)
s.render.engine = 'CYCLES'; s.cycles.samples = 24 if QUICK else 44; s.cycles.use_denoising = True; s.cycles.max_bounces = 5; s.cycles.volume_step_rate = 4; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = 0 if DAY else 1.45
s.render.resolution_x, s.render.resolution_y = (840, 472) if QUICK else (1440, 810); s.render.filepath = OUT; bpy.ops.render.render(write_still=True)

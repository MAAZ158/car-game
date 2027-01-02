# 7 FBX files (one per kind, all its versions inside) + the table of sizes and middles in studs. Blender +X becomes Roblox -X, front -Y becomes -Z.
import sys; sys.path.insert(0, '/home/claude/tokyo'); import bpy, os, shutil
bpy.ops.wm.read_factory_settings(use_empty=True); import models; from models import *
OUT = '/home/claude/propswt/Assets/Props/Tokyo_Kit/'; os.makedirs(OUT + 'Export', exist_ok=True); ms = mats(); T = {}
for kind, (w, d, h, n) in SIZES.items():
    obs = []
    for v in range(n):
        b = build(kind, v, w * .28, d * .28, h * .28)
        for nm, m in (('Walls', b.W), ('Details', b.D), ('Lit', b.L)):
            o = m.obj('%s_V%d_%s' % (kind, v + 1, nm), ms['Walls' if nm != 'Lit' else 'Lit_A']); lo = [min(p[i] for p in m.v) for i in range(3)]; hi = [max(p[i] for p in m.v) for i in range(3)]; S_ = [(hi[i] - lo[i]) / .28 for i in range(3)]; C_ = [(hi[i] + lo[i]) / .56 for i in range(3)]; T[o.name] = [round(x, 3) for x in (S_[0], S_[2], S_[1], -C_[0], C_[2], C_[1])]; obs.append(o); assert len(m.f) * 2 < 20000
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.fbx(filepath=OUT + 'Export/Tokyo_%s.fbx' % kind, use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL', bake_space_transform=True, axis_forward='-Z', axis_up='Y', mesh_smooth_type='OFF', path_mode='STRIP')
    [bpy.data.objects.remove(o) for o in obs]
for f in os.listdir('tex'): shutil.copy('tex/' + f, OUT + 'Export/' + f)
for f in ('tex.py', 'models.py', 'street.py', 'export.py', 'cells.json'): shutil.copy(f, OUT + f)
open('table.lua', 'w').write('\n'.join('\t%s = { %s },' % (k, ', '.join('%g' % x for x in v)) for k, v in T.items()))
print('PARTS', len(T)); os.system('ls -la ' + OUT + 'Export')

import sys; sys.path.insert(0, '/home/claude/street'); import bpy, sets, os, shutil
bpy.ops.wm.read_factory_settings(use_empty=True); O = '/home/claude/propswt/Assets/Props/Street_Kit/'; os.makedirs(O + 'Export', exist_ok=True); T = []
ALL = dict(sets.SETS) | {k: [([(-.535, -L / 2, 0), (.535, -L / 2, 0), (.535, L / 2, 0), (-.535, L / 2, 0)], [(0, 0), (1, 0), (1, round(L / 1.07)), (0, round(L / 1.07))])] for k, L in sets.TACTILE.items()}
for k, Q in ALL.items():  # r to the right, f forward -> Blender x = -r, y = -f (becomes Roblox x = r, -z = f)
    v, f, u = [], [], []
    for P, uv in Q: i = len(v); v += [(-p[0] * .28, -p[1] * .28, p[2] * .28) for p in P]; f.append((i, i + 1, i + 2, i + 3)); u += uv
    me = bpy.data.meshes.new(k); me.from_pydata(v, [], f); l = me.uv_layers.new(name='UVMap'); [setattr(l.data[i], 'uv', q) for i, q in enumerate(u)]; me.update(); assert all(p.normal.z > .9 for p in me.polygons), k
    o = bpy.data.objects.new(k, me); m = bpy.data.materials.get('Wear') or bpy.data.materials.new('Wear'); me.materials.append(m); bpy.context.scene.collection.objects.link(o)
    lo = [min(p[i] for p in v) / .28 for i in range(3)]; hi = [max(p[i] for p in v) / .28 for i in range(3)]; T.append('\t%s = { %g, %g, %g, %g, %g },' % (k, round(hi[0] - lo[0], 3), round(hi[2] - lo[2], 3), round(hi[1] - lo[1], 3), round(-(hi[0] + lo[0]) / 2, 3), round((hi[1] + lo[1]) / 2, 3)))
bpy.ops.export_scene.fbx(filepath=O + 'Export/Street_Sheets.fbx', apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL', bake_space_transform=True, axis_forward='-Z', axis_up='Y', mesh_smooth_type='OFF', path_mode='STRIP')
[shutil.copy('tex/' + f, O + 'Export/' + f) for f in os.listdir('tex')]; [shutil.copy(f, O + f) for f in ('tex.py', 'sets.py', 'place.py', 'export.py', 'cells.json')]; open('table.lua', 'w').write('\n'.join(T)); print(len(T)); print('\n'.join(T[:3]))

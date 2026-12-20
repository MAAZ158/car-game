# Helpers for every <Prop>/build.py (README "Rules for build.py"). process_prop.py runs, for each variant:
#   blender -b --factory-startup --python <Prop>/build.py --python lib.py -- <prop folder> <variant>
# build.py makes the parts with these helpers; lib.py, run after it as a script, sets the pivot and saves Blender/<Prop>[_V<n>].blend.
# Metres, Z up, ground at z = 0. Every helper returns a mesh object with a UV layer; part() turns pieces into one finished part.
import bpy, numpy as np, os, sys, json, random, zlib
from math import cos, sin, pi, radians
from mathutils import Vector, Matrix

ARG = sys.argv[sys.argv.index("--")+1:]; ROOT = os.path.abspath(ARG[0]); PROP = os.path.basename(ROOT)
P = json.load(open(os.path.join(ROOT, "prop.json"), encoding="utf8")); VARIANT = int(ARG[1]) if len(ARG) > 1 else 1
LOD = ARG[2:3] == ["lod"]                                              # the LOD run (lod_triangles set): build.py makes its cheap version
SIZE = P["size_m"][VARIANT-1] if isinstance(P["size_m"][0], list) else P["size_m"]      # size_m: one [x, y, z], or one per variant
TEX = os.path.join(ROOT, "Textures"); os.makedirs(TEX, exist_ok=True)
PALETTE = PROP+"_Palette.png"; CELLS = {}

def seeded(name):
    """a random generator that gives the same numbers on every build of this variant (name: what it is for, e.g. "branches")"""
    return random.Random(zlib.crc32(("%s/%d" % (name, VARIANT)).encode()))

def mesh(name, verts, faces):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.uv_layers.new(name="UVMap"); me.validate()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

def save_png(name, px):
    """px: (height, width, 4) floats 0..1, bottom row first; written as given (sRGB), alpha kept"""
    img = bpy.data.images.new(name, px.shape[1], px.shape[0], alpha=True); img.pixels.foreach_set(np.clip(px, 0, 1).astype(np.float32).ravel())
    img.filepath_raw = os.path.join(TEX, name); img.file_format = 'PNG'; img.save(); bpy.data.images.remove(img)

def texture(name, size, fn):
    """writes Textures/<name> from fn(u, v) -> (size, size, 4) RGBA floats 0..1; u, v run 0..1 (v up). Foliage textures are made this way."""
    u, v = np.meshgrid((np.arange(size)+.5)/size, (np.arange(size)+.5)/size); save_png(name, fn(u, v))

def palette():
    """Textures/<Prop>_Palette.png: one 8 px cell per untextured material of prop.json, in its colour; returns {material: cell centre uv}"""
    if not CELLS:
        names = [k for k, d in P["materials"].items() if not d.get("texture")]; px = np.ones((8, 8*len(names), 4))
        for i, k in enumerate(names): px[:, 8*i:8*i+8, :3] = P["materials"][k]["colour"]; CELLS[k] = ((i+.5)/len(names), .5)
        save_png(PALETTE, px)
    return CELLS

def material(k):
    """the Blender material of prop.json material k: its texture, or the palette (FBX colours arrive grey in Roblox)"""
    if k in bpy.data.materials: return bpy.data.materials[k]
    d = P["materials"][k]; m = bpy.data.materials.new(k)
    if not d.get("texture"): palette()                                 # writes the PNG before it is loaded below
    m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); x = nt.nodes.new("ShaderNodeTexImage")
    x.image = bpy.data.images.load(os.path.join(TEX, d.get("texture") or PALETTE), check_existing=True); x.interpolation = 'Linear' if d.get("texture") else 'Closest'
    nt.links.new(x.outputs[0], b.inputs["Base Color"]); b.inputs["Metallic"].default_value = d.get("metal", 0); b.inputs["Roughness"].default_value = d.get("rough", .5)
    if d.get("alpha"): nt.links.new(x.outputs[1], b.inputs["Alpha"]); m.surface_render_method = 'DITHERED'
    return m

def part(name, objects):
    """joins pieces of one material into the part `name` of prop.json: transforms applied, one material, UVs into its palette cell, smooth below 40 deg"""
    spec = next(p for p in P["parts"] if p["name"] == name); k = spec["material"]
    for o in objects: o.data.transform(o.matrix_basis); o.matrix_basis = Matrix()       # basis: matrix_world is stale until the scene updates
    o = objects[0]
    if len(objects) > 1:
        with bpy.context.temp_override(active_object=o, selected_editable_objects=objects): bpy.ops.object.join()
    o.name = o.data.name = name; o.data.materials.clear(); o.data.materials.append(material(k))
    if not P["materials"][k].get("texture"): uv = o.data.uv_layers[0].data; uv.foreach_set("uv", np.tile(CELLS[k], len(uv)))
    for f in o.data.polygons: f.use_smooth = True
    o.data.set_sharp_from_angle(angle=radians(40)); return o

def tube_along(points, r, sides, name="tube"):
    """open tube through the points (no end caps: its ends go inside other pieces); r: one radius, or one per point (taper).
    UVs: u once around, v along the length in circumferences (square texels on a tiling bark texture)"""
    p = [Vector(q) for q in points]; R = list(r) if isinstance(r, (list, tuple)) else [r]*len(p)
    t = [(p[min(i+1, len(p)-1)]-p[max(i-1, 0)]).normalized() for i in range(len(p))]; n = t[0].orthogonal().normalized(); verts = []
    for i in range(len(p)):
        n = (n-t[i]*n.dot(t[i])).normalized(); b = t[i].cross(n)          # frame carried along the path, so the tube does not twist
        verts += [p[i]+R[i]*(cos(a)*n+sin(a)*b) for a in (2*pi*j/sides for j in range(sides))]
    o = mesh(name, verts, [(i*sides+j, i*sides+(j+1) % sides, (i+1)*sides+(j+1) % sides, (i+1)*sides+j) for i in range(len(p)-1) for j in range(sides)])
    L = [0]
    for i in range(1, len(p)): L.append(L[-1]+(p[i]-p[i-1]).length/(pi*(R[i]+R[i-1])))
    o.data.uv_layers[0].data.foreach_set("uv", [c for i in range(len(p)-1) for j in range(sides) for c in (j/sides, L[i], (j+1)/sides, L[i], (j+1)/sides, L[i+1], j/sides, L[i+1])])
    return o

def lathe(profile, sides, name="lathe"):
    """surface of revolution around Z. profile [(r, z), ...] listed from the bottom up (normals then point out); r = 0 closes that end"""
    verts, rings = [], []
    for r, z in profile:
        rings.append(list(range(len(verts), len(verts)+(1 if r == 0 else sides))))
        verts += [(0, 0, z)] if r == 0 else [(r*cos(2*pi*j/sides), r*sin(2*pi*j/sides), z) for j in range(sides)]
    faces = [tuple(dict.fromkeys((a[j % len(a)], a[(j+1) % len(a)], b[(j+1) % len(b)], b[j % len(b)]))) for a, b in zip(rings, rings[1:]) for j in range(sides)]   # at r = 0 a quad becomes a triangle
    return mesh(name, verts, faces)

def card(w, h, name="card"):
    """upright w x h quad facing -Y, bottom edge centred on the origin, UVs 0..1. Foliage: crossed cards with an alpha texture material."""
    o = mesh(name, [(-w/2, 0, 0), (w/2, 0, 0), (w/2, 0, h), (-w/2, 0, h)], [(0, 1, 2, 3)]); o.data.uv_layers[0].data.foreach_set("uv", (0, 0, 1, 0, 1, 1, 0, 1)); return o

def bevel(o, w, segments=2):
    """rounds the edges sharper than 30 deg by w metres"""
    m = o.modifiers.new("bevel", 'BEVEL'); m.width = w; m.segments = segments; m.limit_method = 'ANGLE'; m.angle_limit = radians(30)
    with bpy.context.temp_override(object=o, active_object=o): bpy.ops.object.modifier_apply(modifier=m.name)
    return o

def set_pivot(kind):
    """moves the parts so the origin is the pivot: foot = centre of the lowest points (pole foot, trunk base), base_centre = centre of the footprint; ground z = 0"""
    bpy.context.view_layer.update(); objs = [o for o in bpy.context.scene.objects if o.type == 'MESH']; v = np.array([o.matrix_world@x.co for o in objs for x in o.data.vertices])
    low = v[v[:, 2] < v[:, 2].min()+.01] if kind == "foot" else v; d = Vector((*(-(low.min(0)[:2]+low.max(0)[:2])/2), -v[:, 2].min()))
    for o in objs: o.data.transform(Matrix.Translation(d)@o.matrix_world); o.matrix_world = Matrix()

if __name__ == "__main__":                                             # run after build.py: finish and save
    set_pivot(P["pivot"]); f = os.path.join(ROOT, "Blender", PROP+("_V%d" % VARIANT if P.get("variants", 1) > 1 else "")+"_LOD"*LOD+".blend")
    os.makedirs(os.path.dirname(f), exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=f); print("BUILT", os.path.basename(f))
else:                                                                  # imported by build.py: start from an empty scene
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)

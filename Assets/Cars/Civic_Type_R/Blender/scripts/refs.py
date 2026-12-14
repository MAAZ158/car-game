# Reference image planes (behind the model) and preview cameras.
import bpy, bmesh, math
from mathutils import Vector
REF = r"G:\roblox games\claude projects\Assets\Cars\Civic_Type_R\References"
C_REF = bpy.data.collections["COL_Reference"]; C_CAM = bpy.data.collections["COL_PreviewCams"]
for o in list(C_REF.objects) + list(C_CAM.objects): bpy.data.objects.remove(o, do_unlink=True)

def ref_plane(name, file, corners):
    """corners: world positions of the image's top-left, top-right, bottom-right, bottom-left."""
    img = bpy.data.images.load(REF + "\\" + file, check_existing=True)
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img
    em = nt.nodes.new("ShaderNodeEmission"); out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tex.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], out.inputs[0])
    bm = bmesh.new(); vs = [bm.verts.new(c) for c in corners]; f = bm.faces.new(vs)
    uv = bm.loops.layers.uv.new()
    for loop, t in zip(f.loops, ((0, 1), (1, 1), (1, 0), (0, 0))): loop[uv].uv = t
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); C_REF.objects.link(o)
    o.hide_select = True
    return o

def rect_side(file, w, h, m_px, cx_px, cy_px, ground_or_center, plane_x):
    # side photo: image left = +Y (front). (cx_px, cy_px) maps to (y=0, z=0).
    yl, yr = cx_px * m_px, -(w - cx_px) * m_px
    zt, zb = cy_px * m_px, -(h - cy_px) * m_px
    return [(plane_x, yl, zt), (plane_x, yr, zt), (plane_x, yr, zb), (plane_x, yl, zb)]

K = 2.8 / 595
ref_plane("REF_Side", "side.png", rect_side("side.png", 1089, 514, K, 547.5, 357.5, None, 2.6))

# front photo: viewed from +Y, image right = -X. Real body width 1.890 m x 1.024 = 1.935 m spans px 140..1090; ground at py 700.
mf = 1.935 / 950; cxf, gyf = 615, 700
ref_plane("REF_Front", "front.png", [(cxf * mf, -3.2, -0.336 + gyf * mf), (-(1221 - cxf) * mf, -3.2, -0.336 + gyf * mf),
                                     (-(1221 - cxf) * mf, -3.2, -0.336 - (805 - gyf) * mf), (cxf * mf, -3.2, -0.336 - (805 - gyf) * mf)])
# rear photo: viewed from -Y, image right = +X. Body spans px 60..1065; ground at py 785.
mr = 1.935 / 1005; cxr, gyr = 562.5, 785
ref_plane("REF_Rear", "rear.png", [(-cxr * mr, 3.2, -0.336 + gyr * mr), ((1160 - cxr) * mr, 3.2, -0.336 + gyr * mr),
                                   ((1160 - cxr) * mr, 3.2, -0.336 - (789 - gyr) * mr), (-cxr * mr, 3.2, -0.336 - (789 - gyr) * mr)])

def cam(name, loc, target, ortho=None, lens=50):
    c = bpy.data.cameras.new(name); o = bpy.data.objects.new(name, c); C_CAM.objects.link(o)
    o.location = loc
    d = Vector(target) - Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    if ortho: c.type, c.ortho_scale = 'ORTHO', ortho
    else: c.lens = lens
    c.clip_end = 100
    return o

T = (0, 0, 0.38)
cam("CAM_Front", (0, 12, 0.38), T, 2.9)
cam("CAM_Side", (-12, 0, 0.38), T, 5.3)
cam("CAM_Rear", (0, -12, 0.38), T, 2.9)
top = cam("CAM_Top", (0, 0, 12), (0, 0, 0), 5.3); top.rotation_euler = (0, 0, 0)  # image up = +Y (front)
cam("CAM_Front34", (-5.6, 6.2, 2.0), (0, 0.2, 0.3), lens=50)
cam("CAM_Rear34", (-5.6, -6.2, 2.0), (0, -0.2, 0.3), lens=50)
print("REF", [o.name for o in C_REF.objects], "CAMS", [o.name for o in C_CAM.objects])

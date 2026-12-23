"""python glb_to_source.py <file.glb or .zip> <Car>      A Meshy GLB, or an FBX zip with too many triangles, in, <Car>/Source/ out, laid out like Meshy's FBX zip; then run propose.
Reduces the mesh once to about 200,000 triangles (raw.py and the seam finder are made for that size). The base colour is a JPEG in the GLB: it becomes
a PNG and keeps Meshy's XMP block byte for byte. The other two pictures are copied as they are, and so are all of a zip's. Stops when a picture has no Meshy identifiers."""
import sys, os, json, shutil, struct, subprocess, zipfile, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from process_car import BLENDER, CARS
TRIANGLES = 200000; XMP = b"http://ns.adobe.com/xap/1.0/\0"; IDS = (b'meshy:AIGenerated="true"', b"meshy:ContentID=", b'meshy:Provider="Meshy"')
def pictures(path):
    """base colour, metallic + roughness, normal: the bytes as they are in the GLB"""
    b = open(path, "rb").read(); assert b[:4] == b"glTF", "not a GLB"; n, = struct.unpack("<I", b[12:16]); j = json.loads(b[20:20+n]); data = b[28+n:]; m, = j["materials"]; pbr = m["pbrMetallicRoughness"]
    def picture(t): v = j["bufferViews"][j["images"][j["textures"][t["index"]]["source"]]["bufferView"]]; o = v.get("byteOffset", 0); return data[o:o+v["byteLength"]]
    return [picture(t) for t in (pbr["baseColorTexture"], pbr["metallicRoughnessTexture"], m["normalTexture"])]
def jpeg_xmp(b):
    assert b[:2] == b"\xff\xd8", "the base colour is not a JPEG"; i = 2
    while b[i] == 0xff and b[i+1] != 0xda:                             # up to the start of the picture data
        n, = struct.unpack(">H", b[i+2:i+4]); d = b[i+4:i+2+n]; i += 2+n
        if b[i-n-1] == 0xe1 and d.startswith(XMP): return d[len(XMP):]
    sys.exit("STOP: no XMP block in the base colour")
def add_xmp(path, xmp):
    b = open(path, "rb").read(); d = b"iTXtXML:com.adobe.xmp\0\0\0\0\0"+xmp            # right after the header, as in Meshy's own PNGs
    open(path, "wb").write(b[:33]+struct.pack(">I", len(d)-4)+d+struct.pack(">I", zlib.crc32(d))+b[33:])
def convert(glb, src, name):
    import bpy, bmesh, numpy as np
    out = lambda s: os.path.join(src, name+s); packed = zipfile.ZipFile(glb) if glb.lower().endswith(".zip") else None; bpy.ops.wm.read_factory_settings(use_empty=True)
    if packed:
        names = packed.namelist(); old, = [n for n in names if n.endswith("_texture.fbx")]; pics = {n[len(old)-len("_texture.fbx"):]: packed.read(n) for n in names if n.endswith(".png") and n.startswith(old[:-len("_texture.fbx")])}; base, rest = pics["_texture.png"], [b for s, b in pics.items() if s != "_texture.png"]
        fbx = os.path.join(bpy.app.tempdir, "in.fbx"); open(fbx, "wb").write(packed.read(old)); bpy.ops.import_scene.fbx(filepath=fbx)
    else: base, *rest = pictures(glb); xmp = jpeg_xmp(base); bpy.ops.import_scene.gltf(filepath=glb, import_shading='SMOOTH')
    for b in (base, *rest):
        if not all(i in b for i in IDS): sys.exit("STOP: a picture has no Meshy identifiers")
    o, = [o for o in bpy.data.objects if o.type == 'MESH']; bpy.context.view_layer.objects.active = o; o.select_set(True); me = o.data
    bm = bmesh.new(); bm.from_mesh(me); before = len(bm.faces); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.to_mesh(me); bm.free()      # a GLB splits points along texture borders; left open they would tear
    d = o.modifiers.new("once", 'DECIMATE'); d.ratio = min(1, TRIANGLES/len(me.polygons)); bpy.ops.object.modifier_apply(modifier="once"); n = len(me.polygons)
    os.makedirs(src, exist_ok=True)
    for s, b in pics.items() if packed else zip(("_metallic_roughness.png", "_normal.png"), rest): open(out(s), "wb").write(b)
    if packed: i = bpy.data.images.load(out("_texture.png")); xmp = base
    else: jpg = os.path.join(bpy.app.tempdir, "base.jpg"); open(jpg, "wb").write(base); i = bpy.data.images.load(jpg); i.pixels[0]; i.file_format = 'PNG'; i.filepath_raw = out("_texture.png"); i.save(); add_xmp(out("_texture.png"), xmp)
    m = bpy.data.materials.new("Material"); x = m.node_tree.nodes.new("ShaderNodeTexImage"); x.image = i; m.node_tree.links.new(x.outputs[0], next(k for k in m.node_tree.nodes if k.type == 'BSDF_PRINCIPLED').inputs["Base Color"])
    me.materials.clear(); me.materials.append(m); points = lambda o: np.array([o.matrix_world @ v.co for v in o.data.vertices]); want = points(o)
    bpy.ops.export_scene.fbx(filepath=out("_texture.fbx"), use_selection=True, apply_scale_options='FBX_SCALE_ALL', bake_space_transform=True, bake_anim=False, path_mode='RELATIVE')
    # read back what was written
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=out("_texture.fbx")); o, = bpy.data.objects; got = points(o); p = open(out("_texture.png"), "rb").read()
    assert len(o.data.polygons) == n and len(o.data.uv_layers) == 1 and want.shape == got.shape and abs(want-got).max() < 1e-5, "the FBX reads back differently"
    assert xmp in p and all(i in p for i in IDS), "identifiers lost"
    print("SOURCE", before, "->", n, "triangles, size", np.ptp(got, 0).round(3), "\nSOURCE Meshy identifiers in all", 1+len(rest), "pictures")
if __name__ == "__main__":
    if "--" in sys.argv: convert(*sys.argv[sys.argv.index("--")+1:])
    else:
        if len(sys.argv) != 3 or os.path.basename(sys.argv[2]) != sys.argv[2] or sys.argv[2].startswith(("_", ".")): sys.exit(__doc__)
        glb, name = os.path.abspath(sys.argv[1]), sys.argv[2]; src = os.path.join(CARS, name, "Source")
        if not os.path.exists(glb): sys.exit("STOP: no such file: "+glb)
        if os.path.exists(src): sys.exit("STOP: %s is already there" % src)
        r = subprocess.run([BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "--python", os.path.abspath(__file__), "--", glb, src, name], capture_output=True, encoding="utf8", errors="replace"); t = r.stdout+r.stderr
        print("\n".join(l for l in t.splitlines() if l.startswith("SOURCE")))
        if r.returncode: shutil.rmtree(src, ignore_errors=True); sys.exit("STOP: nothing was written\n"+"\n".join(t.splitlines()[-15:]))      # it was not there before this run

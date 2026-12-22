# Writes letters.json: flat outlines of the neon words, once, from a Japanese font: blender -b --factory-startup --python letters.py. build.py only reads the json.
import bpy, bmesh, json, os
from math import radians
WORDS = ["ガソリンスタンド", "ガソリン", "24時間", "ショップ", "給油所", "172", "183", "151", "1", "2", "3", "4"]; out = {}
f = bpy.data.fonts.load("C:/Windows/Fonts/YuGothB.ttc")
for w in WORDS:
    c = bpy.data.curves.new("t", 'FONT'); c.body = w; c.font = f; c.resolution_u = 1; c.fill_mode = 'FRONT'; o = bpy.data.objects.new("t", c); bpy.context.collection.objects.link(o)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.004)
    bmesh.ops.dissolve_limit(bm, angle_limit=radians(9), verts=bm.verts, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bm.verts.ensure_lookup_table(); bm.verts.index_update()
    X, Y = [v.co.x for v in bm.verts], [v.co.y for v in bm.verts]; h = max(Y)-min(Y); cx, cy = (max(X)+min(X))/2, (max(Y)+min(Y))/2
    out[w] = {"v": [[round((v.co.x-cx)/h, 4), round((v.co.y-cy)/h, 4)] for v in bm.verts], "f": [[v.index for v in p.verts] for p in bm.faces], "e": [[e.verts[0].index, e.verts[1].index, e.link_faces[0].index] for e in bm.edges if len(e.link_faces) == 1]}
    print("WORD", w.encode("unicode_escape").decode(), len(out[w]["f"]), len(out[w]["e"]), "width", round((max(X)-min(X))/h, 2)); bpy.data.objects.remove(o)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "letters.json"), "w"), separators=(",", ":"))

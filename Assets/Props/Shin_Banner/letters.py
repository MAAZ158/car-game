# Writes letters.json: flat triangles of the sign letters, once, from a Japanese font: blender -b --factory-startup --python letters.py. build.py only reads the json.
# Plain words, no names: ramen, karaoke, izakaya (pub), sushi, game, cafe, medicine, sake, good luck.
import bpy, bmesh, json, os
from math import radians
f = bpy.data.fonts.load("C:/Windows/Fonts/YuGothB.ttc"); out = {}
for ch in sorted(set("ラーメンカラオケ居酒屋寿司ゲーム薬カフェ")):
    c = bpy.data.curves.new("t", 'FONT'); c.body = ch; c.font = f; c.resolution_u = 1; c.fill_mode = 'FRONT'; o = bpy.data.objects.new("t", c); bpy.context.collection.objects.link(o)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.006)
    bmesh.ops.dissolve_limit(bm, angle_limit=radians(14), verts=bm.verts, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bm.verts.index_update(); v = [(p.co.x, p.co.y) for p in bm.verts]
    lo, hi = [min(p[i] for p in v) for i in (0, 1)], [max(p[i] for p in v) for i in (0, 1)]; s = 1/max(max(hi[i]-lo[i] for i in (0, 1)), .55)      # biggest side 1, middle at 0
    out[ch] = {"v": [[round((p[i]-(lo[i]+hi[i])/2)*s, 4) for i in (0, 1)] for p in v], "f": [[q.index for q in t.verts] for t in bm.faces]}
    print("LETTER", ascii(ch), len(bm.faces))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "letters.json"), "w"), separators=(",", ":"))

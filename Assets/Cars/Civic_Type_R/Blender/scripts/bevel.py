# Soft edges on the body and glass (bevel modifier, live). Run after build.py.
import bpy
for name, w, seg in (("Body_Paint", 0.07, 3), ("Glass", 0.03, 2)):
    o = bpy.data.objects[name]
    if "Soften" not in o.modifiers:
        m = o.modifiers.new("Soften", 'BEVEL'); m.width, m.segments, m.limit_method, m.angle_limit = w, seg, 'ANGLE', 0.52
        m.harden_normals = False
        o.modifiers.move(o.modifiers.find("Soften"), 0)  # before the arch cuts, so the arches stay crisp
    print(name, [m.name for m in o.modifiers])
dg = bpy.context.evaluated_depsgraph_get()
tris = {o.name: sum(len(p.vertices) - 2 for p in o.evaluated_get(dg).data.polygons) for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith(("CUT_", "REF_"))}
print("TRIS", tris, "total", sum(tris.values()))

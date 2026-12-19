# Builds library.blend: the parts every car shares (wheels, rims, interior, lamps), made by the scripted car's own scripts.
# blender -b --factory-startup --python library.py      (process_car.py runs this when library.blend is missing)
import bpy, os, subprocess, tempfile
PIPE = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(os.path.dirname(PIPE), "Civic_Type_R", "Blender", "scripts"); B = [bpy.app.binary_path, "-b", "--python-exit-code", "1"]
KEEP = ("Tyre_", "Rim_", "BrakeDisc_", "Caliper_", "Interior", "Headlight", "Taillight", "Reverse", "Light_")
with tempfile.TemporaryDirectory() as t:                               # in a temp folder: the scripted car's own .blend files stay as they are
    d = os.path.join(t, "Civic_Type_R_detail.blend")
    subprocess.run(B+["--python", os.path.join(S, "detail.py"), "--python-expr", "import bpy; bpy.ops.wm.save_as_mainfile(filepath=%r)" % d], check=True, stdout=subprocess.DEVNULL)
    subprocess.run(B+[d, "--python", os.path.join(S, "export_prep.py")], check=True, stdout=subprocess.DEVNULL)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(t, "Civic_Type_R_export.blend"))
    for o in [o for o in bpy.data.objects if not o.name.startswith(KEEP)]: bpy.data.objects.remove(o)
    n = {o.name: len(o.data.polygons) for o in bpy.data.objects}; assert sum(k.startswith(KEEP[:4]) for k in n) == 16 and "Interior" in n, n
    bpy.data.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(PIPE, "library.blend")); print("LIBRARY", n)

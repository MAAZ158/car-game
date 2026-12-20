# The window of --watch (process_car.py opens it): blender --factory-startup --python watch.py -- <car folder> <status file>
# Only looks: it loads the file each step has written, frames the car and shows the step's name. The steps themselves run exactly as without --watch.
import bpy, json, os, sys, traceback
from mathutils import Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); CAR, STATUS = sys.argv[sys.argv.index("--")+1:][:2]; seen = -1; todo = []
bpy.context.preferences.view.show_splash = False; bpy.context.preferences.view.smooth_view = 0
def load(s):
    if s["blend"]: bpy.ops.wm.open_mainfile(filepath=s["blend"], load_ui=False)
def look(s):
    if s["blend"]:
        if s["blend"].endswith("_export.blend"):                       # the finished parts get their colours from previews.py
            for m in ("previews", "checks"): sys.modules.pop(m, None)
            import previews; previews.dress((.02, .10, .42), (.05,)*3)
        if "HP_All" in bpy.data.objects: bpy.data.objects["HP_All"].hide_set(True)          # a copy of all parts together
    win = bpy.context.window_manager.windows[0]; area = max((a for a in win.screen.areas if a.type == 'VIEW_3D'), key=lambda a: a.width*a.height); sp = area.spaces.active
    area.header_text_set(s["text"]); win.workspace.status_text_set(s["text"]); sp.shading.type = 'MATERIAL'; sp.overlay.show_overlays = False
    if s["blend"]:
        with bpy.context.temp_override(window=win, area=area, region=next(r for r in area.regions if r.type == 'WINDOW')): sp.region_3d.view_rotation = Euler((1.25, 0, 2.5)).to_quaternion(); bpy.ops.view3d.view_all()
    area.tag_redraw()
def tell(s): open(STATUS+".seen", "w").write(str(s["n"]))              # process_car.py waits for this
def tick():
    """one thing per call: Blender crashes when a file is loaded and drawn in the same call"""
    global seen
    if not todo:
        try: s = json.load(open(STATUS, encoding="utf8"))
        except (OSError, ValueError): return .2                        # not written yet
        if s["n"] == seen: return .2
        seen = s["n"]; todo.extend((f, s) for f in (load, look, tell))
    f, s = todo.pop(0)
    try: f(s)
    except Exception: traceback.print_exc()                            # a picture that fails must not hold up the build
    return .05
bpy.app.timers.register(tick, persistent=True)

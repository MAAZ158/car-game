# Ginmon townhouse, dark design, after the owner's picture: panel strips beside tall windows, fins and wall lamps round the door, bronze canopy band. V2: one wide window a floor, wider panels.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Building"))
from building import *
FL = [5.0, 3.8, 3.8, 3.8]
b = Building(8.40, 9.48, FL, parapet=1.0)                                  # 0.6 m less deep: room for the canopy in front and a bronze step at the back
b.body.fix["wall"] = "wall2"                                               # dark veined marble of the shared Gin_Sheet instead of the cream one
b.face("front", 0, [("fins", 1.4), ("stone", .6), ("door", 2.0), ("stone", .6), ("fins", 1.4)])
if VARIANT == 1: b.face("front", "1-3", [("panel", 1.3), ("stone", .35), ("glass", 3.2, 3), ("stone", .35), ("panel", 1.3)])
else: b.face("front", "1-3", [("panel", 1.5), ("glass", 3.9, 2), ("panel", 1.5)])
b.face("left", "0-3", [("stone", 1)]); b.face("right", "0-3", [("stone", 1)]); b.face("back", "0-3", [("stone", 1)])
b.room(0, "lounge", depth=4); b.room(1, "gallery", depth=4); b.room(2, "lounge", depth=4); b.room(3, "empty", depth=4)
Y = -b.d
b.body.box("trim", (-b.w+.02, -5.03, 4.62), (b.w-.02, Y+.15, 5.02))         # bronze canopy band over the ground floor
b.light.box(None, (-b.w+.12, -4.98, 4.59), (b.w-.12, Y+.05, 4.63))         # glowing line under it
for x in (-1.78, 1.78):                                                    # wall lamps beside the door
    b.body.box("trim", (x-.13, Y-.06, 2.05), (x+.13, Y+.02, 2.95))
    b.light.box(None, (x-.08, Y-.10, 2.12), (x+.08, Y-.05, 2.88))
b.body.box("trim", (-3.9, b.d-.03, 0), (3.9, 5.03, .35))                   # bronze step at the back, keeps the footprint centred
b.finish()

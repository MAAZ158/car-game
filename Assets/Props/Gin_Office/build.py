# Ginmon office after the owner's picture: wide glass middle and a narrow glass bay between marble pilasters, one tall panel strip, glass lobby under a bronze canopy band.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Building"))
from building import *
b = Building(16.80, 13.40, [5.2, 3.8, 3.8, 3.8, 3.8, 3.8], parapet=1.0)    # 0.6 m less deep: room for the canopy in front and a bronze step at the back
b.face("front", 0, [("stone", .5), ("glass", 2.2, 1), ("stone", .4), ("door", 3.0), ("glass", 3.2, 1), ("stone", .6), ("glass", 2.0, 1), ("stone", .7)])
b.face("front", "1-5", [("stone", .5), ("panel", 1.2), ("stone", .7), ("glass", 6.0, 4), ("stone", .6), ("glass", 2.0, 1), ("stone", .7)])
b.face("left", "0-5", [("stone", 1)]); b.face("right", "0-5", [("stone", 1)]); b.face("back", "0-5", [("stone", 1)])
b.room(0, "boutique", depth=4); b.room(1, "lounge", depth=4); b.room(2, "gallery", depth=4); b.room(3, "gallery", depth=4); b.room(4, "empty", depth=4); b.room(5, "empty", depth=4)
Y = -b.d
b.body.box("trim", (-b.w+.02, -6.99, 4.8), (b.w-.02, Y+.15, 5.22))          # bronze canopy band over the lobby
b.light.box(None, (-b.w+.12, -6.94, 4.77), (b.w-.12, Y+.05, 4.81))          # glowing line under it
b.body.box("trim", (-7.8, b.d-.03, 0), (7.8, 6.99, .35))                    # bronze step at the back, keeps the footprint centred
b.finish()

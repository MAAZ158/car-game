# Ginmon salon after the owner's picture: glass middle between marble pilasters, panel strips and fins either side, shopfront under a bronze canopy band. V2: two windows a floor.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Building"))
from building import *
b = Building(14.00, 9.48, [5.0, 3.9, 3.9, 3.9], parapet=.70)               # 0.6 m less deep: room for the canopy in front and a bronze step at the back
b.face("front", 0, [("stone", .6), ("fins", .5), ("glass", 1.6, 1), ("stone", .5), ("door", 2.6), ("stone", .5), ("glass", 1.6, 1), ("fins", .5), ("stone", .6)])
if VARIANT == 1: b.face("front", "1-3", [("stone", .5), ("fins", .4), ("panel", .8), ("stone", .7), ("glass", 4.6, 3), ("stone", .7), ("panel", .8), ("fins", .4), ("stone", .5)])
else: b.face("front", "1-3", [("stone", .5), ("panel", .8), ("glass", 2.6, 2), ("stone", .7), ("glass", 2.6, 2), ("panel", .8), ("stone", .5)])
b.face("left", "0-3", [("stone", 1)]); b.face("right", "0-3", [("stone", 1)]); b.face("back", "0-3", [("stone", 1)])
b.room(0, "boutique", depth=4); b.room(1, "lounge", depth=4); b.room(2, "gallery", depth=4); b.room(3, "empty", depth=4)
Y = -b.d
b.body.box("trim", (-b.w+.02, -5.03, 4.6), (b.w-.02, Y+.15, 5.02))          # bronze canopy band over the shopfront
b.light.box(None, (-b.w+.12, -4.98, 4.57), (b.w-.12, Y+.05, 4.61))          # glowing line under it
b.body.box("trim", (-6.4, b.d-.03, 0), (6.4, 5.03, .35))                    # bronze step at the back, keeps the footprint centred
b.finish()

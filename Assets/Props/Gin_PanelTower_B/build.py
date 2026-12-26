# Ginmon panel tower, dark design, after the owner's picture: one great glowing panel over five floors beside a column of glass rooms, glass shopfront under a bronze canopy band.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Building"))
from building import *
b = Building(12.32, 11.72, [5.5, 4.0, 4.0, 4.0, 4.0, 4.0], parapet=1.4)    # 0.6 m less deep: room for the canopy in front and a bronze step at the back
b.body.fix["wall"] = "wall2"                                               # dark veined marble of the shared Gin_Sheet instead of the cream one
b.face("front", 0, [("fins", .6), ("glass", 4, 2), ("door", 2.2), ("glass", 4, 2), ("fins", .6)])
b.face("front", "1-5", [("stone", .4), ("panel", 6.5), ("stone", .35), ("glass", 3.2, 2), ("stone", .4)])
b.face("left", "0-5", [("stone", 1)]); b.face("right", "0-5", [("stone", 1)]); b.face("back", "0-5", [("stone", 1)])
b.room(0, "boutique", depth=4); b.room(1, "lounge", depth=4); b.room(2, "gallery", depth=4); b.room(3, "gallery", depth=4); b.room(4, "gallery", depth=4); b.room(5, "empty", depth=4)
Y = -b.d
b.body.box("trim", (-b.w+.02, -6.15, 5.1), (b.w-.02, Y+.15, 5.55))          # bronze canopy band over the shopfront
b.light.box(None, (-b.w+.12, -6.10, 5.07), (b.w-.12, Y+.05, 5.11))          # glowing line under it
b.body.box("trim", (-5.6, b.d-.03, 0), (5.6, 6.15, .35))                    # bronze step at the back, keeps the footprint centred
b.finish()

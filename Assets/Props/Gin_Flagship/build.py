# Ginmon flagship store after the owner's picture: corner building, marble and bronze, glowing panels, real rooms. V2 is the mirror image.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Building"))
from building import *
b = Building(16.80, 15.68, [5.5, 4.5, 4.5, 4.5], parapet=1.70)
b.face("front", 0, [("stone", .7), ("fins", .7), ("glass", 5.0, 4), ("fins", .8), ("door", 3.3), ("fins", .8), ("glass", 4.2, 2)])
b.face("front", "1-3", [("glass", .9, 1), ("panel", 1.7), ("glass", 4.9, 3), ("panel", 2.9), ("glass", 5.1, 3)])
b.face("right", 0, [("glass", 5.4, 3), ("fins", .9), ("stone", 9.0)])
b.face("right", "1-3", [("glass", 4.6, 2), ("panel", 2.0), ("stone", 8.7)])
b.face("back", "0-3", [("win", 1, 3)])
b.room(0, "showroom", colour="red"); b.room(1, "boutique", "lounge"); b.room(2, "gallery", "restaurant"); b.room(3, "lounge", "office")
b.finish(mirror=VARIANT == 2)

# Kiri_ParkingLamp: slim steel car park lamp with one small head, after Maaz's night photo. The head points to the front (-Y). The lowest BURY metres go into the ground.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriParking"))
from parking import *
if __name__ == "__main__":
    parking_sheet(); B, G = Faces(), Faces(); H = BURY+4.60
    box(B, (0, 0, BURY/2+.05), (.36, .36, BURY+.10), "conc", skip="b"); B.rev([(.085, BURY+.09), (.085, BURY+.55), (.055, BURY+.60), (.045, H)], 8, strip="galv", cap1=True)
    B.beam((0, .03, H-.09), (0, -.34, H+.03), (.05, .05), strip="galv", up=Z); d = Vector((0, -1, .20)).normalized(); c = Vector((0, -.52, H+.06)); B.beam(c-d*.26, c+d*.26, (.24, .08), (.20, .05), strip="dark", up=Z)
    n = Vector((0, -d.z, d.y))*1; n = n if n.z < 0 else -n; q = lambda a, b: c+d*(a*.20-.01)+X*(b*.085)+n*(.044-.004*a); G.add([q(-1, -1), q(1, -1), q(1, 1), q(-1, 1)], [(0, 0)]*4, n)
    part("Pole", [B.obj("Pole")]); part("Light", [G.obj("Light")])

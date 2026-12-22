# Kiri_WheelStop: the two low concrete wheel stops of ONE parking space, after Maaz's photos. A hidden 6 mm sliver at ground level joins them, so one part serves one space.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriParking"))
from parking import *
if __name__ == "__main__":
    parking_sheet(); B = Faces()
    for x in (-.66, .66): box(B, (x, 0, .06), (.62, .17, .12), "conc", skip="b", top=(.95, .62))
    B.wire((-.66, 0, .003), (.66, 0, .003)); part("Body", [B.obj("Body")])

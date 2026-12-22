# Kiri_PowerWires: one span of black wires for Kiri_PowerPole, 28 m (100 studs) along y, sagging in the middle. Stretch its Y size to the distance between two poles.
# z 0 is the lowest point of the lower cables, 6.45 m above the poles' feet. Upper wires end at z 3.89, lower cables at 0.95 and 0.70.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriStreet"))
from street import *
street_sheet(); HALF, SEG = 14.0, 12
def span(F, x, y0, z, sag, r):
    p = [(x, HALF*(2*k/SEG-1), z-sag*(1-(2*k/SEG-1)**2)) for k in range(SEG+1)]; cable(F, p, r, 4)
W, C = Faces(), Faces()
for x in (-1.1, .5, 1.1): span(W, x, 0, 3.89, .55, .016)
for z in (.95, .70): span(C, .27, 0, z, .70, .024)
for y in (-HALF, HALF):                                                # each part is one connected mesh: slivers hidden inside the poles' insulators, arm and rack
    a = lambda x, z: Vector((x, y, z)); W.wire(a(-1.1, 3.89), a(-1.1, 3.55), a(1.1, 3.55), a(1.1, 3.89)); W.wire(a(.5, 3.89), a(.5, 3.55)); C.wire(a(.27, .95), a(.27, .70))
part("Wires", [weld(W.obj("Wires"))]); part("Cables", [weld(C.obj("Cables"))])

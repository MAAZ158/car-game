# Kiri_PowerPole: silver steel electric pole. V1 one transformer, V2 two transformers and a switch box. The arm runs along x; the wires (Kiri_PowerWires) run along y.
# Wires meet the three upper insulators at z 10.34 (x -1.10, 0.50, 1.10) and the rack at x 0.27, z 7.40 and 7.15.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriStreet"))
from street import *
street_sheet(); B = Faces(); ZA = 10.0; rad = lambda z: .17-.055*z/10.8
B.rev([(rad(0), 0), (rad(5.4), 5.4), (rad(10.8), 10.8)], 10, strip="steel", cap1=True); B.rev([(.235, .02), (.17, .09)], 10, strip="steel")
for z in (7.0,): B.rev([(rad(z)+.008, z), (rad(z)+.008, z+.07)], 10, strip="grey")          # bands
def insulator(x, z0, s=1):
    p = [(.06, 0), (.032, .12), (.055, .13), (.022, .28)]; p = [(r, z0+s*z) for r, z in p]; B.rev(p if s > 0 else p[::-1], 6, c=(x, AY), strip="porcelain", cap1=s > 0, cap0=s < 0)
AY = 0                                                                 # the arm runs through the pole, so wires from both sides meet its insulators
B.beam((-1.2, AY, ZA), (1.2, AY, ZA), (.11, .12), strip="steel"); B.rev([(.135, ZA-.03), (.135, ZA+.03)], 10, strip="grey")
for x in (-1.1, .5, 1.1): insulator(x, ZA+.06)
for x in (-.75, .85): insulator(x, ZA-.06, -1)
for s in (-1, 1): B.beam((s*.62, -.05, ZA-.05), (s*.02, -.135, ZA-.72), (.045, .02), strip="steel", caps="", up=Y)                     # V brace
def transformer(x, y, z):
    B.rev([(.24, z), (.24, z+.72), (.265, z+.73), (.265, z+.79), (.10, z+.86)], 10, c=(x, y), strip="grey", cap0=True, cap1=True)
    B.rev([(.07, z+.85), (.04, z+.95), (.06, z+.96), (.025, z+1.05)], 5, c=(x, y), strip="porcelain", cap1=True)
    d = Vector((x, y, 0)).normalized()
    for h in (.18, .58): B.beam(d*.1+Z*(z+h), Vector((x, y, z+h))-d*.2, (.10, .06), strip="steel", caps="")
    return Vector((x, y, z+1.04))
if VARIANT == 1:
    t = transformer(0, -.44, 8.2); arc = lambda a, b, c: [Vector(a)*(1-k)**2+Vector(b)*2*k*(1-k)+Vector(c)*k*k for k in (0, .25, .5, .75, 1)]
    cable(B, arc((-.75, AY, ZA-.32), (-.72, -.55, 9.1), t), .014, 3); cable(B, arc((.85, AY, ZA-.32), (.80, -.1, 8.7), (.05, -.05, 8.75)), .014, 3)
else:
    a, b = transformer(-.43, -.05, 8.2), transformer(.43, .05, 8.25); arc = lambda a, b, c: [Vector(a)*(1-k)**2+Vector(b)*2*k*(1-k)+Vector(c)*k*k for k in (0, .33, .66, 1)]
    cable(B, arc((-.75, AY, ZA-.32), (-.70, -.12, 9.45), a), .014, 3); cable(B, arc((.85, AY, ZA-.32), (.75, 0, 9.5), b), .014, 3)
    cable(B, [(-.43, -.05, 8.22), (-.43, -.07, 7.86), (-.36, -.1, 7.72), (-.1, -.17, 7.70)], .022, 4, "grey"); B.beam((-.02, -.2, 7.45), (-.02, -.2, 7.85), (.2, .14), strip="grey")
B.beam((.05, 0, 7.275), (.27, 0, 7.275), (.05, .05), strip="steel", caps=""); B.beam((.27, 0, 7.08), (.27, 0, 7.47), (.05, .05), strip="steel")
for z in (7.40, 7.15): B.rev([(.055, z-.05), (.04, z), (.055, z+.05)], 5, c=(.27, 0), strip="porcelain")
for k, z in enumerate((2.4, 3.3, 4.2, 5.1)): s = (-1) ** k; B.beam((s*.12, 0, z), (s*.30, 0, z), (.022, .022), strip="steel", caps="1")   # climbing bolts, out of reach from the ground
part("Body", [weld(B.obj("Body"))])

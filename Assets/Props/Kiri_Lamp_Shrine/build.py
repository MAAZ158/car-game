# Kiri_Lamp_Shrine: worn red wooden post lamp with a lantern box under a small curved gable roof (ridge front to back), crossed beams below the box, iron collars.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriLamps"))
from kit import *
sheet(); B, G = Faces(), Faces()                                       # Body, Light
B.beam((0, 0, 0), (0, 0, .05), (.42, .42), strip="iron", caps="1"); B.beam((0, 0, .05), (0, 0, .22), (.24, .24), strip="iron", caps="1")
B.beam((0, 0, .2), (0, 0, 1.55), (.17, .17), strip="red", caps=""); B.beam((0, 0, 1.52), (0, 0, 1.8), (.19, .19), strip="iron", caps="0")
B.beam((-.46, 0, 1.79), (.46, 0, 1.79), (.09, .09), strip="red"); B.beam((0, -.46, 1.785), (0, .46, 1.785), (.09, .09), strip="red")              # crossed beams
for s in (-1, 1):
    B.beam((-.37, s*.25, 1.87), (.37, s*.25, 1.87), (.07, .08), strip="red"); B.beam((s*.25, -.37, 1.865), (s*.25, .37, 1.865), (.07, .08), strip="red")   # frame round the floor
B.beam((0, 0, 1.83), (0, 0, 1.9), (.46, .46), strip="red")
top = panes(B, G, (0, 0), 1.9, 2.36, .235, .285, [("v", .14), ("v", .21), ("v", .79), ("v", .86), ("h", .12), ("h", .19), ("h", .81), ("h", .88)], w=.013, post=.055, strip="red")
B.beam((0, 0, 2.35), (0, 0, 2.42), (.66, .66), strip="red"); G.wire(top, (0, 0, 2.37))
prof = [(0, 2.83), (.2, 2.65), (.44, 2.5), (.7, 2.42)]; T, D = .045, .56                             # half roof, concave; thickness, half depth
for s in (-1, 1):
    for (a, z), (b, y) in zip(prof, prof[1:]):
        L = ((b-a)**2+(z-y)**2)**.5; n = Vector((s*(z-y), 0, b-a))
        for o, m in ((0, 1), (-T, -1)): B.add([(s*a, -D, z+o), (s*b, -D, y+o), (s*b, D, y+o), (s*a, D, z+o)], [S("roof", u, v) for u, v in ((0, a), (0, b), (2*D, b), (2*D, a))], n*m)
    for e in (-1, 1):                                                  # gable edges: a red board with a grey strip along its top
        B.path([(s*a, e*(D+.02), z-.035) for a, z in prof], .05, .125, "red", "1"); B.path([(s*a, e*(D+.005), z+.025) for a, z in prof], .1, .04, "stone", "1")
    B.beam((s*.69, -D-.02, 2.4), (s*.69, D+.02, 2.4), (.03, .06), strip="red", caps="")
B.beam((0, -.6, 2.85), (0, .6, 2.85), (.11, .1), strip="stone")                                                             # ridge
for e in (-1, 1):                                                      # gable walls, a small hanging ornament in each
    B.add([(-.33, e*.33, 2.4), (.33, e*.33, 2.4), (.33, e*.33, 2.54), (.2, e*.33, 2.63), (0, e*.33, 2.81), (-.2, e*.33, 2.63), (-.33, e*.33, 2.54)], [S("red", x, y) for x, y in ((0, 0), (.66, 0), (.66, .3), (.5, .5), (.33, .95), (.16, .5), (0, .3))], (0, e, 0))
    B.beam((0, e*(D+.025), 2.76), (0, e*(D+.025), 2.63), (.05, .03), (.11, .03), strip="red", caps="1"); B.beam((0, e*(D+.025), 2.63), (0, e*(D+.025), 2.58), (.11, .03), (.02, .03), strip="red", caps="")
finish(B, G)

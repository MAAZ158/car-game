# Streetlight_Single: tapered pole on a base sleeve, one smooth quarter-circle arm reaching over the road (-Y), oval rounded lamp head
# with a warm lens underneath. Pole, sleeve, arm and head are one part (dark metal), the lens is the Light part (neon). Metres, foot at the origin.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from lib import *

TOP, BEND, REACH = 7.2, .7, 1.6                                        # pole top, arm bend radius, pole axis to lamp centre
HEAD = (.17, .35, .14)                                                 # lamp head half width (x), half length (y), height
arc = [(0, -BEND+BEND*cos(a), TOP+BEND*sin(a)) for a in (pi/2*i/8 for i in range(9))]   # quarter circle: up the pole, then out over the road
Z = arc[-1][2]                                                         # arm height at the head
pole = tube_along([(0, 0, .5)]+arc+[(0, -REACH+.15, Z)], [.1]+[.068-.013*i/8 for i in range(9)]+[.05], 12)   # one tube: taper up the pole, thinner along the arm
sleeve = lathe([(.16, 0), (.16, .5), (.145, .56), (.12, .6), (.095, .6)], 12)            # base sleeve, its top ring goes inside the pole
head = lathe([(.9, 0), (.97, .15), (1, .45), (.85, .75), (.55, .95), (0, 1)], 16)       # profile in head units: lip, rounded side, domed top
head.scale = (HEAD[0], HEAD[1], HEAD[2]); head.location = (0, -REACH, Z-.06)
lens = lathe([(0, .02), (.9, .02)], 16); lens.scale = head.scale; lens.location = head.location
part("Pole", [pole, sleeve, head]); part("Light", [lens])

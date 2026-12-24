# Dark stone bench in one bent piece, after Maaz's sheet.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Street"))
from street import *
sheet(); B = Faces(); L, H, T, D, R = .84, .42, .10, .26, .11          # half length, height, thickness, half depth, outer corner
arc = lambda r, x, s: [(s*(x+r*sin(a)), H-R+r*cos(a)) for a in (0, pi/8, pi/4, 3*pi/8, pi/2)]
out = [(-L, 0)]+arc(R, L-R, -1)[::-1]+arc(R, L-R, 1)+[(L, 0)]; inn = [(-L+T, 0)]+arc(R-T, L-R, -1)[::-1]+arc(R-T, L-R, 1)+[(L-T, 0)]; d = 0
for (a, b), (c, e) in zip(zip(out, out[1:]), zip(inn, inn[1:])):
    n = Vector((a[1]-b[1], 0, b[0]-a[0])); l = n.length; uv = [S("stone", d, .05), S("stone", d+l, .05), S("stone", d+l, .95), S("stone", d, .95)]; d += l
    B.add([(a[0], -D, a[1]), (b[0], -D, b[1]), (b[0], D, b[1]), (a[0], D, a[1])], uv, n); B.add([(c[0], -D, c[1]), (e[0], -D, e[1]), (e[0], D, e[1]), (c[0], D, c[1])], uv, -n)
    for y, m in ((-D, -Y), (D, Y)): B.add([(a[0], y, a[1]), (b[0], y, b[1]), (e[0], y, e[1]), (c[0], y, c[1])], [S("stone", d, .3), S("stone", d+l, .3), S("stone", d+l, .6), S("stone", d, .6)], m)
weld("Body", B)

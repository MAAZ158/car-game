# Bush_Hedge: clipped box hedge, V1 16 studs, V2 8 studs (the grid of Kiri_ParkingWall), closed at both ends: a corner is two pieces set at a right angle.
# After "Long hedge" in Maaz's bush pictures. How it is made: ../_Bushes/bush.py
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Bushes"))
from bush import *
b = Bush(); L = (4.48, 2.24)[VARIANT-1]; W, H = .5, .97; X, Y = Vector((1, 0, 0)), Vector((0, 1, 0)); n = round(L/.56)
FACES = [(-Y, X, L, n, UP, H, 2, W/2), (Y, -X, L, n, UP, H, 2, W/2), (UP, X, L, n, Y, W, 1, H), (X, Y, W, 1, UP, H, 2, L/2), (-X, -Y, W, 1, UP, H, 2, L/2)]     # outward, along, its length, steps, up, its height, steps, distance
for N, A, la, na, B, lb, nb, d in FACES:
    base = N*d+(UP*0 if B is UP else -B*lb/2)
    for i in range(na):
        for j in range(nb): q = [base+A*((i+x)/na-.5)*la+B*(j+y)/nb*lb for x, y in ((0, 0), (1, 0), (1, 1), (0, 1))]; b.dense([Vector((p.x*1.02, p.y*.95, p.z*.97)) for p in q], i, j, [N+UP*.35]*4)
    cx, cy = max(2, round(la/.235)), max(2, round(lb/.235))                                       # leaf cards on a jittered grid
    for i in range(cx):
        for j in range(cy):
            p = base+A*((i+.5+b.R.uniform(-.35, .35))/cx-.5)*la+B*(j+.5+b.R.uniform(-.35, .35))/cy*lb; b.card(p-N*b.R.uniform(0, .03), N, b.R.uniform(.32, .4), CLUSTER, .24)
            if (i+j) % 3 == 0 and N.z+p.z > .5: b.fin(p, N, b.R.uniform(.26, .32))
b.finish()

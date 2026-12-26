# Midtown stepped tower after Maaz's picture: four blocks of dark blue glass getting narrower, three planted terraces with glass railings, glass lobby with bronze frames.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Midtown"))
from midtown import *
t = Tower(); B, L = t.body, t.light; LOW, FLOOR = 6.0, 3.7
BLOCKS = ((8.10, 3.2, 4, 7, 6), (6.75, 2.6, 3, 6, 4), (5.30, 2.1, 3, 5, 4), (3.65, 1.5, 3, 3, 3))      # half width, corner radius, pieces a corner, windows a side, floors
z = LOW
for k, (h, r, n, w, count) in enumerate(BLOCKS):
    path = rounded(h, h, r, n); bays = ([w]+[1]*n)*4; B.glass(path, bays, z, FLOOR, count, ["floor_a", "floor_b", "floor_c"], 21+k)
    if k == 0: B.mullions(path, bays, z-.1, z+count*FLOOR-.2)          # higher up the bars painted on the glass are enough
    for i in range(1, count):
        if k == 0 and i == 2: ring(B, path, z+i*FLOOR); glow_line(L, path, z+i*FLOOR-.30)
        else: floor_line(B, path, z+i*FLOOR)
    z += count*FLOOR
    if k < 3: g, rg = BLOCKS[k+1][:2]; e = (h-.293*r+g-.293*rg)/2+.02; terrace(t, path, z, [(x*e, y*e) for x in (-1, 1) for y in (-1, 1)])      # a shrub in every corner
B.loft("alu", path, [(-.02, z-.12), (.20, z+.05), (.20, z+.85)], cap="roof"); glow_line(L, path, z-.06); B.block("steel", (-1.3, -1.3, z+.8), (1.3, 1.3, 70.0))
lobby(t, rounded(*[BLOCKS[0][i] for i in (0, 0, 1, 2)]), BLOCKS[0][0], BLOCKS[0][1], 4.0, "bronze")
t.finish()

# Kiri_ParkingWall: low block wall with a wire fence on top, after Maaz's photos. V1 = 16 studs, V2 = 8 studs. Front and back look the same.
# The lowest FOOT metres go into the ground, so neighbours can step up and down the hill without a gap under them.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriParking"))
from parking import *
FOOT, HIGH, FENCE = .40, 1.20, .92; L = (4.48, 2.24)[VARIANT-1]; e = L/2; T = FOOT+HIGH
def mesh_png(u, v):
    a, b = (u+v)*4 % 1, (u-v)*4 % 1; d = np.minimum(np.minimum(a, 1-a), np.minimum(b, 1-b)); k = np.clip((.075-d)*24+.5, 0, 1); c = np.ones(u.shape+(5,)); c[..., :3] = np.array((.40, .44, .42))*(.85+.3*(d < .035))[..., None]; c[..., 3] = k; c[..., 4] = k; return c      # diamonds of about 9 cm: smaller ones vanish from a car
if __name__ == "__main__":
    parking_sheet(); texture("Kiri_Parking_Fence.png", 256, mesh_png); B, M = Faces(), Faces()
    box(B, (0, 0, (T-.06)/2), (L, .15, T-.06), "block", skip="bt", start=0); box(B, (0, 0, T-.03), (L, .20, .06), "cap", start=0)
    for x in np.linspace(-e+.03, e-.03, 5-VARIANT): post(B, x, 0, T-.01, T+FENCE)
    for z in (T+.05, T+FENCE-.04): B.beam((-e+.02, 0, z), (e-.02, 0, z), (.03, .03), strip="galv")
    M.add([(-e+.03, 0, T+.04), (e-.03, 0, T+.04), (e-.03, 0, T+FENCE-.03), (-e+.03, 0, T+FENCE-.03)], [(a*(L-.06)/.3733, b*(FENCE-.07)/.3733) for a, b in Q4], -Y)
    part("Body", [B.obj("Body")]); part("Fence", [M.obj("Fence")])

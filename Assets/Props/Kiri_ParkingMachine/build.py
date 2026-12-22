# Kiri_ParkingMachine: yellow payment machine under a small steel roof on a concrete step, after Maaz's close-up. The lowest BURY metres of the step go into the ground.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriParking"))
from parking import *
if __name__ == "__main__":
    parking_sheet(); B, G = Faces(), Faces(); z = lambda h: h+BURY
    box(B, (0, 0, z(.12)/2), (1.62, 1.10, z(.12)), "conc", skip="b"); box(B, (0, .08, z(.19)), (.68, .58, .14), "dark", skip="b"); f = -.23                      # step, grey foot; f: the machine's front
    box(B, (0, .08, z(1.05)), (.74, .62, 1.58), "yellow", skip="t", face={"s": "front"}); box(B, (0, .08, z(1.86)), (.78, .66, .05), "yellow", top=(.94, .94))
    z0 = z(.26); at = lambda a, b: (-.37+a*.74, z0+b*1.58)                                                                                                    # place on the front picture
    def bar(a0, b0, a1, b1, out, strip="dark"): (x0, h0), (x1, h1) = at(a0, b0), at(a1, b1); box(B, ((x0+x1)/2, f-out/2+.004, (h0+h1)/2), (x1-x0, out+.008, h1-h0), strip, skip="n")
    bar(.12, .925, .88, .96, .10); bar(.12, .69, .16, .925, .05); bar(.84, .69, .88, .925, .05); bar(.12, .665, .88, .69, .05); bar(.13, .375, .51, .392, .07)      # hood and frame of the screen, lip of the ticket slot
    bar(.60, .435, .84, .452, .03, "galv"); bar(.90, .20, .925, .27, .03, "galv")
    (x0, h0), (x1, h1) = at(.155, .685), at(.845, .93); G.add([(x0, f-.012, h0), (x1, f-.012, h0), (x1, f-.012, h1), (x0, f-.012, h1)], [(0, 0)]*4, -Y)
    F, K, top = -.47, .47, lambda y: z(2.17)+(-y+.55)*.11                                                                                                      # roof: higher at the front
    for x in (-.74, .74):
        for y in (F, K): B.beam((x, y, z(.11)), (x, y, top(y)), (.05, .05), strip="galv", caps="", up=Y); box(B, (x, y, z(.13)), (.11, .11, .02), "galv", skip="b")
        B.beam((x, F, top(F)-.03), (x, K, top(K)-.03), (.045, .06), strip="galv")
    for y in (F, K): B.beam((-.74, y, top(y)-.03), (.74, y, top(y)-.03), (.045, .06), strip="galv")
    q = lambda x, y, d: Vector((x*.84, y*.62, top(y*.62)+d)); lo = [q(a, b, 0) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; hi = [p+Z*.05 for p in lo]
    B.add(hi, [S("galv", a*1.6, b) for a, b in Q4], Z); B.add(lo, [pic("roof", a, b) for a, b in Q4], -Z)
    for i, n in enumerate((-Y, X, Y, -X)): j = (i+1) % 4; B.add([lo[i], lo[j], hi[j], hi[i]], [S("galv", a*1.4, b) for a, b in Q4], n)
    part("Body", [B.obj("Body")]); part("Screen", [G.obj("Screen")])
    T = Faces(); T.beam((-.55, F+.05, top(F+.05)-.03), (.55, F+.05, top(F+.05)-.03), (.05, .05)); part("Tube", [T.obj("Tube")])                                 # light tube behind the front bar of the roof: the roof keeps the lamp's light off the machine

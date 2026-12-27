import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from quick import *
colours(yellow=(196, 150, 40, "metal"), hazard=(205, 160, 30, "stripes"), concrete=(128, 122, 108, "concrete"), steel=(70, 68, 64, "metal"),
        rust=(120, 62, 38, "metal"), dark=(38, 36, 34), cab=(186, 142, 44, "plain"))
B, L, R = Piece("Body"), Piece("Lamps"), Piece("Beacon")
sx = (-1, 1)
for i in sx:                                                                                   # two A-frame ends
    for xf, xt in ((14.2, 13.3), (11.0, 11.9)):                                                # outer and inner legs: foot x, top x
        for j in sx:
            B.box("concrete", (i*xf-.5, j*7.9-.5, 0), (i*xf+.5, j*7.9+.5, .8))                 # feet
            B.bar("yellow", (i*xf, j*7.9, .7), (i*xt, j*1.4, 15.2), .7)                        # legs lean in
        B.bar("yellow", (i*(xf+(xt-xf)*6/15.2), -(7.9-6.5*6/15.2), 6), (i*(xf+(xt-xf)*6/15.2), 7.9-6.5*6/15.2, 6), .45)   # tie across at 6 m
    for j in sx:
        B.bar("steel", (i*14.2, j*7.9, .9), (i*11.0, j*7.9, .9), .4)                           # sill between the feet
        B.bar("hazard", (i*14.2, j*7.9, .78), (i*(14.2-.9*3/15.2), j*(7.9-6.5*3/15.2), 3.0), .76)   # warning stripes on the outer legs
        B.bar("yellow", (i*(14.2-.9*4/15.2), j*(7.9-6.5*4/15.2), 4), (i*(11.0+.9*4/15.2), j*(7.9-6.5*4/15.2), 4), .4)   # tie between the legs
    B.box("yellow", (i*11.4, -1.9, 15.0), (i*13.8, 1.9, 16.0))                                 # end trucks on top of the legs
for j in sx:
    B.box("yellow", (-13.8, j*.6, 15.9), (13.8, j*1.6, 17.4))                                  # two box girders
    B.bar("yellow", (-13.6, j*2.35, 18.45), (13.6, j*2.35, 18.45), .07)                        # railing
    for x in (-13.6, 0, 13.6): B.bar("yellow", (x, j*2.35, 17.45), (x, j*2.35, 18.5), .07)
B.box("steel", (-13.8, -2.45, 17.38), (13.8, 2.45, 17.5))                                      # walkway deck
B.box("yellow", (-2.6, -1.5, 17.45), (.6, 1.5, 18.3))                                          # trolley
B.box("steel", (-2.3, -1.2, 18.25), (-1.1, -.2, 18.6)); B.box("steel", (-.9, .2, 18.25), (.3, 1.2, 18.6))   # winch motors
B.box("steel", (-1.8, -.9, 15.3), (-.2, .9, 15.95))                                            # hoist block under the girders
for dx, dy in ((-.35, -.35), (.35, -.35), (.35, .35), (-.35, .35)): B.bar("dark", (-1+dx, dy, 15.35), (-1+dx*1.8, dy*1.8, 9.97), .06)   # cables
B.box("steel", (-1.5, -.5, 9.9), (-.5, .5, 10.3))                                              # shackle
B.cyl("steel", (-1, 0, 9.2), (-1, 0, 10.0), 1.7, 12); B.cyl("hazard", (-1, 0, 9.3), (-1, 0, 9.7), 1.76, 12)   # magnet with a striped band
o = lambda x, y, z: (x-1, y, z+7.98)                                                           # rusty wreck stuck to the magnet
B.prism("rust", [(x-1, z+7.98) for x, z in [(-2.25, .16), (2.25, .16), (2.25, .66), (2.0, .80), (.95, .86), (-1.45, .86), (-2.25, .80)]], -.86, .86)
B.box("dark", o(-1.0, -.70, .02), o(1.0, .70, .18)); B.box("rust", o(-1.05, -.70, 1.16), o(.45, .70, 1.24))
for x in (-1.45, 1.40):
    for j in sx: B.box("dark", o(x-.42, j*.80-.04, .14), o(x+.42, j*.80+.04, .50))   # empty wheel wells
for j in sx: B.box("dark", o(2.20, j*.50-.16, .54), o(2.29, j*.50+.16, .64))    # empty headlights
B.box("steel", o(2.20, -.86, .30), o(2.33, .86, .46)); B.box("steel", o(-2.33, -.86, .30), o(-2.20, .86, .46))   # bumpers
for j in sx:
    B.bar("rust", o(.95, j*.80, .84), o(.45, j*.66, 1.20), .1); B.bar("rust", o(-1.45, j*.80, .84), o(-1.05, j*.66, 1.20), .1)
B.box("cab", (9.4, -1.3, 12.4), (11.6, 1.3, 15.05)); B.box("steel", (9.25, -1.45, 14.9), (11.6, 1.45, 15.04))   # operator cab and its roof
L.box(None, (9.7, -1.33, 13.4), (11.3, -1.27, 14.6)); L.box(None, (9.7, 1.27, 13.4), (11.3, 1.33, 14.6)); L.box(None, (9.37, -1.0, 13.4), (9.43, 1.0, 14.6))   # lit windows
for y in (-.25, .25): B.bar("steel", (13.82, y, 0), (13.82, y, 15.5), .08)                     # ladder up the right end
for z in range(1, 15, 2): B.bar("steel", (13.82, -.25, z), (13.82, .25, z), .05)
for i in sx:
    for j in sx: L.box(None, (i*(14.2-.9*7/15.2)-.15, j*(7.9-6.5*7/15.2+.36)-.15, 7), (i*(14.2-.9*7/15.2)+.15, j*(7.9-6.5*7/15.2+.36)+.15, 7.3))   # lamps on the legs
    L.box(None, (i*7-.2, -1.4, 15.78), (i*7+.2, -.8, 15.92))                                   # lamps under the girders
    for j in sx: R.cyl(None, (i*13.6, j*2.35, 18.48), (i*13.6, j*2.35, 19.0), .12, 6)          # red lamps on the corner posts
t = sum(len(f)-2 for p in (B, L, R) for f in p.f); assert t <= 1500, t
finish(B, L, R, box=[((-9.5, -8.4, 0), (9.5, 8.4, 6.0))])

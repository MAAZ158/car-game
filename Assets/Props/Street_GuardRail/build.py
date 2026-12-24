import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from quick import *
colours(white=(226, 228, 228), post=(214, 216, 217))
B = Piece("Body")
for x in (-.96, .96): B.box("post", (x-.04, -.05, 0), (x+.04, .05, .8))         # posts: ends flat at x = +-1.0, railings join end to end
for z in (.2, .7): B.box("white", (-.94, -.022, z-.022), (.94, .022, z+.022))    # rails, into the posts
for k in range(1, 10):                                                           # 9 thin bars, 3-sided to fit the limit
    x = -.92+1.84*k/10; B.prism("white", [(x-.013, -.011), (x+.013, -.011), (x, .015)], .19, .71, axis="z")
finish(B)

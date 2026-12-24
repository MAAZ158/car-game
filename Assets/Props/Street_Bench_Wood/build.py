# Wooden bench on concrete blocks, after Maaz's sheet. Seat to -Y.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Street"))
from street import *
sheet(); B = Faces(); bench(B, (0, 0, 0)); weld("Body", B)

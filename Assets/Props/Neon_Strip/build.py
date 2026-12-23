# Neon_Strip: see _RgbLights/lights.py
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_RgbLights"))
from lights import *
strip(VARIANT)

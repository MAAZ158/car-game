# Dock_Warehouse_B: see _Docks/warehouse.py
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Docks"))
from warehouse import *
build(drive=False)

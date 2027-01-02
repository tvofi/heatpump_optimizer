import json,sys
sys.argv=["random_homes.py","0","0","/dev/null","real"]
import random_homes as rh
from real_house import RealHouse
plain=rh.draw_case
def dc(case):
    c=plain(case); c["seasons"][2]=("winter",150); return c
rh.draw_case=dc
r=rh.run(50023,RealHouse); print(r["err"],r["folds"],r["end"],r["path"])

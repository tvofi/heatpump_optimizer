import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h_S313 import go
for unit,mx,lo in (("flow",25,7),("return",20,7),("flow",26,7)):
    for how in (0,1):
        for kw in (1.0,2.0): print(unit,"entity max",mx,"boost",how,"plan kW",kw,go(mx,how,unit,kw,lo))

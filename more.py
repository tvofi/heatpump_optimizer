"""Two more plants: the hot-water program (linprog) raises; serving a solved plan (_served_space) raises in one call."""
import sys; sys.path.insert(0,__import__("os").path.dirname(__file__)); import plants as P
from unittest import mock
from heatpump_optimizer import dhw_planner as dp
P.PLANTS[:]=[("serving the plan","_served_space",None),("hot-water program","linprog",None)]
P.om.linprog=dp.linprog
dp.linprog=lambda *a,**k:P.om.linprog(*a,**k)
if __name__=="__main__":
    for j in [(k,a,f) for k in ("one zone, radiators","two zones, radiators, pump on or off only","one zone, tank 250 l, stops") for a,f in(("same",False),("much cooler",True))]:
        r=P.one(j); b=r[0]
        for x in r: print("WRONG" if x[5] and x[8] is not False else "     ",x[0][:30],x[1],x[3],"broke",x[5],x[6],"lost",x[7],"sure",x[8],"kWh %.1f/%.1f hw %.1f/%.1f score %.2f/%.2f"%(x[9],b[9],x[12],b[12],x[10],b[10]),flush=True)

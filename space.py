"""Houses without hot water whose cap repair searches again: the search of one call has no usable start."""
import sys,os; sys.path.insert(0,os.path.dirname(__file__)); import plants as P
P.PLANTS[:]=[("no usable start","ranked_starts",None)]
for k in ("one tank, one zone, 35 l","two tanks, one zone, 35 l","one tank, one zone, 100 l"):
    for a,f in (("same",False),("warmer",True)):
        r=P.one((k,a,f)); b=r[0]
        for x in r: print("WRONG" if x[5] and x[8] is not False else "     ",x[0],x[1],x[3],"broke",x[5],x[6],"lost",x[7],"sure",x[8],"kWh %.1f/%.1f score %.2f/%.2f"%(x[9],b[9],x[10],b[10]),flush=True)

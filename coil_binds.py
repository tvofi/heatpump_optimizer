"""coil_binds.py: how often the planner's coil relief is cut to what the wood tank holds, over the wood rows"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import bench5 as b, golden as G
from multiprocessing import get_context
def one(n):
    c=[0,0,0.0]; o=b.D.dhw_coil_debit
    def f(*a,**k):
        r=o(*a,**k); c[0]+=1; c[1]+=float(r[1])>1e-9; c[2]=max(c[2],float(r[1])); return r
    b.D.dhw_coil_debit=f
    try: G.capture(n,b.S[n])
    except SystemExit: pass
    return n,*c
if __name__=="__main__":
    with get_context("fork").Pool(4) as p:
        for r in p.imap(one,["wood_coil","wood_coil_cool","wood_coil_small",*b.WOOD]): print("%s: %d draws judged, %d cut, most %.2f kW"%r)

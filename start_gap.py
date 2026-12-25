"""start_gap.py: the published saving with and without the start-gap debit (M18), over rows with a warm, a cold and a plain start"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import bench5 as b, golden as G
from multiprocessing import get_context
H=b.O.HeatPumpOptimizer
def one(t):
    n,out=t; o=H._start_gap_cost; oo=H.optimize; k={}
    def cap(self,*a,**kw): k["r"]=oo(self,*a,**kw); return k["r"]
    H.optimize=cap; v=[]
    def f(self,*a,**kw): r=o(self,*a,**kw); v.append(r); return (type(r)(0.0) if isinstance(r,(int,float)) else r)
    H._start_gap_cost=f if out else o
    try: G.capture(n,b.S[n])
    except SystemExit: pass
    finally: H.optimize=oo; H._start_gap_cost=o
    r=k["r"]; return n,out,r.predicted_savings,r.savings_percentage,str(v)[:60]
if __name__=="__main__":
    R=["winter_single_dhw","start_above_band","start_below_band","valve_storage","valve_storage_low_target","winter_two_zone_dhw","dhw_cold_tank","flat_prices"]
    with get_context("fork").Pool(4) as p: D={x[:2]:x[2:] for x in p.imap(one,[(n,o) for n in R for o in (0,1)])}
    for n in R: print(n,"in %.2f SEK %s %%"%D[(n,0)][:2],"out %.2f SEK %s %%"%D[(n,1)][:2],"debit",D[(n,1)][2])

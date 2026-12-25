"""memo_count.py <row,..>: descents asked for, answered from the memo, and minimize time they would have taken again."""
import sys,time,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import bench5 as bench, golden as G
from multiprocessing import get_context
def one(n):
    O=bench.O; c=dict(ask=0,run=0,t=0.0); orig=O._run_once; seen={}
    def ro(m,b,fun,x0,**s):
        c["ask"]+=1
        def mm(*a,**k): c["run"]+=1; t=time.thread_time(); r=m(*a,**k); seen[x0.tobytes()]=time.thread_time()-t; c["t"]+=time.thread_time()-t; return r
        r0=c["run"]; r=orig(mm,b,fun,x0,**s)
        if c["run"]==r0: c["saved"]=c.get("saved",0)+seen.get(x0.tobytes(),0)
        return r
    O._run_once=ro; t=time.thread_time(); 
    try: G.capture(n,bench.S[n])
    except SystemExit: pass
    O._run_once=orig
    return n,c["ask"],c["ask"]-c["run"],round(c.get("saved",0),3),round(time.thread_time()-t,3)
if __name__=="__main__":
    rows=sys.argv[1].split(",") if len(sys.argv)>1 else [n for n in bench.S if "+" not in n]
    with get_context("fork").Pool(2) as p:
        tot=[0,0,0.,0.]
        for r in p.imap_unordered(one,rows):
            print(*r,flush=True); tot=[a+b for a,b in zip(tot,r[1:])]
    print("TOTAL asked %d reused %d saved_s %.2f solve_s %.2f"%tuple(tot))

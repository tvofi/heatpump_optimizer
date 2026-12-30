"""CPU of light_new/winter's solve over the reference solve, per tree, five repeats. usage: time_light.py (cwd = tree)"""
import sys,os,time,statistics as st
sys.path[:0]=["tests","tests/hastub","custom_components"]
import stress as s
r=[]
for i in range(5):
    ref=s.reference_solve()[1]; t=time.process_time(); c=s.build_case(season="winter",building="light_new"); r.append(1000*(time.process_time()-t)/ref)
print(os.path.basename(os.getcwd()),"ratios",[round(x,1) for x in r],"median",round(st.median(r),1),"objective",c["result"].objective_value,"evals",getattr(c["result"],"work_spent",None))

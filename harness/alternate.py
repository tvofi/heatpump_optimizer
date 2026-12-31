"""Two workers on one core, a short cell each in turn; ratio of CPU seconds per pair. argv: seconds"""
import subprocess,sys,os,time,statistics as S
W='''
import sys,os,time,random;R=sys.argv[1];os.chdir(R);sys.path[:0]=[R+"/tests/hastub",R+"/custom_components",R+"/tests"]
import importlib.util,io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    s=importlib.util.spec_from_file_location("fr",R+"/dev/audit/rounds/round4/D7/sysid_estimator_frontier.py");m=importlib.util.module_from_spec(s);sys.modules["fr"]=m;s.loader.exec_module(m)
m.NDRAW=1
print("up",flush=True)
for l in sys.stdin:
    a,b,seed=l.split();m.SEED0=int(seed);t=time.process_time();m._cell(a,float(b));print(time.process_time()-t,flush=True)
'''
H=os.environ["HOME"];ps={t:subprocess.Popen([sys.executable,"-c",W,f"{H}/wt/{t}"],stdin=-1,stdout=-1,text=True) for t in("base","head")}
for p in ps.values(): p.stdout.readline()
def run(t,l): p=ps[t];p.stdin.write(l+"\n");p.stdin.flush();return float(p.stdout.readline())
cells=[(a,b) for a in("typical_slab","heavy_old") for b in(.01,.02,.05)];end=time.time()+float(sys.argv[1]);r=[];tot={"base":0,"head":0};i=0
while time.time()<end or i%12:
    a,b=cells[i%6];l=f"{a} {b} {20260913+i//6}";o=("base","head") if (i+i//6)%2 else ("head","base");d={t:run(t,l) for t in o}
    r.append(d["head"]/d["base"]);[tot.__setitem__(t,tot[t]+d[t]) for t in d];i+=1
q=S.quantiles(r,n=4);print("pairs",len(r),"median head/base",round(S.median(r),4),"IQR",[round(x,3) for x in q],"of totals",round(tot["head"]/tot["base"],4))

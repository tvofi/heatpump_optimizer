"""pair.py <tree,tree,...> [--rows4]: time per gradient batch of each kind of house, the trees turn about in processes that wait for each other; median of 5 turns, in units of this box's reference solve times 115 (ms on a Pi 4)."""
import os,subprocess,sys,json,statistics as st
H=os.path.expanduser("~"); trees=sys.argv[1].split(","); pick=sys.argv[2] if len(sys.argv)>2 else ""
W=r'''
import sys,os,json,time
tree,pick=sys.argv[1:3]
src=open(os.path.expanduser("~/h/kinds.py")).read()
sys.argv=["kinds.py",tree,"/dev/null",pick]
src=src.replace("        R=go(True)","        READY[name]=(m,s,w,Ps); continue\n        R=go(True)").replace("res={}","res={}; READY={}")
src=src.split("pickle.dump(res")[0]
exec(compile(src,"kinds","exec"))
with contextlib.redirect_stdout(io.StringIO()):
    from stress import reference_solve
print(json.dumps(list(READY)),flush=True)
for line in sys.stdin:
    name=json.loads(line); m,s,w,Ps=READY[name]; ref=reference_solve()[1]; out=[]
    four=np.concatenate([P*(1-1e-3*k) for k in range(4) for P in Ps[:1]])
    for job in (Ps,[four]):
        t=time.process_time(); [m.simulate_trajectory_batch(s,P,w,full_tracks=False) for P in job]; out.append((time.process_time()-t)*1e3/len(job))
    ref=min(ref,reference_solve()[1]); print(json.dumps([x/ref*115 for x in out]),flush=True)
'''
ps=[subprocess.Popen([sys.executable,"-c",W,H+"/w/"+t,pick],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) for t in trees]
names=[json.loads(p.stdout.readline()) for p in ps][0]
for n in names:
    got=[[] for _ in trees]
    for _ in range(5):
        for g,p in zip(got,ps): p.stdin.write(json.dumps(n)+"\n"); p.stdin.flush(); g.append(json.loads(p.stdout.readline()))
    one=[st.median(x[0] for x in g) for g in got]; four=[st.median(x[1] for x in g) for g in got]
    print(f"{n:36s} one start "+" ".join(f"{x:6.0f}" for x in one)+f"  x{one[0]/one[-1]:.2f} | four "+" ".join(f"{x:6.0f}" for x in four)+f"  x{four[0]/four[-1]:.2f}",flush=True)

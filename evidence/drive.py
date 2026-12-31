"""drive.py <tree> <out.jsonl> <workers> [job-id-prefix-or-id ...]: every setup_outcomes job through _run_job_worker, one forked process each.
Records what the worker hides: logged errors and tracebacks, numeric warnings, hangs."""
import json, os, sys, time, traceback, faulthandler, warnings, logging, collections
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[k]="1"
tree, outp, workers, want = os.path.abspath(sys.argv[1]), sys.argv[2], int(sys.argv[3]), sys.argv[4:]
os.chdir(tree); sys.path[:0]=[tree+"/tests/hastub", tree+"/tests", tree]
import setup_outcomes as S
M=S.M
HANG=int(os.environ.get("HANG_S","900"))
curated=S.load_curated_fixtures(S.ROOT); rows=M.houses()["houses"]; axes,_x,spec=M.load_population(); cov=M.generate_covering_array(axes)
pop=(axes,_x,spec)
jobs=[]
for e in curated["houses"]: jobs.append((f"cur:{e['id']}", lambda e=e: S._run_job_worker(({"kind":"curated","id":e["id"],"entry":e},spec))))
for f in curated["refused"]: jobs.append((f"ref:{f.get('id')}", lambda f=f: (lambda r:{"out":r,"errs":[] if r["ok"] else ["fixture"]})(S.run_refused_fixture(f))))
for i,r in enumerate(rows): jobs.append((f"house:{i:03d}", lambda i=i,r=r: S._run_job_worker(({"kind":"breadth","id":i,"i":i,"row":r},spec))))
def c24(k):
    M.load_population=lambda:pop; M.generate_covering_array=lambda a:[cov[k]]
    r=S.check_combi_24h_lane(); return {"out":r,"errs":[] if r["ok"] else ["combi24"]}
for k in range(len(cov)): jobs.append((f"combi24:{k:02d}", lambda k=k: c24(k)))
def wrap(fn,n):
    r=fn(); return {"out":r,"errs":[] if r["ok"] else [n]}
jobs.append(("combi4942", lambda: wrap(S.check_combi_cap_4942,"combi4942")))
jobs.append(("combi4939", lambda: wrap(S.check_combi_step_size_4939_4941,"combi4939")))
jobs.append(("cooling", lambda: wrap(S.check_cooling_all,"cooling")))
if want: jobs=[j for w in want for j in jobs if j[0]==w or (w.endswith(":") and j[0].startswith(w))]
done=set()
if os.path.exists(outp): done={json.loads(l)["job"] for l in open(outp)}
jobs=[j for j in jobs if j[0] not in done]
def child(name,fn):
    logs=[]; warns=collections.Counter()
    class H(logging.Handler):
        def emit(self,rec):
            t="".join(traceback.format_exception(*rec.exc_info))[-3500:] if rec.exc_info and rec.exc_info[0] else None
            try: m=rec.getMessage()[:400]
            except Exception as x: m=f"BADLOG {rec.msg} {x!r}"
            logs.append({"lv":rec.levelname,"at":f"{os.path.basename(rec.pathname)}:{rec.lineno}","m":m,"tb":t})
    h=H(level=logging.WARNING); root=logging.getLogger(); root.addHandler(h); logging.disable(0); logging.disable=lambda *a,**k:None
    warnings.resetwarnings(); real=warnings.simplefilter; real("always"); warnings.simplefilter=lambda *a,**k:None
    def show(msg,cat,fn_,ln,*a,**k): warns[f"{cat.__name__}: {str(msg)[:120]} @ {os.path.relpath(fn_,tree) if fn_.startswith(tree) else os.path.basename(fn_)}:{ln}"]+=1
    warnings.showwarning=show
    trf=open(f"{outp}.{name.replace(':','_')}.hang","w"); faulthandler.dump_traceback_later(HANG,exit=True,file=trf)
    t,c=time.time(),time.process_time(); rec={"job":name}
    try: rec.update(fn())
    except BaseException: rec["exc"]=traceback.format_exc()[-4000:]
    rec.update(wall=round(time.time()-t,1),cpu=round(time.process_time()-c,1),logs=logs[:60],nlogs=len(logs),warns=dict(warns))
    faulthandler.cancel_dump_traceback_later(); os.unlink(trf.name)
    s=(json.dumps(rec,default=str).replace(tree+"/","")+"\n").encode()
    fd=os.open(outp,os.O_WRONLY|os.O_APPEND|os.O_CREAT); os.write(fd,s); os.close(fd)
run={}; n=len(jobs); k=0; T=time.time()
while jobs or run:
    while jobs and len(run)<workers:
        nm,fn=jobs.pop(0); sys.stdout.flush(); p=os.fork()
        if p==0:
            try: child(nm,fn)
            finally: os._exit(0)
        run[p]=nm
    p,st=os.wait(); nm=run.pop(p); k+=1
    last={json.loads(l)["job"]:json.loads(l) for l in open(outp)}.get(nm) if os.path.exists(outp) else None
    if last is None:
        with open(outp,"a") as f: f.write(json.dumps({"job":nm,"exc":f"NO RECORD (hang over {HANG}s or killed) status={st}","wall":HANG})+"\n")
        print(f"{k}/{n} {nm} LOST {st}",flush=True)
    else: print(f"{k}/{n} {nm} wall={last['wall']} errs={str(last.get('errs'))[:150]} exc={'exc' in last} logs={last['nlogs']} warns={len(last['warns'])} t={time.time()-T:.0f}",flush=True)

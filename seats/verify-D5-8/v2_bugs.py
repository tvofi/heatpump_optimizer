"""V2 for D5-s8-01, -02, -03: each instrument driven whole, not through the finder's patches. Run from the baseline tree root:
  PYTHONPATH=tests/hastub python3 v2_bugs.py 01|02|03 [covdir]
01: the real CLI, in a throwaway repository holding copies of the script, as tools/release/stamp.py calls it (--require-rows, no --check).
    Metric: of four windows git log cannot read, how many exit 0. Null: a readable window with one unrowed merge.
02: every _lbfgsb_run call of the lane's labels, tallied by its real caller; and the solver pauses by call site, so the slack the
    lane leaves is a named production line. Metric: starts by caller name `_multi_start_minimize`; pauses deletable with the lane green.
03: real coverage==7.18.0 run on a module with one never-executed statement per spelling. Metric: statements it excludes that the ratchet's
    count_pragmas() leaves uncounted. Null: a plain comment."""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(v,"1")
import sys,subprocess,tempfile,shutil,collections,re,time
from pathlib import Path
R=Path.cwd(); sys.path.insert(0,"tests")
def o1():
    with tempfile.TemporaryDirectory() as t:
        t=Path(t)
        for n in ("repo","bare"):
            (t/n).mkdir(); ig=shutil.ignore_patterns("__pycache__","._*","golden","replay","mutation_ledger")
            shutil.copytree("tests",t/n/"tests",ignore=ig); shutil.copytree("tools",t/n/"tools",ignore=ig)
        env=dict(os.environ,GIT_AUTHOR_NAME="x",GIT_AUTHOR_EMAIL="x@x",GIT_COMMITTER_NAME="x",GIT_COMMITTER_EMAIL="x@x",GIT_CEILING_DIRECTORIES=str(t))
        g=lambda *a:subprocess.run(["git","-c","commit.gpgsign=false",*a],cwd=t/"repo",env=env,check=True,capture_output=True)
        g("init","-q","-b","main"); g("add","."); g("commit","-qm","base"); g("tag","v1"); g("checkout","-qb","b"); (t/"repo/f.py").write_text("x=1\n"); g("add","."); g("commit","-qm","w"); g("checkout","-q","main"); g("merge","-q","--no-ff","b","-m","Merge pull request #7 from x/b")
        def run(d,*a,**e):
            p=subprocess.run([sys.executable,"tests/delivery_status.py","--require-rows",*a],cwd=t/d,env={**env,**e},capture_output=True,text=True); return p.returncode,((p.stdout or p.stderr).strip().splitlines() or [""])[0][:110]
        n=0
        for name,c in {"bad head":("repo","--since","v1","--head","nope"),"bad since":("repo","--since","v9","--head","main"),"no repository":("bare","--since","v1","--head","main")}.items():
            rc,l=run(*c); n+=rc==0; print("CELL",name,rc,l)
        rc,l=run("repo","--since","v1","--head","main",GIT_DIR=str(t/"gone")); n+=rc==0; print("CELL GIT_DIR gone",rc,l)
        print(f"RESULT v2_fail_open={n} of 4"); rc,l=run("repo","--since","v1","--head","main"); print("RESULT null_exit=%d %s"%(rc,l))
def o2():
    import cycle_lane as cl; opt=cl.opt
    who=collections.Counter(); site=collections.Counter(); msm=[0]; o=opt._lbfgsb_run; s=opt._time_mod.sleep
    def run(*a,**k): who[sys._getframe(1).f_code.co_name]+=1; return o(*a,**k)
    opt._lbfgsb_run=run
    for label in cl.LABELS:
        with cl.instrument("clean"):
            inner=opt._time_mod.sleep; b=sum(site.values())
            def sl(x):   # the site, then the lane's own counter under its own frame rule
                f=sys._getframe(1)
                if x>0 and f.f_code.co_filename.endswith("optimizer.py"): site[f.f_code.co_name]+=1
                return s(0)
            # pauses by site are read on a second pass, so the lane's own count is untouched on the first
            got=cl.measure(label,False)["real_yields"]
        print("CELL",label,"got,floor",got,"slack",got[0]-got[1])
    print("RESULT run_callers",dict(who)); print("RESULT v2_starts_by_counted_name=%d"%who["_multi_start_minimize"])
    with cl.instrument("clean"):
        prev=opt._time_mod.sleep; opt._time_mod.sleep=sl
        try: cl.measure(cl.LABELS[0],False)
        finally: opt._time_mod.sleep=prev
    print("RESULT real_pauses_by_site",dict(site))
    # the production mutation the lane misses: the GIL pause at the DHW seam (optimizer.py, _solve_with_dhw's `_time_mod.sleep(0.002)`) deleted
    for label in cl.LABELS:
        with cl.instrument("clean"):
            prev=opt._time_mod.sleep
            def cut(x):
                n=sys._getframe(1).f_code.co_name
                if n=="_solve_with_dhw": return
                cl._C["real"]+=x>0; return None
            opt._time_mod.sleep=cut
            try: got,fl=cl.measure(label,False)["real_yields"]
            finally: opt._time_mod.sleep=prev
        print("CELL DHW-seam pause deleted",label,"got",got,"floor",fl,"lane green",got>=fl>0)
def o3():
    sys.path.insert(0,sys.argv[2]); import coverage, coverage_ratchet as cr
    sp=["# pragma: no cover","#pragma:no cover","# pragma no cover","# pragma: no  cover","# pragma  no cover","# PRAGMA NO COVER","# a plain comment"]
    with tempfile.TemporaryDirectory() as t:
        t=Path(t); (t/"m.py").write_text("x = 0\n"+"".join(f"if x:  {c}\n    y{i} = 1\n" for i,c in enumerate(sp)))
        c=coverage.Coverage(data_file=None,config_file=False); c.start(); exec(compile((t/"m.py").read_text(),str(t/"m.py"),"exec"),{}); c.stop()
        _,st,ex,miss,_=c.analysis2(str(t/"m.py")); old=cr.PRODUCTION; cr.PRODUCTION=t; 
        root=getattr(cr,"ROOT",None); cr.ROOT=t
        n,_p=cr.count_pragmas(); cr.PRODUCTION=old; cr.ROOT=root
    exc=[c for i,c in enumerate(sp) if 2*i+2 in ex]; print("coverage",coverage.__version__,"excludes",exc); print(f"RESULT excluded={len(exc)} counted={n} v2_uncounted={len(exc)-n}")
    pat=re.compile(r"#\s*(?:pragma|PRAGMA)\b.*"); print("RESULT production_pragmas_uncounted_today=%d"%sum(bool(re.search(r"#\s*(pragma|PRAGMA)[:\s]?\s*(no|NO)\s*(cover|COVER)",l)) and not cr.PRAGMA.search(l) for p in old.rglob("*.py") if not p.name.startswith("._") for l in p.read_text().splitlines()))
{"01":o1,"02":o2,"03":o3}[sys.argv[1]]()
print(f"RESULT load1={os.getloadavg()[0]:.2f} thread_factor={time.process_time()/max(time.thread_time(),1e-9):.3f}")

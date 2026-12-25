"""mutd2.py [NAME...]: break one rule of D2 at a time in a copy, run the two check blocks, print what goes red."""
import concurrent.futures,os,re,shutil,subprocess,sys,tempfile
S=os.path.dirname(os.path.abspath(__file__))+"/"; T=subprocess.run(["git","-C",S,"rev-parse","--show-toplevel"],capture_output=True,text=True).stdout.strip()+"/"
if "TREE" in os.environ: T=os.environ["TREE"]+"/"
W=tempfile.mkdtemp()+"/m/"
F="custom_components/heatpump_optimizer/"
M={
"hold not owed":(F+"dhw_planner.py","        owed[legionella_step:] = requirement[legionella_step:]","        pass"),
"run-up paid again":(F+"dhw_planner.py","        requirement.owed = owed\n","        requirement.owed = np.asarray(requirement)\n"),
"exact repeat solved again":(F+"optimizer.py","again.first[0] is serve","again.first[0] is None"),
"no second served arm":(F+"optimizer.py","    for _ in range(2) if p.dhw_store.limited","    for _ in range(1) if p.dhw_store.limited"),
"served arm around the valve":(F+"optimizer.py","    for _ in range(2) if p.dhw_store.limited","    for _ in range(2) if p.dhw_store.combi"),
"latest plan never offered":(F+"optimizer.py","    if late is not None and not","    if False and not"),
"latest plan ships unranked":(F+"optimizer.py","shipped = _better_objective(shipped, through(_BOTH, given=charges))","shipped = through(_BOTH, given=charges)"),
"store charged past the limit":(F+"optimizer.py","(high > 0.02) & (dhw > 1e-6) & after","(high > 99.0) & (dhw > 1e-6) & after"),
"refused heat bought":(F+"optimizer.py","np.flatnonzero(refused > 1e-6)","np.flatnonzero(refused > 1e6)"),
"cycle flux dropped":(F+"optimizer.py","h = replace(h, cycle_exo_kw=_cycle_flux(opt, h, space_power, draw_rates, p_max))","pass"),
"cycle charge not refused":(F+"thermal_model.py","    if not (dhw_kw > 0.0 and store.limited and","    if not (False and store.limited and"),
"readiness past a full store":(F+"dhw_planner.py","        if not store.limited:\n            return ready\n","        if True:\n            return ready\n"),
"cycle into an Off step":(F+"dhw_planner.py","    if off is None or not hold:\n        return off\n","    if True:\n        return off\n"),
"end state is the start":(F+"optimizer.py","end=trail.states[-1]","end=trail.states[0]"),
}
P=sys.executable; env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1",OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")
BLOCKS=os.environ.get("BLOCKS","plan dhw").split()
def one(name):
    w=W+re.sub(r"\W","-",name)+"/"; os.makedirs(w)
    shutil.copytree(T+"custom_components",w+"custom_components"); shutil.copytree(T+"tests",w+"tests",ignore=shutil.ignore_patterns("golden","mutation_ledger","__pycache__"))
    if name!="null":
        f,a,b=M[name]; t=open(w+f).read(); assert t.count(a)==1,(name,t.count(a)); open(w+f,"w").write(t.replace(a,b))
    out=[f"## {name}"]
    e=dict(env,PYTHONPATH=os.pathsep.join(w+p for p in ("tests/hastub","tests","custom_components")))
    for b in BLOCKS:
        cmd=[P,"-W","ignore",S+"planblock.py",w[:-1]] if b=="plan" else [P,"-W","ignore",w+"tests/features_dhw.py"]
        r=subprocess.run(cmd,capture_output=True,text=True,env=e,cwd=w)
        t=(r.stdout+"\n"+r.stderr).splitlines(); red=[l.strip()[:230] for l in t if l.strip().startswith("FAIL")]
        out+=[f"   {b}: {sum(l.startswith('  ok') for l in t)} ok, {len(red)} red, exit {r.returncode}"]+["      "+l for l in red]
        if r.returncode and not red: out.append("      stops: "+[l for l in t if l.strip()][-1][:200])
    return "\n".join(out)
names=sys.argv[1:] or ["null",*M]
with concurrent.futures.ThreadPoolExecutor(int(os.environ.get("LANES","3"))) as pool:
    for r in pool.map(one,names): print(r,flush=True)

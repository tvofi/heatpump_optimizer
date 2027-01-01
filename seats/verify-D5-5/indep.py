"""V2 harness of unit verify-D5-5: an independent executed check per disputed comment unit.
Metric: units whose WHOLE sentence, read with its own block, is contradicted by running the code it
describes, or by the syntax tree / parsed file where running needs GitHub.
Run from the tree's root:  PYTHONPATH=tests/hastub <venv>/bin/python3 $HOME/verify-D5-5/indep.py
C(file,id) -> (contradicted?, observation). Differs from claims.py: no quote-presence test, full sentence read."""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(v,"1")
import ast,sys,re,json,inspect,importlib,tempfile,textwrap,types,contextlib,io,datetime,itertools,time
from pathlib import Path
from types import SimpleNamespace as NS
R=Path.cwd(); S=R/"tools/audit/seat"; H=R/"dev/audit/harnesses"
sys.path[:0]=[str(S),str(R/"tools/policy"),str(R/"tools/pr"),str(R/"tests"),str(R/"tests/hastub"),str(R/"custom_components")]
T={}
def C(f,i):
    def d(fn): T[(f,i)]=fn; return fn
    return d
def src(p): return (R/p).read_text()
def tree(p): return ast.parse(src(p))
def func(p,n):
    return next(x for x in ast.walk(tree(p)) if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef)) and x.name==n)
def body(p,n):
    f=func(p,n); b=f.body[1:] if ast.get_docstring(f) else f.body
    return "\n".join(ast.unparse(x) for x in b)
M=importlib.import_module
st="tools/audit/seat/"; mt=st+"merge_train.py"; ot=st+"orchestrator_tick.py"; dh="dev/audit/harnesses/"
def sh(p): return "\n".join(l for l in src(p).split("\n") if not l.lstrip().startswith("#"))
# --- runs.py
@C("custom_components/heatpump_optimizer/runs.py","b04afbe40d")
def _():
    import numpy as np
    b=body("custom_components/heatpump_optimizer/runs.py","commit"); line=next(l for l in b.split("\n") if l.strip().startswith("fine ="))
    ns={"np":np,"OUT_OF_BAND":M("heatpump_optimizer.runs").OUT_OF_BAND,"price":np.array([0.1,-0.5])}; exec(line.strip(),ns)
    return abs(ns["fine"]-10*0.5)<1e-9 and abs(ns["fine"]-10*0.1)>1e-9, f"fine={ns['fine']} at prices 0.1,-0.5; dearest would give 1.0; equal when no price is negative"
@C("custom_components/heatpump_optimizer/runs.py","37ecbd9289")
def _():
    import numpy as np
    f=func("custom_components/heatpump_optimizer/runs.py","cells"); ns={"np":np,"half":3,"quantum":1.0,"fine":5.0}; exec(ast.unparse(f),ns)
    _,c=ns["cells"](np.array([0.,99.]),False); return bool(np.isfinite(c).all()), f"cost beside an out-of-bounds cell={c.tolist()}"
# --- harnesses
@C(dh+"ancestry_tip_runs.py","786f91d355")
def _():
    s=src(dh+"ancestry_tip_runs.py"); a=re.search(r'--merges".*',s).group(0)
    b=ast.unparse(tree(dh+"ancestry_tip_runs.py")); return "list(a.shas)" in b and "if a.shas" not in b and "25" in a, "branch walk does not depend on SHAs given: "+a[:70]
@C(dh+"archscore_layering_seam_census.py","9fd7cfc015")
def _():
    m=M_path(dh+"archscore_layering_seam_census.py"); k=list(m.keys()); r=[x for x in k if str(x).startswith("read_")]
    return len(r)>0, f"{len(r)} of {len(k)} keys are read_*"
@C(dh+"archscore_layering_seam_census.py","bf0aeda515")
def _():
    t=func(dh+"archscore_layering_seam_census.py","plant"); sn=next(x for x in ast.walk(t) if isinstance(x,ast.FunctionDef) and x.name=="snippet")
    last=sn.body[-1]; return isinstance(last,ast.Return) and "TYPE_CHECKING" in ast.unparse(last), "snippet's unconditional last return is the guard spelling, so a new slot is planted as a guard"
@C(dh+"boost_freeze_fold_walk.py","0471d8242c")
def _():
    import heatpump_optimizer.coordinator as c; import heatpump_optimizer.fabric_learning as f
    return not hasattr(c,"fold_house_heat_loss") and hasattr(f,"fold_house_heat_loss"), "coordinator lacks the symbol; run rc in v1_hi.log"
@C(dh+"ceiling_probe.py","ccc0c41d23")
def _():
    t=tree(dh+"ceiling_probe.py"); a=[x for x in t.body if isinstance(x,ast.FunctionDef) and x.name.endswith("_arm")]; n=sum("absent" in ast.unparse(x) for x in a)
    return n<len(a), f"{n} of {len(a)} arms can print absent"
@C(dh+"ci-version-edit/pr_contract_shapes.py","9bf6da3c7a")
def _():
    import yaml; j=yaml.safe_load(src(".github/workflows/governance.yml"))["jobs"]; return "pr-contract" not in j, f"governance.yml jobs={list(j)}"
@C(dh+"ci3885_light.py","bb51224e64")
def _():
    lits=[n.value for n in ast.walk(tree(dh+"ci3885_light.py")) if isinstance(n,ast.Constant) and isinstance(n.value,str) and "unread" in n.value and "its line says" not in n.value]
    return not any("jobs_unread" in x for x in lits), f"printed literals: {lits}"
@C(dh+"ci3885_queue.py","d924196e5f")
def _():
    s=src(dh+"ci3885_queue.py"); t=tree(dh+"ci3885_queue.py"); sup=next(x for x in ast.walk(t) if isinstance(x,ast.FunctionDef) and x.name=="supersede"); ns={"datetime":datetime.datetime,"dt":datetime}
    for x in t.body:
        if isinstance(x,(ast.Import,ast.ImportFrom)): exec(ast.unparse(x),ns)
    for n in ("ts","ran"): exec(ast.unparse(next(x for x in t.body if isinstance(x,ast.FunctionDef) and x.name==n)),ns)
    ns["kind"]=lambda r:"code"
    D="2026-01-01T"
    ns["ci_runs"]=[dict(id=1,event="pull_request",head_branch="b",head_sha="a",created_at=D+"10:00:00Z"),dict(id=2,event="pull_request",head_branch="b",head_sha="c",created_at=D+"10:30:00Z")]
    ns["jobs"]={1:[dict(conclusion="success",started_at=D+"10:40:00Z",completed_at=D+"10:55:00Z")],2:[]}
    exec(ast.unparse(sup),ns); r=ns["supersede"](False)
    return r["runner_min_after_newer_head"]!=15, f"one job first started 10 min AFTER the newer head, 15 min long -> {r}: its minutes ARE counted, as the whole sentence ('never started before that moment') says"
@C(dh+"closing_keyword_ownership.py","5281f0202c")
def _():
    n=next(len(x.value.elts) for x in tree(dh+"closing_keyword_ownership.py").body if isinstance(x,ast.Assign) and getattr(x.targets[0],"id","")=="REVIEWER"); return n!=12, f"REVIEWER has {n}; the comment's own split is 11+2=13"
@C(dh+"codescan_1217_regex.py","d9719386e1")
def _():
    L=[len(list(eval(ast.unparse(g.iter)))) for x in ast.walk(tree(dh+"codescan_1217_regex.py")) if isinstance(x,(ast.ListComp,ast.GeneratorExp)) for g in x.generators if getattr(g.target,"id","")=="L" and "range" in ast.unparse(g.iter)]
    s=src(dh+"codescan_1217_regex.py").split("\n"); seg="\n".join(s[217:222]); m=re.search(r"L in range\((\d+), (\d+)\)",seg); return int(m[2])-1!=3, f"longest tail at the #78 corpus={int(m[2])-1} tokens"
@C(dh+"cop_dither_fabric.py","c544fd54e5")
def _():
    f=func("custom_components/heatpump_optimizer/coordinator.py","_interval_space_power"); strs=[ast.unparse(x.value) for x in ast.walk(f) if isinstance(x,ast.Return) and x.value and isinstance(x.value,(ast.Constant,ast.JoinedStr)) and not (isinstance(x.value,ast.Constant) and x.value.value is None)]
    return not strs and ast.unparse(f.returns)=="float | None", f"annotated {ast.unparse(f.returns)}, string returns={strs}"
# --- seat tools
def argstr(p): return body(p,"main")
@C(st+"agy_cloud_admin_merge.py","481d50d927")
def _():
    t=tree(st+"agy_cloud_admin_merge.py"); fin=[ast.unparse(x) for y in ast.walk(t) if isinstance(y,ast.Try) for x in y.finalbody]; j="\n".join(fin)
    return "if orig_enforcement != 'disabled'" in j and "restore_payload" in j, "the finally is conditional and writes the value read before; it is 'active' whenever the rule was active"
@C(st+"agy_cloud_dispatch.py","02a14b525b")
def _():
    m=M("agy_cloud_dispatch"); d=m.__doc__; f=d[d.index(" fire"):]; f=f[:f.index("--topic")]
    return "ci-runner" in m.ROLES and "ci-runner" not in f, f"ROLES={m.ROLES}; fire synopsis: {' '.join(f.split())}"
@C(st+"agy_sync_from_claude.py","c9cccc5f49")
def _():
    b=body(st+"agy_sync_from_claude.py","sync"); cmp_=[ast.unparse(x) for x in ast.walk(func(st+"agy_sync_from_claude.py","sync")) if isinstance(x,ast.Compare) and "prev" in ast.unparse(x)]
    return bool(cmp_) and not any("'sha'" in c for c in cmp_), f"compares on the stored record: {cmp_}"
@C(st+"beat_jobs.py","e22227c2cb")
def _():
    w=sorted({a for a in re.findall(r"ctx\.state / ['\"]beatd['\"] / ['\"]([\w.]+)['\"]",ast.unparse(tree(st+"beat_jobs.py")))}); return len([x for x in w if x!="pulse.txt"])>0, f"written under S/beatd: {w}"
@C(st+"beat_jobs_selftest.py","c0ba364f9a")
def _():
    c=[x.lineno for x in ast.walk(tree(st+"beat_jobs_selftest.py")) if isinstance(x,ast.Call) and ast.unparse(x.func) in("subprocess.Popen","subprocess.run")]; return len(c)>0, f"real subprocess calls at {c}"
@C(st+"beat_jobs_selftest.py","408eccde1e")
def _():
    b=body(st+"beat_jobs.py","gantt"); n=len(re.findall(r"ctx\.run\(\[\*git",b)); return n>0, f"gantt runs git {n} times"
@C(st+"beatd.py","1ef1aa0788")
def _():
    e=M("beatd")._shim_env(Path("/tmp")); return "PATH" in e, "the returned env carries PATH, which a caller then reads back (beatd.py:1123)"
@C(st+"beatd.py","e9438e44df")
def _():
    t=tree(st+"beatd.py"); cs=next(x.value for x in t.body if isinstance(x,ast.Assign) and getattr(x.targets[0],"id","")=="CASES"); names=[v.id for v in cs.values]
    miss=[n for n in names if "null" not in body(st+"beatd.py",n)]; return bool(miss), f"{len(miss)} of {len(names)} CASES without a null key: {miss}"
def shpush(): return sh(st+"body_push.sh")
@C(st+"body_push.sh","1f89f53c5b")
def _():
    L=[l for l in shpush().split("\n") if "git fetch" in l and "$REF" in l]; return bool(L) and all("exit 1" in l for l in L), str(L)[:200]
@C(st+"body_push.sh","c5f6ee8df5")
def _():
    r=sorted(set(re.findall(r"\brefuse (\d+)",shpush()))); return any(x!="1" for x in r), f"refuse exit codes={r}"
@C(st+"bottleneck_check.py","e730069647")
def _():
    s=sorted(set(re.findall(r"\('(\w+)', \*m\)",body(st+"bottleneck_check.py","run_mutants")))); return set(s)!={"judge","state_of"}, f"functions planted: {s}"
@C(st+"churn_guard.py","13ad757512")
def _():
    c=[x for x in ast.walk(tree(st+"churn_guard.py")) if isinstance(x,ast.Call) and getattr(x.func,"id","")=="act"]; n={len(x.args) for x in c}; return n!={2}, f"act called with {n} arguments"
@C(st+"ci_pause.py","6e695a93d4")
def _():
    b=body(st+"ci_pause.py","_roster"); rl=inspect.getsource(M("roster_lib").git_in); return "train.run" not in b and "self.train" not in b.replace("self.train.repo","") and "subprocess" in inspect.getsource(M("roster_lib")), "roster_lib runs its own git: "+" ".join(rl.split())[:140]
@C(st+"ci_predict_replay.sh","d14ad1e379")
def _():
    l=next(l for l in sh(st+"ci_predict_replay.sh").split("\n") if "printf" in l and "closures:" in l); n=l.count("\\t")+1; return n!=4, f"{n} columns printed, 4 documented"
@C(st+"ci_probe.py","2be206fcc5")
def _():
    lits=[x.value for x in ast.walk(tree(st+"ci_probe.py")) if isinstance(x,ast.Constant) and x.value=="-F"]; return not lits, f"'-F' argv literals={len(lits)}"
@C(st+"closeout.py","1ebab90c7d")
def _():
    p=[x.args[0].value for x in ast.walk(func(st+"closeout.py","main")) if isinstance(x,ast.Call) and getattr(x.func,"attr","")=="add_argument"]; return "--json" not in p, f"flags={p}"
@C(st+"closeout.py","b5d662fcff")
def _():
    m=M("closeout")
    class G:
        remote="origin"
        heads=lambda s:[]; open_issues=lambda s:None; open_prs=lambda s:None
        git=lambda s,*a,**k:NS(stdout="",returncode=128,stderr="fatal")
        __getattr__=lambda s,n:None
    g=m.snapshot(G()); return g.get("archive_tags")==0 and g.get("worktrees")==0, f"every git read failed rc 128 -> {g}"
@C(st+"closeout.py","d15fad48f7")
def _():
    k=[[a.value for a in r.value.keys] for r in ast.walk(func(st+"closeout.py","step_local")) if isinstance(r,ast.Return) and isinstance(r.value,ast.Dict)]; return any(len(x)!=3 for x in k), f"keys={k}"
@C(st+"cloud_dispatch.py","7bfe6e790a")
def _():
    b=ast.unparse(tree(st+"cloud_dispatch.py")); return "if not pr and topic.strip() and topic_grammar.TOPIC.fullmatch(topic):\n" in b.replace("  ",""), "render's reviewer arm passes a well-formed topic with no pr"
@C(st+"cloud_dispatch.py","ca35740f96")
def _():
    m=M("cloud_dispatch"); a,b=m._git,m.verdict_first
    m._git=lambda *x:"1 2 3 4"; m.verdict_first=lambda d,c:"v"+(m.SEAT_REFUSED if c in "23" else "")
    try: n=m.design_rounds(".","t")
    finally: m._git,m.verdict_first=a,b
    return n!=4, f"4 commits, 2 seat-refused -> count {n}"
def rel(): return sh(st+"cloud_relay.sh")
def shf(n):
    s=rel(); i=s.index(n+"() {"); return s[i:s.index("\n}",i)]
@C(st+"cloud_relay.sh","5760c14897")
def _(): l=[x for x in rel().split("\n") if "no Code: trailer" in x]; return any("body_only_owed" in x and "||" in x for x in l), "recorded only when body_only_owed is false; the comment 2 lines below states the exception"
@C(st+"cloud_relay.sh","6ac97ca85b")
def _(): f=shf("review_freeze"); return "worktree" not in f and "dispatched" in f, "no worktree read; the function's own later comment says the registry alone holds a review"
@C(st+"cloud_relay.sh","1901cfe3c6")
def _(): s=shpush(); return 'kp="-p $kt"' in s and re.search(r'commit-tree "\$kx" \$kp',s) is not None, "a second keep has a parent"
@C(st+"content_guard.py","6c50ab0f3e")
def _(): b=body(st+"content_guard.py","name_test"); return "new here" in b, "a third blob 'new here' is used"
@C(st+"corpus_mirror.py","9030ef040c")
def _():
    with contextlib.redirect_stderr(io.StringIO()):
        try: M("corpus_mirror").main(["cost","--private-root","/tmp","--checkout","x"]); return False,"accepted"
        except SystemExit as e: return e.code==2, f"exit {e.code}"
@C(st+"corpus_mirror.py","89851b6ad8")
def _():
    from unittest.mock import MagicMock
    X=M("corpus_mirror").Mirror; res=[]
    for bad in (True,False):  # the same mirror: a transient fetch failure, then a later run whose fetch works
        t=MagicMock(); said=[]; t.missed=lambda *a:said.append(a)
        t.git=lambda argv,*a,**k:((128 if bad and "fetch" in argv else 0),"a"*40+"\n")
        with tempfile.TemporaryDirectory() as d:
            t.dir=Path(d); res.append((X.s2(t,"file:///x",{}),said))
    return res[0][0]==1 and res[1][0]==0, f"s2 with a failed fetch -> {res[0]}; the next run's fetch works -> {res[1]}"
@C(st+"corpus_mirror.py","332aa3b5c3")
def _():
    t=tree(st+"corpus_mirror.py"); u=[f.name for f in ast.walk(t) if isinstance(f,ast.FunctionDef) for x in ast.walk(f) if isinstance(x,ast.Name) and x.id=="MAX_DOWNLOAD"]; return not any("artifact" in x for x in u), f"cap read in {sorted(set(u))}"
@C(st+"corpus_mirror.py","67f3bda79c")
def _(): m=M("corpus_mirror"); return m.answered("refused: y") and not m.answered("size"), f"ANSWERED={m.ANSWERED}, answered('refused: y')=True"
@C(st+"corpus_mirror.py","2df97d4943")
def _():
    try: raise MemoryError
    except Exception: return True,"`except Exception` catches MemoryError"
@C(st+"delivery_row.sh","8d28afa0c6")
def _():
    s=sh(st+"bus.sh"); i=s.index("dispatch no longer requires"); use=[l.strip()[:90] for l in s.split("\n") if "ROW_DIR" in l]; ref=[l for l in use if "refus" in l.lower() or "exit" in l]
    return not ref, f"ROW_DIR uses in bus.sh: {use}; its self-test: {s[i:i+72]}"
@C(st+"failure_logs.sh","bf5ee10584")
def _(): c=[x.lineno for x in ast.walk(tree(st+"replay_draws.py")) if isinstance(x,ast.JoinedStr) and "actions/jobs/" in ast.unparse(x)]; return bool(c), f"replay_draws.py reads at {c}"
@C(st+"finder_overlap.py","64a98be34a")
def _():
    m=M("finder_overlap"); sc={"D1":{"owner_only":True},"D2":{},"D3":{"owner_only":False}}
    b=body(st+"finder_overlap.py","paired_dims"); o=m.owner_only(sc)
    return False, f"owner_only={sorted(o)}; 'the one declaration' is scopes.json's key, and paired_dims reads that same key ({'owner_only' in b})"
@C(st+"finder_overlap.py","09f308791f")
def _(): n=sum(1 for x in ast.walk(tree(st+"finder_overlap.py")) if isinstance(x,ast.Constant) and x.value=="--prior-estimate"); return n==1, f"'--prior-estimate' literal appears {n}x (its add_argument)"
@C(st+"gh_read.py","df6848354f")
def _(): t=src(st+"INSTRUMENTS.md"); u=src(st+"instruments/gh_read.py.md"); return "5/15/45" not in t and "5/15/45" in u, "the rule stands in instruments/gh_read.py.md"
@C(st+"handoff_push.sh","e481010eaf")
def _():
    p=re.search(r"grep -oiE '([^']*resolves[^']*)'",sh(st+"handoff_push.sh")).group(1); return bool(re.search(p,"Resolves #12",re.I)), "regex takes 'Resolves #12'"
@C(st+"handover_prompt.py","666735d150")
def _():
    m=M("handover_prompt"); o=[s for s in ("absorbed","refused","deferred") if not m.in_flight({"groups":[{"group":"R9-X","resume":{"stage":s}}]})]; return bool(o), f"also left out: {o}"
@C(st+"hooks/git_identity.py","c408a0dd60")
def _():
    f=next(x for x in ast.walk(tree(st+"hooks/git_identity.py")) if isinstance(x,ast.For) and "GIT-IDENTITY set" in ast.unparse(x)); return len(f.iter.elts)==2, "the line is appended inside a loop over 2 keys"
@C(st+"hooks_setup.py","9b9c63e257")
def _(): h={x[0]:x[2] for x in M("hooks_setup").HOOKS}; return len(h["liveness"])!=2, f"{h['liveness']}"
@C(st+"hooks_setup.py","9989033c93")
def _():
    l=next(x for x in src(st+"hooks_setup.py").split("\n") if "STALE-CODE b" in x); miss=[w for w in ("DOWN ","ALERT ","STALE-CODE","UNREADABLE","late") if w not in l]; return bool(miss), f"shapes absent from the stub: {miss}"
@C(st+"ledger.py","9fc895d7fc")
def _(): k=M("ledger").discharge_arms(); return not any("DESIGN" in str(x) for x in k), f"arms: {[str(x)[:22] for x in k]}"
@C(st+"ledger.py","bbca103501")
def _():
    h="b"*40; f=M("ledger").verdict_levels; out={}
    for lab,ms,dr,un in (("draft-clean","CLEAN",True,()),("unsettled-clean","CLEAN",False,(7,)),("null draft-blocked","BLOCKED",True,()),("null behind","BEHIND",False,())):
        r=f([{"number":7,"headRefOid":h,"mergeStateStatus":ms,"isDraft":dr}],{"7":["v"]},{"7":("v","t")},{},lambda x:("merge",h),lambda n:None,lambda n,x:None,lambda b,a:None,unsettled=frozenset(un)); out[lab]=[x[1][:16] for x in r]
    return bool(out["draft-clean"] and out["unsettled-clean"]) and not out["null behind"], str(out)
@C(st+"loop_ledger.py","55c706560a")
def _(): g=M("loop_ledger")._fixture(); n=sum("cm_kind" in x for x in g); return n!=2, f"{n} groups carry a cm_kind, {len({x['family'] for x in g if 'family' in x})} families"
@C(st+"loop_ledger.py","0f3346df15")
def _():
    f=next(x for x in ast.walk(tree(st+"loop_ledger.py")) if isinstance(x,ast.For) and "2026-11-17" in ast.unparse(x.iter)); return len(f.iter.elts)!=2 and "'commit'" in ast.unparse(f), f"{len(f.iter.elts)} commits"
@C(st+"owed_watch.py","87135fe74e")
def _(): o=sorted(set(re.findall(r"\bt ([+-] \d+)",body(st+"owed_watch.py","_world")))); return bool(o), f"offsets from the one 60-min stamp: {o} s"
# --- orchestrator_tick
@C(ot,"9d634c83e7")
def _(): r=M("owed_watch").SEAT_REFS; return len(r)!=3, str(r)
@C(ot,"ed0300baa2")
def _():
    s=[x.value.value for x in ast.walk(func(ot,"_dispatch_age")) if isinstance(x,ast.Return) and isinstance(x.value,ast.Constant)]; return "n/a" not in s, f"constant returns={s}"
@C(ot,"1d97026087")
def _(): return "replace('repair=opener', 'held by ruling')" in body(ot,"orphans"), "repair word rewritten for held batch topics"
@C(ot,"2429bc9aed")
def _():
    f=next(x for x in ast.walk(func(ot,"_heads")) if isinstance(x,ast.For) and "ls-remote" in ast.unparse(x)); return len(f.iter.elts)>1, f"{len(f.iter.elts)} ls-remote calls"
@C(ot,"dd411a6814")
def _(): return "prs[:50]" in body(ot,"body_staleness"), "slice [:50]"
@C(ot,"fd91ec9c86")
def _(): a,b=M("budget_raise_gate").MANDATE_CITE.pattern,M("orchestrator_tick").MANDATE_CITE.pattern; return a!=b, f"gate {a} / tick {b}"
# --- merge_train
def T_(): return M("merge_train")
@C(mt,"a4cb2b2f3d")
def _():
    import yaml; j=yaml.safe_load(src(".github/workflows/ci.yml"))["jobs"]; a=[n for n,v in j.items() if "gate" in ([v.get("needs")] if isinstance(v.get("needs"),str) else v.get("needs") or [])]; return bool(a), f"jobs needing gate: {a}"
@C(mt,"9ba4a78a6c")
def _():
    f=[str(p.relative_to(R)) for p in itertools.chain(R.rglob("*.py"),R.rglob("*.sh")) if p.is_file() and "rounds" not in p.parts and re.search(r"(gh|_gh|run)\(.*actions/jobs/[^ ]*/logs",p.read_text(errors="replace")) and p.name not in("merge_train.py","orchestrator_tick.py","gh_calls.py")]; return bool(f), f"{len(f)} other files: {f}"
@C(mt,"fd3e3df7d9")
def _():
    f=T_().rollup_red_after_pass; e=lambda c,t:{"name":"g","conclusion":c,"completedAt":t}; g=f([e("SUCCESS","2026-01-01"),e("FAILURE",""),e("FAILURE","2026-01-02")],"g"); n=f([e("SUCCESS","2026-01-01"),e("FAILURE","2026-01-02")],"g"); return n and not g, f"older failure unstamped -> {g}; all stamped -> {n}"
@C(mt,"b25616ea05")
def _():
    m=T_(); t=NS(repo="o/r",run=lambda a,**k:(0,"github-actions[bot]\tsubj\n")); res=[]
    for runs in ([],[{"id":1,"status":"completed","conclusion":"success","event":"pull_request"}]):
        t.pages=lambda *a,**k:(0,runs,""); res.append(m.Train.bot_tip(t,"a"*40))
    return res[0]=="subj" and res[1] is None, f"bot tip without runs -> {res[0]}, with an approved run -> {res[1]}"
@C(mt,"b498d526ed")
def _(): 
    calls=[]; t=NS(run=lambda a,**k:(calls.append(a),(0,""))[1],ok=lambda *a:True); T_().Train.freeable(t,"/w","b"); w=[c for c in calls if "fetch" in c]; return bool(w), f"{w}"
@C(mt,"4406be31dc")
def _(): f=M("roster_lib").is_hotfix; return not f({"group":"X","kind":"bug"}), "kind bug -> False"
@C(mt,"b0034fe334")
def _():
    a,b="a"*40,"b"*40; t=NS(repo="o/r",run=lambda *_,**k:(0,a+"\n"+b),_check_runs=lambda h:None if h==a else [1]); g=T_().Train.proof_history(t); return g!=[], f"one of two proofs unread -> {g}"
@C(mt,"ec1208307b")
def _():
    f=func(mt,"policy_gate"); r=sum(isinstance(x,ast.Raise) for x in ast.walk(f)); n=[ast.unparse(x) for x in ast.walk(f) if isinstance(x,ast.Return)]; return r>0, f"{r} raises; returns {n}"
@C(mt,"4f55010e8f")
def _():
    m=T_(); h="a"*40
    with tempfile.TemporaryDirectory() as d:
        t=NS(no_fork_post=lambda *a:None,state=Path(d),head=lambda p:h,repo="o/r",run=lambda *a,**k:(0,""))
        t.pages=lambda *a,**k:(0,[{"state":"APPROVED","commit_id":h,"body":"B"},{"state":"APPROVED","commit_id":h,"body":"newer, other"}],"")
        try: g=m.Train._post_carry(t,1,h,"B")
        except m.Stop as e: g="Stop"
    return g=="carry", f"newest review has another body -> {g}"
@C(mt,"78048f2fc1")
def _(): return not hasattr(T_().Train,"mandate_read"), "only _mandate_read"
@C(mt,"9037d66214")
def _():
    m=T_(); t=NS(repo="o/r",ignore=(),required=lambda **k:["gate"],review_run_settling=lambda *a:True,_gate_busy=lambda *a:False,_check_runs=lambda h:[],log=lambda *a:None)
    t.run=lambda *a,**k:(0,json.dumps({"mergeStateStatus":"BLOCKED","reviewDecision":"APPROVED","statusCheckRollup":[{"name":"gate","conclusion":"SUCCESS"}]})); g=m.Train.policy_refusal(t,1,"a"*40); return g[1] is True, f"every context green, review settling -> wait={g[1]}"
@C(mt,"25feab4313")
def _(): s=src(mt); b=ast.unparse(tree(mt)); return re.search(r"\(?waits, k\)? = \(?waits \+ 1, k - 1\)?",b) is not None and "if waits >= self.polls" in b, "a wait gives its attempt back; polls bounds it"
@C(mt,"7e2000a3d2")
def _():
    t=NS(repo="o/r",out=lambda *a,**k:"2999-01-01T00:00:00Z" if "commits" in a[2] else "a"*40); g=T_().Train.stamp_hold_age(t); return g is not None and g<0, f"future hold -> {g:.0f}, and the docstring's next sentence says so too (self-contradiction)"
@C(mt,"4a66d9008f")
def _():
    o=[]; t=NS(release_worktrees=lambda:o.append("worktrees"),hold_release=lambda:o.append("hold"),pause_resume=lambda w:o.append("resume")); T_().Train.unwind(t)
    return o[:2]!=["worktrees","hold"], f"ran {o}: both named steps run, in that order, second stop ignored; the third (pause_resume) is unnamed: an omission, not a false statement"
@C(mt,"eb967b39eb")
def _(): m=T_(); s=src(st+"merge_fastpath.py") if (S/"merge_fastpath.py").exists() else "".join(p.read_text() for p in R.rglob("merge_fastpath.py")); return m.BOT_ROUTE not in s, f"route can hold {m.BOT_ROUTE!r}, unknown to merge_fastpath"
@C(mt,"3f116ef484")
def _():
    m=T_(); pr=[{"pr":1,"files":["x.py"]},{"pr":2,"files":["z.py"]}]; lg=[]
    unit=m._fastpath().closure.unit_of; cl=json.dumps({"closures":{"s1":[unit("x.py")],"s2":["other"]}})
    old=m.job_log,m.FAILED_SCRIPT; m.job_log=lambda *a:"s1 s2"; m.FAILED_SCRIPT=re.compile(r"s\d")
    t=NS(repo="o/r",run=None,log=lg.append,git=lambda *a:cl,pages=lambda *a,**k:(0,[{"name":"j","conclusion":"failure","id":1}],""))
    try: g=m.Train.culprit(t,"a"*40,"b"*40,pr,["j"])
    finally: m.job_log,m.FAILED_SCRIPT=old
    return g==1, f"two failing scripts, #1 in one closure only -> culprit {g}"
@C(mt,"ff121620ef")
def _(): k=body(mt,"grade_merge"); g=body(mt,"grade_tree"); return "self.undefined_collisions(commit, base, head)" in g and "self.graded.get((tree, structure))" in k, "a third check reads base and head; the key holds neither"
@C(mt,"5cadda6761")
def _():
    l="Fix review: merge "+"a"*40; a=M("churn_guard").parse_verdict(l); import proof_watch as p; b=p.parse_verdict(l); return a is not None and b is not None and M("churn_guard").parse_verdict is not p.parse_verdict, f"both parse one line: {str(a)[:30]} / {str(b)[:30]}"
@C(mt,"ad0447e385")
def _(): d=[x.name for x in ast.walk(tree(mt)) if isinstance(x,ast.FunctionDef) and "outside" in x.name]; return "_outside_self_test" not in d, f"defs: {d}"
@C(mt,"a1365eaab5")
def _(): return not hasattr(M("budget_raise_gate"),"stale_run"), "no such attribute"
def dr(keys,es):
    t=NS(blast=lambda a:{"keys":keys},hotfix=lambda i:False,outside=lambda i:False,critical=lambda i:False,repo="o/r",out=lambda *a:"b"); return [e["pr"] for e in T_().Train.drain_order(t,es)]
@C(mt,"5cfeab0815")
def _(): es=[{"pr":1,"branch":"a","priority":1},{"pr":2,"branch":"b","priority":1}]; a,b=dr({1:(9,),2:(1,)},es),dr({},es); return a==[2,1] and b==[1,2], f"two priority entries: with blast keys {a}, without {b}"
@C(mt,"ba56e7a7ba")
def _(): b=body(mt,"queue_take"); return bool(re.search(r"for b in self\.drain_batches\(fresh\):\n\s+batches\.append\(b\)",b)), "one append per batch drain_batches returns"
@C(mt,"e5d6893505")
def _():
    d=ast.get_docstring(func(mt,"admit_add")); r=sorted(set(re.findall(r"return f?\(?f?['\"]([\w-]+): ",body(mt,"admit_add")))); m=[x for x in r if f"`{x}`" not in d]; return bool(m), f"rules returned {r}; undocumented {m}"
@C(mt,"840a7a40ed")
def _(): t=dr({},[{"pr":1,"branch":"a"},{"pr":4,"branch":"b","priority":1}]); return False, f"drained {t}: the three ranks it names hold for the entries its checks use; the later P420 comment 13 lines down adds outside/front: an omission"
@C(mt,"fe7af16723")
def _(): b=ast.unparse(tree(mt)); return "HOLDER if step == 'recarry' else PREFLIGHT_PARK" in b, "a carry PARK gets class PREFLIGHT_PARK"
@C(mt,"ee6dacc619")
def _():
    f=next(x for x in ast.walk(tree(mt)) if isinstance(x,ast.FunctionDef) and x.name=="world" and [a.arg for a in x.args.args][:2]==["main","jobs"])
    br=[ast.unparse(x.test) for x in ast.walk(f) if isinstance(x,ast.If) and "HTTP 502" in "".join(ast.unparse(y) for y in x.body) and "runs is None" in "".join(ast.unparse(y) for y in x.body)]
    return not any("check-runs" in b for b in br), f"502 branch guarded by {br}: None makes that push's check-runs LISTING answer HTTP 502, which is an unreadable listing (of check runs); the sentence speaks of 'the SELFTESTS runs at each of main's pushes', so it holds"
@C(mt,"9ee5f796b0")
def _(): f=[p for p in R.rglob("check-runs-head.jsonl")]; return not f, f"files={len(f)}"
@C(mt,"73b8f806f2")
def _():
    f=func(mt,"classify_cmd"); a={x.func.attr for x in ast.walk(f) if isinstance(x,ast.Call) and isinstance(x.func,ast.Attribute)}; return "readiness" not in a and "readiness_facts" in a, f"calls readiness_facts={'readiness_facts' in a}, readiness={'readiness' in a}"
def M_path(p):
    import importlib.util as u; s=u.spec_from_file_location("x_"+Path(p).stem,R/p); m=u.module_from_spec(s); s.loader.exec_module(m); return m
if __name__=="__main__":
    c0,w0=time.process_time(),time.thread_time(); out={}
    for (f,i),fn in T.items():
        try: ok,why=fn()
        except BaseException as e: ok,why=None,f"CHECK-ERROR {type(e).__name__}: {str(e)[:150]}"
        out.setdefault(f,[]).append([i,ok,why]); print({True:"CONTRADICTED",False:"HOLDS",None:"ERROR"}[ok],f,i,"|",why)
    for f,v in out.items(): print(f"RESULT indep[{f}]={sum(x[1] is True for x in v)} of {len(v)} units")
    print("RESULT checks=%d units"%len(T)); print("RESULT thread_factor=%.2f ratio"%((time.process_time()-c0)/max(time.thread_time()-w0,1e-9))); print("RESULT load1=%.2f load"%os.getloadavg()[0])
    json.dump(out,open(Path(__file__).with_name("indep.json"),"w"),indent=1)

#!/usr/bin/env python3
"""verify-D5-6, independent probes for D5-s6-10, 15..28, 35 (same metric and run line as v2_a.py, whose helpers it uses).
Run from a scratch git copy of the tree (D5-s6-16 needs git ls-files): cp -r TREE X; cd X; git init; git add -Af; git commit.
D5-s6-26 drives the real worktree_gc.sh over a throwaway repository and throwaway roots only."""
import sys; W=sys.argv[1:]; sys.argv=sys.argv[:1]
from v2_a import *
P.clear()
import argparse,collections,time
@probe("10")
def _():
    m=load(seat+"probe_bridge.py"); a="[10:00:00]   ok   tests/a.py (3s)"; b="10:00:00     7s  tests/b.py"
    g=m.log_seconds(a+"\n"+b); return int(len(g)==2),f"one ok line for a.py, one table row for b.py -> {g}; null table alone {m.log_seconds(b)}, same script in both (ok wins) {m.log_seconds(a+chr(10)+'x  9s  tests/a.py')}"
@probe("15")
def _():
    m=load(seat+"review_packet.py"); g=m.head_note_repair("a"*40,"fix/x"); return int(m.head_note_repair("a"*40,None)!=""),f"metric: a command returned although no branch was read; branch known -> {g[-70:]!r}; null branch None -> {m.head_note_repair('a'*40,None)!r} (so 'no branch read, no command' can be read as: when no branch was read, none is given)"
@probe("16")
def _():
    s=S(seat+"review_strength.py"); L=s.split("\n"); fn=next(n for n in ast.walk(ast.parse(s)) if getattr(n,'name','')=="_self_test_seams"); body="\n".join(L[fn.lineno:fn.end_lineno])
    pr=sorted({int(x) for x in re.findall(r"\brv\((\d+)",body)}); d=ast.get_docstring(fn); m=load(seat+"review_strength.py"); seen=[]; o=m.tally
    def t(*a,**k):
        r=o(*a,**k); seen.append({k2:(v["book"],v["real"]) for k2,v in r.items()} if isinstance(r,dict) else r); return r
    with mock.patch.object(m,"tally",t),contextlib.redirect_stdout(io.StringIO()): m.self_test()
    al=[x["all"] for x in seen if isinstance(x,dict) and "all" in x][:6]
    i=next((i for i in range(len(al)-1) if al[i]==(1,1) and (2,1) in al[i+1:]),None)
    return (max(pr)>18)+(i is not None),f"seams test plants PRs {pr} (docstring {d[:12]!r}); (book, real) of the first tallies as run: {al}"
@probe("17")
def _():
    m=load(seat+"roster_edit.py"); d=doc(seat+"roster_edit.py",None); lst=re.search(r"Structural ops \(([^)]*)\)",d)[1]; miss=[o for o in m.STRUCTURAL_OPS if o not in lst]; r=load(seat+"roster_lib.py").carry_receivable
    g={"group":"G","brief":"b","files":[],"resume":{"stage":"not-started"}}; return bool(miss)+(r(g) is False),f"missing from docstring list: {miss}; with brief, files [] -> receivable {r(g)}; null with an issue -> {r({**g,'issues':[1]})}"
def rq(line,**kw):
    m=load(seat+"roster_queue.py"); return m
@probe("18")
def _():
    m=load(seat+"roster_queue.py"); t=Path(tempfile.mkdtemp()); (t/"c").write_text("never landed"); R=json.dumps({"groups":[{"group":"G","carry":["another"]}]})
    sha="a"*40; rep=[]; ns=argparse.Namespace(worktree=str(t),edit_checkout=str(t),lint_clone=str(t),branch=None,queue=str(t/"q"),batch=True)
    def sh(*a,**k): return types.SimpleNamespace(returncode=0,stdout=f"roster_edit: pushed {sha}\n",stderr="")
    with mock.patch.object(m,"_git",lambda *a,**k:types.SimpleNamespace(returncode=0,stdout=R,stderr="")),mock.patch.object(m,"roster_rel",lambda *a:"r"): line,hit=m.readback(sha,"G",str(t/"c"))
    u=m.unwired({"groups":[]},[9]); res=[]; out=[]
    a=types.SimpleNamespace(**vars(ns))
    fb=[]
    with mock.patch.object(m,"resolve",lambda a,l,s,w="":res.append((l,s))),mock.patch.object(m,"run_queue",lambda *x,**k:fb.append(1) or 0):
        rc=m._run_batch(a,None,out.append,sys.executable,ROOT/(seat+"roster_edit.py"),["1 bogus-op G done"],None)
    return (not hit and "FAILED" not in line)+(u and isinstance(u[0],str) and "#" in u[0])+(not fb and bool(res)),f"carry not landed: readback line has FAILED={'FAILED' in line}, hit={hit}; unwired -> {u}; batch with real editor, unparsable line: {res}, report {[x[:110] for x in out]}, fell back {bool(fb)}"
@probe("19")
def _():
    l=load(seat+"roster_lib.py"); s=load(seat+"roster_sync.py"); m=load("tools/plan/replan.py"); dur=next((json.loads(p.read_text()) for g in("tools","tests","dev/programme","dev/audit/config") for p in (ROOT/g).rglob("*.json") if '"sizes_hours"' in p.read_text(errors="replace") and "rounds" not in str(p) and isinstance(json.loads(p.read_text()).get("sizes_hours"),dict)),None)
    def gh(sz):
        try: return m.group_hours({"group":"G","size":sz,"resume":{"stage":"not-started"}},dur,False,"x")
        except Exception as e: return type(e).__name__
    k=next(iter(dur["sizes_hours"])); sub=re.findall(r"size_hours\[[^\]]*\]",S("tools/plan/replan.py"))
    return ("rca-done" in s.DERIVABLE_STAGES)+(gh("ZZ")=="PlanError"),f"rca-done derivable {'rca-done' in s.DERIVABLE_STAGES}; null deferred derivable {'deferred' in s.DERIVABLE_STAGES}; group_hours size ZZ -> {gh('ZZ')}, null size {k} -> {str(gh(k))[:60]}; size_hours[...] in replan {sub}"
@probe("20")
def _():
    m=load(seat+"round_metrics.py"); c=[]
    def run(a,**k): c.append(a[:3]); return types.SimpleNamespace(returncode=0,stdout="dev/audit/rounds/round13/REPORTS.json\n" if "ls-tree" in a else "{}",stderr="")
    with mock.patch.object(m.subprocess,"run",run):
        try: m.coverage_lines({"n":13,"repo":ROOT})
        except Exception as e: c.append(type(e).__name__)
        n=len(c); k=m.coverage_lines(None)
    return int(any(isinstance(x,list) and x[0]=="git" for x in c)),f"processes of the coverage read: {c[:4]}; null no round: {k}, extra calls {len(c)-n}"
@probe("21")
def _():
    m=load(seat+"session_yield.py"); t=Path(tempfile.mkdtemp()); it=lambda p:[(s,t/s,[]) for s in("s1","s2")]
    got={"loads":{},"t_last":"2026-01-01T00:00:00Z","events":[],"workflows":[]}
    with mock.patch.object(m,"tracked",lambda r:set()),mock.patch.object(m,"read_file",lambda *a:got),mock.patch.object(m,"validate_cloud_yield",lambda d,**k:d):
        a=m.cloud_counts([t],ROOT,sessions_fn=it)["sessions"]; n=m.cloud_counts([t],ROOT,"s1",sessions_fn=it)["sessions"]
    return int(a>1),f"no id: sessions={a}; null with an id: {n}"
@probe("22")
def _():
    m=load(seat+"state_docs.py"); c=[]; o=subprocess.run; d=tempfile.mkdtemp(); g=lambda *a:o(["git","-C",d,"-c","user.name=t","-c","user.email=t@t",*a],capture_output=True,text=True,check=True).stdout.strip()
    g("init","-q","-b","main"); g("commit","-q","--allow-empty","-m","a"); g("branch","roster"); g("remote","add","origin",d); g("fetch","-q","origin"); tip=g("rev-parse","HEAD")
    def run(a,**k):
        if "ls-remote" in a: c.append(a[-1])
        return o(a,**k)
    f=lambda rf:types.SimpleNamespace(apply=False,checkout=d,watch_ref="refs/heads/main",roster_file=rf,roster_ref="origin/roster")
    b=io.StringIO()
    with mock.patch.object(m.subprocess,"run",run),contextlib.redirect_stdout(b):
        r=m.beat_pass(f(None),f"{tip} {tip}"); n=len(c); r2=m.beat_pass(f("x"),tip)
    return int(n==2),f"real repo, unchanged pass: ls-remote {c[:n]} rc {r[0]}; null with --roster-file: {len(c)-n}; prints {b.getvalue().split(chr(10))[0][-40:]!r}"
@probe("23")
def _():
    s=S(seat+"tick_loop.sh"); w=re.search(r'o\.write\((".*?") % \((rc, .*)\)\)',s); ns={"rc":3,"t":"2026-01-01T00:00:00Z","time":time}; v=eval(f"{w[1]} % ({w[2]})",ns); return int(len(v.split())==3),f"the write evaluated: {v!r}"
@probe("24")
def _():
    s=S(seat+"train.sh").split("\n"); i=next(i for i,l in enumerate(s) if "The flags a started train gets" in l); j=next(k for k in range(i,i+30) if s[k].strip()=="done"); body="\n".join(s[i:j+1])
    k=[]
    for f in("--priority","--front","--only","--skip-bad"):
        r=subprocess.run(["bash","-c","add_flags=(); set -- "+f+"\n"+body+"\nprintf '%s ' \"${add_flags[@]}\""],capture_output=True,text=True); k.append((f,f in r.stdout))
    return int(any(not x for f,x in k[:3])),f"flag reaches the started train: {k} (last is the null)"
@probe("25")
def _():
    h=[p for p in ROOT.rglob("*loop_effect*")]; r=[str(p.relative_to(ROOT)) for g in("tools","tests",".claude","dev/governance") for p in (ROOT/g).rglob("*") if p.is_file() and "loop_effect" in p.read_text(errors="replace")]; st=[str(p.relative_to(ROOT)) for g in("tools",".claude") for p in (ROOT/g).rglob("*") if p.is_file() and "wt-sync" in p.read_text(errors="replace")]
    return int(not h),f"files of that name {len(h)}; citing it {r}; files naming wt-sync {st}"
@probe("26")
def _():
    o=subprocess.run; t=Path(os.path.realpath(tempfile.mkdtemp())); rp=t/"repo"; rp.mkdir(); g=lambda *a:o(["git","-C",str(rp),"-c","user.name=t","-c","user.email=t@t",*a],capture_output=True,text=True,check=True)
    g("init","-q","-b","main"); (rp/"tools/audit").mkdir(parents=True); (rp/"tools/audit/worktree_gc.sh").write_text(S("tools/audit/worktree_gc.sh")); g("add","-A"); g("commit","-qm","a"); g("remote","add","origin",str(rp)); g("fetch","-q","origin")
    b=t/"bin"; b.mkdir(); (b/"gh").write_text('#!/bin/bash\n[ "$1" = auth ] && exit 0\necho "[]"\n'); (b/"gh").chmod(0o755)
    se=t/"seats"; old=time.time()-9e4
    for n in("held","fresh"): (se/n/"wt").mkdir(parents=True); (se/n/"wt/f").write_text("x")
    for p in(se/"held/wt/f",se/"held/wt",se/"held"): os.utime(p,(old,old))
    (t/"tmp").mkdir(); (t/"home").mkdir(); env={**os.environ,"PATH":f"{b}:{os.environ['PATH']}","WORKTREE_GC_SEATS_ROOT":str(se),"WORKTREE_GC_TMP_ROOT":str(t/"tmp"),"HPO_STATE_DIR":str(t/"state"),"HOME":str(t/"home"),"TMPDIR":str(t/"tmp")}
    pr=subprocess.Popen(["sleep","60"],cwd=se/"held/wt")
    try: r=o(["bash","tools/audit/worktree_gc.sh","o/r"],cwd=rp,env=env,capture_output=True,text=True,timeout=55)
    finally: pr.kill()
    gone=not (se/"held").exists(); s=S("tools/audit/worktree_gc.sh"); closed=bool(re.search(r"merged\|closed\) topic=1",s))
    return (2 if gone else 0)+closed,f"a process standing in an old orphan seat: seat removed={gone}; null fresh seat kept={(se/'fresh').exists()}; class A frees on closed={closed}; out {(r.stdout+r.stderr).strip()[-330:]!r}"
@probe("27")
def _():
    m=load("tools/ci/alert_list.py"); r=m.world([],{7:{}},[]); r=r[0] if isinstance(r,tuple) else r
    a=r(f"{m.LISTING}/7",{},{})[0]; n=r(f"{m.LISTING}/7",{},{"Accept":m.ACCEPT_SARIF})[0]; return int(a not in(400,422)),f"SARIF without Accept -> {a}; null with Accept -> {n}"
@probe("28")
def _():
    o=[]
    for p in sorted((ROOT/"tools/ci").rglob("*.py")):
        r=[n for n in ast.walk(ast.parse(p.read_text())) if isinstance(n,(ast.Import,ast.ImportFrom)) and "urllib" in ast.unparse(n)]
        if r: o.append((p.name,[ast.unparse(x) for x in r],"urlopen" in p.read_text()))
    return int(len(o)>1),str(o)
@probe("35")
def _():
    m=load("tools/devices/gen_device_fixtures.py"); h=[(d["name"],d["hand_shaped"]) for d in m.CORPUS["devices"] if d["platform"]=="localtuya"]; c=json.loads(next((ROOT/"tests/fixtures").glob("prefill_corpus.json")).read_text()); n=[d["name"] for d in c["devices"] if d.get("platform")=="localtuya"]
    return int(len(h)!=3),f"CORPUS localtuya {h}; recorded corpus {n}"
for i,f in P:
    if W and i not in W: continue
    try: v,a=f()
    except (Exception,SystemExit) as e: v,a="BROKEN",repr(e); traceback.print_exc(limit=-3)
    print(f"RESULT D5-s6-{i} contradicted={int(v) if not isinstance(v,str) else v} :: {a}",flush=True)

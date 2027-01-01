#!/usr/bin/env python3
"""verify-D5-6, independent probes for D5-s6-01..14 and 29..38, 40..42.
Metric per finding: the number of comment assertions that an executed probe of the code (behaviour first, AST where the
code cannot be called alone) contradicts. Each probe carries its own null arm where one exists (printed as null=...).
Run from the baseline tree root: PYTHONPATH=tests/hastub python3 $HOME/verify-D5-6/v2_a.py"""
import ast,contextlib,io,importlib.util,json,os,re,subprocess,sys,tempfile,traceback,types
from pathlib import Path
from unittest import mock
ROOT=Path.cwd()
for p in ("tests","tools/ci","tools/merge","tools/replay","tools/plan","tools/audit","tools/audit/seat"): sys.path.insert(0,str(ROOT/p))
def load(rel):
    n="v_"+re.sub(r"\W","_",rel)
    if n in sys.modules: return sys.modules[n]
    sp=importlib.util.spec_from_file_location(n,ROOT/rel); m=importlib.util.module_from_spec(sp); sys.modules[n]=m
    with contextlib.redirect_stdout(io.StringIO()): sp.loader.exec_module(m)
    return m
S=lambda r:(ROOT/r).read_text()
def doc(rel,name):
    t=ast.parse(S(rel)); return " ".join(ast.get_docstring(t if name is None else next(n for n in ast.walk(t) if getattr(n,'name','')==name)).split())
seat="tools/audit/seat/"; P=[]
def probe(i):
    return lambda f:P.append((i,f)) or f
@probe("01")
def _():
    m=load("tools/audit/carry_audit.py"); keys="brief carry architect_note resume findings files rca after issues title size".split()
    ros={"groups":[{"group":"G",**{k:"tok-"+k for k in keys}}]}
    with mock.patch.object(m.roster_lib,"load_roster_file",lambda *a:ros),mock.patch.object(m.roster_lib,"roster_path",lambda *a:"x"),mock.patch.dict(os.environ,clear=False):
        os.environ.pop("HPO_BRIEFS_DIR",None); got=[k.split(".")[1] for k,_ in m.owner_corpus(ROOT) if k.startswith("roster:G.")]
    d=doc("tools/audit/carry_audit.py","owner_corpus"); miss=[k for k in got if k.replace("_"," ") not in d]
    ds=types.SimpleNamespace(groups={"R9-G":{"brief":"IT-1 x","carry":[]}},round_groups={},check=lambda t:(True,""))
    row=[{"id":"IT-1","text":"t","dests":["R9-G"]}]
    with mock.patch.object(m,"audit",lambda *a,**k:{"rows":row}),mock.patch.object(m,"own_group",lambda *a:None):
        b=m.landed("",ds); ds.groups["R9-G"]["brief"]="nothing"; n=m.landed("",ds)
    return len(miss)+(b==[] and len(n)==1),f"read but undocumented keys {miss}; id only in the brief: unlanded={len(b)}, null (id nowhere) unlanded={len(n)}"
@probe("02")
def _():
    m=load("tools/audit/enumerate.py"); src=ast.get_source_segment(S("tools/audit/enumerate.py"),next(n for n in ast.walk(ast.parse(S("tools/audit/enumerate.py"))) if getattr(n,'name','')=="si_gate"))
    acc=[]
    for k in range(1,10):
        try: m.si_gate(None,{"kind":f"k{k}"}); acc.append(k)
        except m.Refuse: pass
        except Exception: acc.append(k)      # past the kind test, missing fields
    used=sorted(set(re.findall(r'"kind": "(k\d)"',S(str(Path(m.INSTALLS))))))
    return len(set(acc)-{1,2,3,5}),f"kinds not refused as unknown: {acc}; kinds used by the installs table: {used}"
@probe("03")
def _():
    m=load("tools/audit/fold_ledger.py"); t=ast.parse(S("tools/audit/fold_ledger.py")); L=S("tools/audit/fold_ledger.py").split("\n")
    at=next(i for i,l in enumerate(L,1) if "# day 6: a second instance" in l)
    c=min((n for n in ast.walk(t) if isinstance(n,ast.keyword) and n.arg=="non_round_instances" and n.value.lineno>at),key=lambda n:n.value.lineno)
    rows=c.value.elts; return int(len(rows)!=2),f"first fixture after the comment (line {c.value.lineno}) plants {len(rows)} rows: {[ast.unparse(r) for r in rows]}"
@probe("04")
def _():
    m=load("tools/audit/machinery_ratchet.py"); d=tempfile.mkdtemp(); g=lambda *a:subprocess.run(["git","-C",d,"-c","user.name=t","-c","user.email=t@t",*a],capture_output=True,text=True,check=True).stdout.strip()
    g("init","-q","-b","main"); g("commit","-q","--allow-empty","-m","a"); g("checkout","-q","--orphan","o"); g("commit","-q","--allow-empty","-m","o"); orph=g("rev-parse","HEAD"); g("checkout","-q","main")
    f=Path(d)/m.TARGET_BUDGETS; f.parent.mkdir(parents=True,exist_ok=True)
    def put(a): f.write_text(json.dumps({**{k:1 for k in m.TARGET_KEYS},"anchor":a})); g("add","-A"); g("commit","-qm","t")
    def run():
        try: return "accepted" if m.load_target(d,"HEAD") else "none"
        except m.Refusal as e: return "refused: "+str(e)[-60:]
    put(orph); a=run(); put("zz"); n=run()
    try: m.scheduled_target(d,"HEAD",1,{**{k:1 for k in m.TARGET_KEYS},"anchor":orph}); s="accepted"
    except m.Refusal as e: s="refused"
    except Exception as e: s=type(e).__name__
    return int(a=="accepted"),f"real repo, orphan anchor: load_target {a}; null (malformed) {n}; scheduled_target (both callers' next call) {s}"
@probe("05")
def _():
    m=load("tools/audit/merge_throughput.py"); seen=[]; o=m.train_batches
    with mock.patch.object(m,"train_batches",lambda t:seen.append(o(t)) or seen[-1]),contextlib.redirect_stdout(io.StringIO()):
        fn=next(n.name for n in ast.walk(ast.parse(S("tools/audit/merge_throughput.py"))) if isinstance(n,ast.FunctionDef) and "planted log with two batches" in (ast.get_docstring(n) or "")); getattr(m,fn)()
    n=max(map(len,seen)); import review_strength as rs
    pats=[x for x in vars(rs) if isinstance(getattr(rs,x),(str,tuple,list)) and "archive/review" in str(getattr(rs,x))]
    lits=re.findall(r'"refs/tags/archive/review/"|f"refs/remotes/\{ctx\.remote\}/review/"',S("tools/audit/merge_throughput.py"))
    d=ast.get_docstring(ast.parse(S("tools/audit/merge_throughput.py"))).split("\n"); fl=S("tools/audit/merge_throughput.py").rstrip().split("\n")
    last="UNAVAILABLE" in fl[-1] or "UNAVAILABLE" in d[-1]; para=any("UNAVAILABLE" in x for x in d)
    return (n!=2)+bool(lits)+(not last),f"parsed batches {n}; ref patterns written here {lits}, review_strength constants holding one {pats}; rule on last line of file/docstring {last} (the rule is in the docstring, above Usage: {para})"
@probe("06")
def _():
    s=S("tools/audit/prepare_baseline.sh"); b=s.split("/BASELINE.md\" <<MD\n")[1].split("\nMD\n")[0]
    return int(not re.search(r"delet|status|restor|absent|prun|remov",b,re.I)),f"heredoc of {len(b.splitlines())} lines; words on deletion/status/restore/prune: {re.findall(r'(?i)delet|status|restor|absent|prun|remov',b)}"
@probe("07")
def _():
    h=[str(p) for g in ("tools","tests","custom_components",".claude",".github") for p in (ROOT/g).rglob("*") if p.is_file() and p.suffix in(".py",".mjs",".js",".sh",".yml",".json",".md") and "STATE_TOKENS" in p.read_text(errors="replace")]
    return int(len(h)==1),f"files naming it: {[os.path.relpath(x,ROOT) for x in h]}"
@probe("08")
def _():
    h=[subprocess.run([sys.executable,seat+"plan_audit.py",c,"--help"],capture_output=True,text=True).stdout for c in("snapshot","compare","ledger")]
    return int(not any("--window" in x for x in h)),f"--window in subcommand helps: {[('--window' in x) for x in h]}, help lengths {[len(x) for x in h]}"
@probe("09")
def _():
    m=load(seat+"plan_page.py"); rows=[{"g":"G-1","st":"not-started","start":"2026-01-01T00:00:00Z"}]
    f=lambda b:len(m.resolve_batches({},{"batches":[b]},None,rows)[0]); a=f({"id":"1","groups":["G-1"],"pr":7}); n=f({"id":"1","groups":["G-1"]})
    return int(a==1),f"unnamed one-group batch with a pr: {a} batch; null without pr: {n}"
@probe("10")
def _():
    m=load(seat+"probe_bridge.py"); s=S("tests/run.sh")
    T=S(seat+"probe_bridge.py"); ok=m.OK.pattern; row=m.ROW.pattern
    cand=[("  ok   tests/a.py (3s)","ok"),("ok tests/a.py 3s","ok"),("  ok tests/a.py (3 s)","ok"),("   3s tests/b.py","row"),("  7  tests/b.py","row"),("     7s  tests/b.py","row")]
    o=[x for x,_ in cand if m.OK.search(x)]; r=[x for x,_ in cand if m.ROW.match(x) and not m.OK.search(x)]
    if not(o and r): return -1,f"no synthetic line matched: OK={ok!r} ROW={row!r}"
    g=m.log_seconds(o[0]+"\n"+r[0]); return int(len(g)==2),f"a log with one ok line and one other table row gives {g}"
@probe("11")
def _():
    m=load(seat+"prune_refs.py"); c=m.classify("ci-probe/x","a"*40,{},set(),ages={"a"*40:60}); n=m.classify("ci-probe/x","a"*40,{},set(),ages={"a"*40:10**6})
    def git(a,**k): return types.SimpleNamespace(returncode=0,stdout="+ deadbeef\n",stderr="")
    def pt(r):
        try: return [x[-1] for x in m.plan_topic({r:"b"*40},{},"t","main",set(),git,named=frozenset())["rows"]]
        except ValueError as e: return "refused"
    a,b=pt("handoff-body/t"),pt("handoff/t")
    src=S(seat+"prune_refs.py").split("# a ref that moves after the plan read it")[1].split("_check(")[0]
    order=src.index("{moved_tip}:refs/heads/fix/n3")<src.index("apply_plan_push(")
    pre=S(seat+"prune_refs.py").split("# a ref that moves after the plan read it")[0]; tagged="refs/tags/archive/fix/n3" in pre
    return (c==m.KEEP_YOUNG)+2*(a==["archive-delete"])+(order and not tagged),f"young ci-probe {c!r} (null old: {n!r}); '+' tip on handoff-body: {a} (null handoff/: {b}); moved before tag push {order}, tag planted earlier {tagged}"
@probe("12")
def _():
    m=load(seat+"r10_deeplink_mutants.py"); o=sorted(k for k in m.GREEN if k[0]!="F"); return int(bool(o)),f"expected-green plants outside F1-F4: {len(o)} {o}"
@probe("13")
def _():
    r=[]
    b=S(seat+"bus.sh"); r.append("dispatch no longer requires the head to carry a delivery row" in b)
    for f in("body_push.sh","handoff_push.sh"):
        c="\n".join(l for l in S(seat+f).split("\n") if not l.lstrip().startswith("#")); uses=[l.strip()[:80] for l in c.split("\n") if "FETCH_HEAD" in l]; r.append(not uses or uses)
    return sum(x is True for x in r),f"row gate retired {r[0]}; code lines using FETCH_HEAD in body_push / handoff_push: {r[1:]}"
@probe("14")
def _():
    m=load(seat+"record_row.py"); l=m.row_line(1,"a | b\n c","c"*40,None); n=m.row_line(1,"plain","c"*40,None)
    c="\n".join(x for x in S(seat+"handoff_push.sh").split("\n") if not x.lstrip().startswith("#"))
    w=re.findall(r"delivery\S*|record_row\S*|row\.sh",c); return (not w)+("a | b" not in l),f"row writer tokens in handoff_push code: {w}; row {l[:60]!r}; null plain title kept {'plain' in n}"
@probe("29")
def _():
    m=load("tools/ci/ha_typing_bump.py"); u=lambda t:{"packagetype":t,"filename":"x.tar.gz" if t=="sdist" else "x-1-py3-none-any.whl","url":"u","yanked":False,"digests":{"sha256":"0"*64},"upload_time_iso_8601":"2026-01-01T00:00:00Z","requires_python":">=3"}
    def r(*t):
        with mock.patch.object(m,"_http_json",lambda *a,**k:(200,{"urls":[u(x) for x in t],"info":{}})): return m.fetch_pypi_release("x","1")
    s=r("sdist"); w=r("bdist_wheel"); return int(not any("sdist" in k for k in s)),f"sdist-only: {({k:v for k,v in s.items() if k.startswith('has')})}; wheel-only: {({k:v for k,v in w.items() if k.startswith('has')})}; keys {sorted(s)}"
@probe("30")
def _():
    m=load("tools/ci/nightly_gate.py"); seen=[]; o=m.job_reads
    with mock.patch.object(m,"tracked_files",lambda r:{str(p.relative_to(ROOT)) for p in ROOT.rglob("*") if p.is_file()}),mock.patch.object(m,"job_reads",lambda l,i,*a:(seen.append((l,len(i.scanned))),(o(l,i,*a)),seen.append((l,len(i.scanned))))[1]): m.all_paths()
    return int(len({l for l,_ in seen})!=5),f"lanes sharing one TreeIndex in all_paths: {len({l for l,_ in seen})}; scanned modules before/after each: {seen}"
@probe("31")
def _():
    m=load("tools/ci/prelude.py"); f=lambda t,i:m.waits_on(5,{"id":i,"title":t}); t=m.parse_title("x"); return int(f("no such title",9)),f"later unreadable title waited on {f('no such title',9)}; null same id {f('no such title',5)}; earlier {f('no such title',3)}"
@probe("32")
def _():
    m=load("tools/ci/ruleset_cutover.py"); rs={"name":"n","enforcement":"active","target":"branch","conditions":{},"bypass_actors":[],"rules":[{"type":m.RSC,"parameters":{"required_status_checks":[]}},{"type":"pull_request"}]}
    g=m.window_off(rs); return int(g["enforcement"]=="active"),f"enforcement {g['enforcement']!r}, rules {[r['type'] for r in g['rules']]}; the module docstring says 'enforcement and the pull_request rule stay on'"
@probe("33")
def _():
    m=load("tools/ci/selftest_scope.py"); d=ast.get_docstring(ast.parse(S("tools/ci/selftest_scope.py"))); kinds=re.findall(r"(?m)^\s{2}(\w+)\s+(?:tracked|repo|whether|the sha)",d); t=json.loads(S("tools/ci/selftest_closures.json"))
    st=t.get("steps",t); n=sum(1 for v in (st.values() if isinstance(st,dict) else st) if isinstance(v,dict) and v.get("git"))
    miss=[k for k in (*m.LIST_KINDS,*m.FLAG_KINDS) if k not in kinds]; return len(miss),f"documented kinds {kinds}; recorded but undocumented {miss}; table steps carrying a non-empty git list: {n}"
@probe("34")
def _():
    import textwrap; fn=next(n for n in ast.walk(ast.parse(S("tools/ci/sweep_selftest.py"))) if getattr(n,'name','')=="own_completion"); ns={}; exec(ast.unparse(fn),ns)
    class W:
        def __init__(s): s.posts=[];s.sleeps=[];s.v_id=0;s.k=0
        def sweep(s): s.k+=1; s.posts.append(f"sweep{s.k}"); return 0,""
    f,t=ns["own_completion"](W(),1,lambda w:None); s=S("tools/ci/sweep_selftest.py").split("\n"); use=[l.strip()[:150] for l in s if "own_completion(" in l and "def " not in l]
    return int("sweep1" in t),f"second element {t} (docstring: the second's posts); callers {use[:4]}"
@probe("35")
def _():
    m=load("tools/devices/gen_device_fixtures.py"); c=next(v for v in vars(m).values() if isinstance(v,(list,tuple)) and v and isinstance(v[0],dict) and any(d.get("hand_shaped") for d in v)); h=[d["name"] for d in c if d.get("platform")=="localtuya"]
    lp=[d["name"] for d in c if "localtuya" in d["name"]]; return int(len(h)!=3),f"localtuya-platform corpus devices {h}"
@probe("36")
def _():
    m=load("tools/merge/ledger_merge.py"); calls=[]; o=m._load_arm
    def la(rel):
        a=o(rel); st=a.self_test
        def w(*x,**k): r=st(*x,**k); calls.append((rel,r)); return r
        a.self_test=w; return a
    b=io.StringIO()
    with mock.patch.object(m,"_load_arm",la),contextlib.redirect_stdout(b): rc=m.self_test()
    arm=[l for l in b.getvalue().split("\n") if "register arm" in l]
    with mock.patch.object(m,"_load_arm",lambda r:types.SimpleNamespace(self_test=lambda:1)),contextlib.redirect_stdout(io.StringIO()) as b2: rc2=m.self_test()
    bad=[l for l in b2.getvalue().split("\n") if "register arm" in l]
    return int(not calls),f"d6_register.self_test ran {len(calls)} time(s) {calls} inside ledger_merge.self_test (rc {rc}); its line {arm}; planted failing arm: rc {rc2}, {bad}"
@probe("37")
def _():
    m=load("tools/replay/export.py"); labs=[v for k,v in vars(m).items() if k.endswith("LABEL") and isinstance(v,str)]; d=doc("tools/replay/export.py",None)
    hits=[l.strip() for l in S("tools/replay/export.py").split("\n") if re.search(r'f".*://\{',l)]
    return int("scheme://host/database" in d and not any("://" in x for x in labs)),f"labels {labs}; code formatting a scheme://host: {hits}"
@probe("38")
def _():
    s=S("tools/site/build_docs.mjs"); rule=s[s.index("md.renderer.rules.image ="):]; rule=rule[:rule.index("\n}")+2]
    raw=re.search(r"const RAW_EXTERNAL = (.*)",s)[1]
    js=("const errors=[],stats={badges:0};const path={posix:require('path').posix};const esc=x=>x;let CUR='README.md';const TREE=new Set();const md={renderer:{rules:{}}};"+rule+
        ";const t=s=>[{attrGet:()=>s,content:'alt'}];const o=md.renderer.rules.image(t('https://x.org/p.png'),0);const a=errors.length;md.renderer.rules.image(t('nope.png'),0);const R="+raw+
        ";console.log(JSON.stringify({third_party_errors:a,out:o,null_missing_local_errors:errors.length-a,raw_html_flagged:R.test('<img src=\"https://x.org/p.png\">')}))")
    r=subprocess.run(["node","-e",js],capture_output=True,text=True); j=json.loads(r.stdout) if r.returncode==0 else r.stderr[-300:]
    return (int(j["third_party_errors"]==0) if isinstance(j,dict) else -1),f"{j}"
@probe("40")
def _():
    n=0;o=[]
    for f,c,w in((seat+"prune_refs.py","# --keep-residue keeps the residue",["keep","residue"]),(seat+"resume_doc.py","# PR rows, pipe-safe.",["pr","row","pipe","safe"]),(seat+"resume_doc.py","# traps verbatim.",["traps","verbatim"])):
        L=S(f).split("\n"); i=next(i for i,l in enumerate(L) if l.strip()==c); nx=" ".join(L[i+1:i+5]).lower(); ok=all(x in nx for x in w); n+=ok; o.append((i+1,ok))
    return n,f"every word of the comment in the next four code lines: {o}"
@probe("41")
def _():
    m=load(seat+"record_row.py"); d=[s for n in ast.walk(ast.parse(S(seat+"record_row.py"))) if isinstance(n,ast.Constant) and isinstance(n.value,str) for s in re.findall(r"`(tools/[\w./-]+)`",n.value)]
    dead=[x for x in d if not (ROOT/x).exists()]; return len(dead),f"backticked tools/ paths in strings {sorted(set(d))}; missing {dead}"
@probe("42")
def _():
    o=[];n=0
    for f in("session_yield.py","gh_read.py"):
        t=ast.parse(S(seat+f)); fns=[]
        for d in ast.walk(t):
            if isinstance(d,ast.FunctionDef):
                for c in ast.walk(d):
                    if isinstance(c,ast.Call) and ast.unparse(c.func).startswith("subprocess."): fns.append((d.name,c.lineno,ast.unparse(c.args[0])[:50]))
        n+=bool(fns); o.append((f,sorted(set(fns),key=lambda x:x[1])[:5]))
    return n,str(o)
if __name__=="__main__":
    want=sys.argv[1:]
    for i,f in P:
        if want and i not in want: continue
        try: v,a=f()
        except Exception as e: v,a="BROKEN",repr(e); traceback.print_exc(limit=-2)
        print(f"RESULT D5-s6-{i} contradicted={v} :: {a}",flush=True)

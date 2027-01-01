"""V2 for D5-s8-04 .. -30: the verifier's own reading and own probes. Run from the baseline tree root:
  PYTHONPATH=tests/hastub python3 v2_comments.py
Metric (stricter than the finder's): comment units whose quoted words would give a reader a wrong belief about the code as it stands,
after every one of the 265 units was read whole beside the live code. WEAK lists, per file, the ordinals (order of text_ledger units among
the finder's false ones) that the verifier reads as loose wording, a dated record or an omission, and does not count.
Each PROBE re-derives a contradiction by executing or parsing the code, never with the finder's anchors. The null control of each probe is the
same test with the corrected value: it must not hold for the comment's own words."""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(v,"1")
import sys,re,json,ast,collections,math,time
from pathlib import Path
sys.path[:0]=["tests","tools/audit","custom_components"]
import text_ledger as TL
S=Path("dev/audit/rounds/round13/D5/s8"); F=[r["u"] for r in json.loads((S/"false.json").read_text())]
WEAK={"tests/card.mjs":[1,2,6,12,15,17],"tests/boost_drift_replay.py":[2],"tests/card_browser.mjs":[2,3,6],"tests/card_drift.mjs":[2],
 "tests/closure.py":[12,27],"tests/config_flow_steps.py":[11,12,13,23,26,30,37,45],"tests/debug_collect.py":[3],"tests/dom_stub.mjs":[1],
 "tests/dst_checks.py":[9],"tests/manual_plan.py":[2],"tests/mutation_table.py":[7,15],"tests/replay.py":[5],"tests/run.sh":[5],"tests/doc_claims.py":[3,6,12]}
T=lambda p:Path(p).read_text(errors="replace")
def code(p):   # comments and docstrings out, by the verifier's own pass
    t=T(p)
    if p.endswith(".py"):
        tr=ast.parse(t)
        for n in ast.walk(tr):
            b=getattr(n,"body",None)
            if isinstance(b,list) and b and isinstance(b[0],ast.Expr) and isinstance(getattr(b[0],"value",None),ast.Constant) and isinstance(b[0].value.value,str): b[0].value.value=""
        return ast.unparse(tr)
    c="#" if p.endswith((".sh",".yml")) else "//"
    return "\n".join(l for l in t.split("\n") if not l.lstrip().startswith((c,"*","/*")))
CARD="custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"; P="custom_components/heatpump_optimizer/"
card=code(CARD); wf="\n".join(code(str(p)) for p in Path(".github/workflows").glob("*.yml"))
def ret_arity(p,fn): return {len(n.value.elts) for f in ast.walk(ast.parse(T(p))) if isinstance(f,ast.FunctionDef) and f.name==fn for n in ast.walk(f) if isinstance(n,ast.Return) and isinstance(n.value,ast.Tuple)}
langs=re.findall(r"^  (\w\w): \{$",card[card.index("const STRINGS"):],re.M)
def closure_mod():
    import closure; return closure
import datetime as D
def dt_aware():
    from homeassistant.util import dt; return dt.now().tzinfo is not None
def snow():
    from zoneinfo import ZoneInfo; z=ZoneInfo("Europe/Stockholm"); u=D.timezone.utc
    return (D.datetime(2026,10,25,2,25,tzinfo=z,fold=1).astimezone(u)-D.datetime(2026,10,23,2,55,tzinfo=z).astimezone(u)).total_seconds()/86400
def house_kw():
    import contextlib,io
    with contextlib.redirect_stdout(io.StringIO()):
        import boost_drift_replay as b; return b.build_house().params.max_electrical_power,b.build_coord()._thermal_model.params.max_electrical_power
W=lambda d:(-6+3*math.sin(d/4*math.pi/2))
PROBES=[
 ("tests/card.mjs","MARGIN.left is 52, not the 92 two units state",lambda:int(re.search(r"MARGIN = \{[^}]*left: (\d+)",card)[1]),lambda v:v!=92),
 ("tests/card.mjs","languages shipped (six units say both/every over fewer)",lambda:sorted(set(langs)&{"en","sv","de","fi","nb","da"}),lambda v:len(v)>2),
 ("tests/card.mjs","named members absent from the card",lambda:[n for n in("_scaleDialogFont","_layoutBoxes","_onWhatIfInput","_runWhatIf") if not re.search(n+r"\(",card)],lambda v:len(v)==4),
 ("tests/config_flow_steps.py","option pages in the live registry (units say 29 and 25)",lambda:len(__import__("heatpump_optimizer.config_flow",fromlist=["x"])._OPTION_PAGES),lambda v:v not in(25,29)),
 ("tests/config_flow_steps.py","hasattr async_step_advanced on the options flow",lambda:hasattr(__import__("heatpump_optimizer.config_flow",fromlist=["x"]).HeatPumpOptimizerOptionsFlow,"async_step_advanced"),lambda v:not v),
 ("tests/closure.py","CODEOWNERS opened by the gate (inert_reads)",lambda:".github/CODEOWNERS" in json.loads(T("tests/closures.json"))["inert_reads"]["tests/entities.py"],bool),
 ("tests/closure.py","--out-dir optional for lane-plan",lambda:bool(re.search(r"lp\.add_argument\('--out-dir', required=True",code("tests/closure.py"))),bool),
 ("tests/closure.py","workflow files listed as gate files",lambda:[f for f in closure_mod().GATE_FILES if f.startswith(".github/workflows/")],lambda v:len(v)>1),
 ("tests/closure.py","inert_reads named in merge_fastpath.py's code",lambda:"inert_reads" in code("tools/audit/merge_fastpath.py"),lambda v:not v),
 ("tests/mutation_table.py","killed() on a green run over a green baseline",lambda:(lambda m:m.killed("tests/features.py",m.ScriptRun(0,0,1.0,"",""),m.ScriptRun(0,0,1.0,"","")))(__import__("mutation_table")),lambda v:v is False),
 ("tests/mutation_table.py","ScriptRun fields (unit lists 5)",lambda:len(__import__("mutation_table").ScriptRun._fields) if hasattr(__import__("mutation_table").ScriptRun,"_fields") else len(__import__("dataclasses").fields(__import__("mutation_table").ScriptRun)),lambda v:v!=5),
 ("tests/doc_claims.py","ECL110 registry defaults",lambda:[type(r.default).__name__ for r in __import__("heatpump_optimizer.config_flow",fromlist=["x"])._OPTION_FIELDS if "ecl110" in r.key and "topic" in r.key],lambda v:v and "str" not in v),
 ("tests/doc_claims.py","check arms main() calls (unit says nine)",lambda:len(set(re.findall(r"^    (check_\w+)\(",code("tests/doc_claims.py").split("def main()")[1],re.M))),lambda v:v>9),
 ("tests/replay.py","thread-local flags",lambda:("threading.local" in code("tests/replay.py"),"ContextVar(" in code("tests/replay.py")),lambda v:v==(False,True)),
 ("tests/run.sh","LANES run together",lambda:len(re.search(r'^LANES="([^"]+)"',T("tests/run.sh"),re.M)[1].split()),lambda v:v<4),
 ("tests/run.sh","suite scripts other than env_drift and stress that run git",lambda:[p.name for p in sorted(Path("tests").glob("[a-z]*.*")) if p.suffix in(".py",".mjs") and p.name not in("env_drift.py","stress.py") and re.search(r"""(\[|\()\s*["']git["']""",code(str(p)))],lambda v:len(v)>0),
 ("tests/dst_checks.py","true days of the '2.5 days' hold",snow,lambda v:abs(v-2.5)>.1),
 ("tests/dst_checks.py","minutes stepped (unit: minute by minute)",lambda:int(re.search(r"range\(0, 26 \* 60, (\d+)\)",code("tests/dst_checks.py"))[1]),lambda v:v!=1),
 ("tests/card_browser.mjs","imports beyond card, payload and itself",lambda:re.findall(r'from "(\./[^"]+)"',code("tests/card_browser.mjs")),bool),
 ("tests/card_rig.mjs","importers (unit: three)",lambda:[p.name for p in sorted(Path("tests").glob("[a-z]*.mjs")) if 'from "./card_rig.mjs"' in code(str(p))],lambda v:len(v)!=3),
 ("tests/manual_plan.py","stub clock aware",dt_aware,bool),
 ("tests/boost_drift_replay.py","house kW, model kW",house_kw,lambda v:v[0]!=v[1]),
 ("tests/boost_drift_replay.py","identical day pairs in 9 days",lambda:sum(abs(W(a)-W(b))<1e-9 for a in range(9) for b in range(a)),bool),
 ("tests/card_drift.mjs","underscore seams of the card the drivers call",lambda:sorted({n for n in re.findall(r"\bc\.(_\w+)\(",code("tests/card_drift.mjs")) if re.search(r"^  (?:async )?"+n+r"\(",card,re.M)}),bool),
 ("tests/coverage_ratchet.py","recorded numbers (unit: three)",lambda:sorted(k for k,v in json.loads(T("tests/coverage_budgets.json")).items() if isinstance(v,(int,float))),lambda v:len(v)!=3),
 ("tests/coverage_ratchet.py","ratchets without cap_problem",lambda:[f for f in("tests/ci_ratchet.py","tests/class_ratchet.py") if "cap_problem" not in code(f)],bool),
 ("tests/ci_ratchet.py","repository modules imported besides archscore",lambda:[m for m in("gh_read","unread") if re.search(r"^\s+import "+m+r"\b",code("tests/ci_ratchet.py"),re.M)],bool),
 ("tests/delivery_status.py","merged_at in code; delivery_status.py run by a workflow",lambda:("merged_at" in code("tests/delivery_status.py"),bool(re.search(r"python3? tests/delivery_status\.py",wf))),lambda v:v==(False,False)),
 ("tests/debug_collect.py","predicted_cost nullable",lambda:bool(re.search(r"_N = .*Domain\('real', null=True\)|_R, _Z, _N\) = .*null=True",code(P+"store_schema.py"))),bool),
 ("tests/cycle_lane.py","local import of time in optimizer.py",lambda:len(re.findall(r"^\s+(?:import time|from time )",code(P+"optimizer.py"),re.M)),lambda v:v==0),
 ("tests/rolling.py","coordinator cycles driven in a loop by tests/replay.py",lambda:len(re.findall(r"_async_update_data\(\)",code("tests/replay.py"))),bool),
 ("tests/dom_stub.mjs","delegated listener reading ev.target in the card",lambda:len(re.findall(r"ev\.target",card)),bool),
 ("tests/case_select.py","workflow lines naming case_select or --cases",lambda:len(re.findall(r"case_select|--cases",wf)),lambda v:v==0),
 ("tests/deployment_shape.py","quality_scale.yaml is_inert",lambda:closure_mod().is_inert(P+"quality_scale.yaml"),lambda v:not v),
 ("tests/features_cycle.py","first section",lambda:re.search(r"R\.section\(['\"]([^'\"]+)",code("tests/features_cycle.py"))[1],lambda v:"D1-s1-02" not in v),
 ("tests/backtest.py","a published realised saving",lambda:"class MonthlySavingsSensor" in code(P+"sensor.py"),bool),
 ("tests/block_duty.py","optimize calls",lambda:len(re.findall(r"\.optimize\(",code("tests/block_duty.py"))),bool),
 ("tests/md_tables.mjs","the copy said to be absent",lambda:Path("dev/audit/rounds/round9/D5/s1/md_tables.mjs").exists(),bool),
 ("tests/comment_ratchet.py","tuple lengths measure() returns (unit: 3)",lambda:ret_arity("tests/comment_ratchet.py","measure"),lambda v:v!={3}),
]
n=collections.Counter(u.split("#")[0] for u in F); tot=0; ok=collections.Counter(); al=collections.Counter()
for f,what,fn,test in PROBES:
    try: v=fn(); h=bool(test(v))
    except Exception as e: v=repr(e)[:160]; h=False
    ok[f]+=h; al[f]+=1; print("PROBE","HOLDS" if h else "FAILS",f,"|",what,"|",str(v)[:230])
for f in sorted(n):
    s=n[f]-len(WEAK.get(f,[])); tot+=s; print(f"RESULT v2_false[{f}]={s} of {n[f]}; probes {ok[f]}/{al[f]}")
print(f"RESULT v2_false_total={tot} of {sum(n.values())}")
# C5, own splitter: markers and markup stripped, blank lines and list bullets end a sentence, as do . ! ? : followed by a space and a capital/backtick
def sents(t):
    t="\n".join(re.sub(r"^\s*(//+|#+:?|/\*+|\*/|\*)\s?","",l) for l in t.split("\n"))
    for para in re.split(r"\n\s*\n|\n(?=\s*(?:[-*]|\d+[.)])\s)",t):
        for s in re.split(r"(?<=[.!?])[\"')`*]*\s+(?=[\"'(`*]*[A-Z0-9`])"," ".join(para.split())): yield s
for lim in (40,45,60):
    c=collections.Counter()
    for f in (S/"cells.txt").read_text().split(): 
        for u in TL.units_of(f,T(f),"D5"): c[f]+=any(len([w for w in s.split() if re.search(r"\w",w)])>lim for s in sents(u[3]))
    print(f"RESULT c5_over_{lim}={sum(c.values())} units in {sum(v>0 for v in c.values())} files", dict(c.most_common(4)))
print(f"RESULT load1={os.getloadavg()[0]:.2f} thread_factor={time.process_time()/max(time.thread_time(),1e-9):.3f}")

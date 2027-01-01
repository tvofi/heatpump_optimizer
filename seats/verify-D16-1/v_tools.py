"""D16-s1-04, -05, -78. Own metrics. Run: PYTHONPATH=tests/hastub python3 $HOME/verify-D16-1/v_tools.py
04: a ledger row per state, graded by product_reads' own read: simulated through token_holds over the pass states a REAL recorded run produced (not a synthetic product), cells per state token.
05: inside a run under launch(), which HOLD_MODULES carry the recorder (their log_held is not log_latch's own function).
78: a REAL edit of a temp copy of enumerate.py (ai_task excluded through the module constant) re-run; and product_reads on a one-row ledger for the unlisted-writer line."""
from vlib import *
import json, shutil, subprocess, pathlib, collections
sys.path.insert(0,"tools/audit"); import product_reads as PR
tmp=pathlib.Path(tempfile.mkdtemp()); cells=PR.universe(".","d16-writes",cells=True); states=collections.Counter(x.rsplit("| ",1)[1].strip() for x in cells)
kinds=collections.Counter(x.split(" ")[0] for x in cells); out("04_universe",len(cells),f"{dict(kinds)} /14 states")
never=collections.Counter()
for tok in states:
    for kind in("write","hold"):
        ans={PR.token_holds(tok,dict(duty=d,plan=p,k=kk,plan_state=s,setpoint=None,ordinal=o),({"unavailable":u} if kind=="write" else None)) for d in("off","observe","control") for p in(True,False) for kk in(2,None) for s in(*PR.PLAN_STATES,None) for o in(0,1) for u in((True,False) if kind=="write" else (None,))}
        if True not in ans: never[(tok,kind)]=sum(x.startswith(kind) and x.endswith("| "+tok) for x in cells)
out("04_never_true",sum(never.values()),str(dict(never)))
probe=tmp/"probe.py"; res=tmp/"mods.json"
probe.write_text(f"""import sys, json, importlib
from heatpump_optimizer import log_latch, coordinator
pass
M={PR.HOLD_MODULES!r}
o={{}}
for m in M:
    mod=importlib.import_module('heatpump_optimizer.'+m); f=getattr(mod,'log_held',None)
    o[m]=None if f is None else f is not log_latch.log_held and f.__code__.co_filename.endswith('product_reads.py') or (m!='log_latch' and f is not None and 'product_reads' in f.__code__.co_filename)
json.dump(o,open({str(res)!r},'w')); print('OK probe')
""")
def probe_run(pr):
    res.unlink(missing_ok=True)
    try: pr.run_script(".",str(probe),pr.defaults_of("."))
    except BaseException as e: print("probe:",repr(e)[-900:])
    return json.loads(res.read_text()) if res.exists() else None
out("05_recorder_installed",probe_run(PR),"by module")
rows=lambda d: subprocess.run([sys.executable,"-I",str(d/"enumerate.py"),"d16-writes","--repo","."],capture_output=True,text=True)
d=tmp/"audit"; shutil.copytree("tools/audit",d); b=rows(pathlib.Path("tools/audit")); base=[l for l in b.stdout.splitlines() if l.startswith(("write ","hold "))]
s=(d/"enumerate.py").read_text(); a='dom = arg.value if isinstance(arg, ast.Constant) and isinstance(arg.value, str) else "?"'; assert s.count(a)==1 and s.count('READ_ONLY_DOMAINS = ("weather",)')==1
s=s.replace(a,a+"\n                if isinstance(arg, ast.Name): dom = next((x.value.value for x in tree.body if isinstance(x,(ast.Assign,ast.AnnAssign)) and isinstance(x.value,ast.Constant) and arg.id in ast.unparse(x).split('=')[0]), '?')").replace('READ_ONLY_DOMAINS = ("weather",)','READ_ONLY_DOMAINS = ("weather","ai_task")'); (d/"enumerate.py").write_text(s)
e=rows(d); new=[l for l in e.stdout.splitlines() if l.startswith(("write ","hold "))]; out("78_lines_before/after_real_edit",(len(base),len(new)),f"removed {sorted(set(base)-set(new))} {b.stderr[-200:]}{e.stderr[-200:]}")
print("\n".join(l for l in base if l.startswith("write")))
if "--ledger" not in sys.argv: foot(); sys.exit()   # --ledger adds the one-minute product_reads read
L=tmp/"l.tsv"; L.write_text(open("dev/audit/rounds/round13/D16/s1-twin/operation.tsv").read())
r=subprocess.run([sys.executable,"-I","tools/audit/product_reads.py","operation","--ledger",str(L),"--repo",".","--jobs","3"],capture_output=True,text=True); print("exit",r.returncode); print("\n".join(l[:200] for l in (r.stdout+r.stderr).splitlines() if "unlisted" in l or "RESULT" in l or "REFUSE" in l)); v=collections.Counter(l.split("\t")[1][:45] for l in r.stdout.splitlines() if "\t" in l and "|" in l); print(v.most_common(8))
foot()

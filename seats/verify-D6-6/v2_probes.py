#!/usr/bin/env python3
"""V2 executed probes of single documentation claims (my own, not the finder's commands).
run: cd <tree>; PYTHONPATH=tests/hastub python3 v2_probes.py ; each line names the finding it serves."""
import os,sys,subprocess,re,json,tempfile,shutil,glob
sys.dont_write_bytecode=True
def sh(c,**k):
    p=subprocess.run(["bash","-c",c],capture_output=True,text=True,**k); return (p.stdout+p.stderr).strip()
def show(n,v): print(f"RESULT {n}: {v}",flush=True)
# 06/08: does any reader of the FULL plan print a count?
sys.path[:0]=["tests","tools/audit/seat","tools/pr","tools/audit","tools/policy"]
show("06,08 FULL arm count text",sh("sed -n '3425,3455p' tests/closure.py; grep -n 'script(s)\\|MODE: FULL\\|0 selected' tests/run.sh"))
show("07 headings",sh("grep -n '^## \\|Architecture score' .github/PULL_REQUEST_TEMPLATE.md; grep -rn 'Architecture score' tools/policy/budget_raise_gate.py | head -5"))
show("16 paths",sh("sed -n 1,16p dev/governance/rules/ratchet-budgets.md"))
show("18 first_owed_red users",sh("grep -rln 'first_owed_red' --include=* . | head"))
show("18 stamp hold in record beat",sh("sed -n '1440,1500p' .github/workflows/nightly.yml | grep -n -i 'stamp'"))
show("19 table head",sh("sed -n '58,72p;97,99p' docs/setup.md | cut -c1-420"))
show("06 worktree root",sh("sed -n '140,152p' .claude/workflows/web-fragments.md"))
# 15: a planned carry that never landed: lint of the unedited tree
show("15 brief_lint on a tree where the edit matched nothing",sh("node tools/policy/brief_lint.mjs 2>&1 | tail -2; echo rc=$?")[-300:])
# 33: depgraph with an equal graph and an unread alerts read
import depgraph,inspect
from pathlib import Path
try:
    tree=depgraph.tree_pins(Path(".")); depgraph.sbom_pins=lambda s:tree
    show("33 check(alerts=None)",depgraph.check({},None,Path(".")))
except Exception as e: show("33 err",repr(e))
# 35: the shipped jq over a red then a newer green of one name
src=open("tools/audit/seat/failure_logs.sh").read(); m=re.search(r"--jq '\n(.*?)'",src,re.S)
if m:
    d={"check_runs":[dict(name="a",status="completed",conclusion="failure",started_at="2026-01-01T00:00:00Z",details_url="u",id=1),dict(name="a",status="completed",conclusion="success",started_at="2026-01-02T00:00:00Z",details_url="u",id=2)]}
    p=subprocess.run(["jq","-c",m[1]],input=json.dumps(d),capture_output=True,text=True); show("35 red-then-green still listed",(p.stdout+p.stderr)[:300])
# 55: recorded_at check in a git-less copy
t=tempfile.mkdtemp(); os.makedirs(t+"/tests"); [shutil.copy(f,t+"/tests") for f in glob.glob("tests/*.py")+["tests/structure_budgets.json"]]
show("55 git-less recorded_at_unreachable",sh(f"cd {t} && GIT_CEILING_DIRECTORIES={t} python3 -c \"import sys;sys.path.insert(0,'tests');import structure as s,json,inspect;f=s.recorded_at_unreachable;print(inspect.signature(f));b=json.load(open('tests/structure_budgets.json'));print('returns',f(b['recorded_at']) if inspect.signature(f).parameters else f())\"")[-500:]); shutil.rmtree(t)
# 42, 56-77 simple facts
import finder_overlap,loop_ledger
show("36 mutants",len(finder_overlap.MUTANTS))
# 43: dead anchors of the five mutant harnesses, by importing nothing: count of each old span in its target
import ast
for h in ("r10_train_rejoin_no_recarry","r10_train_overlap_grade_p2","r10_train_overlap_grade_p4","r10_hotfix_train_policy_mandate","r10_train_upgrade"):
    s=ast.parse(open(f"dev/audit/harnesses/{h}_mutants.py").read()); T="".join(open(f).read() for f in ("tools/audit/seat/merge_train.py","tools/audit/seat/queue_pre_flight.py"))
    L=[n for n in s.body if isinstance(n,ast.Assign) and getattr(n.targets[0],"id","")=="MUTANTS"][0].value.elts; dead=[]
    for e in L:
        strs=[ast.literal_eval(x) for x in e.elts[1:] if isinstance(x,(ast.Constant,ast.JoinedStr,ast.BinOp))]
        strs=[x for x in strs if isinstance(x,str) and not x.endswith(".py")]
        if strs and not any(x and x in T for x in strs): dead.append(e.elts[0].value)
    show(f"43 {h}",f"{len(dead)} of {len(L)} mutants have no text left in the target: {dead}")

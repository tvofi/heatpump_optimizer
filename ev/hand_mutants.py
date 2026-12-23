"""Reviewer's hand mutants, each in its own detached worktree at the head. usage: hand_mutants.py <repo> <head> <scratch>"""
import subprocess, sys, concurrent.futures as cf
from pathlib import Path
R, H, S = sys.argv[1:4]
PW="tools/audit/seat/proof_watch.py"; BR="tools/policy/budget_raise_gate.py"; CO="tools/policy/counts.mjs"; PL="tools/policy/policy_lint.mjs"
M=[("proof_watch_type_guard",PW,"""          and (c.get("user") or {}).get("type") == "Bot"\n""","",["python3",PW,"--self-test"]),
("proof_watch_id_guard",PW,"""          and (c.get("user") or {}).get("id") == vid\n""","",["python3",PW,"--self-test"]),
("proof_watch_oldest",PW,"return max(vs, key=","return min(vs, key=",["python3",PW,"--self-test"]),
("mandate_declared_guard",BR,"    if AGENT_DECLARED.search(rest):","    if False:",["python3",BR,"--self-test"]),
("counts_unrecorded_live",CO,"if (!recObjs || !recObjs[id]) {","if (!recObjs || !recObjs[id]) { continue",["node",PL]),
("counts_deleted_live",CO,"if (id in liveObjs) continue","continue",["node",PL]),
("null_unmutated_proof",PW,"","",["python3",PW,"--self-test"]),("null_unmutated_mandate",BR,"","",["python3",BR,"--self-test"])]
import os
def one(m):
    n,f,a,b,cmd=m; w=f"{S}/{n}"
    subprocess.run(["git","-C",R,"worktree","add","-q","--detach",w,H],check=True)
    try:
        p=Path(w)/f; s=p.read_text(); assert a=="" or s.count(a)==1,(n,s.count(a))
        if a: p.write_text(s.replace(a,b))
        r=subprocess.run(cmd,cwd=w,capture_output=True,text=True,timeout=220,env={**os.environ,"PYTHONPATH":"tests/hastub"})
        o=r.stdout+r.stderr
        k=[l for l in o.splitlines() if "VACUOUS" in l or "FAIL" in l or "failed" in l]
        return f"{n}: exit {r.returncode} | {(k[0] if k else o.strip().splitlines()[-1])[:170]}"
    finally: subprocess.run(["git","-C",R,"worktree","remove","--force",w])
with cf.ThreadPoolExecutor(4) as x:
    for l in x.map(one,M): print(l,flush=True)

"""Follow-up of v2_prepr_union.py: in the one section the union turns red (4771-4990), each free site alone, then all but the culprits' pairs.
Run from $HOME/audit-r13-D11-s7:  python3 v2_prepr_single.py      Metric: free sites that alone turn the section red. Null: the unedited section."""
import sys, concurrent.futures as cf, subprocess, shutil
H = "dev/audit/rounds/round13/D11/s7"; sys.path.insert(0, H); sys.argv = ["x"]
import prepr_sections as Q
free = {l.split("\t")[0] for l in open(H + "/prepr_sites.tsv") if l.split("\t")[2] in ("survived", "no-row")}
S = [s for s in Q.S if f"{Q.P}:{s[0]}:{s[1]}" in free]; SEC = (4771, 4990); made = [Q.tree() for _ in range(6)]; [Q.T.put(t) for t in made]
red = lambda sites: bool(Q.run(Q.edit(sites) if sites else Q.SRC, SEC)[0])
try:
    with cf.ThreadPoolExecutor(6) as ex:
        print("null red:", red([]), flush=True); r = list(ex.map(lambda s: red([s]), S)); print("red alone:", [(s[0], s[4]) for s, x in zip(S, r) if x], flush=True)
        r = list(ex.map(lambda s: red([x for x in S if x != s]), S)); print("green when left out of the union:", [(s[0], s[4], Q.L[s[0]-1].strip()[:110]) for s, x in zip(S, r) if not x], flush=True)
finally:
    for t in made: subprocess.run(["git", "worktree", "remove", "--force", t + "/t"]); shutil.rmtree(t, ignore_errors=True)

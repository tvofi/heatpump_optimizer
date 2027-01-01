"""D11-s5-01/-02, V1: the finder's refusal_mutants.py re-run live over 17 fast instruments (LIVE.tsv) against its recorded rows, site by site,
with classes.py's exit/read survivors on those instruments. Run from the s5 worktree root: python3 ~/verify-D11-2/v_live_vs_table.py LIVE.tsv"""
import sys, re, subprocess
H = "dev/audit/rounds/round13/D11/s5/"
def rd(p): return {(r[0], r[1]): r[2] for r in (l.rstrip("\n").split("\t") for l in open(p)) if r[1] != "CONTROL"}
T = {}; [T.update(rd(H + f)) for f in ("mutants.tsv", "mutants_pr.tsv", "mutants_np.tsv")]
L = rd(sys.argv[1]); both = [k for k in L if k in T]; d = [(k, L[k], T[k]) for k in both if L[k] != T[k]]
print("DIFF", d); print(f"RESULT live_sites={len(L)}\nRESULT in_table={len(both)}\nRESULT disagree={len(d)}")
S = {(f"tools/audit/seat/{a}", int(n)): c for c, a, ns in re.findall(r"^  (exit|read)\t(\S+)\t\d+ of \d+\t(.*)$", subprocess.run([sys.executable, H + "classes.py", "-v"], capture_output=True, text=True).stdout, re.M) for n in ns.split(",") if n}
F = {f for f, _ in L}; surv = {(f, int(k.split(":")[0])) for (f, k), v in L.items() if v == "SURVIVED"}
for c in ("exit", "read"):
    w = {k for k, v in S.items() if v == c and k[0] in F}; print(f"RESULT {c}_survivors_recorded={len(w)} reproduced_live={len(w & surv)}")

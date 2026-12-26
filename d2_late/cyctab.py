"""cyctab.py OUT MAIN OTHER: disinfections completed (59.5 C reached; the steps held are summed beside it) and when, variant by variant; the null is MAIN's own spread."""
import json, sys
out, a, b = sys.argv[1:4]
A, B = ({(r["row"], r["v"]): r for r in map(json.loads, open(f"{out}/{t}.jsonl"))} for t in (a, b))
done = lambda r: r["hold"] >= 1
for t, X in ((a, A), (b, B)):
    ok = [r for r in X.values() if done(r)]
    print(f"### {t}: {len(ok)} of {len(X)} completed; mean step {sum(r['first'] for r in ok) / max(len(ok), 1):.2f}; steps held {sum(r['hold'] for r in ok)}; bill {sum(r['bill'] for r in X.values()):.2f} missed {sum(r['missed'] for r in X.values()):.2f} over {sum(r['over'] for r in X.values()):.2f} under {sum(r['under'] for r in X.values()):.2f} cpu {sum(r['cpu'] for r in X.values()):.0f}")
print("lost:", [k for k in A if done(A[k]) and not done(B[k])] or "none", "| gained:", [k for k in A if done(B[k]) and not done(A[k])] or "none")
for row in dict.fromkeys(k[0] for k in A):
    x, y = [[X[k] for k in X if k[0] == row] for X in (A, B)]
    p, q = [[r["first"] for r in z if done(r)] for z in (x, y)]
    if p and (not q or max(q) > max(p) or min(q) < min(p)) or q and not p:
        print(f"   {row} | step {p} -> {q} | bill {[r['bill'] for r in x]} -> {[r['bill'] for r in y]} | missed {[r['missed'] for r in x]} -> {[r['missed'] for r in y]}")

"""Tables from the captures. Run from the head worktree: python3 analyze.py CAPDIR."""
import json, os, sys
root = os.getcwd()
sys.path[:0] = [root + "/tests", root + "/tests/hastub", root + "/custom_components"]
import env_drift as ed, golden

cap = sys.argv[1]
K = ("SkylakeX", "Haswell")
P = {(k, t): json.load(open(f"{cap}/{k}-{t}.json")) for k in K for t in ("main", "head", "head2", "main2")}
may = ed._may_drift(root)

def diffs(a, b, name):
    out = []
    ed._diff_leaves(a, b, name, out)
    return out

print("## Null control (same tree, same kernel, captured twice): fixtures differing / leaves\n")
for k in K:
    for t in ("main", "head"):
        d = {n: len(diffs(P[k, t][n], P[k, t + "2"][n], n)) for n in P[k, t]}
        bad = {n: v for n, v in d.items() if v}
        print(f"- {k} {t}: {len(d)} fixtures, {len(bad)} differ {bad or ''}")

moved = {}
for k in K:
    m, h = P[k, "main"], P[k, "head"]
    moved[k] = {n: len(diffs(m.get(n), h.get(n), n)) for n in sorted(set(m) | set(h))}
    moved[k] = {n: v for n, v in moved[k].items() if v}
print("\n## main -> head, leaves moved per fixture per kernel\n\n| fixture | SkylakeX | Haswell | may-drift |\n|---|---|---|---|")
for n in sorted(set(moved["SkylakeX"]) | set(moved["Haswell"])):
    print(f"| {n} | {moved['SkylakeX'].get(n, 0)} | {moved['Haswell'].get(n, 0)} | {'yes' if n in may else ''} |")
print("\n## same tree across kernels (SkylakeX vs Haswell), leaves\n")
for t in ("main", "head"):
    d = {n: len(diffs(P[K[0], t][n], P[K[1], t][n], n)) for n in P[K[0], t]}
    print(f"- {t}: " + ", ".join(f"{n} {v}" for n, v in d.items() if v))

one = set(moved["SkylakeX"]) ^ set(moved["Haswell"])
targets = sorted(one | {"valve_storage_low_target"})
FIELDS = ("predicted_cost", "deferred_energy_cost", "predicted_savings", "savings_percentage", "baseline_cost", "compressor_starts")

def comfort(name, p):
    spec = golden.SCENARIOS.get(name)
    if spec is None or "lower_temp_trajectory" not in p:
        return None
    lo = golden.make(**spec)["optimizer"].config.min_temp
    if name in golden.MARGIN_SCENARIOS:
        lo = max(lo, 18.5)
    zones = [p[z] for z in ("upper_temp_trajectory", "lower_temp_trajectory") if p.get(z)] or [p["room_temp_trajectory"]]
    low = min(min(z) for z in zones)
    dh = sum(max(0.0, lo - x) for z in zones for x in z) * 0.25
    return lo, low, dh

print("\n## values: fixtures moving on one kernel only, plus valve_storage_low_target\n")
for n in targets:
    print(f"\n### {n}\n\n| field | SkylakeX main | SkylakeX head | Haswell main | Haswell head |\n|---|---|---|---|---|")
    cols = [P[k, t].get(n, {}) for k in K for t in ("main", "head")]
    for f in FIELDS:
        print(f"| {f} | " + " | ".join(str(c.get(f, "-")) for c in cols) + " |")
    cm = [comfort(n, c) for c in cols]
    for i, lab in enumerate(("minimum used (C)", "lowest room temp (C)", "degree hours under minimum")):
        print(f"| {lab} | " + " | ".join("-" if c is None else f"{c[i]:.4f}" for c in cm) + " |")
    if all("predicted_cost" in c for c in cols):
        tot = [c["predicted_cost"] + c["deferred_energy_cost"] for c in cols]
        print("| predicted_cost + deferred_energy_cost | " + " | ".join(f"{x:.6f}" for x in tot) + " |")
        for k, (a, b) in zip(K, ((0, 1), (2, 3))):
            pct = 100 * (tot[b] - tot[a]) / abs(tot[a]) if tot[a] else float("nan")
            print(f"\n{k}: head vs main cost sum {tot[b]-tot[a]:+.6f} ({pct:+.4f} %)")

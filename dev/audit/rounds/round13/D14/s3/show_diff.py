"""D14-s3: prints the first differing values of one variant against its base (reads rv/*.pkl written by replay_variants.py).
Metric: per differing series, number of differing cycles and the largest numeric difference. Command: python3 .../show_diff.py ins:nan [n]
Hooks and perturbation: those of replay_variants.py. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; counts."""
import sys, pickle, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import replay_variants as r
n = sys.argv[1]; b, d = (pickle.load(open(r.OUTD / f"{x}.pkl", "rb")) for x in (n.split(":")[0] + ":base", n))
B, D = r.series(b), r.series(d)
for k in r.diff(b, d)[:int(sys.argv[2]) if len(sys.argv) > 2 else 40]:
    x, y = B.get(k, {}), D.get(k, {}); w = [i for i in sorted(x.keys() | y.keys()) if not r.near(x.get(i), y.get(i))]
    try: m = max(abs(float(x[i]) - float(y[i])) for i in w)
    except Exception: m = None
    s, t = str(x.get(w[0])), str(y.get(w[0])); j = next((q for q, (a, c) in enumerate(zip(s, t)) if a != c), 0); j = max(0, j - 30)
    print(f"{k.replace('heat_pump_optimizer_', '')} cycles={len(w)} first={w[0]} max={m} | {s[j:j+90]} -> {t[j:j+90]}")
for w in {(x[1], x[3][:120]) for x in d["warn"]}: print("WARN", w, sum(1 for x in d["warn"] if x[3][:120] == w[1]))

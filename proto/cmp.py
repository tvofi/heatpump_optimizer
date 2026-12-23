"""cmp.py <dir> <base> <variant ...>: rows of start_trim.py beside <base>'s."""
import json, sys
def L(v): return {r["label"]: r for r in (json.loads(x) for x in open(f"{sys.argv[1]}/{v}.jsonl") if x[0] == "{")}
base = L(sys.argv[2])
for v in sys.argv[2:]:
    rows, tot = L(v), 0
    print("==", v)
    for k, r in rows.items():
        b = base[k]
        d = max(abs(p - q) for p, q in zip(r["space"] + r["dhw"], b["space"] + b["dhw"]))
        tot += r["steps"]
        print(f'{k:28} steps {r["steps"]:8} x{r["steps"] / b["steps"]:.3f} evals {r["evals"]:4} obj {r["objective"]:.6f} ({r["objective"] - b["objective"]:+.6f}) plan {d:.4f} slab {r["slab"]:.1f} {r["note"]}')
    print("   total", tot)

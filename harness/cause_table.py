"""cause_table.py <dir>: the three arms on both kernels, and how many top-level keys differ from the head."""
import json, sys
for k in ("SkylakeX", "Haswell"):
    d = {a: json.load(open(f"{sys.argv[1]}/{a}-{k}.json")) for a in ("main", "main_noanchor", "head")}
    for a, v in d.items():
        print(k, a, "sum %.6f" % (v["predicted_cost"] + v["deferred_energy_cost"]), {x: v[x] for x in ("predicted_cost", "deferred_energy_cost", "predicted_savings", "compressor_starts", "baseline_cost")},
              "keys differing from head:", sum(v[x] != d["head"][x] for x in v))

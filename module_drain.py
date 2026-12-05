#!/usr/bin/env python3
"""Local overlay (mut-pindown, 2026-12-05): `mutation_table.py --drain` over ONE module's unpinned stock.

`--drain` draws by seed over the whole package and has no module filter, so a per-module batch
filters `unpinned_sites` to the module and sets --max to its whole stock. Everything else is the
tree's own code at the checkout's HEAD: drivers from the closures that reach the module, baselines,
null control, kill rule and write_drain. Proposal: P-R11-MUTPIN-DRAIN-MODULE in R11-PROPOSALS.md.
usage: module_drain.py <checkout> <module-relpath> <out_dir> <jobs> [<chunk_size> <chunk_index>]
       module_drain.py <checkout> <module-relpath> --count      prints the module's unpinned stock
With a chunk, only that slice of the module's unpinned sites is drained. The sites are sorted, so
every invocation at one checkout cuts the same slices. A cloud session's background command dies at
2 h and a large module's drain runs longer (12-05: b02 b03 b04 b05 b07 b08a b10 b12 killed mid-drain),
so box_step.sh drains one chunk per command. Proposal: P-R11-MUTPIN-CHUNKED-DRAIN.
"""
import json
import os
import sys

root, module = sys.argv[1:3]
count_only = len(sys.argv) > 3 and sys.argv[3] in ("--count",)
if not count_only:
    out, jobs = sys.argv[3:5]
chunk = (int(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 6 else None
modules = set(module.split(","))  # a batch: modules sharing one driver set, so baselines are paid once
os.chdir(root)
sys.path.insert(0, os.path.join(root, "tests"))
import mutation_table as m  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import neutral_null  # noqa: E402  the overlay's null control (P-R11-NULL-CONTROL-PROSE)

neutral_null.install(m)

_orig = m.unpinned_sites


def _all(budgets, sites):
    return sorted((s for s in _orig(budgets, sites) if s["file"] in modules),
                  key=lambda s: json.dumps(s, sort_keys=True, default=str))


def _only(budgets, sites):
    mine = _all(budgets, sites)
    if chunk is None:
        return mine
    size, k = chunk
    return mine[k * size:(k + 1) * size]


if count_only:
    print(len(_all(m.load_budgets(), m.inventory())))
    sys.exit(0)

n = len(_only(m.load_budgets(), m.inventory()))
print(f"MODULE DRAIN {module} chunk={chunk}: {n} unpinned site(s)", flush=True)
if n == 0:
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "status"), "w") as fh:
        fh.write("skip-nothing-drivable\n")
    sys.exit(0)
m.unpinned_sites = _only
# pool_seconds.json sits beside the module dir (box_run) or beside the chunks dir (box_step)
pool = os.path.join(os.path.dirname(out.rstrip("/")), "pool_seconds.json")
sys.exit(m.main(["--scope", "full", "--drain", out, "--max", str(n), "--jobs", jobs,
                 "--seed", "20261205", "--pool-seconds", pool]))

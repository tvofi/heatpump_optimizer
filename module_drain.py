#!/usr/bin/env python3
"""Local overlay (mut-pindown, 2026-12-05): `mutation_table.py --drain` over ONE module's unpinned stock.

`--drain` draws by seed over the whole package and has no module filter, so a per-module batch
filters `unpinned_sites` to the module and sets --max to its whole stock. Everything else is the
tree's own code at the checkout's HEAD: drivers from the closures that reach the module, baselines,
null control, kill rule and write_drain. Proposal: P-R11-MUTPIN-DRAIN-MODULE in R11-PROPOSALS.md.
usage: module_drain.py <checkout> <module-relpath> <out_dir> <jobs>
"""
import os
import sys

root, module, out, jobs = sys.argv[1:5]
modules = set(module.split(","))  # a batch: modules sharing one driver set, so baselines are paid once
os.chdir(root)
sys.path.insert(0, os.path.join(root, "tests"))
import mutation_table as m  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import neutral_null  # noqa: E402  the overlay's null control (P-R11-NULL-CONTROL-PROSE)

neutral_null.install(m)

_orig = m.unpinned_sites


def _only(budgets, sites):
    return [s for s in _orig(budgets, sites) if s["file"] in modules]


n = len(_only(m.load_budgets(), m.inventory()))
print(f"MODULE DRAIN {module}: {n} unpinned site(s)", flush=True)
if n == 0:
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "status"), "w") as fh:
        fh.write("skip-nothing-drivable\n")
    sys.exit(0)
m.unpinned_sites = _only
sys.exit(m.main(["--scope", "full", "--drain", out, "--max", str(n), "--jobs", jobs,
                 "--seed", "20261205",
                 "--pool-seconds", os.path.join(os.path.dirname(out.rstrip("/")), "pool_seconds.json")]))

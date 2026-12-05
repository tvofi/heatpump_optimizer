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
import slice_ckpt  # noqa: E402  per-mutant checkpoint + time slice (kit 2026-12-06)
import subprocess  # noqa: E402
import shutil  # noqa: E402

_head = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
_st = slice_ckpt.install(m, os.environ.get("MUTPIN_CKPT"), _head, float(os.environ.get("MUTPIN_SLICE_END") or 0))
print(f"CKPT {os.environ.get('MUTPIN_CKPT')}: {len(_st.done)} recorded driver run(s) at {_head[:10]}", flush=True)
_rc = m.main(["--scope", "full", "--drain", out, "--max", str(n), "--jobs", jobs,
                 "--seed", "20261205",
                 "--pool-seconds", os.path.join(os.path.dirname(out.rstrip("/")), "pool_seconds.json")])
print(f"SLICE replayed={_st.replayed} fresh={_st.fresh} sliced={_st.sliced}", flush=True)
if _st.sliced:
    # a partial measurement is not a module result: drop it, keep only the checkpoint, and say so
    shutil.rmtree(out, ignore_errors=True)
    print("SLICE-END: time slice reached; checkpoint kept, module unreported -- re-fire resumes", flush=True)
    sys.exit(75)
sys.exit(_rc)

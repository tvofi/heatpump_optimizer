"""Apply an M7 prototype patch to a temp copy of the package and print one archscore metric before/after.

    PYTHONPATH=tests/hastub python3 harnesses/m7_patch_metric.py harnesses/<name>.patch <metric>

metric: params_over_10 | private_cross_module | layer_violations | shared_inplace_writes
Run from the tree root. Nothing in the tree is modified."""
import shutil, subprocess, sys, tempfile
from pathlib import Path
ROOT = Path.cwd()
sys.path.insert(0, str(ROOT))
from tools.audit.archscore import counters as K
from tools.audit.archscore.metrics import common as C, footprint, layering, shared_inplace_writes

def measure(tree: Path, metric: str):
    with tempfile.TemporaryDirectory() as tmp:
        flat = Path(tmp); K.flatten(tree, flat, inline=True)
        try:
            if metric == "params_over_10":
                pkg = C.load(str(flat))
                sites = footprint.params_over_10_sites({m.name: m.tree for m in pkg.mods.values() if "." not in m.name})
                return len(sites), sites
            if metric in ("private_cross_module", "layer_violations"):
                v = layering.measure(flat)
                return v[metric], v["details"]["crossings" if metric == "private_cross_module" else "violations"]
            if metric == "shared_inplace_writes":
                v = shared_inplace_writes.measure(flat)
                return v["value"], v["details"]["sites"] + v["details"]["borrow_restore"]
        finally:
            C.reset_caches()
    raise SystemExit(f"unknown metric {metric}")

patch, metric = Path(sys.argv[1]).resolve(), sys.argv[2]
with tempfile.TemporaryDirectory() as tmp:
    copy = Path(tmp) / "t"
    shutil.copytree(ROOT / "custom_components", copy / "custom_components", ignore=shutil.ignore_patterns("__pycache__"))
    before = measure(copy, metric)
    subprocess.run(["git", "apply", "--include=custom_components/*", str(patch)], cwd=copy, check=True)
    after = measure(copy, metric)
print(f"before: {metric}={before[0]}")
print(f"after:  {metric}={after[0]}")
print("gone:", sorted(set(before[1]) - set(after[1])), "new:", sorted(set(after[1]) - set(before[1])))
print(f"RESULT {metric} {before[0]} -> {after[0]}")

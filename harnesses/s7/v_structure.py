#!/usr/bin/env python3
"""Which structure metrics move when a method outside HeatPumpOptimizerCoordinator is added.
Run from a tree root; mutates a temp copy only. RESULT lines: moved keys per mutant."""
import re, shutil, subprocess, sys, tempfile, os
from pathlib import Path
P = "custom_components/heatpump_optimizer/coordinator.py"
def metrics(root):
    r = subprocess.run([sys.executable, "tests/structure.py"], cwd=root, capture_output=True, text=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    return dict(re.findall(r"^RESULT (\w+)=(\d+)", r.stdout, re.M))
with tempfile.TemporaryDirectory() as d:
    for sub in ("custom_components", "tests", "tools"):
        shutil.copytree(sub, Path(d) / sub, ignore=shutil.ignore_patterns("__pycache__"))
    base = metrics(d)
    src = (Path(d) / P).read_text()
    anchor = "    def publish(self, coord: Any, state"
    assert anchor in src
    mutants = {
        "ctx_method_plain": "    def zz_probe(self) -> int:\n        return 1\n\n",
        "ctx_method_writes_coord": "    def zz_probe(self, coord: \"HeatPumpOptimizerCoordinator\") -> None:\n        coord._zz_new_attr = 1\n\n",
    }
    for name, body in mutants.items():
        (Path(d) / P).write_text(src.replace(anchor, body + anchor, 1))
        m = metrics(d)
        print("RESULT", name, "n_metrics=%d moved=%s" % (len(base), {k: (base[k], m.get(k)) for k in base if base[k] != m.get(k)}))

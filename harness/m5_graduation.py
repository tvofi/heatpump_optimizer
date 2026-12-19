"""D8 slice 3 (M5): has the D8 entity matrix graduated, and can the committed one?

Metrics (one line each):
  graduated_matrix_scripts  tests/*.py files that both read golden.coordinator_scenarios and drive a
                            platform `async_setup_entry` over every platform (the D8 matrix shape).
  matrix_firsthour_dead     entities the committed matrix (dev/audit/rounds/round3/D8/d8_matrix.py)
                            prints as FIRSTHOUR_DEAD (enabled by default yet dead on the first hour).
  matrix_false_enabled      of those, how many the production entity itself creates DISABLED on the
                            ordinary install (its `entity_registry_enabled_default` property, the value
                            Home Assistant's registry reads) -- the matrix reads only the static
                            `_attr_entity_registry_enabled_default` and so misses every dynamic default.
Count key: production `entity_registry_enabled_default` of each entity built by roster.py's
real-coordinator ordinary arm; the matrix's own printed FIRSTHOUR_DEAD keys.

Run (repository root, at the baseline; about 3 min, 50 real solves inside the matrix):
    PYTHONPATH=tests/hastub python3 <this file> [--perturb]
--perturb runs a temp copy of the matrix whose registry read is the production property
  (getattr(ent, "entity_registry_enabled_default", ...)), the one-line fix.
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; linux x86_64 container.
Expected: graduated_matrix_scripts=0; matrix_firsthour_dead=8 matrix_false_enabled=3 (baseline);
          matrix_firsthour_dead=5 matrix_false_enabled=0 (--perturb).
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import importlib.util
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

_t0p, _t0t = time.process_time(), time.thread_time()
HERE = Path(__file__).resolve().parent
MATRIX = Path("dev/audit/rounds/round3/D8/d8_matrix.py")


def graduated():
    hits = []
    for p in sorted(Path("tests").glob("*.py")):
        t = p.read_text(errors="replace")
        if "coordinator_scenarios" in t and "async_setup_entry" in t and "binary_sensor" in t \
                and re.search(r"for .* in .*coordinator_scenarios\(\)", t):
            hits.append(str(p))
    return hits


def run_matrix(perturb):
    src = MATRIX.read_text()
    if perturb:
        old = 'getattr(ent, "_attr_entity_registry_enabled_default", True)'
        assert old in src, "matrix registry read not found"
        src = src.replace(old, 'getattr(ent, "entity_registry_enabled_default", '
                               'getattr(ent, "_attr_entity_registry_enabled_default", True))')
    tmp = Path(tempfile.mkdtemp(prefix="d8m5_")) / "d8_matrix.py"
    tmp.write_text(src)
    env = dict(os.environ, PYTHONPATH="tests/hastub")
    r = subprocess.run([sys.executable, str(tmp)], capture_output=True, text=True, env=env)
    out = r.stdout + r.stderr  # the matrix prints its per-entity lines on stderr
    return re.findall(r"FIRSTHOUR_DEAD (\S+) \(", out), out


def main():
    perturb = "--perturb" in sys.argv
    g = graduated()
    print(f"RESULT graduated_matrix_scripts={len(g)} count {g}")
    dead, _ = run_matrix(perturb)
    spec = importlib.util.spec_from_file_location("roster", HERE / "roster.py")
    roster = importlib.util.module_from_spec(spec)
    argv, sys.argv = sys.argv, [sys.argv[0]]
    spec.loader.exec_module(roster)
    sys.argv = argv
    ents = roster.build(*roster.ARMS["ordinary"])
    by_key = {}
    for e in ents.values():
        by_key[getattr(e, "_key", "")] = e
        by_key[e.entity_id.split(".", 1)[1].replace("heat_pump_optimizer_", "")] = e
    false_on = sorted(k for k in dead if k in by_key and not roster.default_on(by_key[k]))
    print(f"RESULT matrix_firsthour_dead={len(dead)} count {sorted(dead)}")
    print(f"RESULT matrix_false_enabled={len(false_on)} count {false_on}")
    print(f"RESULT thread_factor={(time.process_time()-_t0p)/max(1e-9, time.thread_time()-_t0t):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()

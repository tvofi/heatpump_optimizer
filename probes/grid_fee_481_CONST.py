"""Probe: grid_fee.py:481 CONST (CATALOG_VERSION = 1 -> 2).

Command (from the wt root):
  OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 <scratchpad>/out/probes/grid_fee_481_CONST.py
Instrumented: custom_components/heatpump_optimizer/grid_fee.py:apply_catalog, the constant's only
  reader (grid_fee.py:533, a DEBUG log line). Metric keys: debug_log = the formatted DEBUG
  message; fields_sha = sha256 of the returned field dict (what the config flow writes).
Arms: orig, mutant, null (comment-only edit).
"""
import os, sys, logging, hashlib, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mut  # noqa: E402

F = "custom_components/heatpump_optimizer/grid_fee.py"
L = 481
OLD = "CATALOG_VERSION = 1"
ARMS = {"orig": None, "mutant": "CATALOG_VERSION = 2", "null": OLD + "  # probe-null"}


class Cap(logging.Handler):
    def __init__(self):
        super().__init__(logging.DEBUG)
        self.msgs = []

    def emit(self, record):
        self.msgs.append(record.getMessage())


for arm, new in ARMS.items():
    mod = _mut.load(F, L, OLD, new)
    cap = Cap()
    mod._LOGGER.addHandler(cap)
    mod._LOGGER.setLevel(logging.DEBUG)
    mod._LOGGER.propagate = False
    fields = mod.apply_catalog("ellevio_villa_effekt_2026")
    mod._LOGGER.removeHandler(cap)
    sha = hashlib.sha256(json.dumps(fields, sort_keys=True, default=str).encode()).hexdigest()[:12]
    print(f"RESULT {arm}.debug_log={cap.msgs[-1]!r}")
    print(f"RESULT {arm}.fields_sha={sha}")

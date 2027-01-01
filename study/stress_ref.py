"""tests/stress.py's reference solve, the repository's ruler for a host, taken out of the gate script by name."""
import ast
import os
import time
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

_src = (Path(os.environ["REPO"]) / "tests/stress.py").read_text()
_ns = {"np": np, "minimize": minimize, "time": time}
for _node in ast.parse(_src).body:
    named = isinstance(_node, ast.Assign) and any(getattr(t, "id", "").lower().startswith("_cal_") for t in _node.targets)
    if named or (isinstance(_node, ast.FunctionDef) and _node.name in ("_reference_objective", "reference_solve")):
        exec(ast.get_source_segment(_src, _node), _ns)


def reference() -> float:
    """Process CPU, ms, of one reference solve."""
    return _ns["reference_solve"]()[1]

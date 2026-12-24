"""Loader and small statistics shared by the S2 scripts. Usage of every script: python3 scripts/<x>.py EVIDENCE_DIR PIN_TREE"""
import json, math, sys, collections
from pathlib import Path
import numpy as np
EV = Path(sys.argv[1]) / "data" if len(sys.argv) > 1 else None
PIN = Path(sys.argv[2]) if len(sys.argv) > 2 else None
SEED = 20261224
ROUNDS = ("9", "10", "11", "12")
def load(f): return [json.loads(l) for l in open(EV / f)]
def scorer():
    sys.path.insert(0, str(PIN / "tools/audit"))
    from archscore import score, vector
    return score, vector
def panels(): return {k: {r["function"]: r for r in load(f"panel-{k}.jsonl")} for k in (*ROUNDS, "pin")}
def part(f):
    m = f.split("::")[0]
    if m.endswith(".js"): return "card"
    if m in ("config_flow.py", "repairs.py", "const.py") or m.startswith(("config", "flow", "setup")): return "config"
    if m in SOLVER: return "solver"
    return "core"
SOLVER = set()
def fixes_by_function(max_functions=25, links=None):
    """{round: {function: set of fixing PRs}}: one PR counts once, however many rows it closes; a PR that touches more
    than max_functions says little about any one of them and is left out (None = keep all)."""
    out = {r: collections.defaultdict(set) for r in ROUNDS}
    for d in load("defects.jsonl"):
        if not d["fixed"] or (links and d["link_production"] not in links): continue
        if max_functions and len(d["functions"]) > max_functions: continue
        for f in d["functions"]: out[str(d["round"])][f].add(d["prs"][0])
    return out
def poisson(X, y, w=None, ridge=1e-3, it=60):
    b = np.zeros(X.shape[1]); w = np.ones(len(y)) if w is None else w
    b[0] = math.log(max(1e-9, (w @ y) / w.sum()))
    R = ridge * np.eye(X.shape[1]); R[0, 0] = 0
    for _ in range(it):
        mu = np.exp(np.clip(X @ b, -20, 8)); g = X.T @ (w * (y - mu)) - R @ b
        s = np.linalg.solve((X * (w * mu)[:, None]).T @ X + R, g); n = np.abs(s).max(); b += s * min(1, 2 / max(n, 1e-9))
        if n < 1e-7: break
    return b
def deviance(X, y, b):
    mu = np.exp(np.clip(X @ b, -20, 8)); t = np.where(y > 0, y * np.log(np.where(y > 0, y, 1) / mu), 0)
    return 2 * (t - (y - mu)).sum()
def stm(x):
    """statements; the card's functions carry a line count only"""
    s = x["size"]; return s[1] if isinstance(s, list) else (s or 0)

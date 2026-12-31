"""Reviewer's own: the gate of a hand-started ci.yml run that names no pull request, on a branch that is a pull request's head.
argv: <tree>"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(sys.argv[1]) / "tools/ci"))
import gate as g
for OPEN, pr, base in ((True, "", ""), (False, "", ""), (True, "7", "main")):
    ctx = g.context("workflow_dispatch", {"inputs": {"pr": pr, "base": base}}, {"GITHUB_SHA": "H", "GITHUB_REPOSITORY": "o/r", "GITHUB_RUN_ID": "1", "GITHUB_RUN_ATTEMPT": "1"})
    kind, p, b = g.derive(ctx)
    ws = g.workset(kind, p)
    names = sorted({n for v in g.REQUIRED.values() for n in v})
    listed = [n for n in names if n.split(" / ")[0] in ws]
    if pr: listed = [n for n in listed if not n.startswith("pr-contract")]
    jobs = [{"name": n, "status": "completed", "conclusion": "success", "started_at": "t1"} for n in ["prelude", *listed]]
    def get(path, params=None):
        if path.endswith("/pulls/7"): return 200, {}, {"state": "open", "head": {"sha": "H", "repo": {"full_name": "o/r"}}, "base": {"ref": "main"}}
        if path.endswith("ci.yml/runs"): return 200, {}, {"workflow_runs": []}
        if path.endswith("/pulls"): return 200, {}, [{"head": {"sha": "H"}}] if OPEN else []
        return 200, {}, {"jobs": jobs}
    out = g.judge(ctx, {"kind": kind, "pr": p, "workset": ws}, get, reaches=lambda b, h: True, sleep=lambda s: None, now=iter(range(0, 10**7, 2000)).__next__)
    print(f"open PR at this head={OPEN}, dispatch pr={pr or '-'}: {out[0]}; units owed by this run: {sorted(ws)}")

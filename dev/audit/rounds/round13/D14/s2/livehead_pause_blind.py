#!/usr/bin/env python3
"""D14.M3 N-livehead-operator-cancel: the detector counts the merge train's own recorded pause.
Metric: cancels POSTed by the in-tree tools/audit/seat/ci_pause.py:CiPause.poll that
livehead_cancels.py:in_class counts as "outside every in-tree canceller" (the ledger's class).
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/livehead_pause_blind.py
Hooks: ci_pause.CiPause.poll (drives the POST and paused.json) and livehead_cancels.classify/in_class.
Null control: the same run cancelled by the CI bot reads 0. Perturbation: subtract the run ids in the
pause's own paused.json record before counting: misread falls to 0.
Baseline 9b111749abb5; pure, no network. Counts, contention-immune.
"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, tempfile, unittest.mock as um
from pathlib import Path
sys.path[:0] = ["tools/audit/seat", "dev/audit/harnesses"]
import ci_pause as CP, livehead_cancels as L
sha = "a" * 40
class T:
    repo = "o/r"; posts = []
    def __init__(s, d): s.state = Path(d)
    def run(s, cmd): s.posts.append(cmd[-1].split("repos/o/r/")[-1]); return 0, "{}"
    def log(s, line): print("train log:", line)
    def wall(s): return CP._epoch("2026-12-31T12:00:00Z")
with tempfile.TemporaryDirectory(prefix="d14s2-lh-") as d:
    t = T(d); p = CP.CiPause(t, setting={"pause_queued_min": 5, "pause_gap_min": 5}, roster=({}, set()))
    with um.patch.object(CP.CiPause, "pick", lambda s, h, st: (12, sha, [101])):  # the victim choice is not under test
        p.poll([{"status": "queued", "started_at": "2026-12-31T11:40:00Z"}], "b" * 40)
    rec = {r for x in p.read() for r in x["run_ids"]}
    ids = [int(x.split("/")[2]) for x in t.posts if x.endswith("/cancel")]
att = [{"id": i, "run_attempt": 1, "conclusion": "cancelled", "event": "pull_request", "head_branch": "fix/x", "head_sha": sha,
        "display_title": "CI code pr=12", "created_at": "2026-12-31T11:30:00Z", "run_started_at": "2026-12-31T11:30:00Z",
        "updated_at": "2026-12-31T12:00:10Z"} for i in ids]
count = lambda by, skip=(): sum(L.in_class(r) for r in L.classify([a for a in att if a["id"] not in skip], {f"{i}/1": by for i in ids}))
print(f"RESULT pause_cancels={len(ids)} count\nRESULT misread_as_class={count('@operator')} count\nRESULT null_bot={count('@' + L.BOT)} count\nRESULT perturbed_with_pause_record={count('@operator', rec)} count")

#!/usr/bin/env python3
"""Every reader of a roster, each driven through its own entry, for
roster_lib.py's self-test: `roster_lib_readers.py <repo> <path> <copy>` prints
one JSON line, reader -> the groups it takes for open.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here.parents[1] / "plan"), str(here)]
import roster_lib  # noqa: E402


def answers(repo: str, path: str, copy: Path) -> dict:
    """reader -> the groups it takes for open, each driven through its own entry."""
    import argparse
    import contextlib
    import io
    import types
    import beat_jobs
    import closeout
    import group_costs
    import loop_ledger
    import orchestrator_tick
    import prune_refs
    import replan
    import round_metrics
    import sweep_gantt

    def opened(groups):
        return [g["group"] for g in groups if roster_lib.is_open(g)]

    def run(argv, *_a, **_k):
        r = subprocess.run(argv, capture_output=True, text=True)
        return (0, "", "") if "fetch" in argv else (r.returncode, r.stdout, r.stderr)

    out, names = {}, {g["group"] for g in json.loads(copy.read_text())["groups"]}
    out["roster_lib.show_roster"] = opened(roster_lib.show_roster(repo, "main")["groups"])
    out["roster_lib.load_roster_file on a copy"] = opened(roster_lib.load_roster_file(str(copy))["groups"])
    for how, kw in (("at a ref", {"ref": "main"}), ("on a file", {"file": str(copy)})):
        out[f"replan {how}"] = replan.dependency_graph(roster_lib.groups_of(replan.load_roster(repo, **kw)[0]))[1]
    held, seen = closeout.run, []
    closeout.run = lambda c, apply: seen.extend(closeout.roster_blockers(c.roster, c.self_group)) or 0
    try:
        closeout.main(["--roster-file", str(Path(repo) / path), "--orch-root", repo])
    finally:
        closeout.run = held
    out["closeout"] = seen
    tick = orchestrator_tick.Tick("o/r", repo, [], roster_ref="main")
    out["the tick at a ref"] = opened(tick._roster("PLAN")[1]["groups"])
    ctx = types.SimpleNamespace(repo=Path(repo), env=None, run=run)
    closed = beat_jobs._closed_topics(ctx, [(roster_lib.DERIVED_DONE_ROUND, "main", "x")])[0]
    out["beat_jobs"] = sorted(n for n in names if n.lower() not in closed)
    out["round_metrics"] = opened(g for _, g in round_metrics.round_groups(Path(repo), "main"))
    out["loop_ledger"] = opened(loop_ledger.load_ref(repo, "main", weeks=False)[0][0][2]["groups"])
    out["group_costs --roster"] = opened(group_costs.load_roster(
        argparse.Namespace(roster=str(copy), round=None))[0]["groups"])
    out["prune_refs"] = prune_refs.open_group_ids(str(copy))
    d = Path(repo) / "gantt"
    d.mkdir()
    when = "2026-12-01T00:00:00Z"
    (d / "plan").write_text(json.dumps({"summary": {"closure": when, "critical_path": []},
                                        "groups": {n: {"start": when} for n in names}}))
    (d / "prs").write_text("[]")
    (d / "none").write_text("")
    said = io.StringIO()
    with contextlib.redirect_stdout(said):
        sweep_gantt.run(argparse.Namespace(
            now=when, plan=d / "plan", baseline=d / "base", acks=d / "none", roster=str(copy),
            open_prs=d / "prs", handoff_rows=None, handoffs=d / "none", fired=d / "none"))
    out["sweep_gantt"] = re.findall(r"GANTT-SLIP IDLE:(\S+)", said.getvalue())
    js = ("import(process.argv[2]).then((m) => console.log(JSON.stringify([...m.rosterIssues(process.argv[1]).keys()])))")
    r = subprocess.run(["node", "-e", js, str((Path(repo) / path).parent),
                        str(here.parents[1] / "policy" / "brief_lint.mjs")], capture_output=True, text=True)
    # it indexes issues: #1 is the proven group's, #2 an unproven one's
    out["brief_lint"] = sorted(names - {"R13-PROVEN"}) if r.stdout.strip() in ("[2]", '["2"]') else [r.stdout, r.stderr]
    return out


if __name__ == "__main__":
    repo, path, copy = sys.argv[1:4]
    print(json.dumps(answers(repo, path, Path(copy)), default=sorted))

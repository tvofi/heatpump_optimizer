#!/usr/bin/env python3
"""P-R11-MAIN-SELFTEST-TIMEOUT: instrument-self-tests' wall on main's traced pushes, against its timeout.

    python3 dev/audit/harnesses/r11_selftest_timeout.py SINCE UNTIL [BEFORE_SINCE BEFORE_UNTIL]

Run from the repository root, with `gh` authenticated. Lists main's ci.yml
push runs started in [SINCE, UNTIL) (ISO dates or times, UTC), and keeps each
whose `governance / instrument-self-tests` job ran every step. A full run has
as many steps as the job's largest step count in the window, every one but the
last `success` (a job cancelled at its timeout leaves only its last step
unfinished). Prints one line per kept run: start, head, conclusion, the job's
minutes (completed_at - started_at), and the drift step's seconds (the trace
fold). It then prints `RESULT finished=<n> min=<m> max=<m> cancelled=<n>` over
the runs that concluded `success`, and `RESULT drift_s min=<s> max=<s>`.

With a second window it also prints, per window, the sum over steps of each
step's median seconds across the kept runs that concluded `success`
(`RESULT step_median_sum window=<i> minutes=<m> runs=<n>`). It also prints the three
steps whose median grew most from the second window to the first. A flat sum
with a wide min..max is host spread, not a step that grew.

    python3 dev/audit/harnesses/r11_selftest_timeout.py fold TRACE_DIR BASE [JOBS]

folds TRACE_DIR (step-<id>.trace files, as tools/ci/selftest_step.sh writes
them with SELFTEST_TRACE set) for the steps it holds, with BASE's
tools/ci/selftest_scope.py and with this tree's at JOBS workers (default every
CPU), both over this tree's workflow and root. It prints each one's seconds,
then `RESULT fold IDENTICAL` or `RESULT fold DIFFER` over the two results.
"""
import importlib.util
import tempfile
import time
from pathlib import Path
import datetime as dt
import json
import statistics
import subprocess
import sys

REPO = "tvofi/heatpump_optimizer"
WORKFLOW = "ci.yml"
JOB = "governance / instrument-self-tests"
DRIFT = "Refuse a self-test read set the committed table misses"


def gh(path: str):
    r = subprocess.run(["gh", "api", path], capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def ts(s: str) -> dt.datetime:
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def secs(o: dict) -> float:
    return (ts(o["completed_at"]) - ts(o["started_at"])).total_seconds()


def runs(since: str, until: str) -> list[dict]:
    out, page = [], 1
    while True:
        got = gh(f"repos/{REPO}/actions/workflows/{WORKFLOW}/runs?branch=main&event=push"
                 f"&created={since}..{until}&per_page=100&page={page}")["workflow_runs"]
        out += got
        if len(got) < 100:
            return out
        page += 1


def jobs(since: str, until: str) -> list[tuple[dict, dict]]:
    kept = []
    for r in runs(since, until):
        for j in gh(f"repos/{REPO}/actions/runs/{r['id']}/jobs?per_page=100")["jobs"]:
            if j["name"] == JOB and j.get("completed_at") and j["steps"]:
                kept.append((r, j))
    if not kept:
        return []
    width = max(len(j["steps"]) for _, j in kept)
    return [(r, j) for r, j in kept if len(j["steps"]) == width
            and all(s["conclusion"] == "success" for s in j["steps"][:-1])]


def census(since: str, until: str) -> list[dict]:
    kept = jobs(since, until)
    done = [j for _, j in kept if j["conclusion"] == "success"]
    for r, j in sorted(kept, key=lambda x: x[1]["started_at"]):
        drift = next((secs(s) for s in j["steps"] if s["name"] == DRIFT and s.get("completed_at")), None)
        print(j["started_at"], r["head_sha"][:10], j["conclusion"], round(secs(j) / 60, 1), drift)
    if done:
        mins = [secs(j) / 60 for j in done]
        print(f"RESULT finished={len(done)} min={min(mins):.1f} max={max(mins):.1f} "
              f"cancelled={sum(j['conclusion'] == 'cancelled' for _, j in kept)}")
        ds = [secs(s) for j in done for s in j["steps"] if s["name"] == DRIFT]
        print(f"RESULT drift_s min={min(ds):.0f} max={max(ds):.0f}")
    return done


def medians(done: list[dict]) -> dict[str, float]:
    by: dict[str, list[float]] = {}
    for j in done:
        for s in j["steps"]:
            if s.get("completed_at") and s.get("started_at"):
                by.setdefault(s["name"], []).append(secs(s))
    return {n: statistics.median(v) for n, v in by.items()}


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod      # the fork pool's workers find it by name
    spec.loader.exec_module(mod)
    return mod


def fold_compare(trace_dir: str, base: str, jobs: int | None) -> int:
    root = Path.cwd().resolve()
    tdir = Path(trace_dir)
    with tempfile.TemporaryDirectory() as t:
        old = Path(t) / "selftest_scope_base.py"
        old.write_text(subprocess.run(["git", "show", f"{base}:tools/ci/selftest_scope.py"],
                                      capture_output=True, text=True, check=True).stdout)
        results = []
        for label, mod, kw in (("base", load(old, "selftest_scope_base"), {}),
                               ("head", load(root / "tools/ci/selftest_scope.py", "selftest_scope_head"),
                                {"jobs": jobs} if jobs else {})):
            steps = [s for s in mod.workflow_steps(root) if (tdir / f"step-{s.id}.trace").is_file()]
            t0 = time.monotonic()
            got = mod.fold(tdir, steps, root, **kw)
            print(f"{label} fold {time.monotonic() - t0:.1f}s steps={len(steps)}")
            results.append(json.dumps(got, sort_keys=True))
    print("RESULT fold " + ("IDENTICAL" if results[0] == results[1] else "DIFFER"))
    return 0 if results[0] == results[1] else 1


def main(argv: list[str]) -> int:
    if argv[:1] == ["fold"] and len(argv) in (3, 4):
        return fold_compare(argv[1], argv[2], int(argv[3]) if len(argv) == 4 else None)
    if len(argv) not in (2, 4):
        print(__doc__, file=sys.stderr)
        return 2
    windows = [census(argv[0], argv[1])]
    if len(argv) == 4:
        windows.append(census(argv[2], argv[3]))
        meds = [medians(w) for w in windows]
        for i, (m, w) in enumerate(zip(meds, windows)):
            print(f"RESULT step_median_sum window={i} minutes={sum(m.values()) / 60:.1f} runs={len(w)}")
        grew = sorted(((meds[0][n] - meds[1].get(n, 0), n) for n in meds[0]), reverse=True)[:3]
        for d, n in grew:
            print(f"GREW {d:+.0f}s {n}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

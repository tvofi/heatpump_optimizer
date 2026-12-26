#!/usr/bin/env python3
"""R11-CI-CASE-SELECT-P3 section 6's stop rule for part B, priced from above (design 708c6fc7).

    python3 dev/audit/harnesses/case_select_p3_gain.py runs --since ISO --until ISO --out RUNS.json
    python3 dev/audit/harnesses/case_select_p3_gain.py bound --since ISO --until ISO --runs RUNS.json \
        [--ref origin/main] [--fraction F]
    python3 dev/audit/harnesses/case_select_p3_gain.py selftest

`runs` reads every `CI` (ci.yml) `pull_request` run created in the window, every
attempt of it, and each `tests / fast*` job log. Per case script S it keeps
run.sh's progress line `[t] ok|FAILED  python3 [tests/case_select.py run] S
[--sample] (Ns)` and the plan's `CASES: PLAN S -- FULL|<k> of <n>` line. An
attempt whose jobs or a log could not be read is counted, never dropped.

`bound` prices gain_day from above without the seven Linux `day` recordings:
- `aged` reads FULL on every run: `runs` shows the plan line each run printed,
  and `aged`'s seconds are the run's own measured seconds of S.
- `day` is replaced by a plan that can only select fewer spans than `day`'s.
  It takes the spans whose text moved since main@(T-24h) (`edited`), their static
  feeders (`forward`), the seeded draw over the rest at `--fraction`
  (`sample`), and the static producers of all of them (`needed`). All come from
  `tests/case_select.py`'s own split, static_needs, draw and closure walk. A
  recorded table only adds `diff` rows, recorded needs and the `hit`/`stray`
  FULL arms, each of which grows `day`'s plan. A header moved since
  main@(T-24h), a gate or runner file in the diff, or a moved repeated title
  gives FULL, as `plan` does, so g = 0 there.
- the unselected share is weighted by the committed table's span seconds; a
  span the table lacks takes its script's largest span seconds (from above).
So g_S <= share x seconds(S on the run). gain_day_ub = sum_S mean_m(share_m)
x (sum over window runs that ran S of seconds) / days. cost_day_lb is the
recording alone, at factor 1.0 (no overhead), of each S the nightly finds
stale (its text moved on main that UTC day), priced at S's median FULL run
seconds. The record PR's run and the merge push are left out. Part B fails
the stop rule when gain_day_ub <= cost_day_lb.

T is the PR head's committer time (the run follows its push), main@(T-24h)
the last first-parent commit of REF at or before it. Both plans read the
text at the merge commit m, the stand-in for the `pull_request` run's merge
ref (an ancestor-of-HEAD check on a `day` table passes there and not at the
bare PR head). The diff is m's three-dot diff and the seed `<PR>-<PR head>`.
`--day-table REF=PATH` plans the merges whose main@(T-24h) is REF with
`case_select.plan` itself on that recorded table, its own span seconds
weighting the share; every other merge keeps the bound. `m` ranges over REF's
first-parent merges of a pull request in the window whose PR run would run S
(a changed unit in S's closure at the merge base, or a gate file).
"""
from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import json
import os
import re
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT = os.path.realpath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tests"))

import case_select as cs  # noqa: E402
import closure  # noqa: E402

REPO = "tvofi/heatpump_optimizer"
WORKFLOW = "ci.yml"
_PROG = re.compile(r"\]\s+(ok|FAILED|SKIP)\s+python3 (?:tests/case_select\.py run )?(tests/[a-z_]+\.py)"
                   r"(?: --sample)? \((\d+)s\)")
_PLAN = re.compile(r"CASES: PLAN (tests/[a-z_]+\.py) -- (FULL|\d+ of \d+)")


def _gh(path: str, tries: int = 4) -> str:
    """One `gh api` read, retried with backoff; a 404 (an expired log) is not retried."""
    for k in range(tries):
        r = subprocess.run(["gh", "api", path], capture_output=True, text=True)
        if r.returncode == 0:
            return r.stdout
        if "HTTP 404" in r.stderr:
            break
        time.sleep(2 ** k)
    raise RuntimeError(f"gh api {path}: {r.stderr.strip()[:200]}")


def _git(*a: str) -> str:
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def parse_log(text: str) -> dict[str, dict]:
    """Per case script in one fast log: {"seconds": N, "word": ok|FAILED, "plan": FULL|k of n}."""
    out: dict[str, dict] = {}
    for line in text.splitlines():
        m = _PROG.search(line)
        if m and m.group(2) in cs.SCRIPTS and m.group(1) != "SKIP":
            out.setdefault(m.group(2), {})["seconds"] = int(m.group(3))
            out[m.group(2)]["word"] = m.group(1)
        p = _PLAN.search(line)
        if p and p.group(1) in cs.SCRIPTS:
            out.setdefault(p.group(1), {})["plan"] = p.group(2)
    return out


def runs(since: str, until: str, out: str) -> int:
    # The listing returns at most 1000 runs per filter, so the window is read a day at a time.
    rows: list[dict] = []
    t0 = dt.datetime.fromisoformat(since.replace("Z", "+00:00"))
    t1 = dt.datetime.fromisoformat(until.replace("Z", "+00:00"))
    while t0 < t1:
        e = min(t0 + dt.timedelta(days=1), t1)
        win, page = f"{t0:%Y-%m-%dT%H:%M:%SZ}..{e - dt.timedelta(seconds=1):%Y-%m-%dT%H:%M:%SZ}", 1
        while True:
            d = json.loads(_gh(f"repos/{REPO}/actions/workflows/{WORKFLOW}/runs?event=pull_request"
                               f"&per_page=100&page={page}&created={win}"))
            if d["total_count"] >= 1000:
                raise SystemExit(f"runs: {win} lists {d['total_count']} runs, past the listing's cap")
            rows += d["workflow_runs"]
            if len(d["workflow_runs"]) < 100:
                break
            page += 1
        t0 = e
    def one(r: dict, a: int) -> dict:
        rec = {"run": r["id"], "attempt": a, "name": r["name"], "created": r["created_at"],
               "scripts": {}, "error": None}
        try:
            jobs = json.loads(_gh(f"repos/{REPO}/actions/runs/{r['id']}/attempts/{a}/jobs?per_page=100"))["jobs"]
            for j in jobs:
                if j["name"].split(" / ", 1)[-1].startswith("fast") and j["conclusion"] not in ("skipped", None):
                    for s, v in parse_log(_gh(f"repos/{REPO}/actions/jobs/{j['id']}/logs")).items():
                        rec["scripts"].setdefault(s, {}).update(v)
        except (RuntimeError, ValueError, KeyError) as e:
            rec["error"] = str(e)[:200]
        print(f"{r['id']}/{a} {r['name'][:40]} {sorted(rec['scripts'])} {rec['error'] or ''}", flush=True)
        return rec

    with concurrent.futures.ThreadPoolExecutor(8) as ex:
        att = list(ex.map(lambda ra: one(*ra), [(r, a) for r in rows for a in range(1, r["run_attempt"] + 1)]))
    failed = sum(1 for x in att if x["error"])
    with open(out, "w") as f:
        json.dump({"since": since, "until": until, "runs": len(rows), "attempts": att}, f, indent=1)
    print(f"RUNS {len(rows)} ATTEMPTS {len(att)} UNREAD {failed}")
    return 0


def lb_plan(script: str, head: str, day: str, changed: list[str], seed: str,
            fraction: float) -> tuple[str, set[str] | None, list]:
    """('full', None, spans) or ('scoped', the ids every plan on a `day` table selects at least, spans)."""
    import ast  # noqa: PLC0415
    src = _git("show", f"{head}:{script}")
    tree = ast.parse(src)
    header, hh, spans, _ = cs.split(src, tree)
    dsrc = _git("show", f"{day}:{script}")
    if not dsrc:
        return "full", None, spans
    _, dhh, dspans, _ = cs.split(dsrc)
    if dhh != hh:
        return "full", None, spans
    if any((closure.is_gate_file(f) and f != closure.CLOSURES_REL) or f == cs.TABLE_REL
           or any(f == r or (r.endswith("/") and f.startswith(r)) for r in cs.RUNNER_FILES) for f in changed):
        return "full", None, spans
    dh = {s.id: s.hash for s in dspans}
    titles: dict[str, list] = {}
    for s in spans:
        titles.setdefault(s.title, []).append(s)
    for group in titles.values():
        if len(group) > 1 and any(dh.get(s.id) != s.hash for s in group):
            return "full", None, spans
    ids = [s.id for s in spans]
    needs = {k: v & set(ids) for k, v in cs.static_needs(spans, header, cs._aliases(tree)).items()}
    feeds: dict[str, set[str]] = {}
    for k, v in needs.items():
        for n in v:
            feeds.setdefault(n, set()).add(k)
    sel = {s.id for s in spans if dh.get(s.id) != s.hash}
    sel = cs._closure_star(sel, feeds)
    sel |= cs.draw([i for i in ids if i not in sel], seed, fraction)
    return "scoped", cs._closure_star(sel, needs), spans


def unselected_share(sel: set[str] | None, spans: list, secs: dict[str, float]) -> float:
    if sel is None:
        return 0.0
    top = max(secs.values()) if secs else 1.0
    w = {s.id: secs.get(s.id, top) for s in spans}
    tot = sum(w.values())
    return sum(v for k, v in w.items() if k not in sel) / tot if tot else 0.0


def day_plan(script: str, head: str, base: str, changed: list[str], seed: str, fraction: float,
             table: str, closures: dict) -> tuple[str, set[str] | None, list, dict[str, float]]:
    """`case_select.plan` itself on a recorded `day` table, at a detached checkout of `head`."""
    import shutil  # noqa: PLC0415
    import tempfile  # noqa: PLC0415
    wt = tempfile.mkdtemp(prefix="p3gain-")
    try:
        _git("worktree", "add", "-q", "--detach", wt, head)
        cs.ROOT = Path(wt)  # plan keys the entry on the path relative to ROOT
        p = cs.plan(os.path.join(wt, script), changed, seed, fraction, table=Path(table),
                    scope={"mode": "scoped"}, closures=closures, base=base)
        _, _, spans, _ = cs.split(open(os.path.join(wt, script), encoding="utf-8").read())
    finally:
        cs.ROOT = Path(ROOT)
        _git("worktree", "remove", "--force", wt)
        shutil.rmtree(wt, ignore_errors=True)
    e = cs.entry(cs.load(Path(table)), script) or {"spans": {}}
    secs = {k: float(v.get("seconds", 0)) for k, v in e["spans"].items()}
    if p["mode"] != "scoped":
        if "has no entry" in p["reason"]:
            raise SystemExit(f"day_plan: {p['reason']}: the day table is not read")
        return f"full ({p['reason']})", None, spans, secs
    return "scoped", set(p["rules"]), spans, secs


def bound(since: str, until: str, runs_file: str, ref: str, fraction: float,
          day_tables: dict[str, str] | None = None) -> int:
    data = json.load(open(runs_file))
    table = json.loads(_git("show", f"{ref}:{cs.TABLE_REL}"))
    secs = {s: {k: float(v.get("seconds", 0)) for k, v in e["spans"].items()} for s, e in table["scripts"].items()}
    t0 = dt.datetime.fromisoformat(since.replace("Z", "+00:00"))
    t1 = dt.datetime.fromisoformat(until.replace("Z", "+00:00"))
    days = (t1 - t0).total_seconds() / 86400
    att = data["attempts"]
    unread = sum(1 for a in att if a["error"])
    print(f"window {since}..{until} ({days:g} days), runs {data['runs']}, attempts {len(att)}, unread {unread}")
    ran = {s: [a["scripts"][s] for a in att if s in a["scripts"] and "seconds" in a["scripts"][s]]
           for s in cs.SCRIPTS}
    scoped_plans = {s: sum(1 for r in ran[s] if r.get("plan", "FULL") != "FULL") for s in cs.SCRIPTS}
    for s in cs.SCRIPTS:
        print(f"N_S {s}: {len(ran[s])} attempts ran it, {scoped_plans[s]} printed a scoped plan, "
              f"seconds sum {sum(r['seconds'] for r in ran[s])}")
    merges = _git("log", "--first-parent", "--merges", f"--since={since}", f"--until={until}",
                  "--format=%H %P|%s", ref).splitlines()
    shares: dict[str, list[float]] = {s: [] for s in cs.SCRIPTS}
    for line in merges:
        hp, subj = line.split("|", 1)
        m, p1, p2 = hp.split()[:3]
        num = re.search(r"#(\d+)", subj)
        if not num:
            continue
        base = _git("merge-base", p1, p2)
        changed = [f for f in _git("diff", "--name-only", f"{base}...{p2}").splitlines() if f]
        cl = json.loads(_git("show", f"{base}:{closure.CLOSURES_REL}") or "{}").get("closures", {})
        t = dt.datetime.fromisoformat(_git("show", "-s", "--format=%cI", p2))
        day = _git("rev-list", "-1", "--first-parent", f"--before={(t - dt.timedelta(hours=24)).isoformat()}", ref)
        units = {closure.unit_of(f) for f in changed}
        gate = any(closure.is_gate_file(f) and f != closure.CLOSURES_REL for f in changed)
        for s in cs.SCRIPTS:
            if not gate and not (units & set(cl.get(s, ()))):
                continue
            dt_path = next((v for k, v in (day_tables or {}).items() if day.startswith(k)), None)
            ent = cs.entry(cs.load(Path(dt_path)), s) if dt_path else None
            if ent is not None:
                mode, sel, spans, dsecs = day_plan(s, m, base, changed, f"{num.group(1)}-{p2}", fraction,
                                                   dt_path, cl)
                mode = "day " + mode
            else:
                mode, sel, spans = lb_plan(s, m, day, changed, f"{num.group(1)}-{p2}", fraction)
                dsecs = secs.get(s, {})
            sh = unselected_share(sel, spans, dsecs)
            shares[s].append(sh)
            print(f"  m {m[:10]} #{num.group(1)} {s} day {day[:10]} {mode}"
                  + (f" lb {len(sel)} of {len(spans)} spans, unselected share {sh:.3f}" if sel is not None else ""))
    gain = 0.0
    for s in cs.SCRIPTS:
        g = statistics.mean(shares[s]) if shares[s] else 0.0
        # An unread attempt is priced as running S at S's largest observed seconds: from above.
        tot = sum(r["seconds"] for r in ran[s]) + unread * max((r["seconds"] for r in ran[s]), default=0)
        gs = g * tot / days
        gain += gs
        print(f"g_S {s}: mean share {g:.4f} over {len(shares[s])} merges x {tot} s -> {gs:.1f} s/day")
    med = {s: statistics.median([r["seconds"] for r in ran[s] if r.get("plan", "FULL") == "FULL"] or [0])
           for s in cs.SCRIPTS}
    cost, d = 0.0, t0
    nd = 0
    while d < t1:
        e = min(d + dt.timedelta(days=1), t1)
        stale = [s for s in cs.SCRIPTS
                 if _git("log", "--first-parent", "-1", "--format=%H", f"--since={d.isoformat()}",
                         f"--until={e.isoformat()}", ref, "--", s)]
        c = sum(med[s] for s in stale)
        print(f"  day {d.date()} stale {[os.path.basename(x) for x in stale]} rec_lb {c:.0f} s")
        cost += c
        nd += 1
        d = e
    cost /= nd
    print(f"median FULL seconds {json.dumps(med)}")
    verdict = "PASS" if gain > cost else "FAIL"
    print(f"STOP RULE: gain_day_ub {gain:.1f} s, cost_day_lb {cost:.1f} s -> part B {verdict}")
    return 0


def record_day(tree: str, script: str, out: str) -> int:
    """Record `script` at the checkout `tree` into `out`, for this census only.

    `tests/case_select.py record` keeps no entry when the script exits non-zero
    (carry recorder-rc), because a span that stopped early recorded less than
    it reads. Here a seat's environment fails some checks of an old tree, which
    stops no span. So the entry is written whatever the exit, but only when the
    recorder began every span and the run reached the closing statement; the
    real exit is printed beside it. Never a table any plan on main reads.
    `tree` carries this checkout's tests/case_select.py (the recorder of record)."""
    os.chdir(tree)
    sys.path.insert(0, os.path.join(tree, "tests"))
    for k in ("case_select", "closure"):
        sys.modules.pop(k, None)
    import case_select as rcs  # noqa: PLC0415 - the tree's copy, rooted at `tree`
    real = rcs.run
    seen: dict = {}

    def run(*a, **kw):  # noqa: ANN002, ANN003
        seen["rc"] = real(*a, **kw)
        return 0
    rcs.run = run
    base_rec = rcs.Recorder

    class Rec(base_rec):  # keeps the instance, whose units are the spans that began
        def __init__(self, *a, **kw):  # noqa: ANN002, ANN003
            super().__init__(*a, **kw)
            seen["rec"] = self
    rcs.Recorder = Rec
    src = open(script, encoding="utf-8").read()
    _, _, spans, _ = rcs.split(src)
    rc = rcs.record(script, Path(out))
    e = rcs.entry(rcs.load(Path(out)), script) if os.path.exists(out) else None
    began = len(set(getattr(seen.get("rec"), "units", {})) & {sp.id for sp in spans})
    ok = rc == 0 and e is not None and began == len(spans)
    print(f"RECORD-DAY {script} at {rcs._head()[:10]}: script exit {seen.get('rc')}, "
          f"{began} of {len(spans)} spans recorded -> {'kept' if ok else 'REFUSED'}")
    if not ok and os.path.exists(out):
        os.remove(out)
    return 0 if ok else 1


def selftest() -> int:
    bad = 0
    log = ("  [11:52:08] ok     python3 tests/case_select.py run tests/features.py --sample (791s)\n"
           "  [11:52:09] ok     python3 tests/features_surface.py (1s)\n"
           "  [11:52:09] SKIP   python3 tests/entities.py (5s)\n"
           "CASES: PLAN tests/features.py -- FULL (entry describes no ancestor text)\n"
           "CASES: PLAN tests/entities.py -- 61 of 65 spans (seed 1-ab)\n"
           "SKIP: tests/features_plan.py (fast shard 4/4 runs it)\n")
    got = parse_log(log)
    want = {"tests/features.py": {"seconds": 791, "word": "ok", "plan": "FULL"},
            "tests/features_surface.py": {"seconds": 1, "word": "ok"},
            "tests/entities.py": {"plan": "61 of 65"}}
    print(f"SELFTEST parse_log {'ok' if got == want else 'FAIL ' + json.dumps(got)}")
    bad += got != want

    class S:
        def __init__(self, i):
            self.id = i
    sp = [S("a"), S("b"), S("c")]
    for name, sel, secs, w in (("none selected", set(), {"a": 1, "b": 1, "c": 2}, 1.0),
                               ("all selected", {"a", "b", "c"}, {"a": 1, "b": 1, "c": 2}, 0.0),
                               ("full plan", None, {"a": 1}, 0.0),
                               ("missing span priced at the max", {"a"}, {"a": 1, "b": 3}, 6 / 7)):
        g = unselected_share(sel, sp, secs)
        ok = abs(g - w) < 1e-9
        print(f"SELFTEST unselected_share {name}: {g:.4f} want {w:.4f} {'ok' if ok else 'FAIL'}")
        bad += not ok
    print(f"SELFTEST {'PASS' if not bad else 'FAIL'}")
    return 1 if bad else 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("runs")
    b = sub.add_parser("bound")
    for p in (r, b):
        p.add_argument("--since", required=True)
        p.add_argument("--until", required=True)
    r.add_argument("--out", required=True)
    b.add_argument("--runs", required=True)
    b.add_argument("--ref", default="origin/main")
    b.add_argument("--fraction", type=float, default=cs.FRACTION)
    b.add_argument("--day-table", action="append", default=[], metavar="REF=PATH",
                   help="a table recorded at main REF; merges whose main@(T-24h) is REF plan on it")
    rd = sub.add_parser("record-day")
    rd.add_argument("--tree", required=True)
    rd.add_argument("--script", required=True)
    rd.add_argument("--out", required=True)
    sub.add_parser("selftest")
    a = ap.parse_args(argv)
    if a.cmd == "runs":
        return runs(a.since, a.until, a.out)
    if a.cmd == "bound":
        return bound(a.since, a.until, a.runs, a.ref, a.fraction,
                     dict(x.split('=', 1) for x in a.day_table))
    if a.cmd == "record-day":
        return record_day(os.path.realpath(a.tree), a.script, os.path.realpath(a.out))
    return selftest()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

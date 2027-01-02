#!/usr/bin/env python3
"""round_metrics.py -- decision 0018's flow reads per round and per week, and the scorecard's input producer.

    python3 -I round_metrics.py report --dir D --repo R (--round N | --since ISO [--until ISO]) [--weeks]
    python3 -I round_metrics.py produce --dir D --repo R --gh-repo OWNER/NAME [--round N] [--roster-ref REF]
    python3 -I round_metrics.py --self-test [--no-mutants] [--tests DIR]

WHY (owner ruling 2026-11-13, cards P3 and P8; the round-10 process convergence
audit d5d7ff81, section 6 row a3): the scorecard had no producer for its inputs,
and the audit's per-round and per-week figures came from out-of-tree scratch
scripts. `produce` refreshes D (the beat's `<state>/scorecard/`); `report` reads
only D and, for windows and gate checks, the checkout's git.

THE WINDOW of round N runs from tag v(N-1).0.0 to tag vN.0.0 (decision 0016, a
major version is a closed round), or to now while vN.0.0 does not exist; a round
whose opening tag is missing is unread. `--weeks` cuts it into 7-day spans from
its start; the last may be shorter and says so.

THE READS (0018 section 2; each prints `unread (<why>)`, never a number, when its
input is absent, and a partial ledger is a NO-READ, never a partial value):
  merges          first-parent merges of main in the window by machinery_ratchet's
                  class (production, machinery, record).
  lead_time       per class, hours from the commit that ADDED the group to a roster
                  (`"group": "<G>"` first appearing in dev/programme/rosters/ or
                  .claude/workflows/ at the roster ref, never a field anyone fills)
                  to the group's latest merge of that class in the window; p50 and
                  p90 by nearest rank over groups. A merge maps to every group it
                  lands: all groups naming it via resume.pr, every `Group: <G>`
                  trailer in the merge commit or its brought-in commits
                  (`<p1>..<p2>`), else its branch (owner prefix and
                  fix/|handoff/|hotfix/ dropped, upper-cased, a split part's -pN
                  suffix dropped) naming a group. A multi-group merge credits each
                  group with the batch's merge time, and prints batches and groups
                  per batch beside n. A merge naming no group, and a group entered
                  after its merge (unknowable, fixer.md step 16), are counted
                  beside, never in the term.
  product_green   main's concluded (success or failure) `CI` push runs in the window
                  whose `gate` job (latest attempt) succeeded; cancelled beside; a
                  concluded run with no job listing makes it unread; beside it the
                  check count `tools/ci/gate.py` REQUIRED["push"] holds at the
                  window's first and last main commit.
  restore         median hours from a main run whose gate failed after a green one
                  to the next run whose gate succeeded, over red spells closed in
                  the window; an open spell beside.
  runner_s        job seconds (completed_at - started_at, every attempt) of every
                  completed `CI` run created in the window, over the window's
                  merges; one run with no job listing makes it unread.
  tokens          0018's tokens_per_change: the ledger `tokens.tsv` (t, seat_class,
                  tokens) summed over the window, over production merges; a seat
                  class of SEAT_CLASSES with no row in the window makes it unread.
  closure_slip    a round's read (`--round`): over the round's plan pages after its
                  register (the commit first adding dev/audit/rounds/round<N>/JUDGE.json
                  to main), in the window, sampled once a day. A sample is each day's
                  last page with a forecast, days counted from the register
                  (SLIP_SAMPLE_S). The read is the days the forecast closure moved later
                  between consecutive samples (an earlier move pays nothing back), over
                  the days between the first and last sample. Beside it are the samples
                  and pages read, the net move (the last daily sample's forecast less
                  the first's) and pages with no forecast (an UNAVAILABLE page). So are
                  the threshold `closure_slip_ceiling` of dev/audit/config/objective.json
                  (null is undecided), round start to closure in days (the vN.0.0 tag,
                  else the newest forecast) and the round's groups at stage `deferred`.
                  Fewer than two daily samples read no slope: unread.
  unexamined      a round's read: production merges in the window that are no ancestor
                  of any finder baseline the round recorded (every `"baseline_sha"`
                  under dev/audit/rounds/round<N>/ on origin/main), over the window's
                  production merges; beside it the unexamined merges by roster group
                  kind. A baseline that does not resolve makes it unread (a partial
                  ledger), and so does a round with none (no finder pass, no "after
                  the baseline").
  coverage        a round's read, printed once per report and never per week: per dimension the
                  least examined/universe over the steps dev/audit/config/rotation.json lists, from
                  every tracked dev/audit/rounds/round<N>/reports-*.json on origin/main. Two
                  seats of a step sum; one seat reported by several boxes counts its fullest row. A
                  step with no row, a dimension not run and a row whose counts do not close count 0. A
                  seat a report lists as missing and none reports leaves its dimension unread, and
                  rows that state no universe (rounds 9 and 10) leave the round unread. A share is
                  floored to three decimals, so only a whole dimension prints 1.000.
                  THE CARRY (0018's amendment for round 12, the one trimmed round). Where round 12 holds
                  sweep_coverage.json, a `not_reached` cell of a step that ledger holds whole counts
                  as examined if it names a file, and if no file it names and no file its
                  tests/closures.json closure reads changed between the ledger's `from`
                  and the report's baseline. Nothing is carried by a cell naming no file or an
                  ambiguous one. The same holds for a cell holding a word shaped like a file (a
                  slash, a known extension) that resolves to none, a list whose cells do not close
                  the row, and a `whole_scope` dimension. A step reported over fewer cells than the
                  sweep's says so: a universe narrowed to the trim is the false move of 0018 section
                  5.

INPUTS under D, written by `produce`. It reads the completed CI run listing since the
open round's start, split by `created` range when a query hits GitHub's 1000-run cap.
It reads every run's job listing not yet cached at its latest attempt, concluded main
push runs first. A per-run fetch failure skips the run so the rest cache; it is retried once,
and a run that still fails stays uncached so readers stay unread rather than partial. A rate
limit stops fetching after saving progress so the next pass resumes. The files:
  runs.json       [{id, t, c, attempt}] main `CI` push runs (scorecard.py's A lines)
  ci_runs.json    [{id, t, c, attempt, head_sha, event, head_branch, pr, title}] every
                  completed `CI` run; pr is the first pull request the run lists, else
                  null; title its display_title (ci.yml's run-name: the run's kind)
                  (the five fields are loop_ledger.py --runs's: a cause per red run)
  jobs/jobs_<id>.json  {"attempt", "jobs": [{name, conclusion, started_at, completed_at, run_attempt}]}
  merges.tsv      sha, pr, ct, class, tokens, group, entered (scorecard.py's H line)
  entries.json    {"tip", "entered": {group: epoch}} the roster-entry scan's cache
  verdicts.json   review_strength.load's bus;  roster.json  the newest roster
  plans.json      {"<N>": {"tip", "register", "history": [[t, closure epoch or null]]}}
                  rounds N-1 and N's PLAN.html forecast per commit on their state ref
                  handoff/audit-r<N>-plan, scanned from the cached tip; a deleted ref
                  keeps the cached history
  groups.json     {group: {"kind", "stage", "round"}} over every wave-r<N> roster
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import math
import re
import subprocess
import sys
import tarfile
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
CLASSES = ("production", "machinery", "record")
CONCLUDED = ("success", "failure")
SEAT_CLASSES = ("orchestrator", "local", "cloud")
WEEK_S = 7 * 86400
RUN_LIST_CAP = 1000  # GitHub Actions list-workflow-runs caps one filtered query at 1000 results
JOB_RETRY_PASSES = 1
MERGES_MIN = 200  # merges.tsv keeps at least the newest 200, so scorecard's last-50 windows read
ROSTER_PATHS = ("dev/programme/rosters/", ".claude/workflows/")
ADDED = re.compile(r'^\+\s*"group":\s*"([^"]+)"')
GROUP_TRAILER = re.compile(r"^Group:\s*(\S+)\s*$", re.M)
TSV = ("sha", "pr", "ct", "class", "tokens", "group", "entered")
DAY_S = 86400
# closure_slip samples the plan history once a day (each day's last page, days counted from the
# register). Summing the later moves of every page makes the read a function of how often the page
# is committed. In round 10's history it was
# 2.57 days per day over all 563 forecast pages and 1.27 over its 15 daily samples. So only a fixed
# cadence compares rounds.
SLIP_SAMPLE_S = DAY_S
PLAN_REF = "origin/handoff/audit-r{n}-plan"
PLAN_PAGE = "handoff/round{n}/state/PLAN.html"
REGISTER = "dev/audit/rounds/round{n}/JUDGE.json"
# plan_page.py's slots note: "... merge batches, closure <plan.json summary.closure>."
CLOSURE = re.compile(r"merge batches, closure (\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2})?Z)")
BASELINE = re.compile(r'"baseline_sha":\s*"([0-9a-f]{7,40})"')
# git grep -E uses POSIX ERE on BSD/Apple git, where \s matches literal 's'; derive from BASELINE.
BASELINE_ERE = BASELINE.pattern.replace(r"\s", "[[:space:]]")


# A finder's report file, and the cells one grouped `not_reached` item names ("defrost.py: 42 unpinned sites").
REPORTS = re.compile(r"/reports-[^/]*\.json$")
ITEM_CELLS = re.compile(r"\b(\d+) (?:unpinned )?(?:units|mutants|sites|cells)\b")
ROTATION = "dev/audit/config/rotation.json"
SWEEP = "dev/audit/rounds/round{n}/sweep_coverage.json"


def epoch(s: str) -> float:
    return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()


def iso(t: float) -> str:
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%MZ")


def rank(xs: list[float], p: float) -> float:
    """Nearest-rank percentile: the smallest value with at least p of the sample at or below it."""
    s = sorted(xs)
    return s[max(0, math.ceil(p * len(s)) - 1)]


def git(repo: Path, *a: str) -> str:
    return subprocess.run(["git", *a], cwd=repo, capture_output=True, text=True, check=True).stdout


def read_json(path: Path):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return None


# ------------------------------------------------------------------ windows

def tag_time(repo: Path, n: int) -> float | None:
    out = git(repo, "for-each-ref", "--format=%(creatordate:unix)", f"refs/tags/v{n}.0.0").strip()
    return float(out) if out else None


def round_window(repo: Path, n: int, now: float) -> tuple[float, float, str] | None:
    a, b = tag_time(repo, n - 1), tag_time(repo, n)
    if a is None:
        return None
    return a, (b if b is not None else now), ("closed" if b is not None else "open")


def open_round(repo: Path) -> int | None:
    tags = [int(m[1]) for m in re.finditer(r"^v(\d+)\.0\.0$", git(repo, "tag", "-l", "v*.0.0"), re.M)]
    return max(tags) + 1 if tags else None


def weeks(a: float, b: float) -> list[tuple[float, float]]:
    out, t = [], a
    while t < b:
        out.append((t, min(t + WEEK_S, b)))
        t += WEEK_S
    return out


# ------------------------------------------------------------------ reads over D

def load_merges(d: Path) -> list[dict] | None:
    try:
        text = (d / "merges.tsv").read_text()
    except OSError:
        return None
    rows = list(csv.DictReader(io.StringIO(text), delimiter="\t"))
    for r in rows:
        r["ct"] = int(r["ct"])
    return rows


def gate_conclusions(d: Path) -> dict[int, str]:
    """Run id -> the conclusion of its `gate` job at the run's latest listed attempt."""
    out: dict[int, str] = {}
    for f in sorted((d / "jobs").glob("jobs_*.json")) if (d / "jobs").is_dir() else []:
        doc = read_json(f)
        try:
            gates = [j for j in doc["jobs"] if j["name"] == "gate"]
            if gates:
                out[int(f.stem.split("_")[1])] = max(gates, key=lambda j: j.get("run_attempt") or 0)["conclusion"]
        except (TypeError, KeyError, IndexError, ValueError):
            continue
    return out


def lead_lines(rows: list[dict] | None, a: float, b: float) -> list[str]:
    if rows is None:
        return ["lead_time unread (merges.tsv)"]
    out = []
    for cls in CLASSES:
        w = sorted((r for r in rows if r["class"] == cls and a <= r["ct"] < b), key=lambda r: r["ct"])
        latest: dict[str, tuple[int, str]] = {}
        nogroup = batches = batch_groups = 0
        for r in w:
            gs = [g for g in (r.get("group") or "").split(",") if g]
            es = (r.get("entered") or "").split(",") if r.get("group") else []
            if not gs:
                nogroup += 1
                continue
            if len(gs) > 1:
                batches += 1
                batch_groups += len(gs)
            for i, g in enumerate(gs):
                latest[g] = (r["ct"], es[i] if i < len(es) else "")
        hrs = [(ct - int(ent)) / 3600 for ct, ent in latest.values() if ent]
        ahead = sum(1 for h in hrs if h < 0)
        hrs = [h for h in hrs if h >= 0]
        gpb = f"{batch_groups / batches:.1f}" if batches else "-"
        side = (f"{batches} batches, {gpb} groups/batch; "
                f"{nogroup} {cls} merges name no roster group; {ahead} groups entered after their merge")
        if not hrs:
            out.append(f"lead_time {cls} unread (no {cls} group with a roster entry merged in the window; {side})")
        else:
            out.append(f"lead_time {cls} p50 {rank(hrs, 0.5):.1f} h p90 {rank(hrs, 0.9):.1f} h "
                       f"(n={len(hrs)} groups; {side})")
    return out


def green_lines(runs: list | None, gate: dict, a: float, b: float, checks: str) -> list[str]:
    if runs is None:
        return ["product_green unread (runs.json)", "restore unread (runs.json)"]
    seq = sorted((r for r in runs if r["c"] in CONCLUDED), key=lambda r: r["t"])
    w = [r for r in seq if a <= epoch(r["t"]) < b]
    cancelled = sum(r["c"] == "cancelled" and a <= epoch(r["t"]) < b for r in runs)
    if not w:
        return ["product_green unread (no concluded main CI push run in the window)",
                "restore unread (no concluded main CI push run in the window)"]
    blind = [r for r in seq if r["id"] not in gate and epoch(r["t"]) < b]
    if any(a <= epoch(r["t"]) for r in blind):
        why = f"{sum(a <= epoch(r['t']) for r in blind)} of {len(w)} concluded runs have no job listing"
        return [f"product_green unread ({why}: a partial ledger is no read)", f"restore unread ({why})"]
    ok = sum(gate.get(r["id"]) == "success" for r in w)
    green = (f"product_green {ok}/{len(w)} = {100 * ok / len(w):.0f}% (concluded main CI push runs; "
             f"cancelled {cancelled}; gate checks {checks})")
    spells, start = [], None
    for r in (r for r in seq if r["id"] in gate and epoch(r["t"]) < b):
        if gate[r["id"]] != "success" and start is None:
            start = epoch(r["t"])
        elif gate[r["id"]] == "success" and start is not None:
            if epoch(r["t"]) >= a:
                spells.append((epoch(r["t"]) - start) / 3600)
            start = None
    tail = f"; open red spell since {iso(start)}" if start is not None else ""
    if not spells:
        return [green, f"restore no red spell closed in the window ({len(w)} concluded runs read{tail})"]
    return [green, f"restore median {rank(spells, 0.5):.1f} h over {len(spells)} red spells closed in the window "
                   f"(longest {max(spells):.1f} h{tail})"]


def runner_line(d: Path, merges: list | None, a: float, b: float) -> str:
    runs = read_json(d / "ci_runs.json")
    if runs is None or merges is None:
        return "runner_s unread (ci_runs.json or merges.tsv)"
    w = [r for r in runs if a <= epoch(r["t"]) < b]
    m = sum(a <= r["ct"] < b for r in merges)
    if not w or not m:
        return f"runner_s unread ({len(w)} completed CI runs and {m} merges in the window)"
    sec, blind = 0.0, 0
    for r in w:
        doc = read_json(d / "jobs" / f"jobs_{r['id']}.json")
        if not doc or doc.get("attempt") != r["attempt"]:
            blind += 1
            continue
        for j in doc["jobs"]:
            if j.get("started_at") and j.get("completed_at"):
                sec += max(0.0, epoch(j["completed_at"]) - epoch(j["started_at"]))
    if blind:
        return f"runner_s unread ({blind} of {len(w)} CI runs have no job listing at their latest attempt)"
    return f"runner_s {sec / m:.0f} per merge ({sec:.0f} job seconds of {len(w)} CI runs over {m} merges)"


def token_line(d: Path, merges: list | None, a: float, b: float) -> str:
    try:
        rows = list(csv.DictReader(io.StringIO((d / "tokens.tsv").read_text()), delimiter="\t"))
    except OSError:
        return "tokens unread (no token ledger tokens.tsv; R11-PRE-TOKEN-LEDGER builds it)"
    w = [r for r in rows if a <= epoch(r["t"]) < b]
    missing = [c for c in SEAT_CLASSES if not any(r["seat_class"] == c for r in w)]
    prod = sum(r["class"] == "production" and a <= r["ct"] < b for r in merges or [])
    if missing or not prod:
        return f"tokens unread (seat classes with no ledger row: {', '.join(missing) or 'none'}; production merges {prod})"
    total = sum(int(r["tokens"]) for r in w)
    return f"tokens {total / prod:.0f} per production merge (window total {total}; {prod} production merges)"


def slip_line(d: Path, rnd: dict | None, a: float, b: float) -> str:
    if rnd is None:
        return "closure_slip unread (a round's read: --round names the round)"
    n = rnd["n"]
    doc = (read_json(d / "plans.json") or {}).get(str(n))
    if not doc or doc.get("register") is None:
        why = "no plan history in plans.json" if not doc else f"no register: {REGISTER.format(n=n)} is not on main"
        return f"closure_slip unread (round {n}: {why})"
    every = sorted(h for h in doc["history"] if h[0] >= doc["register"] and a <= h[0] < b)
    hist = [h for h in every if h[1] is not None]
    daily = list({(h[0] - doc["register"]) // SLIP_SAMPLE_S: h for h in hist}.values())  # each day's last page
    if len(daily) < 2:
        return (f"closure_slip unread ({len(daily)} daily samples of plan pages with a forecast closure after the "
                f"register in the window; a slope needs two)")
    later = sum(max(0.0, q[1] - p[1]) for p, q in zip(daily, daily[1:])) / DAY_S
    span = (daily[-1][0] - daily[0][0]) / DAY_S
    slip, cap = later / span, rnd.get("ceiling")
    held = ("ceiling unread (objective.json)" if cap == "unread" else "ceiling unset, undecided" if cap is None
            else f"{'within' if slip <= cap else 'over'} the ceiling {cap:g}")
    newest = max((h for h in doc["history"] if h[1] is not None), key=lambda h: h[0])[1]
    close = (rnd["end"], "closed") if rnd["state"] == "closed" else (newest, "forecast")
    groups = read_json(d / "groups.json")
    deferred = ("deferred unread (groups.json)" if groups is None else
                f"{sum(g.get('round') == n and g.get('stage') == 'deferred' for g in groups.values())} groups deferred out")
    return (f"closure_slip {slip:.2f} days per day ({later:.2f} days later over {span:.2f} days of plan history "
            f"after the register, {len(daily)} daily samples of {len(every)} pages; net "
            f"{(daily[-1][1] - daily[0][1]) / DAY_S:+.2f} days; {len(every) - len(hist)} pages without a forecast; "
            f"{held}; round start to closure "
            f"{(close[0] - rnd['start']) / DAY_S:.1f} days ({close[1]}); {deferred})")


def round_baselines(repo: Path, n: int) -> tuple[list[str], list[str]]:
    """Round n's recorded finder baselines on origin/main: (resolved commits, prefixes that resolve to none)."""
    p = subprocess.run(["git", "grep", "-h", "-E", BASELINE_ERE, "origin/main", "--", f"dev/audit/rounds/round{n}/"],
                       cwd=repo, capture_output=True, text=True)
    shas, bad = set(), []
    for s in sorted(set(BASELINE.findall(p.stdout))):
        r = subprocess.run(["git", "rev-parse", "-q", "--verify", f"{s}^{{commit}}"], cwd=repo, capture_output=True, text=True)
        if r.returncode:
            bad.append(s)
        else:
            shas.add(r.stdout.strip())
    return sorted(shas), bad


def unexamined_line(d: Path, rnd: dict | None, merges: list | None, a: float, b: float) -> str:
    if rnd is None:
        return "unexamined unread (a round's read: --round names the round)"
    if merges is None:
        return "unexamined unread (merges.tsv)"
    prod = [r for r in merges if r["class"] == "production" and a <= r["ct"] < b]
    if not prod:
        return "unexamined unread (no production merge in the window)"
    n = rnd["n"]
    shas, bad = round_baselines(rnd["repo"], n)
    if bad:
        return f"unexamined unread ({len(bad)} finder baselines of round {n} resolve to no commit: {', '.join(bad)})"
    if not shas:
        return f"unexamined unread (no finder baseline recorded under dev/audit/rounds/round{n}/ on origin/main)"
    seen = set(git(rnd["repo"], "rev-list", *shas).split())
    un = [r for r in prod if r["sha"] not in seen]
    groups = read_json(d / "groups.json")
    if groups is None:
        kinds = "by kind unread (groups.json)"
    else:
        tally: dict[str, int] = {}
        for r in un:
            gs = [g for g in (r["group"] or "").split(",") if g]
            if len(gs) > 1:
                ks = sorted({(groups.get(g) or {}).get("kind") or "unkinded" for g in gs})
                k = ks[0] if len(ks) == 1 else "mixed"
            else:
                k = (groups.get(r["group"]) or {}).get("kind") or ("no roster group" if not r["group"] else "unkinded")
            tally[k] = tally.get(k, 0) + 1
        kinds = "by kind " + (", ".join(f"{k} {c}" for k, c in sorted(tally.items())) or "none")
    return (f"unexamined {len(un)}/{len(prod)} = {100 * len(un) / len(prod):.0f}% (production merges in the window "
            f"no finder baseline of round {n} contains; {len(shas)} baselines; {kinds})")


# ------------------------------------------------------------------ coverage

def show_json(repo: Path, ref: str, path: str):
    p = subprocess.run(["git", "show", f"{ref}:{path}"], cwd=repo, capture_output=True, text=True)
    return json.loads(p.stdout) if p.returncode == 0 else None


def unchanged_cells(repo: Path, sweep: str, base: str):
    """item -> whether it names one or more files, each unchanged from <sweep> to <base> with every file its closure reads."""
    changed = set(git(repo, "diff", "--name-only", "--no-renames", sweep, base).splitlines())
    closures = (show_json(repo, base, "tests/closures.json") or {}).get("closures") or {}
    stale = changed | {s for s, reads in closures.items() if changed & set(reads)}
    files = changed | set(git(repo, "ls-tree", "-r", "--name-only", base).splitlines())
    paths: dict[str, set] = {}  # a file's bare name -> every file of that name; a full path names itself alone
    for f in files:
        paths.setdefault(f.rpartition("/")[2], set()).add(f)
    paths.update((f, {f}) for f in files)

    exts, bare = {Path(f).suffix for f in files} - {""}, {t for t in paths if "/" not in t and not Path(t).suffix}
    alt = lambda xs: "|".join(map(re.escape, sorted(xs)))
    # a word that reads as a path, a file with a known extension, or an extensionless file's name inside a longer word
    shaped = re.compile(rf"/|(?i:{alt(exts)})(?![A-Za-z0-9])|(?<![A-Za-z0-9])(?:{alt(bare)})(?![A-Za-z0-9])")

    def held(item: str) -> bool:
        words = []
        for w in re.findall(r"[\w./@+-]+", item):
            t = w if w in paths else w.removeprefix("./").rstrip(".")
            if t in paths:
                words.append((t, paths[t]))
            elif shaped.search(w):
                return False
        named = [fs for t, fs in words if t not in bare]
        return bool(named) and all(len(fs) == 1 and not fs & stale for _, fs in words)
    return held


def carried(row: dict, left: int, held) -> int:
    """How many of a row's <left> unexamined cells the sweep's examination still covers."""
    items = row.get("not_reached") or []
    sizes = [1] * len(items) if len(items) == left else [int(m[1]) if (m := ITEM_CELLS.search(i)) else 0 for i in items]
    return sum(k for i, k in zip(items, sizes) if held(i)) if sum(sizes) == left else 0


def coverage_lines(rnd: dict | None) -> list[str]:
    if rnd is None:
        return ["coverage unread (a round's read: --round names the round)"]
    n, repo, ref = rnd["n"], rnd["repo"], "origin/main"
    names = git(repo, "ls-tree", "--name-only", ref, f"dev/audit/rounds/round{n}/").splitlines()
    docs = [show_json(repo, ref, f) for f in names if REPORTS.search(f)]
    seats = [(s, rep) for doc in docs for s, rep in doc["reports"].items() if rep]
    dims = {d: e["steps"] for d, e in (show_json(repo, ref, ROTATION) or {}).items() if isinstance(e, dict) and e.get("steps")}
    if not seats or not dims:
        return [f"coverage unread (round {n}: {len(seats)} finder reports, {len(dims)} dimensions in {ROTATION} on {ref})"]
    if blind := sum("universe" not in c for _, rep in seats for c in rep.get("coverage") or []):
        return [f"coverage unread (round {n}: {blind} step rows state no universe)"]
    # Decision 0018's trim is round 12's alone: no other round carries a sweep.
    sweep = (show_json(repo, ref, SWEEP.format(n=n)) if n == 12 else None) or {"from": None, "whole_scope": [], "steps": {}}
    held: dict = {}
    if sweep["from"]:
        for base in sorted({rep["baseline_sha"] for _, rep in seats}):
            try:
                held[base] = unchanged_cells(repo, sweep["from"], base)
            except subprocess.CalledProcessError:
                return [f"coverage unread (round {n}: the sweep's carry needs {sweep['from'][:10]} and {base[:10]} in this clone)"]
    rows: dict = {}  # step -> seat -> (cells examined or carried, universe, cells carried)
    for seat, rep in seats:
        for c in rep.get("coverage") or []:
            step, un = c["step"], c["universe"] or 0
            ex = c["examined"] or 0
            ex = ex if ex in range(un + 1) else 0
            swept = sweep["steps"].get(step)
            credit = swept and 0 < swept["universe"] == swept["examined"] and step.split(".")[0] not in sweep["whole_scope"]
            more = carried(c, un - ex, held[rep["baseline_sha"]]) if credit else 0
            old = rows.setdefault(step, {}).get(seat, (0, un, 0))
            rows[step][seat] = max(old, (ex + more, un, more), key=lambda v: v[0] / v[1] if v[1] else 0)
    silent = {s for doc in docs for s in doc.get("missing") or []} - {s for s, _ in seats}
    out, full = [], 0
    for d, steps in dims.items():
        if gone := sorted(s for s in silent if s.split("-")[0] == d):
            out.append(f"coverage {d} unread (no report from {', '.join(gone)})")
            continue
        tot = {k: [sum(v) for v in zip(*rows[k].values())] if k in rows else [0, 0, 0] for k in (f"{d}.{s}" for s in steps)}
        least = min(ex / un if un else 0 for ex, un, _ in tot.values())
        full += least == 1
        below = [f"{k} {ex}/{un}" if k in rows else f"{k} no row" for k, (ex, un, _) in tot.items() if ex < un or not un]
        sweeps = {k: (sweep["steps"].get(k) or {}).get("universe") or 0 for k in tot if k in rows}
        parts = [f"{len(steps)} steps"] + [f"{name}: {', '.join(xs)}" for name, xs in (
            ("below 1", below), ("carried from the sweep", [f"{k} {v[2]}" for k, v in tot.items() if v[2]]),
            ("fewer cells than the sweep's", [f"{k} {tot[k][1]} of {u}" for k, u in sweeps.items() if tot[k][1] < u])) if xs]
        out.append(f"coverage {d} {math.floor(least * 1000) / 1000:.3f} ({'; '.join(parts)})")
    stray = sum(len(v) for k, v in rows.items() if k.split(".")[-1] not in dims.get(k.split(".")[0], []))
    return [f"coverage {full}/{len(dims)} dimensions at 1 (round {n}: the least examined/universe over each dimension's steps; "
            f"{sum(len(v) for v in rows.values())} step rows on {ref}"
            + (f"; {stray} name no step of {ROTATION}" if stray else "") + ")"] + out


def window_lines(d: Path, a: float, b: float, checks: str, rnd: dict | None = None) -> list[str]:
    merges = load_merges(d)
    out = []
    if merges is None:
        out.append("merges unread (merges.tsv)")
    else:
        n = {c: sum(r["class"] == c and a <= r["ct"] < b for r in merges) for c in CLASSES}
        out.append(f"merges {sum(n.values())}: " + ", ".join(f"{c} {n[c]}" for c in CLASSES))
    out += lead_lines(merges, a, b)
    out += green_lines(read_json(d / "runs.json"), gate_conclusions(d), a, b, checks)
    out.append(runner_line(d, merges, a, b))
    out.append(token_line(d, merges, a, b))
    out.append(slip_line(d, rnd, a, b))
    out.append(unexamined_line(d, rnd, merges, a, b))
    return out


# ------------------------------------------------------------------ git reads

def gate_checks_at(repo: Path, sha: str) -> int | None:
    """len(REQUIRED["push"]) of tools/ci/gate.py at <sha>, run from an archive of tools/ci there."""
    try:
        blob = subprocess.run(["git", "archive", sha, "tools/ci"], cwd=repo, capture_output=True, check=True).stdout
        with tempfile.TemporaryDirectory() as td:
            with tarfile.open(fileobj=io.BytesIO(blob)) as tf:
                tf.extractall(td, filter="data")
            p = subprocess.run([sys.executable, "-I", "-c", "import sys; sys.path.insert(0, sys.argv[1]); "
                                "import gate; print(len(gate.REQUIRED['push']))", f"{td}/tools/ci"],
                               capture_output=True, text=True, timeout=60)
        return int(p.stdout.strip()) if p.returncode == 0 else None
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, tarfile.TarError, ValueError, OSError):
        return None


def gate_checks(repo: Path | None, a: float, b: float) -> str:
    if repo is None:
        return "unread"
    ends = []
    for t in (a, b):
        sha = git(repo, "rev-list", "-1", "--first-parent", f"--before={int(t)}", "origin/main").strip()
        n = gate_checks_at(repo, sha) if sha else None
        ends.append("unread" if n is None else str(n))
    return f"{ends[0]} at the window's start, {ends[1]} at its end"


def roster_entries(repo: Path, ref: str, cache: dict) -> dict:
    """{"tip", "entered"}: each group's first-adding commit time at <ref>, scanned from the cached tip."""
    tip = git(repo, "rev-parse", ref).strip()
    entered = dict(cache.get("entered") or {})
    old = cache.get("tip")
    span = f"{old}..{tip}" if old and subprocess.run(["git", "merge-base", "--is-ancestor", old, tip],
                                                       cwd=repo).returncode == 0 else tip
    t = None
    for ln in git(repo, "log", "--reverse", "-p", "-U0", "--no-renames", "--format=@@C %ct", span,
                  "--", *ROSTER_PATHS).splitlines():
        if ln.startswith("@@C "):
            t = int(ln[4:])
        elif (m := ADDED.match(ln)) and m[1] not in entered:
            entered[m[1]] = t
    return {"tip": tip, "entered": entered}


def group_of(pr: int | None, branch: str, by_pr: dict, names: set) -> str:
    if pr in by_pr:
        return by_pr[pr]
    k = re.sub(r"^(?:fix|handoff|hotfix)/", "", branch).upper()
    for c in (k, re.sub(r"-P\d+$", "", k)):
        if c in names:
            return c
    return ""


def groups_of(repo: Path, parents: list[str], sha: str, pr: int | None, branch: str,
              by_pr_multi: dict, by_pr: dict, names: set) -> list[str]:
    """Every roster group a merge commit lands: shared resume.pr, Group: trailers in the merge
    or its brought-in commits (`<p1>..<p2>`), else group_of's branch match."""
    found = set(by_pr_multi.get(pr) or ()) if pr is not None else set()
    msg = git(repo, "log", "-1", "--format=%B", sha)
    if len(parents) >= 2:
        msg += "\n" + git(repo, "log", "--format=%B", f"{parents[0]}..{parents[1]}")
    for g in GROUP_TRAILER.findall(msg):
        if g in names:
            found.add(g)
    if found:
        return sorted(found)
    single = group_of(pr, branch, by_pr, names)
    return [single] if single else []


def round_groups(repo: Path, ref: str) -> list[tuple[int, dict]]:
    """(round, group) over every wave-r<N>-groups.json roster at <ref>, oldest round first."""
    import roster_lib
    out = []
    for f in git(repo, "ls-tree", "-r", "--name-only", ref, "dev/programme/rosters/").split():
        if m := re.search(r"wave-r(\d+)-groups\.json$", f):
            try:
                out += [(int(m[1]), g) for g in roster_lib.parse_roster(git(repo, "show", f"{ref}:{f}"), str(repo), f).get("groups", [])
                        if isinstance(g, dict)]
            except (ValueError, subprocess.CalledProcessError):
                continue
    return sorted(out, key=lambda x: x[0])


def rosters_at(repo: Path, ref: str) -> list[dict]:
    return [g for _, g in round_groups(repo, ref)]


def plan_history(repo: Path, n: int, cache: dict) -> dict:
    """Round n's {"tip", "register", "history"}: PLAN.html's forecast closure per commit on its state ref."""
    reg = git(repo, "log", "--diff-filter=A", "--format=%ct", "origin/main", "--", REGISTER.format(n=n)).split()
    out = dict(cache, register=int(reg[-1]) if reg else None)
    tip = subprocess.run(["git", "rev-parse", "-q", "--verify", PLAN_REF.format(n=n) + "^{commit}"], cwd=repo,
                         capture_output=True, text=True).stdout.strip()
    if not tip:
        return out
    old, page = cache.get("tip"), PLAN_PAGE.format(n=n)
    inc = bool(old) and subprocess.run(["git", "merge-base", "--is-ancestor", old, tip], cwd=repo).returncode == 0
    hist = list(cache.get("history") or []) if inc else []
    for ln in git(repo, "log", "--format=%H %ct", f"{old}..{tip}" if inc else tip, "--", page).splitlines():
        sha, t = ln.split()
        m = CLOSURE.search(git(repo, "show", f"{sha}:{page}"))
        hist.append([int(t), epoch(m[1]) if m else None])
    return dict(out, tip=tip, history=sorted(hist, key=lambda h: h[0]))


def merge_rows(repo: Path, since: float, old: list[dict], groups: list[dict], entered: dict) -> list[dict]:
    sys.path.insert(0, str(HERE.parent))
    sys.path.insert(0, str(HERE))
    import machinery_ratchet as mr
    import topic_grammar  # the merge-subject grammar's one owner, shared with merge_train.blast_replay
    cached = {r["sha"]: r["class"] for r in old}
    by_pr: dict[int, str] = {}
    by_pr_multi: dict[int, list[str]] = {}
    for g in groups:
        p = (g.get("resume") or {}).get("pr")
        if isinstance(p, int) and "group" in g:
            by_pr[p] = g["group"]
            by_pr_multi.setdefault(p, []).append(g["group"])
    names = {g["group"] for g in groups if "group" in g}
    rows = []
    for i, ln in enumerate(git(repo, "log", "--first-parent", "--merges", "--format=%H%x09%P%x09%ct%x09%s",
                                "origin/main").splitlines()):
        sha, parents, ct, subj = ln.split("\t", 3)
        if int(ct) < since and i >= MERGES_MIN:
            break
        plist = parents.split()
        m = topic_grammar.MERGE_SUBJECT.match(subj)
        pr, branch = (int(m[1]), m[2]) if m else (None, "")
        cls = cached.get(sha) or mr.diff_stats(str(repo), plist[0], sha)["kind"]
        grp_list = groups_of(repo, plist, sha, pr, branch, by_pr_multi, by_pr, names)
        grp = ",".join(grp_list)
        ent = ",".join(str(entered.get(g) or "") for g in grp_list) if grp_list else ""
        rows.append({"sha": sha, "pr": pr or "", "ct": int(ct), "class": cls, "tokens": branch, "group": grp,
                     "entered": ent})
    return rows[::-1]


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text)
    tmp.replace(path)


def round_closed_at_tip(repo: Path, closed_n: int) -> bool:
    """True when origin/main sits at tag v<closed_n>.0.0 (just stamped, no commit past it)."""
    tip = subprocess.run(["git", "rev-parse", "-q", "--verify", "origin/main^{commit}"],
                         cwd=repo, capture_output=True, text=True).stdout.strip()
    tag = subprocess.run(["git", "rev-parse", "-q", "--verify", f"refs/tags/v{closed_n}.0.0^{{commit}}"],
                         cwd=repo, capture_output=True, text=True).stdout.strip()
    return bool(tip and tag and tip == tag)


def produce(d: Path, repo: Path, gh_repo: str, roster_ref: str | None, paginate=None,
            round_n: int | None = None) -> list[str]:
    """Refresh every input under D; returns the notes it prints (jobs left for the next pass)."""
    sys.path.insert(0, str(HERE))
    sys.path.insert(0, str(HERE.parent.parent / "ci"))
    import roster_lib
    import review_strength
    if paginate is None:
        import ghapi
        paginate = ghapi.paginate
    if round_n is not None:
        w = round_window(repo, round_n, time.time())
        if w is None:
            raise SystemExit(f"round_metrics: round {round_n} unread (no tag v{round_n - 1}.0.0)")
        since, end, state = w
        n = round_n
        until = end if state == "closed" else None
    else:
        n = open_round(repo)
        since = tag_time(repo, n - 1) if n else None
        if since is None:
            raise SystemExit("round_metrics: no v*.0.0 tag, so no open round to read from")
        if round_closed_at_tip(repo, n - 1):
            raise SystemExit(f"round_metrics: origin/main is at stamp tag v{n - 1}.0.0; "
                             f"pass --round {n - 1} to fetch the closed round")
        until = None
    ref = roster_lib.reader_ref(str(repo), roster_ref)
    pairs = round_groups(repo, ref)
    groups = [g for _, g in pairs]
    write(d / "groups.json", json.dumps({g["group"]: {"kind": g.get("kind"), "stage": (g.get("resume") or {}).get("stage"),
                                                      "round": k} for k, g in pairs if "group" in g}, sort_keys=True))
    plans = read_json(d / "plans.json") or {}
    for k in (n - 1, n):
        plans[str(k)] = plan_history(repo, k, plans.get(str(k)) or {})
    write(d / "plans.json", json.dumps(plans, sort_keys=True))
    entries = roster_entries(repo, ref, read_json(d / "entries.json") or {})
    write(d / "entries.json", json.dumps(entries, sort_keys=True))
    rows = merge_rows(repo, since, load_merges(d) or [], groups, entries["entered"])
    write(d / "merges.tsv", "\t".join(TSV) + "\n" + "".join("\t".join(str(r[k]) for k in TSV) + "\n" for r in rows))
    write(d / "roster.json", json.dumps(roster_lib.show_roster(str(repo), ref)))
    bus, _ = review_strength.load(repo, "origin")
    write(d / "verdicts.json", json.dumps({"verdicts": [dict(pr=v["pr"], head=v["head"], kind=v["kind"], cls=v["cls"],
                                                             t=v["t"].isoformat()) for v in bus]}))
    return fetch_runs(d, gh_repo, since, paginate, until=until)


def _ghapi():
    ci_dir = HERE.parent.parent / "ci"
    if ci_dir.is_dir() and str(ci_dir) not in sys.path:
        sys.path.insert(0, str(ci_dir))
    import ghapi
    return ghapi


def _iso_s(t: float) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))


def _list_runs(gh_repo: str, since: float, paginate, until: float | None = None) -> tuple[list[dict], list[str]]:
    """Every completed CI run created in [since, until] (or >= since when open), splitting ranges if capped."""
    path = f"repos/{gh_repo}/actions/workflows/ci.yml/runs"
    created = f"{_iso_s(since)}..{_iso_s(until)}" if until is not None else f">={_iso_s(since)}"
    first = paginate(path, {"created": created, "status": "completed"})
    if len(first) < RUN_LIST_CAP:
        return first, []
    by_id = {r["id"]: r for r in first}
    lo = math.floor(since)
    hi = math.ceil(until) if until is not None else max(math.ceil(epoch(r["created_at"])) for r in first)
    if lo >= hi:
        return first, [f"round_metrics: run listing hit {RUN_LIST_CAP} runs in {_iso_s(lo)}; listing may be capped"]
    mid0 = (lo + hi) // 2
    stack = [(mid0 + 1, hi), (lo, mid0)]
    notes: list[str] = []
    while stack:
        a, b = stack.pop()
        chunk = paginate(path, {"created": f"{_iso_s(a)}..{_iso_s(b)}", "status": "completed"})
        for r in chunk:
            by_id[r["id"]] = r
        if len(chunk) >= RUN_LIST_CAP:
            if any(not (a <= epoch(r["created_at"]) <= b) for r in chunk):
                notes.append(f"round_metrics: run listing ignored created filter at {len(chunk)} runs; listing may be capped")
                break
            if a >= b:
                notes.append(f"round_metrics: run listing hit {RUN_LIST_CAP} runs in {_iso_s(a)}; listing may be capped")
                continue
            mid = (a + b) // 2
            stack.append((mid + 1, b))
            stack.append((a, mid))
    return sorted(by_id.values(), key=lambda r: (r["created_at"], r["id"]), reverse=True), notes


def _fetch_jobs(d: Path, gh_repo: str, ci: list[dict], main: list[dict], paginate) -> list[str]:
    """Fetch every uncached job listing (concluded main push runs first), retrying per-run errors and stopping on RateLimited."""
    ghapi = _ghapi()
    main_ids = {r["id"] for r in main}
    concluded_main = {r["id"] for r in main if r["c"] in CONCLUDED}
    todo = [r for r in ci if (read_json(d / "jobs" / f"jobs_{r['id']}.json") or {}).get("attempt") != r["attempt"]]
    todo.sort(key=lambda r: (0 if r["id"] in concluded_main else 1 if r["id"] in main_ids else 2))
    keep = ("name", "conclusion", "started_at", "completed_at", "run_attempt")
    notes: list[str] = []
    pending = todo
    for attempt in range(JOB_RETRY_PASSES + 1):
        failed: list[dict] = []
        last_err: dict[int, str] = {}
        for i, r in enumerate(pending):
            try:
                jobs = paginate(f"repos/{gh_repo}/actions/runs/{r['id']}/jobs", {"filter": "all"})
            except ghapi.RateLimited as exc:
                left = len(pending) - i + len(failed)
                notes.append(f"round_metrics: rate limited until {exc.reset_epoch}; {left} job listing(s) left for the next pass")
                return notes
            except (ghapi.ApiError, *ghapi.TRANSPORT) as exc:
                failed.append(r)
                last_err[r["id"]] = str(exc)
                continue
            write(d / "jobs" / f"jobs_{r['id']}.json",
                  json.dumps({"attempt": r["attempt"], "jobs": [{k: j.get(k) for k in keep} for j in jobs]}))
        pending = failed
        if not pending:
            return notes
        if attempt == JOB_RETRY_PASSES:
            sample = ", ".join(str(r["id"]) for r in pending[:10])
            more = f" (+{len(pending) - 10} more)" if len(pending) > 10 else ""
            notes.append(f"round_metrics: {len(pending)} job listing(s) failed ({sample}{more}; last: {last_err[pending[-1]['id']]}); ledger stays partial")
    return notes


def fetch_runs(d: Path, gh_repo: str, since: float, paginate, until: float | None = None) -> list[str]:
    """runs.json, ci_runs.json and every job listing not yet cached at a run's latest attempt."""
    listed, notes = _list_runs(gh_repo, since, paginate, until=until)
    narrow = [{"id": r["id"], "t": r["created_at"], "c": r["conclusion"], "attempt": r["run_attempt"]} for r in listed]
    # ci_runs.json alone is widened (loop_ledger.py --runs reads the five fields); runs.json keeps scorecard.py's row
    ci = [{**x, "head_sha": r.get("head_sha"), "event": r.get("event"), "head_branch": r.get("head_branch"),
           "pr": next((q.get("number") for q in r.get("pull_requests") or []), None), "title": r.get("display_title")} for x, r in zip(narrow, listed)]
    main = [x for x, r in zip(narrow, listed) if r["event"] == "push" and r["head_branch"] == "main"]
    write(d / "ci_runs.json", json.dumps(ci))
    write(d / "runs.json", json.dumps(main))
    return notes + _fetch_jobs(d, gh_repo, ci, main, paginate)


def main(argv: list[str]) -> int:
    if argv[:1] == ["--self-test"]:
        import round_metrics_selftest
        tests = Path(argv[argv.index("--tests") + 1]) if "--tests" in argv else HERE.parents[2] / "tests"
        return round_metrics_selftest.run(Path(__file__), "--no-mutants" not in argv, tests)
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("cmd", choices=["report", "produce"])
    ap.add_argument("--dir", required=True, type=Path)
    ap.add_argument("--repo", required=True, type=Path)
    ap.add_argument("--round", type=int)
    ap.add_argument("--since")
    ap.add_argument("--until")
    ap.add_argument("--weeks", action="store_true")
    ap.add_argument("--gh-repo")
    ap.add_argument("--roster-ref")
    a = ap.parse_args(argv)
    if a.cmd == "produce":
        if not a.gh_repo:
            ap.error("produce needs --gh-repo")
        notes = produce(a.dir, a.repo, a.gh_repo, a.roster_ref, round_n=a.round)
        if notes:
            print("\n".join(notes), file=sys.stderr)
            return 1
        return 0
    now = time.time()
    if a.round is not None:
        w = round_window(a.repo, a.round, now)
        if w is None:
            print(f"round {a.round} unread (no tag v{a.round - 1}.0.0 opens it)")
            return 0
        start, end, state = w
        objective = read_json(a.repo / "dev/audit/config/objective.json")
        cap = ((objective.get("thresholds") or {}).get("closure_slip_ceiling") or {}).get("value") if objective else "unread"
        rnd = {"n": a.round, "repo": a.repo, "start": start, "end": end, "state": state, "ceiling": cap}
    elif a.since:
        start, end = epoch(a.since), epoch(a.until) if a.until else now
        state, rnd = "given", None
    else:
        ap.error("report needs --round or --since")
    spans = [(start, end)] + (weeks(start, end) if a.weeks else [])
    for k, (s, e) in enumerate(spans):
        name = "window" if k == 0 else f"week {k}" + (" (short)" if e - s < WEEK_S else "")
        print(f"== {name} {iso(s)} .. {iso(e)} ({state})")
        print("\n".join(window_lines(a.dir, s, e, gate_checks(a.repo, s, e), rnd) + (coverage_lines(rnd) if k == 0 else [])))
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(HERE))
    sys.exit(main(sys.argv[1:]))

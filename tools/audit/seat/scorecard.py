#!/usr/bin/env python3
"""Convergence scorecard: report-only lines, one per signal, each with its null control.

    python3 -I scorecard.py report --dir D --train-log PATH [--repo DIR] [--sweep-record PATH]
    python3 -I scorecard.py --self-test [--no-mutants]

Report-only (R10-MACH-SCORECARD): no line sets an exit code or holds a merge. It
is the baseline from which thresholds can later be set. Read-only on every
input and no GitHub call; the inputs are refreshed by round_metrics.py and an input it
cannot read prints `<line>  unread (<why>)`, never a guessed value.

INPUTS, written by `round_metrics.py produce`, all under D (the beat's
`<state>/scorecard/`) except the train log:
  runs.json      [{id, t, c, attempt}] main `CI` push runs: id, UTC stamp, run conclusion
  jobs/jobs_<id>.json   the run's job listing, every attempt (`{"attempt", "jobs": [{name, conclusion, run_attempt, ...}]}`)
  verdicts.json  {"verdicts": [{pr, head, kind, cls, t}]} review verdicts
  merges.tsv     TSV with columns pr, ct, class, tokens (merge order by ct)
  roster.json    {"groups": [...]} the round's roster
  ../study/work/yield.py  holds `FAMILY = [(name, regex), ...]`, read as a
                 literal (never executed), the class-word to family map of M_first

THE LINES (rule, then the null control the self-test holds it to):
  A_gate   share of the last 20 concluded (success or failure) main runs whose
           job named `gate` concluded success at its latest attempt; a run with no cached job listing
           is `unread`, reported and not guessed.
           NULL: a run whose only failed job is `governance / instrument-self-tests`
           counts green here and red in A_run.
  A_run    share of the same runs whose run conclusion is success.
           NULL: the same run counts red.
  A_prod   share of the same runs whose PRODUCT verdict is green, and A_mach of those whose
  A_mach   MACHINERY is: `tools/ci/gate.py` `status`, loaded by path, over the run's cached
           listing, each job at its latest attempt, under the push class (R11-CARRY-TOOLCHAIN
           part B). A run concluded success is green in both without a listing (the shortcut
           equals the function on its listing, a skipped instrument-self-tests included); a run
           with no listing, or whose verdict is unread, is `unread`, reported and not guessed.
           NULL: a success window prints 100% in both; a run red only in a machinery job
           counts green in A_prod and red in A_mach.
  Y_rev    over the last 50 pull requests by first verdict (the earliest verdict by `t`,
           whatever the order of verdicts.json): share whose first verdict is `merge`.
           NULL: a bus of merge verdicts only prints 100%.
  M_first  same 50: share whose first verdict is `blocked` in a machinery family
           (MACH: carry, body, CI state, merge state, root-cause form, ruling or roster).
           NULL: the same bus prints 0%.
  Y_train  over the last 50 merged pull requests the merge train named: share
           never on a `SKIP #n` or `PARK` line. A pull request the train never
           named is not counted.
           NULL: a log with no SKIP or PARK line prints 100%.
  H        hotfix-token merges among the last 50 code merges (class production
           or instrument), with the production merges among those 50 beside it.
           NO NULL CONTROL: it is a naming measure (a branch token), read with
           that caveat. The study's own text gives it none and none is invented.
  S        size: `machinery_ratchet.py --measure --head origin/main` (its JSON's
           non-production merges per window and churn per 1 000 product lines),
           and machinery lines over product lines from `git grep -c ''` over
           `tools .github .claude dev/governance` against `custom_components blueprints`.
           NULL: a frozen machinery gives a flat or falling ratio (the ratio
           of two unchanged counts is unchanged).
  E        escapes: roster groups whose source is `outside`, hotfix or bug
           groups (group names HOTFIX, or kind bug|hotfix) touching the product
           (`custom_components/`), and `source: user` groups touching the product
           with kind defect, fix or none and `found_by` of `owner` or `outside`
           (excluding any group carrying `escape: false`); how many of both are
           still open (resume.stage not `done`). Beside them are both sets split
           by owning dimension (`owned_by`, card P7), unread while any of them
           has none (loop_ledger.owned_split), and an unread clause while any
           `source: user` group of kind `defect` or `fix` carries neither an
           admissible `found_by` nor `escape: false` (user_escape_unread).
           NULL: a round with no escape adds none.
  C        detection delay: the longest run of consecutive cancelled main runs
           in the last 50 runs (cancelled runs included, ordered by stamp).
           NULL: C is 0 when no main run is cancelled.
  K        seat cost: `recycle` lines of the standing dispatch and triage seats
           in the day's sweep record.
           NULL: K is 0 with no recycle line.
C and K are one row of the study's table and print on one line.
  R        round_metrics.py's reads over the open round (R11-PRE-ROUND-METRICS):
           merges by class, lead_time p50/p90 per class, product_green with the
           gate's check count, restore (time to restore), runner_s and tokens.
           Their rules and null controls are round_metrics.py's; its producer
           (`round_metrics.py produce`) writes every input above but the train log.
           NULL: an empty state dir prints every R line unread.
"""
from __future__ import annotations

import argparse
import ast
import collections
import csv
import importlib.util
import io
import json
import re
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I drops the script's directory
import round_metrics  # noqa: E402

WINDOW_RUNS = 20
#: The one rule splitting a run's jobs into PRODUCT and MACHINERY (tools/ci is no package).
GATE_PY = Path(__file__).resolve().parent.parent.parent / "ci" / "gate.py"  # never raises in a temp copy
GREEN, UNREAD = "green", "unread"  # gate.py's own words, which `status` returns
WINDOW_PRS = 50
WINDOW_MERGES = 50
WINDOW_CANCEL = 50
MACH = {"carry-bookkeeping", "body-bookkeeping", "ci-state", "merge-state", "root-cause-form", "ruling-or-roster"}
RECYCLE = re.compile(r"\brecycle", re.I)
SEATS = re.compile(r"standing[- ](?:dispatch|triage)|\b(?:dispatch|triage)\b", re.I)


def pct(n: int, d: int) -> str:
    return f"{100 * n / d:.0f}%" if d else "n/a"


def family_of(cls: str, fam: list) -> str:
    for name, rx in fam:
        if re.match(rx, cls):
            return name
    return "unmapped"


def load_family(text: str) -> list:
    """FAMILY from yield.py's source, as a literal; nothing is executed."""
    i = text.index("FAMILY = [")
    j = text.index("def fam(", i)
    return ast.literal_eval(text[i:j].split("=", 1)[1].strip())


def concluded(runs: list) -> list:
    """A's window: the last WINDOW_RUNS main runs concluded success or failure, oldest first."""
    return [r for r in sorted(runs, key=lambda r: r["t"]) if r["c"] in ("success", "failure")][-WINDOW_RUNS:]


def line_a(ok: list, gate: dict) -> list[str]:
    """A_gate and A_run over A's window `ok` (`concluded`)."""
    if not ok:
        return ["A_gate  unread (no concluded main run)", "A_run   unread (no concluded main run)"]
    g = collections.Counter("success" if r["c"] == "success" else gate.get(r["id"], "unread") for r in ok)
    read = g["success"] + g["failure"]
    run_ok = sum(r["c"] == "success" for r in ok)
    gate_part = f"{g['success']}/{read} read = {pct(g['success'], read)}" if read else "0/0 read"
    return [f"A_gate  {gate_part}  (unread {g['unread']} of {len(ok)}; window {ok[0]['t']} .. {ok[-1]['t']})",
            f"A_run   {run_ok}/{len(ok)} = {pct(run_ok, len(ok))}"]


def load_gate(path: Path = GATE_PY):
    """`tools/ci/gate.py` loaded by path, or None when it does not load (its pair lines print unread)."""
    try:
        spec = importlib.util.spec_from_file_location("ci_gate", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    except (OSError, ImportError, SyntaxError, AttributeError):  # AttributeError: no spec for the path
        return None
    return mod


def latest_jobs(doc: dict) -> dict:
    """A cached listing (every attempt) as `status`'s input: each job name at its latest attempt,
    (status, conclusion). The cache keeps no status: a job with no conclusion is unfinished."""
    best = {j["name"]: j for j in sorted(doc["jobs"], key=lambda j: j.get("run_attempt") or 0)}  # the latest wins
    return {n: ("completed" if j.get("conclusion") else "in_progress", j.get("conclusion")) for n, j in best.items()}


def run_pairs(d: Path, status) -> dict:
    """Run id -> (PRODUCT, MACHINERY) of its cached listing; runs.json holds main's push runs."""
    out: dict = {}
    for f in sorted((d / "jobs").glob("jobs_*.json")) if (d / "jobs").is_dir() else []:
        try:
            out[int(f.stem.split("_")[1])] = status(latest_jobs(json.loads(f.read_text())), "push")
        except (OSError, TypeError, KeyError, IndexError, ValueError):
            continue
    return out


def line_prod(ok: list, pairs: dict | None) -> list[str]:
    """A_prod and A_mach over A's window `ok` (`concluded`), from `run_pairs`' pairs (None: no gate.py)."""
    if pairs is None or not ok:
        why = "tools/ci/gate.py does not load" if pairs is None else "no concluded main run"
        return [f"A_prod  unread ({why})", f"A_mach  unread ({why})"]
    out = []
    for i, name in enumerate(("A_prod", "A_mach")):
        v = collections.Counter(GREEN if r["c"] == "success" else pairs.get(r["id"], (UNREAD, UNREAD))[i] for r in ok)
        read = len(ok) - v[UNREAD]
        out.append(f"{name}  {v[GREEN]}/{read} read = {pct(v[GREEN], read)}  (unread {v[UNREAD]} of {len(ok)})"
                   if read else f"{name}  0/0 read  (unread {v[UNREAD]} of {len(ok)})")
    return out


def line_review(verdicts: list, fam: list | None) -> list[str]:
    first: dict = {}
    for v in sorted(verdicts, key=lambda v: v["t"]):  # the first verdict is the earliest by t, whatever the file order
        first.setdefault(v["pr"], v)
    last = list(first.values())[-WINDOW_PRS:]
    if not last:
        return ["Y_rev   unread (no verdict)", "M_first unread (no verdict)"]
    n = len(last)
    first_merge = sum(v["kind"] == "merge" for v in last)
    span = f"first verdicts {last[0]['t'][:16]} .. {last[-1]['t'][:16]}"
    y = f"Y_rev   first verdict merge {first_merge}/{n} = {pct(first_merge, n)}  ({span})"
    if fam is None:
        return [y, "M_first unread (no family map)"]
    mf = sum(v["kind"] == "blocked" and family_of(v["cls"], fam) in MACH for v in last)
    return [y, f"M_first {mf}/{n} = {pct(mf, n)}  ({span})"]


def line_train(merged: list[str], train_text: str) -> str:
    skipped, named = set(), set()
    for ln in train_text.splitlines():
        m = re.match(r"SKIP #(\d+)", ln)
        if m:
            skipped.add(m[1])
        if ln.startswith("PARK"):
            skipped |= set(re.findall(r"#(\d{4})", ln)[:1])
        if re.match(r"(BATCH|SKIP|PARK|MERGED|ADMIT|ALREADY)", ln):
            named |= set(re.findall(r"#(\d{4})", ln))
    tn = [p for p in merged if p in named][-WINDOW_MERGES:]
    clean = sum(p not in skipped for p in tn)
    return f"Y_train never skipped or parked {clean}/{len(tn)} = {pct(clean, len(tn))}  (last {WINDOW_MERGES} train-named merged PRs)"


def line_hotfix(rows: list[dict]) -> str:
    code = [r for r in rows if r["class"] in ("production", "instrument")][-WINDOW_MERGES:]
    hot = sum("hotfix" in r["tokens"] for r in code)
    prod = sum(r["class"] == "production" for r in code)
    return (f"H       hotfix-token merges {hot}/{len(code)} of the last {WINDOW_MERGES} code merges; "
            f"production merges among them {prod}  (naming measure, no null control)")


USER_ESCAPE_KINDS = ("defect", "fix")
USER_ESCAPE_FOUND_BY = ("owner", "outside")
NO_ESCAPE_KEY = "escape"


def _touches_product(x: dict) -> bool:
    return any(str(f).startswith("custom_components/") for f in (x.get("files") or []))


def _is_no_escape(x: dict) -> bool:
    return x.get(NO_ESCAPE_KEY) is False


def _user_escape(x: dict) -> bool:
    return (x.get("source") == "user"
            and x.get("kind") in (None, *USER_ESCAPE_KINDS)
            and _touches_product(x)
            and x.get("found_by") in USER_ESCAPE_FOUND_BY)


def escape_sets(groups: list[dict]) -> tuple[list, list]:
    """Line E's two sets, which loop_ledger.py reads as the escapes: outside groups, and
    hotfix, bug, or owner/outside-found user groups touching the product (excluding any
    group carrying `escape: false`)."""
    kept = [x for x in groups if not _is_no_escape(x)]
    out = [x for x in kept if x.get("source") == "outside"]
    ph = [x for x in kept if (("HOTFIX" in x["group"] or x.get("kind") in ("bug", "hotfix"))
                              and _touches_product(x)) or _user_escape(x)]
    return out, ph


def user_escape_unread(groups: list[dict], found_ok=None) -> list[dict]:
    """User groups of kind defect or fix carrying neither an admissible found_by nor `escape: false`."""
    ok = found_ok or (lambda g: isinstance(g.get("found_by"), str) and bool(g["found_by"].strip()))
    return [x for x in groups
            if x.get("source") == "user"
            and x.get("kind") in USER_ESCAPE_KINDS
            and not _is_no_escape(x)
            and not ok(x)]


def _loop_ledger():
    """loop_ledger, imported here so this module's mutant copies, which run without their
    siblings, still load: there it returns None."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I drops the script's directory
    try:
        import loop_ledger
    except ImportError:
        return None
    return loop_ledger


def owned_split(groups: list[dict]) -> str:
    """loop_ledger.owned_split, imported here so this module's mutant copies, which run
    without their siblings, still load: there the split prints unread."""
    ll = _loop_ledger()
    if ll is None:
        return "by owning dimension unread (no loop_ledger.py beside scorecard.py)"
    return ll.owned_split(groups, {x.get("group") for x in groups})


def line_escapes(groups: list[dict]) -> str:
    out, ph = escape_sets(groups)
    openn = sum((x.get("resume") or {}).get("stage") != "done" for x in out + ph)
    ll = _loop_ledger()
    split = (ll.owned_split(groups, {x.get("group") for x in groups}) if ll
             else "by owning dimension unread (no loop_ledger.py beside scorecard.py)")
    ugap = user_escape_unread(groups, found_ok=ll.found_by_ok if ll else None)
    tail = (f"; unread ({len(ugap)} groups of kind defect or fix from a user carry no found_by)"
            if ugap else "")
    return (f"E       roster groups from outside reports {len(out)}; hotfix, bug or user-reported escape groups "
            f"touching the product {len(ph)}; open among both {openn}; {split}{tail}")


def cancel_streak(runs: list) -> int:
    best = cur = 0
    for r in sorted(runs, key=lambda r: r["t"])[-WINDOW_CANCEL:]:
        cur = cur + 1 if r["c"] == "cancelled" else 0
        best = max(best, cur)
    return best


def recycle_count(record: str) -> int:
    return sum(bool(RECYCLE.search(ln) and SEATS.search(ln)) for ln in record.splitlines())


def line_ck(runs: list | None, record: str | None) -> str:
    c = f"C {cancel_streak(runs)}" if runs is not None else "C unread"
    k = f"K {recycle_count(record)}" if record is not None else "K unread"
    return f"C, K    {c}; {k}  (longest cancelled main-run streak; recycle lines of the dispatch and triage seats)"


def sh_out(argv: list[str], cwd: Path) -> tuple[int, str]:
    try:
        p = subprocess.run(argv, cwd=cwd, capture_output=True, text=True, timeout=600)
    except (OSError, subprocess.TimeoutExpired) as e:
        return 127, str(e)
    return p.returncode, p.stdout


def count_lines(repo: Path, paths: list[str], run=sh_out) -> int | None:
    rc, out = run(["git", "grep", "-c", "", "origin/main", "--", *paths], repo)
    if rc not in (0, 1):
        return None
    return sum(int(ln.rsplit(":", 1)[1]) for ln in out.splitlines() if ":" in ln and ln.rsplit(":", 1)[1].isdigit())


def line_size(repo: Path, run=sh_out) -> list[str]:
    rc, out = run([sys.executable, "-I", "tools/audit/machinery_ratchet.py", "--measure", "--head", "origin/main"], repo)
    mach = count_lines(repo, ["tools", ".github", ".claude", "dev/governance"], run)
    prod = count_lines(repo, ["custom_components", "blueprints"], run)
    try:
        m = json.loads(out) if rc == 0 else None
        lines = [f"S       non-production merges {m['nonproduction_merges']} per {m['window']}; "
                 f"churn {m['churn_per_kilo_product_lines']} per 1 000 product lines"]
    except (ValueError, KeyError, TypeError):
        lines = ["S       ratchet unread"]
    if mach is None or not prod:
        lines.append("S       machinery/product unread")
    else:
        lines.append(f"S       machinery {mach} / product {prod} = {mach / prod:.2f}")
    return lines


def rd(path: Path):
    try:
        return path.read_text()
    except OSError:
        return None


def report(d: Path, train_log: Path, repo: Path | None, record: Path | None, run=sh_out, now: float | None = None,
           gate_py: Path = GATE_PY) -> list[str]:
    out: list[str] = []
    now = time.time() if now is None else now

    def load(name):
        t = rd(d / name)
        try:
            return None if t is None else json.loads(t)
        except ValueError:
            return None

    runs = load("runs.json")
    gate = round_metrics.gate_conclusions(d)
    ok = concluded(runs) if runs else None
    out += line_a(ok, gate) if runs else ["A_gate  unread (runs.json)", "A_run   unread (runs.json)"]
    ci = load_gate(gate_py)
    out += (line_prod(ok, run_pairs(d, ci.status) if ci else None) if runs
            else ["A_prod  unread (runs.json)", "A_mach  unread (runs.json)"])
    v = load("verdicts.json")
    ytxt = rd(d.parent / "study" / "work" / "yield.py")
    try:
        fam = load_family(ytxt) if ytxt else None
    except (ValueError, SyntaxError):
        fam = None
    out += line_review(v["verdicts"], fam) if v else ["Y_rev   unread (verdicts.json)", "M_first unread (verdicts.json)"]
    mt, tt = rd(d / "merges.tsv"), rd(train_log)
    rows = sorted(csv.DictReader(io.StringIO(mt), delimiter="\t"), key=lambda r: int(r["ct"])) if mt else None
    out.append(line_train([r["pr"] for r in rows if r["pr"]], tt) if rows is not None and tt is not None
               else "Y_train unread (merges.tsv or train log)")
    out.append(line_hotfix(rows) if rows is not None else "H       unread (merges.tsv)")
    out += line_size(repo, run) if repo else ["S       unread (no checkout)"]
    ro = load("roster.json")
    out.append(line_escapes(ro["groups"]) if ro else "E       unread (roster.json)")
    out.append(line_ck(runs, rd(record) if record else None))
    return out + line_round(d, repo, now)


def line_round(d: Path, repo: Path | None, now: float) -> list[str]:
    """round_metrics' reads over the open round: lead time per class, product_green, restore, runner and tokens."""
    n = round_metrics.open_round(repo) if repo else None
    w = round_metrics.round_window(repo, n, now) if n else None
    if w is None:
        return ["R       unread (no checkout, or no v*.0.0 tag opens a round)"]
    head = f"R       round {n} {round_metrics.iso(w[0])} .. {round_metrics.iso(w[1])} ({w[2]})"
    return [head] + ["R       " + ln for ln in round_metrics.window_lines(d, w[0], w[1], round_metrics.gate_checks(repo, w[0], w[1]))]


def main(argv: list[str]) -> int:
    if argv[:1] == ["--self-test"]:
        import scorecard_selftest
        return scorecard_selftest.run(Path(__file__), GATE_PY, mutants="--no-mutants" not in argv)
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("cmd", choices=["report"])
    ap.add_argument("--dir", required=True, type=Path)
    ap.add_argument("--train-log", required=True, type=Path)
    ap.add_argument("--repo", type=Path)
    ap.add_argument("--sweep-record", type=Path)
    a = ap.parse_args(argv)
    print("\n".join(report(a.dir, a.train_log, a.repo, a.sweep_record)))
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    sys.exit(main(sys.argv[1:]))

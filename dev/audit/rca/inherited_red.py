#!/usr/bin/env python3
"""Is a pull-request head's required red (or in-flight unit) inherited from the main its CI merged?

    python3 -I dev/audit/rca/inherited_red.py <checkout> <head-sha> [--at ISO] [--repo R]
    python3 -I dev/audit/rca/inherited_red.py --self-test

The R11-CIRED-INHERITED overlay (dev/audit/rca/R11-CIRED-INHERITED.md). A
`pull_request` run tests the merge of the head into main AS IT WAS WHEN THE RUN
WAS CREATED, and a re-run (`rerun-failed-jobs`) keeps that merge commit. So a
head whose run merged a main commit B that is itself red on a unit family F
(`tests / fast` for `tests / fast (3.14, 1/4)`) will read red on F whatever its
own diff does, and a re-run reproduces it after main is fixed.

For each ci.yml run at <head> created at or before --at (default now): B is the
first-parent `origin/main` commit with the latest committer time at or before
the run's creation. F's state at B is B's own push run for F, or, where that is
cancelled, absent or unconcluded at --at, the nearest first-parent ancestor's
(at most WALK commits). A red counts only when REPRODUCED: F is red on a second
first-parent main commit within WALK of it, so one flaky main red (11-26
dbdc71fa, `stress.py`, green on both neighbours) is not inherited.
A head family is "not green" when any of its jobs concluded red, is unfinished,
or finished after --at (in flight at that moment). `tests / fast` is scoped on
a pull request, so its red at B is the head's only where a script red in B's
fast logs (`FAILED python3 tests/<x>.py`) is in the head's scope, measured by
`tests/closure.py select --files` over the head's diff against its merge base
with B (the checkout's recorded closures) plus tests/run.sh's run_always
scripts; an unread scope or log counts as reached and prints `scope=unread`.

    INHERITED <family> base=<B> red-at=<C> tip=<green|red|unread>   rc 1
    CLEAR                                                          rc 0
    UNREAD <why>                                                   rc 2 (never CLEAR)

`tip=green` means main's tip at --at is green on F: the repair is a fresh run
against the current main (a merge of origin/main, or `ci_rerun.py --dispatch`),
never `rerun-failed-jobs`, which re-tests B.
"""
from __future__ import annotations

import contextlib
import io
import json
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

REPO = "tvofi/heatpump_optimizer"
RED = frozenset({"failure", "timed_out", "startup_failure", "action_required"})
GREEN = frozenset({"success", "skipped", "neutral"})
WALK = 10
WORKFLOW = ".github/workflows/ci.yml"
FAST = "tests / fast"  # the one scoped family: tests/run.sh runs only what the diff reaches


def family(name: str) -> str:
    """`tests / fast (3.14, 1/4)` -> `tests / fast`; a name with no matrix suffix is itself."""
    return re.sub(r"\s*\(.*\)\s*$", "", name or "")


def when(stamp: "str | None") -> "datetime | None":
    if not stamp:
        return None
    try:
        return datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    except ValueError:
        return None


def family_states(check_runs, at: "datetime | None" = None) -> "dict[str, str]":
    """Per family at a MAIN commit, as concluded by <at>: red if any job concluded red,
    green if every job concluded green, else unknown (cancelled, absent or unfinished)."""
    out: dict[str, set] = {}
    for c in check_runs:
        done = when(c.get("completed_at"))
        late = at is not None and (done is None or done > at)
        out.setdefault(family(c.get("name")), set()).add(None if late else c.get("conclusion"))
    res = {}
    for f, cs in out.items():
        res[f] = "red" if cs & RED else ("green" if cs and cs <= GREEN else "unknown")
    return res


def head_not_green(check_runs, at: datetime) -> "set[str]":
    """Families at the HEAD with a job red, unfinished, or finished after <at>."""
    bad = set()
    for c in check_runs:
        done = when(c.get("completed_at"))
        if c.get("status") != "completed" or done is None or done > at or c.get("conclusion") in RED:
            bad.add(family(c.get("name")))
    return bad


def main_at(first_parent, t: datetime) -> "str | None":
    """first_parent: [(sha, committer datetime)] newest first. The tip at time t."""
    for sha, ct in first_parent:
        if ct <= t:
            return sha
    return None


def base_state(first_parent, base: str, fam: str, read_runs, at=None) -> "tuple[str, str | None]":
    """(F's state, the commit it was read at) from <base>, walking first-parent ancestors
    past cancelled/absent/unconcluded reads."""
    shas = [s for s, _ in first_parent]
    if base not in shas:
        return "unknown", None
    for sha in shas[shas.index(base):shas.index(base) + WALK]:
        st = family_states(read_runs(sha), at).get(fam, "unknown")
        if st != "unknown":
            return st, sha
    return "unknown", None


def reproduced(first_parent, base: str, fam: str, read_runs, at) -> bool:
    """Is F red, as concluded by <at>, on a SECOND first-parent main commit within WALK of
    <base> (either side, committed by <at>)? One red main commit between greens is a
    flake, not a red the head inherits (the 11-26 dbdc71fa `stress.py` read)."""
    shas = [s for s, t in first_parent if t <= at]
    if base not in shas:
        return False
    i = shas.index(base)
    window = shas[max(0, i - WALK):i + WALK]
    return sum(family_states(read_runs(s), at).get(fam) == "red" for s in window) >= 2


def judge(head_runs, ci_runs, first_parent, at: datetime, read_runs, reaches):
    """-> (rc, lines). head_runs: head check runs; ci_runs: the head's pull_request ci.yml runs.
    reaches(red_sha, fam, merged_main) -> True, False, or None (unread, counted as reached):
    does the head's scoped gate run what is red at red_sha (a PR run is scoped, so a red
    script on main is inherited only where the head's scope selects it)."""
    bad = head_not_green(head_runs, at)
    if not bad:
        return 0, ["CLEAR"]
    runs = [r for r in ci_runs if (when(r.get("created_at")) or at) <= at]
    lines, tip = [], main_at(first_parent, at)
    for r in sorted(runs, key=lambda r: r["created_at"]):
        b = main_at(first_parent, when(r["created_at"]))
        if b is None:
            return 2, [f"UNREAD no main commit before run {r.get('id')}"]
        for fam in sorted(bad):
            st, red_sha = base_state(first_parent, b, fam, read_runs, at)
            if st != "red" or not reproduced(first_parent, red_sha, fam, read_runs, at):
                continue
            hit = reaches(red_sha, fam, b)
            if hit is False:
                continue
            ts = base_state(first_parent, tip, fam, read_runs, at)[0] if tip else "unknown"
            ln = (f"INHERITED {fam} base={b[:10]} red-at={red_sha[:10]} tip={ {'unknown': 'unread'}.get(ts, ts)}"
                  f"{' scope=unread' if hit is None else ''}")
            if ln not in lines:
                lines.append(ln)
    return (1, lines) if lines else (0, ["CLEAR"])


# ------------------------------------------------------------------ live reads

def gh(path: str):
    p = subprocess.run(["gh", "api", "--paginate", path], capture_output=True, text=True, timeout=120)
    if p.returncode:
        raise OSError(f"gh api {path}: {(p.stderr or p.stdout).strip()[:160]}")
    out, dec, s = [], json.JSONDecoder(), p.stdout.strip()
    i = 0
    while i < len(s):  # --paginate concatenates one JSON object per page
        obj, j = dec.raw_decode(s, i)
        out.append(obj)
        i = j
        while i < len(s) and s[i].isspace():
            i += 1
    return out


def live(checkout: str, head: str, at: datetime, repo: str):
    cache: dict[str, list] = {}

    def read_runs(sha):
        if sha not in cache:
            cache[sha] = [c for pg in gh(f"repos/{repo}/commits/{sha}/check-runs?per_page=100")
                          for c in pg["check_runs"]]
        return cache[sha]

    head_runs = [c for c in read_runs(head) if c.get("conclusion") != "skipped" or c.get("status") != "completed"]
    head_runs = [c for c in head_runs if family(c.get("name")).startswith(("tests / ", "governance / "))]
    ci_runs = [r for pg in gh(f"repos/{repo}/actions/runs?head_sha={head}&per_page=100")
               for r in pg["workflow_runs"] if r.get("path") == WORKFLOW and r.get("event") == "pull_request"]
    log = subprocess.run(["git", "-C", checkout, "log", "--first-parent", "--format=%H %cI", "-n", "400", "origin/main"],
                         capture_output=True, text=True)
    if log.returncode:
        raise OSError("cannot read origin/main's first-parent history")
    fp = [(s, when(t)) for s, t in (ln.split() for ln in log.stdout.splitlines())]
    scripts: dict[str, "set | None"] = {}

    def red_scripts(sha, fam):
        """The `FAILED python3 tests/<x>.py` lines of <sha>'s red <fam> jobs; None if none parse."""
        if (sha, fam) not in scripts:
            got = set()
            for c in read_runs(sha):
                if family(c.get("name")) == fam and c.get("conclusion") in RED:
                    p = subprocess.run(["gh", "api", f"repos/{repo}/actions/jobs/{c['id']}/logs"],
                                       capture_output=True, text=True, timeout=180)
                    got |= set(re.findall(r"FAILED python3 (tests/[\w./-]+\.py)", p.stdout))
            scripts[(sha, fam)] = got or None
        return scripts[(sha, fam)]

    def reaches(red_sha, fam, merged_main):
        if fam != FAST:
            return True  # an unscoped family: its red at main is the head's
        red = red_scripts(red_sha, fam)
        if red is None:
            return None
        sel = scope(checkout, merged_main, head)
        return None if sel is None else (sel == "FULL" or bool(red & sel))

    return judge(head_runs, ci_runs, fp, at, read_runs, reaches)


def run_always(checkout: str) -> "set[str]":
    """The scripts tests/run.sh runs whatever the scope: its `run_always "$PYTHON" tests/x.py` lines."""
    try:
        text = open(f"{checkout}/tests/run.sh", encoding="utf-8").read()
    except OSError:
        return set()
    return set(re.findall(r'run_always "\$PYTHON" (tests/[\w./-]+\.py)', text))


def scope(checkout: str, merged_main: str, head: str) -> "set[str] | str | None":
    """The scripts the head's scoped gate runs on its merge with <merged_main>, measured by
    tests/closure.py select over the checkout's recorded closures; "FULL" for MODE: FULL."""
    mb = subprocess.run(["git", "-C", checkout, "merge-base", merged_main, head], capture_output=True, text=True)
    if mb.returncode:
        return None
    files = subprocess.run(["git", "-C", checkout, "diff", "--name-only", mb.stdout.strip(), head],
                           capture_output=True, text=True)
    if files.returncode:
        return None
    with tempfile.TemporaryDirectory() as d:
        p = subprocess.run([sys.executable, "tests/closure.py", "select", "--files", *files.stdout.split(),
                            "--workdir", d], cwd=checkout, capture_output=True, text=True)
        try:
            txt = open(f"{d}/scope.txt", encoding="utf-8").read()
            run = open(f"{d}/scope.run", encoding="utf-8").read().split()
        except OSError:
            return None
    if "MODE: FULL" in txt:
        return "FULL"
    if "MODE: SCOPED" not in txt or p.returncode not in (0, 1):
        return None
    return set(run) | run_always(checkout)


# ------------------------------------------------------------------ self-test

def self_test() -> int:
    fails = 0

    def check(name, cond):
        nonlocal fails
        print(("  ok   " if cond else "  FAIL ") + name)
        fails += not cond

    T = lambda s: when(f"2026-11-28T{s}Z")  # noqa: E731
    fp = [("c" * 40, T("21:52:16")), ("b" * 40, T("19:14:17")), ("s" * 40, T("19:00:48")), ("a" * 40, T("16:47:02")),
          ("g" * 40, T("14:40:04"))]
    def mr(name, concl, done):
        return {"name": name, "conclusion": concl, "completed_at": f"2026-11-28T{done}Z"}
    main_runs = {"c" * 40: [mr("tests / fast (3.14, 1/2)", "success", "22:00:00")],
                 "b" * 40: [mr("tests / fast (3.14, 1/4)", "failure", "20:00:00")],
                 "s" * 40: [mr("tests / fast (3.14, 1/4)", "cancelled", "19:15:00")],
                 "a" * 40: [mr("tests / fast (3.14, 1/4)", "failure", "17:01:00")],
                 "g" * 40: [mr("tests / fast (3.14, 1/4)", "success", "15:00:00"),
                            mr("tests / closures", "failure", "15:00:00")]}
    rr = lambda sha: main_runs.get(sha, [])  # noqa: E731
    inflight = [{"name": "tests / fast (3.14, 1/4)", "status": "in_progress", "conclusion": None, "completed_at": None}]
    green = [{"name": "tests / fast (3.14, 1/4)", "status": "completed", "conclusion": "success",
              "completed_at": "2026-11-28T20:10:00Z"}]
    run_b = [{"id": 1, "created_at": "2026-11-28T19:26:48Z"}]
    run_c = [{"id": 2, "created_at": "2026-11-28T22:10:00Z"}]
    run_g = [{"id": 3, "created_at": "2026-11-28T15:00:00Z"}]
    yes, no, unread = (lambda *a: True), (lambda *a: False), (lambda *a: None)  # noqa: E731
    rc, out = judge(inflight, run_b, fp, T("20:05:10"), rr, yes)
    check("#3941's shape: fast in flight on a run that merged red main b, scope reaches its red -> INHERITED, tip red",
          rc == 1 and out == [f"INHERITED tests / fast base={'b'*10} red-at={'b'*10} tip=red"])
    rc, out = judge(inflight, run_b, fp, T("23:59:00"), rr, yes)
    check("the re-run shape: same run after main went green -> INHERITED with tip=green (a fresh run repairs)",
          rc == 1 and "tip=green" in out[0])
    rc, out = judge(inflight, run_b, fp, T("20:05:10"), rr, no)
    check("null (#3952's shape): red base, but the head's scope selects none of its red scripts -> CLEAR", rc == 0)
    rc, out = judge(inflight, run_b, fp, T("20:05:10"), rr, unread)
    check("an unread scope or red-script read counts as reached and says so, never CLEAR",
          rc == 1 and out[0].endswith("scope=unread"))
    rc, out = judge(inflight, run_c, fp, T("22:20:00"), rr, yes)
    check("null: a run that merged green main c is CLEAR though fast is in flight", rc == 0 and out == ["CLEAR"])
    rc, out = judge(green, run_b, fp, T("20:30:00"), rr, yes)
    check("null: a head green on fast is CLEAR even on a red base", rc == 0)
    rc, out = judge(inflight, run_g, fp, T("15:30:00"), rr, yes)
    check("null: base red on another family (closures) does not make fast inherited", rc == 0)
    rc, out = judge(inflight, [{"id": 4, "created_at": "2026-11-28T19:05:00Z"}], fp, T("20:30:00"), rr, yes)
    check("walk: a cancelled base read walks to its red parent a", rc == 1 and f"base={'s'*10} red-at={'a'*10}" in out[0])
    rc, out = judge(inflight, run_b, fp, T("19:30:00"), rr, yes)
    check("replay honesty: b's red concluded after --at is unread there, and a's red alone is unreproduced -> CLEAR",
          rc == 0)
    flaky = dict(main_runs)
    flaky["a" * 40] = [mr("tests / fast (3.14, 1/4)", "success", "17:01:00")]
    flaky["s" * 40] = [mr("tests / fast (3.14, 1/4)", "success", "19:15:00")]
    rc, out = judge(inflight, run_b, fp, T("20:05:10"), lambda sha: flaky.get(sha, []), yes)
    check("null (11-26 dbdc71fa's shape): one red main commit between greens is a flake, CLEAR", rc == 0)
    rc, out = judge(inflight, [{"id": 5, "created_at": "2026-11-27T00:00:00Z"}], fp, T("19:30:00"), rr, yes)
    check("unreadable: a run older than the history read is UNREAD rc 2, never CLEAR", rc == 2)
    check("run_always reads tests/run.sh's always-run scripts", "tests/layout.py" in run_always("."))
    check("family strips the matrix suffix only", family("tests / fast (3.14, 1/4)") == "tests / fast" and family("gate") == "gate")
    def stubbed(answer, call):
        """<call> with subprocess.run answering <answer>(cmd) -> (rc, stdout): what it returned or raised."""
        held = subprocess.run
        subprocess.run = lambda cmd, **k: subprocess.CompletedProcess(cmd, *answer(cmd), "boom")
        try:
            return call()
        except Exception as e:
            return f"{type(e).__name__}: {e}"
        finally:
            subprocess.run = held

    got = stubbed(lambda cmd: (1, ""), lambda: gh("repos/x"))
    check("gh() refuses a non-zero gh exit, naming the path", got == "OSError: gh api repos/x: boom")
    check("null: gh() returns both of two concatenated pages",
          stubbed(lambda cmd: (0, '{"a": 1}\n{"a": 2}\n'), lambda: gh("repos/x")) == [{"a": 1}, {"a": 2}])
    empty = '{"check_runs": [], "workflow_runs": []}'
    got = stubbed(lambda cmd: (1, "") if cmd[0] == "git" else (0, empty),
                  lambda: live(".", "h" * 40, T("20:00:00"), REPO))
    check("live() refuses an unreadable origin/main history",
          got == "OSError: cannot read origin/main's first-parent history")
    printed = io.StringIO()
    with contextlib.redirect_stdout(printed):
        rc = stubbed(lambda cmd: (1, ""), lambda: main([".", "h" * 40]))
    check("main prints such a refusal as UNREAD and returns 2",
          rc == 2 and printed.getvalue().startswith("UNREAD gh api "))
    print(f"inherited_red self-test: {'OK' if not fails else f'{fails} FAILED'}")
    return 1 if fails else 0


def main(argv) -> int:
    if argv[:1] == ["--self-test"]:
        return self_test()
    if len(argv) < 2:
        print(__doc__)
        return 2
    checkout, head, rest = argv[0], argv[1], argv[2:]
    at, repo = datetime.now(timezone.utc), REPO
    while rest:
        k, v, rest = rest[0], rest[1], rest[2:]
        if k == "--at":
            at = when(v)
        elif k == "--repo":
            repo = v
    try:
        rc, lines = live(checkout, head, at, repo)
    except (OSError, subprocess.TimeoutExpired, ValueError, KeyError) as e:
        rc, lines = 2, [f"UNREAD {e}"]
    print("\n".join(lines))
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

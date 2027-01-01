#!/usr/bin/env python3
"""Predict, from the three-dot diff alone, the CI reds a fixer's head will meet.

WHY THIS EXISTS. Round 9's fix heads went to review and were then reddened by
two jobs whose repair a static read of the tree could have named first. One was
`closures` (a file no closure lists, a new import an existing closure does not
list, a new harness the INERT-read table does not list). The other was
`mutation` (a site the diff adds with no pin). The autofix jobs meant to repair
them repaired none of the twenty runs measured on this round's eight fix pull
requests (R9-RO-11's pre-study, in its PR body), so the red reached a
reviewer's head every time. That premise no longer holds for INERT READS: since
#2049 (R9-CI-1) `closures-autofix` merges them, and since #2129 a scoped run
re-records the reading script, so the bot repairs one after the push (run
38296697023: scoped, `AUTOFIX: changed`). It still refuses before the push,
because that repair costs a red `closures` run and a bot commit on the
reviewer's head. `--apply-inert` writes the entry the recording would. For a
child process's read (harness_headers' scan) that is the one repair a Darwin
seat can make, since only Linux `strace` sees it
(dev/audit/rca/R10-RCA-INERT-PREDICT.md). Several arms call CI's own functions:
UNCLASSIFIED (`closure.orphan_files`), the INERT test inside the closure arms
(`closure.is_inert`), ADDED UNPINNED (`mutation_table`'s source-only ratchet),
REF PRIVACY and LAYOUT. LAYOUT is `layout.guard`, the guard `fast` runs, which
refuses a diff re-adding a moved path or citing one. It is #2554's
forward-carry, since `prepr.sh` ran it and `body_push.sh`, which ran
the predictor alone, did not. REF PRIVACY makes the registry and content checks of
`ref_privacy.py --check` (`instrument-self-tests`), which no local path ran
(dev/audit/rca/R10-RCA-2671-WAVE-SCRIPT.md). Its identity is the runner's
home alone, which CI's own run drops as public. CI's run judges by the uid, host
names and owner-only ids as well. The path shapes are judged in both.
Others run what CI runs: WIRING (`selftest_wiring.py --check`, the same job),
AGREEMENT, GRADER, the seat mutant drivers' `--self-test` and STEP REPLAY (a
step's run text). SELFTEST SCOPE does not: it runs `selftest_scope.py precheck`,
a seat-side command no workflow runs, where CI runs `check --traces`. No local
path ran WIRING the way CI does, so a diff adding a self-testing tool to
`tools/` left it to CI (#2870's `review_packet.py`). AGREEMENT is
`wave-script`'s agreement lane under the base's copy, as the pull request is
graded, where `prepr.sh` step 3f4 runs the head's. GRADER is each program a
job that restores its check source from the base runs, on CI's tree, when the
diff changes a path the base holds and that job restores. AGREEMENT's runs and
`GRADER_EXEMPT`'s are left out, and body-reading ones without `--body`
(dev/audit/rca/R10-RCA-PREPR-HEAD-GRADERS.md). The import arm is this
predictor's own model, because CI learns the answer by running: it resolves
imports statically where CI records them at run time. (Another arm, NO
RECORDING, read the `rec tests/...` lines of `tests/derive_closures.sh`.
Round-9 C1 derived the full arm's recording set from the tree and the class
stopped being expressible -- `no_recording` below says so where it stood.)
Whether a red main already carries can be charged to the branch differs by arm.
It can where the diff only starts the arm, which then grades more than the diff:
the mutant drivers, AGREEMENT, GRADER, CLASS RATCHET and SELF-TEST READS. So it
can for any file out of INERT that a closure omits, on a diff to
`tests/closure.py`. REF PRIVACY's
registry check reads HEAD's `tools/` and workflows on every diff; its content check reads only
what the branch adds. The other arms keep to what the diff adds or changes, or
leave out what the base shares. An arm is a static read of
seconds, never a heavy script, apart from the arms named next.
`mutants` runs the seat mutant drivers' `--self-test` on a diff to a file they
plant into. AGREEMENT runs the lane in a throwaway clone (about 10 s), and only
on a diff to a path its job restores. Both run on a default call. Five more
arms are opt-in by `--record-self-tests` (prepr's 6d passes it):
- GRADER, minutes where keyed. Its slowest restoring job bounds it, the jobs
  running side by side; `dev/audit/rca/open_prepr_6d.sh` times a head.
- STEP REPLAY (below; it starts no new head replay past `STEP_REPLAY_BUDGET`).
- SELFTEST SCOPE: main's drift check over the gated self-tests whose own script
  the diff changes, or whose table entry is missing or has other run text, traced in a scratch clone (`selftest_scope_preds`).
- CLASS RATCHET: `tests/class_ratchet.py`'s enumerators whose read scope the
  diff touches, and all of them on some diffs (`class_ratchet_select`).
- SELF-TEST READS: a changed file's own `--self-test`, recorded by
  `closure._exec_record` and graded as its host's record by `closure.check`.
  It runs for each gate script whose source runs that self-test and whose closure lists
  the file (0.5 s to 29 s a file,
  measured; dev/audit/rca/R10-RCA-CLOSURE-ARGV.md).

    python3 tools/pr/ci_predict.py [--base origin/main] [--apply-inert] [--body FILE] [--record-self-tests]
    python3 -I tools/pr/ci_predict.py --self-test
    python3 tools/pr/ci_predict.py --class-reads    (after an edit to a class's `reads` or its enumerator)

Prints one `PREDICT <job> ...` line per predicted red and a last line
`CI PREDICT: ...`. The rc is 1 when any red is predicted, the diff's own
STALE PIN and NO NULL CONTROL among them. `mutation`'s ADDED UNPINNED, STALE PIN
ON MAIN and BASE UNREADABLE lines are warnings. The rc is 0 when none is,
2 when the base does not resolve. ADDED UNPINNED sites print but never set the
rc: `mutation-autofix` may pin them after the push (`ci-autofix.md`), so
`prepr.sh` step 6d warns and the body owes each one a disposition.
`--apply-inert` adds every predicted INERT READS entry to `tests/closures.json`
through `closure.write_closures`, then predicts again; the entry it writes is
an over-approximation at worst, the direction `_fold_inert_reads` keeps.

STEP REPLAY, opt-in with SELF-TEST READS, runs `instrument-self-tests` steps as
the runner does. It takes a step whose run text names a changed file, or a tool
naming one, or whose recorded closure reads one. It predicts a red the base's step of that name does not share (#3245: a self-test summary line
removed while governance.yml still grepped it). Those steps are ones CI
runs on the pull request anyway, one after another: past `STEP_REPLAY_BUDGET`
seconds (`HPO_STEP_REPLAY_BUDGET_S`) the rest are left to CI in one `LEFT TO
CI` note naming them, the steps naming a changed file replayed first.

`--body FILE` adds the carry arm, the item-routing part of the check
`pr-contract` runs on the body, without its fold answers or the branch's group
(R10-CI-LAYOUT-P2 carry 6). It is `tools/audit/carry_audit.py`'s own `audit`,
imported from the checkout under test and never restated. So a finding item
routed to a destination the roster lacks is predicted as
`PREDICT pr-contract / pr-contract CARRY ...` and sets the rc. It runs only when
a body is given.

Job names are the check names of `ci.yml`'s units (`tests / closures`, ...,
`JOB` below); `ledger` is no check, only the file a stale pin leaves behind.

What it cannot see is said here, so the quiet line is not over-read. It misses a
data file a script opens by name (#1987's `services.yaml`) outside a changed
file's own self-test, a read behind a dynamic path, and a closure whose
recording a merge from `main` alone moves. Those stay
`closures`'s, and `ci-autofix.md` says who repairs them. What it does see it
names the repair for, per arm, on a `CI PREDICT:` line: before a PR exists no
bot runs, so a predicted red is the fixer's (R10-HANDOFF-PREPR-BOUNCE M3).
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import subprocess
import sys
from pathlib import Path


# The check name each internal arm key is CI's after the layout cut-over
# (DESIGN-P2 section 9). Every value but `instrument`'s is in some gate.REQUIRED
# class; `ledger` predictions have no entry here.
JOB = {"closures": "tests / closures", "fast": "tests / fast (3.14)",
       "mutation": "tests / mutation", "carry": "pr-contract / pr-contract",
       "wave-script": "governance / wave-script", "instrument": "governance / instrument-self-tests",
       "policy-docs": "governance / policy-docs", "env-matrix": "governance / env-matrix"}


def git(root: Path, *args: str) -> str | None:
    out = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    return out.stdout if out.returncode == 0 else None


def show(root: Path, ref: str, path: str) -> str | None:
    return git(root, "show", f"{ref}:{path}")


# --- import edges -----------------------------------------------------------
# The roots a test process imports from: the repository (the package, as
# `custom_components.heatpump_optimizer`), `tests/` (each script's own dir)
# and `tests/hastub` (PYTHONPATH in every lane).
SEARCH = ("", "tests", "tests/hastub")


def imported_paths(src: str, path: str, tracked: set[str]) -> set[str]:
    """Tracked files the module at `path` imports, resolved statically."""
    try:
        tree = ast.parse(src, filename=path)
    except SyntaxError:
        return set()
    here = Path(path).parent
    # A script run directly has its own directory on sys.path, and a tool puts
    # its own there before a bare-name sibling import (roster_sync.py's
    # `import topic_grammar`, #3345): a root, searched after SEARCH so no edge
    # SEARCH resolves moves. A package's directory is on no sys.path: its
    # `from datetime import` is the standard library's, not its datetime.py.
    own = "" if str(here) == "." else str(here)
    pkg = f"{own}/__init__.py" if own else "__init__.py"
    search = SEARCH if own in SEARCH or pkg in tracked else (*SEARCH, own)
    found: set[str] = set()

    def resolve(parts: list[str], roots) -> None:
        for r in roots:
            base = Path(r).joinpath(*parts) if parts else Path(r)
            for cand in (f"{base}.py", f"{base}/__init__.py"):
                if cand in tracked:
                    found.add(cand)
                    return

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                resolve(a.name.split("."), search)
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                pkg = here
                for _ in range(node.level - 1):
                    pkg = pkg.parent
                parts = node.module.split(".") if node.module else []
                roots = (str(pkg.joinpath(*parts)) if parts else str(pkg),)
                resolve([], roots)
                for a in node.names:
                    resolve([a.name], roots)
            elif node.module:
                parts = node.module.split(".")
                resolve(parts, search)
                for a in node.names:
                    resolve(parts + [a.name], search)
    found.discard(path)
    return found


def module_level_imports(root: Path, path: str, tracked: set[str]) -> set[str]:
    """Imports at a module's top level only: what importing it executes."""
    try:
        src = (root / path).read_text()
    except (OSError, UnicodeDecodeError):
        return set()
    return top_imports(src, path, tracked)


def top_imports(src: str, path: str, tracked: set[str]) -> set[str]:
    try:
        tree = ast.parse(src, filename=path)
    except SyntaxError:
        return set()
    top = ast.Module(body=[n for n in tree.body
                           if isinstance(n, (ast.Import, ast.ImportFrom))],
                     type_ignores=[])
    return imported_paths(ast.unparse(top), path, tracked)


def executed_new_imports(root, base, changed, tracked, closures):
    """(script, b, a): each file `b` a top-level import edge the diff ADDS to
    a changed file `a` reaches, for each script whose closure executes `a`.

    Only edges this diff adds: an edge already present at the base and still
    absent from a recorded closure is a lazy import the recording never
    executed, which the committed table already reflects. A new edge's target
    is followed through ITS top-level imports, which importing it executes.
    """
    out = []
    for a in sorted(changed):
        if not a.endswith(".py") or a not in tracked:
            continue
        try:
            head_src = (root / a).read_text()
        except (OSError, UnicodeDecodeError):
            continue
        old = show(root, base, a)
        # Top-level edges only: an import inside a function runs only when a
        # script calls it, which no static read can tell (#1987's
        # quiet_windows -> silent_mode edge sits in a function guard_pins
        # never calls, and `closures` stayed green on it).
        new_edges = top_imports(head_src, a, tracked) - (
            top_imports(old, a, tracked) if old is not None else set())
        if not new_edges:
            continue
        reach = set(new_edges)
        todo = list(new_edges)
        while todo:
            for nxt in module_level_imports(root, todo.pop(), tracked):
                if nxt not in reach:
                    reach.add(nxt)
                    todo.append(nxt)
        # A closure that lists `a` may only READ it (structure.py parses the
        # package as text). It EXECUTES `a` when it lists every module `a`
        # imported at its top level at the base: that is what importing `a`
        # ran there.
        ran = top_imports(old, a, tracked) if old is not None else set()
        if not ran:
            continue
        for script, files in closures.items():
            listed = set(files)
            if a in listed and ran <= listed:
                # The stub is every importer's, already listed by any script
                # that imports the package; a reader that lists the package as
                # text and not the stub executes neither.
                out += [(script, b, a) for b in sorted(reach) if not b.startswith("tests/hastub/")]
    return out


def inert_imports(root, base, changed, tracked, closures, closure) -> set:
    """The (script, INERT file) pairs `executed_new_imports` reaches."""
    return {(s, b) for s, b, _ in executed_new_imports(root, base, changed, tracked, closures)
            if closure.is_inert(b)}


def under_scoped(root, base, changed, tracked, closures, inert_reads, closure,
                 pairs=None, scripts=None):
    """New import edges from a file a closure executes to a file it does not list.

    An INERT target is UNDER-SCOPED INERT, never INERT READS: the import runs
    in the recording's process, so `sys.modules` files the module in the
    closure, where CI's `check` names it UNDER-SCOPED and closures-autofix
    refuses the merge as INERT and read. See #357, and #3345's topic_grammar.py
    (job 128825445404). It is no `--apply-inert` pair. A child process's read of an
    INERT file is `inert_siblings`' and the SELF-TEST READS arm's. `inert_reads`
    is unread: an INERT file listed there is still missing from the closure.
    """
    hits: dict[tuple[str, str], tuple[set[str], set[str]]] = {}
    for script, b, a in executed_new_imports(root, base, changed, tracked, closures):
        if closure.is_inert(b):
            kind = "UNDER-SCOPED INERT"
        elif b not in set(closures[script]):
            kind = "UNDER-SCOPED"
        else:
            continue
        if scripts is not None:
            scripts.add(script)
        sc, fr = hits.setdefault((kind, b), (set(), set()))
        sc.add(script)
        fr.add(a)
    return [("closures", f"{kind} {b}: read by {len(sc)} script(s) whose "
             f"closure omits it ({', '.join(sorted(sc)[:3])}"
             f"{', ...' if len(sc) > 3 else ''}), a new import from "
             f"{', '.join(sorted(fr)[:2])}{', ...' if len(fr) > 2 else ''}")
            for (kind, b), (sc, fr) in sorted(hits.items())]


def inert_siblings(changed, inert_reads, closure, pairs=None, imported=frozenset()):
    """A new INERT file beside files a script's INERT-read list names.

    A script that reads a directory by glob (`harness_headers.py` over
    `dev/audit/harnesses/`) opens every file added there; its committed
    `inert_reads` lists them one by one, so a new sibling it does not list is
    CI's `INERT READS UNDER-APPROXIMATED`. Keyed on directory and suffix: three
    listed siblings of the same suffix, so the one file `entities.py` names
    in `tools/audit/seat/` is not mistaken for a glob. A pair in `imported`
    (`inert_imports`) is the import arm's UNDER-SCOPED INERT, not a glob's read. A sibling counts only
    while it is INERT: a glob files nothing else under `inert_reads`. An
    entry whose file later left the list stays listed -- `entities.py`'s five
    in `tools/audit/seat/` (R10-CI-LAYOUT-P1: CI's FULL closures run was green
    at e93de866 with `orchestrator_tick.py` changed and unlisted).
    """
    preds = []
    for f in sorted(changed):
        if not closure.is_inert(f):
            continue
        d, suf = str(Path(f).parent), Path(f).suffix
        for script, files in inert_reads.items():
            if f in files or (script, f) in imported:
                continue
            sib = [g for g in files if str(Path(g).parent) == d and Path(g).suffix == suf
                   and closure.is_inert(g)]
            if len(sib) >= 3:
                preds.append(("closures", f"INERT READS {script}: {f} "
                              f"(a new file beside {len(sib)} it lists)"))
                if pairs is not None:
                    pairs.add((script, f))
    return preds


def left_inert(changed, closures, inert_reads, closure, scripts=None):
    """A file this diff's INERT edit took out of INERT that a closure omits.

    The committed table files a Python child's read of an INERT file under
    `inert_reads` alone (`closure.strace_files` splits by the classifier that
    recorded it). Once `tests/closure.py` excepts the file, a recording at
    this head files the read in the closure. A closure that omits it is then
    CI's UNDER-SCOPED: probe B2's harness_headers.py on r10_ci_layout_u5's
    run_part.py and unitcheck.py (job 120398407061). 6b never records those,
    because a closure.py edit makes the case FULL. Charged only to a diff
    that edits tests/closure.py, so main's own table is never a branch's red.
    """
    if "tests/closure.py" not in changed:
        return []
    preds = []
    for script, files in sorted(inert_reads.items()):
        listed = set(closures.get(script, ()))
        for f in sorted(files):
            if f not in listed and not closure.is_inert(f):
                preds.append(("closures", f"UNDER-SCOPED {script}: {f} leaves INERT "
                              f"in this diff; the table lists it under inert_reads "
                              f"only, and a recording at this head files it in the closure"))
                if scripts is not None:
                    scripts.add(script)
    return preds


def no_recording(root, base, changed, closure):
    """Nothing, since round-9 C1 planned the full arm.

    This arm read the ``rec tests/...`` lines of ``tests/derive_closures.sh``
    and predicted `NO recording this run` for a selectable script the diff
    added that no lane named, or whose name a lane edit dropped. The full
    arm's recording set is now derived from the tree (``lane-plan
    --all-scripts``: every runnable test script but the SLOW_GATED ones). So
    there is no lane file a new selectable script has to be added to and no
    line whose deletion could drop a recording -- the class cannot fire.
    The job's own missing-recording check holds the derive against the same
    derived roster, so a dropped recording is loud on CI without a
    prediction.
    """
    return []


# SELF-TEST READS (dev/audit/rca/R10-RCA-CLOSURE-ARGV.md). A gate script that
# RUNS a tool's self-test files every read that run makes. The recorder also
# counts more than opens: `closure._exec_record` files every subprocess argv
# token naming a repo file. #2883 went red on `closures` twice that way, both
# times through tests/entities.py, and the static arms above saw neither. One
# was a path handed to `git ls-tree` in roster_lib's self-test, the other a generator
# state_docs.py spawns. Recording the changed file's own self-test with CI's
# recorder, then grading that record as its host's with CI's own `check`,
# took 4.7 s and named both pairs CI named. A host counts only when its source
# names the file within SELF_TEST_WINDOW lines of a run of its self-test. A run
# is the `--self-test` flag or the quoted `"self-test"` subcommand (tests/entities.py
# runs tests/lane_skip.py that way). A script that lists a file as text
# (harness_headers' scan) does not run it. Neither does one whose comment
# nearby only says "self-test" (tests/entities.py spells a fixture `ledger.py
# landed` twelve lines under such a comment).
SELF_TEST_WINDOW = 12
# The two spellings a script really runs a self-test by: the `--self-test` flag, and
# the `self-test` subcommand as a quoted argv element (tests/entities.py runs
# tests/lane_skip.py as `[sys.executable, ..., "self-test"]`).
_RUNS_SELF_TEST = re.compile(r"--self[-_]test|[\"']self-test[\"']")
SELF_TEST_TIMEOUT = 180
_RECORD_DRIVER = ("import sys; sys.path.insert(0, 'tests'); import closure; "
                  "sys.exit(closure._exec_record(sys.argv[1], sys.argv[2], ['--self-test']))")


def self_test_hosts(root: Path, f: str, closures: dict) -> list[str]:
    """The scripts whose closure lists `f` and whose source runs its self-test.

    `closures` only: a file a host lists under `inert_reads` alone is one it
    reads as text (#2910 review 1: budget_raise_gate.py and selftest_wiring.py
    in tests/entities.py's, each a false red on a green tree). A file is never
    its own host.
    """
    name, hosts = Path(f).name, []
    for script in sorted(closures):
        if script == f or f not in set(closures[script]):
            continue
        try:
            lines = (root / script).read_text(errors="replace").splitlines()
        except OSError:
            continue
        w = SELF_TEST_WINDOW
        if any(_RUNS_SELF_TEST.search(ln) for i, line in enumerate(lines) if name in line
               for ln in lines[max(0, i - w):i + w + 1]):
            hosts.append(script)
    return hosts


def record_self_test(root: Path, f: str, out: Path) -> str | None:
    """`f --self-test` under CI's recorder; None when recorded, else why not."""
    import os
    env = {**os.environ, "PYTHONPATH": "tests/hastub"}
    try:
        subprocess.run([sys.executable, "-c", _RECORD_DRIVER, f, str(out)], cwd=root, env=env,
                       capture_output=True, text=True, timeout=SELF_TEST_TIMEOUT)
    except subprocess.TimeoutExpired:
        return f"not recorded in {SELF_TEST_TIMEOUT} s"
    return None if out.is_file() else "the recorder wrote no record"


def self_test_reads(root, changed, closures, inert_reads, closure, scripts=None,
                    record=record_self_test, notes=None):
    """Each changed file's own self-test, recorded and graded as its host's."""
    import contextlib
    import io
    import tempfile
    preds: list[tuple[str, str]] = []
    for f in sorted(changed):
        if not f.endswith(".py") or not (root / f).is_file():
            continue
        if "--self-test" not in (root / f).read_text(errors="replace"):
            continue
        hosts = self_test_hosts(root, f, closures)
        if not hosts:
            continue
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "rec.json"
            why = record(root, f, out)
            if why is not None:
                if notes is not None:
                    notes.append(f"SELF-TEST READS {f}: {why}; left to CI's closures job")
                continue
            rec = json.loads(out.read_text())
            for host in hosts:
                d = Path(td) / host.replace("/", "_")
                d.mkdir()
                (d / "r.json").write_text(json.dumps({**rec, "script": host}))
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
                    rc = closure.check(d, partial=True)
                if rc == 0:
                    continue
                kind, named = None, []
                for line in buf.getvalue().splitlines():
                    if line.startswith("    ") and kind:
                        named.append((kind, line.strip().removeprefix(f"{host}: ")))
                    elif not line.startswith(" "):  # a header; its prose lines indent by two
                        kind = ("INERT" if line.startswith("INERT READS") else
                                "UNDER-SCOPED" if line.startswith("UNDER-SCOPED") else None)
                first = (buf.getvalue().strip().splitlines() or ["no output"])[0]
                for k, g in named or [("CHECK", first)]:
                    preds.append(("closures", f"SELF-TEST READS {k} {host}: {g} (its run of "
                                              f"{f}'s self-test, recorded by closure._exec_record)"))
                if scripts is not None:
                    scripts.add(host)
    return preds


def carry_preds(root: Path, body: str) -> list[tuple[str, str]]:
    """`pr-contract`'s carry_audit check over the body: CI's own function.

    `carry_audit.audit` is the check `pr-contract` runs (`carry_audit.py check
    --body`); a row that is not routed is the line it would print.
    """
    sys.path.insert(0, str(root / "tools" / "audit"))
    try:
        import carry_audit
        res = carry_audit.audit(Path(body).read_text(), [], carry_audit.load_dests(root))
    except Exception as e:  # a roster the tree cannot read is a red CI would also print
        return [("carry", f"CARRY UNREADABLE {type(e).__name__}: {e}")]
    finally:
        sys.path.pop(0)
    return [("carry", f"CARRY {r['status'].upper()} item {r['id']}"
             + (f" ({'; '.join(r['bad'])})" if r["bad"] else "")
             + f": {' '.join(r['text'].split())[:80]!r}")
            for r in res["rows"] if r["status"] != "routed"]


def layout_preds(root: Path, base: str) -> list[tuple[str, str]]:
    """The layout guard `fast` runs (`tests/layout.py`, run_always): CI's own
    `guard`, over the commit HEAD against the merge base and with HEAD's
    manifest, so what is predicted is what is pushed, as every other arm.

    CI runs it on a checkout of the head, whose index is that commit; the
    guard's `rev` form reads the commit instead of the index, the form its
    own `--replay` uses. A tree with no layout guard has none to predict; a
    guard that raises is a red CI would also print.
    """
    if not (root / "tests" / "layout.py").exists():
        return []
    try:
        import layout
        manifest = json.loads(show(root, "HEAD", layout.MANIFEST) or "")
        found = layout.guard(root, manifest, base, "HEAD")
    except Exception as e:
        return [("fast", f"LAYOUT UNREADABLE {type(e).__name__}: {e}")]
    return [("fast", f"LAYOUT {f}") for f in found]


def wiring_preds(root: Path, changed: set[str]) -> list[tuple[str, str]]:
    """`instrument-self-tests`'s `selftest_wiring.py --check`: a self-testing
    file under `tools/` that no workflow `run:` line names (UNWIRED), and every
    index gap (MISMATCH, UNINDEXED, DUPLICATE, MISSING) naming a changed file.
    (#3004 round 3: a MISMATCH on the page the PR adds went red unpredicted).

    The second arm of the class `privacy_preds` closed, in the same CI job and
    by the same shape of gap. The check runs in CI and no local path runs it,
    so a new instrument lands unwired under a prediction of no red (#2870:
    `review_packet.py`, `98 self-testing, 97 wired, 1 unwired`). Scoped to the
    diff, so a file main already carries unwired is never charged to a branch.
    """
    tool = root / "tools" / "audit" / "seat" / "selftest_wiring.py"
    if not tool.is_file():
        return []
    r = subprocess.run([sys.executable, "-I", str(tool), "--check"], cwd=root,
                       capture_output=True, text=True)
    kinds = ("UNWIRED", "MISMATCH", "UNINDEXED", "DUPLICATE", "MISSING")
    gaps = [ln.split(None, 2) for ln in r.stdout.splitlines()
            if ln.split(None, 1)[:1] and ln.split(None, 1)[0] in kinds]

    def named(p: str) -> bool:
        # DUPLICATE names its target relative to the guide's directory.
        return p in changed or any(c.endswith("/" + p) for c in changed)

    return [("instrument", f"{g[0]} {g[1].rstrip(':')}: "
             + (g[2] if len(g) > 2 else "").strip())
            for g in gaps if len(g) > 1 and named(g[1].rstrip(":"))]


# THE STEP REPLAY ARM (#3245's root-cause countermeasure). A step of
# instrument-self-tests that tees a self-test and greps its summary lines is
# graded on those lines, which no local path read: #3245 removed handoff_push.sh's
# delivery_row line and governance.yml still grepped it, red after the handoff.
INSTRUMENT_WF, INSTRUMENT_JOB = ".github/workflows/governance.yml", "instrument-self-tests"


def instrument_steps(root: Path) -> dict[str, str]:
    """{step name: run text} of every instrument-self-tests step that runs a command.
    Read as text, not YAML: governance's runner python has no yaml module, and
    every step there is `- name:` then a `run: |` block (or a one-line `run:`)."""
    p = root / INSTRUMENT_WF
    text = p.read_text() if p.is_file() else ""
    at = text.find(f"\n  {INSTRUMENT_JOB}:\n")
    if at < 0:
        return {}
    job = text[at + 1:]
    end = re.search(r"\n  [A-Za-z][\w-]*:\n", job)
    job = job[:end.start() + 1] if end else job
    out = {}
    for chunk in job.split("\n      - name: ")[1:]:
        name, _, rest = chunk.partition("\n")
        m = re.search(r"^        run: \|\n((?:(?: {10}.*)?\n)*)", rest + "\n", re.M)
        one = re.search(r"^        run: (?!\|)(.+)$", rest, re.M)
        run = "\n".join(ln[10:] for ln in m.group(1).splitlines()) if m else (one.group(1) if one else "")
        # A step that runs only after another step failed (`absorb`, after a
        # red `drift`) reads what that failure wrote: replayed alone it is red
        # on a missing input, never on the diff.
        if re.search(r"^        if: .*\bsteps\.[\w-]+\.outcome == 'failure'", rest, re.M):
            continue
        if run.strip():
            out[name.strip()] = run
    return out


def names_changed(root: Path, run: str, changed: set[str]) -> bool:
    """A step's run text names a changed file, or names a tool whose own text
    names a changed script by file name: ref_privacy.py's self-test drives
    body_push.sh, and #3245's head reddened that step without the step naming it."""
    if any(c in run for c in changed):
        return True
    names = {Path(c).name for c in changed if c.endswith((".py", ".sh", ".mjs"))}
    for tool in set(re.findall(r"(?:tools|tests|dev)/[\w./-]+\.(?:py|sh|mjs)", run)):
        p = root / tool
        text = p.read_text(errors="replace") if p.is_file() else ""
        if any(n in text for n in names):
            return True
    return False


def recorded_readers(root: Path, changed: set[str]) -> set[str]:
    """The instrument-self-tests steps whose recorded closure in `root`'s
    tools/ci/selftest_closures.json holds a changed path in `files` -- the
    readers a step's run text does not name: queue_pre_flight.py's step reads
    merge_train.py, which 23b943c987 reddened unnamed. Parsed by
    selftest_scope's own `job_steps` and `covers`; an unreadable table is none."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ci"))
    try:
        import selftest_scope as ss
    finally:
        sys.path.pop(0)
    table = ss.load_table(root / ss.TABLE)
    wf = root / INSTRUMENT_WF
    if table is None or not wf.is_file():
        return set()
    return {st.name for st in ss.job_steps(wf.read_text(), INSTRUMENT_JOB)
            if st.id in table["steps"]
            and any(ss.covers(table["steps"][st.id].get("files", ()), c) for c in changed)}


# A replay that ran out of time measured nothing about the tree: a loaded host
# (load average 100+) timed out clean branches at 180 s while CI was green.
STEP_REPLAY_TIMEOUT_ENV = "HPO_STEP_REPLAY_TIMEOUT_S"
TIMED_OUT = -124  # never a bash rc: bash exits 0..255


# The arm's whole budget (R10-RCA-OPEN-PREPR-SLOW, C4). Every step it replays
# is one `instrument-self-tests` runs on the pull request anyway, a context no
# merge requires. So past the budget the rest is left to CI, noted by name,
# never predicted: a diff keying most of the job's steps replayed them one by
# one for longer than the rest of prepr together.
STEP_REPLAY_BUDGET_ENV = "HPO_STEP_REPLAY_BUDGET_S"
STEP_REPLAY_BUDGET = 600


def env_seconds(name: str, default: float) -> float:
    """A positive number of seconds from the environment's ``name``, else ``default``."""
    import os
    try:
        v = float(os.environ.get(name, ""))
    except ValueError:
        return default
    return v if v > 0 else default


def step_replay_timeout() -> float:
    """The replay bound in seconds: the environment's, else SELF_TEST_TIMEOUT."""
    return env_seconds(STEP_REPLAY_TIMEOUT_ENV, SELF_TEST_TIMEOUT)


def replay_step(tree: Path, run: str) -> int:
    """The step's rc as a GitHub runner runs a `run:` block (bash -eo pipefail),
    or TIMED_OUT when it outlived `step_replay_timeout()`."""
    import os
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        env = dict(os.environ, RUNNER_TEMP=t)
        try:
            return subprocess.run(["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", run],
                                  cwd=tree, env=env, capture_output=True,
                                  timeout=step_replay_timeout()).returncode
        except subprocess.TimeoutExpired:
            return TIMED_OUT


def step_replay_preds(root: Path, base: str, changed: set[str],
                      notes: list | None = None) -> list[tuple[str, str]]:
    """Each instrument-self-tests step whose run text names a changed file, or
    whose recorded closure reads one (`recorded_readers`), replayed at the
    head. One red there is replayed again, as the base's step of
    that name, in a detached worktree of the base, and predicted unless the
    base's is red too. So a step this container cannot run (a missing binary,
    an unset variable: red at both ends) is a note left to CI, never the branch's."""
    import tempfile
    import time
    head = instrument_steps(root)
    readers = recorded_readers(root, changed)  # mut:readers
    hit = {n: r for n, r in head.items() if n in readers or names_changed(root, r, changed)}
    # Within the budget, a step whose run text names a changed file first
    # (#3245's shape), then a recorded reader, then one keyed through a tool's text.
    order = sorted(hit, key=lambda n: (not any(c in hit[n] for c in changed), n not in readers))
    budget, spent, ran, left = env_seconds(STEP_REPLAY_BUDGET_ENV, STEP_REPLAY_BUDGET), 0.0, {}, []
    for n in order:
        if spent >= budget:
            left.append(n)
            continue
        t0 = time.monotonic()
        ran[n] = replay_step(root, hit[n])
        spent += time.monotonic() - t0
    if left:
        (notes if notes is not None else []).append(
            f"LEFT TO CI {len(left)} of {len(hit)} instrument-self-tests step(s) the diff keys, past the "
            f"{budget:g} s replay budget ({STEP_REPLAY_BUDGET_ENV}): {', '.join(left)}")
    for n, rc in ran.items():
        if rc == TIMED_OUT:
            (notes if notes is not None else []).append(
                f"UNMEASURED {n}: timed out at {step_replay_timeout():g} s on this host")
    reds = {n: rc for n, rc in ran.items() if rc and rc != TIMED_OUT}
    if not reds:
        return []
    out = []
    with tempfile.TemporaryDirectory() as d:
        wt = Path(d) / "base"
        if git(root, "worktree", "add", "-q", "--detach", str(wt), base) is None:
            return [("instrument", f"STEP REPLAY {n}: rc {rc} at the head; the base did not check out")
                    for n, rc in reds.items()]
        try:
            was = instrument_steps(wt)
            for n, rc in reds.items():
                b = replay_step(wt, was[n]) if n in was else None
                if b:
                    (notes if notes is not None else []).append(
                        f"STEP REPLAY {n}: rc {rc} at the head and {b} at the base -- this container's, left to CI")
                else:
                    out.append(("instrument", f"STEP REPLAY {n}: rc {rc} at the head, "
                                + ("a step the base lacks" if b is None else "0 at the base")))
        finally:
            git(root, "worktree", "remove", "--force", str(wt))
    return out


SCOPE_TOOL = "tools/ci/selftest_scope.py"


def selftest_scope_preds(root: Path, base: str, notes: list | None = None,
                         run=subprocess.run) -> list[tuple[str, str]]:
    """Main's drift step, the one `instrument-self-tests` check no pull request
    runs (dev/audit/rca/R10-RCA-SELFTEST-SCOPE-DRIFT.md: a diff that gives a
    gated self-test a new read turned main red after its merge, ten hotfixes in
    round 10). `selftest_scope.py precheck` traces the gated steps whose own
    script the diff changes, in a scratch clone, and grades them as
    that step does. Each read the table misses is a predicted red naming its
    repair; rc 3 (no strace here) is a note, main's step staying the detector."""
    if not (root / SCOPE_TOOL).is_file():
        return []
    r = run([sys.executable, "-I", SCOPE_TOOL, "precheck", "--base", base], cwd=root,
            capture_output=True, text=True)
    lines = [x for x in r.stdout.splitlines() if x.strip()]
    if r.returncode == 3:
        (notes if notes is not None else []).append("SELFTEST SCOPE " + (lines[-1] if lines else "skipped"))
        return []
    if r.returncode == 0:
        return []
    refused = [x.strip() for x in lines if x.startswith("  ")]
    if r.returncode != 1 or not refused:
        tail = (lines or r.stderr.splitlines() or ["no output"])[-1]
        return [("instrument", f"SELFTEST SCOPE UNREADABLE precheck rc {r.returncode}: {tail}")]
    out = []
    for x in refused:
        m = re.search(r"\bstep ([\w-]+)", x)
        out.append(("instrument", f"SELFTEST SCOPE {x}" + (
            f" -- `python3 {SCOPE_TOOL} record --step {m.group(1)}` adds what the step reads now" if m else "")))
    return out


def selftest_scope_self_test() -> int:
    """`selftest_scope_preds` over each exit `precheck` has, the tool stubbed."""
    import tempfile
    from types import SimpleNamespace as R
    bad = 0
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        calls: list = []

        def fake(rc, out="", err=""):
            def run(argv, **kw):
                calls.append((argv[1:], kw.get("cwd")))
                return R(returncode=rc, stdout=out, stderr=err)
            return run
        none = selftest_scope_preds(root, "b", run=fake(1, "  UNDER-SCOPED step a: files misses ['x']\n"))
        (root / "tools" / "ci").mkdir(parents=True)
        (root / SCOPE_TOOL).write_text("")
        notes: list = []
        red = selftest_scope_preds(root, "b4se", notes, fake(
            1, "OK       0.1s a\n  UNDER-SCOPED step a-b: files misses ['docs/d.md']\n  PARTIAL trace x\n"
               "selftest_scope precheck: 1 step(s) traced ['a-b'], 2 refusal(s)\n"))
        skip = selftest_scope_preds(root, "b", notes, fake(3, "selftest_scope precheck: skip, 1 step(s) untraced\n"))
        rc2 = selftest_scope_preds(root, "b", [], lambda argv, **kw: R(returncode=2, stderr="",
                                                                      stdout="  UNDER-SCOPED step a: files misses ['x']\n"))
        try:  # not a repository: past the arm check, no merge base
            only_ok = predict(root, "HEAD", only="selftest-scope")[:2]
        except SystemExit:
            only_ok = None
        try:
            predict(root, "HEAD", only="no-such-arm")
            only_bad = False
        except SystemExit:
            only_bad = True
        cases = [
            ("selftest-scope: a tree without the tool predicts nothing and runs nothing", none == [] and len(calls) == 2),
            ("selftest-scope: each refusal of precheck is a predicted instrument red; a step's names its record command",
             red == [("instrument", "SELFTEST SCOPE UNDER-SCOPED step a-b: files misses ['docs/d.md'] -- `python3 "
                                    "tools/ci/selftest_scope.py record --step a-b` adds what the step reads now"),
                     ("instrument", "SELFTEST SCOPE PARTIAL trace x")]),
            ("selftest-scope: precheck is run isolated, against the given base, in the tree",
             calls[0] == (["-I", SCOPE_TOOL, "precheck", "--base", "b4se"], root)),
            ("selftest-scope: rc 3 (no strace) is a note and no red",
             skip == [] and notes == ["SELFTEST SCOPE selftest_scope precheck: skip, 1 step(s) untraced"]),
            ("selftest-scope: rc 0 predicts nothing (null control)",
             selftest_scope_preds(root, "b", notes, fake(0, "selftest_scope precheck: 1 step(s) traced, 0 refusal(s)\n")) == []
             and len(notes) == 1),
            ("selftest-scope: a precheck that could not run is a red, never a pass",
             selftest_scope_preds(root, "b", notes, fake(2, "", "git cannot diff\n"))
             == [("instrument", "SELFTEST SCOPE UNREADABLE precheck rc 2: git cannot diff")]
             and selftest_scope_preds(root, "b", notes, fake(1, "no refusal line\n"))
             == [("instrument", "SELFTEST SCOPE UNREADABLE precheck rc 1: no refusal line")]),
            ("selftest-scope: an indented line under an rc that is neither 0, 1 nor 3 is no refusal: the run is unreadable",
             [j for j, _ in rc2] == ["instrument"] and rc2[0][1].startswith("SELFTEST SCOPE UNREADABLE precheck rc 2")),
            ("selftest-scope: --only selftest-scope is an arm predict accepts (an unknown name is refused)",
             only_ok == (2, []) and only_bad),
        ]
    for label, ok in cases:
        print(f"  {'ok  ' if ok else 'FAIL'} {label}")
        bad += not ok
    return bad


def step_replay_self_test(root: Path) -> int:
    """`step_replay_preds` over a scratch repo: a summary line the head stops
    printing, its null control, and a step red at both ends."""
    import tempfile
    sys.path.insert(0, str(root / "tests"))
    from throwaway_git import throwaway_git_init
    bad = 0
    with tempfile.TemporaryDirectory() as d:
        t = Path(d)
        env = throwaway_git_init(t, "-q", "-b", "main")
        g = lambda *a: subprocess.run(["git", *a], cwd=t, env=env, capture_output=True, text=True)
        (t / ".github" / "workflows").mkdir(parents=True)
        (t / "tools").mkdir()
        step = ("      - name: {n}\n        run: |\n          set -o pipefail\n"
                "          bash tools/{n}.sh --self-test | tee \"$RUNNER_TEMP/{n}.txt\"\n"
                "          grep -Eq '^{n} self-test: [1-9][0-9]* checks, 0 failed$' \"$RUNNER_TEMP/{n}.txt\"\n")
        (t / INSTRUMENT_WF).write_text(f"jobs:\n  {INSTRUMENT_JOB}:\n    steps:\n"
                                       + step.format(n="a") + step.format(n="b")
                                       + "      - name: c\n        run: bash tools/c.sh\n"
                                       + "      - name: d\n        id: d\n        run: bash tools/d.sh\n")
        # d's run text and d.sh name no file of tools/lib/: only its recorded closure reads x.sh.
        (t / "tools" / "lib").mkdir()
        (t / "tools" / "lib" / "x.sh").write_text("true\n")
        (t / "tools" / "d.sh").write_text("set -e; for f in tools/lib/*.sh; do . \"$f\"; done\n")
        (t / "tools" / "ci").mkdir()
        table = t / "tools" / "ci" / "selftest_closures.json"
        table.write_text(json.dumps({"steps": {"d": {"files": ["tools/d.sh", "tools/lib/x.sh"]}}}))
        # c's step names only c.sh, whose text drives a.sh (ref_privacy.py over body_push.sh).
        (t / "tools" / "c.sh").write_text("bash tools/a.sh --self-test | grep -q '^a self-test:'\n")
        ok = "echo '{n} self-test: 3 checks, 0 failed'\n"
        (t / "tools" / "a.sh").write_text(ok.format(n="a"))
        (t / "tools" / "b.sh").write_text("exit 127\n")
        g("add", "-A")
        g("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "base")
        base = g("rev-parse", "HEAD").stdout.strip()
        cases = (("a summary line the head stops printing is predicted red, in a's step and in c's, "
                  "whose tool names a.sh", "echo nothing\n", {"tools/a.sh"}, 2),
                 ("null control: the head still printing it is not", ok.format(n="a") + "# edited\n", {"tools/a.sh"}, 0),
                 ("null control: a step the diff names no file of is not replayed", "echo nothing\n", set(), 0))
        for label, text, changed, want in cases:
            (t / "tools" / "a.sh").write_text(text)
            got = len(step_replay_preds(t, base, changed))
            print(f"  {'ok  ' if got == want else 'FAIL'} {label}")
            bad += got != want
        # env_seconds: only a positive number overrides; empty, junk, 0 and negative keep the default.
        import os
        from unittest import mock
        got = []
        for raw in ("", "x", "0", "-1", "2.5"):
            with mock.patch.dict(os.environ, {"HPO_ENV_SECONDS_PROBE": raw}):
                got.append(env_seconds("HPO_ENV_SECONDS_PROBE", 7))
        good = got == [7, 7, 7, 7, 2.5]
        print(f"  {'ok  ' if good else 'FAIL'} env_seconds keeps the default for empty, junk, 0 and a negative; "
              f"null control: 2.5 overrides it")
        bad += not good
        # C4's bound (R10-RCA-OPEN-PREPR-SLOW): a's step names a.sh, c's reaches it through
        # c.sh's text; under a spent budget a is replayed first and c is left to CI, by name.
        # An empty budget is env_seconds' default, so the null-control arm needs no unset.
        for budget, want, left in (("0.001", ["a"], True), ("", ["a", "c"], False)):
            notes = []
            with mock.patch.dict(os.environ, {STEP_REPLAY_BUDGET_ENV: budget}):
                got = sorted(l.split(":")[0].removeprefix("STEP REPLAY ")
                             for _, l in step_replay_preds(t, base, {"tools/a.sh"}, notes))
            said = any(x.startswith("LEFT TO CI 1 of 2 ") and x.endswith(": c") for x in notes)
            held = got == want and said == left  # its own name: a deleted line cannot inherit `good`
            print(f"  {'ok  ' if held else 'FAIL'} " + (
                "a spent replay budget replays the step naming the changed file first and leaves "
                "the rest to CI, named" if budget else
                "null control: under the default budget both steps are replayed and none is left"))
            bad += not held
        wf = (t / INSTRUMENT_WF).read_text()
        (t / INSTRUMENT_WF).write_text(wf + "      - name: e\n        id: e\n        if: ${{ !cancelled() && steps.d.outcome == 'failure' }}\n"
                                       "        run: bash tools/e.sh\n      - name: f\n        id: f\n"
                                       "        if: ${{ !cancelled() && steps.d.outcome == 'success' }}\n        run: bash tools/f.sh\n")
        names = set(instrument_steps(t))
        (t / INSTRUMENT_WF).write_text(wf)
        good = "e" not in names and {"a", "b", "c", "d", "f"} <= names
        print(f"  {'ok  ' if good else 'FAIL'} a step that runs only after another step failed is not replayed alone; "
              "null control: one conditioned on another's success is")
        bad += not good
        notes: list[str] = []
        got = len(step_replay_preds(t, base, {"tools/b.sh"}, notes))
        good = got == 0 and len(notes) == 1
        print(f"  {'ok  ' if good else 'FAIL'} a step red at the base too is a note, not this branch's red")
        bad += not good
        import os
        (t / "tools" / "a.sh").write_text("sleep 5\n" + ok.format(n="a"))
        (t / "tools" / "b.sh").write_text("exit 1\n")
        was = os.environ.get(STEP_REPLAY_TIMEOUT_ENV)
        os.environ[STEP_REPLAY_TIMEOUT_ENV] = "0.5"
        try:
            notes = []
            got = len(step_replay_preds(t, base, {"tools/a.sh"}, notes))
            good = got == 0 and len(notes) == 2 and all(x.startswith("UNMEASURED ") for x in notes)
            print(f"  {'ok  ' if good else 'FAIL'} a step that outlives the bound at the head is UNMEASURED, not a red")
            bad += not good
            # null control: rc 1 at the head, 0 at the base, under the same tiny bound, is still predicted
            (t / "tools" / "a.sh").write_text("exit 1\n")
            notes = []
            got = len(step_replay_preds(t, base, {"tools/a.sh"}, notes))
            good = got == 2 and not any(x.startswith("UNMEASURED") for x in notes)
            print(f"  {'ok  ' if good else 'FAIL'} null control: rc 1 at the head and 0 at the base is still predicted")
            bad += not good
        finally:
            if was is None:
                os.environ.pop(STEP_REPLAY_TIMEOUT_ENV, None)
            else:
                os.environ[STEP_REPLAY_TIMEOUT_ENV] = was
        (t / "tools" / "lib" / "x.sh").write_text("exit 1\n")
        got = [l for _, l in step_replay_preds(t, base, {"tools/lib/x.sh"})]
        good = len(got) == 1 and got[0].startswith("STEP REPLAY d:")
        print(f"  {'ok  ' if good else 'FAIL'} a step whose recorded closure reads the changed file, "
              f"its run text naming none, is replayed and predicted red")
        bad += not good
        table.write_text(json.dumps({"steps": {"d": {"files": ["tools/d.sh"]}}}))
        got = len(step_replay_preds(t, base, {"tools/lib/x.sh"}))
        print(f"  {'ok  ' if got == 0 else 'FAIL'} null control: a closure not holding the changed file is not replayed")
        bad += got != 0
        table.write_text(json.dumps({"steps": {"d": {"files": ["tools/lib/**"]}}}))
        got = len(step_replay_preds(t, base, {"tools/lib/x.sh"}))
        print(f"  {'ok  ' if got == 1 else 'FAIL'} a closure's `tools/lib/**` entry covers the changed file")
        bad += got != 1
        table.unlink()
        got = len(step_replay_preds(t, base, {"tools/lib/x.sh"}))
        print(f"  {'ok  ' if got == 0 else 'FAIL'} no table: no recorded reader, nothing replayed, nothing raised")
        bad += got != 0
    g = globals()
    real = g["step_replay_preds"]
    g["step_replay_preds"] = lambda *_a: [("instrument", "STEP REPLAY sentinel")]
    try:
        _, preds, _ = predict(root, "HEAD", only="step-replay")
    finally:
        g["step_replay_preds"] = real
    good = ("instrument", "STEP REPLAY sentinel") in preds
    print(f"  {'ok  ' if good else 'FAIL'} predict reaches the step-replay arm by name (its call site, not only its helper)")
    bad += not good
    return bad


def mutant_preds(root: Path, changed: set[str]) -> list[tuple[str, str]]:
    """`instrument-self-tests`'s seat mutant drivers (`r10_*_mutants.py
    --self-test`), run when the diff touches a file a driver plants into.

    Each driver refuses to start when an anchor it replaces no longer occurs
    exactly once, so an edit to a planted file reddens the CI job and no local
    path ran it (#2865: `orchestrator_tick.py` moved `r10_ledger_mutants.py`'s
    T3 anchor; dev/audit/rca/R10-RCA-ROOT-CAUSE-DETECTABLE.md). The drivers are
    the ones governance.yml runs; a driver's plant targets are the repository
    paths its source quotes, and the driver itself counts as a target. A diff
    touching none of them runs nothing, so the standing cost is the 2.3 s the
    four drivers take, paid only by a diff that can move an anchor.
    """
    wf = root / ".github" / "workflows" / "governance.yml"
    if not wf.is_file():
        return []
    drivers = sorted(set(re.findall(r"tools/audit/seat/(r10_\w+_mutants\.py) --self-test",
                                    wf.read_text())))
    out: list[tuple[str, str]] = []
    for name in drivers:
        rel = f"tools/audit/seat/{name}"
        src = root / rel
        if not src.is_file():
            continue
        quoted = set(re.findall(r"[\"'](tools/[\w./-]+\.(?:py|sh|mjs))[\"']", src.read_text()))
        if not ((quoted | {rel}) & changed):
            continue
        r = subprocess.run([sys.executable, "-I", rel, "--self-test"], cwd=root,
                           capture_output=True, text=True)
        if r.returncode:
            fails = [ln.strip() for ln in (r.stdout + r.stderr).splitlines() if "FAIL" in ln]
            out.append(("instrument", f"SEAT MUTANT SELF-TEST {name}: "
                        + (fails[0] if fails else f"rc={r.returncode}")))
    return out


def privacy_preds(root: Path) -> list[tuple[str, str]]:
    """`instrument-self-tests`'s `ref_privacy.py --check`, which no local path
    ran (dev/audit/rca/R10-RCA-2671-WAVE-SCRIPT.md, countermeasure B): its own
    registry and content checks over the commit HEAD, judged with the
    runner's home (its name, `runner`, is public and dropped). The tool's own run
    on a seat adds the seat's home and name, which CI never judges by. CI's run
    also judges owner-only ids, the uid and host names, which this arm does not.
    """
    seat = root / "tools" / "audit" / "seat"
    if not (seat / "ref_privacy.py").is_file():
        return []
    sys.path.insert(0, str(seat))
    try:
        import ref_privacy as rp
        found = rp.sites(rp.grep("HEAD"))
        bad = (rp.registry_refusals(found, lambda p: show(root, "HEAD", p) or "") if found
               else ["the scan found no push site at all, so it checked nothing"])
        runner = rp.Identity.made(("/".join(("", "home", "runner")),), ("runner",), None)  # built: a spelled
        bad += rp.content_check("HEAD", root, runner)[2]                                    # home is refused
    except Exception as e:
        bad = [f"UNREADABLE {type(e).__name__}: {e}"]
    return [("instrument", f"REF PRIVACY REFUSE {b}") for b in bad]


# The agreement lane at either layout, in the order `wave-script` tries them.
AGREEMENT = (".claude/workflows/agreement.mjs", "tools/policy/agreement.mjs")
EMPTY_TREE = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
# The step a job restores its graders from the base commit in: the jobs that
# hold it are the pull-request direction's whole population.
RESTORE_STEP = "- name: Restore the check source from the base commit"
WORKFLOWS = ".github/workflows"


def job_text(text: str, job: str) -> str:
    m = re.search(rf"^  {re.escape(job)}:\n(.*?)(?=^  [a-z][\w-]*:\n|\Z)", text, re.M | re.S)
    return m.group(1) if m else ""


def restore_jobs(text: str) -> list[str]:
    """Each job of one workflow's text that restores its check source from the base."""
    return [j for j in re.findall(r"^  ([a-z][\w-]*):\n", text, re.M) if RESTORE_STEP in job_text(text, j)]


def restoring_jobs(root: Path) -> dict[str, tuple[str, str, str]]:
    """Every job of every workflow under .github/workflows/ that restores its
    check source from the base: key -> (the workflow's path, the job, the
    workflow's text). The key is the job's name, `<workflow stem>/<job>` where
    two workflows share one. The enumeration rule is `RESTORE_STEP`'s text over
    the directory, not a list of names: a job added with the step is graded."""
    found = []
    for wf in sorted((root / WORKFLOWS).glob("*.y*ml")):
        text = wf.read_text()
        found += [(wf.relative_to(root).as_posix(), j, text) for j in restore_jobs(text)]
    names = [j for _, j, _ in found]
    return {j if names.count(j) == 1 else f"{Path(w).stem}/{j}": (w, j, t) for w, j, t in found}


def restored_hit(names, specs, at_tip, covers) -> list[str]:
    """The diff's paths a job grades with the base's copy of: covered by its
    restore pathspecs and held by the base tip. Only there do the head's and
    CI's copies differ, whatever loads them; a path the tip lacks is not
    restored, and a data file the job does not restore reaches CI as the
    branch has it (corpus_excluded.json, #2916's repair)."""
    return sorted(p for p in names if p in at_tip and any(covers(s, p) for s in specs))


# Each runner token a pinned run line passes, as the predictor's CI tree has it.
RUN_TOKENS = {"$PWD": lambda r, tmp: str(r), "$RUNNER_TEMP": lambda r, tmp: str(tmp),
              "${RUNNER_TEMP}": lambda r, tmp: str(tmp),
              "$(git rev-parse HEAD)": lambda r, tmp: (git(r, "rev-parse", "HEAD") or "").strip()}


# What ends a run's argv where the shell sees it unquoted: a command separator,
# a pipe, the close of the `$(...)` it sits in, a stdout redirect (the run's own
# capture) or the line's end. `<` is not one: PR_DROPPED reads the input file.
RUN_ENDS = ";&|)>\n"


def run_argv(tail: str) -> tuple[str, ...]:
    """The argv a run line passes after its program, as the shell splits it.
    Quoted text keeps its `|`, `)` and newlines: a jq filter, or a run inside
    `$(...)` beside a quoted string, never has a quote cut in half."""
    import shlex
    lex = shlex.shlex(tail, posix=True, punctuation_chars=RUN_ENDS)
    lex.whitespace, lex.whitespace_split = " \t\r", True
    argv = []
    for tok in lex:
        if set(tok) <= set(RUN_ENDS):
            break
        argv.append(tok)
    return tuple(argv)


def pinned_runs(text: str, root: Path | None = None) -> list[tuple[str, str, tuple[str, ...]]]:
    """Each program a restoring job runs, from governance.yml's own run text, in
    its order: (job, the program's path, its argv as written). With `root`,
    only a path the tree holds: each run line names both layouts and `test -f`
    runs the one that exists."""
    out = []
    for job in restore_jobs(text):
        body = "\n".join(l for l in job_text(text, job).splitlines() if not l.lstrip().startswith("#"))
        body = body.replace("\\\n", " ")  # a run line continued with a backslash is one line
        for m in re.finditer(r"(?:node|python3(?: -I)?|bash)\s+([\w./-]+\.(?:mjs|py|sh))", body):
            prog = m.group(1)
            run = (job, prog, run_argv(body[m.end():]))
            if (root is None or (root / prog).is_file()) and run not in out:
                out.append(run)
    return out


# The runs the `agreement` arm makes (`--py-json` reads what `--out` writes),
# and the ones that grade nothing, each with its reason.
AGREEMENT_RUNS = {("wave-script", "agreement_py.py", "--out"), ("wave-script", "agreement.mjs", "--py-json")}
GRADER_EXEMPT = {
    ("policy-docs", "policy_lint.mjs", "--report"): "its step ends `|| true`: it prints and never reddens",
}


# What a pull-request run reads off the event or the API, which the predictor
# stands in for. These are tokens it can name, files it can write, and the
# inputs it cannot (a run line naming one is PARTIAL, and its result is never a pass).
PR_BODY = "/tmp/pr-body.md"
PR_FILES = {"/tmp/pr-commits.tsv": "empty", "/tmp/pr-files.txt": "names", "/tmp/pr-existing.txt": "added"}
PR_DROPPED = {"${RED_ARGS[@]}", "${CS_BASE_REPEATS:+--base-repeats}", "$INTENDED", "<"}
PR_TOKENS = ("$PR_BASE", "$PR_HEAD", "$BASE_REF", "$HEAD_REF", "$PR_NUMBER", "$PR_TITLE", "$(cat /tmp/pr-author.txt)")
GRADER_PARTIAL = {
    ("budget-raise-gate", "budget_raise_gate.py", "--base", "--head", "--pr"):
        "the live pull-request reviews, the mandate comments and the PR number",
    ("pr-contract", "policy_lint.mjs", "--pr-body", "--head", "--base", "--title", "--author", "--commits-file",
     "--paths-file", "--existing-file"): "the PR's live title, author, commits and red-check list",
    ("pr-contract", "preflight.sh"): "the intended-file list",
}
GRADER_EXEMPT[("pr-contract", "codescan_wait.py", "--pr", "--base")] = "it queries the code-scanning API and grades no file"
# A program whose every run grades nothing, whatever argv it is handed: the arm
# never runs it, so its runner tokens owe RUN_TOKENS no mapping.
GRADER_EXEMPT_PROGS = {"gh_read_run.py": "it runs the one `gh` read its argv names, retried (#2731), and grades no file"}


# The remedy a refusal carries when the refusing program is itself in the diff:
# the pull request cannot reach the base's copy that grades it.
BOOTSTRAP = ("BOOTSTRAP: no change in this pull request reaches the base's copy; move the registration to "
             "unpinned data the grader reads, or split p1 grader / p2 artifact (fixer.md, decision 0013 Consequences)")


def run_key(job: str, prog: str, argv) -> tuple[str, ...]:
    return (job, Path(prog).name, *(a for a in argv if a.startswith("--")))


ROUND_ROSTERS = "+refs/heads/handoff/audit-r*-roster:refs/remotes/origin/handoff/audit-r*-roster"


def refresh_round_rosters(root: Path) -> str | None:
    """pr-contract fetches the round rosters before its carry check; a seat's
    remote-tracking ref is as old as its last fetch, so a group the roster
    gained since reads as a bad destination. Fetch them into `root` as CI does
    (the grader arm's clone then takes them, `fetch_round_rosters`). None when
    fetched, else the note that the roster read may be stale."""
    try:
        out = subprocess.run(["git", "fetch", "-q", "--no-tags", "origin", ROUND_ROSTERS],
                             cwd=root, capture_output=True, text=True, timeout=60)
        why = f"failed: {' '.join(out.stderr.split())[:240] or 'no output'}" if out.returncode else None
    except subprocess.TimeoutExpired:
        why = "timed out"
    return None if why is None else f"ROSTER UNFETCHED: git fetch of the round rosters {why}; the carry check read this clone's refs"


def fetch_round_rosters(run) -> None:
    """CI's pr-contract fetches the round rosters' remote-tracking refs; a
    --shared clone's own origin/handoff/* are root's local branches, so take
    root's refs/remotes/origin ones. A glob matching nothing is harmless."""
    run("git", "fetch", "-q", "--no-tags", "origin",
        "+refs/remotes/origin/handoff/audit-r*-roster:refs/remotes/origin/handoff/audit-r*-roster")


def main_line_tip(root: Path, tip: str) -> str:
    """The commit `ci_tree_run`'s clone calls origin/main: `tip`'s merge base
    with root's origin/main, which is `tip` itself for any base on main's line.
    A stacked `--base` is a branch head: named main, it put the stack's own
    merges on the first-parent walk agreement.mjs's merge-subject-pr guard
    reads (`merge-base HEAD origin/main`), where CI, whose origin/main is main,
    never walks them. `tip` when origin/main does not resolve."""
    return (git(root, "merge-base", tip, "refs/remotes/origin/main") or "").strip() or tip


def ci_tree_run(root: Path, tip: str, job: str, steps, workflow: str | None = None) -> tuple[str, subprocess.CompletedProcess | None]:
    """Run `steps` (each a function of the tree, its runner and a scratch
    directory) where CI's pull-request run of `job` runs them: the merge of
    HEAD into the base tip (base first). The job's restore pathspecs are checked
    out from that tip, in a clone whose origin/main is `main_line_tip` (a live
    origin/main past the PR moves the merge-subject walk onto its own merges).
    Returns ("unmerged", None) on a conflict, else ("ran", the first failing
    step's process or the last)."""
    import shutil
    import tempfile
    import agreement_py
    from throwaway_git import throwaway_git_clone
    head = (git(root, "rev-parse", "HEAD") or "").strip()
    tmp = Path(tempfile.mkdtemp(prefix="hpo-ci-predict-tree-"))
    r = tmp / "r"
    try:
        env = throwaway_git_clone(root, r, "-q", "--shared", "--no-checkout")

        def run(*a: str, input: str | None = None) -> subprocess.CompletedProcess:
            return subprocess.run(a, cwd=r, env=env, input=input, capture_output=True, text=True)

        run("git", "update-ref", "refs/remotes/origin/main", main_line_tip(root, tip))  # mut:stackbase
        fetch_round_rosters(run)  # mut:roundrefs
        run("git", "checkout", "-q", "--detach", tip)
        if run("git", "merge", "-q", "--no-ff", "-m", f"Merge {head} into {tip}", head).returncode:
            return "unmerged", None
        shutil.rmtree(r / ".claude" / "workflows" / "vendor", ignore_errors=True)
        specs = agreement_py.restore_specs((r / (workflow or agreement_py.WORKFLOW)).read_text(), job)
        (tmp / "pinned.list").write_text(run("git", "diff", "--no-renames", "--name-only", "-z", EMPTY_TREE, tip, "--", *specs).stdout)
        run("git", "checkout", tip, f"--pathspec-from-file={tmp / 'pinned.list'}", "--pathspec-file-nul")
        out = None
        for step in steps:
            out = step(r, run, tmp)
            if out.returncode:
                break
        return "ran", out
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def keyed_jobs(root: Path, base_ref: str) -> tuple[str, dict[str, list[str]], object]:
    """(the base tip, each restoring job the diff keys -> its `restored_hit`,
    agreement_py) -- the tip "" when the base or the workflow does not resolve."""
    home = next((d for d in (".claude/workflows", "tools/policy") if (root / d / "agreement_py.py").is_file()), None)
    tip = (git(root, "rev-parse", "--verify", f"{base_ref}^{{commit}}") or "").strip()
    if home is None or not tip:
        return "", {}, None
    sys.path.insert(0, str(root / home))
    import agreement_py
    wf = root / agreement_py.WORKFLOW
    if not wf.is_file():
        return "", {}, agreement_py
    names = (git(root, "diff", "--name-only", "--no-renames", f"{tip}...HEAD") or "").split()
    at_tip = set((git(root, "ls-tree", "-r", "--name-only", tip) or "").splitlines())
    keyed = {}
    for key, (_, job, text) in restoring_jobs(root).items():
        hit = restored_hit(names, agreement_py.restore_specs(text, job), at_tip, agreement_py.covers)
        if hit:
            keyed[key] = hit
    return tip, keyed, agreement_py


def over(hit: list[str]) -> str:
    return ", ".join(hit[:3]) + (f" and {len(hit) - 3} more" if len(hit) > 3 else "")


def agreement_preds(root: Path, base_ref: str) -> list[tuple[str, str]]:
    """`wave-script`'s agreement lane as CI runs it on the pull request
    (`ci_tree_run`).

    prepr.sh step 3f4 runs the head's copy, push-to-main's direction. The two
    differ only where the diff edits a path the job restores, so that diff is
    the key (`restored_hit`; dev/audit/rca/R10-RCA-2671-WAVE-SCRIPT.md,
    countermeasure A: #2671's registration passed 3f4 and was UNREGISTERED
    under the base's copy). A base without the lane runs none, as the job
    skips it.
    """
    tip, keyed, _ = keyed_jobs(root, base_ref)
    hit = keyed.get("wave-script")
    if not hit or not any(git(root, "cat-file", "-e", f"{tip}:{p}") is not None for p in AGREEMENT):
        return []

    def py(r, run, tmp):
        p = next(p for p in (".claude/workflows/agreement_py.py", "tools/policy/agreement_py.py") if (r / p).is_file())
        return run(sys.executable, "-I", p, "--out", str(tmp / "agreement.json"))

    def lane(r, run, tmp):
        return run("node", next(p for p in AGREEMENT if (r / p).is_file()), "--py-json", str(tmp / "agreement.json"))
    try:
        state, out = ci_tree_run(root, tip, "wave-script", (py, lane))
    except (OSError, StopIteration, ValueError) as e:
        return [("wave-script", f"AGREEMENT UNRUN {type(e).__name__}: {e}")]
    if state == "unmerged":
        return [("wave-script", f"AGREEMENT UNMERGED: HEAD does not merge into {tip[:12]}, "
                                f"and CI runs nothing on a conflict; merge the base first")]
    if out.returncode == 0:
        return []
    lines = [l for l in out.stdout.splitlines() if l.strip()] or [f"rc {out.returncode}: {out.stderr.strip()[-200:]}"]
    why = [l.strip() for l in lines if l.split()[0] in ("UNRESTORED", "DIVERGENT", "UNREGISTERED", "DEAD", "REFUSED")]
    result = next((l for l in reversed(lines) if l.startswith("RESULT ")), lines[-1].strip())
    return [("wave-script", f"AGREEMENT {result} (the base's copy, over {over(hit)})")] + \
           [("wave-script", f"AGREEMENT {w}") for w in why]


def grader_runs(text: str, root: Path, job: str) -> list[tuple[str, tuple[str, ...]]]:
    """The runs of `job` the graders arm makes: every one `pinned_runs` reads
    but the `agreement` arm's and `GRADER_EXEMPT`'s."""
    return [(prog, argv) for j, prog, argv in pinned_runs(text, root)
            if j == job and run_key(j, prog, argv) not in GRADER_EXEMPT.keys() | AGREEMENT_RUNS
            and Path(prog).name not in GRADER_EXEMPT_PROGS]


def grader_gaps(text) -> list[str]:
    """A run line the arm cannot run as CI does (a runner token `RUN_TOKENS`
    does not map), and an exemption no run line still holds. Empty is the
    population closed over the workflows (one text or several)."""
    texts = [text] if isinstance(text, str) else list(text)
    runs = [r for t in texts for r in pinned_runs(t)]
    gaps = [f"{job}: {prog} {' '.join(argv)} passes {a!r}, which RUN_TOKENS does not map"
            for job, prog, argv in runs if Path(prog).name not in GRADER_EXEMPT_PROGS
            for a in argv if "$" in a and a not in RUN_TOKENS
            and a not in PR_TOKENS and a not in PR_DROPPED
            and not any(a.startswith(t) and a[len(t):].startswith("/") for t in RUN_TOKENS)]
    held = {run_key(job, prog, argv) for job, prog, argv in runs}
    gaps += [f"GRADER_EXEMPT: no run line still holds {' '.join(e)}" for e in GRADER_EXEMPT if e not in held]
    return gaps


def grader_preds(root: Path, base_ref: str, body: str | None = None,
                 notes: list | None = None) -> list[tuple[str, str]]:
    """Each run of each restoring job the diff keys (`restored_hit`), in every
    workflow `restoring_jobs` enumerates, as CI runs it on the pull request
    (`ci_tree_run`). That is every `grader_runs` program, restored or the head's own,
    since a head copy that loads a restored file grades with the base's copy of
    it too. The jobs run side by side, one CI tree each; a refusal names the run
    and the restored paths that keyed it. A run reading the event or the API
    (`PR_TOKENS`, `PR_FILES`, the `body`) gets the predictor's stand-in; one in
    `GRADER_PARTIAL` is noted as run without its inputs, whatever it returns, and
    a run needing the body is skipped, noted, without one."""
    from concurrent.futures import ThreadPoolExecutor
    tip, keyed, agreement_py = keyed_jobs(root, base_ref)
    if not keyed:
        return []
    homes = restoring_jobs(root)
    body = Path(body).read_text() if body else None  # the argument is the body file's path
    head = (git(root, "rev-parse", "HEAD") or "").strip()
    branch = (git(root, "rev-parse", "--abbrev-ref", "HEAD") or "").strip()
    subject = (git(root, "log", "-1", "--format=%s") or "").strip()
    paths = lambda *f: git(root, "diff", "--no-renames", "--name-only", *f, f"{tip}...HEAD") or ""
    ctx = {"$PR_BASE": tip, "$PR_HEAD": head, "$BASE_REF": "main", "$HEAD_REF": branch, "$PR_NUMBER": "0",
           "$PR_TITLE": subject, "$(cat /tmp/pr-author.txt)": "hpo-author[bot]"}  # the REST login policy_lint accepts
    said: list[str] = []

    def one(key: str) -> list[tuple[str, str]]:
        wf, job, text = homes[key]
        hit, results = keyed[key], []

        def step(prog, argv):
            def grade(r, run, tmp):
                key_ = run_key(job, prog, argv)
                part = next((why for k, why in GRADER_PARTIAL.items() if key_[:len(k)] == k), None)
                files = {PR_BODY: body, "/tmp/pr-commits.tsv": "", "/tmp/pr-files.txt": paths(),
                         "/tmp/pr-existing.txt": paths("--diff-filter=a")}
                if PR_BODY in argv and body is None:
                    said.append(f"GRADER SKIPPED {job}: {Path(prog).name} reads the pull-request body; "
                                f"pass --body to grade it as CI does")
                    return subprocess.CompletedProcess((), 0, "", "")
                for f, text_ in files.items():
                    (tmp / Path(f).name).write_text(text_ or "")
                args, stdin = [], None
                for i, a in enumerate(argv):
                    if a == "$INTENDED":  # the roster-owned closes: stood in by every issue the body closes
                        args += sorted(set(re.findall(r"\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\s*:?\s+#(\d+)", body or "", re.I)))
                        continue
                    if a in PR_DROPPED and a != "<" or (a == "<" or (i and argv[i - 1] == "<")):
                        if i and argv[i - 1] == "<":
                            stdin = (tmp / Path(a).name).read_text()
                        continue
                    a = ctx.get(a, a)
                    a = str(tmp / Path(a).name) if a in files else a
                    args.append(RUN_TOKENS[a](r, tmp) if a in RUN_TOKENS else
                                next((RUN_TOKENS[t](r, tmp) + a[len(t):] for t in RUN_TOKENS if a.startswith(t + "/")), a))
                cmd = (sys.executable, "-I", prog) if prog.endswith(".py") else ("bash" if prog.endswith(".sh") else "node", prog)
                out = run(*cmd, *args, input=stdin)
                if part:
                    said.append(f"GRADER PARTIAL {job}: {Path(prog).name} ran without {part}; its result is "
                                f"not a pass, a clean run grades only what it could read")
                    if "reviews could not be read" in out.stdout:
                        return subprocess.CompletedProcess(out.args, 0, out.stdout, out.stderr)  # the missing input, not a verdict
                if out.returncode:
                    results.append((prog, argv, out, part))
                return subprocess.CompletedProcess(out.args, 0, out.stdout, out.stderr)  # run every step
            return grade
        runs = grader_runs(text, root, job)
        try:
            state, _ = ci_tree_run(root, tip, job, tuple(step(p, a) for p, a in runs), wf)
        except (OSError, StopIteration, ValueError) as e:
            return [(job, f"GRADER UNRUN {type(e).__name__}: {e}")]
        if state == "unmerged":
            return [(job, f"GRADER UNMERGED: HEAD does not merge into {tip[:12]}, and CI runs nothing "
                          f"on a conflict; merge the base first")]
        preds = []
        for prog, argv, out, part in results:
            lines = [l.strip() for l in out.stdout.splitlines() if l.strip()] or \
                [f"rc {out.returncode}: {out.stderr.strip()[-200:]}"]
            first = next((l for l in lines if l.startswith(("ERROR", "FAIL", "REFUSED", "BLIND", "DEAD", "MISSING",
                                                            "NOT WIRED", "STALE", "DRIFT", "SELF-TEST FAILED"))
                          and "probe, expected" not in l), lines[-1])
            label = " ".join((Path(prog).name, *argv))
            preds.append((job, f"GRADER {label} REFUSED by the base's copy, over {over(hit)}: {first[:240]}"
                               + (f" (partial: ran without {part})" if part else "")
                               + (f" -- {BOOTSTRAP}" if prog in hit else "")))
        return preds
    with ThreadPoolExecutor(max_workers=len(keyed)) as pool:
        out = [p for preds in pool.map(one, sorted(keyed)) for p in preds]
    if notes is not None:
        notes += sorted(set(said))
    return out


def orphans(changed, closure):
    """A changed file in no closure and on no list: entities.py's refusal."""
    return [("fast", f"UNCLASSIFIED {f}: in no measured closure and not on "
             f"INERT -- tests/entities.py refuses it, and every script that "
             f"imports it is UNDER-SCOPED")
            for f in closure.orphan_files() if f in changed]


def stale_pin_preds(problems, base):
    """`completeness_problems` lines as ledger predictions, scoped to the diff.

    A problem line starts `FILE:SCOPE KIND DIGEST[#N]: ...`. It refuses when
    FILE or the pin's own file under tests/mutation_ledger/ is in the diff;
    otherwise it is main's, and prints as a warning job (`mutation`).
    """
    names = git(Path.cwd(), "diff", "--name-only", "--no-renames", f"{base}...HEAD") or ""
    changed = set(names.split())
    ledger = [c.rsplit("/", 1)[-1] for c in changed if c.startswith("tests/mutation_ledger/")]
    out = []
    for p in problems:
        key = p.split(": ", 1)[0]
        file_, _, rest = key.partition(":")
        parts = rest.split(" ")
        stem = ""
        if len(parts) == 3:
            stem = f"{parts[0]}.{parts[1]}.{parts[2].split('#')[0]}"
        mine = file_ in changed or (stem and any(n.startswith(stem) for n in ledger))
        out.append(("ledger", f"STALE PIN {p}") if mine else
                   ("mutation", f"STALE PIN ON MAIN (not this diff's) {p}"))
    return out


def null_control_preds(m, files: list[str]) -> list[tuple[str, str]]:
    """`mutation`'s null-control refusal over a pool's files, CI's `null_for`."""
    if files and m.null_for([{"file": f} for f in files]) is None:
        return [("mutation", f"NO NULL CONTROL in {', '.join(files)}: no full-line "
                 "comment to drive the null control; add one")]
    return []


def unpinned(base):
    """`mutation`'s source-only ratchet, CI's own functions, no mutant run."""
    import mutation_table as m
    budgets = m.load_budgets()
    sites = m.inventory()
    pinned_out = m.unpinned_sites(budgets, sites)
    # The other direction (RCA stale-pins): a pin whose site the diff edited,
    # moved or deleted. `mutation` refuses it from the same `inventory()` this
    # already ran, and `mutation-autofix` only adds pins, never drops one.
    # Diff-scoped like every other refusing arm: a stale pin main already
    # carries is the orchestrator's, so it warns and names main.
    stale = stale_pin_preds(m.completeness_problems(budgets, sites), base)
    base_sites = m.base_unpinned_sites(base, sites)
    if base_sites is None:
        return stale + [("mutation", f"BASE UNREADABLE {base}: the ratchet has nothing "
                 f"to compare against, and CI refuses that too")]
    added = m.added_unpinned(pinned_out, base_sites, m.diff_sides(base))
    keyed = m.added_keys(added)
    # `tests / mutation` refuses a pool with no whole-line comment (null_for) and
    # no autofix job repairs it (#2997 rounds 1 and 2): a red, not a warning.
    nonull = null_control_preds(m, sorted({s["file"] for _, s in keyed}))
    return stale + nonull + [("mutation", f"ADDED UNPINNED {k}: {s['old'].strip()[:60]}")
                             for k, s in keyed]


# --- diff-scoped class ratchet (R12-OWNER-CLASS-RATCHET-PACKET) -------------
CLASS_RATCHET_CONFIG = "dev/audit/config/class_ratchet.json"
_CLASS_PKG = "custom_components/heatpump_optimizer"
_RATCHET_HELPER = "tools/audit/classes/ratchet.py"
_CLASS_MANIFEST = f"{_CLASS_PKG}/manifest.json"  # an existence test finds the tree by it, so no open shows it

# The scope vocabulary of a class's `reads` in CLASS_RATCHET_CONFIG, what its enumerator reads:
#   "pkg_py"    top-level custom_components/heatpump_optimizer/*.py
#   "pkg_py_r"  recursive custom_components/heatpump_optimizer/**/*.py
#   "any_py"    any tracked *.py (git ls-files -z "*.py")
#   "any_js"    any tracked JavaScript file (.js, .mjs, .cjs)
#   other       exact repo-relative path, or prefix ending in "/*" or "/**/*.py";
#               a "*" path segment matches any one segment, so a round directory
#               is named "dev/audit/rounds/*/..." and no round is hardcoded


def _scope_matches(path: str, spec: str) -> bool:
    if "/*/" in spec:
        head, _, tail = spec.partition("/*/")
        if not path.startswith(head + "/"):
            return False
        seg, sep, rest = path[len(head) + 1:].partition("/")
        return bool(seg and sep) and _scope_matches(f"{head}/{seg}/{rest}", f"{head}/{seg}/{tail}")
    if spec == "any_py":
        return path.endswith(".py")
    if spec == "any_js":
        return path.endswith((".js", ".mjs", ".cjs"))
    if spec == "pkg_py_r":
        return path.startswith(_CLASS_PKG + "/") and path.endswith(".py")
    if spec == "pkg_py":
        return (path.startswith(_CLASS_PKG + "/") and path.endswith(".py")
                and "/" not in path[len(_CLASS_PKG) + 1:])
    if spec.endswith("/**/*.py"):
        return path.startswith(spec[:-len("**/*.py")]) and path.endswith(".py")
    if spec.endswith("/*"):
        return path.startswith(spec[:-1])
    return path == spec


def class_ratchet_select(classes: dict, changed: set[str]) -> list[str]:
    """Sorted class IDs whose enumerator reads any path in `changed` (or is itself changed)."""
    if not changed:
        return []
    selected: list[str] = []
    # The driver reads every class, and the config holds every class's recorded count.
    ratchet_touched = bool({_RATCHET_HELPER, CLASS_RATCHET_CONFIG} & changed)
    for cid in sorted(classes):
        entry = classes[cid]
        if ratchet_touched or entry.get("enumerator") in changed:
            selected.append(cid)
            continue
        specs = entry.get("reads")
        if not isinstance(specs, list) or not specs:
            # Fail closed; tests/class_ratchet.py refuses the entry by name (`ratchet.undeclared_reads`).
            selected.append(cid)
            continue
        extra = (f"{_CLASS_PKG}/www/heatpump-optimizer-card.js",) if (
            cid == "N-step-grid" and "--no-card" not in entry.get("args", ())) else ()
        if any(_scope_matches(p, s) for p in changed for s in (*specs, *extra)):
            selected.append(cid)
    return selected


def _load_ratchet_module(root: Path):
    """Load tools/audit/classes/ratchet.py from `root`, else beside this tool."""
    import importlib.util
    cand = root / _RATCHET_HELPER
    if not cand.is_file():
        cand = Path(__file__).resolve().parents[2] / _RATCHET_HELPER
    spec = importlib.util.spec_from_file_location("_hpo_class_ratchet_driver", cand)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {cand}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# The third-party packages an enumerator imports. One missing from this interpreter is
# the seat's environment, reported unavailable; any other failed import is the diff's.
_RATCHET_DEPS = ("numpy", "voluptuous")


def _missing_dep(out: str) -> str | None:
    """The `_RATCHET_DEPS` package a silent enumerator's output says is not installed."""
    m = re.search(r"^ModuleNotFoundError: No module named '([\w.]+)'", out, re.M)
    return m[1] if m and m[1] in _RATCHET_DEPS else None


def _run_enumerator(root: Path, entry: dict, timeout_s: int, trace: Path | None = None) -> tuple[str, int]:
    """One enumerator's output and rc; `trace` is a directory whose sitecustomize
    records its reads (`class_reads`)."""
    import os
    env = {**os.environ, "PYTHONPATH": os.pathsep.join(
        [*([str(trace)] if trace else []), str(root / "tests" / "hastub"), str(root / "custom_components")])}
    if trace:
        env["PYTHONPYCACHEPREFIX"] = str(trace / "pyc")
    for pin in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        env.setdefault(pin, "1")
    try:
        p = subprocess.run([sys.executable, str(root / entry["enumerator"]), *entry.get("args", [])],
                           cwd=root, env=env, capture_output=True, text=True, timeout=timeout_s)
        return p.stdout + p.stderr, p.returncode
    except subprocess.TimeoutExpired:
        return f"timed out after {timeout_s}s", -124


def eval_class_ratchet(root: Path, changed: set[str], runner=None) -> dict:
    """Evaluate diff-selected class_ratchet enumerators in `root` deterministically."""
    cfg_path = root / CLASS_RATCHET_CONFIG
    if not cfg_path.is_file():
        gone = [f"{CLASS_RATCHET_CONFIG} is deleted by this diff"] if CLASS_RATCHET_CONFIG in changed else []
        return {"selected": [], "refusals": gone, "drops": [], "unavailable": [],
                "summary": [f"FAIL {g}" for g in gone]}
    try:
        classes = json.loads(cfg_path.read_text())["classes"]
        if not isinstance(classes, dict):
            raise TypeError("classes is not a mapping")
    except (OSError, ValueError, KeyError, TypeError) as e:
        msg = f"UNREADABLE {type(e).__name__}: {e}"
        return {"selected": [], "refusals": [msg], "drops": [], "unavailable": [], "summary": [f"FAIL {msg}"]}
    selected = class_ratchet_select(classes, changed)
    if not selected:
        return {"selected": [], "refusals": [], "drops": [], "unavailable": [], "summary": []}
    ratchet = _load_ratchet_module(root)

    def one(cid: str) -> tuple[str, int | None, int, int, str]:
        entry = classes[cid]
        if runner is not None:
            out, rc = runner(root, cid, entry)
        elif not (root / entry["enumerator"]).is_file():
            return cid, None, 0, -1, f"enumerator {entry['enumerator']} is missing"
        else:
            out, rc = _run_enumerator(root, entry, ratchet.TIMEOUT_S)
        got = ratchet.read_key(out, entry["key"])
        seam_rx = entry.get("seam")
        n_seams = len(re.findall(seam_rx, out, re.M)) if seam_rx else (got or 0)
        return cid, got, n_seams, rc, out

    from concurrent.futures import ThreadPoolExecutor
    workers = max(1, min(4, len(selected)))
    if workers == 1:
        results = [one(selected[0])]
    else:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(one, selected))
    refusals: list[str] = []
    drops: list[str] = []
    unavailable: list[str] = []
    summary: list[str] = []
    for cid, got, n_seams, rc, out in results:
        entry = classes[cid]
        key, rec, issue = entry["key"], entry["count"], entry.get("issue", 0)
        dep = _missing_dep(out) if got is None else None
        if dep:
            unavailable.append(f"{cid}: not measured, this python3 has no {dep}; CI's `fast` measures it")
            summary.append(f"UNAVAILABLE {unavailable[-1]}")
        elif got is None:
            why = out.strip() if rc == -1 else (
                "timed out" if rc == -124 else f"enumerator printed no {key}= line (silent enumerator, rc={rc})")
            refusals.append(f"{cid}: {why}")
            summary.append(f"SILENT {cid}: {why}")
        elif got > rec:
            refusals.append(f"{cid}: {key}={got} above recorded {rec} (#{issue}) -- "
                            f"close the new seam, or name why it is not one")
            summary.append(f"RISE {cid}: {key}={got} above recorded {rec} (+{got - rec}, #{issue})")
        elif entry.get("seam") and n_seams != got:
            refusals.append(f"{cid}: {n_seams} seam line(s) named for {key}={got}: "
                            f"the seam regex and the count disagree")
            summary.append(f"MISMATCH {cid}: {n_seams} seam line(s) for {key}={got}")
        elif got < rec:
            drops.append(f"{cid}: {key}={got} below recorded {rec}: set count={got} in {CLASS_RATCHET_CONFIG}")
            summary.append(f"DROP {cid}: {key}={got} below recorded {rec} (-{rec - got}; re-record count={got})")
        else:
            summary.append(f"ok {cid}: {key}={got} (recorded {rec})")
    return {"selected": selected, "refusals": refusals, "drops": drops, "unavailable": unavailable, "summary": summary}


def class_ratchet_preds(root: Path, changed: set[str], notes: list | None = None,
                        runner=None) -> list[tuple[str, str]]:
    """Diff-scoped class_ratchet arm: refuse a count off its record, above or below, and a silent enumerator; note unmeasured classes."""
    res = eval_class_ratchet(root, changed, runner=runner)
    if notes is not None:
        notes += [f"CLASS RATCHET UNAVAILABLE {u}" for u in res["unavailable"]]
    return [("fast", f"CLASS RATCHET {r}") for r in [*res["refusals"], *(f"DROP {d}" for d in res["drops"])]]


# The arms, in the order they run. `--only` selects one where a caller needs a
# single question answered. `prepr.sh --fill-red` derives the `mutation` red
# alone, and reaching it by running every other arm cost 6.5 s of CPU against
# the 5 s budget the seat's checks meet (eight others then; R10-FLOW-JIDOKA's
# review, 2026-10-26).
ARMS = ("orphans", "layout", "privacy", "wiring", "mutants", "agreement", "graders", "no-recording",
        "under-scoped", "inert-siblings", "left-inert", "mutation", "self-test-reads",
        "step-replay", "selftest-scope", "class-ratchet")
# The arms that run a gate's programs, minutes where they are keyed: run on
# --record-self-tests (prepr 6d) or by name, never on a default call, so
# body_push.sh's seconds-budget run leaves them to prepr (R10-RCA-PREPR-HEAD-GRADERS).
GATED_ARMS = ("self-test-reads", "graders", "step-replay", "selftest-scope", "class-ratchet")


def arm_runs(name: str, only: str | None, record: bool) -> bool:
    """Whether `predict` runs arm ``name``: the one arm ``only`` names, else
    every arm, a gated one only under ``record``."""
    return name == only if only is not None else (record or name not in GATED_ARMS)


def run_arms(arms, only: str | None, record: bool) -> list[tuple[str, str]]:
    """The predictions of each ``(name, arm)`` in order, for the arms `arm_runs` admits."""
    preds: list[tuple[str, str]] = []
    for name, arm in arms:
        if arm_runs(name, only, record):
            preds += arm()
    return preds


def is_red(job: str, line: str) -> bool:
    """A prediction that sets the rc: every arm but `mutation`'s warnings. The
    null-control refusal is `mutation`'s one red, as no autofix job repairs it."""
    return job != "mutation" or line.startswith("NO NULL CONTROL")


def predict(root: Path, base_ref: str, pairs: set | None = None,
            scripts: set | None = None, body: str | None = None,
            only: str | None = None, record: bool = False,
            notes: list | None = None) -> tuple[int, list[tuple[str, str]], str]:
    if only is not None and only not in ARMS:
        raise SystemExit(f"ci_predict: --only {only} is not one of {', '.join(ARMS)}")
    base = (git(root, "merge-base", base_ref, "HEAD") or "").strip()
    if not base:
        return 2, [], f"no merge base between {base_ref} and HEAD"
    if body:  # the carry arm, and the graders arm's pr-contract run, read the round roster
        stale = refresh_round_rosters(root)  # mut:roundfetch
        if stale and notes is not None:
            notes.append(stale)
    sys.path[:0] = [str(root / "tests"), str(root / "tests" / "hastub")]
    import closure
    names = git(root, "diff", "--name-only", "--no-renames", f"{base}...HEAD") or ""
    tracked = set((git(root, "ls-files") or "").split())
    diff_all = set(names.split())
    changed = {p for p in diff_all if p in tracked}
    table = json.loads((root / "tests" / "closures.json").read_text())
    closures, inert_reads = table["closures"], table.get("inert_reads", {})
    arms = (
        ("orphans", lambda: orphans(changed, closure)),
        ("layout", lambda: layout_preds(root, base)),
        ("privacy", lambda: privacy_preds(root)),
        ("wiring", lambda: wiring_preds(root, changed)),
        ("mutants", lambda: mutant_preds(root, changed)),
        ("agreement", lambda: agreement_preds(root, base_ref)),
        ("graders", lambda: grader_preds(root, base_ref, body, notes)),
        ("no-recording", lambda: no_recording(root, base, changed, closure)),
        ("under-scoped", lambda: under_scoped(root, base, changed, tracked, closures,
                                              inert_reads, closure, pairs, scripts)),
        ("inert-siblings", lambda: inert_siblings(
            changed, inert_reads, closure, pairs,
            inert_imports(root, base, changed, tracked, closures, closure))),
        ("left-inert", lambda: left_inert(changed, closures, inert_reads, closure, scripts)),
        ("mutation", lambda: unpinned(base)),
        ("self-test-reads", lambda: self_test_reads(root, changed, closures, inert_reads,
                                                    closure, scripts, notes=notes)),
        ("step-replay", lambda: step_replay_preds(root, base, changed, notes)),
        ("selftest-scope", lambda: selftest_scope_preds(root, base, notes)),
        ("class-ratchet", lambda: class_ratchet_preds(root, diff_all, notes)),
    )
    preds = run_arms(arms, only, record)
    if body:
        preds += carry_preds(root, body)
    seen, out = set(), []
    for p in preds:
        if p not in seen:
            seen.add(p)
            out.append(p)
    return (1 if any(is_red(j, l) for j, l in out) else 0), out, base


def apply_inert(root: Path, pairs: set) -> list[tuple[str, str]]:
    """Add each (script, file) to `inert_reads` through the table's one writer.

    What CI's Linux recording would merge: the read is a child process's, so
    a Darwin `--single` cannot record it, and a hand edit of the JSON is the
    layout `closure.layout_errors` refuses. Returns the pairs it added.
    """
    import closure
    path = root / "tests" / "closures.json"
    payload = json.loads(path.read_text())
    table = payload.setdefault("inert_reads", {})
    added = sorted(p for p in pairs if p[1] not in table.get(p[0], ()))
    for script, f in added:
        table[script] = sorted(set(table.get(script, ())) | {f})
    if added:
        closure.write_closures(path, payload)
    return added


def _script_seconds(entry: dict) -> float:
    raw = entry.get("seconds")
    if isinstance(raw, bool) or not isinstance(raw, (int, float)):
        return 0.0
    return float(raw)


def _partition_closure_scripts(
    root: Path, scripts: set[str]
) -> tuple[list[tuple[str, float]], list[tuple[str, float]], int]:
    """Split scripts into (local, oversized, lease_seconds) by recorded duration.

    A script whose recorded duration exceeds `gate_lock.LEASE_SECONDS` cannot
    finish `--single` inside one gate lease, so callers direct seats to wait
    for CI `closures-autofix` instead of running `--single` locally.
    """
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tests"))
    import closure  # noqa: PLC0415  (tests/closure.py owns the recordings)
    import gate_lock  # noqa: PLC0415  (tests/gate_lock.py owns LEASE_SECONDS)
    lease = gate_lock.LEASE_SECONDS
    rec = closure.recorded_table(root / "tests" / "closures.json")
    local: list[tuple[str, float]] = []
    oversized: list[tuple[str, float]] = []
    for s in sorted(scripts):
        secs = _script_seconds(rec.get(s, {}))
        if secs > lease:
            oversized.append((s, secs))
        else:
            local.append((s, secs))
    return local, oversized, lease


def closure_remedy(root: Path, check_output: str) -> str:
    """One-line remedy for `prepr.sh`'s `closures_verdict` from `closure.py check` output."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tests"))
    import closure  # noqa: PLC0415  (tests/closure.py owns stale_scripts)
    scripts = closure.stale_scripts(check_output)
    if not scripts:
        return ("run `./tests/derive_closures.sh --single <script>` for each UNDER-SCOPED "
                "script and commit tests/closures.json, the commit closures-autofix would push")
    local, oversized, lease = _partition_closure_scripts(root, scripts)
    parts = []
    if local:
        cmds = "; ".join(f"./tests/derive_closures.sh --single {s}" for s, _ in local)
        parts.append(f"run `{cmds}` and commit tests/closures.json, the commit closures-autofix would push")
    if oversized:
        names = ", ".join(f"{s} ({sec:.0f} s)" for s, sec in oversized)
        parts.append(f"wait for CI `closures-autofix` for {names} (exceeds {lease} s gate lease)")
    return "; ".join(parts)


def repairs(root: Path, preds, scripts: set) -> list[str]:
    """The repair line for each refusing closures/fast arm, before the handoff.

    Before a PR exists no bot runs, so the arm's repair is the fixer's
    (dev/audit/rca/R10-HANDOFF-PREPR-BOUNCE.md, countermeasure M3). A closure
    is re-recorded with `--single` per script whose recorded duration fits
    within `gate_lock.LEASE_SECONDS` (one took five times that on a Darwin seat,
    the RCA's section 1); a script exceeding `LEASE_SECONDS` is directed to CI
    `closures-autofix`. A file in no closure is classified in the same diff.
    """
    out = []
    local: list[tuple[str, float]] = []
    oversized: list[tuple[str, float]] = []
    if scripts:
        local, oversized, lease = _partition_closure_scripts(root, scripts)
        if local:
            secs = sum(sec for _, sec in local)
            many = len(local) > 3
            out.append(f"an UNDER-SCOPED closure is re-recorded in the diff, one script at a time: "
                       f"{'; '.join(f'tests/derive_closures.sh --single {s}' for s, _ in local)} "
                       f"(CI's last recordings of the {len(local)} took {secs:.0f} s in all)"
                       + ("; that many is the orchestrator's to record on Linux, asked for before the handoff"
                          if many else ""))
        if oversized:
            names = ", ".join(f"{s} ({sec:.0f} s)" for s, sec in oversized)
            out.append(f"an UNDER-SCOPED closure above the {lease} s gate lease is left to CI "
                       f"`closures-autofix`: {names}")
    local_names = {s for s, _ in local}
    oversized_names = {s for s, _ in oversized}

    def _via_for(prefix: str) -> str:
        if not (local and oversized):
            return "CI `closures-autofix` above" if oversized else "the --single above"
        hit_local = False
        hit_over = False
        for j, ln in preds:
            if j == "closures" and ln.startswith(prefix):
                found = set(re.findall(r"tests/[A-Za-z0-9_./-]+\.py", ln[len(prefix):]))
                if found & local_names:
                    hit_local = True
                if found & oversized_names:
                    hit_over = True
        if hit_over and not hit_local:
            return "CI `closures-autofix` above"
        if hit_local and not hit_over:
            return "the --single above"
        return "the --single above (within lease) or CI `closures-autofix` above (oversized)"

    if any(j == "closures" and l.startswith("UNDER-SCOPED INERT") for j, l in preds):
        via = _via_for("UNDER-SCOPED INERT")
        out.append("an UNDER-SCOPED INERT module is one a closure's process imports, so `--apply-inert` "
                   "cannot clear it: it leaves INERT through INERT_EXCEPT in tests/closure.py and joins "
                   f"the closure by {via}, the route #3345's topic_grammar.py took")
    if any(j == "closures" and l.startswith("SELF-TEST READS INERT") for j, l in preds):
        via = _via_for("SELF-TEST READS INERT")
        out.append("a SELF-TEST READS INERT file is one the host really records, so `--apply-inert` "
                   "cannot clear it: it leaves INERT through INERT_EXCEPT in tests/closure.py and "
                   f"joins the host's closure by {via}, the route #2883 took "
                   "(dev/audit/rca/R10-RCA-CLOSURE-ARGV.md)")
    if any(j == "fast" and l.startswith("LAYOUT") for j, l in preds):
        out.append("a LAYOUT refusal is repaired in the diff as `python3 -I tests/layout.py --guard` "
                   "names it: a re-added moved path goes where it lives, a citation is re-pointed to "
                   "its new path, and a new file goes where tests/layout.json says")
    if any(j == "wave-script" for j, _ in preds):
        out.append("an AGREEMENT refusal is CI's verdict under the base's copy of the lane, so an edit to "
                   "the lane is graded by the copy it replaces: repair what the base's copy refuses, and a "
                   "registration only the head's copy carries has no local repair "
                   "(dev/audit/rca/R10-RCA-2671-WAVE-SCRIPT.md, cause 3): the body names it under ## Red checks")
    if any(l.startswith("GRADER ") for _, l in preds):
        out.append("a GRADER refusal is CI's verdict under the base's copy of every path the job restores, so an "
                   "exclusion, registration or rule written into a restored grader, or into anything it loads, is "
                   "graded by the copy it replaces: move it into the data the grader reads (corpus_excluded.json "
                   "for named-docs, #2916's repair), or land the grader change first "
                   "(dev/audit/rca/R10-RCA-PREPR-HEAD-GRADERS.md); the body names it under ## Red checks")
    if any(j == "instrument" and l.startswith("STEP REPLAY") for j, l in preds):
        out.append("a STEP REPLAY red is the step's own grep missing a line its self-test no longer prints, "
                   "or the self-test failing: rerun the step's run text from governance.yml, then fix the "
                   "tool or the step's grep (#3245)")
    if any(j == "instrument" and not l.startswith("STEP REPLAY") for j, l in preds):
        out.append("a REF PRIVACY refusal is repaired as `python3 -I tools/audit/seat/ref_privacy.py --check` "
                   "names it: a push site guarded and registered in PUSHERS, a published host path scrubbed")
    if any(j == "fast" and l.startswith("UNCLASSIFIED") for j, l in preds):
        out.append("an UNCLASSIFIED file is classified in the diff (CLAUDE.md): one a test script reads joins "
                   "that script's closure through tests/derive_closures.sh --single <script>; one no script "
                   "reads goes on INERT in tests/closure.py")
    if any(j == "fast" and l.startswith("CLASS RATCHET ") for j, l in preds):
        out.append("a CLASS RATCHET refusal is repaired by closing the new seam (or verifying why "
                   "the enumerator flagged it): `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py <CLASS>`")
    return out


# --- re-keying `## Unpinned sites` after a main merge (P70, P125) -----------
# open_pr.sh and update_pr.sh merge origin/main into a handoff. A main commit that inserts a line
# above a disposed site shifts its `file:line KIND` key. Step 7d of prepr then refuses a body whose
# every disposition still holds (2026-10-25: 19 sites on R10-PARAMS-OWNER, 15 on R10-ARCH-SHAPES,
# each a fixer round trip). A key is rewritten only when its line, mapped through
# `git diff -U0 <from> HEAD -- <file>`, lands outside every hunk on a line whose text is identical.
# That text must also occur once in the file at HEAD, and the mutation
# inventory must still hold that KIND there. A
# changed, removed, ambiguous or new site is left as it is, so 7d still refuses it; no disposition
# is ever written. The rewrite is recorded as one `## Head` note (head_note.py).
SITE_KEY = re.compile(r"(?<![A-Za-z0-9_./-])([A-Za-z0-9_./-]+\.py):(\d+) ([A-Z][A-Z_]*)(?![A-Za-z0-9_])")
HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+\d+(?:,(\d+))? @@", re.M)


def moved_line(diff: str, line: int) -> int | None:
    """`line` at the diff's old side, at its new side; None when a hunk changed or removed it."""
    shift = 0
    for a, b, d in HUNK.findall(diff):
        a, b, d = int(a), int(b or 1), int(d or 1)
        if b == 0:  # an insertion after old line a
            shift += d if a < line else 0
        elif a <= line < a + b:
            return None
        elif a + b <= line:
            shift += d - b
    return line + shift


def inventory_kinds(root: Path, path: str) -> set[str]:
    """The `file:line KIND` keys the mutation inventory holds for one file at the worktree."""
    sys.path[:0] = [str(root / "tests"), str(root / "tests" / "hastub")]
    import mutation_table as m
    return {m.triage_key(s) for s in m.inventory([root / path])}


def rekey_body(root: Path, body: str, frm: str, kinds=inventory_kinds) -> tuple[str, list[str], list[str]]:
    """The body with its moved keys rewritten, the `old -> new` list, and each key kept with why."""
    lines = body.split("\n")
    on, done, kept, cache = False, [], [], {}
    for n, text in enumerate(lines):
        if text.startswith("## "):
            on = re.fullmatch(r"## Unpinned sites\s*", text) is not None
        if not on:
            continue
        def one(mt):
            f, old, kind = mt.group(1), int(mt.group(2)), mt.group(3)
            key = f"{f}:{old} {kind}"
            if f not in cache:
                cache[f] = (git(root, "diff", "-U0", "--no-renames", frm, "HEAD", "--", f),
                            show(root, frm, f), show(root, "HEAD", f))
            diff, was, now = cache[f]
            if diff is None or was is None or now is None:
                kept.append(f"{key}: {f} does not read at {frm[:12]} and HEAD"); return mt.group(0)
            new = moved_line(diff, old)
            if new is None:
                kept.append(f"{key}: the merge changed or removed its line"); return mt.group(0)
            if new == old:
                return mt.group(0)
            w, h = was.split("\n"), now.split("\n")
            if not (0 < old <= len(w) and 0 < new <= len(h)) or w[old - 1] != h[new - 1]:
                kept.append(f"{key}: line {new} at HEAD is not its text"); return mt.group(0)
            if h.count(h[new - 1]) != 1:
                kept.append(f"{key}: its text is on {h.count(h[new - 1])} lines at HEAD"); return mt.group(0)
            if f"{f}:{new} {kind}" not in kinds(root, f):
                kept.append(f"{key}: the inventory holds no {kind} at line {new}"); return mt.group(0)
            done.append(f"{key} -> {f}:{new} {kind}")
            return f"{f}:{new} {kind}"
        lines[n] = SITE_KEY.sub(one, text)
    return "\n".join(lines), done, kept


def rekey_main(root: Path, path: str, frm: str) -> int:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from head_note import prefix
    body = Path(path).read_text()
    out, done, kept = rekey_body(root, body, frm)
    for k in kept:
        print(f"REKEY KEPT {k}")
    for d in done:
        print(f"REKEY {d}")
    if done:
        head = (git(root, "rev-parse", "HEAD") or "").strip()
        out = prefix(out, f"`{head}` re-keys {len(done)} `## Unpinned sites` line(s) the main merge moved "
                          f"from `{frm}`, each to the line at this head with identical text and kind "
                          f"(`ci_predict.py --rekey-body`): " + "; ".join(done) + ".")
        Path(path).write_text(out)
    print(f"REKEY: {len(done)} re-keyed, {len(kept)} kept")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--apply-inert", action="store_true",
                    help="write every predicted INERT READS entry, then predict again")
    ap.add_argument("--body", help="the pull-request body: also predict pr-contract's carry check")
    ap.add_argument("--only", choices=ARMS,
                    help="run only this arm: a caller that needs one question answered")
    ap.add_argument("--record-self-tests", action="store_true",
                    help="also record each changed file's own self-test a gate script runs "
                         "(SELF-TEST READS: seconds per file) and run each restoring job's programs "
                         "the diff keys (GRADER: minutes where keyed) and the instrument-self-tests steps it keys "
                         "(STEP REPLAY, within STEP_REPLAY_BUDGET), so prepr's 6d passes it")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--class-reads", action="store_true",
                    help="measure what each class-ratchet enumerator opens against its class's `reads`")
    ap.add_argument("--rekey-body", metavar="BODY", help="re-key BODY's moved `## Unpinned sites` lines in place")
    ap.add_argument("--from", dest="frm", metavar="SHA", help="with --rekey-body: the code sha the keys were taken at")
    ap.add_argument("--closure-remedy", action="store_true",
                    help="read `closure.py check` output on stdin and print one remedy line")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    root = Path((git(Path.cwd(), "rev-parse", "--show-toplevel") or ".").strip())
    if args.class_reads:
        return class_reads_main(root)
    if args.rekey_body:
        if not args.frm:
            ap.error("--rekey-body needs --from <code-sha>")
        return rekey_main(root, args.rekey_body, args.frm)
    if args.closure_remedy:
        print(closure_remedy(root, sys.stdin.read()))
        return 0
    pairs: set[tuple[str, str]] = set()
    scripts: set[str] = set()
    notes: list[str] = []
    rc, preds, base = predict(root, args.base, pairs, scripts, args.body, args.only,
                              args.record_self_tests, notes)
    if args.apply_inert and rc != 2:
        added = apply_inert(root, pairs)
        for script, f in added:
            print(f"APPLIED inert_reads {script}: {f}")
        if added:
            scripts = set()
            notes = []
            rc, preds, base = predict(root, args.base, None, scripts, args.body, args.only,
                                      args.record_self_tests, notes)
    if rc == 2:
        print(f"CI PREDICT: {base}")
        return 2
    for job, line in preds:
        print(f"PREDICT {JOB.get(job, job):<8} {line}")
    for line in notes:
        print(f"NOTE    {line}")
    if any(j == "ledger" for j, _ in preds):
        print("CI PREDICT: a STALE PIN's file under tests/mutation_ledger/ is "
              "deleted by hand; `mutation-autofix` never drops one, and pins "
              "the edited line afresh once it is gone")
    jobs = sorted({JOB.get(j, j) for j, l in preds if is_red(j, l)})
    sites = sum(1 for j, l in preds if j == "mutation" and l.startswith("ADDED"))
    if sites:
        print(f"CI PREDICT: {sites} unpinned site(s) the diff adds -- a "
              f"warning; the body owes each a line under ## Unpinned sites")
    inert = sum(1 for j, l in preds if j == "closures" and l.startswith("INERT READS"))
    if inert:
        print("CI PREDICT: an INERT READS entry is written with "
              "`python3 tools/pr/ci_predict.py --apply-inert` and committed: "
              "the entry CI's Linux recording would merge, before the push, "
              "where the bot's repair after it costs a red closures run and a "
              "commit on the reviewed head")
    for line in repairs(root, preds, scripts):
        print(f"CI PREDICT: {line}")
    if jobs:
        reds = sum(1 for j, l in preds if is_red(j, l))
        who = ("`--apply-inert` repairs them" if inert == reds else
               f"`--apply-inert` repairs the {inert} INERT READS, the lines "
               f"above the rest" if inert else
               "the lines above name each arm's repair")
        boot = sum(1 for j, l in preds if is_red(j, l) and "BOOTSTRAP:" in l)
        print(summary_line(reds, boot, jobs, base, who))
    else:
        ran = args.record_self_tests or args.only == "self-test-reads"
        seen = (" unless a changed file's own self-test makes it" if ran else "")
        print(f"CI PREDICT: no closures, fast, governance or instrument red predicted against "
              f"{base[:12]} (a data-file read is not seen{seen})")
    return rc


def summary_line(reds: int, boot: int, jobs, base: str, who: str) -> str:
    """The closing line over `reds` predicted reds, `boot` of them BOOTSTRAP
    (the refusing program is itself in the diff: split or move, not repair)."""
    tail = ("repair before the handoff; " if boot < reds else "") + who
    return (f"CI PREDICT: {reds} predicted red(s) on {', '.join(jobs)} "
            f"against {base[:12]} -- {tail}" + (f" ({boot} BOOTSTRAP: split or move, not repair)" if boot else ""))


def wiring_self_test(root: Path) -> int:
    """`wiring_preds` over a planted unwired tool, its wired twin and a null."""
    import shutil
    import tempfile
    src = root / "tools" / "audit" / "seat" / "selftest_wiring.py"
    if not src.is_file():
        print("  FAIL the wiring arm has no selftest_wiring.py to drive")
        return 1
    bad = 0
    with tempfile.TemporaryDirectory() as d:
        t = Path(d)
        (t / "tools" / "audit" / "seat").mkdir(parents=True)
        shutil.copy2(src, t / "tools" / "audit" / "seat" / "selftest_wiring.py")
        (t / "tools" / "x.py").write_text('if __name__ == "__main__":\n    pass  # --self-test\n')
        wf = t / ".github" / "workflows"
        wf.mkdir(parents=True)
        unwired = "jobs:\n  j:\n    steps:\n      - run: echo nothing\n"
        wired = "jobs:\n  j:\n    steps:\n      - run: python3 -I tools/x.py --self-test\n"
        cases = [
            ("an unwired self-testing tool the diff adds is predicted red",
             unwired, {"tools/x.py"}, 1),
            ("the same tool named by a workflow run line is not", wired, {"tools/x.py"}, 0),
            ("null control: a tool main already carries is not this branch's", unwired, set(), 0),
        ]
        for label, body, changed, want in cases:
            wf.joinpath("w.yml").write_text(body)
            got = len(wiring_preds(t, changed))
            print(f"  {'ok  ' if got == want else 'FAIL'} {label}")
            bad += got != want
        # The index arms: a MISMATCH on an instrument page, changed and not.
        seat = t / "tools" / "audit" / "seat"
        (seat / "instruments").mkdir()
        page = "tools/audit/seat/instruments/a.py.md"
        (seat / "INSTRUMENTS.md").write_text("- [`z.py`](instruments/a.py.md) — a\n")
        (t / page).write_text("# `a.py`\n\n- `a.py` — a.\n")
        wf.joinpath("w.yml").write_text(wired)
        for label, changed, want in (
                ("a planted MISMATCH on a changed instrument page is predicted red", {page}, 1),
                ("null control: the same MISMATCH on a page the diff leaves alone", set(), 0)):
            got = len(wiring_preds(t, changed))
            print(f"  {'ok  ' if got == want else 'FAIL'} {label}")
            bad += got != want
    return bad


def mutant_self_test(root: Path) -> int:
    """`mutant_preds` over a planted driver: a moved anchor, the intact twin, a null."""
    import tempfile
    bad = 0
    with tempfile.TemporaryDirectory() as d:
        t = Path(d)
        seat = t / "tools" / "audit" / "seat"
        seat.mkdir(parents=True)
        (t / ".github" / "workflows").mkdir(parents=True)
        (t / ".github" / "workflows" / "governance.yml").write_text(
            "      - run: python3 -I tools/audit/seat/r10_x_mutants.py --self-test\n")
        (seat / "r10_x_mutants.py").write_text(
            'import sys\nT = "tools/audit/seat/owner.py"\n'
            'src = open(T).read()\n'
            'sys.exit(0 if src.count("ANCHOR") == 1 else (print("FAIL T3 anchor occurs once") or 1))\n')
        (seat / "other.py").write_text("x = 1\n")
        owner = seat / "owner.py"
        cases = [
            ("a planted target edited so its anchor is gone is predicted red",
             "x = 1\n", {"tools/audit/seat/owner.py"}, 1),
            ("the same target with its anchor intact is predicted green",
             "ANCHOR\n", {"tools/audit/seat/owner.py"}, 0),
            ("a diff touching only the driver runs it: the driver is its own target",
             "x = 1\n", {"tools/audit/seat/r10_x_mutants.py"}, 1),
            ("null control: a diff touching no planted target runs no driver (the anchor is gone, no red)",
             "x = 1\n", {"tools/audit/seat/other.py"}, 0),
        ]
        for label, body, changed, want in cases:
            owner.write_text(body)
            got = len(mutant_preds(t, changed))
            print(f"  {'ok  ' if got == want else 'FAIL'} {label}")
            bad += got != want
    return bad


def null_control_self_test(root: Path) -> int:
    """`null_control_preds` over a comment-free pool, a commented one and a mix.

    Both files are planted under a scratch `mutation_table.ROOT`: a production
    module named here is a fixture any edit adding a comment to it breaks, as
    #4108's flow_meter.py did, though the predicate never changed.
    """
    import tempfile
    sys.path[:0] = [str(root / "tests"), str(root / "tests" / "hastub")]
    import mutation_table as m
    bare, commented = "pool/bare.py", "pool/commented.py"
    bad = 0
    keep = {n: getattr(m, n) for n in ("ROOT", "load_budgets", "inventory", "unpinned_sites",
            "completeness_problems", "base_unpinned_sites", "added_unpinned", "diff_sides")}
    scratch = tempfile.TemporaryDirectory()
    try:
        m.ROOT = Path(scratch.name)
        (m.ROOT / "pool").mkdir()
        (m.ROOT / bare).write_text("x = 1\n")
        (m.ROOT / commented).write_text("# a whole-line comment\nx = 1\n")
        for label, files, want in (
                ("a pool of only a comment-free file is predicted red", [bare], 1),
                ("null control: a pool holding a commented file predicts nothing", [commented], 0),
                ("a mixed pool still has a null control", [bare, commented], 0),
                ("an empty pool predicts nothing", [], 0)):
            got = len(null_control_preds(m, files))
            print(f"  {'ok  ' if got == want else 'FAIL'} {label}")
            bad += got != want
        # The real path: predict(only="mutation") over a diff adding one unpinned
        # site, so `unpinned()`'s call site and `is_red` are driven, not only the
        # predicate (review of #3042 round 1: both survived). Only site discovery
        # is stubbed; `null_for` reads the planted file.
        for label, f, want in (
                ("an unpinned site in a comment-free file is refused, rc=1", bare, 1),
                ("null control: the same site in a commented file is no refusal, rc=0", commented, 0)):
            site = {"file": f, "line": 1, "kind": "CMP", "old": "x == 1"}
            m.load_budgets, m.inventory = (lambda: {}), (lambda: [])
            m.unpinned_sites = lambda b, s, site=site: [site]
            m.completeness_problems = lambda b, s: []
            m.base_unpinned_sites = lambda ref, s: []
            m.added_unpinned = lambda u, b, sides: u
            m.diff_sides = lambda ref: (set(), set())
            rc, preds, _ = predict(root, "HEAD", only="mutation")
            ok = rc == want and any(l.startswith("NO NULL CONTROL") for _, l in preds) == bool(want)
            print(f"  {'ok  ' if ok else 'FAIL'} {label}")
            bad += not ok
    finally:
        for n, v in keep.items():
            setattr(m, n, v)
        scratch.cleanup()
    return bad


def recorded_repair_self_test(repo_root: Path) -> int:
    """The --single repair line prices its scripts from the per-script recordings
    (tests/closures_recorded/, closure.recorded_table), never a closures.json table,
    and routes scripts exceeding gate_lock.LEASE_SECONDS to CI closures-autofix."""
    import tempfile
    sys.path.insert(0, str(repo_root / "tests"))
    import gate_lock  # noqa: PLC0415
    lease = gate_lock.LEASE_SECONDS
    checks: list[tuple[str, bool, object]] = []
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        d = root / "tests" / "closures_recorded" / "tests"
        d.mkdir(parents=True)
        (d / "a.py.json").write_text('{"rc": 0, "seconds": 12.0}\n')
        (d / "b.py.json").write_text('{"rc": 0, "seconds": 30.0}\n')
        (d / "at.py.json").write_text(f'{{"rc": 0, "seconds": {float(lease)}}}\n')
        (d / "over.py.json").write_text(f'{{"rc": 0, "seconds": {lease + 0.1}}}\n')
        (d / "big.py.json").write_text('{"rc": 0, "seconds": 4064.8}\n')
        (d / "bad_bool.py.json").write_text('{"rc": 0, "seconds": true}\n')
        (d / "bad_str.py.json").write_text('{"rc": 0, "seconds": "9999"}\n')
        (d / "bad_null.py.json").write_text('{"rc": 0, "seconds": null}\n')
        (d / "x1.py.json").write_text('{"rc": 0, "seconds": 1.0}\n')
        (d / "x2.py.json").write_text('{"rc": 0, "seconds": 2.0}\n')
        (d / "x3.py.json").write_text('{"rc": 0, "seconds": 3.0}\n')
        (d / "x4.py.json").write_text('{"rc": 0, "seconds": 4.0}\n')
        (root / "tests" / "closures.json").write_text(
            '{"closures": {}, "recorded": {"tests/a.py": {"rc": 0, "seconds": 999.0}}}\n')
        got = repairs(root, [], {"tests/a.py", "tests/b.py"})
        none = repairs(root, [], {"tests/c.py"})
        at_got = repairs(root, [], {"tests/at.py"})
        over_got = repairs(root, [], {"tests/over.py"})
        mixed = repairs(root, [], {"tests/a.py", "tests/big.py"})
        inert_over = repairs(root, [
            ("closures", "UNDER-SCOPED INERT tests/big.py: x"),
            ("closures", "SELF-TEST READS INERT tests/big.py: y"),
        ], {"tests/big.py"})
        inert_mixed_over = repairs(root, [
            ("closures", "UNDER-SCOPED INERT tests/big.py: x"),
        ], {"tests/a.py", "tests/big.py"})
        inert_mixed_both = repairs(root, [
            ("closures", "UNDER-SCOPED INERT mod.py: read by 2 script(s) (tests/a.py, tests/big.py)"),
        ], {"tests/a.py", "tests/big.py"})
        inert_mixed_local = repairs(root, [
            ("closures", "UNDER-SCOPED INERT mod.py: read by 1 script(s) (tests/a.py)"),
        ], {"tests/a.py", "tests/big.py"})
        bad_got = repairs(root, [], {"tests/bad_bool.py", "tests/bad_str.py", "tests/bad_null.py"})
        three_plus_big = repairs(root, [], {"tests/x1.py", "tests/x2.py", "tests/x3.py", "tests/big.py"})
        four_local = repairs(root, [], {"tests/x1.py", "tests/x2.py", "tests/x3.py", "tests/x4.py"})
        rem_at = closure_remedy(root, "UNDER-SCOPED: tests/at.py really reads 1 file(s)\n")
        rem_over = closure_remedy(root, "UNDER-SCOPED: tests/over.py really reads 1 file(s)\n")
        rem_mixed = closure_remedy(root, "UNDER-SCOPED: tests/a.py really reads 1 file(s)\n"
                                         "UNDER-SCOPED: tests/big.py really reads 1 file(s)\n")
        rem_inert = closure_remedy(root, "INERT READS UNDER-APPROXIMATED: x\n    tests/big.py: docs/x.md\n")
        rem_fallback = closure_remedy(root, "NOT A FILE: bad entry\n")
    live_big = repairs(repo_root, [], {"tests/entities.py"})
    live_fast = repairs(repo_root, [], {"tests/golden.py"})
    live_rem_big = closure_remedy(repo_root, "UNDER-SCOPED: tests/entities.py really reads 1 file(s)\n")
    live_rem_fast = closure_remedy(repo_root, "UNDER-SCOPED: tests/golden.py really reads 1 file(s)\n")
    checks.extend([
        ("the --single repair line sums the scripts' per-script recordings (42 s), not a legacy table's",
         bool(got) and "took 42 s in all" in got[0], got),
        ("null control: a script with no recording adds 0 s",
         bool(none) and "took 0 s in all" in none[0], none),
        (f"boundary: seconds == LEASE_SECONDS ({lease}) still gets --single only",
         len(at_got) == 1 and "tests/derive_closures.sh --single tests/at.py" in at_got[0]
         and "closures-autofix" not in at_got[0], at_got),
        (f"boundary: seconds == LEASE_SECONDS + 0.1 ({lease + 0.1}) gets closures-autofix only",
         len(over_got) == 1 and "closures-autofix" in over_got[0]
         and "tests/over.py" in over_got[0] and "--single" not in over_got[0]
         and "derive_closures.sh" not in over_got[0], over_got),
        ("mixed set splits fast (--single) and oversized (closures-autofix) into separate lines",
         len(mixed) == 2
         and "tests/derive_closures.sh --single tests/a.py" in mixed[0]
         and "tests/big.py" not in mixed[0] and "took 12 s in all" in mixed[0]
         and "closures-autofix" in mixed[1] and "tests/big.py" in mixed[1]
         and "4065 s" in mixed[1] and "--single" not in mixed[1], mixed),
        ("oversized script with INERT warnings names closures-autofix and never --single",
         bool(inert_over) and all("--single" not in ln and "derive_closures.sh" not in ln for ln in inert_over)
         and any("closures-autofix" in ln for ln in inert_over), inert_over),
        ("mixed set with INERT warning for oversized script routes INERT line to closures-autofix only",
         len(inert_mixed_over) == 3
         and "by CI `closures-autofix` above" in inert_mixed_over[2]
         and "the --single above" not in inert_mixed_over[2], inert_mixed_over),
        ("mixed set with INERT warning touching both scripts names both --single and closures-autofix",
         len(inert_mixed_both) == 3
         and "the --single above (within lease) or CI `closures-autofix` above (oversized)" in inert_mixed_both[2],
         inert_mixed_both),
        ("mixed set with INERT warning for local script only keeps the --single above",
         len(inert_mixed_local) == 3
         and "by the --single above," in inert_mixed_local[2], inert_mixed_local),
        ("malformed seconds (bool/str/null) fall back safely to 0 s (--single)",
         len(bad_got) == 1 and "took 0 s in all" in bad_got[0]
         and "closures-autofix" not in bad_got[0], bad_got),
        ("3 local + 1 oversized does not trigger >3 local orchestrator warning",
         len(three_plus_big) == 2
         and "asked for before the handoff" not in three_plus_big[0]
         and "closures-autofix" in three_plus_big[1], three_plus_big),
        ("4 local scripts still trigger >3 local orchestrator warning",
         len(four_local) == 1 and "asked for before the handoff" in four_local[0], four_local),
        ("live control: tests/entities.py (> LEASE_SECONDS) names closures-autofix only",
         len(live_big) == 1 and "closures-autofix" in live_big[0]
         and "tests/entities.py" in live_big[0] and "--single" not in live_big[0]
         and "derive_closures.sh" not in live_big[0], live_big),
        ("live null control: tests/golden.py (<= LEASE_SECONDS) names --single only",
         len(live_fast) == 1 and "tests/derive_closures.sh --single tests/golden.py" in live_fast[0]
         and "closures-autofix" not in live_fast[0], live_fast),
        ("closure_remedy boundary: == LEASE_SECONDS keeps --single",
         "./tests/derive_closures.sh --single tests/at.py" in rem_at and "wait for CI" not in rem_at, rem_at),
        ("closure_remedy boundary: > LEASE_SECONDS directs to closures-autofix only",
         "closures-autofix" in rem_over and "tests/over.py" in rem_over
         and "--single" not in rem_over and "derive_closures.sh" not in rem_over, rem_over),
        ("closure_remedy mixed: splits fast (--single) and oversized (closures-autofix)",
         "./tests/derive_closures.sh --single tests/a.py" in rem_mixed
         and "--single tests/big.py" not in rem_mixed
         and "wait for CI `closures-autofix` for tests/big.py" in rem_mixed, rem_mixed),
        ("closure_remedy handles INERT READS heading for oversized scripts",
         "closures-autofix" in rem_inert and "tests/big.py" in rem_inert
         and "--single" not in rem_inert, rem_inert),
        ("closure_remedy NOT A FILE fallback keeps generic --single <script>",
         "./tests/derive_closures.sh --single <script>" in rem_fallback, rem_fallback),
        ("closure_remedy live control: tests/entities.py names closures-autofix only",
         "closures-autofix" in live_rem_big and "tests/entities.py" in live_rem_big
         and "--single" not in live_rem_big and "derive_closures.sh" not in live_rem_big, live_rem_big),
        ("closure_remedy live null control: tests/golden.py keeps --single",
         "./tests/derive_closures.sh --single tests/golden.py" in live_rem_fast
         and "wait for CI" not in live_rem_fast, live_rem_fast),
    ])
    bad = 0
    for label, ok, val in checks:
        print(f"  {'ok  ' if ok else 'FAIL'} {label}{'' if ok else ' -- ' + repr(val)}")
        bad += not ok
    return bad


# Records every `open` of a python process and of its python children: a child given a
# PYTHONPATH of its own (N-leaf-imports-solver, N-step-grid) would otherwise run unhooked.
_READS_HOOK = """import os, sys
_dir = os.path.dirname(os.path.abspath(__file__))
_fd = os.open(os.path.join(_dir, "reads"), os.O_WRONLY | os.O_CREAT | os.O_APPEND)
def _hook(ev, a):
    if ev == "open" and isinstance(a[0], (str, bytes)):
        os.write(_fd, os.fsencode(os.path.abspath(a[0])) + b"\\n")
    elif ev == "subprocess.Popen" and isinstance(a[3], dict):
        if _dir not in a[3].get("PYTHONPATH", ""):
            a[3]["PYTHONPATH"] = _dir + os.pathsep + a[3].get("PYTHONPATH", "")
sys.addaudithook(_hook)
"""


def class_reads(root: Path, classes: dict) -> dict[str, tuple[set[str], str | None]]:
    """Per class, the tracked files its enumerator opens, and the package it lacked, if any."""
    import tempfile
    from concurrent.futures import ThreadPoolExecutor
    root = root.resolve()
    timeout_s = _load_ratchet_module(root).TIMEOUT_S
    tracked = set((git(root, "ls-files") or "").splitlines())

    def one(cid: str) -> tuple[set[str], str | None]:
        with tempfile.TemporaryDirectory(prefix="hpo-class-reads-") as td:
            trace = Path(td).resolve()
            (trace / "sitecustomize.py").write_text(_READS_HOOK)
            (trace / "reads").touch()
            out, _rc = _run_enumerator(root, classes[cid], timeout_s, trace)
            seen = (trace / "reads").read_text(errors="replace").splitlines()
        return {ln[len(f"{root}/"):] for ln in seen if ln.startswith(f"{root}/")} & tracked, _missing_dep(out)

    order = sorted(classes, key=lambda c: (bool(classes[c].get("gate_self_test")), c))  # slow classes first
    with ThreadPoolExecutor(max_workers=4) as pool:
        return dict(zip(order, pool.map(one, order)))


def unselected_reads(classes: dict, reads: dict) -> list[str]:
    """Each measured read whose change `class_ratchet_select` would not run its class for."""
    return [f"{cid} reads {p}" for cid, (opened, _dep) in sorted(reads.items())
            for p in sorted(opened) if cid not in class_ratchet_select(classes, {p})
            ] + [f"{cid} opened no tracked file: the hook read nothing" for cid, (o, _d) in sorted(reads.items()) if not o]


def class_reads_main(root: Path) -> int:
    """`--class-reads`: each class's `reads` against what its enumerator opens in this tree."""
    classes = json.loads((root / CLASS_RATCHET_CONFIG).read_text())["classes"]
    reads = class_reads(root, classes)
    for cid, (opened, dep) in sorted(reads.items()):
        print(f"{cid}: {len(opened)} tracked file(s) opened{f', stopped: no {dep}' if dep else ''}")
    miss = unselected_reads(classes, reads)
    for m in miss:
        print(f"UNSELECTED {m}")
    partial = sum(dep is not None for _o, dep in reads.values())
    print(f"CLASS READS: {len(reads)} class(es), {len(miss)} unselected read(s), {partial} stopped early")
    return 1 if miss else 2 if partial else 0


def class_ratchet_self_test(root: Path) -> int:
    """Diff-scoped class-ratchet arm over a real throwaway git repo and real enumerators."""
    import shutil
    import tempfile
    sys.path.insert(0, str(root / "tests"))
    from throwaway_git import throwaway_git_init
    bad = 0

    def ck(label: str, ok: bool, detail: str = "") -> None:
        nonlocal bad
        print(f"  {'ok  ' if ok else 'FAIL'} class-ratchet: {label}{' -- ' + detail if not ok and detail else ''}")
        bad += not ok

    real_classes = json.loads((root / CLASS_RATCHET_CONFIG).read_text())["classes"]
    missing = _load_ratchet_module(root).undeclared_reads(real_classes)
    ck("every class in class_ratchet.json declares its `reads`", not missing, str(missing))
    # The exact selections below are written for these classes, so a class added later breaks none of them.
    known = {c: real_classes[c] for c in (
        "N-dropped-refresh", "N-finally-return", "N-leaf-imports-solver", "N-mode-coupled-write",
        "N-order-coupling", "N-record-before-send", "N-restore-race", "N-silent-zero", "N-solve-recompute",
        "N-stale-step-actuation", "N-staleness", "N-step-grid", "N-swallowed-failure",
        "N-unbudgeted-background", "N-uncleared-issue", "P1", "P11", "P2") if c in real_classes}
    ck("class-ratchet runs under --record-self-tests and by name, never on a default call",
       (arm_runs("class-ratchet", None, True), arm_runs("class-ratchet", "class-ratchet", False),
        arm_runs("class-ratchet", None, False)) == (True, True, False))
    ck("select: the config selects every ratcheted class",
       class_ratchet_select(real_classes, {CLASS_RATCHET_CONFIG}) == sorted(real_classes))
    ck("select: a tests/hastub module selects the three classes that import the package, and N-finally-return",
       class_ratchet_select(known, {"tests/hastub/homeassistant/util/dt.py"})
       == ["N-finally-return", "N-leaf-imports-solver", "N-staleness", "N-step-grid"])
    ck("select: a translation selects only N-leaf-imports-solver",
       class_ratchet_select(known, {f"{_CLASS_PKG}/translations/en.json"}) == ["N-leaf-imports-solver"])
    ck("select: tools/audit/enumerate.py and a round's D1/s3/out file select N-swallowed-failure",
       class_ratchet_select(known, {"tools/audit/enumerate.py"}) == ["N-finally-return", "N-swallowed-failure"]
       and class_ratchet_select(known, {"dev/audit/rounds/x/D1/s3/out/a.txt"}) == ["N-swallowed-failure"])
    ck("select: manifest.json selects the three classes that find the tree by it",
       class_ratchet_select(known, {_CLASS_MANIFEST}) == ["N-solve-recompute", "N-stale-step-actuation", "P2"])
    nested = class_ratchet_select(known, {f"{_CLASS_PKG}/sub/x.py"})
    ck("select: a nested package .py selects the recursive classes and no top-level-only one",
       "P1" in nested and not {"P2", "P11", "N-staleness"} & set(nested), str(nested))
    # The slow classes (`gate_self_test` false) are read by `--class-reads`, which runs all.
    quick = {c: e for c, e in real_classes.items() if e.get("gate_self_test")}
    reads = class_reads(root, quick)
    unselected = unselected_reads(real_classes, reads)
    ck(f"domain: every tracked file the {len(quick)} quick enumerators open selects its class",
       not unselected, str(unselected[:9]))
    for cid, (_opened, dep) in sorted(reads.items()):
        if dep:
            print(f"  note class-ratchet: domain: {cid} stopped at a missing {dep}, its later reads unmeasured")
    ck("domain null: a read outside every scope, and a class the hook read nothing for, are named",
       unselected_reads(real_classes, {"P11": ({"docs/x.md"}, None), "P2": (set(), None)})
       == ["P11 reads docs/x.md", "P2 opened no tracked file: the hook read nothing"])
    ck("domain: the hook follows a child process given a PYTHONPATH of its own",
       bool(reads["N-step-grid"][1]) or any(p.startswith("tests/hastub/") for p in reads["N-step-grid"][0]))
    ck("select: empty and non-py docs diffs select no class",
       class_ratchet_select(known, set()) == []
       and class_ratchet_select(known, {"docs/guide.md"}) == [])
    ck("select: www JS selects N-finally-return, and N-step-grid only without --no-card",
       class_ratchet_select(known, {f"{_CLASS_PKG}/www/heatpump-optimizer-card.js"}) == ["N-finally-return"]
       and "N-step-grid" in class_ratchet_select(
           {"N-step-grid": {**real_classes["N-step-grid"], "args": []}},
           {f"{_CLASS_PKG}/www/heatpump-optimizer-card.js"}))
    ck("select: tools/other.py selects only N-finally-return",
       class_ratchet_select(known, {"tools/other.py"}) == ["N-finally-return"])
    ck("select: tools/replay/export.py selects N-finally-return and N-silent-zero",
       class_ratchet_select(known, {"tools/replay/export.py"}) == ["N-finally-return", "N-silent-zero"])
    ck("select: services.yaml selects only N-step-grid",
       class_ratchet_select(known, {f"{_CLASS_PKG}/services.yaml"}) == ["N-step-grid"])
    ck("select: top-level package .py selects every known class",
       class_ratchet_select(known, {f"{_CLASS_PKG}/coordinator.py"}) == sorted(known))
    ck("select: touching an enumerator selects that class and N-finally-return",
       class_ratchet_select(known, {"tools/audit/classes/p11_write_record.py"})
       == ["N-finally-return", "P11"])
    ck("select: touching ratchet.py selects every known class",
       class_ratchet_select(known, {_RATCHET_HELPER}) == sorted(known))
    round_reads = sorted(str(q.relative_to(root)) for q in root.glob("dev/audit/rounds/*/D14/s1/step_grid.py"))
    ck("select: a round-directory read selects its class with no round hardcoded",
       bool(round_reads) and all(class_ratchet_select(known, {r}) == ["N-finally-return", "N-step-grid"]
                                 for r in round_reads)
       and class_ratchet_select(known, {"dev/audit/rounds/x/D14/s2/step_grid.py"}) == ["N-finally-return"])
    ck("select: a class with no `reads`, or one that is no list, fails closed on any non-empty diff",
       all(class_ratchet_select({"N-future": {"enumerator": "x.py", **e}}, {"docs/x.md"}) == ["N-future"]
           for e in ({}, {"reads": []}, {"reads": "pkg_py"})))

    clean_coord = (
        "class HeatPumpOptimizerCoordinator(DataUpdateCoordinator):\n"
        "    async def async_request_refresh(self):\n"
        "        if solve_gate.absorb_request(solve_gate.gate_for(self), self._refresh_task is not None):\n"
        "            return\n"
        "        await super().async_request_refresh()\n\n"
        "def _noop():\n"
        "    try:\n"
        "        pass\n"
        "    finally:\n"
        "        pass\n\n"
        "async def set_mode(coordinator, mode):\n"
        "    coordinator.mode = mode\n"
        "    await coordinator.async_request_refresh()\n"
    )
    planted_coord = clean_coord.replace(
        "        if solve_gate.absorb_request(solve_gate.gate_for(self), self._refresh_task is not None):\n"
        "            return\n",
        "",
    )
    fixture_cfg = {
        "classes": {
            "N-dropped-refresh": real_classes["N-dropped-refresh"],
            "N-finally-return": {**real_classes["N-finally-return"], "count": 0},
        }
    }
    with tempfile.TemporaryDirectory(prefix="hpo-ci-predict-ratchet-") as td:
        r = Path(td)
        env = throwaway_git_init(r, "-q", "-b", "main")

        def g(*a: str) -> str:
            return subprocess.run(["git", *a], cwd=r, env=env, capture_output=True, text=True, check=True).stdout.strip()

        for rel in ("tools/audit/classes/ratchet.py",
                    "tools/audit/classes/n_dropped_refresh.py",
                    "tools/audit/classes/n_finally_return.py"):
            dst = r / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(root / rel, dst)
        (r / "dev/audit/config").mkdir(parents=True)
        (r / CLASS_RATCHET_CONFIG).write_text(json.dumps(fixture_cfg))
        (r / "tests").mkdir()
        (r / "tests/closure.py").write_text("")
        (r / "tests/closures.json").write_text('{"closures": {}, "inert_reads": {}}')
        (r / "docs").mkdir()
        (r / "docs/note.md").write_text("base\n")
        coord = r / _CLASS_PKG / "coordinator.py"
        coord.parent.mkdir(parents=True)
        # Null control 1 base carries a planted seam with count=0 so a non-matching diff
        # would refuse if it failed to skip the enumerators.
        coord.write_text(planted_coord)
        g("add", "-A")
        g("commit", "-qm", "base-with-seam")
        b_seam = g("rev-parse", "HEAD")
        (r / "docs/note.md").write_text("non-production edit\n")
        g("commit", "-qam", "non-prod")
        n1: list[str] = []
        rc1, p1, _ = predict(r, b_seam, only="class-ratchet", notes=n1)
        ck("null control 1 (non-production diff) skips enumerators even when tree holds a seam",
           rc1 == 0 and p1 == [] and n1 == [], str((rc1, p1, n1)))

        # Clean base for null control 2, positive +1 control, drop control, and deletion control.
        g("checkout", "-q", "-B", "clean", b_seam)
        coord.write_text(clean_coord)
        g("commit", "-qam", "clean-base")
        base = g("rev-parse", "HEAD")
        coord.write_text(clean_coord + "# harmless comment\n")
        g("commit", "-qam", "clean-prod")
        n2: list[str] = []
        rc2, p2, _ = predict(r, base, only="class-ratchet", notes=n2)
        ck("null control 2 (clean production diff) runs selected classes and passes",
           rc2 == 0 and p2 == [] and n2 == [], str((rc2, p2, n2)))

        g("checkout", "-q", "-B", "pos", base)
        coord.write_text(planted_coord)
        g("commit", "-qam", "plant-seam")
        n3: list[str] = []
        rc3, p3, _ = predict(r, base, only="class-ratchet", notes=n3)
        ck("positive control (planted +1 seam) predicts fast refusal",
           rc3 == 1 and any(j == "fast" and l.startswith("CLASS RATCHET N-dropped-refresh: open=1 above recorded 0")
                            for j, l in p3), str((rc3, p3, n3)))
        ck("repairs() names tests/class_ratchet.py on a CLASS RATCHET prediction only",
           any("tests/class_ratchet.py" in ln for ln in repairs(r, p3, set()))
           and not any("tests/class_ratchet.py" in ln for ln in repairs(r, [], set())))

        # Drop control: recorded count 1 while tree reads 0 -> refused, as tests/class_ratchet.py refuses it.
        g("checkout", "-q", "-B", "drop", base)
        drop_cfg = {"classes": {**fixture_cfg["classes"],
                                "N-dropped-refresh": {**fixture_cfg["classes"]["N-dropped-refresh"], "count": 1}}}
        (r / CLASS_RATCHET_CONFIG).write_text(json.dumps(drop_cfg))
        coord.write_text(clean_coord + "# drop check\n")
        g("commit", "-qam", "drop")
        n4: list[str] = []
        rc4, p4, _ = predict(r, base, only="class-ratchet", notes=n4)
        ck("a count below its record is a predicted red",
           rc4 == 1 and any("CLASS RATCHET DROP N-dropped-refresh: open=0 below recorded 1" in line for _j, line in p4),
           str((rc4, p4, n4)))

        # Pure deletion of a production file must still trigger selection in predict()
        # (kills the mutant passing tracked-only `changed` instead of `diff_all`).
        g("checkout", "-q", "-B", "del", base)
        extra = r / _CLASS_PKG / "extra.py"
        extra.write_text(
            "class HeatPumpOptimizerCoordinator(DataUpdateCoordinator):\n"
            "    async def async_request_refresh(self):\n"
            "        if solve_gate.absorb_request(solve_gate.gate_for(self), self._refresh_task is not None):\n"
            "            return\n"
            "        await super().async_request_refresh()\n"
        )
        coord.write_text(
            "def _noop():\n    try:\n        pass\n    finally:\n        pass\n\n"
            "async def set_mode(coordinator, mode):\n"
            "    coordinator.mode = mode\n"
            "    await coordinator.async_request_refresh()\n"
        )
        g("add", "-A")
        g("commit", "-qm", "override-in-extra")
        base_del = g("rev-parse", "HEAD")
        extra.unlink()
        g("add", "-A")
        g("commit", "-qm", "pure-del-extra")
        rc_d, p_d, _ = predict(r, base_del, only="class-ratchet")
        ck("pure deletion of a production file is selected by predict() (not dropped by tracked filter)",
           rc_d == 1 and any(j == "fast" and "N-dropped-refresh: open=1 above recorded 0" in l for j, l in p_d),
           str((rc_d, p_d)))

        # Silent enumerator and unreadable config fail closed.
        silent = class_ratchet_preds(r, {f"{_CLASS_PKG}/coordinator.py"},
                                     runner=lambda _r, cid, _e: ("no key here\n", 0) if cid == "N-dropped-refresh" else ("RESULT seams=0\n", 0))
        ck("silent enumerator predicts refusal",
           any(j == "fast" and "N-dropped-refresh" in l and "silent enumerator" in l for j, l in silent),
           str(silent))
        dropped = fixture_cfg["classes"]["N-dropped-refresh"]
        one_cfg = {"classes": {"N-dropped-refresh": dropped}}
        (r / CLASS_RATCHET_CONFIG).write_text(json.dumps(one_cfg))
        touched = {f"{_CLASS_PKG}/coordinator.py"}
        mism = class_ratchet_preds(r, touched, runner=lambda *_: ("open=0\nOPEN a\n", 0))
        ck("a seam line the count does not hold predicts refusal",
           len(mism) == 1 and "the seam regex and the count disagree" in mism[0][1], str(mism))
        slow = r / "slow.py"
        slow.write_text("import time\ntime.sleep(60)\n")
        ck("a timed-out enumerator is silent, never a count",
           _run_enumerator(r, {"enumerator": "slow.py"}, 1) == ("timed out after 1s", -124))
        late = class_ratchet_preds(r, touched, runner=lambda *_: ("timed out after 1s", -124))
        ck("a timed-out enumerator predicts refusal", len(late) == 1 and late[0][1].endswith(": timed out"), str(late))
        for mod, want in (("voluptuous", "note"), ("heatpump_optimizer.gone", "refusal")):
            ns: list[str] = []
            text = f"Traceback (most recent call last):\nModuleNotFoundError: No module named '{mod}'\n"
            ps = class_ratchet_preds(r, touched, ns, runner=lambda *_: (text, 1))
            ck(f"an enumerator failing on `import {mod}` is a {want}",
               (len(ps), len(ns)) == ((0, 1) if want == "note" else (1, 0)), str((ps, ns)))
        (r / CLASS_RATCHET_CONFIG).write_text(json.dumps(
            {"classes": {"N-dropped-refresh": {**dropped, "enumerator": "tools/audit/classes/gone.py"}}}))
        gone = class_ratchet_preds(r, touched)
        ck("a missing enumerator is named missing",
           len(gone) == 1 and gone[0][1].endswith("enumerator tools/audit/classes/gone.py is missing"), str(gone))
        (r / CLASS_RATCHET_CONFIG).unlink()
        ck("a diff deleting the config predicts refusal; a tree without one, untouched, does not",
           len(class_ratchet_preds(r, {CLASS_RATCHET_CONFIG})) == 1 and class_ratchet_preds(r, touched) == [])

        # The recorded count alone re-recorded below the tree: the config is the whole diff.
        g("checkout", "-q", "-f", "-B", "cfg", "drop")
        coord.write_text(planted_coord)
        g("commit", "-qam", "seam recorded")
        base_cfg = g("rev-parse", "HEAD")
        (r / CLASS_RATCHET_CONFIG).write_text(json.dumps(fixture_cfg))
        g("commit", "-qam", "wrong re-record")
        rc_c, p_c, _ = predict(r, base_cfg, only="class-ratchet")
        ck("a config-only diff recording a count below the tree predicts refusal",
           rc_c == 1 and any("N-dropped-refresh: open=1 above recorded 0" in l for _, l in p_c), str((rc_c, p_c)))
        (r / CLASS_RATCHET_CONFIG).write_text("{bad json")
        unr = class_ratchet_preds(r, {f"{_CLASS_PKG}/coordinator.py"})
        ck("unreadable class_ratchet.json predicts refusal",
           len(unr) == 1 and "CLASS RATCHET UNREADABLE" in unr[0][1], str(unr))
    return bad


def self_test() -> int:
    """The carry arm over a plant and a null, through carry_audit's own audit."""
    import tempfile
    root = Path((git(Path.cwd(), "rev-parse", "--show-toplevel") or ".").strip())
    sys.path.insert(0, str(root / "tools" / "audit"))
    import carry_audit
    grp = next(n for n, g in carry_audit.load_dests(root).groups.items()
               if carry_audit.Dests.live(g))  # a destination is carry_receivable, not merely open
    body = "## Forward-carry\n\n- %s\n\n  Carry: %s\n"
    cases = [("a carry to a live group of the roster is predicted green", body % ("a finding", grp), 0),
             ("a carry to a group the roster lacks is predicted red", body % ("a finding", "R10-NO-SUCH-GROUP"), 1),
             ("a finding with no carry at all is predicted red", "## Forward-carry\n\n- a finding\n", 1)]
    bad = 0
    for label, text, want in cases:
        with tempfile.NamedTemporaryFile("w", suffix=".md") as f:
            f.write(text)
            f.flush()
            got = 1 if carry_preds(root, f.name) else 0
        print(f"  {'ok  ' if got == want else 'FAIL'} {label}")
        bad += got != want
    bad += plant_self_test(root)
    bad += self_test_reads_self_test(root)
    bad += rekey_self_test()
    bad += wiring_self_test(root)
    bad += mutant_self_test(root)
    bad += null_control_self_test(root)
    bad += graders_self_test(root)
    bad += step_replay_self_test(root)
    bad += selftest_scope_self_test()
    bad += gated_arms_self_test()
    bad += roundref_self_test(root)
    bad += stackbase_self_test(root)
    bad += import_arm_self_test()
    bad += recorded_repair_self_test(root)
    bad += class_ratchet_self_test(root)
    gate = root / "tools" / "ci" / "gate.py"
    if gate.exists():
        sys.path.insert(0, str(root / "tools" / "ci"))
        import gate as g
        pinned = set(g.REQUIRED["pr"])
        # instrument-self-tests is no required context: its red blocks no merge, and is
        # predicted because a red check is still owed an answer (defect-root-cause.md).
        miss = [v for k, v in JOB.items() if k not in ("carry", "instrument") and v not in pinned]
        print(f"  {'ok  ' if not miss else 'FAIL'} every JOB value is a name gate.REQUIRED owes{' -- ' + str(miss) if miss else ''}")
        bad += bool(miss)
    print(f"ci_predict self-test: {bad} failed")
    return 1 if bad else 0


def import_arm_self_test() -> int:
    """`under_scoped` and `inert_siblings` over a throwaway repository: an
    INERT module newly imported, by bare name from its own directory, by a
    file a closure executes is UNDER-SCOPED INERT. The cases are #3345's
    `import topic_grammar` from roster_sync.py, loaded in process by
    tests/entities.py, and the `from m import n` and `from d import m`
    spellings. Such a module is never an `--apply-inert` pair, under either arm
    (fail-before: unresolved, the sibling arm read it INERT READS). A new INERT
    sibling nothing imports stays INERT READS and paired (null control), as does a non-INERT target's
    UNDER-SCOPED (the arm's prior shape)."""
    import shutil
    import tempfile
    from types import SimpleNamespace
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tests"))
    try:
        from throwaway_git import throwaway_git_init
    finally:
        sys.path.pop(0)
    tmp = Path(tempfile.mkdtemp(prefix="hpo-ci-predict-import-"))
    stub = SimpleNamespace(is_inert=lambda f: f.startswith("seat/") and f != "seat/host.py")
    bad = 0

    def check(label, ok):
        nonlocal bad
        print(f"  {'ok  ' if ok else 'FAIL'} {label}")
        bad += not ok
    try:
        env = throwaway_git_init(tmp, "-q", "-b", "main")

        def g(*a):
            return subprocess.run(("git",) + a, cwd=tmp, env=env, capture_output=True, text=True,
                                  check=True).stdout.strip()
        (tmp / "seat").mkdir()
        (tmp / "tests").mkdir()
        (tmp / "tests" / "s.py").write_text("import importlib.util\n")
        (tmp / "seat" / "dep.py").write_text("X = 1\n")
        (tmp / "seat" / "host.py").write_text("import sys\nimport dep\n")
        for i in range(3):
            (tmp / "seat" / f"sib{i}.py").write_text("")
        g("add", "-A")
        g("commit", "-qm", "base")
        base = g("rev-parse", "HEAD")
        (tmp / "seat" / "host.py").write_text("import sys\nimport dep\nimport grammar\n"
                                              "from spelled import X\nfrom sub import leaf\n")
        (tmp / "seat" / "grammar.py").write_text("import nested\n")
        (tmp / "seat" / "nested.py").write_text("")
        (tmp / "seat" / "spelled.py").write_text("X = 1\n")
        (tmp / "seat" / "sub").mkdir()
        (tmp / "seat" / "sub" / "leaf.py").write_text("")
        (tmp / "seat" / "loose.py").write_text("")
        g("add", "-A")
        g("commit", "-qm", "head")
        tracked = set(g("ls-files").split())
        changed = set(g("diff", "--no-renames", "--name-only", f"{base}...HEAD").split())
        closures = {"tests/s.py": ["seat/dep.py", "seat/host.py", "tests/s.py"]}
        inert_reads = {"tests/s.py": [f"seat/sib{i}.py" for i in range(3)]}
        pairs, scripts = set(), set()
        us = under_scoped(tmp, base, changed, tracked, closures, inert_reads, stub, pairs, scripts)
        sib = inert_siblings(changed, inert_reads, stub, pairs,
                             imported=inert_imports(tmp, base, changed, tracked, closures, stub))
        lines = [ln for _, ln in us + sib]
        for f in ("seat/grammar.py", "seat/nested.py", "seat/spelled.py", "seat/sub/leaf.py"):
            check(f"a bare-name import executed in process makes {f} UNDER-SCOPED INERT (fail-before)",
                  f"UNDER-SCOPED INERT {f}: read by 1 script(s) whose closure omits it (tests/s.py), "
                  "a new import from seat/host.py" in lines)
            check(f"and neither arm reads {f} as INERT READS or pairs it for --apply-inert",
                  not any(ln.startswith("INERT READS") and f in ln for ln in lines)
                  and ("tests/s.py", f) not in pairs)
        check("the executing script is named for its --single re-record", scripts == {"tests/s.py"})
        fix = "an UNDER-SCOPED INERT module is one a closure's process imports, so `--apply-inert` cannot"
        check("its repair line names INERT_EXCEPT, not --apply-inert",
              any(ln.startswith(fix) and "INERT_EXCEPT" in ln for ln in repairs(tmp, us + sib, set())))
        check("null control: no UNDER-SCOPED INERT line, no such repair line",
              not any(ln.startswith(fix) for ln in repairs(tmp, sib, set())))
        check("null control: a new INERT sibling nothing imports stays INERT READS and paired",
              any(ln.startswith("INERT READS tests/s.py: seat/loose.py") for ln in lines)
              and ("tests/s.py", "seat/loose.py") in pairs)
        stub.is_inert = lambda f: False
        pairs = set()
        us = under_scoped(tmp, base, changed, tracked, closures, {}, stub, pairs, set())
        check("null control: the same edge to a non-INERT target is plain UNDER-SCOPED, unpaired",
              any(ln.startswith("UNDER-SCOPED seat/grammar.py: ") for _, ln in us) and not pairs)
        # The own-directory root's two guards: a package directory is on no
        # sys.path, and SEARCH is searched before the own directory.
        pkg = {"pkg/__init__.py", "pkg/datetime.py", "pkg/m.py"}
        check("a package's `from datetime import x` draws no edge to its own datetime.py",
              imported_paths("from datetime import x\n", "pkg/m.py", pkg) == set())
        check("null control: the same directory with no __init__.py is a script's own root",
              imported_paths("from datetime import x\n", "pkg/m.py", pkg - {"pkg/__init__.py"})
              == {"pkg/datetime.py"})
        both = {"tools/x/s.py", "tools/x/helper.py", "tests/helper.py"}
        check("a name both a SEARCH root and the own directory resolve takes the SEARCH root's",
              imported_paths("import helper\n", "tools/x/s.py", both) == {"tests/helper.py"})
        check("null control: with no SEARCH candidate the own directory resolves it",
              imported_paths("import helper\n", "tools/x/s.py", both - {"tests/helper.py"})
              == {"tools/x/helper.py"})
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return bad


def gated_arms_self_test() -> int:
    """`run_arms`, `predict`'s loop, over a stub per arm that records it ran: a
    default call (body_push.sh's seconds budget) runs no gated arm, `precheck`'s
    minutes under strace among them; --record-self-tests runs every arm (null
    control). Stubs, not `predict` over the checkout: that read the whole tree,
    which the `ci-predictor` step's recorded reads would then carry."""
    ran: list = []
    arms = [(a, lambda a=a: ran.append(a) or [("x", a)]) for a in ARMS]
    default = [line for _, line in run_arms(arms, None, False)]
    ran_default = list(ran)
    ran.clear()
    recorded = [line for _, line in run_arms(arms, None, True)]
    ran.clear()
    only = [line for _, line in run_arms(arms, "selftest-scope", False)]
    # Named here, not read from GATED_ARMS: an expected value derived from the
    # tuple under test holds for any membership, so a dropped arm went unseen.
    gated = ("self-test-reads", "graders", "step-replay", "selftest-scope", "class-ratchet")
    cases = [("gated arms: GATED_ARMS is exactly self-test-reads, graders, step-replay, selftest-scope and class-ratchet",
              sorted(GATED_ARMS) == sorted(gated)),
             ("gated arms: a default call runs every ungated arm and none of the five named gated ones",
              default == ran_default == [a for a in ARMS if a not in gated]),
             ("gated arms: null: --record-self-tests runs every arm, in order", recorded == list(ARMS)),
             ("gated arms: --only selftest-scope runs that arm alone", only == ran == ["selftest-scope"])]
    for label, ok in cases:
        print(f"  {'ok  ' if ok else 'FAIL'} {label}")
    return sum(not ok for _, ok in cases)


def stackbase_self_test(root: Path) -> int:
    """A stacked base's own merge is off the merge-subject walk once the clone's
    origin/main is `main_line_tip` (fail-before: with the base itself as main
    it is on it). A base on main's line is its own tip (null), as is any base
    with no origin/main; and the call line in ci_tree_run is pinned."""
    import inspect
    import shutil
    import tempfile
    sys.path.insert(0, str(root / "tests"))
    from throwaway_git import throwaway_git_init
    tmp = Path(tempfile.mkdtemp(prefix="hpo-ci-predict-stackbase-"))
    bad = 0

    def check(label, ok):
        nonlocal bad
        print(f"  {'ok  ' if ok else 'FAIL'} {label}")
        bad += not ok
    try:
        env = throwaway_git_init(tmp, "-q", "-b", "main")

        def g(*a):
            return subprocess.run(("git",) + a, cwd=tmp, env=env, capture_output=True, text=True, check=True).stdout.strip()
        g("commit", "-q", "--allow-empty", "-m", "c0")
        c0 = g("rev-parse", "HEAD")
        g("checkout", "-q", "-b", "stack")
        g("commit", "-q", "--allow-empty", "-m", "stack work")
        g("checkout", "-q", "main")
        g("commit", "-q", "--allow-empty", "-m", "Merge pull request #1 from o/x")
        main = g("rev-parse", "HEAD")
        g("checkout", "-q", "stack")
        g("merge", "-q", "--no-ff", "-m", "Merge origin/main into stack", "main")
        stack = g("rev-parse", "HEAD")
        g("commit", "-q", "--allow-empty", "-m", "head work")

        def walk(as_main):
            end = g("merge-base", "HEAD", as_main)
            return g("log", "--first-parent", "--format=%H", f"{c0}..{end}").split()
        check("with the stacked base named main, the stack's own merge is on the walk (fail-before)", stack in walk(stack))
        check("before origin/main resolves, the base is its own main line tip", main_line_tip(tmp, stack) == stack)
        g("update-ref", "refs/remotes/origin/main", main)
        check("a stacked base's main line tip is its merge base with origin/main", main_line_tip(tmp, stack) == main)
        check("with that tip named main, the stack's own merge is off the walk", stack not in walk(main_line_tip(tmp, stack)))
        check("a base on main's line is its own tip (null)", main_line_tip(tmp, main) == main and main_line_tip(tmp, c0) == c0)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    line = [l for l in inspect.getsource(ci_tree_run).splitlines() if "refs/remotes/origin/main" in l]
    check("ci_tree_run names main_line_tip origin/main on one `# mut:stackbase` line",
          len(line) == 1 and "main_line_tip(root, tip)" in line[0] and "# mut:stackbase" in line[0])
    return bad


def roundref_self_test(root: Path) -> int:
    """ci_tree_run's clone gets root's refs/remotes/origin round-roster refs,
    not root's stale local branch (fail-before / pass-after), a null with the
    remote-tracking ref absent, and the call line itself pinned."""
    import inspect
    import shutil
    import tempfile
    sys.path.insert(0, str(root / "tests"))
    from throwaway_git import throwaway_git_clone, throwaway_git_init
    ref = "refs/remotes/origin/handoff/audit-r10-roster"
    tmp = Path(tempfile.mkdtemp(prefix="hpo-ci-predict-roundref-"))
    bad = 0

    def check(label, ok):
        nonlocal bad
        print(f"  {'ok  ' if ok else 'FAIL'} {label}")
        bad += not ok
    try:
        for tracking in (True, False):
            src = tmp / f"src{tracking}"
            senv = throwaway_git_init(src, "-q", "-b", "main")

            def sgit(*a):
                return subprocess.run(a, cwd=src, env=senv, capture_output=True, text=True, check=True).stdout.strip()
            sgit("git", "commit", "-q", "--allow-empty", "-m", "stale")
            stale = sgit("git", "rev-parse", "HEAD")
            sgit("git", "branch", "handoff/audit-r10-roster")
            sgit("git", "commit", "-q", "--allow-empty", "-m", "newer")
            newer = sgit("git", "rev-parse", "HEAD")
            if tracking:
                sgit("git", "update-ref", ref, newer)
            r = tmp / f"clone{tracking}"
            env = throwaway_git_clone(src, r, "-q", "--shared", "--no-checkout")

            def run(*a, input=None):
                return subprocess.run(a, cwd=r, env=env, input=input, capture_output=True, text=True)

            def got():
                return run("git", "rev-parse", "-q", "--verify", ref).stdout.strip()
            check(f"clone's round ref is the stale local branch before the fetch (tracking={tracking})", got() == stale)
            try:
                fetch_round_rosters(run)
                raised = False
            except Exception:
                raised = True
            check(f"fetch_round_rosters {'takes root' + chr(39) + 's remote-tracking ref' if tracking else 'leaves the ref and does not raise'}",
                  not raised and got() == (newer if tracking else stale))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    line = [l for l in inspect.getsource(ci_tree_run).splitlines() if "fetch_round_rosters" in l]
    check("ci_tree_run calls fetch_round_rosters on one `# mut:roundrefs` line", len(line) == 1 and "# mut:roundrefs" in line[0])
    return bad + roundfetch_self_test(root)


def roundfetch_self_test(root: Path) -> int:
    """refresh_round_rosters moves a seat's stale remote-tracking round ref to
    origin's branch, as pr-contract's fetch does; null: an unreachable origin
    leaves the ref, raises nothing and returns the note; predict refreshes
    when given a body and only then."""
    import shutil
    import tempfile
    sys.path.insert(0, str(root / "tests"))
    from throwaway_git import throwaway_git_clone, throwaway_git_init
    ref = "refs/remotes/origin/handoff/audit-r10-roster"
    tmp = Path(tempfile.mkdtemp(prefix="hpo-ci-predict-roundfetch-"))
    bad = 0

    def check(label, ok):
        nonlocal bad
        print(f"  {'ok  ' if ok else 'FAIL'} {label}")
        bad += not ok
    try:
        o = tmp / "o"  # origin: its branches are what pr-contract fetches
        oenv = throwaway_git_init(o, "-q", "-b", "main")

        def sgit(*a):
            return subprocess.run(a, cwd=o, env=oenv, capture_output=True, text=True, check=True).stdout.strip()
        sgit("git", "commit", "-q", "--allow-empty", "-m", "main")
        sgit("git", "branch", "handoff/audit-r10-roster")
        stale = sgit("git", "rev-parse", "HEAD")
        r = tmp / "seat"
        env = throwaway_git_clone(o, r, "-q")
        sgit("git", "checkout", "-q", "handoff/audit-r10-roster")
        sgit("git", "commit", "-q", "--allow-empty", "-m", "the roster gains a group")
        newer = sgit("git", "rev-parse", "HEAD")

        def got():
            return subprocess.run(["git", "rev-parse", "-q", "--verify", ref], cwd=r, env=env,
                                  capture_output=True, text=True).stdout.strip()
        check("the seat's round ref is stale before the refresh", got() == stale)
        note = refresh_round_rosters(r)
        check("refresh_round_rosters moves it to origin's branch and returns no note",
              note is None and got() == newer)
        subprocess.run(["git", "update-ref", ref, stale], cwd=r, env=env, check=True)
        subprocess.run(["git", "remote", "set-url", "origin", str(tmp / "absent.git")], cwd=r, env=env, check=True)
        try:
            note, raised = refresh_round_rosters(r), False
        except Exception:
            note, raised = None, True
        check("an unreachable origin leaves the ref, raises nothing and notes ROSTER UNFETCHED with git's "
              "reason (null control)", not raised and got() == stale
              and (note or "").startswith("ROSTER UNFETCHED") and "absent.git" in (note or ""))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    g = globals()
    real, calls = g["refresh_round_rosters"], []
    g["refresh_round_rosters"] = lambda r: calls.append(r) or "ROSTER UNFETCHED sentinel"
    try:
        with tempfile.NamedTemporaryFile("w", suffix=".md") as f:
            f.write("## Forward-carry\n\nnone\n")
            f.flush()
            notes: list[str] = []
            predict(root, "HEAD", body=f.name, only="orphans", notes=notes)
            check("predict with a body refreshes the round rosters and notes a failed refresh",
                  len(calls) == 1 and "ROSTER UNFETCHED sentinel" in notes)
            calls.clear()
            predict(root, "HEAD", only="orphans", notes=[])
            check("predict without a body fetches nothing (null control)", not calls)
    finally:
        g["refresh_round_rosters"] = real
    return bad


def graders_self_test(root: Path) -> int:
    """The graders arm's key, population and run, with no load grammar to test.

    Key: on this tree's governance.yml, the two files review rounds 2 and 3
    found outside every load-grammar key -- the vendored parser
    `render_md.mjs` requires and the gate `policy_lint.mjs` spawns -- key all
    three restoring jobs. The data file #2916's repair moved its entry to
    keys none. Population: every run line is runnable as CI runs it and every
    exemption still matches one, each perturbed once. Run: a throwaway repo
    whose one restoring job grades a corpus through a required vendored file
    and a spawned Python gate, each plant committed on the base. The nulls are
    the repair in an unrestored data file, a corpus-only diff (not keyed) and a
    plant staged but not committed. Last, `predict` reaches the arm by name.
    """
    import shutil
    import tempfile
    sys.path[:0] = [str(root / "tests"), str(root / "tools" / "policy")]
    import agreement_py
    from throwaway_git import throwaway_git_init
    text = (root / agreement_py.WORKFLOW).read_text()
    tracked = set((git(root, "ls-files") or "").split())
    jobs = restore_jobs(text)
    bad = 0

    def ck(label, ok, why=""):
        nonlocal bad
        print(f"  {'ok  ' if ok else 'FAIL'} {label}{' -- ' + why if not ok and why else ''}")
        bad += not ok

    def keys(path, at_tip=tracked):
        return [j for j in jobs if restored_hit([path], agreement_py.restore_specs(text, j), at_tip, agreement_py.covers)]
    three = {"policy-docs", "env-matrix", "wave-script"}
    for path in ("tools/policy/vendor/markdown-it.min.js", "tools/policy/budget_raise_gate.py"):
        ck(f"{path} keys every restoring job", set(keys(path)) == three, str(keys(path)))
    ck("dev/governance/config/corpus_excluded.json keys no job (a data file CI reads as the branch has it)",
       keys("dev/governance/config/corpus_excluded.json") == [])
    ck("a restored path the base tip lacks keys no job (nothing to restore it from)",
       keys("tools/policy/vendor/markdown-it.min.js", tracked - {"tools/policy/vendor/markdown-it.min.js"}) == [])
    homes = restoring_jobs(root)
    texts = sorted({t for _, _, t in homes.values()})
    listed = (git(root, "grep", "-c", "--", RESTORE_STEP, "HEAD", "--", WORKFLOWS + "/") or "")
    ck("the arm's job set is every restoring step the workflows hold (the enumeration rule's count)",
       len(homes) == sum(int(l.rsplit(":", 1)[1]) for l in listed.splitlines()) and len(homes) > len(jobs),
       f"{len(homes)} jobs, grep {listed!r}")
    runs = {run_key(*r) for t in texts for r in pinned_runs(t, root) if Path(r[1]).name not in GRADER_EXEMPT_PROGS}
    made = {run_key(j, p, a) for _, j, t in homes.values() for p, a in grader_runs(t, root, j)}
    want = {("policy-docs", "policy_lint.mjs"), ("policy-docs", "policy_lint.mjs", "--hooks"),
            ("wave-script", "check-wave-script.mjs"), ("env-matrix", "policy_lint_envmatrix.mjs"),
            ("pr-contract", "preflight.sh")}
    ck("the arm makes every pinned run but the agreement arm's and the exempt", made == runs - AGREEMENT_RUNS -
       GRADER_EXEMPT.keys() and want <= made and not made & (AGREEMENT_RUNS | GRADER_EXEMPT.keys()), str(made))
    ck("every pinned run line is runnable as CI runs it (null control: no gap)", grader_gaps(texts) == [],
       str(grader_gaps(texts)))
    odd = text.replace("node tools/policy/check-wave-script.mjs;", "node tools/policy/check-wave-script.mjs $ODD;", 1)
    ck("a run line passing a token RUN_TOKENS does not map is a gap", odd != text and any("$ODD" in g for g in grader_gaps(odd)))
    unexempt = text.replace("--report", "--reprt")
    ck("an exemption no run line holds is a gap", any(g.startswith("GRADER_EXEMPT") for g in grader_gaps(unexempt)))
    quoted = ("jobs:\n  gate:\n    steps:\n      - run: |\n          " + RESTORE_STEP + "\n"
              "          test \"$(python3 -I r.py gh api \"x/${N}\" --jq '.a')\" = \"$H\"\n"
              "          python3 -I r.py gh api p --jq '.[] | [.a,\n            .b] | @tsv' > o.tsv\n"
              "          python3 -I g.py --x 'a | b' | sort\n")
    got = [a for _, _, a in pinned_runs(quoted)]
    ck("a run inside `$(...)` beside a quoted string, and a quoted `|` or newline, split as the shell does "
       "(null control: an unquoted `|` still ends the run)",
       got == [("gh", "api", "x/${N}", "--jq", ".a"), ("gh", "api", "p", "--jq", ".[] | [.a,\n            .b] | @tsv"),
               ("--x", "a | b")], str(got))
    ck("pr-contract's retried gh reads grade no file and owe no token (null control: its preflight run is graded)",
       any(Path(p).name == "gh_read_run.py" for t in texts for _, p, _ in pinned_runs(t, root))
       and not any(Path(p).name in GRADER_EXEMPT_PROGS for _, j, t in homes.values() for p, _ in grader_runs(t, root, j))
       and not any("gh_read_run" in g for g in grader_gaps(texts))
       and any(Path(p).name == "preflight.sh" for _, j, t in homes.values() for p, _ in grader_runs(t, root, j)))

    workflow = ("jobs:\n  policy-docs:\n    steps:\n"
                "      - name: Restore the check source from the base commit\n        run: |\n"
                '          git diff --name-only -z "$(git hash-object -t tree /dev/null)" "$PINNED" -- \\\n'
                "            'g/*.mjs' 'g/*.py' 'g/vendor' > \"$RUNNER_TEMP/pinned.list\"\n"
                "      - name: Grade the corpus\n        run: node g/grade.mjs\n")
    grade = ("import { createRequire } from 'module'\nimport { execFileSync } from 'child_process'\n"
             "import fs from 'fs'\nconst require = createRequire(import.meta.url)\n"
             "const lib = require('./vendor/lib.js')\n"
             "const EXCLUDED = new Set([...JSON.parse(fs.readFileSync('data/excluded.json', 'utf8'))])\n"
             "for (const f of fs.readdirSync('corpus').sort()) {\n  if (EXCLUDED.has(f)) continue\n"
             "  const gate = execFileSync('python3', ['g/gate.py', f]).toString().trim()\n"
             "  if (!lib.ok(f) || gate !== 'ok') { console.log(`ERROR ${f}`); process.exit(1) }\n}\n")
    # A second workflow's restoring job (not governance.yml's), and a third whose
    # run line reads the pull request's live state (GRADER_PARTIAL).
    other = workflow.replace("policy-docs", "other-job").replace("g/*.mjs", "h/*.mjs").replace("g/*.py", "h/*.py") \
        .replace("'g/vendor'", "'h/vendor'").replace("g/grade.mjs", "h/check.mjs")
    third = ("jobs:\n  gate:\n    steps:\n"
             "      - name: Restore the check source from the base commit\n        run: |\n"
             '          git diff --name-only -z "$(git hash-object -t tree /dev/null)" "$PINNED" -- \\\n'
             "            'h/*.py' > \"$RUNNER_TEMP/pinned.list\"\n"
             "      - name: Grade\n        run: |\n"
             '          python3 -I h/gate2.py \\\n            --base "$PR_BASE" --head "$PR_HEAD" --pr "$PR_NUMBER"\n')
    check = "import fs from 'fs'\nfor (const f of fs.readdirSync('corpus').sort()) {\n" \
            "  if (f.startsWith('bad2')) { console.log(`ERROR ${f}`); process.exit(1) }\n}\n"
    g = globals()
    g["GRADER_PARTIAL"][("gate", "gate2.py", "--base", "--head", "--pr")] = "the live reviews (self-test stand-in)"
    base_files = {".github/workflows/governance.yml": workflow, "g/grade.mjs": grade,
                  "g/vendor/lib.js": "exports.ok = f => !f.startsWith('bad')\n",
                  "g/gate.py": "import sys\nprint('no' if 'worse' in sys.argv[1] else 'ok')\n",
                  "data/excluded.json": "[]\n", "corpus/good.md": "x\n",
                  ".github/workflows/other.yml": other, "h/check.mjs": check,
                  ".github/workflows/third.yml": third, "h/gate2.py": "import sys\nprint('ERROR ' + ' '.join(sys.argv[1:]))\nsys.exit(1)\n",
                  "tools/policy/agreement_py.py": (root / "tools" / "policy" / "agreement_py.py").read_text()}

    def app(t):
        return lambda s: s + t
    inline = {"g/grade.mjs": lambda s: s.replace("...JSON", "'bad1.md', ...JSON"), "corpus/bad1.md": app("x\n")}
    vendored = {"g/vendor/lib.js": lambda s: s.replace("!f.startsWith('bad')", "true"), "corpus/bad1.md": app("x\n")}
    gated = {"g/gate.py": lambda s: s.replace("'worse' in", "'never' in"), "corpus/worse.md": app("x\n")}
    cases = [("a second workflow's restored grader edited so the head passes what the base refuses is predicted red, "
              "job by job (the class, not governance.yml's three)",
              {"h/check.mjs": lambda s: s.replace("'bad2'", "'never'"), "corpus/bad2.md": app("x\n")}, True,
              "GRADER check.mjs REFUSED by the base's copy, over h/check.mjs: ERROR bad2.md"),
             ("the same workflow with its program unedited and the corpus alone changed is not run "
              "(null control)", {"corpus/bad2.md": app("x\n")}, True, None),
             ("a run line reading the pull request's live state is run, predicted with what it ran without, and noted "
              "partial", {"h/gate2.py": app("# a comment\n")}, True,
              "GRADER gate2.py --base"),
             ("an exclusion written into the restored grader is predicted red (#2916's shape)", inline, True,
              "GRADER grade.mjs REFUSED by the base's copy, over g/grade.mjs: ERROR bad1.md"),
             ("an edit to a vendored file the grader requires is predicted red (round 3's markdown-it.min.js)",
              vendored, True, "over g/vendor/lib.js: ERROR bad1.md"),
             ("an edit to a gate the grader spawns is predicted red (round 2's budget_raise_gate.py)", gated, True,
              "over g/gate.py: ERROR worse.md"),
             ("the exclusion in the unrestored data file, the grader keyed by a comment, is predicted green "
              "(null control: the repair)", {"data/excluded.json": lambda s: '["bad1.md"]\n',
                                             "corpus/bad1.md": app("x\n"), "g/grade.mjs": app("// a comment\n")}, True, None),
             ("a corpus-only diff the base's grader refuses is not run (null control: the key; prepr runs the "
              "same copy CI does)", {"corpus/bad1.md": app("x\n")}, True, None),
             ("the inline exclusion staged and not committed is predicted green (null control)", inline, False, None)]
    tmp = Path(tempfile.mkdtemp(prefix="hpo-ci-predict-graders-"))
    try:
        for label, edits, commit, want in cases:
            r = tmp / f"r{cases.index((label, edits, commit, want))}"
            env = throwaway_git_init(r, "-q", "-b", "main")

            def run(*a):
                return subprocess.run(a, cwd=r, env=env, capture_output=True, text=True)
            for p, body in base_files.items():
                (r / p).parent.mkdir(parents=True, exist_ok=True)
                (r / p).write_text(body)
            run("git", "add", "-A")
            run("git", "commit", "-qm", "base")
            tip = run("git", "rev-parse", "HEAD").stdout.strip()
            for p, edit in edits.items():
                (r / p).write_text(edit((r / p).read_text() if (r / p).exists() else ""))
            run("git", "add", "-A")
            if commit:
                run("git", "commit", "-qm", label)
            nl: list[str] = []
            got = grader_preds(r, tip, None, nl)
            who = "gate" if "live state" in label else "other-job" if "second workflow" in label else "policy-docs"
            ok = (any(j == who and want in l for j, l in got) if want else not got)
            m = re.match(r"GRADER (\S+) REFUSED by the base's copy, over (\S+):", want or "")
            if want and who != "gate":  # the remedy rides the line exactly when the refusing program is in the over-list
                ok = ok and all(("BOOTSTRAP:" in l) == bool(m and m[2].endswith(m[1])) for _, l in got)
            if who == "gate":
                ok = ok and any(l.startswith("GRADER PARTIAL gate") and "not a pass" in l for l in nl) \
                    and any("(partial: ran without" in l for _, l in got)
            else:
                ok = ok and not nl
            ck(label, ok, str((got, nl)))
        # The pr-contract-shaped stand-ins: a body-fed stdin redirect, the $INTENDED list, a stdout redirect,
        # the event tokens, a partial run whose missing input is no verdict, and a run with no body to read.
        fourth = ("jobs:\n  gate:\n    steps:\n"
                  "      - name: Restore the check source from the base commit\n        run: |\n"
                  '          git diff --name-only -z "$(git hash-object -t tree /dev/null)" "$PINNED" -- \\\n'
                  "            'p/*.py' 'p/*.sh' > \"$RUNNER_TEMP/pinned.list\"\n"
                  "      - name: Grade\n        run: |\n"
                  "          bash p/pre.sh $INTENDED < /tmp/pr-body.md\n"
                  '          python3 -I p/lint.py --pr-body /tmp/pr-body.md --head "$PR_HEAD" --title "$PR_TITLE" \\\n'
                  '            --author "$(cat /tmp/pr-author.txt)" > out.txt\n'
                  '          python3 -I p/rev.py --head "$PR_HEAD"\n          python3 -I p/plain.py --head "$PR_HEAD"\n')
        lint = ("import sys\na = sys.argv[1:]\nv = lambda f: a[a.index(f) + 1] if f in a else '-'\n"
                "print('ERROR lint head=%s title=%s author=%s body=%s stray=%s' % (v('--head'), v('--title'), "
                "v('--author'), open(v('--pr-body')).read().split()[0], [x for x in a if x in ('>', 'out.txt') or '$' in x]))\n"
                "sys.exit(1)\n")
        pfiles = {**base_files, ".github/workflows/fourth.yml": fourth, "p/lint.py": lint,
                  "p/pre.sh": "echo \"ERROR pre args=[$*] stdin=[$(timeout 5 cat)]\"\nexit 1\n",
                  "p/rev.py": "import sys\nprint('ERROR reviews could not be read')\nsys.exit(1)\n",
                  "p/plain.py": "import sys\nprint('ERROR plain refusal')\nsys.exit(1)\n"}
        g["GRADER_PARTIAL"][("gate", "rev.py", "--head")] = "the live reviews (self-test stand-in)"
        bodyfile = tmp / "body.md"
        bodyfile.write_text("Closes #7 and fixes #9\n")
        for n, with_body in (("pr-with-body", True), ("pr-no-body", False)):
            r = tmp / n
            env = throwaway_git_init(r, "-q", "-b", "main")

            def run(*a):
                return subprocess.run(a, cwd=r, env=env, capture_output=True, text=True)
            for p, text_ in pfiles.items():
                (r / p).parent.mkdir(parents=True, exist_ok=True)
                (r / p).write_text(text_)
            run("git", "add", "-A")
            run("git", "commit", "-qm", "base")
            tip = run("git", "rev-parse", "HEAD").stdout.strip()
            for p in pfiles:
                if p.startswith("p/"):
                    (r / p).write_text(pfiles[p] + ("# a comment\n" if p.endswith(".py") else ""))
            (r / "p/pre.sh").write_text(pfiles["p/pre.sh"] + "# a comment\n")
            run("git", "add", "-A")
            run("git", "commit", "-qm", "pr-contract stand-ins")
            head = run("git", "rev-parse", "HEAD").stdout.strip()
            nl: list[str] = []
            got = [l for j, l in grader_preds(r, tip, str(bodyfile) if with_body else None, nl) if j == "gate"]
            find = lambda prog: next((l for l in got if f"GRADER {prog}" in l), "")
            if with_body:
                ck("a bash run line is a graded run: its $INTENDED is every issue the body closes and its stdin is the body",
                   "args=[7 9] stdin=[Closes #7 and fixes #9]" in find("pre.sh"), str(got))
                ck("the event tokens are stood in (head, title, author), the stdout redirect is not an argument",
                   f"head={head} title=pr-contract stand-ins author=hpo-author[bot] body=Closes stray=[]" in find("lint.py")
                   and "BOOTSTRAP:" in find("lint.py"), find("lint.py"))
                ck("a partial run's missing input is noted and is no verdict (null control: a plain run's refusal is)",
                   not find("rev.py") and "plain refusal" in find("plain.py")
                   and any(l.startswith("GRADER PARTIAL gate: rev.py") for l in nl), str((got, nl)))
                keys_ = restoring_jobs(r).keys()
                ck("two workflows sharing a job name are keyed `<stem>/<job>` apart",
                   {"third/gate", "fourth/gate"} <= keys_ and "gate" not in keys_, str(sorted(keys_)))
            else:
                ck("a run reading the body is skipped, noted, never passed, with no body to read (null control: the "
                   "run that reads none still runs)", not find("pre.sh") and not find("lint.py") and "plain refusal" in find("plain.py")
                   and all(any(l.startswith(f"GRADER SKIPPED gate: {x} ") for l in nl) for x in ("pre.sh", "lint.py")), str((got, nl)))
        prc = next(t for _, j, t in homes.values() if j == "pr-contract")
        ck("pr-contract's code-scanning wait grades no file and is exempt (null control: its preflight run is graded)",
           ("pr-contract", "codescan_wait.py", "--pr", "--base") in GRADER_EXEMPT
           and not any(Path(p).name == "codescan_wait.py" for p, _ in grader_runs(prc, root, "pr-contract"))
           and any(Path(p).name == "preflight.sh" for p, _ in grader_runs(prc, root, "pr-contract")))
        ck("the closing line owes no repair when every red is a BOOTSTRAP (null control: one repairable red does)",
           "repair before the handoff" not in summary_line(2, 2, ["x"], "abc", "w")
           and "(2 BOOTSTRAP: split or move, not repair)" in summary_line(2, 2, ["x"], "abc", "w")
           and "repair before the handoff" in summary_line(2, 1, ["x"], "abc", "w")
           and "BOOTSTRAP" not in summary_line(1, 0, ["x"], "abc", "w"))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    GRADER_PARTIAL.pop(("gate", "gate2.py", "--base", "--head", "--pr"), None)
    GRADER_PARTIAL.pop(("gate", "rev.py", "--head"), None)
    real = g["grader_preds"]
    g["grader_preds"] = lambda _root, _base, *_a: [("policy-docs", "GRADER sentinel")]
    try:
        _, preds, _ = predict(root, "HEAD", only="graders")
    finally:
        g["grader_preds"] = real
    ck("predict reaches the graders arm by name (its call site, not only its helper)",
       ("policy-docs", "GRADER sentinel") in preds, str(preds))
    return bad


def self_test_reads_self_test(root: Path) -> int:
    """SELF-TEST READS over planted records, graded by CI's own `check`.

    The table is a scratch one, so every path in it is a real file of this
    tree (`check` refuses a phantom); the host sources are scratch files.
    """
    import tempfile
    sys.path[:0] = [str(root / "tests")]
    import closure
    f, inert, plain = "tests/throwaway_git.py", "dev/audit/rca/R10-RCA-INERT-PREDICT.md", "tests/layout.py"
    if not (closure.is_inert(inert) and not closure.is_inert(plain) and not closure.is_inert(f)):
        print(f"  FAIL the SELF-TEST READS plant needs {inert} INERT, {f} and {plain} not")
        return 1
    bad, saved = 0, closure.CLOSURES
    with tempfile.TemporaryDirectory() as d:
        t = Path(d)
        (t / "tests").mkdir()
        h, n = "tests/entities.py", "tests/harness_headers.py"  # real keys; scratch sources
        far = "\n" * (SELF_TEST_WINDOW + 1)
        i = "tests/doc_claims.py"  # lists the file under inert_reads alone, and names its self-test
        (t / h).write_text("# runs throwaway_git.py\n# through its --self-test\n")
        (t / n).write_text(f"# lists throwaway_git.py as text; the self-tests run elsewhere{far}# its own --self-test\n")
        (t / i).write_text("# throwaway_git.py --self-test\n")
        (t / f).write_text("# throwaway_git.py --self-test\n")
        listed = {h: [f, h], n: [f, n], f: [f]}

        def run(files, reads, inert_reads, changed=(f,), why=None, own=()):
            def record(_root, _f, out):
                calls.append(_f)
                out.write_text(json.dumps({"script": _f, "rc": 0, "files": [_f, *files],
                                           "inert_reads": reads}))
                return why
            calls, notes = [], []
            closure.CLOSURES = t / "closures.json"
            ir = {i: [f], **inert_reads}
            tbl = {**listed, f: [f, *own]}  # `own`: reads the file's own key lists and its hosts' do not
            closure.write_closures(closure.CLOSURES, {"closures": tbl, "inert_reads": ir})
            try:
                preds = self_test_reads(t, set(changed), tbl, ir, closure,
                                        record=record, notes=notes)
            finally:
                closure.CLOSURES = saved
            return preds, calls, notes

        cases = [
            ("an INERT read the host's inert_reads omit is predicted for the one host that runs it: "
             "a self-test named two lines from the file counts, one past the window does not, an "
             "inert_reads-only listing does not, and the file is never its own host",
             run([inert], [inert], {}), lambda p, c, n: [x[1].split(":")[0] for x in p]
             == [f"SELF-TEST READS INERT {h}"] and inert in p[0][1]),
            ("a plain read the host's closure omits is UNDER-SCOPED",
             run([plain], [], {}), lambda p, c, n: len(p) == 1 and f"UNDER-SCOPED {h}: "
             + plain in p[0][1]),
            ("null control: a record inside the host's closure is not",
             run([], [], {}), lambda p, c, n: p == [] and c == [f]),
            ("a read in the file's own closure but not the host's is graded under the host's key "
             "(null control for the file-key mutant: grading under the file's own key passes it)",
             run([plain], [], {}, own=(plain,)), lambda p, c, n: len(p) == 1 and f"UNDER-SCOPED {h}: "
             + plain in p[0][1]),
            ("a self-test the recorder cannot finish is a note, never a red",
             run([inert], [inert], {}, why="not recorded in 180 s"), lambda p, c, n: p == [] and len(n) == 1),
            ("null control: a file the diff does not change is never recorded",
             run([inert], [inert], {}, changed=()), lambda p, c, n: p == [] and c == []),
        ]
        for label, got, ok in cases:
            good = ok(*got)
            print(f"  {'ok  ' if good else 'FAIL'} {label}{'' if good else ' -- ' + repr(got[0])}")
            bad += not good
        # which source spellings make a host: a run by flag or by the `self-test` subcommand, not prose
        sub = "tests/lane_skip.py"
        spell = {
            "tests/h_flag.py": f"r = run(['python3', '{sub}', '--self-test'])\n",
            "tests/h_sub.py": f"subprocess.run([sys.executable, 'x/{Path(sub).name}', \"self-test\"])\n",
            "tests/h_prose.py": f"# {Path(sub).name} has a self-test the gate runs elsewhere\n",
            "tests/h_table.py": f"T = {{('{sub}', 'self_test'): 'a function name'}}\n",
        }
        for s, src in spell.items():
            (t / s).write_text(src)
        got = self_test_hosts(t, sub, {s: [sub] for s in spell})
        good = got == ["tests/h_flag.py", "tests/h_sub.py"]
        print(f"  {'ok  ' if good else 'FAIL'} a host runs the self-test by `--self-test` or the quoted `self-test` "
              f"subcommand (lane_skip's shape); a comment, or a `self_test` table key, is no host{'' if good else ' -- ' + repr(got)}")
        bad += not good
    return bad


def rekey_self_test() -> int:
    """--rekey-body over a scratch repository: a line main moved, and its three null controls."""
    import tempfile
    bad = 0
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tests"))
    from throwaway_git import throwaway_git_init
    with tempfile.TemporaryDirectory() as d:
        r = Path(d)
        env = throwaway_git_init(r, "-q")
        g = lambda *a: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.test", *a],
                                      cwd=r, env=env, capture_output=True, text=True, check=True).stdout.strip()
        (r / "a.py").write_text("x = 1\ny = 2\nz = y\nz = y\nw = 3\n")
        g("add", "a.py"); g("commit", "-q", "-m", "code")
        frm = g("rev-parse", "HEAD")
        (r / "a.py").write_text("import os\nx = 1\ny = 2\nz = y\nz = y\nw = 4\n")
        g("commit", "-q", "-am", "main")
        def kinds(_root, _f):
            return {"a.py:3 NUM", "a.py:5 NAME"}
        body = ("## Head\n\nh\n\n## Unpinned sites\n\n- a.py:2 NUM: pinned by mutation-autofix\n"
                "- a.py:5 NUM*2: a value check\n- a.py:4 NAME: triage t\n- a.py:1 NUM: a value check\n"
                "\n## Figures\n\na.py:2 NUM outside the section\n")
        out, done, kept = rekey_body(r, body, frm, kinds)
        cases = [
            ("a key whose line only moved is re-keyed to its new line", "- a.py:3 NUM: pinned" in out
             and done[:1] == ["a.py:2 NUM -> a.py:3 NUM"]),
            ("a key whose line text changed is kept (null control)", "- a.py:5 NUM*2:" in out
             and any(k.startswith("a.py:5 NUM: the merge changed") for k in kept)),
            ("a key whose text is on two lines at HEAD is kept (null control)", "- a.py:4 NAME:" in out
             and any("on 2 lines" in k for k in kept)),
            ("a key the inventory holds no such kind for at the new line is kept", "- a.py:1 NUM:" in out
             and any("holds no NUM" in k for k in kept)),
            ("a key outside ## Unpinned sites is never touched", out.endswith("a.py:2 NUM outside the section\n")),
            ("exactly one key is re-keyed", len(done) == 1),
        ]
        for label, ok in cases:
            print(f"  {'ok  ' if ok else 'FAIL'} rekey: {label}")
            bad += not ok
    return bad


# The home the self-test's predictor runs under: a seat's, which CI never judges by.
SEAT_HOME = "/opt/hpo-ci-predict-seat"


def plant_self_test(root: Path) -> int:
    """The layout, REF PRIVACY, AGREEMENT and WIRING arms end to end. It runs the
    predictor as a process over a throwaway clone of this head, each plant a commit (or
    two) on a base holding this file, each arm's repair line beside its red.

    LAYOUT plants are the guard's own refusals of a landed move, read from
    this tree's tests/layout.json. They are the file re-added at its old path,
    then under a second commit (the guard reads the merge base, not HEAD's
    parent). Next is that entry dropped from the manifest, staged and not
    committed (HEAD's manifest is the one pushed). Last are a citation of it and a
    manifest that does not parse. REF PRIVACY's are an unregistered push site
    and a guarded pusher's guard dropped in HEAD but restored in the index.
    AGREEMENT's is #2671's shape, a grammar in two files registered only in
    the head's agreement.mjs, which the base's copy finds UNREGISTERED. The
    nulls are a line that cites, pushes and registers nothing, and the re-added
    path, the push site and the registration each staged and not committed (what
    is pushed is HEAD). A line naming the
    seat's home is one (CI judges with the runner's identity), as is a head copy
    of agreement.mjs that exits 1 at once (CI never runs it). So is a grammar the
    base tip registers and shares (CI grades HEAD merged into the tip, not HEAD
    alone). The last is an unregistered grammar in files the lane does not load
    (the key: prepr step 3f4 refuses that under either copy, so the arm need not).
    """
    import shutil
    import tempfile
    sys.path.insert(0, str(root / "tests"))
    try:
        from throwaway_git import throwaway_git_clone
    finally:
        sys.path.pop(0)
    manifest = json.loads((root / "tests" / "layout.json").read_text())
    tracked = set((git(root, "ls-files") or "").split())
    dirs = {p[:i + 1] for p in tracked for i, c in enumerate(p) if c == "/"}
    old = next((r["old"] for r in manifest["retired"] if r.get("new") and not r["old"].endswith("/")
                and r["old"] not in tracked | dirs), None)
    ag = next((p for p in AGREEMENT if p in tracked), None)
    sys.path.insert(0, str(root / "tools" / "audit" / "seat"))
    try:
        import ref_privacy as rp
    finally:
        sys.path.pop(0)
    guarded = next((p for p, (kind, _) in sorted(rp.PUSHERS.items()) if kind == rp.GUARDED and p in tracked), None)
    if old is None or ag is None or guarded is None:
        print("  FAIL the plants have a landed retired file to re-add, an agreement lane to register in "
              "and a guarded pusher")
        return 1

    def app(text):
        return lambda s: s + text

    def unlisted(s):
        m = json.loads(s)
        m["retired"] = [e for e in m["retired"] if e["old"] != old]
        return json.dumps(m)

    def unguard(s):
        return s.replace("ref_privacy", "ref_privacx")

    def reguard(s):
        return s.replace("ref_privacx", "ref_privacy")

    grammar = 'import re\n_CI_PREDICT_PLANT = re.compile(r"ci-predict-plant-(\\d+)-x")\n'
    register = {ag: lambda s: s.replace("const SHARED_GRAMMARS = {\n", "const SHARED_GRAMMARS = {\n"
                                        '  "ci-predict-plant-(\\\\d+)-x": "identical:ci_predict self-test plant",\n', 1),
                "tests/wood_advisor.py": app(grammar), "tools/audit/archscore/score.py": app(grammar)}
    site = " ".join(["_CI_PREDICT_PLANT = 'git",
                     "push origin HEAD'\n"])         # split, or this line is a push site itself
    push = {"tools/audit/archscore/score.py": app(site)}
    readd, cite = f"LAYOUT placement: {old} re-adds a moved path", f"LAYOUT new-reference: tests/wood_advisor.py cites retired path {old}"
    shared = {"tests/wood_advisor.py": app(grammar), "tools/audit/archscore/score.py": app(grammar)}

    def side_merge(run):
        """A branch merge whose subject is no template, then a main already past it: what a
        live origin/main shows the merge-subject walk once the PR has merged (the RCA's refused=3)."""
        h = run("git", "rev-parse", "HEAD").stdout.strip()
        run("git", "checkout", "-q", "--detach", base)
        (r / "tests" / "wood_advisor.py").write_text((r / "tests" / "wood_advisor.py").read_text() + "# side\n")
        run("git", "commit", "-qam", "side")
        side = run("git", "rev-parse", "HEAD").stdout.strip()
        run("git", "checkout", "-q", "--detach", h)
        run("git", "merge", "-q", "--no-ff", "-m", "Merge branch 'side' into plant", side)
        past = run("git", "commit-tree", "HEAD^{tree}", "-p", "HEAD", "-m", "past").stdout.strip()
        run("git", "update-ref", "refs/heads/main", past)
    # (label, [(edits, True: committed | False: staged | "tip": the --base, beside HEAD)], job,
    #  the predicted line's text or None for a null, rc); a callable step runs git itself
    cases = [("a file re-added at a path whose move landed is predicted red", [({old: app("")}, True)], "fast", readd, 1),
             ("the re-added path under a second commit is predicted red", [({old: app("")}, True),
              ({"tests/wood_advisor.py": app("# a comment\n")}, True)], "fast", readd, 1),
             ("the re-added path with its entry dropped from the staged manifest is predicted red",
              [({old: app("")}, True), ({"tests/layout.json": unlisted}, False)], "fast", readd, 1),
             ("a new line citing a landed path is predicted red", [({"tests/wood_advisor.py": app(f"# see {old}\n")}, True)],
              "fast", cite, 1),
             ("a manifest that does not parse is predicted red", [({"tests/layout.json": lambda s: "{"}, True)],
              "fast", "LAYOUT UNREADABLE", 1),
             ("a comment citing nothing is predicted green (null control)",
              [({"tests/wood_advisor.py": app("# a comment\n")}, True)], "fast", None, 0),
             ("the re-added path staged and not committed is predicted green (null control)",
              [({old: app("")}, False)], "fast", None, 0),
             ("an unregistered push site is predicted red", [(push, True)], "instrument",
              "REF PRIVACY REFUSE tools/audit/archscore/score.py", 1),
             ("a guarded pusher's guard dropped in HEAD and restored in the index is predicted red",
              [({guarded: unguard}, True), ({guarded: reguard}, False)], "instrument",
              f"REF PRIVACY REFUSE {guarded}: registered", 1),
             ("a line that pushes nothing and names the seat's home is predicted green (null control: "
              "CI judges with the runner's identity)",
              [({"tools/audit/archscore/score.py": app(f'_CI_PREDICT_PLANT = "{SEAT_HOME}/x"\n')}, True)],
              "instrument", None, 0),
             ("the push site staged and not committed is predicted green (null control)", [(push, False)],
              "instrument", None, 0),
             ("a grammar registered only in the head's copy is predicted red", [(register, True)], "wave-script",
              "AGREEMENT RESULT divergent=0 unregistered=1", 1),
             ("a grammar the base tip shares and registers, under a HEAD that only edits the lane, is predicted "
              "green (CI merges HEAD into the tip)", [(register, "tip"), ({ag: app("// a comment\n")}, True)],
              "wave-script", None, 0),
             ("a grammar in two files the lane does not load, the lane untouched, is not run (null control: the "
              "key; prepr step 3f4 refuses it under either copy)", [(shared, True)], "wave-script", None, 0),
             ("a lane edit under a branch merge, main already past it, is predicted green (null control: CI's "
              "origin/main is the base)", [({ag: app("// a comment\n")}, True), side_merge], "wave-script", None, 0),
             ("a comment in the lane is predicted green (null control)", [({ag: app("// a comment\n")}, True)],
              "wave-script", None, 0),
             ("a head copy of the lane that exits 1 is predicted green (null control: CI runs the base's)",
              [({ag: lambda s: "process.exit(1)\n" + s}, True)], "wave-script", None, 0),
             ("the registration staged and not committed is predicted green (null control)", [(register, False)],
              "wave-script", None, 0),
             # WIRING's call site, not only its helper: `wiring_self_test` drives
             # `wiring_preds` directly, so without this a deleted
             # `preds += wiring_preds(...)` in `predict` would leave the arm dead
             # and every check above green (#1591's lesson).
             ("a self-testing tool the diff adds with no workflow run line is predicted red",
              [({"tools/audit/seat/planted_selftest.py":
                 app('if __name__ == "__main__":\n    pass  # --self-test\n')}, True)],
              "instrument", ("UNWIRED", "UNWIRED tools/audit/seat/planted_selftest.py:"), 1)]
    marker = {"fast": "LAYOUT", "instrument": "REF PRIVACY", "wave-script": "AGREEMENT"}
    arm = {"LAYOUT": "layout", "REF PRIVACY": "privacy", "AGREEMENT": "agreement", "UNWIRED": "wiring"}
    head = (git(root, "rev-parse", "HEAD") or "").strip()
    tmp = Path(tempfile.mkdtemp(prefix="hpo-ci-predict-plant-"))
    r = tmp / "r"
    try:
        env = throwaway_git_clone(root, r, "-q", "--shared", "--no-checkout")

        def run(*a: str) -> subprocess.CompletedProcess:
            return subprocess.run(a, cwd=r, env=env, capture_output=True, text=True)

        # The base is this tree and this file, on main's side of the merge
        # base: the lane walks first-parent merge subjects, and a branch's own
        # merges are on CI's second parent, never walked there.
        run("git", "checkout", "-q", "--detach", head)
        shutil.copy(Path(__file__), r / "tools" / "pr" / "ci_predict.py")
        run("git", "add", "-A")
        main = (git(root, "merge-base", "HEAD", "origin/main") or head).strip()
        base = run("git", "commit-tree", run("git", "write-tree").stdout.strip(), "-p", main, "-m", "predictor").stdout.strip()
        run("git", "update-ref", "refs/remotes/origin/main", base)
        penv = {**env, "HOME": SEAT_HOME}
        bad = 0
        for label, steps, job, want, rc in cases:
            run("git", "checkout", "-q", "-f", "--detach", base)
            run("git", "clean", "-qfd")
            tip = base
            run("git", "update-ref", "refs/heads/main", base)
            for step in steps:
                if callable(step):
                    step(run)
                    continue
                edits, commit = step
                for p, edit in edits.items():
                    (r / p).parent.mkdir(parents=True, exist_ok=True)
                    (r / p).write_text(edit((r / p).read_text() if (r / p).exists() else ""))
                run("git", "add", "-A")
                if commit:
                    run("git", "commit", "-qm", label)
                if commit == "tip":
                    tip = run("git", "rev-parse", "HEAD").stdout.strip()
                    run("git", "checkout", "-q", "--detach", base)
            # A case may name its own line marker (a job can hold two arms) as
            # `(marker, text)`; `text` None is that arm's null control. Only
            # that arm runs: a plant under tools/policy/ keys the graders arm,
            # which runs every restoring job's programs (graders_self_test's).
            mark, want_text = want if isinstance(want, tuple) else (marker[job], want)
            out = subprocess.run((sys.executable, "-I", "tools/pr/ci_predict.py", "--base", tip, "--only", arm[mark]),
                                 cwd=r, env=penv, capture_output=True, text=True)
            lines = out.stdout.splitlines()
            tag = f"PREDICT {JOB[job]} {mark}"
            fix = any(l.startswith(f"CI PREDICT: a{'n' if job == 'wave-script' else ''} {marker[job]} refusal") for l in lines)
            hit = (any(l.startswith(tag) and want_text in l for l in lines) and fix if want_text
                   else not any(l.startswith(tag) for l in lines) and not fix)
            ok = hit and out.returncode == rc
            print(f"  {'ok  ' if ok else 'FAIL'} {label} (rc {out.returncode})")
            if not ok:
                print("\n".join(f"         {l}" for l in (lines + out.stderr.splitlines())[-6:]))
            bad += not ok
        return bad
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())

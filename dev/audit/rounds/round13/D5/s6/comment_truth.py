#!/usr/bin/env python3
"""D5-s6 comment truth: comment units whose stated fact the production code contradicts.

Metric: per file, the number of comment units (tools/audit/text_ledger.py ids) that still state
the quoted fact while the executed check of the code answers the opposite.
Key: the delivered comment text plus the code's answer, so correcting either one moves the count.

Run (repository root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py
  ... comment_truth.py --fix all      perturbation: strike the false statement from every unit, in memory -> 0
  ... comment_truth.py --fix FILE     the same for one file -> that file's count goes to 0
  ... comment_truth.py --controls     null control: 8 true statements under the same checks -> 0 contradicted
Expected: see EXPECT.json beside this file, exact. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
Machine: linux x86_64 cloud container; counts only, no timing.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import argparse, ast, collections, contextlib, importlib.util, io, json, re, subprocess, sys, tempfile, time, tokenize, traceback
from pathlib import Path
from types import SimpleNamespace as NS
from unittest import mock

ROOT = Path.cwd()
SEAT = "tools/audit/seat/"
for p in ("tests", "tools/ci", "tools/merge", "tools/replay", "tools/plan", "tools/audit", "tools/audit/seat"):
    sys.path.insert(0, str(ROOT / p))
TMP = Path(tempfile.mkdtemp(prefix="d5s6-"))
os.environ["HPO_PLANDATA"] = str(TMP)


def load(rel):
    """The production module at `rel`, imported once from the tree under test."""
    name = "d5s6_" + re.sub(r"\W", "_", rel)
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, ROOT / rel)
        m = importlib.util.module_from_spec(spec)
        sys.modules[name] = m
        with contextlib.redirect_stdout(io.StringIO()):
            spec.loader.exec_module(m)
    return sys.modules[name]


def src(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


def code(rel):
    """Source with comments and docstrings blanked, so a check never reads another comment."""
    s = src(rel)
    if not rel.endswith(".py"):
        return "\n".join("" if l.lstrip().startswith(("#", "//")) else l for l in s.split("\n"))
    L = s.split("\n")
    for t in tokenize.generate_tokens(io.StringIO(s).readline):
        if t.type == tokenize.COMMENT:
            L[t.start[0] - 1] = L[t.start[0] - 1][: t.start[1]]
    for n in ast.walk(ast.parse(s)):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)) and ast.get_docstring(n) is not None:
            for i in range(n.body[0].lineno - 1, n.body[0].end_lineno):
                L[i] = ""
    return "\n".join(L)


def func(rel, name):
    return next(n for n in ast.walk(ast.parse(src(rel))) if isinstance(n, ast.FunctionDef) and n.name == name)


CHECKS = []


def check(rel, near, states, symbol):
    """A check on the unit of `rel` containing `near`; `states` is the false statement (regex over its flat text).
    The function returns (contradicted, what the code answered)."""
    def deco(fn):
        CHECKS.append(NS(rel=rel, near=near, states=re.compile(states), symbol=symbol, fn=fn))
        return fn
    return deco


# ---- tools/audit -----------------------------------------------------------------------------------
@check("tools/audit/carry_audit.py", "Where an owner can hold a finding", r"brief, carry, architect note, resume, findings and files", "carry_audit:owner_corpus")
def _():
    m = load("tools/audit/carry_audit.py")
    ros = {"groups": [{"group": "G", "brief": "b", "rca": {"note": "x"}}]}
    with mock.patch.object(m.roster_lib, "load_roster_file", lambda *_a: ros), mock.patch.object(m.roster_lib, "roster_path", lambda *_a: "x"):
        try:
            got = [k for k, _v in m.owner_corpus(ROOT, None)]
        except TypeError:
            got = [k for k, _v in m.owner_corpus(ROOT)]
    return "roster:G.rca" in got, "owner_corpus also reads key 'rca'"


@check("tools/audit/carry_audit.py", "each body item's GROUP carry holds the item id", r"GROUP carry holds the item id or its source", "carry_audit:landed")
def _():
    m = load("tools/audit/carry_audit.py")
    return "Q-77" in m.group_text(NS(groups={"G": {"brief": "has Q-77", "carry": []}}, round_groups={}), "G") \
        and "group_text(dests, tok))" in code("tools/audit/carry_audit.py"), "landed reads group_text, which includes the brief"


@check("tools/audit/enumerate.py", "A row or axis gate as a callable on an install", r"\(k1-k3, k5\)", "enumerate:si_gate")
def _():
    ks = sorted({c.value for n in ast.walk(func("tools/audit/enumerate.py", "si_gate")) if isinstance(n, ast.Compare)
                 for c in n.comparators if isinstance(c, ast.Constant) and re.fullmatch(r"k\d", str(c.value))})
    return ks != ["k1", "k2", "k3", "k5"], f"si_gate branches on {ks}"


@check("tools/audit/fold_ledger.py", "day 6: a second instance", r"two non-round rows", "fold_ledger:non_round_instances")
def _():
    L = [len(k.value.elts) for n in ast.walk(ast.parse(src("tools/audit/fold_ledger.py"))) if isinstance(n, ast.Call)
         for k in n.keywords if k.arg == "non_round_instances" and isinstance(k.value, ast.List) and "#12 no sha" in ast.unparse(k.value)]
    return 3 in L and 2 not in L, f"the day-6 fixture writes {L} rows"


@check("tools/audit/machinery_ratchet.py", "The target file at `rev`", r"its anchor is not an ancestor", "machinery_ratchet:load_target")
def _():
    m = load("tools/audit/machinery_ratchet.py")
    doc = {k: 1 for k in m.TARGET_KEYS} | {"anchor": "0" * 40}
    calls = []
    def git(repo, *a, check=True):
        calls.append(a[0])
        return NS(returncode=0 if a[0] == "show" else 1, stdout=json.dumps(doc), stderr="")
    with mock.patch.object(m, "_git", git):
        try:
            got = m.load_target(".", "HEAD")
        except m.Refusal as e:
            return False, str(e)
    return got == doc and "merge-base" not in calls, "load_target returns a document whose anchor is no ancestor"


@check("tools/audit/prepare_baseline.sh", "A worktree is a real checkout", r"BASELINE\.md below says so", "prepare_baseline.sh:BASELINE.md heredoc")
def _():
    body = re.search(r'BASELINE\.md" <<MD\n(.*?)\nMD\n', src("tools/audit/prepare_baseline.sh"), re.S)[1]
    return not re.search(r"delet|git status|tracked", body), "the BASELINE.md text never mentions deletions or status"


@check("tools/audit/merge_throughput.py", "The train-log reader's arms", r"a planted log with two batches", "merge_throughput:train_batches")
def _():
    n = len(set(re.findall(r'"BATCH (\S+) pid=\d+ base=main', code("tools/audit/merge_throughput.py"))))
    return n == 3, f"the planted log holds {n} BATCH banners"


@check("tools/audit/merge_throughput.py", "for every verdict on the bus, oldest first", r"its ref patterns and its PREFIX_RE/VERDICT_RE, imported", "merge_throughput:bus_verdicts")
def _():
    c = code("tools/audit/merge_throughput.py")
    return bool(re.search(r'for pattern in \(f"refs/remotes/\{ctx\.remote\}/review/",\s*"refs/tags/archive/review/"\)', c)), "both ref patterns are literals in this function"


@check("tools/audit/merge_throughput.py", "every way a source can fail to be read", r"The rule is the module's last line", "merge_throughput:<module>")
def _():
    last = src("tools/audit/merge_throughput.py").rstrip().split("\n")[-1].strip()
    return "UNAVAILABLE" not in last and "zero" not in last, f"the last line is {last!r}"


@check("tools/audit/product_reads.py", "the plan the coordinator held at `pump_arbiter.apply` entry", r"STATE_TOKENS", "product_reads:<module>")
def _():
    hits = [f for f in ("tools/audit/product_reads.py", "tools/audit/operation_runner.py", "tools/audit/enumerate.py") if "STATE_TOKENS" in code(f)]
    return not hits, "no code defines STATE_TOKENS"


@check("tools/audit/worktree_gc.sh", "every removal arm keeps a worktree a process", r"every removal arm keeps a worktree a process", "worktree_gc.sh:cwd_free")
def _():
    return class_c_unguarded()


@check("tools/audit/worktree_gc.sh", "Every removal arm asks it", r"Every removal arm asks it", "worktree_gc.sh:cwd_free")
def _():
    return class_c_unguarded()


def class_c_unguarded():
    s = src("tools/audit/worktree_gc.sh").split("\n")
    a = next(i for i, l in enumerate(s) if l.strip() == 'for seat in "$SEATS_ONE"/*/; do')
    b = next(i for i, l in enumerate(s) if i > a and "class E: plain repo copies" in l)
    arm = "\n".join(l for l in s[a:b] if not l.lstrip().startswith("#"))
    return 'rm -rf "$seat_real"' in arm and "cwd_free" not in arm, "the orphan-seat arm runs rm -rf and never calls cwd_free"


@check("tools/audit/worktree_gc.sh", "Class A: a branch worktree goes only on an API-read MERGED", r"goes only on an API-read MERGED", "worktree_gc.sh:topic_pr_state")
def _():
    return bool(re.search(r"merged\|closed\) topic=1", code("tools/audit/worktree_gc.sh"))), "a CLOSED fix/<topic> pull request frees the seat too"


# ---- tools/audit/seat ------------------------------------------------------------------------------
@check(SEAT + "plan_audit.py", "P3's two instruments", r"over the last `--window`", "plan_audit:main")
def _():
    r = subprocess.run([sys.executable, SEAT + "plan_audit.py", "snapshot", "--ref", "HEAD", "--out", str(TMP / "x"), "--window", "5"], capture_output=True, text=True)
    return r.returncode == 2 and "unrecognized arguments: --window" in r.stderr, f"snapshot --window 5 exits {r.returncode}: " + r.stderr.strip().split("\n")[-1][-60:]


@check(SEAT + "plan_page.py", "Collect visual merge batches", r"Solo single-group `plan\.json` batches with no explicit name stay unbatched", "plan_page:resolve_batches")
def _():
    m = load(SEAT + "plan_page.py")
    rows = [{"g": "G-1", "st": "not-started", "start": "2026-01-01T00:00:00Z"}]
    got, _by = m.resolve_batches({}, {"batches": [{"id": "1", "groups": ["G-1"], "pr": 7}]}, None, rows)
    return len(got) == 1, f"a one-group batch with a pr and no name gives {len(got)} batch"


@check(SEAT + "prune_refs.py", "The rule that settles one ref", r"the open-PR keep above is the only thing that holds one", "prune_refs:classify")
def _():
    m = load(SEAT + "prune_refs.py")
    fn = next(getattr(m, n.name) for n in ast.walk(ast.parse(src(SEAT + "prune_refs.py"))) if isinstance(n, ast.FunctionDef)
              and (ast.get_docstring(n) or "").startswith("The rule that settles one ref"))
    import inspect
    kw = {}
    for n, p in inspect.signature(fn).parameters.items():
        kw[n] = {"name": "ci-probe/x", "sha": "a" * 40, "prs": {}, "ages": {"a" * 40: 60}}.get(n, set() if p.default is p.empty else p.default)
    got = fn(**kw)
    return got == m.KEEP_YOUNG, f"a 60 s old ci-probe ref with no pull request is {got!r}"


def plan_topic_ahead():
    m = load(SEAT + "prune_refs.py")
    with mock.patch.object(m, "cherry_plus", lambda *_a, **_k: ["+ x"]):
        import inspect
        kw = {"refs": {"handoff-body/t": "b" * 40}, "topic": "t", "prs": {}, "main": "main", "main_reachable": set(), "git": None, "named": frozenset()}
        sig = inspect.signature(m.plan_topic).parameters
        try:
            p = m.plan_topic(**{k: v for k, v in kw.items() if k in sig})
        except ValueError as e:
            return False, str(e)
    return [r[-1] for r in p["rows"]] == ["archive-delete"], "a handoff-body tip with a '+' cherry line is planned archive-delete, not refused"


@check(SEAT + "prune_refs.py", "The plan for one topic, or ValueError", r"when any tip has a `\+` cherry line", "prune_refs:plan_topic")
def _():
    return plan_topic_ahead()


@check(SEAT + "prune_refs.py", "every topic ref was proved on main above", r"every topic ref was proved on main above", "prune_refs:plan_topic")
def _():
    return plan_topic_ahead()


@check(SEAT + "prune_refs.py", "a ref that moves after the plan read it", r"after its tag is on the remote", "prune_refs:apply_plan_push")
def _():
    s = code(SEAT + "prune_refs.py")
    mv, tag = s.index('f"{moved_tip}:refs/heads/fix/n3"'), s.index('apply_plan_push("origin", lease')
    return mv < tag, "fix/n3 is moved before the call that pushes its tag"


@check(SEAT + "probe_bridge.py", "Script seconds from a tests/run.sh log", r"its `ok` lines, else its wall-clock table", "probe_bridge:<log reader>")
def _():
    return "return {**table, **out}" in code(SEAT + "probe_bridge.py"), "the table is merged under the ok lines, not used only without them"


@check(SEAT + "record_row.py", "A row's STATUS is part of what it records", r"`handoff_push\.sh` and `self_row` all write", "handoff_push.sh:<script>")
def _():
    return not re.search(r"delivery_row|commit_row|write_row|delivery/", code(SEAT + "handoff_push.sh")), "handoff_push.sh holds no row writer"


@check(SEAT + "record_row.py", "The generator adds no closing keyword", r"carries the API's title untouched", "record_row:row_line")
def _():
    m = load(SEAT + "record_row.py")
    import inspect
    vals = {"number": 1, "title": "a | b", "merge_sha": "c" * 40, "group": None}
    got = m.row_line(**{k: v for k, v in vals.items() if k in inspect.signature(m.row_line).parameters})
    return "a | b" not in got and "a / b" in got, "the title 'a | b' is written 'a / b'"


@check(SEAT + "r10_deeplink_mutants.py", "The CONTROLS: legitimate card code", r"the opposite verdict from every other plant", "r10_deeplink_mutants:GREEN")
def _():
    m = load(SEAT + "r10_deeplink_mutants.py")
    other = [k for k in m.GREEN if not re.match(r"F[1-4]_", k)]
    return bool(other), f"{len(other)} other plants are expected green too"


@check(SEAT + "r9_rc_bus_fetchhead.sh", "The dispatch row gate", r"refuses a head that carries no dev/programme/delivery", "bus.sh:dispatch")
def _():
    return "dispatch no longer requires the head to carry a delivery row" in code(SEAT + "bus.sh"), "bus.sh's own self-test pins the opposite"


@check(SEAT + "r9_rc_bus_fetchhead.sh", "bodypush: the same predicate", r"reading that ref's tip back through FETCH_HEAD", "body_push.sh:<script>")
def _():
    c = code(SEAT + "body_push.sh")
    return 'tip=$(git ls-remote origin "refs/heads/$REF"' in c and "rev-parse FETCH_HEAD" not in c, "the parent is the ls-remote answer"


@check(SEAT + "r9_rc_bus_fetchhead.sh", "handoffpush: the same predicate", r"out of handoff-body/<topic> through FETCH_HEAD", "handoff_push.sh:<script>")
def _():
    c = code(SEAT + "handoff_push.sh")
    return 'git show "$tip:BODY.md"' in c and "git show FETCH_HEAD" not in c, "the body is read at the ls-remote sha"


@check(SEAT + "review_packet.py", "What repairs a `head-note` refusal", r"No branch read, no command", "review_packet:head_note_repair")
def _():
    m = load(SEAT + "review_packet.py")
    got = m.head_note_repair(*({"head": "a" * 40, "branch": "fix/x"}[k] for k in __import__("inspect").signature(m.head_note_repair).parameters))
    return "update_pr.sh fix/x" in got, "it returns an update_pr.sh command naming the branch"


@check(SEAT + "review_strength.py", "the literal, regex, ref-scope and merge-walk seams", r"PRs 16-18", "review_strength:_self_test_seams")
def _():
    ns = sorted({n.args[0].value for n in ast.walk(func(SEAT + "review_strength.py", "_self_test_seams")) if isinstance(n, ast.Call)
                 and getattr(n.func, "id", "") == "rv" and n.args and isinstance(n.args[0], ast.Constant)})
    return max(ns) > 18, f"it plants PRs {ns}"


@check(SEAT + "review_strength.py", "Perturbation: re-shape PR 2's block out of the grammar", r"one fewer bookkeeping block", "review_strength:tally")
def _():
    c = code(SEAT + "review_strength.py")
    b = re.search(r'e\["real"\], e\["book"\]\) == \(2, 5, 1, (\d)\)', c)
    a = re.search(r'\(e2\["book"\], e2\["real"\]\) == \((\d), \d\)', c)
    return int(a[1]) > int(b[1]), f"the pinned bookkeeping count goes {b[1]} -> {a[1]}"


@check(SEAT + "roster_edit.py", "The safe roster edit", r"Structural ops \(wire-issue, unwire-issue, edit-brief, append-carry, set-after, drop-carry, set-source\)", "roster_edit:STRUCTURAL_OPS")
def _():
    m = load(SEAT + "roster_edit.py")
    miss = sorted(set(m.STRUCTURAL_OPS) - set("wire-issue unwire-issue edit-brief append-carry set-after drop-carry set-source".split()))
    return bool(miss), f"STRUCTURAL_OPS also holds {miss}"


@check(SEAT + "roster_edit.py", "THE SINK BARRIER", r"no PR, brief, issue or fix", "roster_lib:carry_receivable")
def _():
    m = load(SEAT + "roster_lib.py")
    return m.carry_receivable({"group": "G", "brief": "has one", "files": [], "resume": {"stage": "not-started"}}) is False, "a group WITH a brief and files [] is refused as a sink"


@check(SEAT + "roster_sync.py", "The roster-sync reconciler", r"`rca-done`, and any wording a later roster introduces -- is left alone and printed as skipped", "roster_sync:DERIVABLE_STAGES")
def _():
    return "rca-done" in load(SEAT + "roster_sync.py").DERIVABLE_STAGES, "rca-done is in DERIVABLE_STAGES and passes the skip report"


@check(SEAT + "roster_sync.py", "The same rule for the size vocabulary", r"raises KeyError", "replan:<size lookup>")
def _():
    c = code("tools/plan/replan.py")
    return "has no measured duration in sizes_hours" in c and not re.search(r"size_hours\[size\]", c), "replan raises PlanError by name before any lookup"


@check(SEAT + "round_metrics.py", "decision 0018's flow reads", r"`report` reads only D and, for windows and gate checks, the checkout's git", "round_metrics:coverage_lines")
def _():
    m = load(SEAT + "round_metrics.py")
    calls = []
    def git(*a, **_k):
        calls.append(a)
        raise LookupError
    with mock.patch.object(m, "git", git):
        try:
            m.coverage_lines({"n": 1, "repo": "."})
        except LookupError:
            pass
    return bool(calls), "the coverage read lists and shows reports through git too"


@check(SEAT + "session_yield.py", "Extract count-only yield JSON", r"for one cloud session \(and its subagents\)", "session_yield:cloud_counts")
def _():
    c = ast.unparse(func(SEAT + "session_yield.py", "cloud_counts"))
    return "'cloud-batch'" in c, "with no session id it counts every session as 'cloud-batch'"


@check(SEAT + "state_docs.py", "One pass: `(return code, the tip to record)`", r"costs one `ls-remote`", "state_docs:beat_pass")
def _():
    m = load(SEAT + "state_docs.py")
    fn = next(getattr(m, n.name) for n in ast.walk(ast.parse(src(SEAT + "state_docs.py"))) if isinstance(n, ast.FunctionDef)
              and (ast.get_docstring(n) or "").startswith("One pass: `(return code"))
    calls = []
    def tip(_c, ref):
        calls.append(ref)
        return "a" * 40
    a = NS(apply=False, checkout=".", watch_ref="refs/heads/main", roster_file=None, roster_ref="origin/roster")
    with mock.patch.object(m, "remote_tip", tip), mock.patch.object(m, "roster_fetch_spec", lambda *_a: [0, 0, 0, "+roster:refs/remotes/origin/roster"]), \
            contextlib.redirect_stdout(io.StringIO()):
        fn(a, "a" * 40 + " " + "a" * 40)
    return len(calls) == 2, f"an unchanged pass reads {len(calls)} remote tips"


@check(SEAT + "train.sh", "The flags a started train gets", r"everything given but --verdict-comment", "train.sh:add")
def _():
    c = code(SEAT + "train.sh")
    taken = [f for f in ("--priority", "--front", "--only") if re.search(r'"\$\{rest\[0\]\}" = ' + f + r" \]", c)]
    return bool(taken), f"add also keeps back {taken}"


@check(SEAT + "tick_loop.sh", "The relay holder: takes", r'writes "<rc> <started-utc>"', "tick_loop.sh:relay holder")
def _():
    return 'o.write("%d %s %d\\n" % (rc, t, int(time.time())))' in src(SEAT + "tick_loop.sh"), "it writes three fields, the end epoch last"


@check(SEAT + "wt_sync.sh", "<state>/status, for loop_effect.py", r"for loop_effect\.py", "wt_sync.sh:<status>")
def _():
    hits = [p for p in ROOT.rglob("loop_effect.py")]
    return not hits, "no loop_effect.py is in the tree"


@check(SEAT + "roster_queue.py", "The roster seat's queue runner", r"the report line says FAILED when none match", "roster_queue:readback")
def _():
    m = load(SEAT + "roster_queue.py")
    f = TMP / "carry.txt"
    f.write_text("the carry that never landed")
    doc = json.dumps({"groups": [{"group": "G", "carry": ["another"]}]})
    with mock.patch.object(m, "_git", lambda *_a, **_k: NS(returncode=0, stdout=doc, stderr="")):
        line, hit = m.readback("a" * 40, "G", str(f), rel="r.json")
    return not hit and "FAILED" not in line and "cwd=a.worktree)[0]" in code(SEAT + "roster_queue.py"), f"a carry that did not land reports {line[:60]!r}, without FAILED"


@check(SEAT + "roster_queue.py", "Open issue numbers no roster group lists", r"^(?:\"+)?Open issue numbers", "roster_queue:unwired")
def _():
    m = load(SEAT + "roster_queue.py")
    got = m.unwired({"groups": []}, [9])
    return got == ["ISSUE-UNLISTED #9"], f"unwired returns {got}"


@check(SEAT + "roster_queue.py", "--batch: a line the batch cannot parse", r"a line the batch cannot parse falls back to the single path", "roster_queue:_run_batch")
def _():
    c = code(SEAT + "roster_queue.py")
    return bool(re.search(r"except \(SystemExit, re_\.Refuse\) as e:\s+why = .*\s+rep\(f\"roster: \{op\} \{g\} refused rc=2", c)), "the batch refuses that line in place and batches the rest"


# ---- tools/ci, devices, merge, replay, site ------------------------------------------------------------
@check("tools/ci/alert_list.py", "get(path, params, headers) over one fixture", r"Refuses \(422/400\).*a SARIF read without Accept", "alert_list:<fixture get>")
def _():
    return "return (200, {}, sarifs[aid]) if ok else (404, {}, None)" in code("tools/ci/alert_list.py"), "that read is answered 404"


@check("tools/ci/ghapi.py", "The one GitHub REST client", r"this is the only module there that imports urllib", "ha_typing_bump:<imports>")
def _():
    who = sorted(p.name for p in (ROOT / "tools/ci").glob("*.py") if any(
        (isinstance(n, ast.Import) and any(a.name.split(".")[0] == "urllib" for a in n.names)) or
        (isinstance(n, ast.ImportFrom) and (n.module or "").split(".")[0] == "urllib") for n in ast.walk(ast.parse(p.read_text()))))
    return len(who) > 1, f"urllib importers: {who}"


@check("tools/ci/ha_typing_bump.py", "Inspect one PyPI release JSON", r"wheel/sdist flags", "ha_typing_bump:fetch_pypi_release")
def _():
    m = load("tools/ci/ha_typing_bump.py")
    with mock.patch.object(m, "_http_json", lambda *_a, **_k: (200, {"urls": [], "info": {}})):
        got = m.fetch_pypi_release("x", "1")
    return not any("sdist" in k for k in got), f"returned keys: {sorted(got)}"


@check("tools/ci/nightly_gate.py", "One tree's derivation state", r"The five lanes", "nightly_gate:LANES")
def _():
    n = len(load("tools/ci/nightly_gate.py").LANES)
    return n != 5, f"LANES holds {n}"


@check("tools/ci/prelude.py", "Whether a non-code run waits on `run`", r"an earlier run, or a code run of any id", "prelude:waits_on")
def _():
    return load("tools/ci/prelude.py").waits_on(5, {"id": 9, "title": "no title this parses"}) is True, "a later run with an unreadable title is waited on too"


@check("tools/ci/ruleset_cutover.py", "THE RULESET-OFF WINDOW (tvofi 2026-10-23, under the R10 mandate)", r"--disable turns enforcement off", "ruleset_cutover:window_off")
def _():
    m = load("tools/ci/ruleset_cutover.py")
    with mock.patch.object(m, "rsc_rule", lambda *_a: None):
        got = m.window_off({"enforcement": "active", "rules": [{"type": m.RSC}, {"type": "pull_request"}]})
    return got["enforcement"] == "active" and [r["type"] for r in got["rules"]] == ["pull_request"], "enforcement stays active; only the status-check rule goes"


@check("tools/ci/selftest_scope.py", "Scope governance.yml's instrument-self-tests", r"Per gated step it records: files .* probes .* dirs .* index .* objects .* run_sha", "selftest_scope:LIST_KINDS")
def _():
    m = load("tools/ci/selftest_scope.py")
    doc = " ".join(ast.get_docstring(ast.parse(src("tools/ci/selftest_scope.py"))).split())
    lst = doc[doc.index("Per gated step it records:"):doc.index("THE SELECTION")]
    return "git" in m.LIST_KINDS and not re.search(r"(?:;|:) git\s", lst), f"LIST_KINDS is {m.LIST_KINDS}"


@check("tools/ci/sweep_selftest.py", "the first sweep leaves run `rid`'s unfinished gate", r"then the second's posts", "sweep_selftest:own_completion")
def _():
    tree = ast.parse(src("tools/ci/sweep_selftest.py"))
    ns = {}
    exec(compile(ast.Module([n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "own_completion"], []), "x", "exec"), ns)
    w = NS(posts=[], sleeps=[], v_id=0)
    w.sweep = lambda: (w.posts.append(len(w.posts) + 1) or 0, "")
    _first, then = ns["own_completion"](w, 1, lambda _w: None)
    return then == [1, 2], f"two sweeps posting once each return {then}"


@check("tools/devices/gen_device_fixtures.py", "The labelled corpus W1067-G7b-3's fuzzy fallback", r"The three localtuya-shaped devices", "gen_device_fixtures:CORPUS")
def _():
    n = len(re.findall(r'"hand_shaped": True,\s*"platform": "localtuya"', code("tools/devices/gen_device_fixtures.py")))
    return n != 3, f"the corpus holds {n} hand-shaped localtuya devices"


@check("tools/merge/d6_register.py", "The three-way merge of the D6 register", r"run inside ``ledger_merge\.py``'s own self-test", "ledger_merge:self_test")
def _():
    m = load("tools/merge/ledger_merge.py")
    import d6_register
    n = []
    with mock.patch.object(d6_register, "self_test", lambda *_a, **_k: n.append(1) or 0), contextlib.redirect_stdout(io.StringIO()):
        m.self_test()
    return not n, f"ledger_merge.self_test calls d6_register.self_test {len(n)} times"


@check("tools/replay/export.py", "Export recorded days from a Home Assistant install", r"the recorder is named as ``scheme://host/database``", "export:MYSQL_LABEL")
def _():
    m = load("tools/replay/export.py")
    return "://" not in m.MYSQL_LABEL and "://" not in m.SQLITE_URL_LABEL, f"named {m.MYSQL_LABEL!r} / {m.SQLITE_URL_LABEL!r}"


@check("tools/site/build_docs.mjs", "The documentation sub-page generator", r"a third-party image or raw-HTML resource", "build_docs.mjs:md.renderer.rules.image")
def _():
    return bool(re.search(r"test\(src\)\) \{ stats\.badges\+\+; return", code("tools/site/build_docs.mjs"))), "any third-party Markdown image renders as its words; no error is pushed"


CONTROLS = [
    ("tools/audit/machinery_ratchet.py", "a target anchor that is not 40 hex is refused", lambda: "not a full commit sha" not in code("tools/audit/machinery_ratchet.py")),
    ("tools/ci/prelude.py", "a run never waits on itself", lambda: load("tools/ci/prelude.py").waits_on(5, {"id": 5, "title": ""})),
    ("tools/ci/ruleset_cutover.py", "the window keeps the pull_request rule", lambda: '"type") != RSC' not in code("tools/ci/ruleset_cutover.py")),
    (SEAT + "roster_edit.py", "set-after is structural", lambda: "set-after" not in load(SEAT + "roster_edit.py").STRUCTURAL_OPS),
    (SEAT + "roster_sync.py", "deferred is not derivable", lambda: "deferred" in load(SEAT + "roster_sync.py").DERIVABLE_STAGES),
    (SEAT + "r10_deeplink_mutants.py", "F1 to F4 are expected green", lambda: sum(k[:2] in ("F1", "F2", "F3", "F4") for k in load(SEAT + "r10_deeplink_mutants.py").GREEN) != 4),
    ("tools/ci/ghapi.py", "ghapi imports urllib", lambda: "import urllib.request" not in code("tools/ci/ghapi.py")),
    ("tools/audit/worktree_gc.sh", "class A asks cwd_free", lambda: 'cwd_free "$wt" "$real" || return 0' not in code("tools/audit/worktree_gc.sh")),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fix", default="")
    ap.add_argument("--controls", action="store_true")
    a = ap.parse_args()
    import text_ledger
    t0, c0 = time.process_time(), time.thread_time()
    if a.controls:
        bad = [s for _f, s, fn in CONTROLS if fn()]
        print(f"RESULT control_contradicted={len(bad)} units of {len(CONTROLS)}")
        return 1 if bad else 0
    units = collections.defaultdict(list)
    for rel in sorted({c.rel for c in CHECKS}):
        units[rel] = text_ledger.units_of(rel, src(rel), "D5")
    per, rows, broken = collections.Counter({r: 0 for r in units}), [], 0
    for c in CHECKS:
        flat = lambda t: " ".join(re.sub(r"(?m)^\s*(?:#:?|//)\s?", " ", t).split())
        u = [x for x in units[c.rel] if " ".join(c.near.split()) in flat(x[3])]
        if len(u) != 1:
            print(f"BROKEN {c.rel}: {len(u)} units hold {c.near!r}"); broken += 1; continue
        text = flat(u[0][3])
        if a.fix in ("all", c.rel):
            text = c.states.sub("", text)
        states = bool(c.states.search(text))
        try:
            contra, ans = c.fn()
        except Exception as e:
            print(f"BROKEN {u[0][0]}: {type(e).__name__}: {e}"); traceback.print_exc(limit=-2); broken += 1; continue
        hit = states and contra
        per[c.rel] += hit
        rows.append((u[0][0], u[0][1], int(hit), c.symbol, c.states.pattern, ans))
        print(f"UNIT {u[0][0]} line={u[0][1]} contradicted={int(hit)} symbol={c.symbol} :: {ans}", flush=True)
    for rel, n in sorted(per.items()):
        print(f"RESULT false_units[{rel}]={n} units")
    print(f"RESULT false_units_total={sum(per.values())} units")
    print(f"RESULT checks_broken={broken} checks")
    cpu, th = time.process_time() - t0, time.thread_time() - c0
    print(f"RESULT thread_factor={cpu / th if th else 1:.3f}\nRESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=" + next((l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin ")), "0"))
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())

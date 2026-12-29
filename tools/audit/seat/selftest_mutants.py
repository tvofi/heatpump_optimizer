#!/usr/bin/env python3
"""R12-GOV-selftest-refusals: shared mutant driver over governance self-tests.

Metric, one line per plant: `RESULT mutant=<name> rc=<rc> fails=<n>`.
Each plant neuters one refusal across the 11 instruments (#4616, #4621-#4629,
#4631), runs that instrument's `--self-test` (or `scorecard_selftest.py`),
restores the file byte for byte, and requires the self-test to go red (rc != 0).

    python3 -I tools/audit/seat/selftest_mutants.py [plant ...]
    python3 -I tools/audit/seat/selftest_mutants.py --null
    python3 -I tools/audit/seat/selftest_mutants.py --self-test
"""
import ast
import contextlib
import io
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "dev" / "audit" / "harnesses"))
import mutant_guard  # noqa: E402 -- restores on a kill and refuses a leftover mutant

ROOT = Path(__file__).resolve().parents[3]

TARGETS = {
    "merge_pr": ("tools/audit/seat/merge_pr.sh", ["bash", "tools/audit/seat/merge_pr.sh", "--self-test"]),
    "fold_ledger": ("tools/audit/fold_ledger.py", ["python3", "-IB", "tools/audit/fold_ledger.py", "--self-test"]),
    "agy_dispatch_brief": ("tools/audit/seat/agy_dispatch_brief.py", ["python3", "-IB", "tools/audit/seat/agy_dispatch_brief.py", "--self-test"]),
    "agy_compact_done": ("tools/audit/seat/agy_compact_done.sh", ["bash", "tools/audit/seat/agy_compact_done.sh", "--self-test"]),
    "ci_pause": ("tools/audit/seat/ci_pause.py", ["python3", "-IB", "tools/audit/seat/ci_pause.py", "--self-test"]),
    "ci_probe": ("tools/audit/seat/ci_probe.py", ["python3", "-IB", "tools/audit/seat/ci_probe.py", "--self-test"]),
    "agy_cloud_dispatch": ("tools/audit/seat/agy_cloud_dispatch.py", ["python3", "-IB", "tools/audit/seat/agy_cloud_dispatch.py", "--self-test"]),
    "text_ledger": ("tools/audit/text_ledger.py", ["python3", "-IB", "tools/audit/text_ledger.py", "--self-test"]),
    "plan_audit": ("tools/audit/seat/plan_audit.py", ["python3", "-IB", "tools/audit/seat/plan_audit.py", "--self-test"]),
    "worktree_gc": ("tools/audit/worktree_gc.sh", ["bash", "tools/audit/worktree_gc.sh", "--self-test"]),
    "scorecard": ("tools/audit/seat/scorecard.py", ["python3", "-IB", "tools/audit/seat/scorecard.py", "--self-test", "--no-mutants"]),
}


# Each plant is (target_key, old, new).
PLANTS = {
    # #4616: merge_pr.sh
    "merge_pr_head_moved": (
        "merge_pr",
        'live=$(gh pr view $PR --json headRefOid --jq .headRefOid); [ "$live" = "$S" ] || { echo "HEAD MOVED: $live"; exit 1; }',
        'live=$(gh pr view $PR --json headRefOid --jq .headRefOid); : # neutered HEAD MOVED',
    ),
    # #4621: fold_ledger.py
    "fold_wrong_round": (
        "fold_ledger",
        '    if int(j.get("round", -1)) != rnd:\n        raise SystemExit(f"REFUSE: {jp} is round {j.get(\'round\')}, not {rnd}")',
        '    if False:\n        raise SystemExit(f"REFUSE: {jp} is round {j.get(\'round\')}, not {rnd}")',
    ),
    "fold_missing_nearest": (
        "fold_ledger",
        '        if got["nearest"] not in classes(led):\n            raise SystemExit(f"REFUSE: new class {c} names nearest {got[\'nearest\']!r}, which the ledger does not have")',
        '        if False:\n            raise SystemExit(f"REFUSE: new class {c} names nearest {got[\'nearest\']!r}, which the ledger does not have")',
    ),
    "fold_empty_mechanism": (
        "fold_ledger",
        '        if not got["class_mechanism"]:\n            raise SystemExit(f"REFUSE: new class {c} carries no class_mechanism")',
        '        if False:\n            raise SystemExit(f"REFUSE: new class {c} carries no class_mechanism")',
    ),
    "fold_sweep_unknown_class": (
        "fold_ledger",
        '        if cid not in classes(led):\n            raise SystemExit(f"REFUSE: {os.path.basename(sp)} sweeps class {cid!r}, which is in no class of the ledger")',
        '        if False:\n            raise SystemExit(f"REFUSE: {os.path.basename(sp)} sweeps class {cid!r}, which is in no class of the ledger")',
    ),
    "fold_missing_beyond_finding": (
        "fold_ledger",
        '            if not isinstance(it.get("beyond_finding"), bool):\n                raise SystemExit(f"REFUSE: {os.path.basename(sp)} seam {it.get(\'file\')}::{it.get(\'symbol\')} has no boolean beyond_finding")',
        '            if False:\n                raise SystemExit(f"REFUSE: {os.path.basename(sp)} seam {it.get(\'file\')}::{it.get(\'symbol\')} has no boolean beyond_finding")',
    ),
    "fold_inline_unresolved_ref": (
        "fold_ledger",
        '            if not ref.startswith("#/definitions/") or ref.split("/")[-1] not in defs:\n                raise SystemExit(f"REFUSE: {SCHEMA} has a $ref this inliner cannot follow: {ref!r}")',
        '            if not ref.startswith("#/definitions/") or ref.split("/")[-1] not in defs:\n                return node',
    ),
    "fold_class_enum_missing": (
        "fold_ledger",
        '    if not ids:\n        raise SystemExit(f"REFUSE: {SCHEMA} has no definitions.finding class_guess enum")',
        '    if not ids:\n        return []',
    ),
    "fold_class_enum_bad_char": (
        "fold_ledger",
        '    if bad:\n        raise SystemExit(f"REFUSE: class ids {bad} carry a character CLASS_GUESS would have to escape")',
        '    if False:\n        raise SystemExit(f"REFUSE: class ids {bad} carry a character CLASS_GUESS would have to escape")',
    ),
    # #4622: agy_dispatch_brief.py
    "dispatch_brief_unread_prompt": (
        "agy_dispatch_brief",
        '    if sha and prompt_md is None:\n        print(f"REFUSE: PROMPT.md at commit {sha} could not be read from {repo} (rerun with --fetch; never fire unread).", file=sys.stderr)\n        return 1',
        '    if False and sha and prompt_md is None:\n        print(f"REFUSE: PROMPT.md at commit {sha} could not be read from {repo} (rerun with --fetch; never fire unread).", file=sys.stderr)\n        return 1',
    ),
    # #4623: agy_compact_done.sh
    "compact_done_missing_corpus": (
        "agy_compact_done",
        'else\n  echo "REFUSED: $C is missing or empty."\n  fail=1\nfi',
        'else\n  :\nfi',
    ),
    "compact_done_missing_hooks": (
        "agy_compact_done",
        '  if [ -z "$PROOT" ] || [ ! -d "$PROOT/hooks" ]; then\n    echo "REFUSED: PLUGIN_ROOT/HPO_PLUGIN_ROOT hooks dir not available"\n    fail=1',
        '  if [ -z "$PROOT" ] || [ ! -d "$PROOT/hooks" ]; then\n    :',
    ),
    "compact_done_dead_daemon": (
        "agy_compact_done",
        '    d_out=$(python3 -I -c "$PY_CHECK_DAEMONS" "$PROOT/hooks" 2>&1) || {\n      echo "REFUSED: standing daemon(s) down ($d_out)"\n      fail=1\n    }',
        '    d_out=$(python3 -I -c "$PY_CHECK_DAEMONS" "$PROOT/hooks" 2>&1) || true',
    ),
    # #4624: ci_pause.py
    "ci_pause_skip_fork": (
        "ci_pause",
        '            if p["n"] in held or p["fork"]:',
        '            if p["n"] in held:',
    ),
    "ci_pause_unreadable_comments": (
        "ci_pause",
        '            if self._verdicted(p["n"]) is not False:',
        '            if self._verdicted(p["n"]) is True:',
    ),
    # #4625: ci_probe.py
    "ci_probe_push_unreadable": (
        "ci_probe",
        '        except RuntimeError as e:\n            raise Refuse(f"could not read the commits the push publishes ({e})")',
        '        except RuntimeError:\n            messages, emails = [], []',
    ),
    "ci_probe_push_failed": (
        "ci_probe",
        '        if rc:\n            raise Refuse(f"push {short}: {err[:200]}")',
        '        if False:\n            raise Refuse(f"push {short}: {err[:200]}")',
    ),
    "ci_probe_dispatch_bad_workflow": (
        "ci_probe",
        '    def do_dispatch(self, workflow: str, ref: str, inputs: dict) -> str:\n        short = probe_ref(ref)\n        self._check_workflow(workflow)',
        '    def do_dispatch(self, workflow: str, ref: str, inputs: dict) -> str:\n        short = probe_ref(ref)\n        pass',
    ),
    "ci_probe_bad_f_flag": (
        "ci_probe",
        '        if len(inputs) != len(a.f):\n            raise Refuse("-f takes k=v")',
        '        if False:\n            raise Refuse("-f takes k=v")',
    ),
    # #4626: agy_cloud_dispatch.py
    "cloud_dispatch_unknown_model": (
        "agy_cloud_dispatch",
        '    if key not in MODEL_MAP:\n        raise SystemExit(f"agy_cloud_dispatch: REFUSE unknown model tier {raw!r}; expected one of {sorted(MODEL_MAP)}")',
        '    if key not in MODEL_MAP:\n        return "flash"',
    ),
    "cloud_dispatch_reviewer_no_pr": (
        "agy_cloud_dispatch",
        '        if pr is None:\n            raise SystemExit("agy_cloud_dispatch: REFUSE reviewer requires --pr")',
        '        if False:\n            raise SystemExit("agy_cloud_dispatch: REFUSE reviewer requires --pr")',
    ),
    "cloud_dispatch_cirunner_bad_args": (
        "agy_cloud_dispatch",
        '        if pr is None or not head or len(head) != 40:\n            raise SystemExit("agy_cloud_dispatch: REFUSE ci-runner requires --pr and 40-hex --head")',
        '        if False:\n            raise SystemExit("agy_cloud_dispatch: REFUSE ci-runner requires --pr and 40-hex --head")',
    ),
    "cloud_dispatch_unknown_role": (
        "agy_cloud_dispatch",
        '    raise SystemExit(f"agy_cloud_dispatch: REFUSE unknown role {role!r}")',
        '    return []',
    ),
    "cloud_dispatch_empty_cid": (
        "agy_cloud_dispatch",
        '    if not cid:\n        raise SystemExit(f"agy_cloud_dispatch: REFUSE CreateConversation returned no conversation.id: {res}")',
        '    if False:\n        raise SystemExit(f"agy_cloud_dispatch: REFUSE CreateConversation returned no conversation.id: {res}")',
    ),
    "cloud_dispatch_no_repo_dir": (
        "agy_cloud_dispatch",
        '    raise SystemExit(f"agy_cloud_dispatch: REFUSE --repo-dir omitted and {beat_tools} missing")',
        '    return Path(".")',
    ),
    "cloud_dispatch_bad_id": (
        "agy_cloud_dispatch",
        '    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}", args.job_id):\n        raise SystemExit(f"agy_cloud_dispatch: REFUSE invalid --id {args.job_id!r}")',
        '    if False:\n        raise SystemExit(f"agy_cloud_dispatch: REFUSE invalid --id {args.job_id!r}")',
    ),
    # #4627: text_ledger.py
    "text_ledger_plant_refusal": (
        "text_ledger",
        '        rc |= 0 if refused else 1',
        '        rc |= 0',
    ),
    "text_ledger_short_row": (
        "text_ledger",
        '        if len(r) != len(HEADER):\n            malformed.append(("\\t".join(r)[:80], f"{len(r)} fields, want {len(HEADER)}")); continue',
        '        if len(r) != len(HEADER):\n            continue',
    ),
    "text_ledger_noclaim_verdict": (
        "text_ledger",
        '        elif kind == "no-claim":\n            if verdict != "-":\n                malformed.append((unit, "no-claim row with a verdict"))',
        '        elif kind == "no-claim":\n            pass',
    ),
    "text_ledger_unknown_kind": (
        "text_ledger",
        '        else:\n            malformed.append((unit, f"kind {kind!r} not claim or no-claim"))',
        '        else:\n            pass',
    ),
    # #4628: plan_audit.py
    "plan_audit_ablate": (
        "plan_audit",
        '    if (ablated := os.environ.get("ARCHSCORE_ABLATE")):\n        raise SystemExit(f"ARCHSCORE_ABLATE={ablated}: a gain that appears only without the "\n                         f"counters did not happen; unset it and re-run")',
        '    if False:\n        raise SystemExit("ablated")',
    ),
    "plan_audit_stale_fork": (
        "plan_audit",
        '        if stale and not git("rev-parse", args.fork).startswith(stale):\n            raise SystemExit(f"the plan names fork {stale}, the ledger was given {args.fork}")',
        '        if False:\n            raise SystemExit(f"the plan names fork {stale}, the ledger was given {args.fork}")',
    ),
    "plan_audit_instrument_mismatch": (
        "plan_audit",
        '        if fork["instrument"] != stamp["instrument"]:',
        '        if False:',
    ),
    # #4629: worktree_gc.sh
    "worktree_gc_class_c_unpushed": (
        "worktree_gc",
        '      if [ "$(unpushed_of "$seat_real/wt")" != 0 ]; then\n        printf \'keep  %s  unpushed\\n\' "$seat"; KEPT_N=$((KEPT_N+1)); continue\n      fi',
        '      if false; then\n        printf \'keep  %s  unpushed\\n\' "$seat"; KEPT_N=$((KEPT_N+1)); continue\n      fi',
    ),
    # #4631: scorecard.py
    "scorecard_window_cancel": (
        "scorecard",
        'WINDOW_CANCEL = 50',
        'WINDOW_CANCEL = 49',
    ),
}

FILES = sorted({rel for rel, _ in TARGETS.values()})


def modified(root=None):
    root = root or ROOT
    r = subprocess.run(["git", "status", "--porcelain", "--", *FILES],
                       cwd=root, capture_output=True, text=True)
    return r.stdout.strip()


def run_target(name, cmd, env=None):
    full_env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", **(env or {})}
    r = subprocess.run(cmd, cwd=ROOT, env=full_env, capture_output=True, text=True, timeout=300)
    out = r.stdout + r.stderr
    fails = sum(1 for l in out.splitlines() if l.lstrip().startswith(("FAIL", "not ok")))
    return name, r.returncode, fails, out


def run_plant(name, spec):
    key, old, new = spec
    rel, cmd = TARGETS[key]
    target = ROOT / rel
    orig = target.read_bytes()
    text = orig.decode("utf-8")
    if text.count(old) != 1:
        print(f"RESULT mutant={name} rc=ERR fails=0\n    anchor count={text.count(old)} in {rel}")
        return name, "ERR", 0
    def _purge_pyc():
        if rel.endswith(".py"):
            cache = target.parent / "__pycache__"
            if cache.is_dir():
                for pyc in cache.glob(f"{target.stem}.*.pyc"):
                    pyc.unlink(missing_ok=True)

    try:
        _purge_pyc()
        target.write_text(text.replace(old, new, 1), encoding="utf-8")
        _, rc, fails, out = run_target(name, cmd)
        print(f"RESULT mutant={name} rc={rc} fails={fails}")
        if rc == 0:
            for l in out.splitlines()[-4:]:
                print(f"    tail: {l[:180]}")
        return name, rc, fails
    finally:
        target.write_bytes(orig)
        _purge_pyc()
        sys.stdout.flush()


def run_null():
    bad = []
    for key, (rel, cmd) in TARGETS.items():
        name = f"NULL_{key}"
        _, rc, fails, out = run_target(name, cmd)
        print(f"RESULT mutant={name} rc={rc} fails={fails}")
        if rc != 0 or fails:
            bad.append(name)
            for l in out.splitlines()[-6:]:
                print(f"    tail: {l[:180]}")
    return 1 if bad else 0


def self_test():
    passed = failed = 0

    def ck(label, ok):
        nonlocal passed, failed
        passed += bool(ok)
        failed += not ok
        print(f"  {'ok  ' if ok else 'FAIL'} {label}")

    for name, (key, old, new) in PLANTS.items():
        rel, _ = TARGETS[key]
        src = (ROOT / rel).read_text(encoding="utf-8")
        ck(f"{name}: anchor unique in {rel}", src.count(old) == 1)
        ck(f"{name}: mutant differs", old != new)
        if rel.endswith(".py") and src.count(old) == 1:
            try:
                ast.parse(src.replace(old, new, 1))
                ok_py = True
            except SyntaxError:
                ok_py = False
            ck(f"{name}: mutated python parses", ok_py)

    # Guardrail check over the restore contract.
    held = {k: globals()[k] for k in ("ROOT", "modified", "run_target")}
    with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
        try:
            globals()["ROOT"] = Path(d)
            p = Path(d, "sample.py")
            p.write_text("x = 1\n", encoding="utf-8")
            saved = dict(TARGETS)
            saved_p = dict(PLANTS)
            TARGETS["sample"] = ("sample.py", [sys.executable, "-c", "pass"])
            PLANTS["sample_kill"] = ("sample", "x = 1", "x = 2")
            globals()["run_target"] = lambda name, cmd, env=None: (name, 1, 1, "FAIL")
            _, rc, fails = run_plant("sample_kill", PLANTS["sample_kill"])
            restored = p.read_text(encoding="utf-8") == "x = 1\n"
            ck("run_plant(): kills and restores byte-for-byte", rc == 1 and fails == 1 and restored)
            globals()["modified"] = lambda root=None: " M sample.py"
            try:
                with mock.patch.object(mutant_guard, "arm"):
                    main(["sample_kill"])
                dirty_refused = False
            except SystemExit as e:
                dirty_refused = "refusing" in str(e.code)
            ck("main(): refuses dirty target tree", dirty_refused)
        finally:
            TARGETS.pop("sample", None)
            PLANTS.pop("sample_kill", None)
            TARGETS.update(saved)
            PLANTS.update(saved_p)
            globals().update(held)

    defects = mutant_guard.defects(ast.parse(Path(__file__).read_text(encoding="utf-8")))
    ck("mutant_guard: no defects on self", not defects)
    print(f"selftest_mutants self-test: {passed + failed} checks, {failed} failed")
    return 1 if failed else 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv == ["--self-test"]:
        return self_test()
    if argv == ["--null"]:
        return run_null()
    wanted = mutant_guard.select(PLANTS, argv)
    if not wanted:
        print("usage: selftest_mutants.py [--self-test | --null | <plant>...]", file=sys.stderr)
        return 2
    dirty = modified()
    if dirty:
        raise SystemExit(f"refusing to run with modified targets:\n{dirty}")
    mutant_guard.arm([ROOT / rel for rel in FILES], root=ROOT)
    bad = []
    for name in wanted:
        _, rc, _ = run_plant(name, PLANTS[name])
        if rc == 0 or rc == "ERR":
            bad.append(name)
    print(f"SUMMARY: {len(wanted) - len(bad)}/{len(wanted)} killed; survivors/err={bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())

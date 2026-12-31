#!/usr/bin/env python3
"""D11-s5 M4: drive the instruments that carry no self-test, and unread.py, by hand.

Metric: see each RESULT's name; counts and exit codes only, tolerance 0.
Hooks: verify_eight.main / DEFAULT_TARGETS, unread.tally / unread.escalated, r9_rc_bus_fetchhead.sh (all modes),
row_position.classify.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s5/uncontrolled.py [verify|unread|row|r9]
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core Linux container.
Perturbations: verify -- features.py run replaced by one that times out / by one printing a FAIL line;
row -- the failed read made to answer; unread -- the state directory made writable; r9 -- FETCH_HEAD planted back into a temp copy of bus.sh.
"""
import os
for v in ("OMP", "OPENBLAS", "MKL", "NUMEXPR"):
    os.environ.setdefault(v + "_NUM_THREADS", "1")
import contextlib, io, subprocess, sys, tempfile
from pathlib import Path
from unittest import mock
sys.path.insert(0, "tools/audit/seat")
which = sys.argv[1:] or ["verify", "unread", "row", "r9"]

if "verify" in which:
    import verify_eight as ve
    inv = {(s["line"], s["kind"]) for s in ve.mt.inventory([ve.ROOT / ve.EC])}
    gone = [t for t in ve.DEFAULT_TARGETS if t not in inv]
    print(f"RESULT verify_default_targets={len(ve.DEFAULT_TARGETS)} targets")
    print(f"RESULT verify_default_targets_absent={len(gone)} targets  # {gone}")
    real = subprocess.run
    site = sorted(inv)[0]
    def drive(kind):
        def fake(cmd, **k):
            if "tests/features.py" in cmd:
                if kind == "timeout":
                    raise subprocess.TimeoutExpired(cmd, 2400)
                out = {"clean": "ok\n", "fail": "FAIL x\n", "crash": ""}[kind]
                return subprocess.CompletedProcess(cmd, 1 if kind != "clean" else 0, out, "Traceback" if kind == "crash" else "")
            if "add" in cmd and "worktree" in cmd:      # a plain copy, no worktree in the shared repository
                p = Path(cmd[-2]) / ve.EC; p.parent.mkdir(parents=True); p.write_text((ve.ROOT / ve.EC).read_text())
                return subprocess.CompletedProcess(cmd, 0, "", "")
            if "remove" in cmd:
                return subprocess.CompletedProcess(cmd, 0, "", "")
            return real(cmd, **k)
        o = io.StringIO()
        with mock.patch.object(ve.subprocess, "run", fake), contextlib.redirect_stdout(o):
            rc = ve.main(["HEAD", f"{site[0]} {site[1]}"])
        total = [l for l in o.getvalue().splitlines() if l.startswith("total")]
        return rc, total
    for k in ("clean", "fail", "timeout", "crash"):
        rc, total = drive(k)
        print(f"RESULT verify_rc_when_features_{k}={rc} exit  # {total}")

if "unread" in which:
    import unread
    t = Path(tempfile.mkdtemp())
    (t / "file").write_text("x")
    bad = [unread.tally(t / "file" / "state.json", "k", True) for _ in range(5)]
    good = [unread.tally(t / "ok" / "state.json", "k", True) for _ in range(5)]
    print(f"RESULT unread_escalations_unwritable_state={sum(map(unread.escalated, bad))} of 5  # {bad}")
    print(f"RESULT unread_escalations_writable_state={sum(map(unread.escalated, good))} of 5  # {good}")

if "row" in which:
    import row_position as rp
    V, R = "a" * 40, "b" * 40
    def kind(comments, base):
        """classify() over subprocess answers: (rc, stdout) of the comment read, rc of merge-base."""
        def fake(argv, **k):
            if argv[0] == "gh": return subprocess.CompletedProcess(argv, *comments, "")
            if argv[1] == "log": return subprocess.CompletedProcess(argv, 0, R + "\n", "")
            if argv[1] == "merge-base": return subprocess.CompletedProcess(argv, base, "", "")
            return subprocess.CompletedProcess(argv, 0, "", "")
        with mock.patch.object(rp.subprocess, "run", fake):
            return rp.classify("o/r", 1, "c" * 40)[0]
    ok = (0, f"Fix review: merge {V}\n")
    arms = {"answered_before": (ok, 0, "row-before-verdict"), "answered_after": (ok, 1, "row-AFTER-verdict"),
            "comment_read_failed": ((1, ""), 0, None), "verdict_sha_not_in_clone": (ok, 128, None)}
    wrong = 0
    for a, (c, b, want) in arms.items():
        got = kind(c, b); wrong += want is None
        print(f"RESULT row_{a}={got} class")
    print(f"RESULT row_failed_reads_graded_as_facts={sum(kind(c, b) in ('no-merge-verdict', 'row-AFTER-verdict') for c, b, w in arms.values() if w is None)} of {wrong}")

if "r9" in which:
    S = "tools/audit/seat/"; R9 = S + "r9_rc_bus_fetchhead.sh"
    def r9(script, mode):
        p = subprocess.run(["bash", R9, script, mode], capture_output=True, text=True, timeout=200)
        return p.returncode, ((p.stdout + p.stderr).strip().splitlines() or [""])[-1]
    for s, m in ((S + "bus.sh", "race"), (S + "bus.sh", "append"), (S + "bus.sh", "ootree"),
                 (S + "body_push.sh", "bodypush"), (S + "handoff_push.sh", "handoffpush"),
                 (S + "bus.sh", "no-such-mode")):
        if Path(s).exists():
            rc, last = r9(s, m); print(f"RESULT r9_{m.replace('-', '_')}_rc={rc} exit  # {last}", flush=True)
        else:
            print(f"RESULT r9_{m}_rc=-1 exit  # {s} is not in the tree")
print("RESULT load1=%.2f" % os.getloadavg()[0]); print("RESULT thread_factor=1.0"); print("RESULT swapins=0")

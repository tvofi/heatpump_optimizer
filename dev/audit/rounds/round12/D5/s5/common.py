"""Shared pieces of the D5-s5 ledger: the 18 files, their units, and the check registry.

A check module `checks/<part>.py` fills ROWS through `row(uid, fn, criterion=...)`: `fn()` drives the production
code and returns (ok, result text); the row's verdict is computed from it at run time, never typed in.
"""
import hashlib, os, sys
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(k, "1")
from pathlib import Path

ROOT = Path.cwd()
CLASSES = ROOT / "tools/audit/classes"
SEAT = ROOT / "tools/audit/seat"
for p in (ROOT / "tools/audit", CLASSES, SEAT, ROOT / "tools/pr"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import text_ledger  # noqa: E402

FILES = [f"tools/audit/classes/{n}.py" for n in (
    "n_dropped_refresh n_finally_return n_leaf_imports_solver n_mode_coupled_write n_silent_zero n_solve_recompute "
    "n_stale_step_actuation n_staleness n_step_grid n_swallowed_failure n_uncleared_issue p11_write_record "
    "p1_nonfinite_input p2_fact_twice ratchet").split()] + [
    "tools/audit/seat/bus.sh", "tools/audit/seat/mutant_run.py", "tools/audit/seat/nightly_ha_local.sh"]
UNITS = text_ledger.enumerate_units(ROOT, FILES, "D5")
ROWS = {}


def text(path):
    return (ROOT / path).read_text(encoding="utf-8")


def row(uid, fn, what, truth="", criterion="C1"):
    """One claim row. `what` names the executed check; `truth` is what the code does when the check says false."""
    assert uid not in ROWS, uid
    ROWS[uid] = ("claim", fn, what, truth, criterion)


def noclaim(uid, why):
    """A unit asserting nothing checkable (a section banner, a lint directive)."""
    assert uid not in ROWS, uid
    ROWS[uid] = ("no-claim", None, why, "", "-")

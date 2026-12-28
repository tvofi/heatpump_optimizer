#!/usr/bin/env python3
"""The runner's speed, measured by fixed work: the unit critical_path_minutes
is priced in (R10-HOTFIX-CI-CRITPATH-4).

    python3 tests/host_probe.py            # the probe (CI: a step of its own)

Hosted runners differ ~2x on the same work (`tests / fast (3.14)` read
1008..2094 s over 60 push runs on one tree), so a job's wall reads which host
it drew. This script does the same pure-Python work on every host and checks
its own checksum, so its duration is the host's speed and nothing else. CI
runs it as a step named PROBE_STEP in each heavy `tests / *` job, after
actions/setup-python, so under the job's own matrix interpreter -- the
`(python X.Y)` the step's name carries, which selects PROBE_REFERENCE_S's
per-interpreter value -- and tests/ci_ratchet.py reads that step's duration
off the jobs API to price the job's work in reference-host seconds
(reference_work).

The work never changes: a change to ROUNDS or to work() changes the unit
every recorded critical_path_minutes is in, so CHECKSUM refuses it on
every CI run and tests/entities.py pins one round of it; a deliberate change
re-derives PROBE_REFERENCE_S on the fleet (tools/audit/seat/probe_bridge.py,
a new fleet.json) and re-records the budget in the same pull request.
"""
from __future__ import annotations

import argparse
import math
import os
import sys
import time
from collections.abc import Mapping
from pathlib import Path

ROUNDS = 1600
CHECKSUM = 173938904679337691
ENV_PROBE_S = "HPO_PROBE_S"
DEFAULT_MAX_SPEED_FACTOR = 2.5


def work(rounds: int = ROUNDS) -> int:
    """Interpreter-bound work in the test suite's own shape: integer and float
    arithmetic, dict and list churn, string formatting. Deterministic."""
    acc = 0
    for r in range(rounds):
        table: dict[int, float] = {}
        seq: list[int] = []
        x = 0x9E3779B9 + r
        for i in range(60_000):
            x = (x * 1103515245 + 12345) & 0x7FFFFFFF
            k = x % 4093
            table[k] = table.get(k, 0.0) * 0.5 + (x & 0xFFFF) / 65536.0
            if i % 7 == 0:
                seq.append(k)
        seq.sort()
        s = ",".join(f"{v:.3f}" for v in list(table.values())[:400])
        acc = (acc * 1_000_003 + len(s) + sum(seq[::97]) + int(sum(table.values()) * 1000)) % (1 << 61)
    return acc


def _probe_reference_s() -> dict[str, float]:
    """Reuse tests/ci_ratchet.py's PROBE_REFERENCE_S without creating a cycle."""
    here = str(Path(__file__).resolve().parent)
    if here not in sys.path:
        sys.path.insert(0, here)
    from ci_ratchet import PROBE_REFERENCE_S
    return dict(PROBE_REFERENCE_S)


def env_probe_s(env: Mapping[str, str] | None = None) -> float | None:
    """Parse HPO_PROBE_S from env as a positive finite float, or None."""
    raw = (os.environ if env is None else env).get(ENV_PROBE_S, "").strip()
    if not raw:
        return None
    try:
        val = float(raw)
    except ValueError:
        return None
    return val if math.isfinite(val) and val > 0.0 else None


def runner_speed_factor(
    probe_s: float | None,
    py_version: str | None = None,
    reference_s: Mapping[str, float] | None = None,
    *,
    min_factor: float = 1.0,
    max_factor: float = DEFAULT_MAX_SPEED_FACTOR,
) -> float:
    """Scale factor probe_s / PROBE_REFERENCE_S[py], clamped to [min_factor, max_factor].

    Returns 1.0 when probe_s or the interpreter reference is absent or invalid.
    """
    if probe_s is None or not math.isfinite(probe_s) or probe_s <= 0.0:
        return 1.0
    refs = _probe_reference_s() if reference_s is None else reference_s
    py = py_version or f"{sys.version_info.major}.{sys.version_info.minor}"
    ref = refs.get(py)
    if ref is None or not math.isfinite(ref) or ref <= 0.0:
        return 1.0
    return min(max(probe_s / ref, min_factor), max_factor)


def scaled_deadline_minutes(
    probe_s: float | None,
    base_minutes: float,
    ceiling_minutes: float,
    *,
    fallback_minutes: float | None = None,
    py_version: str | None = None,
    reference_s: Mapping[str, float] | None = None,
) -> int:
    """Calibrate an active step deadline from probe_s, clamped to [base, ceiling].

    When probe_s is missing or invalid, returns fallback_minutes (or ceiling_minutes)
    clamped to ceiling_minutes.
    """
    if ceiling_minutes <= 0 or base_minutes <= 0:
        raise ValueError("base_minutes and ceiling_minutes must be positive")
    ceiling = float(ceiling_minutes)
    base = min(float(base_minutes), ceiling)
    if probe_s is None or not math.isfinite(probe_s) or probe_s <= 0.0:
        fb = ceiling if fallback_minutes is None else float(fallback_minutes)
        return max(1, int(round(min(fb, ceiling))))
    factor = runner_speed_factor(
        probe_s,
        py_version=py_version,
        reference_s=reference_s,
        min_factor=1.0,
        max_factor=ceiling / base,
    )
    return max(1, int(round(min(max(base * factor, base), ceiling))))


def record_probe_env(probe_s: float, env: Mapping[str, str] | None = None) -> None:
    """Append HPO_PROBE_S to GITHUB_ENV when running inside GitHub Actions."""
    gh_env = (os.environ if env is None else env).get("GITHUB_ENV", "").strip()
    if not gh_env:
        return
    with open(gh_env, "a", encoding="utf-8") as fh:
        fh.write(f"{ENV_PROBE_S}={probe_s:.3f}\n")


def _self_test() -> int:
    import tempfile

    fails = 0

    def ck(label: str, ok: bool, detail: str = "") -> None:
        nonlocal fails
        fails += not ok
        print(("  ok   " if ok else "  FAIL ") + label + (f" ({detail})" if detail else ""))

    refs = _probe_reference_s()
    ck("reuses PROBE_REFERENCE_S for 3.13 and 3.14",
       refs.get("3.13") == 22.12 and refs.get("3.14") == 22.40, f"{refs}")
    ck("work(1) matches recorded checksum", work(1) == 4288780)
    ck("null: missing/invalid probe_s returns factor 1.0",
       runner_speed_factor(None, "3.13", refs) == 1.0
       and runner_speed_factor(0.0, "3.13", refs) == 1.0
       and runner_speed_factor(float("nan"), "3.13", refs) == 1.0
       and runner_speed_factor(40.0, "9.99", refs) == 1.0)
    ck("fast runner (20s, 22.12s, 25s) stays tight (60..68m)",
       scaled_deadline_minutes(20.0, 60, 130, fallback_minutes=90, py_version="3.13", reference_s=refs) == 60
       and scaled_deadline_minutes(22.12, 60, 130, fallback_minutes=90, py_version="3.13", reference_s=refs) == 60
       and scaled_deadline_minutes(25.0, 60, 130, fallback_minutes=90, py_version="3.13", reference_s=refs) == 68)
    ck("30s runner lands near 81m, slow EPYC 40-45s scales to 108-122m, 50s caps at 130m",
       scaled_deadline_minutes(30.0, 60, 130, fallback_minutes=90, py_version="3.13", reference_s=refs) == 81
       and scaled_deadline_minutes(40.0, 60, 130, fallback_minutes=90, py_version="3.13", reference_s=refs) == 108
       and scaled_deadline_minutes(45.0, 60, 130, fallback_minutes=90, py_version="3.13", reference_s=refs) == 122
       and scaled_deadline_minutes(50.0, 60, 130, fallback_minutes=90, py_version="3.13", reference_s=refs) == 130)
    ck("unprobed falls back to fallback_minutes",
       scaled_deadline_minutes(None, 60, 130, fallback_minutes=90, py_version="3.13", reference_s=refs) == 90)
    ck("py 3.14 uses its own reference (22.40)",
       scaled_deadline_minutes(44.80, 60, 130, fallback_minutes=90, py_version="3.14", reference_s=refs) == 120)
    ck("env_probe_s rejects blank/invalid/non-positive values",
       env_probe_s({}) is None
       and env_probe_s({ENV_PROBE_S: "bad"}) is None
       and env_probe_s({ENV_PROBE_S: "-5"}) is None
       and env_probe_s({ENV_PROBE_S: "nan"}) is None
       and env_probe_s({ENV_PROBE_S: "41.25"}) == 41.25)
    with tempfile.NamedTemporaryFile("w+", encoding="utf-8") as tf:
        record_probe_env(33.456, {"GITHUB_ENV": tf.name})
        tf.seek(0)
        ck("record_probe_env appends HPO_PROBE_S to GITHUB_ENV",
           tf.read() == "HPO_PROBE_S=33.456\n")
    print("HOST PROBE SELF-TEST " + ("FAILED" if fails else "PASSED"))
    return 1 if fails else 0


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else list(argv)
    if args == ["--self-test"]:
        return _self_test()
    if args and args[0] == "--deadline-minutes":
        parser = argparse.ArgumentParser(prog="host_probe.py --deadline-minutes")
        parser.add_argument("--base", type=float, required=True)
        parser.add_argument("--ceiling", type=float, required=True)
        parser.add_argument("--fallback", type=float, default=None)
        parser.add_argument("--probe-s", type=float, default=None)
        parser.add_argument("--py", default=None)
        ns = parser.parse_args(args[1:])
        probe = env_probe_s() if ns.probe_s is None else ns.probe_s
        print(scaled_deadline_minutes(
            probe, ns.base, ns.ceiling, fallback_minutes=ns.fallback, py_version=ns.py,
        ))
        return 0
    if args:
        print("usage: host_probe.py [--self-test | --deadline-minutes ...]", file=sys.stderr)
        return 2
    t0 = time.perf_counter()
    got = work()
    dt = time.perf_counter() - t0
    if got != CHECKSUM:
        print(f"host_probe: checksum {got} is not the recorded {CHECKSUM}: the "
              "probe's work changed, so its duration is no longer the unit "
              "critical_path_minutes is recorded in (refusing)", file=sys.stderr)
        return 1
    record_probe_env(dt)
    print(f"host_probe: {dt:.3f} s for the fixed work (checksum {got})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

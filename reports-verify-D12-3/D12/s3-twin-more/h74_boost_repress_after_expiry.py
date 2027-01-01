#!/usr/bin/env python3
"""D12-s3-74: BoostState.set drops settling tail on re-press after expiry without expire().

Metric: accumulated space_boosted seconds and settling tail presence after a
15-minute space boost expires and a second space boost is pressed before expire() runs;
plus post-expiry idle-time inflation in _set_blocked.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3-twin/h74_boost_repress_after_expiry.py
Expected: baseline drops first boost (lost_first_boost=1, space_boosted_s=0);
perturbation preserves it (lost_first_boost=0, space_boosted_s=900).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 shared VM (count/duration metric is contention-immune).
"""
from __future__ import annotations

import os

for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

import resource
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[6]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from custom_components.heatpump_optimizer import boost

T0 = datetime(2026, 1, 10, 10, 0, tzinfo=timezone.utc)


def _run_repress(*, call_expire_between: bool) -> dict[str, object]:
    st = boost.BoostState()
    st.set(boost.CHANNEL_SPACE, True, T0, duration=timedelta(minutes=15))
    t_repress = T0 + timedelta(minutes=20)
    if call_expire_between:
        st.expire(t_repress)
    st.set(boost.CHANNEL_SPACE, True, t_repress, duration=timedelta(minutes=15))
    boosted_s = 0.0 if st.space_boosted is None else st.space_boosted.total_seconds()
    return {
        "call_expire_between": call_expire_between,
        "space_boosted_s": boosted_s,
        "settle_until": None if st.space_settle_until is None else st.space_settle_until.isoformat(),
        "lost_first_boost": boosted_s == 0.0 and st.space_settle_until is None,
    }


def _run_block_repress() -> dict[str, object]:
    st = boost.BoostState()
    st.set(boost.CHANNEL_SPACE, True, T0, block=True, duration=timedelta(minutes=15))
    t_repress = T0 + timedelta(minutes=45)
    st.set(boost.CHANNEL_SPACE, True, t_repress, block=True, duration=timedelta(minutes=15))
    boosted_s = 0.0 if st.space_boosted is None else st.space_boosted.total_seconds()
    return {
        "block_boosted_s": boosted_s,
        "block_idle_inflated_s": max(0.0, boosted_s - 900.0),
    }


def _patched_set(orig):
    def _wrapper(self, channel, active, now, *, block=False, duration=boost._BOOST_WINDOW, extend=None):
        self.expire(now)
        return orig(self, channel, active, now, block=block, duration=duration, extend=extend)

    return _wrapper


def main() -> int:
    t0 = time.perf_counter()
    c0 = time.process_time()
    th0 = time.thread_time()
    ru0 = resource.getrusage(resource.RUSAGE_SELF)
    with tempfile.TemporaryDirectory() as tmp:
        os.environ["TMPDIR"] = tmp
        null_ctrl = _run_repress(call_expire_between=True)
        base = _run_repress(call_expire_between=False)
        base_blk = _run_block_repress()
        orig = boost.BoostState.set
        with mock.patch.object(boost.BoostState, "set", _patched_set(orig)):
            pert = _run_repress(call_expire_between=False)
            pert_blk = _run_block_repress()
    elapsed = time.perf_counter() - t0
    cpu = time.process_time() - c0
    tcpu = max(time.thread_time() - th0, 1e-9)
    ru1 = resource.getrusage(resource.RUSAGE_SELF)
    load1 = os.getloadavg()[0]
    swapins = ru1.ru_majflt - ru0.ru_majflt

    print(f"NULL_CONTROL {null_ctrl}")
    print(f"BASELINE {base} {base_blk}")
    print(f"PERTURBED {pert} {pert_blk}")
    print("RESULT instrumented_symbol=boost.BoostState.set symbol")
    print(f"RESULT baseline_lost_first_boost={int(base['lost_first_boost'])} flag")
    print(f"RESULT baseline_space_boosted_s={base['space_boosted_s']:.0f} s")
    print(f"RESULT baseline_block_idle_inflated_s={base_blk['block_idle_inflated_s']:.0f} s")
    print(f"RESULT perturbed_lost_first_boost={int(pert['lost_first_boost'])} flag")
    print(f"RESULT perturbed_space_boosted_s={pert['space_boosted_s']:.0f} s")
    print(f"RESULT perturbed_block_idle_inflated_s={pert_blk['block_idle_inflated_s']:.0f} s")
    print(f"RESULT null_control_space_boosted_s={null_ctrl['space_boosted_s']:.0f} s")
    print(f"RESULT thread_factor={cpu / tcpu:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    print(f"RESULT elapsed_s={elapsed:.3f} s")
    assert null_ctrl["space_boosted_s"] == 900.0 and not null_ctrl["lost_first_boost"]
    assert base["lost_first_boost"] is True and pert["lost_first_boost"] is False
    assert base_blk["block_idle_inflated_s"] == 1800.0 and pert_blk["block_idle_inflated_s"] == 0.0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

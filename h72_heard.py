#!/usr/bin/env python3
"""D12-s3-72: _fold_dhw_step misses UNSEEN excursion on delayed counter tick.

Metric: whether a counter-metered span containing an observed UNSEEN mode
excursion whose heat counter increments on the following HEAT cycle is
admitted to the house learner (space_kw != None, house=True, refusal=None).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3-twin/h72_unseen_delayed_counter.py
Expected: baseline admits delayed span (admitted=1, space_kw=2.0, house_calls=1);
perturbation refuses it (admitted=0, refusal=blended_duty, house_calls=0).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 shared VM (count/value metric is contention-immune).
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

import asyncio
import resource
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path(os.getcwd())
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from custom_components.heatpump_optimizer import heat_energy, pump_mode, thermal_learning

T0 = datetime(2026, 1, 10, 12, 0, tzinfo=timezone.utc)


def _sig(mode_key: str, changed_at: datetime) -> SimpleNamespace:
    return SimpleNamespace(
        mode=pump_mode.MODES[mode_key],
        mode_live=True,
        mode_changed_at=changed_at,
        duty=None,
        duty_since=None,
    )


def _heat(val: float) -> SimpleNamespace:
    return SimpleNamespace(entity_id="sensor.hp_heat_kwh", ok=True, value=val)


def _params() -> SimpleNamespace:
    return SimpleNamespace(
        max_electrical_power=4.0,
        cop_nominal_floored=3.5,
        dhw_store=SimpleNamespace(capacity_kwh_per_c=0.25),
    )


def _run_span(*, same_cycle_tick: bool) -> dict[str, object]:
    m = heat_energy.HeatEnergyMeter()
    params = _params()
    bounds = (0.25, 1.5)
    t1 = T0 + timedelta(minutes=30)
    t2 = T0 + timedelta(minutes=60)

    # Opening read at T0 in HEAT mode
    m.observe_cycle(T0, _sig(pump_mode.MODE_HEAT, T0), _heat(10.0), 100.0, 30.0, bounds, params, sees_dhw=True)
    m.settle({"house": True, "lower": True, "cop": True}, (1.0, 0.0), ("s0", T0))

    if os.environ.get("HEARD"):  # the same two changes of the mode entity, as pump_signals.watch_plant hands them on
        from custom_components.heatpump_optimizer.pump_signals import observed_duty_of
        for minute, key in ((10, pump_mode.MODE_DHW), (25, pump_mode.MODE_HEAT)):
            at = T0 + timedelta(minutes=minute)
            m.dwell.hear(at, observed_duty_of(key, True), at)
    # Cycle 1 (T0 -> t1): pump left HEAT and returned to HEAT at T0+25m (UNSEEN excursion).
    m.observe_cycle(
        t1,
        _sig(pump_mode.MODE_HEAT, T0 + timedelta(minutes=25)),
        _heat(12.0 if same_cycle_tick else 10.0),
        100.5 if same_cycle_tick else 100.0,
        30.0,
        bounds,
        params,
        sees_dhw=True,
    )
    m.settle({"house": True, "lower": True, "cop": True}, (1.0, 0.0), ("s1", t1))

    # Cycle 2 (t1 -> t2): pure HEAT; counter reports the 2.0 kWh step here when delayed.
    m.observe_cycle(t2, _sig(pump_mode.MODE_HEAT, T0 + timedelta(minutes=25)), _heat(12.0), 101.0, 30.0, bounds, params, sees_dhw=True)

    # Drive real ThermalLearning._async_learn_span with minimal ports stub
    house_calls: list[tuple[object, float | None]] = []
    captured_closes: list[heat_energy.SpanClose] = []
    learner = object.__new__(thermal_learning.ThermalLearning)
    learner._meter = m
    learner._last_house_sample = "s0"
    learner._last_house_sample_time = T0
    learner.measured_cop = SimpleNamespace(refusal=None)
    learner.flow_bias = SimpleNamespace(span_cop=None)
    learner._ports = SimpleNamespace(
        params=lambda: params,
        state=lambda: SimpleNamespace(outdoor_temperature=0.0),
        commanded_split=lambda: (1.0, 0.0),
        model=lambda: SimpleNamespace(compute_cop=lambda _t: 3.5),
        freezes=lambda: SimpleNamespace(note_freeze=lambda *a, **k: None),
        measured_power=lambda: 1.0,
        draw=lambda: None,
    )

    async def _cap_house(interval, space_kw):
        house_calls.append((interval, space_kw))

    async def _cap_splits(_interval, _space_kw):
        return None

    learner._async_learn_house = _cap_house
    learner._async_learn_splits = _cap_splits
    learner._fold_cop_evidence = lambda *a, **k: None
    learner._cop_reference = lambda r: r

    orig_close = heat_energy.close_span

    def _spy_close(*args, **kwargs):
        out = orig_close(*args, **kwargs)
        captured_closes.append(out)
        return out

    with mock.patch.object(heat_energy, "close_span", _spy_close):
        asyncio.run(learner._async_learn_span({"house": True, "lower": True, "cop": True}))
    close = captured_closes[0]
    return {
        "same_cycle_tick": same_cycle_tick,
        "span_unseen": None if m.closed is None else m.closed.unseen,
        "span_dhw_kwh": None if m.closed is None else m.closed.dhw_kwh,
        "span_dhw_seen": None if m.closed is None else m.closed.dhw_seen,
        "space_kw": close.space_kw,
        "refusal": close.refusal,
        "house": close.house,
        "house_calls": len(house_calls),
    }


def _patched_fold(orig):
    def _wrapper(self, heat_kwh, at, open_span):
        last, last_at = self.heat.last, self.heat.last_at
        if heat_kwh is not None and last is not None and last_at is not None and open_span:
            if self.dwell.shares(last_at, at) is None:
                self._dhw_kwh = None
                self._unseen |= self.dwell.unseen_within(last_at, at)
                return
        return orig(self, heat_kwh, at, open_span)

    return _wrapper


def main() -> int:
    t0 = time.perf_counter()
    c0 = time.process_time()
    th0 = time.thread_time()
    ru0 = resource.getrusage(resource.RUSAGE_SELF)
    with tempfile.TemporaryDirectory() as tmp:
        os.environ["TMPDIR"] = tmp
        null_ctrl = _run_span(same_cycle_tick=True)
        base = _run_span(same_cycle_tick=False)
        orig = heat_energy.HeatEnergyMeter._fold_dhw_step
        with mock.patch.object(heat_energy.HeatEnergyMeter, "_fold_dhw_step", _patched_fold(orig)):
            pert = _run_span(same_cycle_tick=False)
    elapsed = time.perf_counter() - t0
    cpu = time.process_time() - c0
    tcpu = max(time.thread_time() - th0, 1e-9)
    ru1 = resource.getrusage(resource.RUSAGE_SELF)
    load1 = os.getloadavg()[0]
    swapins = ru1.ru_majflt - ru0.ru_majflt

    print(f"NULL_CONTROL {null_ctrl}")
    print(f"BASELINE {base}")
    print(f"PERTURBED {pert}")
    print("RESULT instrumented_symbol=heat_energy.HeatEnergyMeter._fold_dhw_step symbol")
    print(f"RESULT baseline_admitted={int(bool(base['house']))} flag")
    print(f"RESULT baseline_space_kw={base['space_kw']} kw")
    print(f"RESULT baseline_house_calls={base['house_calls']} count")
    print(f"RESULT perturbed_admitted={int(bool(pert['house']))} flag")
    print(f"RESULT perturbed_refusal={pert['refusal']} token")
    print(f"RESULT null_control_refusal={null_ctrl['refusal']} token")
    print(f"RESULT thread_factor={cpu / tcpu:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    print(f"RESULT elapsed_s={elapsed:.3f} s")
    assert null_ctrl["refusal"] == "blended_duty" and null_ctrl["house_calls"] == 0
    assert base["house"] is True and base["space_kw"] == 2.0 and base["house_calls"] == 1
    assert pert["house"] is False and pert["refusal"] == "blended_duty" and pert["house_calls"] == 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

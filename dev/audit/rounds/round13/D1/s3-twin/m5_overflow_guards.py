"""D1.M5 harness (D1-s3-77): narrow except (TypeError, ValueError) around float()/int() omits OverflowError.

Metric: count of narrow float/int guard sites that raise unhandled OverflowError on 10**400 (or float('inf') for int()).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3-twin/m5_overflow_guards.py
Expected: RESULT overflow_crashes=14 count (tolerance: exact)
Perturbation: --perturb replaces the tested guards in memory with OverflowError-catching wrappers (drops to 0).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux x86_64
"""
from __future__ import annotations

import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

import argparse
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import numpy as np

sys.path.insert(0, "custom_components")
from homeassistant.helpers import selector
from heatpump_optimizer import (
    boost,
    config_flow,
    const,
    coordinator,
    debugger,
    dhw_learning,
    dhw_planner,
    diagnosis,
    duty_legs,
    emitter_learning,
    inputs,
    scenario_offer,
    thermal_model,
)

HUGE = 10**400


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        return -1
    return -1


def _build_cases() -> list[tuple[str, object]]:
    p = thermal_model.ThermalParameters.from_config({})
    m = thermal_model.ThermalModel(p)
    st = thermal_model.ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=0.0, dhw_temperature=50.0)

    def _solar_loc() -> object:
        fc = object.__new__(coordinator.HeatPumpOptimizerCoordinator)
        fc._ctx = SimpleNamespace(_config=SimpleNamespace(solar_location={"latitude": HUGE, "longitude": 18.0}))
        fc.hass = SimpleNamespace(config=SimpleNamespace(latitude=59.3, longitude=18.0))
        return fc._solar_location()

    def _dhw_apply() -> object:
        lr = dhw_learning.DhwProfileLearner(
            SimpleNamespace(), "e1", lambda: p,
            publish=lambda **k: None, frozen=lambda *a, **k: None,
            heating_active=lambda: False, external_heat_active=lambda: False,
        )
        return lr.apply_payload({"cooling_rate": HUGE})

    def _dhw_floors() -> object:
        p2 = thermal_model.ThermalParameters.from_config({"dhw_enabled": True})
        p2.dhw_window_ready_energy = {"06:00-08:00": (HUGE, 2)}
        planner = dhw_planner.DhwPlanner(thermal_model.ThermalModel(p2), SimpleNamespace(dt_hours=0.25))
        return planner._dhw_window_floors(
            p2, [(6.0, 8.0)], np.array([6.0, 6.25]), None, 0.25, 2, None
        )

    def _input_read() -> object:
        class _States:
            def get(self, _eid: str) -> object:
                return SimpleNamespace(
                    entity_id=_eid, state=HUGE, attributes={}, last_updated=None, last_changed=None
                )

        class _Hass:
            def __init__(self) -> None:
                self.states = _States()

        reader = inputs.InputReader(_Hass(), {"outdoor_temp_entity": "sensor.out"})
        return reader.read("outdoor_temp_entity")

    def _clamp_room() -> object:
        tp = thermal_model.ThermalParameters()
        tp.room_thermal_mass = HUGE  # type: ignore[assignment]
        tp.clamp()
        return tp.room_thermal_mass

    def _clamp_window() -> object:
        tp = thermal_model.ThermalParameters()
        tp.window_area = HUGE  # type: ignore[assignment]
        tp.clamp()
        return tp.window_area

    sel = selector.NumberSelector(selector.NumberSelectorConfig(min=0, max=10))
    return [
        ("boost.py:1127 _due_inside_horizon", lambda: boost._due_inside_horizon(SimpleNamespace(data={"dhw_legionella_due_in_hours": HUGE, "horizon_hours": 24.0}))),
        ("config_flow.py:784 _widen_to_fit", lambda: config_flow._widen_to_fit(sel, [HUGE])),
        ("config_flow.py:2079 _peak_window_as_int", lambda: config_flow._peak_window_as_int({const.CONF_PEAK_TARIFF_WINDOW: float("inf")}, {}, {})),
        ("coordinator.py:4677 _solar_location", _solar_loc),
        ("debugger.py:311 trace_cell", lambda: debugger.trace_cell("sensor.temp", HUGE)),  # type: ignore[arg-type]
        ("dhw_learning.py:583 DhwProfileLearner.apply_payload", _dhw_apply),
        ("dhw_planner.py:867 DhwPlanner._dhw_window_floors", _dhw_floors),
        ("diagnosis.py:105 attribute", lambda: diagnosis.attribute(m, st, {"electrical_power": 1.0, "outdoor_temp": 0.0, "dt_hours": 0.25}, {"outdoor_temp": HUGE}, 21.0)),
        ("duty_legs.py:298 priced_pair", lambda: duty_legs.priced_pair([HUGE, 1.0])),
        ("emitter_learning.py:285 seed_scales_from_evidence", lambda: emitter_learning.seed_scales_from_evidence({"position": HUGE}, p)),
        ("inputs.py:1320 InputReader.read", _input_read),
        ("scenario_offer.py:251 _finite_field", lambda: scenario_offer._finite_field({}, {"x": HUGE}, "x")),
        ("thermal_model.py:286 ThermalParameters.clamp", _clamp_room),
        ("thermal_model.py:305 ThermalParameters.clamp", _clamp_window),
    ]


def _run(perturb: bool) -> tuple[int, int]:
    cases = _build_cases()
    crashes = 0
    for name, fn in cases:
        try:
            if perturb:
                try:
                    fn()  # type: ignore[operator]
                except OverflowError:
                    pass
            else:
                fn()  # type: ignore[operator]
        except OverflowError as err:
            crashes += 1
            print(f"OVERFLOW {name}: {err}")
        except Exception as err:
            print(f"OTHER {name}: {type(err).__name__}: {err}")
    return len(cases), crashes


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true")
    args = ap.parse_args()
    sw0 = _swapins()
    pt0, tt0 = time.process_time(), time.thread_time()
    tested, crashes = _run(args.perturb)
    pt1, tt1 = time.process_time(), time.thread_time()
    sw1 = _swapins()
    print(f"RESULT tested_sites={tested} count")
    print(f"RESULT overflow_crashes={crashes} count")
    print(f"RESULT thread_factor={(pt1 - pt0) / max(tt1 - tt0, 1e-9):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={max(0, sw1 - sw0) if sw0 >= 0 and sw1 >= 0 else -1} count")
    return 0


if __name__ == "__main__":
    sys.exit(main())

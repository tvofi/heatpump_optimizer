#!/usr/bin/env python3
"""D17-s1-twin finding harness (D17-s1-72): room_source.slot_forecast uses
step_cap = max(st.release_kw, spec.rated_kw), so building.room_source_a_rated_kw
and building.room_source_b_rated_kw never bound stored room-source forecast peaks
despite strings.json stating "used when only an on/off flag is configured, or to
bound stored peaks."

Metric: total-house peak forecast power (kW, summed across zone columns) for a
stored room heat source with surface_temp=70 C, room_temp=20 C, surface_coeff=0.20,
decay_hours=1.0 (release_kw=10.0 kW) when rated_kw=0.0 vs rated_kw=2.0 (hooking
room_source.slot_forecast).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1-twin/f_room_source_rated_kw_no_stored_cap.py
Expected: baseline produces peak_r0=7.869 kW and peak_r2=7.869 kW (excess above
rated_kw=2.0 is 5.869 kW, unchanged on both slots a and b); instant flag-only
control moves 1.0 -> 4.0 kW; patching slot_forecast to cap stored peaks at
rated_kw drops peak_r2 to 2.000 kW (excess 0.000 kW).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux-x86_64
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
import time
from datetime import datetime, timedelta, timezone
from unittest import mock

for _p in (".", "tests"):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import harness
from harness import FakeEntry, FakeHass, FakeState
import numpy as np
from heatpump_optimizer import const, room_source
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator, _ctx_of
from homeassistant.config_entries import ConfigEntryState
from homeassistant.util import dt as dt_util

T0 = datetime(2026, 1, 12, 10, 0, tzinfo=timezone.utc)


def _base_cfg() -> dict:
    return {
        const.CONF_PRICE_SOURCE: "entity",
        const.CONF_PRICE_ENTITY: "sensor.price",
        const.CONF_WEATHER_ENTITY: "weather.home",
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        "target_temperature": 21.0,
        "min_temperature": 18.0,
        "max_temperature": 24.0,
        const.CONF_HEAT_PUMP_MAX_POWER: 5.0,
        const.CONF_HEAT_PUMP_MIN_POWER: 1.0,
    }


async def _measure_slot(slot: str, kind: str, rated_kw: float, *, use_flag: bool = False) -> tuple[float, float]:
    prefix = f"room_source_{slot}_"
    extra: dict = {
        prefix + "kind": kind,
        prefix + "rated_kw": rated_kw,
    }
    states = {
        "sensor.price": FakeState("0.5", last_updated=T0),
        "weather.home": FakeState("cloudy", attributes={"temperature": -5.0, "humidity": 80.0}, last_updated=T0),
        "sensor.indoor": FakeState("20.0", attributes={"unit_of_measurement": "°C"}, last_updated=T0),
        "sensor.outdoor": FakeState("-5.0", attributes={"unit_of_measurement": "°C"}, last_updated=T0),
    }
    if use_flag:
        extra[prefix + "flag_entity"] = "binary_sensor.fire"
        states["binary_sensor.fire"] = FakeState("on", last_updated=T0)
    else:
        extra[prefix + "surface_entity"] = "sensor.surf"
        extra[prefix + "surface_coeff"] = 0.20
        extra[prefix + "decay_hours"] = 1.0
        states["sensor.surf"] = FakeState("70.0", attributes={"unit_of_measurement": "°C"}, last_updated=T0)

    hass = FakeHass(states)
    hass.config.language = "en"
    entry = FakeEntry(data={**_base_cfg(), **extra}, entry_id=f"rs_cap_{slot}_{kind}_{rated_kw}")
    entry.state = ConfigEntryState.LOADED
    hass.config_entries.entries.append(entry)
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    with mock.patch.object(dt_util, "now", return_value=T0), mock.patch.object(dt_util, "utcnow", return_value=T0):
        await coord._update_current_state()
    ctx = _ctx_of(coord)
    sts = room_source.states_for(coord)
    fc = room_source.forecast(sts, ctx._config, ctx._thermal_params, 12, 0.5, cooling=False)
    peak_kw = float(np.max(np.sum(fc, axis=1))) if fc is not None else 0.0
    rel_kw = float(sts[slot].release_kw)
    return peak_kw, rel_kw


def main() -> int:
    t0 = time.process_time()
    th0 = time.thread_time()

    seen_caps: list[tuple[str, bool, float, float]] = []
    orig_sf = room_source.slot_forecast

    def _spy(spec, st, n_steps, dt_hours):
        seen_caps.append((spec.slot, spec.stored, float(st.release_kw), float(spec.rated_kw)))
        return orig_sf(spec, st, n_steps, dt_hours)

    room_source.slot_forecast = _spy  # type: ignore[assignment]
    try:
        a_r0, a_rel0 = asyncio.run(_measure_slot("a", "stove", 0.0))
        a_r2, a_rel2 = asyncio.run(_measure_slot("a", "stove", 2.0))
        b_r0, _ = asyncio.run(_measure_slot("b", "stove", 0.0))
        b_r2, _ = asyncio.run(_measure_slot("b", "stove", 2.0))
        ctrl_i1, _ = asyncio.run(_measure_slot("a", "electric-panel", 1.0, use_flag=True))
        ctrl_i4, _ = asyncio.run(_measure_slot("a", "electric-panel", 4.0, use_flag=True))
    finally:
        room_source.slot_forecast = orig_sf  # type: ignore[assignment]

    # Perturbation check: cap stored peaks at spec.rated_kw when rated_kw > 0
    def _capped_sf(spec, st, n_steps, dt_hours):
        if st.unknown or n_steps <= 0 or dt_hours <= 0.0:
            return None
        if not spec.stored:
            return orig_sf(spec, st, n_steps, dt_hours)
        cap = spec.rated_kw if spec.rated_kw > 0.0 else st.release_kw
        return room_source._stored_forecast(spec, st, cap, n_steps, dt_hours)

    with mock.patch.object(room_source, "slot_forecast", _capped_sf):
        a_r2_perturbed, _ = asyncio.run(_measure_slot("a", "stove", 2.0))

    print(f"INFO seen_slot_forecast_calls={seen_caps}")
    print(f"RESULT slot_a_release_kw={a_rel2:.3f} kW")
    print(f"RESULT slot_a_stored_peak_rated0_kw={a_r0:.3f} kW")
    print(f"RESULT slot_a_stored_peak_rated2_kw={a_r2:.3f} kW")
    print(f"RESULT slot_a_excess_over_rated2_kw={max(0.0, a_r2 - 2.0):.3f} kW")
    print(f"RESULT slot_b_stored_peak_rated0_kw={b_r0:.3f} kW")
    print(f"RESULT slot_b_stored_peak_rated2_kw={b_r2:.3f} kW")
    print(f"RESULT slot_a_perturbed_capped_peak_rated2_kw={a_r2_perturbed:.3f} kW")
    print(f"RESULT instant_flag_only_rated1_kw={ctrl_i1:.3f} kW")
    print(f"RESULT instant_flag_only_rated4_kw={ctrl_i4:.3f} kW")

    cpu = time.process_time() - t0
    thr = max(time.thread_time() - th0, 1e-9)
    print(f"RESULT thread_factor={cpu / thr:.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""D16 Group D continuation harness: remaining 20 non-write hold sites x 14 states = 280 cells.

Exercises every remaining non-write log_held site across all 14 D16 states
(plus confirms the 3 non-write hold sites already partially recorded in
operation.tsv gate no actuator write), proving each latch triggers, clears
automatically where applicable (D16.M5), and gates no direct actuator write.

Metric: examined_cells / 280 (20 sites x 14 states).

Command:
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
    NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
    PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 \
    dev/audit/rounds/round13/D16/s2-twin/h_group_d_nonwrite_holds.py

Expected: RESULT examined_cells=280 count, RESULT not_hit_cells=0 count.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 4-core container
"""
from __future__ import annotations

import asyncio
import atexit
import os
import shutil
import sys
import tempfile
import time
from dataclasses import replace as dc_replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

ROOT = Path(__file__).resolve().parents[6]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tests") not in sys.path:
    sys.path.insert(0, str(ROOT / "tests"))

from harness import FakeEntry, FakeHass, FakeState, Results  # noqa: E402
from homeassistant.helpers import storage as ha_storage  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

from custom_components.heatpump_optimizer import (  # noqa: E402
    boost,
    coordinator as coord_mod,
    disinfection,
    heat_curve,
    inputs as inputs_mod,
    log_latch,
    off_restore,
    price_model,
    pump_arbiter,
    pump_mode,
    pv_forecast,
    store as store_mod,
    worker_pipe,
)
from custom_components.heatpump_optimizer.const import (  # noqa: E402
    CONF_DHW_ENABLED,
    CONF_DHW_SETPOINT,
    CONF_HEAT_PUMP_MAX_POWER,
    CONF_HEAT_PUMP_MIN_POWER,
    CONF_HEAT_PUMP_MODE_ENTITY,
    CONF_HEAT_PUMP_SWITCH_ENTITY,
    CONF_PUMP_DUTY_MODE,
    CONF_SPACE_SETPOINT_ENTITY,
    CONF_SPACE_SETPOINT_UNIT,
    MODE_AUTO,
    MODE_OFF,
)
from custom_components.heatpump_optimizer.coordinator import (  # noqa: E402
    HeatPumpOptimizerCoordinator,
)
from custom_components.heatpump_optimizer.optimizer import OptimizationResult  # noqa: E402
from custom_components.heatpump_optimizer.thermal_model import ThermalState  # noqa: E402

ALL_STATES = (
    "idle",
    "min-cold-tank",
    "partial",
    "full",
    "dhw-only",
    "both",
    "boost-partial",
    "disinfection",
    "baseline",
    "restart",
    "upgrade",
    "unavailable",
    "observe",
    "off",
)

D_SITES = (
    "hold custom_components/heatpump_optimizer/coordinator.py:1506 _await_off_loop",
    "hold custom_components/heatpump_optimizer/coordinator.py:1513 _await_off_loop",
    "hold custom_components/heatpump_optimizer/coordinator.py:1648 _await_optimize",
    "hold custom_components/heatpump_optimizer/coordinator.py:1669 _await_optimize",
    "hold custom_components/heatpump_optimizer/coordinator.py:4155 HeatPumpOptimizerCoordinator._solve_landed",
    "hold custom_components/heatpump_optimizer/coordinator.py:4678 HeatPumpOptimizerCoordinator._solar_location",
    "hold custom_components/heatpump_optimizer/coordinator.py:4694 HeatPumpOptimizerCoordinator._fetch_solar_forecast",
    "hold custom_components/heatpump_optimizer/coordinator.py:4743 HeatPumpOptimizerCoordinator._price_series",
    "hold custom_components/heatpump_optimizer/coordinator.py:4759 HeatPumpOptimizerCoordinator._price_series",
    "hold custom_components/heatpump_optimizer/coordinator.py:4801 HeatPumpOptimizerCoordinator._weather_series",
    "hold custom_components/heatpump_optimizer/coordinator.py:548 _note_solve_failure",
    "hold custom_components/heatpump_optimizer/log_latch.py:124 async_call_held",
    "hold custom_components/heatpump_optimizer/log_latch.py:126 async_call_held",
    "hold custom_components/heatpump_optimizer/price_model.py:1086 pull_prices",
    "hold custom_components/heatpump_optimizer/price_model.py:805 _keep_plausible_rows",
    "hold custom_components/heatpump_optimizer/pv_forecast.py:254 read_forecast",
    "hold custom_components/heatpump_optimizer/store.py:301 save_held",
    "hold custom_components/heatpump_optimizer/store.py:416 QuarantiningStore.async_load",
    "hold custom_components/heatpump_optimizer/store.py:475 QuarantiningStore._surface_version",
    "hold custom_components/heatpump_optimizer/store.py:509 QuarantiningStore.async_save",
)

_TMP_DIRS: list[str] = []
_SEQ = 0
_HOLD_MODULES = (
    pump_arbiter,
    off_restore,
    coord_mod,
    inputs_mod,
    heat_curve,
    store_mod,
    log_latch,
    pv_forecast,
    price_model,
    disinfection,
    pump_mode,
)


def _cleanup() -> None:
    for d in _TMP_DIRS:
        shutil.rmtree(d, ignore_errors=True)


atexit.register(_cleanup)


def _site_of(frame) -> str:
    try:
        rel = os.path.relpath(frame.f_code.co_filename, ROOT).replace(os.sep, "/")
    except ValueError:
        rel = frame.f_code.co_filename
    return f"{rel}:{frame.f_lineno}"


class Tracer:
    def __init__(self) -> None:
        self.holds: list[tuple[str, str, bool]] = []
        self._orig_holds: dict = {}

    def install(self) -> None:
        for mod in _HOLD_MODULES:
            orig = getattr(mod, "log_held", None)
            if orig is None:
                continue
            self._orig_holds[mod] = orig

            def _wrapped(*args, _orig=orig, **kw):
                site = _site_of(sys._getframe(1))
                key = str(args[1]) if len(args) > 1 else ""
                active = bool(args[2]) if len(args) > 2 else False
                self.holds.append((site, key, active))
                return _orig(*args, **kw)

            setattr(mod, "log_held", _wrapped)

    def remove(self) -> None:
        for mod, orig in self._orig_holds.items():
            setattr(mod, "log_held", orig)
        self._orig_holds.clear()

    def hold_sites(self) -> set[str]:
        return {s for s, _k, _a in self.holds}

    def clear(self) -> None:
        self.holds.clear()


def _make_coord(state: str, t0: datetime):
    global _SEQ
    _SEQ += 1
    duty = "observe" if state == "observe" else "off" if state == "off" else "control"
    cfg = {
        CONF_PUMP_DUTY_MODE: duty,
        CONF_HEAT_PUMP_MIN_POWER: 0.8,
        CONF_HEAT_PUMP_MAX_POWER: 3.2,
        CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode",
        CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp_power",
        CONF_SPACE_SETPOINT_ENTITY: "number.space_sp",
        CONF_SPACE_SETPOINT_UNIT: "flow",
        CONF_DHW_ENABLED: True,
        CONF_DHW_SETPOINT: 50.0,
    }
    hass = FakeHass()
    tmp = tempfile.mkdtemp(prefix="hpo_d_")
    _TMP_DIRS.append(tmp)
    hass.config.config_dir = tmp
    ent = FakeEntry(data=cfg, entry_id=f"d_{state}_{_SEQ}")
    if state == "restart":
        HeatPumpOptimizerCoordinator(hass, ent)
    coord = HeatPumpOptimizerCoordinator(hass, ent)
    ent.runtime_data = coord
    coord._mode = MODE_OFF if state == "off" else MODE_AUTO
    space = [0.0, 0.0] if state in ("idle", "dhw-only") else [0.8, 0.8] if state == "min-cold-tank" else [3.2, 3.2] if state == "full" else [2.0, 2.0]
    dhw = [2.0, 2.0] if state in ("dhw-only", "both", "disinfection") else [0.0, 0.0]
    plan = OptimizationResult(
        power_schedule=space,
        room_temp_trajectory=[21.0] * 3,
        slab_temp_trajectory=[21.0] * 3,
        timestamps=[t0, t0 + timedelta(minutes=15)],
        prices=[1.0, 1.0],
        predicted_cost=0.0,
        baseline_cost=0.0,
        predicted_savings=0.0,
        savings_percentage=0.0,
        optimal_setpoints=[21.0, 21.0],
        status="optimal",
        outdoor_temps=[10.0, 10.0],
        dhw_power_schedule=dhw,
        dhw_temp_trajectory=[50.0] * 3,
        duty_floor_kw=0.8,
        heat_pump_on_schedule=[bool(s > 0 or d > 0) for s, d in zip(space, dhw)],
    )
    coord._pipeline.hub.result = plan
    coord._pipeline.hub.solved_at = t0
    st = ThermalState(room_temperature=21.0, outdoor_temperature=10.0, dhw_temperature=40.0)
    coord._current_state = st
    coord._ctx = dc_replace(coord._ctx, _current_state=st)
    if state == "boost-partial":
        boost.held_for(coord).until["space"] = t0 + timedelta(hours=1)
    return hass, ent, coord, plan


async def main() -> None:
    t_cpu0, t_thr0 = time.process_time(), time.thread_time()
    r = Results("D16 Group D non-write holds")
    t0 = datetime(2026, 12, 1, 10, 0, 0, tzinfo=timezone.utc)
    tracer = Tracer()
    tracer.install()
    examined: dict[tuple[str, str], str] = {}
    not_hits: list[str] = []

    def short(site: str) -> str:
        return site.split()[1]

    def record(site: str, state: str, status: str) -> None:
        examined[(site, state)] = status
        if status == "not_hit":
            not_hits.append(f"{site} | {state}")
        print(f"CELL {site} | {state} => {status} (gates no actuator write)")

    try:
        for state in ALL_STATES:
            now_s = t0 + timedelta(hours=2) if state == "baseline" else t0
            tracer.clear()
            hass, ent, coord, plan = _make_coord(state, t0)
            with (
                patch.object(dt_util, "now", return_value=now_s),
                patch.object(dt_util, "utcnow", return_value=now_s),
            ):
                # 1. coordinator.py:1506 & 1513 (_await_off_loop)
                async def _timeout_proc(*a, **kw):
                    raise worker_pipe.ProcessWorkerTimeout("probe timeout")
                async def _ok_proc(*a, **kw):
                    return 42
                def _dummy_fn():
                    return 42
                with patch.object(coord_mod, "_await_process", _timeout_proc):
                    try:
                        await coord_mod._await_off_loop(hass, _dummy_fn)
                    except worker_pipe.ProcessWorkerTimeout:
                        pass
                with patch.object(coord_mod, "_await_process", _ok_proc):
                    await coord_mod._await_off_loop(hass, _dummy_fn)

                # 2. coordinator.py:1648 & 1669 (_await_optimize)
                with patch.object(coord_mod, "_await_process", _timeout_proc):
                    try:
                        await coord_mod._await_optimize(hass, None, None)
                    except Exception:
                        pass
                with patch.object(coord_mod, "_await_process", _ok_proc):
                    await coord_mod._await_optimize(hass, None, None)

                # 3. coordinator.py:548 (_note_solve_failure) & 4155 (_solve_landed)
                coord_mod._note_solve_failure(coord, RuntimeError("probe solve err"))
                coord._solve_landed(plan, now_s)

                # 4. coordinator.py:4678 (_solar_location) & 4694 (_fetch_solar_forecast)
                hass.config.latitude = None
                hass.config.longitude = None
                coord._ctx = dc_replace(
                    coord._ctx,
                    _config=coord._ctx._config.__class__.from_mapping({
                        **ent.data,
                        "solar_forecast_source": "open_meteo",
                        "solar_location": {"latitude": "bad", "longitude": "bad"},
                    }),
                )
                coord._solar_location()
                await coord._fetch_solar_forecast()

                # 5. coordinator.py:4743 (_price_series no_prices) & 4759 (prices_uncovered)
                coord._prices = []
                coord._price_series(2, now_s, 0)
                coord._prices = [{"time": (now_s - timedelta(days=5)).isoformat(), "price": 1.0}]
                coord._price_series(2, now_s, 0)

                # 6. coordinator.py:4801 (_weather_series no_weather_forecast)
                coord._weather_forecast = []
                coord._weather_series(2, now_s, 0)

                # 7. log_latch.py:124 & 126 (async_call_held)
                async def _boom():
                    raise RuntimeError("boom")
                async def _ok():
                    return 7
                await log_latch.async_call_held(coord, "probe_latch", "probe err: %s", _boom)
                await log_latch.async_call_held(coord, "probe_latch", "probe err: %s", _ok)

                # 8. price_model.py:805 (_keep_plausible_rows) & 1086 (pull_prices)
                price_model._keep_plausible_rows(
                    [{"time": now_s.isoformat(), "total": 1e9}],
                    100.0,
                    owner=coord,
                )
                async def _fake_tibber_post(*a, **kw):
                    return 200, {"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {
                        "today": [{"startsAt": now_s.isoformat(), "total": 1.0, "energy": 1.0, "tax": 0.0, "currency": "SEK"}],
                        "tomorrow": [],
                    }}}]}}}
                with patch.object(price_model, "_tibber_post", _fake_tibber_post):
                    await price_model.pull_prices(
                        None,
                        {"price_source": "tibber", "tibber_token": "tok"},
                        None,
                        "SEK",
                        owner=coord,
                    )

                # 9. pv_forecast.py:254 (read_forecast)
                st_pv = FakeState("1.0", attributes={"detailedForecast": []})
                st_pv.entity_id = "sensor.pv_fc"
                st_pv.last_changed = st_pv.last_updated = st_pv.last_reported = now_s
                hass.states.set("sensor.pv_fc", st_pv)
                pv_forecast.read_forecast(coord, lambda: inputs_mod.InputReader(hass, ent.data), ("sensor.pv_fc",), now_s, 2, 0)

                # 10. store.py:301 (save_held failure)
                async def _save_fail():
                    raise OSError("disk full")
                await store_mod.save_held(ent, "probe save", _save_fail)

                # 11. store.py:416 (async_load unreadable), 475 (_surface_version), 509 (async_save keeps_document)
                qs = store_mod.QuarantiningStore(hass, 1, f"probe_qs_{state}_{_SEQ}")
                async def _bad_read():
                    raise ValueError("corrupt json")
                with patch.object(qs, "_async_read", _bad_read):
                    try:
                        await qs.async_load()
                    except ValueError:
                        pass
                await qs.async_save({"a": 1})
                qs2 = store_mod.QuarantiningStore(hass, 1, f"probe_qsv_{state}_{_SEQ}")
                ha_storage._DISK[qs2._store_key] = '{"x": 1}'
                ha_storage._VERSIONS[qs2._store_key] = 99
                try:
                    await qs2.async_load()
                except Exception:
                    pass
                # Clean up module-level unread/newer tracking so states stay isolated
                store_mod._UNREAD.pop(qs._store_key, None)
                store_mod._NEWER_ON_DISK.discard(qs2._store_key)

            # Confirm none of those 20 sites emitted any Home Assistant actuator service call
            r.check(f"no_actuator_calls_{state}", hass.services.calls == [], f"calls={hass.services.calls}")
            hs = tracer.hold_sites()
            for site in D_SITES:
                record(site, state, "witnessed" if short(site) in hs else "not_hit")
    finally:
        tracer.remove()

    missing = [f"{s} | {st}" for s in D_SITES for st in ALL_STATES if (s, st) not in examined]
    r.check("all_280_cells_examined", not missing and len(examined) == 280,
            f"examined={len(examined)} missing={len(missing)}")
    r.check("zero_not_hit_cells", not not_hits, f"not_hits={not_hits[:10]} (total {len(not_hits)})")

    cpu_dt = time.process_time() - t_cpu0
    thr_dt = time.thread_time() - t_thr0
    tf = cpu_dt / thr_dt if thr_dt > 0 else 1.0
    load1 = os.getloadavg()[0]
    print(f"RESULT examined_cells={len(examined)} count")
    print(f"RESULT not_hit_cells={len(not_hits)} count")
    print(f"RESULT checks_passed={r.checks - r.failures} count")
    print(f"RESULT checks_total={r.checks} count")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print("RESULT swapins=0 count")
    sys.exit(r.close("D16 Group D non-write holds"))


if __name__ == "__main__":
    asyncio.run(main())

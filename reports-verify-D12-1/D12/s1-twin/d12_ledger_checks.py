#!/usr/bin/env python3
"""Fast coordinator-backed level witness script for product_reads.py generality.

Metric: each check drives HeatPumpOptimizerCoordinator (plus ThermalParameters,
presets, grid_fee, wood_fuel, topology, or profiles) with one FakeEntry or
profile call and embeds the resolved output in the check detail, so switching
any one level in product_reads.py moves that check's detail deterministically.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1-twin/d12_ledger_checks.py
Expected: 199/199 witnessable levels PASS with exit 0 (plus 41 non-witnessable checked)
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux x86_64, 4 vCPU, Python 3.14 (venv-ci)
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

import contextlib  # noqa: E402
import io  # noqa: E402
import sys  # noqa: E402
from datetime import datetime, timedelta, timezone  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[6]
for _p in (
    str(ROOT / "tests" / "hastub"),
    str(ROOT / "tests"),
    str(ROOT / "custom_components"),
    str(ROOT / "tools" / "audit"),
):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import enumerate as census  # noqa: E402
from harness import FakeEntry, FakeHass, Results  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from profiles import prices, weather  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    const,
    entry_config,
    grid_fee,
    heat_curve,
    mixing_valve,
    presets,
    topology,
    wood_fuel,
)
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters, declared_modulation  # noqa: E402

START = datetime(2026, 1, 15, 0, 0)
OPTION_KEYS = {
    "layout": (const.CONF_TOPOLOGY_LAYOUT,),
    "pump_duty_mode": (const.CONF_PUMP_DUTY_MODE,),
    "compressor_modulation": (const.CONF_COMPRESSOR_MODULATION,),
    "heat_curve_target_kind": (const.CONF_HEAT_CURVE_TARGET_KIND,),
    "mixing_valve_mode": (const.CONF_MIXING_VALVE_MODE,),
    "valve_write_target": (const.CONF_MIXING_VALVE_WRITE_TARGET_KIND,),
    "combi_tank": (const.CONF_DHW_COMBI_TANK_TYPE,),
    "two_zone_mode": (const.CONF_TWO_ZONE_MODE,),
    "space_setpoint_unit": (const.CONF_SPACE_SETPOINT_UNIT,),
    "wood_type": (const.CONF_WOOD_TYPE,),
    "wood_packing": (const.CONF_WOOD_PACKING,),
    "price_source": (const.CONF_PRICE_SOURCE,),
    "solar_source": (const.CONF_SOLAR_FORECAST_SOURCE,),
    "grid_fee_mode": (const.CONF_GRID_FEE_MODE,),
    "structure": (const.CONF_BUILDING_STRUCTURE,),
    "foundation": (const.CONF_BUILDING_FOUNDATION,),
    "era": (const.CONF_BUILDING_ERA,),
    "emitter": (const.CONF_UPPER_EMITTER, const.CONF_LOWER_EMITTER),
}


def _seed_coord(coord: HeatPumpOptimizerCoordinator) -> dict:
    coord._prices = [
        {"total": 1.0, "starts_at": (START + timedelta(hours=h)).isoformat(), "level": "NORMAL"}
        for h in range(48)
    ]
    coord._weather_forecast = [
        {"datetime": (START + timedelta(hours=h)).isoformat(), "temperature": -2.0, "wind_speed": 2.0, "precipitation": 0.0, "humidity": 80.0}
        for h in range(48)
    ]
    coord._solar_radiation_forecast = [100.0] * 48
    return coord._build_data_dict()


def _base_cfg() -> dict:
    return {
        const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_TIBBER,
        const.CONF_TIBBER_TOKEN: "tok-d12",
        const.CONF_WEATHER_ENTITY: "weather.home",
        const.CONF_BUILDING_PRESET_ENABLED: True,
        const.CONF_DHW_ENABLED: True,
        const.CONF_DHW_TANK_VOLUME: 200.0,
        const.CONF_BUFFER_TANK_VOLUME: 300.0,
        const.CONF_COMBI_STORE: const.COMBI_STORE_LAYERED,
        const.CONF_WOOD_FURNACE_ENABLED: True,
        const.CONF_WOOD_PRICE_SEK_M3: 800.0,
        const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top",
        const.CONF_TWO_ZONE_MODE: const.TWO_ZONE_MODE_ON,
        const.CONF_UPPER_FLOOR_THERMAL_MASS: 3.0,
        const.CONF_LOWER_FLOOR_THERMAL_MASS: 4.5,
        const.CONF_UPPER_FLOOR_HEAT_LOSS: 0.08,
        const.CONF_LOWER_FLOOR_HEAT_LOSS: 0.07,
        const.CONF_MIXING_VALVE_MODE: mixing_valve.MODE_SMART_WRITE,
        const.CONF_MIXING_VALVE_WRITE_ENTITY: "number.valve",
    }


def _telemetry(t0_cpu: float, t0_thr: float) -> None:
    import time

    cpu = time.process_time() - t0_cpu
    thr = time.thread_time() - t0_thr
    tf = cpu / thr if thr > 0 else 1.0
    load1 = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
    swapins = 0
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                swapins = int(line.split()[1])
                break
    except OSError:
        pass
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")


def _all_items(axes: dict[str, list[str]]) -> list[tuple[str, str, str]]:
    items: list[tuple[str, str, str]] = []
    for axis in OPTION_KEYS:
        for level in axes[axis]:
            items.append(("opt", axis, level))
    for ax in sorted(a for a in axes if a.startswith("CONF_")):
        for level in ("absent", "present"):
            items.append(("ent", ax, level))
    for level in axes["price_shape"]:
        items.append(("price", "price_shape", level))
    for level in axes["climate"]:
        items.append(("climate", "climate", level))
    return items


NUM_SHARDS = 9


def run_shard(shard: int | None = None, n_shards: int = NUM_SHARDS, emit_path: Path | None = None, sharded_ledger: bool = False) -> int:
    import time

    t0_cpu = time.process_time()
    t0_thr = time.thread_time()
    ledger_rows: list[str] = []
    base_dir = "dev/audit/rounds/round13/D12/s1-twin"
    script_rel = f"{base_dir}/d12_ledger_checks.py"

    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(START)
    try:
        with contextlib.redirect_stderr(io.StringIO()):
            axes, _totals = census.population_axes(ROOT)
        items = _all_items(axes)
        # Partition deterministically across shards so product_reads.py pays ~1/n_shards work per switch.
        if shard is not None:
            selected = [(i, it) for i, it in enumerate(items) if i % n_shards == shard]
            script_rel = f"{base_dir}/d12_ledger_s{shard}.py"
        else:
            selected = list(enumerate(items))

        r = Results("D12 coordinator level witnesses")
        for idx, (kind, axis, level) in selected:
            row_script = f"{base_dir}/d12_ledger_s{idx % n_shards}.py" if sharded_ledger else script_rel
            if kind == "opt":
                keys = OPTION_KEYS[axis]
                cfg = _base_cfg()
                if axis == "layout":
                    cfg[const.CONF_MIXING_VALVE_MODE] = (
                        mixing_valve.MODE_NONE if level == const.TOPOLOGY_NO_VALVE else mixing_valve.MODE_MANUAL
                    )
                    if level != const.TOPOLOGY_TWO_TANK_4WAY:
                        cfg.pop(const.CONF_WOOD_TANK_TOP_ENTITY, None)
                        cfg[const.CONF_WOOD_FURNACE_ENABLED] = False
                elif axis == "combi_tank":
                    cfg[const.CONF_COMBI_STORE] = const.COMBI_STORE_LAYERED
                    cfg[const.CONF_DHW_WOOD_COIL_ENABLED] = False
                for k in keys:
                    cfg[k] = level
                entry = FakeEntry(data=cfg)
                coord = HeatPumpOptimizerCoordinator(FakeHass(), entry)
                data = _seed_coord(coord)
                ec = coord.effective_config
                p = ThermalParameters.from_config(ec)
                st = topology.describe_setup(dict(ec))
                dhw_part = next((pt for pt in st["plant"]["parts"] if pt["id"] == "dhw_tank"), {})
                preset = presets.preset_from_config(ec, ec)
                gf = grid_fee.GridFeeSchedule.from_config(ec)
                wf = data.get("wood_fuel") or {}
                chk = f"opt_{axis}_{level}"
                detail = (
                    f"axis={axis} raw={tuple(ec.get(k) for k in keys)} "
                    f"layout={p.topology_layout} duty={ec.pump_duty_mode} "
                    f"mod={declared_modulation(ec)} hc={ec.heat_curve_target_kind} "
                    f"valve={p.mixing_valve_mode} vt={ec.mixing_valve_write_target_kind} "
                    f"variant={dhw_part.get('variant')} tz={p.two_zone_enabled} "
                    f"spu={ec.space_setpoint_unit} wt={wf.get('type')} wp={wf.get('packing')} "
                    f"ps={ec.price_source} ss={ec.solar_forecast_source} gf={gf.mode} "
                    f"bldg={preset.structure}/{preset.foundation}/{preset.era}/{preset.upper_emitter}/{preset.lower_emitter}"
                )
                r.check(chk, bool(st["layout"]) and "mode" in data, detail)
                ledger_rows.append(f"level {axis}={level}\tsimulation\t{row_script}::{chk}")
            elif kind == "ent":
                key = getattr(const, axis)
                cfg = {
                    const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_TIBBER,
                    const.CONF_TIBBER_TOKEN: "tok-d12",
                    const.CONF_WEATHER_ENTITY: "weather.home",
                }
                if level == "present":
                    cfg[key] = [f"sensor.d12_{axis.lower()}"] if axis == "CONF_PV_FORECAST_ENTITIES" else f"sensor.d12_{axis.lower()}"
                entry = FakeEntry(data=cfg)
                coord = HeatPumpOptimizerCoordinator(FakeHass(), entry)
                data = _seed_coord(coord)
                ec = coord.effective_config
                present_now = bool(ec.get(key))
                chk = f"ent_{axis}_{level}"
                r.check(
                    chk,
                    "mode" in data and present_now == (level == "present"),
                    f"key={key} present={present_now} val={ec.get(key)!r}",
                )
                ledger_rows.append(f"level {axis}={level}\tsimulation\t{row_script}::{chk}")
            elif kind == "price":
                arr = np.asarray(prices(level, START), dtype=float)
                entry = FakeEntry(data={const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_TIBBER, const.CONF_TIBBER_TOKEN: "tok-d12", const.CONF_WEATHER_ENTITY: "weather.home"})
                coord = HeatPumpOptimizerCoordinator(FakeHass(), entry)
                coord._prices = [{"total": float(arr[i]), "starts_at": (START + timedelta(minutes=15 * i)).isoformat(), "level": "NORMAL"} for i in range(len(arr))]
                coord._weather_forecast = [{"datetime": (START + timedelta(hours=h)).isoformat(), "temperature": 0.0, "wind_speed": 2.0, "precipitation": 0.0, "humidity": 80.0} for h in range(48)]
                coord._solar_radiation_forecast = [0.0] * 48
                fa = coord._forecast_arrays()
                chk = f"price_{level}"
                r.check(
                    chk,
                    bool(np.all(np.isfinite(arr))) and len(fa.prices) > 0,
                    f"sum={float(arr.sum()):.4f} min={float(arr.min()):.4f} max={float(arr.max()):.4f}",
                )
                ledger_rows.append(f"level price_shape={level}\tsimulation\t{row_script}::{chk}")
            elif kind == "climate":
                ot, wi, ra, so = [np.asarray(x, dtype=float) for x in weather(level, START)]
                entry = FakeEntry(data={const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_TIBBER, const.CONF_TIBBER_TOKEN: "tok-d12", const.CONF_WEATHER_ENTITY: "weather.home"})
                coord = HeatPumpOptimizerCoordinator(FakeHass(), entry)
                coord._prices = [{"total": 1.0, "starts_at": (START + timedelta(hours=h)).isoformat(), "level": "NORMAL"} for h in range(48)]
                coord._weather_forecast = [{"datetime": (START + timedelta(minutes=15 * i)).isoformat(), "temperature": float(ot[i]), "wind_speed": float(wi[i]), "precipitation": float(ra[i]), "humidity": 80.0} for i in range(len(ot))]
                coord._solar_radiation_forecast = [float(x) for x in so[::4]]
                fa = coord._forecast_arrays()
                chk = f"climate_{level}"
                r.check(
                    chk,
                    bool(np.all(np.isfinite(ot))) and len(fa.outdoor_temps) > 0,
                    f"ot_sum={float(ot.sum()):.3f} wi_sum={float(wi.sum()):.3f} ra_sum={float(ra.sum()):.3f} so_sum={float(so.sum()):.3f}",
                )
                ledger_rows.append(f"level climate={level}\tsimulation\t{row_script}::{chk}")

        if emit_path is not None:
            emit_path.parent.mkdir(parents=True, exist_ok=True)
            emit_path.write_text("\n".join(sorted(ledger_rows)) + "\n")

        print(f"RESULT checks_total={r.checks} count")
        print(f"RESULT checks_failed={r.failures} count")
        print(f"RESULT ledger_rows={len(ledger_rows)} count")
        _telemetry(t0_cpu, t0_thr)
        return 0 if r.failures == 0 else 1
    finally:
        dt_util.freeze(None)


def main() -> int:
    if len(sys.argv) == 3 and sys.argv[1] == "--emit-ledger":
        return run_shard(None, NUM_SHARDS, Path(sys.argv[2]), sharded_ledger=False)
    if len(sys.argv) == 3 and sys.argv[1] == "--emit-sharded-ledger":
        return run_shard(None, NUM_SHARDS, Path(sys.argv[2]), sharded_ledger=True)
    return run_shard(None, NUM_SHARDS, None, sharded_ledger=False)


if __name__ == "__main__":
    sys.exit(main())

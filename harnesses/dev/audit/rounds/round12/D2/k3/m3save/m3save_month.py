"""M3 savings-identity: a month booked through the real settlement path, per cell.

Metric (one line): per cell, the published closed-month row's
``savings_sek`` against (a) its own ``baseline_sek - actual_sek - fuel``,
(b) an independent baseline-minus-realised oracle accumulated from the same
interval stream (realised = the month's billed spot + grid_fee lines), and
(c) ``store_gap_kwh_th`` = the stored-heat kWh_th the row's ``savings_stored``
line booked minus the month's true change of every modelled store (slab,
room/zones, buffer, wood tank) along the same trajectory, priced as the row
prices stored heat (``store_gap_sek``).

Command (repository root; the measured run, ~47 min on 4 workers):
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/k3/m3save/m3save_month.py --held-first --jobs 4
Perturbation (single-zone cells, ~18 min on 2 workers):
    ... m3save_month.py --held-first --perturb buffer_in_store --variants curve,above \
        --only no_valve:manual,no_valve:smart_read,no_valve:smart_write,no_valve:none,single_tank_valve:manual,...
Null control (flat prices): add --flat. ``--held-first`` books each interval's
``baseline_kw`` as production does: the held-state thermostat's first step
from that interval's state (checked equal to the solve's own step 0, CHECK lines).

Measured at baseline (60 cells): max identity residual 0.000000 SEK, max oracle
residual 0.006008 SEK, max |actual - billed spot+grid_fee| 0.003726 SEK, upgraded
vs whole 0.000000 SEK (closed) and 0.000000 SEK (open month at the upgrade);
store gap on the 9 single-zone throttled cells: whole 0.55..0.87 kWh_th,
buffer_above_curve 17.95..18.26 kWh_th = 5.18..5.23 SEK; with
--perturb buffer_in_store 0.0 in all 24 single-zone cells. (The two-zone
unvalved gap this harness prints is its own daily re-seed; production cadence
is measured by m3save_unvalved_buffer.py. The two_tank_4way gap is the wood
tank, which the settlement holds at its start by design.)

Expected at baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674:
    identity residual |savings - (baseline - actual - fuel)| <= 0.01 SEK, all cells;
    oracle residual |savings - oracle| <= 0.05 SEK, all cells;
    upgraded-vs-whole |row diff| <= 0.01 SEK, all cells;
    store_gap_kwh_th = 0 +- 1e-6 where the store is complete; nonzero on a
    single-zone throttled (valve) house, whose buffer moves but is outside
    ``HeatPumpOptimizer._stored_thermal_energy``'s single-zone branch.
Machine: 4-core Linux sandbox, Python 3, BLAS pinned to 1 thread.

Drive: per (layout, mixing_valve_mode, start buffer), 31 daily 24 h solves of
``HeatPumpOptimizer.optimize`` over December 2026 (Europe/Stockholm), chained
from each plan's end state; every 15-minute step becomes the coordinator's
pending snapshot (``SETTLEMENT_KEYS`` from ``result.settlement_schedule``,
spot, grid fee, the wood keys from ``wood_fuel.wood_settlement``) and is
settled by a real ``HeatPumpOptimizerCoordinator._accumulate_energy`` with a
meter reading 1.08x the plan (calibration exercised). Month levels:
  whole       start buffer 35 C, all 31 days through the current coordinator;
  upgraded    the same stream, days 1-15 through v10.4.21's coordinator (the
              release before VERSION, ``git archive``d to a temp package),
              its ``_async_save_ledger`` into the store, the current
              coordinator's ``_async_load_ledger``, days 16-31 current;
  buffer_above_curve  start buffer 55 C (a mixing-valve house's tank above
              its heating curve), all days current.
"""
import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

import argparse
import asyncio
import importlib
import itertools
import json
import math
import resource
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from datetime import datetime, timedelta
from multiprocessing import Pool
from unittest import mock
from zoneinfo import ZoneInfo

sys.path[:0] = ["tests", "custom_components"]

import numpy as np  # noqa: E402

BASELINE_SHA = "20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674"
PREV_TAG = "v10.4.21"
TZ = ZoneInfo("Europe/Stockholm")
LAYOUTS = ("no_valve", "single_tank_valve", "slab_shunt", "two_tank_4way", "valve_upper_direct_slab")
MODES = ("manual", "none", "smart_read", "smart_write")
DAYS = int(os.environ.get("M3_DAYS", "31"))
N = 96
DT = 0.25
METER_FACTOR = 1.08
UPGRADE_DAY = 15  # days 1..15 under the previous release
_PREV_ROOT = None


def config_for(layout, mode):
    two_zone = layout in ("two_tank_4way", "valve_upper_direct_slab")
    from profiles import house
    cfg = house(two_zone=two_zone, dhw=False, buffer_tank_volume=750.0,
                buffer_max_temperature=60.0, topology_layout=layout)
    cfg.update({"tibber_token": "x", "weather_entity": "weather.home",
                "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor"})
    if mode != "none":
        cfg.update(mixing_valve_mode=mode, mixing_valve_target=30.0)
    if layout == "two_tank_4way":
        cfg.update(wood_furnace_enabled=True, wood_tank_top_entity="sensor.wood_top",
                   wood_tank_volume=1000.0, external_heat_detection_enabled=True,
                   external_heat_entity="sensor.wood_top")
    return cfg


def prices_for(day, flat):
    i = np.arange(N)
    if flat:
        spot = np.full(N, 1.0)
    else:
        spot = 0.9 + 0.08 * (day % 5) + 0.7 * np.sin(2 * np.pi * (i - 28) / N) ** 2 * np.sign(np.sin(2 * np.pi * (i - 28) / N) + 0.3)
        spot = np.maximum(spot, 0.05)
    fee = np.where((i >= 24) & (i < 88), 0.25, 0.10)
    return spot, fee


def outdoor_for(day):
    i = np.arange(N)
    return -4.0 + 3.0 * np.sin(2 * np.pi * day / 9.0) + 3.0 * np.sin(2 * np.pi * (i - 40) / N)


def build_stream(layout, mode, start_buffer, flat, held_first=False):
    """Every settled interval of the month: pending, meter kWh; plus store truth."""
    from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
    from heatpump_optimizer.wood_fuel import wood_settlement
    from profiles import solve_inputs

    cfg = config_for(layout, mode)
    p = ThermalParameters.from_config(cfg)
    opt = HeatPumpOptimizer(ThermalModel(p), OptimizationConfig(
        horizon_hours=24, time_step_minutes=15, target_temp=21.0))
    two = p.two_zone_enabled
    state = ThermalState(room_temperature=21.0, slab_temperature=23.0, outdoor_temperature=-4.0,
                         upper_floor_temperature=21.0, lower_floor_temperature=21.0,
                         buffer_tank_temperature=start_buffer,
                         wood_tank_temperature=40.0 if p.two_tank_modelled else None)

    def complete_store(s):
        # Every modelled store, the buffer included in both zonings.
        if two:
            e = (p.slab_thermal_mass * s.slab_temperature + p.upper_floor_thermal_mass * s.upper_floor_temperature
                 + p.lower_floor_thermal_mass * s.lower_floor_temperature
                 + p.buffer_tank_thermal_mass * s.buffer_tank_temperature)
            if p.two_tank_modelled and s.wood_tank_temperature is not None:
                e += p.wood_tank_thermal_mass * s.wood_tank_temperature
        else:
            e = (p.slab_thermal_mass * s.slab_temperature + p.room_thermal_mass * s.room_temperature
                 + p.buffer_tank_thermal_mass * s.buffer_tank_temperature)
        return e

    store_start = complete_store(state)
    buf_start = state.buffer_tank_temperature
    dhw_start = state.dhw_temperature
    wood = wood_settlement(cfg, False, 0.0)
    stream = []
    t0 = datetime(2026, 12, 1, 0, 0, tzinfo=TZ)
    for day in range(DAYS):
        start = t0 + timedelta(days=day)
        spot, fee = prices_for(day, flat)
        out = outdoor_for(day)
        state.outdoor_temperature = float(out[0])
        seen = {}
        orig_bl = HeatPumpOptimizer._compute_baseline_power

        def spy(self_, weather, initial_state, dt, comfort_targets=None, start=None):
            if start is None and len(weather.outdoor_temps) == N:
                seen.setdefault("comfort", comfort_targets)
                res = orig_bl(self_, weather, initial_state, dt, comfort_targets, start)
                seen.setdefault("space", np.asarray(res[0], dtype=float))
                return res
            return orig_bl(self_, weather, initial_state, dt, comfort_targets, start)
        with mock.patch.object(HeatPumpOptimizer, "_compute_baseline_power", spy):
          r = opt.optimize(inputs=solve_inputs(initial_state=state, prices=spot + fee, outdoor_temps=out,
                                             start_time=start.astimezone(ZoneInfo("UTC"))))
        sched = r.settlement_schedule
        held_bl = None
        if held_first:
            # Production settles step 0 of a solve made every interval: the
            # held-state thermostat's first step from that interval's state.
            from heatpump_optimizer.thermal_model import WeatherSeries
            comfort = seen.get("comfort")
            held_bl = []
            for i in range(N):
                si = ThermalState(room_temperature=float(r.room_temp_trajectory[i]),
                                  slab_temperature=float(r.slab_temp_trajectory[i]), outdoor_temperature=float(out[i]),
                                  upper_floor_temperature=float(r.upper_temp_trajectory[i]) if two else float(r.room_temp_trajectory[i]),
                                  lower_floor_temperature=float(r.lower_temp_trajectory[i]) if two else float(r.room_temp_trajectory[i]),
                                  buffer_tank_temperature=float(r.buffer_temp_trajectory[i]) if len(r.buffer_temp_trajectory) > i else state.buffer_tank_temperature,
                                  wood_tank_temperature=float(r.wood_temp_trajectory[i]) if len(r.wood_temp_trajectory) > i else state.wood_tank_temperature)
                w1 = WeatherSeries(outdoor_temps=out[i:i + 1], wind_speeds=np.zeros(1), precipitation=np.zeros(1), solar_radiation=np.zeros(1))
                dhw_part = float(sched[i].get("baseline_kw")) - float(seen["space"][i])
                held_bl.append(dhw_part + float(orig_bl(opt, w1, si, DT, None if comfort is None else np.asarray(comfort)[i:i + 1])[0][0]))
            if day == 0:
                print(f"CHECK held_first step0 {held_bl[0]:.6f} vs solve {sched[0].get('baseline_kw'):.6f}", flush=True)
        for i in range(N):
            space_kw = float(r.power_schedule[i])
            dhw_kw = float(r.dhw_power_schedule[i]) if len(r.dhw_power_schedule) > i else 0.0
            power = space_kw + dhw_kw  # the pending "power" is the whole plan (coordinator.py:9839)
            pend = {"when": start + timedelta(minutes=15 * i), "power": power, "space_power": space_kw,
                    "dhw_power": dhw_kw, "split": None, "price": float(spot[i] + fee[i]),
                    "spot_price": float(spot[i]), "grid_fee": float(fee[i]), **wood}
            for k in ("baseline_kw", "stored_kw_th", "comfort_kw", "steady_cop"):
                pend[k] = sched[i].get(k)
            if held_bl is not None:
                pend["baseline_kw"] = held_bl[i]
            stream.append((pend, power * METER_FACTOR * DT))
        nxt = ThermalState(room_temperature=float(r.room_temp_trajectory[N]),
                           slab_temperature=float(r.slab_temp_trajectory[N]),
                           outdoor_temperature=float(out[-1]),
                           upper_floor_temperature=float(r.upper_temp_trajectory[N]) if two else float(r.room_temp_trajectory[N]),
                           lower_floor_temperature=float(r.lower_temp_trajectory[N]) if two else float(r.room_temp_trajectory[N]),
                           buffer_tank_temperature=float(r.buffer_temp_trajectory[N]) if len(r.buffer_temp_trajectory) > N else state.buffer_tank_temperature,
                           wood_tank_temperature=(float(r.wood_temp_trajectory[N]) if len(r.wood_temp_trajectory) > N else state.wood_tank_temperature),
                           dhw_temperature=(float(r.dhw_temp_trajectory[N]) if len(r.dhw_temp_trajectory) > N else state.dhw_temperature))
        state = nxt
    meta = {"resolved_layout": p.topology_layout, "two_zone": two, "throttled": p.mixing_valve_mode,
            "store_delta_kwh_th": complete_store(state) - store_start,
            "buffer_delta_c": state.buffer_tank_temperature - buf_start,
            "dhw_delta_kwh_th": p.dhw_store.capacity_kwh_per_c * (state.dhw_temperature - dhw_start),
            "buffer_mass": p.buffer_tank_thermal_mass}
    return stream, meta, cfg


def _states():
    from harness import FakeState
    return {"sensor.indoor": FakeState("21.0", unit="°C"), "sensor.outdoor": FakeState("-4", unit="°C")}


def _coord(module_root, cfg):
    from harness import FakeHass, FakeEntry
    coord_mod = importlib.import_module(module_root + ".coordinator")
    c = coord_mod.HeatPumpOptimizerCoordinator(FakeHass(_states()), FakeEntry(data=dict(cfg), entry_id="m3save"))
    c._spawn = lambda coro: coro.close()  # saves are driven explicitly below
    return c


def _settle(c, module_root, items):
    acc = importlib.import_module(module_root + ".accuracy")
    for pend, kwh in items:
        c._accumulate_energy(acc.AccuracySample(when=pend["when"] + timedelta(minutes=15),
                                                actual_power_kw=kwh / DT), DT, dict(pend))


def _prev_package():
    global _PREV_ROOT
    if _PREV_ROOT is None:
        root = tempfile.mkdtemp(prefix="m3save_prev_")
        tar = subprocess.run(["git", "archive", PREV_TAG, "custom_components/heatpump_optimizer"],
                             check=True, capture_output=True).stdout
        subprocess.run(["tar", "-x", "-C", root], input=tar, check=True)
        shutil.move(os.path.join(root, "custom_components", "heatpump_optimizer"), os.path.join(root, "hpo_prev"))
        sys.path.insert(0, root)
        _PREV_ROOT = root
    return "hpo_prev"


def row_of(c, cfg, now):
    from heatpump_optimizer.wood_fuel import wood_furnace_on
    rows = c._ledger.savings_months(now, wood_configured=wood_furnace_on(cfg))
    return next((r for r in rows if r["month"] == "2026-12"), None)


def oracle(stream, ledger):
    """Baseline minus realised from the interval stream itself, with the row's
    documented calibration (metered over planned kWh) and stored-heat valuation."""
    R = E = P = B = S = 0.0
    cops = []
    for pend, kwh in stream:
        pr = pend["spot_price"] + pend["grid_fee"]
        R += kwh * pr
        E += kwh
        P += pend["power"] * DT
        B += pend["baseline_kw"] * DT * pr
        S += pend["stored_kw_th"] * DT
        cops.append(max(pend["steady_cop"], 1e-3))
    scale = E / P if P >= 1.0 else 1.0
    cop = sum(cops) / len(cops)
    stored_sek = scale * S / cop * (R / E)
    bill = sum(ledger.line("2026-12", n)["sek"] for n in ("spot", "grid_fee"))
    return {"realised": R, "baseline": B * scale + stored_sek, "saving": B * scale + stored_sek - R,
            "stored_kwh_th": S, "cop": cop, "price_per_kwh": R / E, "scale": scale, "bill": bill}


def run_job(job):
    layout, mode, variant, perturb, flat, held_first = job
    cpu0, th0 = time.process_time(), time.thread_time()
    out = _run_job(layout, mode, variant, perturb, flat, held_first)
    tf = (time.process_time() - cpu0) / max(time.thread_time() - th0, 1e-9)
    for rec in out:
        rec["worker_thread_factor"] = tf
    return out


def _run_job(layout, mode, variant, perturb, flat, held_first):
    from heatpump_optimizer import optimizer as optmod
    ctx = mock.patch.object(optmod.HeatPumpOptimizer, "_stored_thermal_energy", _buffer_in_store(optmod)) \
        if perturb == "buffer_in_store" else _null()
    with ctx:
        stream, meta, cfg = build_stream(layout, mode, 55.0 if variant == "above" else 35.0, flat, held_first)
    now = datetime(2027, 1, 2, 12, 0, tzinfo=TZ)
    out = []
    c = _coord("heatpump_optimizer", cfg)
    _settle(c, "heatpump_optimizer", stream)
    row = row_of(c, cfg, now)
    o = oracle(stream, c._ledger)
    month = "buffer_above_curve" if variant == "above" else "whole"
    out.append(_record(layout, mode, month, row, o, meta))
    if variant == "curve" and perturb is None:
        from homeassistant.helpers import storage
        storage._DISK.clear()
        prev = _prev_package()
        old = _coord(prev, cfg)
        cut = UPGRADE_DAY * N
        _settle(old, prev, stream[:cut])
        asyncio.run(old._async_save_ledger())
        new = _coord("heatpump_optimizer", cfg)
        asyncio.run(new._async_load_ledger())
        mid = stream[cut][0]["when"]
        whole_mid = _coord("heatpump_optimizer", cfg)
        _settle(whole_mid, "heatpump_optimizer", stream[:cut])
        mid_up, mid_wh = row_of(new, cfg, mid), row_of(whole_mid, cfg, mid)
        _settle(new, "heatpump_optimizer", stream[cut:])
        up = row_of(new, cfg, now)
        rec = _record(layout, mode, "upgraded_mid_month_from_previous_release", up, oracle(stream, new._ledger), meta)
        rec["vs_whole"] = max(abs((up or {}).get(k) - (row or {}).get(k)) for k in ("baseline_sek", "actual_sek", "savings_sek")) \
            if up and row and up["savings_sek"] is not None and row["savings_sek"] is not None else None
        rec["mid_vs_whole"] = None if not (mid_up and mid_wh) else max(
            abs(mid_up[k] - mid_wh[k]) for k in ("baseline_sek", "actual_sek") )
        rec["prev_basis"] = old._ledger.meta_mean("2026-12", "reference_basis")
        out.append(rec)
        storage._DISK.clear()
    return out


class _null:
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def _buffer_in_store(optmod):
    orig = optmod.HeatPumpOptimizer._stored_thermal_energy

    def patched(self, state, include_dhw=False, caps=None):
        e = orig(self, state, include_dhw=include_dhw, caps=caps)
        p = self.model.params
        if not p.two_zone_enabled:
            e += p.buffer_tank_thermal_mass * state.buffer_tank_temperature
        return e
    return patched


def _record(layout, mode, month, row, o, meta):
    rec = {"layout": layout, "mode": mode, "month": month, **{k: meta[k] for k in meta}}
    if row is None:
        rec["row"] = None
        return rec
    rec.update(baseline_sek=row["baseline_sek"], actual_sek=row["actual_sek"], savings_sek=row["savings_sek"],
               old_basis=row["old_basis"], below_floor=row["below_meter_floor"],
               fuel=sum((row.get("fuel_sek") or {}).values()))
    if row["savings_sek"] is not None:
        rec["identity_res"] = row["savings_sek"] - (row["baseline_sek"] - row["actual_sek"] - rec["fuel"])
        rec["oracle_res"] = row["savings_sek"] - o["saving"]
    rec["actual_vs_bill"] = row["actual_sek"] - o["bill"]
    gap = o["stored_kwh_th"] - meta["store_delta_kwh_th"]
    rec["store_gap_kwh_th"] = gap
    rec["store_gap_sek"] = o["scale"] * gap / o["cop"] * o["price_per_kwh"]
    rec["stored_kwh_th"] = o["stored_kwh_th"]
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", choices=["buffer_in_store"], default=None)
    ap.add_argument("--flat", action="store_true")
    ap.add_argument("--only", default=None)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--held-first", action="store_true",
                    help="baseline_kw per interval = the held-state thermostat's first step from that interval's state")
    ap.add_argument("--variants", default="curve,above")
    a = ap.parse_args()
    cells = list(itertools.product(LAYOUTS, MODES))
    if a.only:
        cells = [tuple(x.split(":")) for x in a.only.split(",")]
    jobs = [(l, m, v, a.perturb, a.flat, a.held_first) for (l, m) in cells for v in a.variants.split(",")]
    jobs.sort(key=lambda j: j[0] not in ("two_tank_4way", "valve_upper_direct_slab"))  # slow two-zone solves first
    cpu0, wall0 = time.process_time(), time.time()
    th0 = time.thread_time()
    with Pool(a.jobs) as pool:
        recs = [r for part in pool.map(run_job, jobs, chunksize=1) for r in part]
    recs.sort(key=lambda r: (r["layout"], r["mode"], r["month"]))
    for r in recs:
        print("CELL", json.dumps({k: (round(v, 6) if isinstance(v, float) else v) for k, v in r.items()}))
    stated = [r for r in recs if r.get("savings_sek") is not None]
    print(f"RESULT cells={len(recs)} count")
    print(f"RESULT cells_stating_saving={len(stated)} count")
    print(f"RESULT max_identity_res={max([abs(r['identity_res']) for r in stated] or [float('nan')]):.6f} SEK")
    print(f"RESULT max_oracle_res={max([abs(r['oracle_res']) for r in stated] or [float('nan')]):.6f} SEK")
    print(f"RESULT max_actual_vs_bill={max(abs(r['actual_vs_bill']) for r in recs if 'actual_vs_bill' in r):.6f} SEK")
    ups = [r for r in recs if r["month"].startswith("upgraded")]
    if ups:
        print(f"RESULT max_upgraded_vs_whole={max([r['vs_whole'] for r in ups if r['vs_whole'] is not None] or [float('nan')]):.6f} SEK")
        print(f"RESULT max_upgraded_mid_vs_whole={max((r['mid_vs_whole'] or 0) for r in ups):.6f} SEK")
        print(f"RESULT upgraded_prev_basis={sorted(set(r['prev_basis'] for r in ups))}")
    for month in ("whole", "buffer_above_curve"):
        sub = [r for r in recs if r["month"] == month and "store_gap_kwh_th" in r]
        gapped = [r for r in sub if abs(r["store_gap_kwh_th"]) > 1e-6]
        print(f"RESULT {month}_cells_with_store_gap={len(gapped)} of {len(sub)}")
        if gapped:
            g = [abs(r["store_gap_sek"]) for r in gapped]
            share = [abs(r["store_gap_sek"]) / max(abs(r["savings_sek"] or 0), 1e-9) for r in gapped]
            print(f"RESULT {month}_store_gap_kwh_th_range=[{min(r['store_gap_kwh_th'] for r in gapped):.3f},"
                  f"{max(r['store_gap_kwh_th'] for r in gapped):.3f}] kWh_th")
            print(f"RESULT {month}_store_gap_sek_range=[{min(g):.3f},{max(g):.3f}] SEK mean={np.mean(g):.3f}")
            if len(g) >= 5:
                loo = np.mean(sorted(g)[:-1])
                print(f"RESULT {month}_store_gap_sek_mean_drop_largest={loo:.3f} SEK")
            print(f"RESULT {month}_store_gap_share_of_saving_range=[{min(share):.4f},{max(share):.4f}]")
            print("RESULT", month, "gapped_cells=", sorted({(r['layout'], r['mode'], r['resolved_layout']) for r in gapped}))
    d = [r["dhw_delta_kwh_th"] for r in recs]
    print(f"RESULT dhw_tank_delta_kwh_th_range=[{min(d):.3f},{max(d):.3f}] kWh_th (outside the settlement's store in every layout)")
    print(f"RESULT wall_s={time.time() - wall0:.1f} s")
    # Per worker process (the pool parent's own handler threads are not BLAS).
    print(f"RESULT thread_factor={max(r['worker_thread_factor'] for r in recs):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_nswap}")


if __name__ == "__main__":
    main()

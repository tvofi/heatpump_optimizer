"""Round 2 spike: run whole houses through the real coordinator with:
- Plant-derived settled start (Point 5),
- pump sizing + colder-climate fallback (Point 4),
- 3 cycles at 30 min,
- read proof on EntryConfig + raw + OptimizationConfig + ThermalParameters (Point 2),
- let-go (mode off + shutdown/unload restore),
- ordinary-day twin for non-ordinary houses (checking alive + day changes plan/writes),
- sum-of-heating-and-DHW power check (combi RCA + #4942),
- identical-result tracking.

Usage:
  python3 house2.py ROWS.json OUT.jsonl K/N [--no-twin] [--force-cold]
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio
import concurrent.futures as cf
import json
import logging
import sys
import time
import traceback
import warnings
from dataclasses import fields
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

ROOT = Path.cwd()
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tests/hastub"), str(ROOT / "custom_components")]
sys.path.insert(0, str(Path(__file__).parent))
warnings.simplefilter("ignore")
logging.disable(logging.CRITICAL)

import numpy as np  # noqa: E402
import gen2  # noqa: E402
import generality_matrix as M  # noqa: E402
import read2  # noqa: E402
from harness import FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import const as C, coordinator as cm, off_restore, thermal_model as TM, valve_store  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationConfig  # noqa: E402
from profiles import weather  # noqa: E402

import subprocess  # noqa: E402

PLANT_SHA = "853350e6f2b362047bb14d9a3379c612daa2a6e6"
_PLANT_NS: dict[str, Any] = {}


def _load_plant():
    if "Plant" not in _PLANT_NS:
        code = subprocess.run(
            ["git", "show", f"{PLANT_SHA}:proto/loop.py"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        a = code.index("class Plant:")
        b = code.index("def measured(")
        ns = {"np": np, "TM": TM, "valve_store": valve_store}
        exec(code[a:b], ns)
        _PLANT_NS["Plant"] = ns["Plant"]
    return _PLANT_NS["Plant"]


def settled_states(cfg: dict, p: TM.ThermalParameters, climate: str) -> tuple[dict[str, str], str, float]:
    """Run Plant 1 day on the pump's own thermostat to derive a settled start."""
    t0 = time.process_time()
    ot, _, _, so = (np.asarray(x, float) for x in weather(climate, datetime(2026, 1, 15)))
    target = float(cfg.get(C.CONF_TARGET_TEMP, 21.0))
    try:
        Plant = _load_plant()
        tank0 = float(min(max(38.0, 21.0 + 0.8 * max(0.0, target - ot[0])), p.buffer_max_temp - 5.0))
        s = Plant(cfg, p, p.topology_layout == "two_tank_4way", False, 1, tank0)
        # Thermostat-controlled 1-day warm-up at 15-min macro steps (1-min substeps).
        p_max = float(p.max_electrical_power)
        for q in range(96):
            h = (q / 4.0) % 24.0
            o = float(ot[q % len(ot)])
            sol = float(so[q % len(so)])
            q_el = p_max if min(s.T) < target - 0.3 else (0.4 * p_max if min(s.T) < target else 0.0)
            q_dhw = min(p_max, 2.0) if (s.has_dhw and not s.combi and s.dhw < 50.0) else 0.0
            if s.combi and s.has_dhw and max(x[0] for x in s.S) < 50.0:
                q_el = max(q_el, min(p_max, 2.0))
            if s.S[0][1] > s.top_max:
                q_el = 0.0
            for mn in range(15):
                s.step(True, q_el, q_dhw, o, sol, h + mn / 60.0, target, 1.0 / 60.0)
        states = {
            C.CONF_INDOOR_TEMP_ENTITY: f"{float(np.mean(s.T) if not s.two else s.T[0]):.2f}",
            C.CONF_LOWER_FLOOR_TEMP_ENTITY: f"{float(s.T[-1]):.2f}",
            C.CONF_BUFFER_TANK_TEMP_ENTITY: f"{float(np.mean(s.S[0])):.2f}",
            C.CONF_DHW_TEMP_ENTITY: f"{float(s.S[0][0] if s.combi else s.dhw):.2f}",
            C.CONF_WOOD_TANK_TOP_ENTITY: f"{float(s.S[-1][0]):.2f}",
            C.CONF_WOOD_TANK_BOTTOM_ENTITY: f"{float(s.S[-1][1]):.2f}",
            C.CONF_FLOOR_RETURN_TEMP_ENTITY: f"{float(s.slab):.2f}",
        }
        return states, "plant", time.process_time() - t0
    except Exception as err:
        # Physics fallback if Plant cannot construct a rare setup.
        states = {
            C.CONF_INDOOR_TEMP_ENTITY: f"{target:.2f}",
            C.CONF_LOWER_FLOOR_TEMP_ENTITY: f"{target:.2f}",
            C.CONF_BUFFER_TANK_TEMP_ENTITY: f"{min(42.0, p.buffer_max_temp - 5.0):.2f}",
            C.CONF_DHW_TEMP_ENTITY: "50.0",
        }
        return states, f"fallback:{type(err).__name__}", time.process_time() - t0


def _apply_states(hass, cfg: dict, states: dict[str, str]):
    for key, val in states.items():
        ent = cfg.get(key)
        if ent and isinstance(ent, str):
            hass.states.set(ent, FakeState(val, unit="°C"))


def _run_three_and_letgo(cfg: dict, climate: str, price_shape: str, states: dict[str, str], *, do_letgo: bool = True, track_reads: bool = True):
    seen = []
    read_keys = set()
    real_rip = cm._run_in_process
    cm._run_in_process = lambda fn, args, cancelled=None: (
        t0 := time.process_time(),
        r := fn(*args),
        seen.append((getattr(fn, "__name__", "?"), time.process_time() - t0, args, r)),
        r,
    )[-1]

    ec_mod = read2.ec_mod
    real_getaddr = ec_mod.EntryConfig.__getattribute__
    real_getitem = ec_mod.EntryConfig.__getitem__
    real_get = ec_mod.EntryConfig.get
    real_contains = ec_mod.EntryConfig.__contains__
    real_fm = ec_mod.EntryConfig.from_mapping.__func__
    tracking = {"on": track_reads}

    if track_reads:
        def tr_attr(self, name):
            if tracking["on"] and name in read2.EC_FIELDS:
                read_keys.add(name)
            return real_getaddr(self, name)

        def tr_getitem(self, key):
            if tracking["on"] and isinstance(key, str):
                read_keys.add(key)
            return real_getitem(self, key)

        def tr_get(self, key, default=None):
            if tracking["on"] and isinstance(key, str):
                read_keys.add(key)
            return real_get(self, key, default)

        def tr_contains(self, key):
            if tracking["on"] and isinstance(key, str):
                read_keys.add(key)
            return real_contains(self, key)

        def tr_fm(cls, merged):
            tracking["on"] = False
            try:
                return real_fm(cls, merged)
            finally:
                tracking["on"] = True

        ec_mod.EntryConfig.__getattribute__ = tr_attr
        ec_mod.EntryConfig.__getitem__ = tr_getitem
        ec_mod.EntryConfig.get = tr_get
        ec_mod.EntryConfig.__contains__ = tr_contains
        ec_mod.EntryConfig.from_mapping = classmethod(tr_fm)

    marks = []
    letgo_s = 0.0
    letgo_calls = 0
    ec_diff = []
    asked = set()
    d = None
    try:
        hass, coord = read2.make_hass_and_coord(cfg, climate, price_shape)
        _apply_states(hass, cfg, states)
        orig_gs = hass.states.get
        hass.states.get = lambda e: (asked.add(e), orig_gs(e))[1]
        eff_raw = dict(coord.effective_config.raw)
        ec_diff = sorted(
            k for k in set(cfg) | set(eff_raw)
            if k in read2.KNOWN and repr(eff_raw.get(k, "<MISSING>")) != repr(cfg.get(k, "<MISSING>"))
        )
        if track_reads:
            object.__setattr__(coord.effective_config, "raw", read2.TrackedRaw(eff_raw, read_keys))

        async def go():
            nonlocal d, letgo_s, letgo_calls
            await asyncio.gather(*getattr(hass, "_tasks", []))
            for k in range(3):
                dt_util.freeze(read2.NOW + timedelta(minutes=30 * k))
                n_s = len(seen)
                m_c = len(hass.services.calls)
                t = time.process_time()
                d = await coord._async_update_data()
                for _ in range(5):
                    await asyncio.sleep(0)
                marks.append((
                    round(time.process_time() - t, 3),
                    len(seen) - n_s,
                    len(hass.services.calls) - m_c,
                ))
            if do_letgo:
                t_lg = time.process_time()
                m_lg = len(hass.services.calls)
                await coord.async_set_mode(C.MODE_OFF, refresh=False)
                await coord._async_update_data()
                await coord.async_shutdown(
                    lambda: off_restore.async_unload(hass, coord.entry, coord.effective_config, final=True)
                )
                for _ in range(5):
                    await asyncio.sleep(0)
                letgo_s = round(time.process_time() - t_lg, 3)
                letgo_calls = len(hass.services.calls) - m_lg

        asyncio.run(go())
    finally:
        cm._run_in_process = real_rip
        if track_reads:
            ec_mod.EntryConfig.__getattribute__ = real_getaddr
            ec_mod.EntryConfig.__getitem__ = real_getitem
            ec_mod.EntryConfig.get = real_get
            ec_mod.EntryConfig.__contains__ = real_contains
            ec_mod.EntryConfig.from_mapping = classmethod(real_fm)
        dt_util.freeze(None)

    solves = [s for s in seen if s[0] == "optimize_in_process"]
    kwh = dhw_kwh = None
    finite = None
    over_max = None
    over_cap = None
    saturated = False
    status = d.get("optimization_status") if isinstance(d, dict) else None
    tp_diff = []
    oc_diff = []
    if solves:
        r = solves[-1][3]
        r = getattr(r, "result", r)
        r = r[0] if isinstance(r, tuple) else r
        pw = np.asarray(r.power_schedule, float)
        dhw_raw = getattr(r, "dhw_power_schedule", None)
        dq = np.asarray(dhw_raw, float) if dhw_raw is not None and len(dhw_raw) else np.zeros_like(pw)
        finite = bool(np.all(np.isfinite(pw)) and np.all(np.isfinite(dq)))
        kwh = round(float(np.nansum(pw)) / 4.0, 4)
        dhw_kwh = round(float(np.nansum(dq)) / 4.0, 4)
        p_max = float(cfg.get(C.CONF_HEAT_PUMP_MAX_POWER, C.DEFAULT_HEAT_PUMP_MAX_POWER))
        tot = pw + dq
        over_max = round(float(np.nanmax(tot) - p_max), 4)
        saturated = bool(np.nanmean(tot) >= 0.95 * p_max)
        # Check capped steps strictly inside the 00:00-09:00 silent window (cycle 2 starts at 07:00 -> 8 steps).
        if cfg.get(C.CONF_QUIET_SILENT_WINDOWS):
            frac = float(cfg.get(C.CONF_SILENT_MODE_FRACTION, 1.0))
            cap_kw = max(frac, 0.3) * p_max
            over_cap = round(float(np.nanmax(tot[:8]) - cap_kw), 4)
        opt = solves[0][2][0]
        par = next(getattr(opt, n).params for n in ("model", "thermal_model", "_model") if hasattr(opt, n))
        want_tp = TM.ThermalParameters.from_config(cfg)
        tp_diff = sorted(f for f in want_tp.__dataclass_fields__ if not f.startswith("_") and f not in read2.RUNTIME_TP and repr(getattr(par, f)) != repr(getattr(want_tp, f)))
        got_oc = getattr(opt, "config", None) or getattr(opt, "_config", None)
        if got_oc is not None:
            want_oc = OptimizationConfig.from_mapping(cfg)
            skip_oc = {"horizon_hours", "time_step_minutes", "cycling_cost", "power_caps_extra", "target_temp", "min_temp", "max_temp"}
            oc_diff = sorted(f.name for f in fields(want_oc) if f.name not in skip_oc and repr(getattr(got_oc, f.name, None)) != repr(getattr(want_oc, f.name, None)))

    return {
        "status": status,
        "cycles": marks,
        "letgo_s": letgo_s,
        "letgo_calls": letgo_calls,
        "solve_s": [round(s[1], 3) for s in solves],
        "kwh": kwh,
        "dhw_kwh": dhw_kwh,
        "finite": finite,
        "over_max": over_max,
        "over_cap": over_cap,
        "saturated": saturated,
        "ec_diff": ec_diff,
        "tp_diff": tp_diff,
        "oc_diff": oc_diff,
        "read_keys": sorted(read_keys) if track_reads else [],
        "unread_ents": sorted(k for k, e in cfg.items() if isinstance(e, str) and "matrix" in e and e not in asked),
    }


def one(job):
    i, row, spec, do_twin, force_cold = job
    out = {
        "i": i,
        "day": row["day"],
        "hw": row["hot_water"],
        "buf": row["buffer"],
        "layout": row["layout"],
        "house_size": row["house_size"],
        "orig_climate": row["climate"],
    }
    try:
        clim = "winter_cold" if force_cold else row["climate"]
        cfg, dropped = gen2.gate_switches_by_forms(gen2.config(row, spec, apply_sizing=True, use_day=True, colder=force_cold))
        out["dropped_switches"] = dropped
        out["form_errors"] = gen2.errors(cfg)
        p = TM.ThermalParameters.from_config(cfg)
        states, settle_src, settle_s = settled_states(cfg, p, clim)
        out["climate"] = clim
        out["p_max"] = cfg[C.CONF_HEAT_PUMP_MAX_POWER]
        out["settle_src"] = settle_src
        out["settle_s"] = round(settle_s, 4)
        res = _run_three_and_letgo(cfg, clim, row["price_shape"], states, do_letgo=True, track_reads=True)
        out.update(res)
        # Colder-climate fallback if not alive for space heat on own climate.
        if not force_cold and clim != "winter_cold" and (res["kwh"] or 0.0) < 1e-6:
            cfg_c, _ = gen2.gate_switches_by_forms(gen2.config(row, spec, apply_sizing=True, use_day=True, colder=True))
            p_c = TM.ThermalParameters.from_config(cfg_c)
            st_c, src_c, ss_c = settled_states(cfg_c, p_c, "winter_cold")
            res_c = _run_three_and_letgo(cfg_c, "winter_cold", row["price_shape"], st_c, do_letgo=True, track_reads=False)
            out["cold_rerun"] = {
                "p_max": cfg_c[C.CONF_HEAT_PUMP_MAX_POWER],
                "settle_src": src_c,
                "settle_s": round(ss_c, 4),
                "cycles": res_c["cycles"],
                "letgo_s": res_c["letgo_s"],
                "kwh": res_c["kwh"],
                "dhw_kwh": res_c["dhw_kwh"],
                "over_max": res_c["over_max"],
                "over_cap": res_c["over_cap"],
                "saturated": res_c["saturated"],
            }
        # Ordinary-day twin for non-ordinary houses (uses same run climate & pump size).
        if do_twin and row["day"] != "ordinary":
            t_clim = "winter_cold" if ("cold_rerun" in out or force_cold) else clim
            t_row = gen2.ordinary_twin_row(row)
            t_cfg, _ = gen2.gate_switches_by_forms(gen2.config(t_row, spec, apply_sizing=True, use_day=True, colder=(t_clim == "winter_cold" and row["climate"] != "winter_cold")))
            t_p = TM.ThermalParameters.from_config(t_cfg)
            t_st, _, t_ss = settled_states(t_cfg, t_p, t_clim)
            t_res = _run_three_and_letgo(t_cfg, t_clim, row["price_shape"], t_st, do_letgo=False, track_reads=False)
            base_res = out.get("cold_rerun", out)
            out["twin"] = {
                "settle_s": round(t_ss, 4),
                "cycles": t_res["cycles"],
                "kwh": t_res["kwh"],
                "dhw_kwh": t_res["dhw_kwh"],
                "changed_kwh": (base_res["kwh"] != t_res["kwh"]) or (base_res["dhw_kwh"] != t_res["dhw_kwh"]),
                "changed_writes": ([c[2] for c in base_res["cycles"]] != [c[2] for c in t_res["cycles"]]),
            }
    except Exception as err:
        out["error"] = f"{type(err).__name__}: {err}"[:200]
        out["tb"] = traceback.format_exc()[-500:]
    return out


def main():
    rows_path, out_path, shard = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    do_twin = "--no-twin" not in sys.argv
    force_cold = "--force-cold" in sys.argv
    k, n = map(int, shard.split("/"))
    rows = json.loads(rows_path.read_text())["houses"]
    _, _, spec = M.load_population()
    jobs = [(i, r, spec, do_twin, force_cold) for i, r in enumerate(rows) if i % n == k]
    t = time.time()
    workers = int(os.environ.get("HOUSE2_WORKERS", "2"))
    with cf.ProcessPoolExecutor(workers) as ex, open(out_path, "w") as f:
        for o in ex.map(one, jobs):
            f.write(json.dumps(o, default=str) + "\n")
            f.flush()
    print(f"shard {shard}: houses={len(jobs)} wall={round(time.time() - t, 1)}s", flush=True)


if __name__ == "__main__":
    main()

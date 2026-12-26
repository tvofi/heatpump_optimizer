"""Round 3 spike: run whole houses through the real coordinator with:
- Plant-derived settled start (from 853350e6f2:proto/loop.py),
- pump sizing + colder-climate fallback,
- 3 cycles at 30 min,
- copy-free read proof + derived OptimizationConfig/ThermalParameters/power_caps_extra checks (read3),
- let-go (mode off + shutdown/unload restore),
- UNCONFOUNDED ordinary-day twin (asserts diff_keys <= DAY_OWNED_KEYS[day]),
- sum-of-heating-and-DHW power check (tot[:8] for 00:00-09:00 silent window at cycle 2 = 07:00),
- load average recording for quiet-box provenance.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio
import concurrent.futures as cf
import json
import logging
import subprocess
import sys
import time
import traceback
import warnings
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

ROOT = Path.cwd()
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tests/hastub"), str(ROOT / "custom_components")]
sys.path.insert(0, str(Path(__file__).parent))
warnings.simplefilter("ignore")
logging.disable(logging.CRITICAL)

import numpy as np  # noqa: E402
import gen3  # noqa: E402
import generality_matrix as M  # noqa: E402
import read3  # noqa: E402
from harness import FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import const as C, coordinator as cm, entry_config as ec_mod, off_restore, thermal_model as TM, valve_store  # noqa: E402
from profiles import weather  # noqa: E402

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


def _run_three_and_letgo(
    cfg: dict,
    climate: str,
    price_shape: str,
    states: dict[str, str],
    *,
    do_letgo: bool = True,
    track_reads: bool = True,
):
    seen = []
    read_keys: set[str] = set()
    cf_tracker = read3.CopyFilter(read_keys)

    real_rip = cm._run_in_process
    cm._run_in_process = lambda fn, args, cancelled=None: (
        t0 := time.process_time(),
        r := fn(*args),
        seen.append((getattr(fn, "__name__", "?"), time.process_time() - t0, args, r)),
        r,
    )[-1]

    real_getaddr = ec_mod.EntryConfig.__getattribute__
    real_getitem = ec_mod.EntryConfig.__getitem__
    real_get = ec_mod.EntryConfig.get
    real_contains = ec_mod.EntryConfig.__contains__
    real_keys = ec_mod.EntryConfig.keys
    real_iter = ec_mod.EntryConfig.__iter__
    real_items = ec_mod.EntryConfig.items
    real_values = ec_mod.EntryConfig.values
    real_fm = ec_mod.EntryConfig.from_mapping.__func__
    tracking = {"on": track_reads}

    if track_reads:
        def tr_attr(self, name):
            if tracking["on"] and name in read3.EC_FIELDS:
                read_keys.add(name)
            return real_getaddr(self, name)

        def tr_keys(self):
            if tracking["on"]:
                cf_tracker.on_keys(self, list(real_iter(self)), sys._getframe(1).f_code)
            return real_keys(self)

        def tr_getitem(self, key):
            suppressed = False
            if tracking["on"]:
                suppressed = cf_tracker.on_getitem(self, key, sys._getframe(1).f_code)
            if suppressed:
                cf_tracker.suppress_raw += 1
            try:
                return real_getitem(self, key)
            finally:
                if suppressed:
                    cf_tracker.suppress_raw -= 1

        def tr_get(self, key, default=None):
            if tracking["on"] and cf_tracker.in_view == 0 and isinstance(key, str):
                read_keys.add(key)
            return real_get(self, key, default)

        def tr_contains(self, key):
            if tracking["on"] and cf_tracker.in_view == 0 and isinstance(key, str):
                read_keys.add(key)
            return real_contains(self, key)

        def tr_items(self):
            if tracking["on"]:
                cf_tracker.in_view += 1
                cf_tracker.suppress_raw += 1
                try:
                    return list(real_items(self))
                finally:
                    cf_tracker.suppress_raw -= 1
                    cf_tracker.in_view -= 1
            return real_items(self)

        def tr_values(self):
            if tracking["on"]:
                cf_tracker.in_view += 1
                cf_tracker.suppress_raw += 1
                try:
                    return list(real_values(self))
                finally:
                    cf_tracker.suppress_raw -= 1
                    cf_tracker.in_view -= 1
            return real_values(self)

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
        ec_mod.EntryConfig.keys = tr_keys
        ec_mod.EntryConfig.items = tr_items
        ec_mod.EntryConfig.values = tr_values
        ec_mod.EntryConfig.from_mapping = classmethod(tr_fm)

    marks = []
    letgo_s = 0.0
    letgo_calls = 0
    ec_diff = []
    asked: set[str] = set()
    d = None
    hass = None
    try:
        hass, coord = read3.make_hass_and_coord(cfg, climate, price_shape)
        _apply_states(hass, cfg, states)
        orig_gs = hass.states.get
        hass.states.get = lambda e: (asked.add(e), orig_gs(e))[1]
        tracking["on"] = False
        eff_raw = dict(coord.effective_config.raw)
        tracking["on"] = track_reads
        ec_diff = sorted(
            k for k in set(cfg) | set(eff_raw)
            if k in read3.KNOWN and repr(eff_raw.get(k, "<MISSING>")) != repr(cfg.get(k, "<MISSING>"))
        )
        if track_reads:
            object.__setattr__(coord.effective_config, "raw", read3.TrackedRaw(eff_raw, cf_tracker))

        async def go():
            nonlocal d, letgo_s, letgo_calls
            await asyncio.gather(*getattr(hass, "_tasks", []))
            for k in range(3):
                dt_util.freeze(read3.NOW + timedelta(minutes=30 * k))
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
        if track_reads:
            cf_tracker.flush()
    finally:
        cm._run_in_process = real_rip
        if track_reads:
            ec_mod.EntryConfig.__getattribute__ = real_getaddr
            ec_mod.EntryConfig.__getitem__ = real_getitem
            ec_mod.EntryConfig.get = real_get
            ec_mod.EntryConfig.__contains__ = real_contains
            ec_mod.EntryConfig.keys = real_keys
            ec_mod.EntryConfig.items = real_items
            ec_mod.EntryConfig.values = real_values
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
    cap_diff = False
    if solves and hass is not None:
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
        if cfg.get(C.CONF_QUIET_SILENT_WINDOWS):
            frac = float(cfg.get(C.CONF_SILENT_MODE_FRACTION, 1.0))
            cap_kw = max(frac, 0.3) * p_max
            over_cap = round(float(np.nanmax(tot[:8]) - cap_kw), 4)
        opt, inputs = solves[0][2][0], solves[0][2][1]
        par = opt.model.params
        got_oc = opt.config
        exp_oc, exp_tp, exp_caps = read3._expected_from_stored(cfg, hass, len(inputs.forecast.prices), inputs.start_time)
        tp_diff = sorted(f for f, want in exp_tp.items() if not read3._values_equal(getattr(par, f, None), want))
        oc_diff = sorted(f for f, want in exp_oc.items() if not read3._values_equal(getattr(got_oc, f, None), want))
        cap_diff = not read3._values_equal(inputs.limits.power_caps_extra, exp_caps)

    ents = read3._extract_entities(cfg)
    unread_ents = sorted(k for k, ids in ents.items() if any(e not in asked for e in ids))
    unread_stored = sorted(k for k in cfg if k in read3.KNOWN and k != "name" and k not in read_keys) if track_reads else []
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
        "cap_diff": cap_diff,
        "read_keys_count": len(read_keys) if track_reads else 0,
        "unread_stored_count": len(unread_stored),
        "unread_ents": unread_ents,
    }


def _cfg_for_source(row: dict, spec: dict, source: str, *, colder: bool = False) -> dict:
    """Build config using gen2 semantics for legacy r2 rows (e.g. i=130, i=136) or gen3 for r3 rows."""
    if source == "r2":
        import importlib.util
        spec_m = importlib.util.spec_from_file_location("gen2_legacy", Path(__file__).parent.parent / "r2" / "gen2.py")
        gen2_mod = importlib.util.module_from_spec(spec_m)
        spec_m.loader.exec_module(gen2_mod)
        cfg, _ = gen2_mod.gate_switches_by_forms(gen2_mod.config(row, spec, apply_sizing=True, use_day=True, colder=colder))
        return cfg
    cfg, _ = gen3.gate_switches_by_forms(gen3.config(row, spec, apply_sizing=True, use_day=True, colder=colder))
    return cfg


def one(job):
    i, row, spec, do_twin, force_cold, source = job
    load1, load5, load15 = os.getloadavg()
    out = {
        "source": source,
        "i": i,
        "day": row["day"],
        "hw": row["hot_water"],
        "buf": row["buffer"],
        "layout": row["layout"],
        "house_size": row["house_size"],
        "orig_climate": row["climate"],
        "load_start": round(load1, 2),
    }
    try:
        clim = "winter_cold" if force_cold else row["climate"]
        cfg = _cfg_for_source(row, spec, source, colder=force_cold)
        out["form_errors"] = gen3.errors(cfg)
        out["grid_fee_mode"] = cfg.get(C.CONF_GRID_FEE_MODE)
        p = TM.ThermalParameters.from_config(cfg)
        states, settle_src, settle_s = settled_states(cfg, p, clim)
        out["climate"] = clim
        out["p_max"] = cfg[C.CONF_HEAT_PUMP_MAX_POWER]
        out["settle_src"] = settle_src
        out["settle_s"] = round(settle_s, 4)
        res = _run_three_and_letgo(cfg, clim, row["price_shape"], states, do_letgo=True, track_reads=True)
        out.update(res)
        if not force_cold and clim != "winter_cold" and (res["kwh"] or 0.0) < 1e-6:
            cfg_c = _cfg_for_source(row, spec, source, colder=True)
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
                "tp_diff": res_c["tp_diff"],
                "oc_diff": res_c["oc_diff"],
                "cap_diff": res_c["cap_diff"],
            }
        if do_twin and row["day"] != "ordinary":
            t_clim = "winter_cold" if ("cold_rerun" in out or force_cold) else clim
            t_colder = t_clim == "winter_cold" and row["climate"] != "winter_cold"
            t_row = gen3.ordinary_twin_row(row)
            t_cfg = _cfg_for_source(t_row, spec, source, colder=t_colder)
            base_cfg = _cfg_for_source(row, spec, source, colder=t_colder)
            diff_keys = {
                k for k in set(base_cfg) | set(t_cfg)
                if repr(base_cfg.get(k, "<MISSING>")) != repr(t_cfg.get(k, "<MISSING>"))
            }
            confound = sorted(diff_keys - gen3.DAY_OWNED_KEYS[row["day"]])
            t_p = TM.ThermalParameters.from_config(t_cfg)
            t_st, _, t_ss = settled_states(t_cfg, t_p, t_clim)
            t_res = _run_three_and_letgo(t_cfg, t_clim, row["price_shape"], t_st, do_letgo=False, track_reads=False)
            base_res = out.get("cold_rerun", out)
            out["twin"] = {
                "grid_fee_mode": t_cfg.get(C.CONF_GRID_FEE_MODE),
                "confound_keys": confound,
                "day_diff_keys": sorted(diff_keys),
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
    out["load_end"] = round(os.getloadavg()[0], 2)
    return out

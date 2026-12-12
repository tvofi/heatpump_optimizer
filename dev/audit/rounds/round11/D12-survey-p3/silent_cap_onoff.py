#!/usr/bin/env python3
"""D12-p3 lead 5: the pump's own silent-mode ceiling on a clamped (on/off) compressor whose p_min exceeds it.

Metric (one line): over_cap[arm] = planned steps (space + DHW, kW) of the published plan lying inside the configured
silent window whose total exceeds the silent ceiling max(fraction, 0.6) * p_max by more than 1 W; max_kw = the largest
such total.
Count key: HeatPumpOptimizerCoordinator._optimization_result.power_schedule / dhw_power_schedule (the plan production
published after one real _async_update_data cycle), and its predictive_info (any breach notice).
Instrumented: heatpump_optimizer.silent_mode:compose/caps (the ceiling), heatpump_optimizer.optimizer:_realize_draw ->
thermal_model:project_planned_levels/_onto_band (the clamped projection).
Arms (all: surfaces.py GEN plant + METERED_FREQ surface, silent window 00:00-23:59, fraction 0.6, p_max 3.5 -> cap 2.1 kW):
  onoff_hi  : compressor_modulation on_off, p_min 3.0 (> cap)    -- the lead
  onoff_lo  : compressor_modulation on_off, p_min 1.2 (< cap)    -- perturbation: p_min below the cap
  mod_hi    : compressor_modulation modulating, p_min 3.0        -- null: same plant, modulating
  onoff_hi_nosilent: on_off, p_min 3.0, no silent window         -- reference (what the plan does uncapped)
Command (repo root): PYTHONPATH=tests/hastub python3 <dir>/silent_cap_onoff.py [--rooms] [--nodhw]
Perturbation: p_min 3.0 -> 1.2 (on_off) and on_off -> modulating; over_cap must fall to 0 in both if the lead holds.
"""
import asyncio, importlib.util, logging, os, sys
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(k, "1")
sys.path[:0] = ["tests", "custom_components"]
ROOMS, NODHW = "--rooms" in sys.argv, "--nodhw" in sys.argv
sys.argv = sys.argv[:1]
spec = importlib.util.spec_from_file_location("s3surf", "dev/audit/rounds/round11/D12/s3/surfaces.py")
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
from harness import FakeState
from heatpump_optimizer import const as c
import numpy as np
logging.disable(logging.CRITICAL)

PMAX, FRAC = 3.5, 0.6
CAP = max(FRAC, c.CAPACITY_FLOOR_FRACTION) * PMAX
ARMS = {
    "onoff_hi": ("on_off", 3.0, True),
    "onoff_lo": ("on_off", 1.2, True),
    "onoff_2p2": ("on_off", 2.2, True),
    "mod_hi": ("modulating", 3.0, True),
    "onoff_hi_nosilent": ("on_off", 3.0, False),
}


def run(arm):
    mod, pmin, silent = ARMS[arm]
    base = dict(S.GEN_BASE)
    if NODHW:
        base = {k: v for k, v in base.items() if k not in (c.CONF_DHW_TANK_VOLUME, c.CONF_DHW_TEMP_ENTITY)}
        base[c.CONF_DHW_ENABLED] = False
    cfg = {**base, **S.METERED_FREQ, c.CONF_COMPRESSOR_MODULATION: mod,
           c.CONF_HEAT_PUMP_MIN_POWER: pmin, c.CONF_HEAT_PUMP_MAX_POWER: PMAX}
    if silent:
        cfg[c.CONF_SILENT_MODE_WINDOWS] = "00:00-23:59"
        cfg[c.CONF_SILENT_MODE_FRACTION] = FRAC
    states = {**S.GEN_STATES, **{k: FakeState(v.state, attributes=dict(v.attributes)) for k, v in S.METERED_STATES.items()}}
    if NODHW:
        states.pop("sensor.dhw", None)
    if ROOMS:
        cfg[c.CONF_ROOM_TEMPERATURE_ENTITIES] = ["climate.r1", "climate.r2"]
        states["climate.r1"] = FakeState("heat", attributes={"current_temperature": 20.1, "temperature": 21.0})
        states["climate.r2"] = FakeState("heat", attributes={"current_temperature": 20.6, "temperature": 21.0})
    hass, coord = S.build(cfg, states, entry_id=f"sc_{arm}_{ROOMS}_{NODHW}")
    asyncio.run(coord._async_update_data())
    r = coord._optimization_result
    sp = np.asarray(r.power_schedule, dtype=float)
    dh = np.asarray(r.dhw_power_schedule or np.zeros_like(sp), dtype=float)[: sp.size]
    tot = sp + dh
    over = tot > CAP + 1e-3
    info = {k: v for k, v in (r.predictive_info or {}).items() if "cap" in k or "breach" in k or "silent" in k}
    running = tot[tot > 1e-6]
    sub = int(np.sum((sp > 1e-6) & (dh <= 1e-6) & (sp < pmin - 1e-3))) if mod == "on_off" else 0
    print(f"   split {arm}: over-cap steps space-only={int(np.sum(over & (dh <= 1e-6)))} with-dhw={int(np.sum(over & (dh > 1e-6)))}"
          f" dhw_levels={sorted(set(np.round(dh[dh > 1e-6], 2)))[:4]} space_levels_overcap={sorted(set(np.round(sp[over], 2)))[:5]}"
          f" sub_floor_space_steps(on_off)={sub}")
    return int(over.sum()), float(tot.max(initial=0.0)), int(sp.size), info, sorted(set(np.round(running, 2)))[:6]


for arm in ARMS:
    n, mx, N, info, levels = run(arm)
    print(f"ARM {arm}\tover_cap={n}/{N} steps\tmax_total_kw={mx:.3f}\tcap_kw={CAP:.2f}\trunning_levels={levels}\tnotice={info}")
    print(f"RESULT over_cap_{arm}={n} count (max_kw={mx:.3f}, rooms={ROOMS}, nodhw={NODHW})")

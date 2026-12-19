#!/usr/bin/env python3
"""D12 k3 part A: compressor-modulation and pump-surface cells, every optional entity mapped and omitted.

Metric: `fail_cells` = cells failing the D12 usability bar after setup + one
real coordinator cycle: (a) the cycle raised, (b) no plan published
(`data["space_plan"]` empty) and no named refusal, (c) a service call to an
entity the config does not name (an invented actuator), (d) a frequency
invented: `data["freq_control"]["mode"]` not "unconfigured" with no
frequency entity/sensor, or any number.set_value on a frequency entity in a
cell without `freq_control_mode=control`, (e) a declared `on_off` compressor
planned at a level in (MIN_RUNNING_DRAW_KW, p_min), (f) `auto`/absent
resolving differently from the documented probe (frequency entity or
sensor -> modulating; switch+setpoint without frequency -> on/off; legacy
`clamp_planned_levels` true -> on/off, false -> modulating).
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D12/k3_A_cells.py [--perturb]
Expected (baseline, linux container): RESULT fail_cells=0 over every cell
  (exact count; cell totals printed as RESULT cells_<group>).
  --perturb (mock.patch thermal_model.declared_modulation -> None, so a
  declared on_off is ignored): fail_cells rises (on_off cells plan sub-minimum
  levels and auto-resolution checks for the legacy key fail).
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.
Instrumented: heatpump_optimizer.coordinator:HeatPumpOptimizerCoordinator._async_update_data,
  thermal_model:levels_clamped / declared_modulation / probe_install, and
  coordinator:_freq_view, via k3_cycle.run_cycle.
Count key: the dict `_async_update_data` returns (`schedule`, `space_plan`,
  `freq_control`), `optimizer.OptimizerConfig.clamp_planned_levels` on the
  coordinator, and `tests/harness.py:FakeServices.calls`.
Null control: tests/golden.py coord_all_features in the same harness (cell `null_all_features`).
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import itertools  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from unittest import mock  # noqa: E402

sys.path.insert(0, "dev/audit/rounds/round12/D12")
import k3_cycle as k  # noqa: E402
import golden  # noqa: E402
from heatpump_optimizer import thermal_model  # noqa: E402

PERTURB = "--perturb" in sys.argv

FREQ = {
    "none": ({}, {}),
    "ent_obs": ({"compressor_freq_entity": "number.hp_freq"}, {"number.hp_freq": ("45", {"min": 20, "max": 120})}),
    "ent_ctl": ({"compressor_freq_entity": "number.hp_freq", "freq_control_mode": "control"},
                {"number.hp_freq": ("45", {"min": 20, "max": 120})}),
    "ent_ctl_missing": ({"compressor_freq_entity": "number.hp_freq", "freq_control_mode": "control"}, {}),
    "ent_ctl_unavail": ({"compressor_freq_entity": "number.hp_freq", "freq_control_mode": "control"},
                        {"number.hp_freq": "unavailable"}),
    "sensor": ({"compressor_freq_sensor": "sensor.hp_freq"}, {"sensor.hp_freq": ("45", {"unit_of_measurement": "Hz"})}),
    "sensor_unavail": ({"compressor_freq_sensor": "sensor.hp_freq"}, {"sensor.hp_freq": "unavailable"}),
}
SW = {"none": ({}, {}),
      "switch": ({"heat_pump_switch_entity": "switch.hp"}, {"switch.hp": "on"}),
      "input_boolean": ({"heat_pump_switch_entity": "input_boolean.hp"}, {"input_boolean.hp": "on"}),
      "climate": ({"heat_pump_switch_entity": "climate.hp"}, {"climate.hp": ("heat", {"temperature": 21})}),
      "switch_missing": ({"heat_pump_switch_entity": "switch.hp"}, {})}
SP = {"none": ({}, {}), "number": ({"space_setpoint_entity": "number.sp"}, {"number.sp": ("35", {"min": 20, "max": 55})})}
MOD = {"absent": {}, "auto": {"compressor_modulation": "auto"}, "on_off": {"compressor_modulation": "on_off"},
       "modulating": {"compressor_modulation": "modulating"},
       "auto_legacy_true": {"compressor_modulation": "auto", "clamp_planned_levels": True},
       "auto_legacy_false": {"compressor_modulation": "auto", "clamp_planned_levels": False}}
DUTY = {"none": ({}, {}), "sensor": ({"heat_pump_duty_entity": "sensor.hp_duty"}, {"sensor.hp_duty": "heating"}),
        "select": ({"heat_pump_duty_entity": "select.hp_duty"},
                   {"select.hp_duty": ("heating", {"options": ["heating", "hot_water", "off"]})}),
        "missing": ({"heat_pump_duty_entity": "sensor.hp_duty"}, {})}
MODE = {"none": ({}, {}), "select": ({"heat_pump_mode_entity": "select.hp_mode"},
                                    {"select.hp_mode": ("Heating", {"options": ["Heating", "Hot water", "Off"]})})}


def expected_clamp(cfg):
    """The documented resolution (const.py CONF_COMPRESSOR_MODULATION, thermal_model docstrings)."""
    mode = cfg.get("compressor_modulation", "auto")
    if mode == "on_off":
        return True
    if mode == "modulating":
        return False
    legacy = cfg.get("clamp_planned_levels")
    if legacy is True:
        return True
    if legacy is False:
        return False
    freq = bool(cfg.get("compressor_freq_entity") or cfg.get("compressor_freq_sensor"))
    if freq:
        return False
    return bool(cfg.get("heat_pump_switch_entity") and cfg.get("space_setpoint_entity"))


def check(name, cfg, states, totals):
    r = k.run_cycle(cfg, states)
    reasons = []
    if not r["ok"]:
        reasons.append(f"raised {r['err']}")
    d = r["data"] or {}
    if r["ok"] and not k.plan_published(d) and not d.get("optimization_status"):
        reasons.append("no plan and no named refusal")
    named = {v for v in cfg.values() if isinstance(v, str) and "." in v}
    for dom, svc, eid in r["calls"]:
        ids = eid if isinstance(eid, list) else [eid]
        for e in ids:
            if e and e not in named:
                reasons.append(f"invented write {dom}.{svc} {e}")
            if e == cfg.get("compressor_freq_entity") and cfg.get("freq_control_mode") != "control":
                reasons.append("frequency written in observe")
    fc = d.get("freq_control") or {}
    has_freq = bool(cfg.get("compressor_freq_entity") or cfg.get("compressor_freq_sensor"))
    if r["ok"] and not has_freq and fc.get("mode") != "unconfigured":
        reasons.append(f"frequency invented: mode={fc.get('mode')}")
    if r["ok"] and not has_freq and (fc.get("recommended_hz") is not None or fc.get("reported_hz") is not None):
        reasons.append("frequency value invented")
    coord = r["coord"]
    if r["ok"]:
        p_min = float(coord._thermal_params.min_electrical_power)
        sub = [x for x in d.get("schedule") or []
               if thermal_model.MIN_RUNNING_DRAW_KW < float(x.get("power") or 0) < p_min - 1e-6]
        clamp = bool(coord._opt_config.clamp_planned_levels) if hasattr(coord, "_opt_config") else None
        if clamp is None:
            clamp = bool(getattr(getattr(coord, "_ctx", coord), "_opt_config").clamp_planned_levels)
        if cfg.get("compressor_modulation") == "on_off" and sub:
            reasons.append(f"on_off planned {len(sub)} sub-minimum steps")
        if clamp != expected_clamp(cfg):
            reasons.append(f"auto resolved clamp={clamp}, documented {expected_clamp(cfg)}")
    totals[name.split(":")[0]] = totals.get(name.split(":")[0], 0) + 1
    return reasons


def cells():
    for (m, f, s, p) in itertools.product(MOD, FREQ, SW, SP):
        cfg, st = dict(MOD[m]), {}
        for c, x in (FREQ[f], SW[s], SP[p]):
            cfg.update(c)
            st.update(x)
        yield f"modulation:{m}/freq={f}/sw={s}/sp={p}", cfg, st
    for (pdm, du, s, p, mo, m) in itertools.product(("off", "observe", "control"), DUTY,
                                                   ("none", "switch", "climate"), SP, MODE, ("auto", "on_off")):
        cfg = {"pump_duty_mode": pdm, "compressor_modulation": m, "dhw_tank_volume": 200.0,
               "dhw_temp_entity": "sensor.dhw"}
        st = {"sensor.dhw": "48"}
        for c, x in (DUTY[du], SW[s], SP[p], MODE[mo]):
            cfg.update(c)
            st.update(x)
        yield f"duty:{pdm}/duty={du}/sw={s}/sp={p}/mode={mo}/{m}", cfg, st
    yield "null_all_features:", dict(golden.coordinator_scenarios()["coord_all_features"]), {}


def main():
    t0, c0 = time.time(), time.process_time()
    totals, fails = {}, 0
    ctx = (mock.patch.object(thermal_model, "declared_modulation", lambda _c: None) if PERTURB
           else mock.patch.object(thermal_model, "__name__", thermal_model.__name__))
    with ctx:
        for name, cfg, st in cells():
            reasons = check(name, cfg, st, totals)
            if reasons:
                fails += 1
                print(f"FAIL {name}: {'; '.join(sorted(set(reasons)))[:300]}")
    for g, n in sorted(totals.items()):
        print(f"RESULT cells_{g}={n} cells")
    print(f"RESULT fail_cells={fails} cells")
    k.footer(t0, c0)


if __name__ == "__main__":
    main()

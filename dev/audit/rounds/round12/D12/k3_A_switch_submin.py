#!/usr/bin/env python3
"""D12 k3 part A: a power-switch-only install gets a modulating plan the switch cannot deliver.

Metric: `switched_submin` = number of plan steps (next 24 h) for which the
step tick's supply command (`pump_arbiter.step_supply`, evaluated at each
step's start on the published plan) switches a CONFIGURED power switch ON
while the planned space+DHW draw lies in (MIN_RUNNING_DRAW_KW, p_min) -- a
sub-minimum duty-cycle average that a switched compressor runs at >= p_min
for the whole step. `gap_kwh` = sum over those steps of (p_min - p) * dt.
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D12/k3_A_switch_submin.py
Expected (baseline, linux container): switch_only_cold=2 (gap ~0.155 kWh),
  switch_only_mild=4 (gap ~0.84 kWh; shoulder forecast +3 degC); every perturbed arm and both null controls = 0 (exact counts).
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.
Instrumented: heatpump_optimizer.thermal_model:InstallCapability.can_duty_cycle
  (via levels_clamped -> OptimizerConfig.clamp_planned_levels), driven through
  coordinator:HeatPumpOptimizerCoordinator._async_update_data, and read back
  through pump_arbiter:step_supply.
Count key: the plan the coordinator publishes (`coord._optimization_result`)
  and the supply bool `pump_arbiter.step_supply` returns for each step -- the
  value the switch write receives, never an input attribute.
Perturbations (each must drive the count to 0):
  --add-setpoint   map space_setpoint_entity (a write surface that does not
                   change what the compressor can do)
  --on-off         compressor_modulation=on_off
  --monotone       mock.patch InstallCapability.can_duty_cycle so a switch
                   without frequency cannot duty-cycle (the fix's rule)
Null controls: tests/golden.py coord_all_features (no switch: 0) and
  coord_all_features + switch + setpoint (0).
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import sys  # noqa: E402
import time  # noqa: E402
from datetime import timedelta  # noqa: E402
from unittest import mock  # noqa: E402

sys.path.insert(0, "dev/audit/rounds/round12/D12")
import k3_cycle as k  # noqa: E402
import golden  # noqa: E402  (tests/ on path via k3_cycle)
from heatpump_optimizer import boost, pump_arbiter, thermal_model  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

SWITCH = ({"heat_pump_switch_entity": "switch.hp"}, {"switch.hp": "on"})
SETPOINT = ({"space_setpoint_entity": "number.sp"}, {"number.sp": ("35", {"min": 20, "max": 55})})


def _mild(_hass, coord):
    for row in coord._weather_forecast:
        row["temperature"] = 3.0


def measure(cfg, states, mild=False):
    r = k.run_cycle(cfg, states, before=_mild if mild else None)
    if not r["ok"]:
        return None, None, r["err"]
    coord = r["coord"]
    res = coord._optimization_result
    p_min = float(coord._thermal_params.min_electrical_power)
    switched = bool(cfg.get("heat_pump_switch_entity"))
    boosts = boost.held_for(coord)
    dt_h = 0.25
    n, gap = 0, 0.0
    dt_util.freeze(k.FROZEN_NOW)  # the plan's own clock: unfrozen, a January plan reads stale
    try:
        inp = coord.arbiter_inputs()
        dhw = list(getattr(res, "dhw_power_schedule", None) or [])
        base = k.FROZEN_NOW.replace(minute=(k.FROZEN_NOW.minute // 15) * 15, second=0, microsecond=0)
        for i, p in enumerate(list(res.power_schedule)[:96]):
            now = base + timedelta(minutes=15 * i) + timedelta(seconds=1)
            on = pump_arbiter.step_supply(inp, boosts, now)
            tot = float(p) + (float(dhw[i]) if i < len(dhw) else 0.0)
            if switched and on and thermal_model.MIN_RUNNING_DRAW_KW < tot < p_min - 1e-6:
                n += 1
                gap += (p_min - tot) * dt_h
    finally:
        dt_util.freeze(None)
    return n, gap, None


def _merge(*parts):
    cfg, st = {}, {}
    for c, s in parts:
        cfg.update(c)
        st.update(s)
    return cfg, st


def main():
    t0, c0 = time.time(), time.process_time()
    arms = []
    for wx in ("cold", "mild"):
        mild = wx == "mild"
        cfg, st = _merge(SWITCH)
        arms.append((f"switch_only_{wx}", cfg, st, mild, None))
        cfg, st = _merge(SWITCH, SETPOINT)
        arms.append((f"perturb_add_setpoint_{wx}", cfg, st, mild, None))
        cfg, st = _merge(SWITCH, ({"compressor_modulation": "on_off"}, {}))
        arms.append((f"perturb_on_off_{wx}", cfg, st, mild, None))
        cfg, st = _merge(SWITCH)
        arms.append((f"perturb_monotone_{wx}", cfg, st, mild, "monotone"))
        cfg, st = _merge(SWITCH, ({"heat_pump_switch_entity": "climate.hp"}, {"climate.hp": ("heat", {"temperature": 21})}))
        st.pop("switch.hp", None)
        arms.append((f"climate_switch_only_{wx}", cfg, st, mild, None))
        af = dict(golden.coordinator_scenarios()["coord_all_features"])
        arms.append((f"null_all_features_{wx}", af, {}, mild, None))
        cfg, st = _merge((af, {}), SWITCH, SETPOINT)
        arms.append((f"null_all_features_switch_setpoint_{wx}", cfg, st, mild, None))

    orig = thermal_model.InstallCapability.can_duty_cycle

    def monotone(self):
        if not self.frequency and "frequency" not in self.writes and "switch" in self.writes:
            return False
        return orig(self)

    for name, cfg, st, mild, patch in arms:
        if patch == "monotone":
            with mock.patch.object(thermal_model.InstallCapability, "can_duty_cycle", monotone):
                n, gap, err = measure(cfg, st, mild)
        else:
            n, gap, err = measure(cfg, st, mild)
        if err:
            print(f"{name}: ERROR {err}")
            print(f"RESULT {name}=-1 steps")
            continue
        print(f"RESULT {name}={n} steps")
        print(f"RESULT {name}_gap_kwh={gap:.3f} kWh")
    k.footer(t0, c0)


if __name__ == "__main__":
    main()

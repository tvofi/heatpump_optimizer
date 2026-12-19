"""V2 own harness, D2-k2-4.  From the worktree root:
  PYTHONPATH=tests/hastub:. python3 SCR/own/D2-k2-4.py [--perturb]
Metric (own): on synthetic 3-step plans [both step (s, w), space-only (s), space-only (s+w)]
over s, w in {1.5, 2, 3, 4} kW, flow and return units, auto/modulating: the commanded
space energy of the both step's heating leg = pump_arbiter._map_inputs(...).level_kw x
heating-leg minutes (duty_legs.plan_legs) / 60, over the plan's s x dt; and whether the
written heating-leg water set-point (pump_arbiter._flow_target(inp, 'space', now)) equals
the one a space-only step at s writes rather than the one at s+w (the leg model's level).
Null: the space-only step at s: ratio 1.  --perturb: _step_kw returns s+w on a step where
both channels run (step-scoped)."""
import os, sys
from datetime import timedelta, timezone
from types import SimpleNamespace
sys.path[:0] = ["tests/hastub", "tests", "custom_components", "."]
import numpy as np
from harness import FakeHass, FakeState
from heatpump_optimizer import pump_arbiter as pa, duty_legs, thermal_model as tm
from heatpump_optimizer.plan_step import plan_step_index
from profiles import house
from golden import START
T0 = START.replace(tzinfo=timezone.utc)
ENT = {"heat_pump_switch_entity": "switch.hp", "space_setpoint_entity": "number.sp",
       "heat_pump_power_entity": "sensor.p", "heat_pump_supply_temp_entity": "sensor.s",
       "heat_pump_return_temp_entity": "sensor.r", "pump_duty_mode": "control"}
if "--perturb" in sys.argv:
    def _sk(result, now):
        i = plan_step_index(result, now)
        s = list(result.power_schedule)[i]; w = list(result.dhw_power_schedule or [0.0] * 99)[i]
        both = s > tm.MIN_RUNNING_DRAW_KW and w > tm.MIN_RUNNING_DRAW_KW
        return float(s + w) if both else float(s)
    pa._step_kw = _sk
tot_pr = tot_cm = 0.0; mism = n = 0; null_dev = 0.0
for unit in ("flow", "return"):
    for mod in ("auto", "modulating"):
        cfg = dict(house(), **ENT, space_setpoint_unit=unit, compressor_modulation=mod)
        params = tm.ThermalParameters.from_config(cfg); model = tm.ThermalModel(params)
        for s in (1.5, 2.0, 3.0, 4.0):
            for w in (1.5, 2.0, 3.0, 4.0):
                if s + w > params.max_electrical_power: continue
                space = [s, s, s + w]; dhw = [w, 0.0, 0.0]
                legs = duty_legs.plan_legs(np.array(space), np.array(dhw), None)
                if len(legs[0]) != 2: continue
                hass = FakeHass({"number.sp": FakeState("30", attributes={"min": 20, "max": 60, "step": 0.5}),
                                 "sensor.r": FakeState("30"), "sensor.s": FakeState("33")})
                stamps = [T0 + timedelta(minutes=15 * i) for i in range(3)]
                plan = SimpleNamespace(timestamps=stamps, power_schedule=space, dhw_power_schedule=dhw,
                                       duty_floor_kw=None, solve_band=None, optimal_setpoints=[21.0] * 3)
                st = SimpleNamespace(outdoor_temperature=0.0, room_temperature=21.0, dhw_temperature=50.0,
                                     space_start_hysteresis_k=None)
                inp = pa.ArbiterInputs(hass=hass, config=cfg, mode="auto", plan=plan, plan_stale=False,
                                       entry_released=False, state=st, thermal=model, params=params,
                                       action={}, measured_power_kw=None, disinfecting=False)
                at = [stamps[i] + timedelta(minutes=1) for i in range(3)]
                lv = [pa._map_inputs(inp, t, False).level_kw for t in at]
                fl = [pa._flow_target(inp, "space", t) for t in at]
                hm = sum(m for nm, m in legs[0] if nm == "space")
                pr, cm = s * 0.25, lv[0] * hm / 60.0
                tot_pr += pr; tot_cm += cm; n += 1
                mism += int(abs(fl[0] - fl[2]) > 1e-9)
                null_dev = max(null_dev, abs(lv[1] * 15 / 60 - s * 0.25))
                if s == 2.0 and w == 2.0:
                    print(f"# {unit}/{mod} s=2 w=2: level={lv[0]:.3f} leg_min={hm:.2f} flow_both={fl[0]:.2f} "
                          f"flow_at_s={fl[1]:.2f} flow_at_s+w={fl[2]:.2f}")
print(f"RESULT both_cases={n} commanded_over_priced={tot_cm / tot_pr:.4f} ratio  "
      f"(shortfall {1 - tot_cm / tot_pr:.4f})")
print(f"RESULT heating_leg_setpoint_differs_from_combined_level={mism} of {n}")
print(f"RESULT null_space_only_abs_dev_kwh={null_dev:.2e}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")

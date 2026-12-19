#!/usr/bin/env python3
"""V2 independent measure for D12-k3-2 (verifier v-k3-2).

Part 1: enumerate InstallCapability over every subset of the write surface
{switch, setpoint, frequency-write} (no sensors), read can_duty_cycle and
levels_clamped, and count edge violations of BOTH monotone directions over
S subset S' (one surface added):
  inc_viol: can(S) and not can(S')   (adding a write surface removes ability)
  dec_viol: can(S') and not can(S)   (the finder's stated property violated)
Part 2: solve the optimizer directly (profiles.house, two weather profiles)
with clamp_planned_levels = levels_clamped(cfg) for the config under test,
then read the plan through pump_arbiter.step_supply at EVERY MINUTE of each
step. Metric: sub_steps = steps whose total planned draw lies in (0.1, p_min)
and on_min/total_min = minutes step_supply returns True inside those steps
(intra-step duty split would show on_frac < 1); gap = sum (p_min - p) * 0.25.
Perturbation: monotone rule (switch w/o frequency -> cannot duty-cycle)
patched in memory. Null: switch + setpoint (already clamped).
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D12/vk32_independent.py
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import itertools
import sys
from datetime import datetime, timedelta
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
import numpy as np  # noqa: E402
from profiles import house, prices, weather, solve_inputs  # noqa: E402
from heatpump_optimizer import thermal_model as tm, pump_arbiter  # noqa: E402
from heatpump_optimizer.const import MODE_AUTO  # noqa: E402
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState  # noqa: E402

SURF = {
    "switch": {"heat_pump_switch_entity": "switch.hp"},
    "setpoint": {"space_setpoint_entity": "number.sp"},
    "frequency": {"compressor_freq_entity": "number.freq", "freq_control_mode": "control"},
}


def cfg_for(names, extra=None):
    c = {}
    for n in names:
        c.update(SURF[n])
    c.update(extra or {})
    return c


def part1():
    subsets = [frozenset(s) for r in range(4) for s in itertools.combinations(SURF, r)]
    can = {}
    for s in subsets:
        cap = tm.probe_install(cfg_for(s))
        can[s] = bool(cap.can_duty_cycle())
        print(f"  writes={sorted(cap.writes)!s:40} can_duty_cycle={can[s]} levels_clamped={tm.levels_clamped(cfg_for(s))}")
    inc = dec = 0
    for s in subsets:
        for t in subsets:
            if s < t and len(t - s) == 1:
                if can[s] and not can[t]:
                    inc += 1
                    print(f"  inc_viol: {sorted(s)} -> {sorted(t)}")
                if can[t] and not can[s]:
                    dec += 1
                    print(f"  dec_viol: {sorted(s)} -> {sorted(t)}")
    return inc, dec


START = datetime(2026, 1, 15, 0, 0)


def solve(clamp, wx):
    hc = house()
    params = ThermalParameters.from_config(hc)
    oc = OptimizationConfig(horizon_hours=24, time_step_minutes=15,
                            target_temp=hc["target_temperature"], min_temp=hc["min_temperature"],
                            max_temp=hc["max_temperature"], clamp_planned_levels=clamp)
    p = prices("winter_typical", START)
    out, wind, rain, sol = weather(wx, START)
    st = ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(out[0]),
                      upper_floor_temperature=21.0, lower_floor_temperature=21.0, dhw_temperature=50.0,
                      dhw_hours_since_legionella=20.0, buffer_tank_temperature=40.0)
    opt = HeatPumpOptimizer(ThermalModel(params), oc)
    res = opt.optimize(inputs=solve_inputs(initial_state=st, prices=p, outdoor_temps=out, wind_speeds=wind,
                                           precipitation=rain, solar_radiation=sol, start_time=START))
    return res, float(params.min_electrical_power)


class NoBoost:
    def full_block(self, now=None):
        return False

    def active(self, ch, now):
        return False


def part2(cfg, wx, label):
    clamp = tm.levels_clamped(cfg)
    res, pmin = solve(clamp, wx)
    inp = SimpleNamespace(mode=MODE_AUTO, plan_stale=False, plan=res, action={})
    ps = list(res.power_schedule)
    dhw = list(getattr(res, "dhw_power_schedule", None) or [0.0] * len(ps))
    stamps = list(res.timestamps)
    n = on_min = tot_min = 0
    gap = 0.0
    for i, p in enumerate(ps[:96]):
        tot = float(p) + float(dhw[i])
        if tm.MIN_RUNNING_DRAW_KW < tot < pmin - 1e-6:
            n += 1
            gap += (pmin - tot) * 0.25
            for m in range(15):
                now = stamps[i] + timedelta(minutes=m, seconds=1)
                tot_min += 1
                on_min += bool(pump_arbiter.step_supply(inp, NoBoost(), now))
    print(f"RESULT {label}: clamp={clamp} p_min={pmin} sub_steps={n} on_min={on_min}/{tot_min} gap_kwh={gap:.3f}")
    return n, on_min, tot_min, gap


def main():
    print("Part 1 (enumeration, compressor_modulation absent)")
    inc, dec = part1()
    print(f"RESULT enum inc_viol={inc} dec_viol={dec}")
    orig = tm.InstallCapability.can_duty_cycle

    def monotone(self):
        if not self.frequency and "frequency" not in self.writes and "switch" in self.writes:
            return False
        return orig(self)

    with mock.patch.object(tm.InstallCapability, "can_duty_cycle", monotone):
        inc2, dec2 = part1()
    print(f"RESULT enum_perturbed inc_viol={inc2} dec_viol={dec2}")
    print("Part 2 (direct solve + step_supply per minute)")
    for wx in ("winter_mild", "shoulder"):
        part2(cfg_for(["switch"]), wx, f"switch_only_{wx}")
        with mock.patch.object(tm.InstallCapability, "can_duty_cycle", monotone):
            part2(cfg_for(["switch"]), wx, f"perturb_monotone_{wx}")
        part2(cfg_for(["switch", "setpoint"]), wx, f"null_switch_setpoint_{wx}")
    with open("/proc/loadavg") as f:
        print("RESULT load1=" + f.read().split()[0])


if __name__ == "__main__":
    main()

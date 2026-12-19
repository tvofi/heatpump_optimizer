"""D2 M2 priced-inputs-surface, the space draw of a both step: the priced
space power against the space level the arbiter commands, over the leg the
step's space duty is actually served in.

Metric (one line): per (unit x modulation) cell, over the five climates' 24 h
DHW plans (HeatPumpOptimizer.optimize, built as m2_priced_surface.py builds
them), on every step duty_legs.plan_legs splits into a hot-water leg and a
heating leg ("both" step):
  priced_kwh    = power_schedule[k] * dt                  (what the objective prices and books)
  commanded_kwh = level_kw * heating_leg_minutes / 60     (level_kw = pump_arbiter._map_inputs(...).level_kw,
                  the level the heating leg's water set-point maps and the power-feedback loop
                  drives the metered draw to, pump_arbiter._nudged; minutes from duty_legs.plan_legs)
  both_shortfall = sum(priced_kwh - commanded_kwh) / sum(priced_kwh) over both steps.
  On an indoor target no level is written (pump_arbiter._space_target writes the planned room):
  the cell's arm is the null arm and reports n/a.
Null control: the same quantity over space-only steps (one heating leg of the whole step): 0.
Count key: the level pump_arbiter._map_inputs returns for the step and the leg minutes
duty_legs.plan_legs returns, i.e. the values the seams deliver.

Instrumented symbols: heatpump_optimizer.pump_arbiter:_map_inputs (-> _level_kw, _step_kw),
heatpump_optimizer.pump_arbiter:_flow_target, heatpump_optimizer.duty_legs:plan_legs,
heatpump_optimizer.optimizer:HeatPumpOptimizer.optimize.

Command:  PYTHONPATH=tests/hastub:. python3 dev/audit/rounds/round12/D2/m2_priced_bothstep.py
Expected (sound): both_shortfall == 0 +- 1e-9 on every water-unit cell.
Perturbation: pump_arbiter._step_kw returns the step's space plus hot-water draw
  (one line) -> both_shortfall falls to ~0.
Baseline SHA 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: shared linux sandbox.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import sys
import time
from datetime import timedelta, timezone
from types import SimpleNamespace
sys.path[:0] = ["tests/hastub", "tests", "custom_components", "."]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np

from harness import FakeHass, FakeState
from heatpump_optimizer import pump_arbiter as pa
from heatpump_optimizer import duty_legs
from heatpump_optimizer import thermal_model as tm
from m2_priced_surface import CLIMATES, UNITS, MODS, cell_cfg, fingerprint, solve
from golden import START

T0 = START.replace(tzinfo=timezone.utc)
#: --partload D: configure heat_pump_cop_partload_derate = D and also report
#: both_partload_overstate = sum over both steps of the space+hot-water heat the
#: model books (cop * heat_per_cop_kw at each channel's own draw, the simulation's
#: and heat_price's rule) over the heat at the combined level the legs run at
#: (duty_legs / delivered_space: "it runs at level space + dhw"), minus 1.
PARTLOAD = float(sys.argv[sys.argv.index("--partload") + 1]) if "--partload" in sys.argv else None


def arbiter_inputs(cfg, res, model, outdoor):
    hass = FakeHass({"number.sp": FakeState("30", attributes={"min": 20, "max": 60, "step": 0.5})})
    stamps = [T0 + timedelta(minutes=15 * i) for i in range(len(res.power_schedule))]
    plan = SimpleNamespace(timestamps=stamps, power_schedule=list(res.power_schedule),
                           dhw_power_schedule=list(res.dhw_power_schedule or []),
                           duty_floor_kw=getattr(res, "duty_floor_kw", None), solve_band=None,
                           optimal_setpoints=list(res.optimal_setpoints))
    state = SimpleNamespace(outdoor_temperature=outdoor, room_temperature=21.0, dhw_temperature=50.0,
                            space_start_hysteresis_k=None)
    return pa.ArbiterInputs(hass=hass, config=cfg, mode="auto", plan=plan, plan_stale=False,
                            entry_released=False, state=state, thermal=model, params=model.params,
                            action={}, measured_power_kw=None, disinfecting=False), stamps


def main():
    c0, th0 = time.process_time(), time.thread_time()
    for unit in UNITS:
        for mod in MODS:
            cfg = cell_cfg(unit, mod)
            if PARTLOAD is not None:
                cfg["heat_pump_cop_partload_derate"] = PARTLOAD
            _, _, tp, oc = fingerprint(cfg)
            pl_book = pl_comb = 0.0
            n_drop, drop_kwh = 0, 0.0
            pr_b = cm_b = pr_s = cm_s = 0.0
            n_both = n_space = 0
            worst = 0.0
            best = 1.0
            climates_hit = set()
            for climate in CLIMATES:
                opt, res, pr, dt = solve(tp, oc, climate)
                space = np.asarray(res.power_schedule, float)
                dhw = np.asarray(res.dhw_power_schedule or np.zeros_like(space), float)
                legs = duty_legs.plan_legs(space, dhw, getattr(res, "duty_floor_kw", None))
                inp, stamps = arbiter_inputs(cfg, res, opt.model, float(res.outdoor_temps[0]))
                for k, lg in enumerate(legs):
                    names = [n for n, m in lg]
                    heat_minutes = sum(m for n, m in lg if n == "space")
                    if "space" not in names and space[k] > tm.MIN_RUNNING_DRAW_KW:
                        n_drop += 1  # a both step collapsed onto hot water: no heating leg at all
                        drop_kwh += space[k] * dt
                    if "space" not in names or space[k] <= tm.MIN_RUNNING_DRAW_KW:
                        continue
                    now = stamps[k] + timedelta(minutes=1)
                    if not pa._flow_unit(cfg):
                        level = None
                    else:
                        level = pa._map_inputs(inp, now, False).level_kw
                        assert pa._flow_target(inp, "space", now) is not None
                    priced = space[k] * dt
                    commanded = None if level is None else level * heat_minutes / 60.0
                    if len(lg) == 2 and "dhw" in names:
                        p = opt.model.params
                        tot = space[k] + dhw[k]
                        pl_book += float(tm.heat_per_cop_kw(p, space[k])) + float(tm.heat_per_cop_kw(p, dhw[k]))
                        pl_comb += (space[k] + dhw[k]) * float(tm.partload_factor(p, tot))
                        n_both += 1
                        pr_b += priced
                        if commanded is not None:
                            cm_b += commanded
                            worst = max(worst, (priced - commanded) / priced)
                            best = min(best, (priced - commanded) / priced)
                            climates_hit.add(climate)
                    elif names == ["space"]:
                        n_space += 1
                        pr_s += priced
                        if commanded is not None:
                            cm_s += commanded
            tag = f"{unit}_{mod}"
            water = pa._flow_unit(cfg)
            print(f"RESULT {tag}_partload_derate={opt.model.params.cop_partload_derate}")
            print(f"RESULT {tag}_both_partload_overstate={(pl_book / pl_comb - 1.0) if pl_comb else 0.0:.4f} ratio")
            print(f"RESULT {tag}_both_steps={n_both} count")
            print(f"RESULT {tag}_space_dropped_steps={n_drop} count ({drop_kwh:.4f} kWh priced, no heating leg)")
            print(f"RESULT {tag}_both_priced_kwh={pr_b:.4f} kWh")
            if water:
                print(f"RESULT {tag}_both_commanded_kwh={cm_b:.4f} kWh")
                print(f"RESULT {tag}_both_shortfall={(pr_b - cm_b) / pr_b if pr_b else 0.0:.4f} ratio")
                print(f"RESULT {tag}_both_worst_step_shortfall={worst:.4f} ratio")
                print(f"RESULT {tag}_both_least_step_shortfall={best if n_both else 0.0:.4f} ratio "
                      f"(climates={','.join(sorted(climates_hit))})")
                print(f"RESULT {tag}_null_space_only_shortfall={(pr_s - cm_s) / pr_s if pr_s else 0.0:.2e} ratio "
                      f"(steps={n_space})")
            else:
                print(f"RESULT {tag}_both_shortfall=n/a (indoor target writes no level)")
    cpu, th = time.process_time() - c0, time.thread_time() - th0
    print(f"RESULT thread_factor={cpu / max(th, 1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=" + next((l.split()[1] for l in open('/proc/vmstat') if l.startswith('pswpin')), 'na'))


if __name__ == "__main__":
    main()

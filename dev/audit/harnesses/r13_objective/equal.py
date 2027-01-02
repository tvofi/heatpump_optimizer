"""What the published settlement says of a house run by the reference's own thermostat from the measured start: the saving has to be 0.

DOB=arms python3 equal.py OUT.jsonl. One solve per house and day; its settlement is then asked about the reference's own walk in place of the plan's.
The reference walked has the pump of the arm (with the tank's share taken off where the arm does), so the one thing read is how the two starts are settled.
"""
import json
import sys
import numpy as np
import lived
from concurrent.futures import ProcessPoolExecutor


def one(job):
    from dataclasses import replace
    from heatpump_optimizer import optimizer as O
    from heatpump_optimizer.optimizer import HeatPumpOptimizer as H
    seen = {}
    true = H._settle_horizon

    def asked(self, h, weather, targets, base_end, end, base_cost, dhw_caps=None):
        if "x" not in seen:
            at = h.initial_state
            if at.wood_tank_temperature is not None:
                at = replace(at, wood_tank_temperature=O._NO_WOOD_TANK_C)
            held, held_end = self._compute_baseline_power(weather, h.initial_state, h.dt, targets, step_hours=h.step_hours)
            own, own_end = self._compute_baseline_power(weather, h.initial_state, h.dt, targets, start=at, step_hours=h.step_hours)
            pay = self._energy_cost_fn(h.money_prices, h.dt)
            held_end, own_end = (replace(e, dhw_temperature=base_end.dhw_temperature, wood_tank_temperature=h.initial_state.wood_tank_temperature) for e in (held_end, own_end))
            seen["x"] = (float(pay(held)), float(pay(own)), float(true(self, h, weather, targets, held_end, own_end, float(pay(held)), dhw_caps)))
        return true(self, h, weather, targets, base_end, end, base_cost, dhw_caps=dhw_caps)
    H._settle_horizon = asked
    try:
        lived.one(job)
    finally:
        H._settle_horizon = true
    held, own, settled = seen["x"]
    return dict(house=job[0], day=job[1], held=held, own=own, settled=settled, saving_sek=held - own - settled)


if __name__ == "__main__":
    a = dict(mode="plan", step=15, every=30, hours=24, day_temp=21.0, by_target=False, label="equal")
    jobs = [(h, d, 0, a) for d in ("cold", "mild", "spring", "flat", "tariff", "negative") for h in lived.houses()]
    with ProcessPoolExecutor(2) as ex, open(sys.argv[1], "w") as f:
        for r in ex.map(one, jobs):
            f.write(json.dumps(r) + "\n")
            f.flush()

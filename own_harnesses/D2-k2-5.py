"""V2 own harness, D2-k2-5.  From the worktree root:
  PYTHONPATH=tests/hastub:. python3 SCR/own/D2-k2-5.py [--perturb]
Metric (own): over synthetic both steps, w in {1.5,2,3,4,5} kW and s from 0.15 to 3.0 kW
(s+w <= 6), floor None (duty-cycle) and floor 1.0 (clamped): the count of steps
whose duty_legs.plan_legs legs carry no 'space' leg while the space share the plan
prices (duty_legs.availability(space, dhw, lost=0), 1.0 where it returns None, times
delivered_space's booked draw) is > 0; also the priced-but-unserved space kWh, and the
mirror (no 'dhw' leg while w > 0).  --perturb: duty_legs.SPLIT_MIN_MINUTES = 0 in memory."""
import os, sys
sys.path[:0] = ["tests/hastub", "tests", "custom_components", "."]
import numpy as np
from heatpump_optimizer import duty_legs
if "--perturb" in sys.argv:
    duty_legs.SPLIT_MIN_MINUTES = 0.0
tot = {}
for floor in (None, 1.0):
    n = drop = mirror = 0; kwh = 0.0
    for w in (1.5, 2.0, 3.0, 4.0, 5.0):
        for s in np.arange(0.15, 3.0001, 0.05):
            if s + w > 6.0 or (floor is not None and s < floor): continue  # a clamped install ships no sub-floor level
            space, dhw = np.array([0.0, s, 0.0]), np.array([0.0, w, 0.0])
            legs = duty_legs.plan_legs(space, dhw, floor)[1]
            av = duty_legs.availability(space, dhw, 0.0, floor)
            a = 1.0 if av is None else float(av[1])
            booked = float(duty_legs.delivered_space(space, dhw, np.array([1.0, a, 1.0]), floor)[1])
            names = [nm for nm, _ in legs]
            n += 1
            if "space" not in names and booked > 0:
                drop += 1; kwh += booked * 0.25
            if "dhw" not in names:
                mirror += 1
    print(f"RESULT floor{floor} both_cases={n} space_priced_no_heating_leg={drop} unserved_space_kwh={kwh:.4f} "
          f"dhw_no_leg_mirror={mirror}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")

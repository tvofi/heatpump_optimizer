"""P2: a heat-led pump (it delivers the heat the plan priced) through a cold spell at its own maximum, then ordinary weather.
The plan re-prices each ask on the learned scale; an hour that wants all it can get asks the configured maximum.
What does the heat-ask probe say, does the answer last, and where does the scale end?
args: spell days, days after, share of running intervals at the maximum in the spell, true scale, learned before, the pump's own
maximum over the configured one, seeds"""
import sys
from datetime import datetime, timedelta, timezone
import numpy as np
import homeassistant.util.dt as dt
from plants import _t2_coord
from harness import learners_of
from heatpump_optimizer import draw_range as dr, thermal_model as tm
import heatpump_optimizer as pkg

real = dt.now
NOISE = 0.02


def run(spell, after, share, true, start, top, seed, after_share=0.1):
    c = _t2_coord(dhw_enabled=False, heat_pump_power_entity="sensor.kw", heat_pump_max_power=3.0, heat_pump_min_power=0.8)
    L = learners_of(c)
    p = c._thermal_params
    L._apply_cop_scale(start)
    rng = np.random.default_rng(seed)
    t = datetime(2027, 1, 5, tzinfo=timezone.utc)
    nameplate = tm.ThermalModel(tm.ThermalParameters.from_config(dict(c._config)))
    first, marks, states = None, [], set()
    for i in range((spell + after) * 48):
        cold = i < spell * 48
        out = (-12.0 if cold else 0.0) + 3.0 * np.sin((i % 48 / 2 - 9) / 24 * 2 * np.pi)
        cop = c._thermal_model.compute_cop(out)
        cop_true = nameplate.compute_cop(out) * true
        if rng.random() < (share if cold else after_share):
            need = 1.5 * 3.0 * cop_true
        else:
            need = rng.uniform(0.35, 0.9) * 3.0 * cop_true
        ask = float(np.clip(need / cop, 0.8, 3.0))
        draw = float(np.clip(ask * cop / cop_true, 0.8, 3.0 * top)) * (1 + NOISE * rng.standard_normal())
        c._current_state = tm.ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=float(out))
        c._current_action = {"power": ask, "dhw_power": 0.0}
        c._measured_power = draw
        dt.now = lambda now=t + timedelta(minutes=30 * i): now
        dr.fold(c._accuracy.draw, draw, (ask, 0.0), p, frozen=False, distorted=False, defrost=False)
        L._learn_cop(c._accuracy.draw)
        states.add(dr.ask_evidence(c._accuracy.draw))
        if first is None and L.measured_cop.scale_response != "pending":
            first = round(i / 48, 1), L.measured_cop.scale_response
        if i % (48 * 10) == 48 * 10 - 1:
            marks.append(round(L.cop_scale, 3))
    dt.now = real
    return marks, first, L.measured_cop.scale_response, sorted(states)


if __name__ == "__main__":
    spell, after, share, true, start, top = (float(a) for a in sys.argv[1:7])
    seeds = [int(s) for s in sys.argv[7].split(",")]
    print(pkg.__file__.split("/")[-4], f"spell {spell:.0f} d at share {share}, then {after:.0f} d; true {true}, before {start}, configured 1.0, top {top}: scale every 10 days, first verdict (day), verdict at the end, evidence seen")
    for s in seeds:
        print("  seed", s, run(int(spell), int(after), share, true, start, top, s), flush=True)

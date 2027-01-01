"""D2.M3 terminal-credit where a quarter or more of the window is priced below zero.

Metric: neg_credit = the objective's end_heat term T and the published deferred_energy_cost at the plan's end S, beside
dJ = J(S) - J(S_cap), the true next window (48 h, m4-shape shoulder prices, with or without the negative hours) solved
from S and from S with every credited store at its cap: a cold end that costs money next day must not be credited.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3/m3_negrefill.py [--perturb]
Expected at 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894 (linux x86-64): sign_violations = all negative-refill cells.
Key: the scored term and the solved continuation. --perturb floors production's _refill_price at 0: violations go to 0.
Null control: the same cells with 0 and 4 negative hours (refill price positive): no violation.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from dataclasses import replace
from datetime import timedelta
if "--perturb" in sys.argv:
    _r = O._refill_price
    O._refill_price = lambda p: max(0.0, _r(p))
ATTR = {"room": "room_temperature", "slab": "slab_temperature", "upper": "upper_floor_temperature",
        "lower": "lower_floor_temperature", "buffer": "buffer_tank_temperature"}
spec = []
_o = O._terminal_row_cost
def hook(*a, **k):
    out = _o(*a, **k); spec.append(out[1]); return out
O._terminal_row_cost = hook


def inp(b, state, p, start, wx=1):
    t = lambda a: np.tile(a, len(p) // 96)
    return G.solve_inputs(initial_state=state, prices=p, outdoor_temps=t(b["outdoor"]), wind_speeds=t(b["wind"]),
                          precipitation=t(b["rain"]), solar_radiation=t(b["solar"]), start_time=start)


viol = null = 0
vals = []
h = (np.arange(96) / 4 + G.START.hour) % 24
for wx in ("shoulder", "winter_mild", "summer_cool"):
    for two in (False, True):
        for neg in (0, 4, 8):
            b = G.make(two_zone=two, dhw=False, price_profile="shoulder", weather_profile=wx)
            plain = np.array(b["prices"]); p = plain.copy()
            p[(h >= 8) & (h < 8 + neg)] = -0.12
            spec.clear()
            rec = solve(b["optimizer"], inp(b, b["state"], p, G.START))
            _, _, objs, S, _ = adopted(rec)
            sc = []; objs[1](np.array(rec.result.power_schedule), scored=sc)
            T = sc[0].terms[("end_heat", "")]
            lift = {ATTR[s]: c for _, s, c in spec[-1] if getattr(S, ATTR[s]) < c}
            djs = []
            for nxt in (p, plain):
                j = []
                for st in (S, replace(S, **lift)):
                    o2 = O.HeatPumpOptimizer(b["optimizer"].model, replace(b["optimizer"].config, horizon_hours=48))
                    r2 = o2.optimize(inputs=inp(b, st, np.tile(nxt, 2), G.START + timedelta(days=1)))
                    j.append((r2.objective_value, r2.predicted_cost))
                djs.append((j[0][0] - j[1][0], j[0][1] - j[1][1]))
            bad = T < -1e-6 and djs[1][0] > 0
            viol += bad and neg == 8
            null += bad and neg < 8
            if neg == 8:
                vals.append((T, rec.result.deferred_energy_cost, djs[1][0]))
            print(f"CELL {wx} two={int(two)} neg_h={neg} T={T:.3f} deferred={rec.result.deferred_energy_cost:.3f} savings={rec.result.predicted_savings:.2f} "
                  f"dJ_same={djs[0][0]:.3f} dJ_plain={djs[1][0]:.3f} dMoney_same={djs[0][1]:.3f} dMoney_plain={djs[1][1]:.3f}", flush=True)
print(f"RESULT sign_violations={viol} of {len(vals)} cells\nRESULT null_violations={null} of 12 cells")
print(f"RESULT most_negative_T={min(v[0] for v in vals):.3f} currency\nRESULT most_negative_deferred={min(v[1] for v in vals):.3f} currency")
print(f"RESULT max_dJ_plain={max(v[2] for v in vals):.3f} currency")
footer()

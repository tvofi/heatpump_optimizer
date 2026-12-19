"""V2 own harness, D2-k2-3.  From the worktree root:
  PYTHONPATH=tests/hastub:. python3 SCR/own/D2-k2-3.py [--perturb tankcop|bucketedge]
Metric (own): (i) round-trip ratio = heat the plan's own law (thermal_model.delivered_heat_kw
at simulate_step's COP, flow_temp=tank on a throttling plant) yields at the production cap
(coordinator._capacity_caps) / the heat_kw the production fold (_fold_capacity_envelope) was
fed for that bucket at nameplate; reported as min and share of capped steps < 0.99.
(ii) end to end: full optimize() (tests/golden.make, winter_cold, winter_typical prices,
UA 0.30, buffer tank at TANK) with power_caps_extra = those caps vs none: room
degree-steps below min_temperature (sum of max(0, 17 - T_room) per step) and min T_room.
Evidence is fed at each forecast step's own outdoor (shift 0) or 1.5 K colder (shift 1.5), five times (>= CAPACITY_MIN_SAMPLES)."""
import os, sys
sys.path[:0] = ["tests/hastub", ".", "tests"]
from types import SimpleNamespace
from unittest import mock
import numpy as np
from custom_components.heatpump_optimizer import coordinator as coord
from custom_components.heatpump_optimizer.thermal_model import ThermalModel, delivered_heat_kw
import golden
Coord = coord.HeatPumpOptimizerCoordinator
PERT = sys.argv[sys.argv.index("--perturb") + 1] if "--perturb" in sys.argv else None
_tank = [None]
_orig = ThermalModel.compute_cop
def _cop(self, o, humidity=None, flow_temp=None):
    if sys._getframe(1).f_code.co_name == "_capacity_caps":
        if PERT == "tankcop" and flow_temp is None and self.params.cop_flow_carnot:
            flow_temp = _tank[0]
        if PERT == "bucketedge":
            o = float(np.floor(o / 3.0) * 3.0)
    return _orig(self, o, humidity, flow_temp)
if PERT:
    ThermalModel.compute_cop = _cop

def case(valve, tank, hum=None, ua=0.30, shift=0.0):
    over = {"mixing_valve_mode": "manual" if valve else "none"}
    b = golden.make(weather_profile="winter_cold", price_profile="winter_typical", config_overrides=over,
                    param_overrides={"heat_loss_coefficient": ua},
                    state_overrides={"buffer_tank_temperature": tank})
    opt = b["optimizer"]; p = opt.model.params; m = opt.model
    assert p.cop_flow_carnot == valve
    pmax = p.max_electrical_power
    ctx = SimpleNamespace(_config=SimpleNamespace(capacity_curve_enabled=True), _thermal_params=p,
                          _current_state=SimpleNamespace(outdoor_temperature=0.0))
    s = SimpleNamespace(_ctx=ctx, _capacity_envelope={}, _measured_power=pmax, _thermal_model=m)
    s._commanded_power = lambda: pmax
    fed = {}
    for _ in range(5):
        for o in np.asarray(b["outdoor"]) - shift:
            ctx._current_state.outdoor_temperature = float(o)
            h = float(delivered_heat_kw(p, m.compute_cop(float(o), humidity=hum, flow_temp=tank if valve else None), pmax))
            Coord._fold_capacity_envelope(s, h / pmax, h)
            k = int(np.floor(o / 3.0)); fed[k] = max(fed.get(k, 0.0), h)
    _tank[0] = tank
    caps = Coord._capacity_caps(s, b["outdoor"], None, ThermalModel(p), None)
    ratios = []
    if caps is not None:
        for o, c in zip(b["outdoor"], caps):
            if c < pmax - 1e-9:
                h = float(delivered_heat_kw(p, m.compute_cop(float(o), humidity=hum, flow_temp=tank if valve else None), c))
                ratios.append(h / s._capacity_envelope[int(np.floor(o / 3.0))][0])
    def solve(c):
        r = opt.optimize(inputs=golden.solve_inputs(initial_state=b["state"], prices=b["prices"],
            outdoor_temps=b["outdoor"], wind_speeds=b["wind"], precipitation=b["rain"],
            solar_radiation=b["solar"], start_time=golden.START, power_caps_extra=c))
        tr = np.asarray(r.room_temp_trajectory, float)
        return float(np.maximum(0.0, 17.0 - tr).sum()), float(tr.min()), float(np.sum(r.power_schedule) * 0.25)
    capped = solve(caps); free = solve(None)
    tag = f"{'valve' if valve else 'direct'}.tank{tank:g}.shift{shift:g}"
    rr = np.array(ratios) if ratios else np.array([1.0])
    print(f"RESULT {tag}.roundtrip_min={rr.min():.4f} capped_steps={len(ratios)} share_lt_0.99={np.mean(rr < 0.99):.3f} "
          f"mean_cap={np.mean(caps) if caps is not None else pmax:.3f}")
    print(f"RESULT {tag}.degree_steps_below_floor capped={capped[0]:.3f} nocap={free[0]:.3f} "
          f"min_room capped={capped[1]:.2f} nocap={free[1]:.2f} kwh capped={capped[2]:.2f} nocap={free[2]:.2f}")

print(f"# perturb={PERT}")
for valve, tank, sh in ((True, 45.0, 0.0), (True, 55.0, 0.0), (False, 45.0, 0.0), (False, 45.0, 1.5)):
    case(valve, tank, shift=sh)
print(f"RESULT load1={os.getloadavg()[0]:.2f}")

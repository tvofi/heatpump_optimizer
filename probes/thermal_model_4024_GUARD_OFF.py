"""Probe: thermal_model.py:4024 GUARD_OFF in ThermalModel.simulate_step (single-zone `if n_sub == 1:` -> `if False:`).

Command (from the wt root):
  OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 <scratchpad>/out/probes/thermal_model_4024_GUARD_OFF.py
Instrumented: ThermalModel.simulate_step on default single-zone parameters (n_sub == 1), unvalved and
  behind a throttling mixing valve (first of mixing_valve.THROTTLING_MODES), three electrical powers,
  one 15-min step each. Counts ThermalModel.compute_cop calls (a wrapper on the loaded class) -- the
  production-call channel tests/stress.py meters -- and reads the returned state and step ledgers.
Metric keys: state_equal_to_orig = the returned room/slab/buffer temps and _step_buffer_refused /
  _step_source_kw bitwise equal to the unmutated module's; cop_calls_unvalved / cop_calls_throttled =
  compute_cop calls over the three steps.
Arms: orig, mutant, null (comment-only edit).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mut  # noqa: E402
from heatpump_optimizer import mixing_valve  # noqa: E402

F = "custom_components/heatpump_optimizer/thermal_model.py"
L = 4024
OLD = "        if n_sub == 1:"
ARMS = {"orig": None, "mutant": "        if False:", "null": OLD + "  # probe-null"}
MODE = sorted(mixing_valve.THROTTLING_MODES)[0]

def run(mod, mode):
    calls = [0]
    real = mod.ThermalModel.compute_cop
    def counting(self, *a, **k):
        calls[0] += 1
        return real(self, *a, **k)
    mod.ThermalModel.compute_cop = counting
    params = mod.ThermalParameters(mixing_valve_mode=mode) if mode else mod.ThermalParameters()
    model = mod.ThermalModel(params)
    out = []
    for pw in (0.0, 1.5, 3.0):
        s = model.simulate_step(mod.ThermalState(room_temperature=20.5, slab_temperature=23.0, outdoor_temperature=-3.0,
                                                 buffer_tank_temperature=38.0), pw, -3.0, dt_hours=0.25)
        out.append((s.room_temperature, s.slab_temperature, s.buffer_tank_temperature,
                    model._step_buffer_refused, model._step_source_kw))
    mod.ThermalModel.compute_cop = real
    return out, calls[0]

ref = {m: run(_mut.load(F, L, OLD, None), m)[0] for m in (None, MODE)}
for arm, new in ARMS.items():
    mod = _mut.load(F, L, OLD, new)
    (su, cu), (st, ct) = run(mod, None), run(mod, MODE)
    print(f"RESULT {arm}.state_equal_to_orig={su == ref[None] and st == ref[MODE]} "
          f"cop_calls_unvalved={cu} cop_calls_throttled={ct} (mode={MODE})")

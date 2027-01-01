"""What the instant kinds learn when a 6-minute defrost (ended before the read) falls every <every> half hours, by interval. True COP correction is 1 (delivered heat in clean minutes is the model's).
COMMAND: PYTHONPATH=tests/hastub python3 longint.py <step half hours> <every> [window]  window: refuse only a defrost in the last 30 min of the sample (perturbation)"""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D7/s2")
import m3_learner_freeze as M
from datetime import timedelta
step, every = int(sys.argv[1]), int(sys.argv[2])
if len(sys.argv) > 3:
    real = M.C._freeze_facts
    def facts(co, since=None):
        now = M.dt_mod.now(); return real(co, since if since is None else max(since, now - timedelta(minutes=30)))
    M.C._freeze_facts = facts
r = M.Rig(heat_pump_supply_temp_entity="sensor.supply", heat_pump_thermal_power_entity="sensor.heat", optimization_interval=30.0 * step)
for i in range(240 // step):
    r.cycle()
    for j in range(step): r.interval(r.hold(), [("defrost", 8 + (r.i * 7) % 12, 14 + (r.i * 7) % 12)] if every and r.i % every == every - 1 else [])
L = r.co._learned; fb = L.flow_bias
b = {k: (round(v, 2) if isinstance(v, float) else v) for k, v in vars(fb).items() if not k.startswith("_") and isinstance(v, (int, float))} if hasattr(fb, "__dict__") else {}
print(f"{30 * step:3d} min, defrost every {every * 30:3d}: cycles {240 // step} cop folds {L.cop_samples:3d} scale {L.cop_scale:.4f} envelope {sum(v[1] for v in L.capacity_envelope.values())} flow {[ (k, getattr(fb, k)) for k in ('samples','count','n') if hasattr(fb, k)]} {b}")

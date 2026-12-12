#!/usr/bin/env python3
"""D12-p3 lead 4: the two-zone published lower set-point, optimizer.py Optimizer._zone_setpoints
(lower = min + p_norm*(span + 1.0), upper = min + p_norm*span, span = max_temp - min_temp),
published as current_action["lower_setpoint"] -> lower_floor_setpoint (entity.zone_setpoint_attributes).

Metric (one line): over_max[arm] = max over the horizon of (lower_setpoint - max_temp) returned by the
real _zone_setpoints in a real HeatPumpOptimizerCoordinator._async_update_data solve (K, >0 = the
published lower set-point exceeds the user's configured maximum); gain[arm] = (lower-min)/(upper-min)
on steps with upper > min; pub_lower/pub_upper = the published current_action values.
Count key: the values _zone_setpoints returned (wrapped, not re-implemented) and data["current_action"].
Arms: lower_emitter floor (null: the "slab" store is a screed) vs radiators (store is the radiator loop),
same plant otherwise: GEN_BASE + presets.derive(BuildingPreset(two_zone=True, lower_emitter=X)),
two_zone_mode on, lower-floor thermometer mapped.
Command (repo root): PYTHONPATH=tests/hastub python3 <dir>/lower_setpoint_emitter.py [--max T] [--rooms]
Perturbation: lower_emitter (floor -> radiators) is the lead's axis; --max moves span (23 -> 25 moves
gain 1.25 -> 1.167) so the instrument is shown to respond; emitter does not move it.
"""
import asyncio, importlib.util, logging, os, sys
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(k, "1")
sys.path[:0] = ["tests", "custom_components"]
argv = sys.argv[1:]
def opt(n, d):
    return float(argv[argv.index(n) + 1]) if n in argv else d
MAXT, ROOMS = opt("--max", 23.0), "--rooms" in argv
sys.argv = sys.argv[:1]
spec = importlib.util.spec_from_file_location("s3surf", "dev/audit/rounds/round11/D12/s3/surfaces.py")
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
from harness import FakeState
from heatpump_optimizer import const as c, presets, optimizer as opt_mod
logging.disable(logging.CRITICAL)

CAP = []
_orig = opt_mod.HeatPumpOptimizer._zone_setpoints if hasattr(opt_mod, "HeatPumpOptimizer") else None
cls = next(v for v in vars(opt_mod).values() if isinstance(v, type) and "_zone_setpoints" in vars(v))
_orig = cls._zone_setpoints
def wrapped(self, power):
    up, lo = _orig(self, power)
    CAP.append((self.config.min_temp, self.config.max_temp, list(up), list(lo)))
    return up, lo
cls._zone_setpoints = wrapped
# keep the solve in this interpreter so the wrapper sees it (the worker would re-import the module)
from heatpump_optimizer import coordinator as cm
cm._run_in_process = lambda fn, args: fn(*args)

def run(emitter):
    CAP.clear()
    derived = presets.derive(presets.BuildingPreset(two_zone=True, lower_emitter=emitter, heated_area_m2=140.0))
    cfg = {**S.GEN_BASE, **derived, "max_temperature": MAXT, c.CONF_LOWER_EMITTER: emitter,
           c.CONF_TWO_ZONE_MODE: "on", c.CONF_LOWER_FLOOR_TEMP_ENTITY: "sensor.lower"}
    states = {**S.GEN_STATES, "sensor.lower": S.T(20.6)}
    if ROOMS:
        cfg[c.CONF_ROOM_TEMPERATURE_ENTITIES] = ["climate.r1", "climate.r2"]
        for r, t in (("climate.r1", 20.1), ("climate.r2", 20.6)):
            states[r] = FakeState("heat", attributes={"current_temperature": t, "temperature": 21.0})
    hass, coord = S.build(cfg, states, entry_id=f"lse_{emitter}_{MAXT}_{ROOMS}")
    asyncio.run(coord._async_update_data())
    data = asyncio.run(coord._async_update_data())
    act = data.get("current_action") or {}
    mn, mx, up, lo = CAP[-1]
    over = max(l - mx for l in lo)
    gains = [(l - mn) / (u - mn) for u, l in zip(up, lo) if u - mn > 0.5]
    full = sum(1 for u in up if abs(u - mx) < 0.05)
    return dict(two_zone=data.get("two_zone_enabled"), over=over, gain=(min(gains), max(gains)) if gains else None,
                full_steps=full, n=len(lo), pub_lower=act.get("lower_setpoint"), pub_upper=act.get("upper_setpoint"),
                max_lower=max(lo), rpf=derived.get("radiator_power_fraction"), slab_mass=derived["slab_thermal_mass"])

for em in (presets.EMITTER_FLOOR, presets.EMITTER_RADIATORS):
    r = run(em)
    print(f"CELL emitter={em} {r}")
    print(f"RESULT over_max[{em}]={r['over']:.2f} K")
    print(f"RESULT gain_min[{em}]={r['gain'][0]:.3f} ratio" if r['gain'] else f"RESULT gain_min[{em}]=nan ratio")
    print(f"RESULT pub_lower[{em}]={r['pub_lower']} degC (pub_upper={r['pub_upper']})")
    print(f"RESULT full_power_steps[{em}]={r['full_steps']} count of {r['n']}")
print(f"# max_temp={MAXT} rooms={ROOMS}")

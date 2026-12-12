#!/usr/bin/env python3
"""D12-p3 item 4, lead 1: the curve learner on an install with no heat-curve surface.

Metric (one line): per arm, bias_k = coordinator.data["heat_curve"]["bias_k"] after 21 simulated comfortable
days fed through the real HeatPumpOptimizerCoordinator._track_curve_comfort, and applied = the change the
bias makes to what production sends (the curve write's value, bias on minus bias zeroed) through the real
async_publish_current_action.
Count key: coord._curve_learner.bias / coordinator data (what production published) and FakeHass.services.calls.
Arms: nosurf (no ECL110 topic, no curve entity: the lead), offset (a number offset curve entity: null
control, where the bias must reach the write), nosurf_rooms (room list mapped).
Perturbation: CONF_CURVE_LEARNING_ENABLED False -> bias_k 0 in every arm.
Command (repo root): PYTHONPATH=tests/hastub python3 <dir>/curve_learner_no_surface.py [--learning-off]"""
import asyncio, importlib.util, logging, os, sys
from datetime import timedelta
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(k, "1")
sys.path[:0] = ["tests", "custom_components"]
OFF = "--learning-off" in sys.argv
sys.argv = sys.argv[:1]
spec = importlib.util.spec_from_file_location("s3surf", "dev/audit/rounds/round11/D12/s3/surfaces.py")
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
from harness import FakeState
from heatpump_optimizer import const as c
from homeassistant.util import dt as dt_util
logging.disable(logging.CRITICAL)
def arm(name, extra_cfg, extra_states):
    cfg = {**S.GEN_BASE, **extra_cfg, c.CONF_CURVE_LEARNING_ENABLED: not OFF}
    states = {**S.GEN_STATES, **extra_states}
    hass, coord = S.build(cfg, states, entry_id=f"cl_{name}")
    data = asyncio.run(coord._async_update_data())
    t0 = dt_util.now().replace(hour=12, minute=0, second=0, microsecond=0)
    for d in range(22):
        coord._current_state.room_temperature = 22.5   # comfortably above the 19 C floor every day
        coord._track_curve_comfort(t0 + timedelta(days=d))
    data = asyncio.run(coord._async_update_data())
    bias = (data or {}).get("heat_curve", {}).get("bias_k")
    def sent():
        n0 = len(hass.services.calls)
        coord._current_action = {**(coord._current_action or {}), "displace_value": 0.0}
        from heatpump_optimizer import heat_curve as hc
        hc.state_for(coord.entry).written = None
        asyncio.run(coord.async_publish_current_action())
        return [(d, s, (p or {}).get("value")) for d, s, p in hass.services.calls[n0:] if d in ("number", "input_number", "mqtt")]
    w_bias = sent()
    keep = coord._curve_learner.bias; coord._curve_learner.bias = 0.0
    w_zero = sent()
    coord._curve_learner.bias = keep
    vb = w_bias[-1][2] if w_bias else None; vz = w_zero[-1][2] if w_zero else None
    applied = (vb - vz) if (vb is not None and vz is not None) else 0.0
    print(f"CELL {name}\tbias_k={bias}\twrites_with_bias={w_bias}\twrites_bias_zeroed={w_zero}\tapplied_k={applied}")
    return bias or 0.0, applied
nb, na = arm("nosurf", {}, {})
ob, oa = arm("offset", {c.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.curve_off", c.CONF_HEAT_CURVE_TARGET_KIND: "offset"},
             {"number.curve_off": FakeState("2", attributes={"unit_of_measurement": "°C", "min": -4, "max": 4, "step": 1})})
rb, ra = arm("nosurf_rooms", {c.CONF_ROOM_TEMPERATURE_ENTITIES: ["climate.r1"]},
             {"climate.r1": FakeState("heat", attributes={"current_temperature": 22.5, "temperature": 21.0})})
print(f"RESULT learned_unapplied_arms={int(nb < 0 and na == 0) + int(rb < 0 and ra == 0)} count (learning_off={OFF})")
print(f"RESULT null_offset_applied_k={oa} value")

#!/usr/bin/env python3
"""V2 consequence probe for D12-k3-1: does the span's heat_kw move the house learner's residual?

Metric: d_room_K = predicted room (the house learner's zone, coordinator._learned_zone_temperature)
after coordinator._replay_step with measured_heat_kw=CONTAM minus with TRUE, same start state,
for a 1-h span; and the resulting fold_house_heat_loss scale step difference.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D12/v/vk31_replay.py
"""
import sys, dataclasses
sys.path.insert(0, "custom_components")
from heatpump_optimizer import coordinator as cm
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
from heatpump_optimizer.fabric_learning import fold_house_heat_loss

TRUE, CONTAM = 3.0, 7.0
fields = {f.name for f in dataclasses.fields(ThermalState)}
def state(p):
    kw = dict(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=-3.0, solar_radiation=0.0)
    for k in ("upper_floor_temperature", "lower_floor_temperature"):
        if k in fields: kw[k] = 21.0
    for k in ("upper_slab_temperature", "lower_slab_temperature"):
        if k in fields: kw[k] = 24.0
    return ThermalState(**{k: v for k, v in kw.items() if k in fields})

for label, over in (("single_zone", {}), ("two_zone", {"two_zone_enabled": True})):
    p = dataclasses.replace(ThermalParameters(), **over)
    m = ThermalModel(p)
    for dt in (1.0, 0.25):
        out = {}
        for q in (TRUE, CONTAM):
            r = cm._replay_step(m, state(p), 0.0, -3.0, (0.0, 0.0), dt, 2.0, q)
            out[q] = cm._learned_zone_temperature(r, p)
        d = out[CONTAM] - out[TRUE]
        obs = out[TRUE]  # observed room = truth (replay with the true heat)
        s_true = fold_house_heat_loss(1.0, p, obs - out[TRUE], 24.0, dt)
        s_cont = fold_house_heat_loss(1.0, p, obs - out[CONTAM], 24.0, dt)
        print(f"{label} dt={dt}h room(true)={out[TRUE]:.5f} room(contam)={out[CONTAM]:.5f} "
              f"scale_true={s_true and round(s_true[1],5)} scale_contam={s_cont and round(s_cont[1],5)}")
        print(f"RESULT {label}_dt{dt}_d_room_K={d:+.5f}")

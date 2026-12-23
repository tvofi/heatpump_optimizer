#!/usr/bin/env python3
"""D2.M5 covariate-moved, learner-clamps, power-entity-own-estimate, tank-fall-after-charge, draw-range-censored.

METRICS (one CELL line per identity cell, RESULT lines for the counted ones):
  stale_offset_K  : charging offset the coordinator prices at after a reload on ANOTHER supply (flow) or
                    tank entity, minus the offset the new sensor pair truly has. KEY: _flow_bias.charge_fields.
  samples_to_1K   : charging samples of the new sensor until that offset is within 1 K of the truth.
  cop_err         : compute_cop_dhw at the stale charging outlet over the true outlet, minus 1.
Command (repository root):
  PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/rounds/round12/D2/s3-catchup/m5_cells.py
Perturbation: --void drops the stored flow_bias on the reload (the void the heat-loss learners get from
  heat_loss_entity_voids): stale_offset_K goes to the prior's own error and samples_to_1K to the learner's minimum.
Null control: covariate=none (same entities): the learned offset is right and carries. Baseline c9e0387c.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, asyncio, sys, time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
ROOT = Path(__file__).resolve().parents[6]
for _p in ("tests/hastub", "custom_components", "tests"):
    sys.path.insert(0, str(ROOT / _p))
import numpy as np
from harness import FakeEntry, FakeHass, FakeState
from profiles import house
from heatpump_optimizer import coordinator as cm, draw_range as dr, fabric_learning as fl, flow_lift, const
from heatpump_optimizer.thermal_model import ThermalParameters, probe_install, heat_loss_basis
from heatpump_optimizer.valve_store import charging_outlet_c


class Store:
    saved = None
    async def async_save(self, d): self.saved = d
    async def async_load(self): return self.saved
    async def async_wait_for_read(self): return None


BASE = dict(house(two_zone=False, dhw=True), indoor_temp_entity="sensor.in", outdoor_temp_entity="sensor.out",
            dhw_temp_entity="sensor.tank", heat_pump_supply_temp_entity="sensor.supply",
            heat_pump_power_entity="sensor.meter", heat_pump_min_power=1.0, heat_pump_max_power=5.0)
MOVES = {"none": {}, "indoor": {"indoor_temp_entity": "sensor.in2"}, "outdoor": {"outdoor_temp_entity": "sensor.out2"},
         "flow": {"heat_pump_supply_temp_entity": "sensor.supply2"}, "tank": {"dhw_temp_entity": "sensor.tank2"}}


def coord(cfg, store=None, states=None):
    c = cm.HeatPumpOptimizerCoordinator(FakeHass(states or {}), FakeEntry(data=cfg))
    if store: c._thermal_learning_store = store
    return c


def offset(c):
    p = c._thermal_params
    f = c._flow_bias.charge_fields(flow_lift.charge_offset_priors(True, p.dhw_store.combi, p.pump_max_outlet_c))
    return f["charge_offset_dhw_k"]


def moved(cov, bias_old, true_k, void):
    """Learn behind a sensor that reads bias_old K off, move it to a true one, reload through the store."""
    c = coord(BASE, Store())
    c._apply_house_heat_loss_scale(1.3); c._house_heat_loss_samples = 400
    for _ in range(96):
        c._flow_bias.observe_temps(50.0 + true_k + bias_old); c._flow_bias.fold_charge(1.0, .05, None, 50.0, None)
    asyncio.run(c._async_save_thermal_learning())
    st = c._thermal_learning_store
    if void: st.saved = {k: v for k, v in st.saved.items() if k != "flow_bias"}
    n = coord(dict(BASE, **MOVES[cov]), st); asyncio.run(n._async_load_thermal_learning())
    stale = offset(n) - true_k
    m = n._thermal_model
    cop = float(np.mean([m.compute_cop_dhw(t, float(charging_outlet_c(50.0, offset(n), None))) /
                         m.compute_cop_dhw(t, 50.0 + true_k) - 1 for t in (-10., 0., 7.)]))
    k = 0
    while abs(offset(n) - true_k) > 1.0 and k < 400:
        n._flow_bias.observe_temps(50.0 + true_k); n._flow_bias.fold_charge(1.0, .05, None, 50.0, None); k += 1
    return n, stale, cop, k


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--void", action="store_true"); a = ap.parse_args()
    tp, tt = time.process_time(), time.thread_time()
    for cov in MOVES:
        n, stale, cop, k = moved(cov, 0.0 if cov == "none" else 6.0 if cov in ("flow", "tank") else 0.0, 8.0, a.void)
        print(f"CELL covariate-moved covariate={cov} house_scale={n._house_heat_loss_scale:.3f} house_samples={n._house_heat_loss_samples} "
              f"stale_offset_K={stale:+.2f} dhw_cop_err={cop:+.4f} samples_to_1K={k}")
    grid = [(b, t) for b in (-5., -3., 3., 6., 9.) for t in (6., 10.)]
    rows = [moved("flow", b, t, a.void)[1:] for b, t in grid]
    ks, ce = [r[2] for r in rows], [abs(r[1]) for r in rows]
    print(f"RESULT samples_to_1K_mean={np.mean(ks):.1f} count min={min(ks)} max={max(ks)} drop_most_favourable={np.mean(sorted(ks)[:-1]):.1f} cells={len(ks)}")
    print(f"RESULT abs_cop_err_mean={np.mean(ce):.4f} ratio min={min(ce):.4f} max={max(ce):.4f} drop_most_favourable={np.mean(sorted(ce)[:-1]):.4f}")

    # learner-clamps: zero evidence, then a value on its clamp walks off it
    p = ThermalParameters(heat_loss_coefficient=.2, room_thermal_mass=6., internal_gains=.3, two_zone_enabled=False)
    t0 = datetime(2026, 1, 15, tzinfo=timezone.utc)
    z = fl.fold_joint_heat_loss_and_gains(fl.JointGainsMoments(), 1.0, None, p, t0, 0.0, 20.0, .25)
    ch, cp = flow_lift.ChargeOffset(25.0), flow_lift.CouplingShare()
    print(f"CELL learner-clamps evidence=zero joint={z} charge_offset={ch.offset_k(10.0)} (prior 10.0) coupling={cp.phi()} "
          f"empty_store_scale={coord(BASE)._house_heat_loss_scale} cop_scale={coord(BASE)._cop_scale}")
    mo, sc, pr = fl.JointGainsMoments(), 3.0, [0.9] * 24
    for i in range(3000):
        dT = 20 + 6 * np.sin(2 * np.pi * i / 200); g = pr[i % 24]
        r = ((.3 - g) - (.2 - .2 * sc) * dT) * .25 / 6
        out = fl.fold_joint_heat_loss_and_gains(mo, sc, pr, p, t0 + timedelta(hours=i % 24), float(r), float(dT), .25)
        if out: sc, pr = out
    for _ in range(96): ch.observe(90.0, 50.0)
    hi = ch.offset_k(10.0)
    for _ in range(96): ch.observe(58.0, 50.0)
    for _ in range(96): cp.observe_share(9.0)
    hp = cp.phi()
    for _ in range(96): cp.observe_share(.4)
    print(f"CELL learner-clamps evidence=on_clamp joint_from_3.0_and_0.9kW=({sc:.4f}, {np.mean(pr):.4f}) want (1, 0.3) "
          f"charge_offset={hi}->{ch.offset_k(10.0)} coupling={hp}->{cp.phi():.3f}")

    # power-entity-own-estimate
    for name, ent in (("metered", "sensor.meter"), ("pump_estimate", "sensor.pump_estimated_power")):
        cfg = dict(BASE, heat_pump_power_entity=ent); cfg.pop("heat_pump_supply_temp_entity")
        c = coord(cfg); seen = []
        c._commanded_power = lambda: 2.0; c._commanded_split = lambda: (2.0, 0.0)
        c._current_action = {"power": 2.0, "space_power": 2.0}; c._measured_power = 1.7; c._current_state.outdoor_temperature = 8.0
        arng = np.random.default_rng(5)
        for _ in range(400):  # the meter reads 85 % of an ask that spans the range: the draw follows the ask
            ask = arng.uniform(1.0, 5.0); c._accuracy.draw.observe(.85 * ask, ask, 1.0, 5.0)
        for _ in range(200):
            c._learn_measured_cop(c._accuracy.draw); seen.append(c._measured_cop.refusal)
        i = probe_install(cfg)
        print(f"CELL power-entity-own-estimate power_source={name} basis={heat_loss_basis(cfg)} cop_estimated={i.cop_estimated} "
              f"cop_scale={c._cop_scale:.4f} measured_cop_rows={len(getattr(c._measured_cop, 'samples', ()) or ())} health_baselines={len(c._cop_baseline)} cop_samples={c._cop_samples} refusals={sorted({str(s) for s in seen})}")

    # draw-range-censored: a pump that modulates 1.5..5 kW behind a configured 1..5
    rng = np.random.default_rng(3); BP = coord(BASE)._thermal_params
    for name, hi_ask in (("uncensored", 5.0), ("censored_at_minimum_power", 1.5)):
        d = dr.DrawRange()
        for _ in range(400):
            ask = rng.uniform(1.0, hi_ask); d.observe(max(1.5, ask), ask, 1.0, 5.0)
        print(f"CELL draw-range-censored samples={name} engaged={d.engaged} planned={d.planned(1.0, 5.0)} floor_kw={d.floor_kw} "
              f"solve_top_kw={dr.solve_band(d, BP, probe_install(BASE), 0.0, applies_floor=True).max_kw} learned_top={d.learned_max_kw(0.0)} at_floor(1.5)={dr.at_running_floor(d, 1.5)}")
    # the ceiling store fed runs censored at the floor: coordinator refuses them through Sample.CEILING
    d = dr.DrawRange()
    print(f"CELL draw-range-censored ceiling_store at_running_floor(cfg_min 1.0): 1.0->{dr.at_running_floor(SimpleNamespace(config=(1., 5.), floor_kw=None), 1.0)} 3.0->{dr.at_running_floor(SimpleNamespace(config=(1., 5.), floor_kw=None), 3.0)}")

    # tank-fall-after-charge: whole coordinator state updates over a charge that dips the probe 4 K, combi stores and the plain tank
    from homeassistant.util import dt as dt_util
    real = dt_util.now
    path = [(50.0, 0), (50.0, 1), (46.0, 1), (46.5, 1), (50.0, 1), (54.0, 0), (54.0, 0), (53.9, 0), (53.9, 0), (53.8, 0)]
    for typ in (None, "external_station", "internal_coil", "tank_in_tank"):
        cfg = dict(BASE, buffer_tank_volume=750.0, buffer_max_temperature=70.0, buffer_tank_temp_entity="sensor.buf", mixing_valve_mode="manual")
        if typ: cfg.update({const.CONF_DHW_COMBI_TANK_ENABLED: True, const.CONF_DHW_COMBI_TANK_TYPE: typ})
        st = {"sensor.in": FakeState("21.0", unit="°C"), "sensor.out": FakeState("2.0", unit="°C"), "sensor.buf": FakeState("50", unit="°C"),
              "sensor.supply": FakeState("55", unit="°C"), "sensor.meter": FakeState("2.0", unit="kW"), "sensor.tank": FakeState("50", unit="°C")}
        c = coord(cfg, Store(), st); booked = []; calls = 0
        lr = c._dhw_learner; fold = lr.draw_stats.fold; take = lr.draw_stats.take_back; dyn = lr.async_learn_dynamics; net = [0.0]
        def f(now, label, e, **k):
            net[0] += e; return fold(now, label, e, **k)
        def tb(e):
            r = take(e); net[0] -= r; return r
        async def dy(*x, **k):
            nonlocal calls; calls += 1; return await dyn(*x, **k)
        lr.draw_stats.fold, lr.draw_stats.take_back, lr.async_learn_dynamics = f, tb, dy
        try:
            t0 = datetime(2026, 1, 20, 7, tzinfo=timezone.utc)
            for i, (tmp, on) in enumerate(path):
                t = t0 + timedelta(minutes=10 * i); dt_util.now = lambda t=t: t
                st["sensor.tank"].state = str(tmp); st["sensor.buf"].state = str(tmp)
                c.hass.states.set("sensor.tank", st["sensor.tank"]) if hasattr(c.hass.states, "set") else None
                c._current_action = {"power": 2.0 * on, "dhw_power": 2.0 * on, "dhw_heating_active": bool(on), "space_power": 0.0}
                asyncio.run(c._update_current_state())
        finally:
            dt_util.now = real
        print(f"CELL tank-fall-after-charge combi_tank={typ or 'plain(null)'} combi_active={c._thermal_params.combi_tank_active} learner_calls={calls} draw_booked_kwh={net[0]:.4f} dhw_now={c._current_state.dhw_temperature}")
    print(f"RESULT thread_factor={(time.process_time()-tp)/max(time.thread_time()-tt,1e-9):.4f}\nRESULT load1={os.getloadavg()[0]:.2f}")


if __name__ == "__main__":
    main()

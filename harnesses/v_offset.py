#!/usr/bin/env python3
"""Verifier D2 round 12 (M5 catch-up): own measurement for D2-s3-83, and the room-reading path for D2-s3-82.

METRIC foreign_samples: charging, coupling and curve-bias samples taken on an entity no longer configured that a
  reloaded coordinator still holds. KEY: coordinator._flow_bias after _async_load_thermal_learning, by the
  entity set each part was fitted on.
METRIC priced_offset_K: the hot-water charging offset the coordinator publishes for pricing (charge_fields with
  production charge_offset_priors for the NEW configuration).
METRIC recover: charging samples of the new sensor until the offset is within 1 K, by how full the old window was.
Command (export root): PYTHONPATH=tests/hastub:custom_components:tests python3 <this file> [--stamp]
Perturbation: --stamp wraps the save and the load in memory with a record of the entity ids and drops flow_bias
  when one changed: foreign_samples goes to 0. Null control: the same entities (0 foreign, offset kept).
Tolerance: exact counts.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, asyncio, copy, sys
sys.path[:0] = ["tests/hastub", "custom_components", "tests"]
import numpy as np
from harness import FakeEntry, FakeHass, FakeState
from profiles import house
from heatpump_optimizer import coordinator as cm, flow_lift
from heatpump_optimizer.valve_store import charging_outlet_c

IDS = ("heat_pump_supply_temp_entity", "dhw_temp_entity", "buffer_tank_temp_entity")
CFG = dict(house(two_zone=False, dhw=True), indoor_temp_entity="sensor.in", outdoor_temp_entity="sensor.out",
           dhw_temp_entity="sensor.tank", heat_pump_supply_temp_entity="sensor.sup", heat_pump_power_entity="sensor.pw",
           buffer_tank_temp_entity="sensor.buf", buffer_tank_volume=300.0)


class Store:
    doc = None
    async def async_save(self, d): self.doc = copy.deepcopy(d)
    async def async_load(self): return copy.deepcopy(self.doc)
    async def async_wait_for_read(self): return None


def boot(cfg, store):
    c = cm.HeatPumpOptimizerCoordinator(FakeHass({}), FakeEntry(data=cfg)); c._thermal_learning_store = store
    asyncio.run(c._async_load_thermal_learning())
    return c


def feed(c, supply, tank, n, dhw=True):
    for _ in range(n):
        c._flow_bias.observe_temps(supply)
        c._flow_bias.fold_charge(1.0 if dhw else 0.0, c._COP_CURVE_SHARE, None if dhw else tank, tank if dhw else None, None)


def published(c, cfg):
    p = c._thermal_params
    return c._flow_bias.charge_fields(flow_lift.charge_offset_priors(bool(cfg.get(IDS[0])), p.dhw_store.combi, p.pump_max_outlet_c))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--stamp", action="store_true"); a = ap.parse_args()

    def reload(old_n, new, true_old=14.0):
        s = Store(); c = boot(CFG, s)
        feed(c, 50 + true_old, 50.0, old_n); feed(c, 48.0, 40.0, old_n, dhw=False)
        for _ in range(old_n): c._flow_bias.observe(40.0, 30.0)
        asyncio.run(c._async_save_thermal_learning())
        if a.stamp and any(CFG.get(k) != new.get(k) for k in IDS): s.doc.pop("flow_bias")
        return boot(new, s)
    true = 8.0
    for nm, ch in {"none(null)": {}, "supply": {IDS[0]: "sensor.sup2"}, "tank": {IDS[1]: "sensor.tank2"},
                   "buffer": {IDS[2]: "sensor.buf2"}, "supply_removed": {IDS[0]: None}}.items():
        new = {k: v for k, v in dict(CFG, **ch).items() if v is not None}
        c = reload(96, new); fb = c._flow_bias
        parts = {"charge_dhw": (len(fb.charge_dhw.samples), IDS[:2]), "charge_space": (len(fb.charge_space.samples), (IDS[0], IDS[2])), "bias_k": (fb.samples, IDS[:1])}
        foreign = sum(n for n, on in parts.values() if any(CFG[k] != new.get(k) for k in on))
        f = published(c, new)
        want = 14.0 if nm.startswith("none") else (0.0 if nm == "supply_removed" else None)
        err = [c._thermal_model.compute_cop_dhw(t, float(charging_outlet_c(50.0, f["charge_offset_dhw_k"], None))) /
               c._thermal_model.compute_cop_dhw(t, 50.0 + (true if want is None else want)) - 1 for t in (-15., -7., 2., 7.)]
        print(f"CELL C change={nm} foreign_samples={foreign} held={ {k: v[0] for k, v in parts.items()} } bias_k={fb.bias_k:.2f} "
              f"offset_dhw={f['charge_offset_dhw_k']} offset_space={f['charge_offset_space_k']} dhw_cop_err={np.mean(err):+.4f}")
        if nm == "supply_removed":
            before = f["charge_offset_dhw_k"]
            for _ in range(5000):
                c._flow_bias.observe_temps(None); c._flow_bias.fold_charge(1.0, c._COP_CURVE_SHARE, None, 50.0, None)
            print(f"RESULT C_removed_supply_offset_after_5000_charging_cycles={published(c, new)['charge_offset_dhw_k']} (at once {before}; a fresh install without a probe prices "
                  f"{published(boot(new, Store()), new)['charge_offset_dhw_k']})")
    ks = []
    for old_n in (5, 12, 24, 48, 96):
        c = reload(old_n, dict(CFG, **{IDS[0]: "sensor.sup2"})); k = 0
        while abs(published(c, CFG)["charge_offset_dhw_k"] - true) > 1 and k < 500:
            feed(c, 50 + true, 50.0, 1); k += 1
        ks.append(k); print(f"CELL C recover old_window={old_n} samples={k}")
    print(f"RESULT C_recover_mean={np.mean(ks):.1f} min={min(ks)} max={max(ks)} drop_most_favourable={np.mean(sorted(ks)[:-1]):.1f} cells={len(ks)}")
    # B reachability: is the indoor reading filtered between the entity and the learner's state?
    st = {"sensor.in": FakeState("21.0", unit="°C"), "sensor.out": FakeState("0.0", unit="°C"), "sensor.tank": FakeState("50", unit="°C"),
          "sensor.sup": FakeState("40", unit="°C"), "sensor.buf": FakeState("40", unit="°C"), "sensor.pw": FakeState("1", unit="kW")}
    c = cm.HeatPumpOptimizerCoordinator(FakeHass(st), FakeEntry(data=CFG)); c._thermal_learning_store = Store(); seen = []
    for v in ("21.0", "21.1", "20.9", "21.2"):
        st["sensor.in"].state = v; asyncio.run(c._update_current_state()); seen.append(c._current_state.room_temperature)
    print(f"RESULT B_room_state_after_readings_21.0_21.1_20.9_21.2={seen}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""D12 k3 part B: heat-curve (ECL110 / displace entity) values published on installs with no heat-curve surface.

Metric (one line): over the published fields named for the heat-curve surface
(climate attributes ecl110_displace and ecl110_effective_displace, the
heat_pump_action sensor's ecl110_displace attribute), the count carrying a
non-None value on a cell where heat_curve.commanded(config) is False (no ECL110
command/set topic, no heat_curve_displace_entity); RESULT fabricated_fields.
Run:      PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D12/k3_B_ecl_attrs.py [--perturb=gate|surface] [--null]
Expected: fabricated_fields=6 (+-0) over the 2 unconfigured cells (3 per cell);
          --perturb=gate (climate/action attrs gated on heat_curve.commanded, the
          gate sensor.py's ECL110DisplaceSensor already applies) -> 0;
          --perturb=surface (each cell given an ecl110_displace_set_topic) -> 0
          (the values are then backed by a surface); --null (coord_all_features
          with a set topic) -> 0. Reference gate: ecl110_sensor_available is 0
          on the unconfigured cells.
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux container.
Count key: the attribute dicts the real entities
heatpump_optimizer.climate:HeatPumpOptimizerClimate.extra_state_attributes and
heatpump_optimizer.sensor:HeatPumpActionSensor.extra_state_attributes return over
the dict coordinator:HeatPumpOptimizerCoordinator._async_update_data published.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402

sys.path.insert(0, "dev/audit/rounds/round12/D12")
import k3_cycle as K  # noqa: E402
from harness import FakeHass  # noqa: E402
from heatpump_optimizer import climate, heat_curve, sensor  # noqa: E402

FIELDS = (("climate", "ecl110_displace"), ("climate", "ecl110_effective_displace"), ("action", "ecl110_displace"))


def entities(coord):
    hass, added = FakeHass(), []

    def add(es):
        for e in es:
            e.hass = hass
        added.extend(es)
    coord.entry.runtime_data = coord
    asyncio.run(climate.async_setup_entry(hass, coord.entry, add))
    asyncio.run(sensor.async_setup_entry(hass, coord.entry, add))
    return added


def gate_perturbation():
    for cls in (climate.HeatPumpOptimizerClimate, sensor.HeatPumpActionSensor):
        orig = cls.extra_state_attributes

        def prop(self, _o=orig):
            attrs = dict(_o.fget(self))
            if not heat_curve.commanded(self.coordinator.effective_config):
                for k in ("ecl110_displace", "ecl110_effective_displace"):
                    if k in attrs:
                        attrs[k] = None
            return attrs
        cls.extra_state_attributes = property(prop)


def main():
    t0, c0 = time.time(), time.process_time()
    args = sys.argv[1:]
    if "--perturb=gate" in args:
        gate_perturbation()
    cells = {
        "no_surface_minimal": ({}, {}),
        "switch_only": ({"heat_pump_switch_entity": "switch.hp"}, {"switch.hp": "on"}),
    }
    if "--perturb=surface" in args:
        cells = {k: ({**c, "ecl110_displace_set_topic": "ecl/d/set"}, s) for k, (c, s) in cells.items()}
    if "--null" in args:
        sys.path.insert(0, "tests")
        import golden
        cells = {"null_all_features_ecl": ({**golden.coordinator_scenarios()["coord_all_features"],
                                            "ecl110_displace_set_topic": "ecl/d/set"}, {})}
    fabricated = 0
    for name, (cfg, st) in cells.items():
        r = K.run_cycle(cfg, st, cycles=1)
        coord = r["coord"]
        coord.data = r["data"]
        commanded = heat_curve.commanded(coord.effective_config)
        es = entities(coord)
        clim = next(e for e in es if isinstance(e, climate.HeatPumpOptimizerClimate))
        act = next(e for e in es if isinstance(e, sensor.HeatPumpActionSensor))
        ecl = next(e for e in es if isinstance(e, sensor.ECL110DisplaceSensor))
        attrs = {"climate": clim.extra_state_attributes, "action": act.extra_state_attributes}
        vals = {f"{w}.{k}": attrs[w].get(k) for w, k in FIELDS}
        n = 0 if commanded else sum(v is not None for v in vals.values())
        fabricated += n
        print(f"CELL {name}: ok={r['ok']} commanded={commanded} ecl110_sensor_available={int(bool(ecl.available))} "
              f"values={vals} fabricated={n}")
    print(f"RESULT cells={len(cells)} count")
    print(f"RESULT fabricated_fields={fabricated} count")
    K.footer(t0, c0)


if __name__ == "__main__":
    main()

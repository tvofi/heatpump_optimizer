"""The test that fails first (for `tests/features_cycle.py`): a boiler beside the pump, one zone and two.

Run from a tree's root: PYTHONPATH=tests/hastub:tests:custom_components:<this folder> python3 test_second_source.py
The house is the model itself with an 8 kW source in series on its valve. Its heat must not be given to the thermostat's house:
told of it, the step finds no surprise and the gap is the boiler's whole effect. Unread, the heat stays in the real house all the same.
"""
from datetime import datetime, timedelta, timezone
import numpy as np
import kinds
from heatpump_optimizer import hybrid_source as HY, saving_house as SH
from heatpump_optimizer.thermal_model import ThermalState, WeatherSeries

SET = {"hybrid_source_enabled": True, "hybrid_source_cost": 0.5, "hybrid_source_capacity_kw": 8.0}
CALM = WeatherSeries(outdoor_temps=np.zeros(2), wind_speeds=np.full(2, 2.0), precipitation=np.zeros(2), solar_radiation=np.zeros(2))
bad = 0
for two in (False, True):
    for reason, name in ((None, "read"), ("unknown", "not read"), (HY.REASON_OFF, "off")):
        opt, cfg, _ = kinds.build({"two_zone": two, "dhw": False, "buffer_tank_volume": 500.0, "mixing_valve_mode": "manual"}, {})
        cfg = {**cfg, **SET}
        assert HY.offered(cfg), HY.refusal(cfg)
        s = ThermalState(room_temperature=21.0, slab_temperature=24.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0, buffer_tank_temperature=35.0)
        plan = {"electrical_power": 1.0, "outdoor_temp": 0.0, "wind_speed": 2.0, "precipitation": 0.0, "solar_radiation": 0.0, "humidity": None}
        burns, when, house, plain = reason != HY.REASON_OFF, datetime(2026, 1, 1, tzinfo=timezone.utc), None, s
        for _ in range(8):  # four hours: the house with the boiler, and a thermostat's from the same start, which has none
            end = s
            for _q in range(2):
                end = opt.model.simulate_step(end, 1.0, 0.0, 2.0, 0.0, 0.0, 0.25, source=HY._available_step(cfg) if burns else None)
            pending = {"when": when, "diag": {"rain": 0.0, "state": s, "planned": plan}, "reference_target": 21.0, "hybrid_basis": True, "hybrid_reason": reason, "hybrid_cost": 0.5}
            more = (HY.ran(cfg, pending),) if hasattr(HY, "ran") else ()
            got = SH.settled(house, opt, pending, end, 0.5, 2.0, *more)
            plain = opt._compute_baseline_power(CALM, plain, 0.25, np.full(2, 21.0), start=plain)[1]
            house, s, when = got["reference_house"], end, when + timedelta(hours=0.5)
        off = opt._stored_thermal_energy(SH.beside(s, house["gap"])) - opt._stored_thermal_energy(plain)
        ok = abs(off) < 0.05
        bad += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {1 + two} zone(s), boiler {name}: the carried house holds {off:+.2f} kWh more than the thermostat's own")
raise SystemExit(bad > 0)

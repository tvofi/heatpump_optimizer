"""H2: published plan cost under PV surplus. cwd = tree root,
PYTHONPATH=tests/hastub:tests:custom_components python3 /root/judge/pv_plan_cost.py"""
from datetime import datetime, timezone
import numpy as np
from harness import FakeHass, FakeState, FakeEntry
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as C
from heatpump_optimizer import optimizer as O, thermal_model as TM

T0 = datetime(2026, 1, 10, tzinfo=timezone.utc)
N = 96
IMPORT, EXPORT = 1.0, 0.1
for label, kw in (("surplus_20kW", 20.0), ("surplus_1kW", 1.0), ("zero_surplus_control", 0.0)):
    c = C(FakeHass({"sensor.indoor": FakeState("21.0", unit="°C")}),
          FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor", "dhw_enabled": True}))
    p = TM.ThermalParameters.from_config({"dhw_enabled": True})
    cfg = O.OptimizationConfig()
    cfg.pv_export_price = EXPORT
    opt = O.HeatPumpOptimizer(TM.ThermalModel(p), cfg)
    st = TM.ThermalState(room_temperature=20.5, outdoor_temperature=-5.0, dhw_temperature=45.0)
    surplus = np.full(N, kw)
    r = opt.optimize(inputs=O.SolveInputs(state=st, start_time=T0, forecast=O.ForecastSeries(
        prices=np.full(N, IMPORT), outdoor_temps=np.full(N, -5.0), pv_surplus=surplus)))
    c._optimization_result = r
    dt = cfg.dt_hours
    space = np.asarray(r.power_schedule, float)
    dhw = np.asarray(r.dhw_power_schedule or [0] * len(space), float)
    total = space + dhw
    v = c._build_plan_views(r)
    tile = v["space_plan"]["total_cost"] + v["dhw_plan"]["total_cost"]
    narr = sum(i["sek"] for i in c._narrative_view()["items"])
    covered = float(np.minimum(total, surplus[:len(total)]).sum() * dt)
    print(f"RESULT {label} planned_kwh={total.sum()*dt:.2f} (space={space.sum()*dt:.2f} dhw={dhw.sum()*dt:.2f}) "
          f"covered_kwh={covered:.2f} tile_total_cost={tile:.2f} narrative_total={narr:.2f} "
          f"predicted_cost={r.predicted_cost:.2f} import_only={float(total.sum())*dt*IMPORT:.2f}", flush=True)

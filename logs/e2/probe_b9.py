import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e2_common import *
from types import SimpleNamespace
import numpy as np
from heatpump_optimizer import pump_arbiter as pa

PRICES = [{"starts_at": (T0.replace(hour=0) + timedelta(hours=h)).isoformat(), "total": 1.0 + 0.01 * h} for h in range(48)]

def states(configured):
    s = {"sensor.in": FakeState("21.0", unit="°C", last_updated=T0)}
    if configured:
        s.update({"sensor.inlet": FakeState("7.5", unit="°C", last_updated=T0),
                  "sensor.export": FakeState("0.42", unit="SEK/kWh", last_updated=T0),
                  "sensor.hz": FakeState("55", unit="Hz", last_updated=T0),
                  "number.hz": FakeState("50", attributes={"min": 20, "max": 90}, last_updated=T0),
                  "switch.silent": FakeState("on", last_updated=T0)})
    return s

async def scenario(label, configured):
    dt_util.freeze(T0)
    extra = {"indoor_temp_entity": "sensor.in"}
    if configured:
        extra.update({"dhw_inlet_entity": "sensor.inlet", "pv_export_price_entity": "sensor.export",
                      "compressor_freq_entity": "number.hz", "heat_pump_capacity_limited_entity": "switch.silent",
                      "compressor_freq_sensor": "sensor.hz"})
    c = coordinator(extra, states=states(configured))
    c._prices = [dict(p, starts_at=p["starts_at"]) for p in PRICES]
    fields = lambda: co._live_sensor_fields(c.hass, c._ctx._config, c._ctx._thermal_params, dt_util.now())
    show(f"{label} inlet", tried(lambda: fields()["dhw_inlet_current"]))
    try:
        await c._update_current_state()
        show(f"{label} update_current_state", ("ok", c._external_heat is not None, c._ctx._current_state.room_temperature))
    except Exception as err:
        show(f"{label} update_current_state", f"raised {type(err).__name__}: {err}")
    def arrays():
        a = c._forecast_arrays(dt_util.now())
        return (len(a.prices), round(float(a.prices[0]), 4), len(a.price_sigma), c._pv_surplus[0].isoformat(), round(float(np.sum(c._pv_surplus[1])), 4))
    show(f"{label} forecast arrays (n, p0, n_sigma, surplus start, surplus sum)", tried(arrays))
    show(f"{label} pv export price", tried(c._pv_export_price))
    show(f"{label} freq reading", tried(c._freq_entity_reading))
    c._current_action = {"power": 2.0, "dhw_power": 0.0}
    c._record_accuracy()
    dt_util.freeze(T0 + timedelta(minutes=30))
    c._record_accuracy()
    show(f"{label} settled energy", {k: round(v, 4) for k, v in c._energy_totals.items() if k.endswith("kwh")})
    dt_util.freeze(T0)
    from harness import CapturingOptimizer
    result = CapturingOptimizer(None).optimize(inputs=SimpleNamespace(forecast=SimpleNamespace(prices=[1.0] * 96), start_time=T0))
    c._optimization_result = result
    try:
        ans = await c.async_simulate({"target_temp": 20.0}, limited=False)
        show(f"{label} what-if", {k: ans.get(k) for k in ("error", "predicted_cost", "rate_limited")})
    except Exception as err:
        show(f"{label} what-if", f"raised {type(err).__name__}: {err}")
    inp = c.arbiter_inputs()
    show(f"{label} row mode (idle)", tried(lambda: pa._row_mode(c, inp, "idle", T0)))
    show(f"{label} observed silent", tried(lambda: pa._observed(inp, "silent")))

run(scenario("ENTITIES CONFIGURED", True))
run(scenario("NOTHING CONFIGURED", False))

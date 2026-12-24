"""REVIEWER's instrument: the hybrid-source series the what-if solve is handed, on a house with a hybrid source.
Run from a tree root. Prints the cost series' head, so main, the head and a mutated head compare.
SRC=fresh|stale|unavailable|off picks the availability/cost entity's state."""
import os, sys, inspect
sys.path.insert(0, os.path.abspath("tests"))
from datetime import timedelta
import numpy as np, golden
from homeassistant.util import dt as dt_util
import heatpump_optimizer.coordinator as C
from heatpump_optimizer import const as K, hybrid_source as H
from harness import FakeState
here = os.path.dirname(os.path.abspath(__file__))
AS = {"__file__": here + "/alias_scan.py"}
exec(compile(open(here + "/alias_scan.py").read().replace("\nmain()\n", "\n"), AS["__file__"], "exec"), AS); AS["MANUAL"] = False
dt_util.DEFAULT_TIME_ZONE = golden.SCENARIO_ZONE; dt_util.freeze(golden.START)
hass, coord = AS["build"]("max")
ctx = C._ctx_of(coord); cfg = dict(ctx._config)
cfg.update({K.CONF_HYBRID_SOURCE_ENABLED: True, K.CONF_HYBRID_SOURCE_COST: 0.4, K.CONF_HYBRID_SOURCE_COST_ENTITY: "sensor.hc",
            K.CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY: "binary_sensor.ha", K.CONF_HYBRID_SOURCE_CAPACITY_KW: 6.0, K.CONF_HYBRID_SOURCE_HOLD_TEMP: 35.0, K.CONF_MIXING_VALVE_MODE: "manual", K.CONF_BUFFER_TANK_VOLUME: 750.0, K.CONF_WOOD_FURNACE_ENABLED: False,
            **({} if os.environ.get("LAYOUT") is None else {K.CONF_TOPOLOGY_LAYOUT: os.environ["LAYOUT"]})})
coord._ctx = C.replace(ctx, _config=type(ctx._config).from_mapping(cfg)); ctx = C._ctx_of(coord); assert ctx._config.get(K.CONF_HYBRID_SOURCE_ENABLED)
now = dt_util.utcnow(); S = os.environ.get("SRC", "fresh")
hass.states.set("sensor.hc", FakeState("0.77", last_updated=now - (timedelta(days=9) if S == "stale" else timedelta(0))))
hass.states.set("binary_sensor.ha", FakeState({"off": "off", "unavailable": "unavailable"}.get(S, "on"), last_updated=now))
print("configured", H.configured(cfg), "refusal", H.refusal(cfg))
n = dt_util.now(); hz = coord._forecast_arrays(n)
_, inp, _ = coord._whatif_solve({"power_cap_kw": 1000.0}, ctx._opt_config, ctx._thermal_params, ctx._current_state, hz, C.plan_step_start(n), True)
def d(o):
    if o is None or isinstance(o, (str, bool, int, float)): return o
    if isinstance(o, (list, tuple, np.ndarray)): return [d(x) for x in list(o)[:3]]
    return {k: d(getattr(o, k)) for k in getattr(o, "__dataclass_fields__", [])} or repr(o)[:200]
f = [k for k in inp.forecast.__dataclass_fields__ if "source" in k]
print("RESULT", S, {k: d(getattr(inp.forecast, k)) for k in f})

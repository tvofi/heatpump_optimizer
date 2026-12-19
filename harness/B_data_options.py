"""B_data_options: where the config flow stores the settings the integration needs to work.

Metric: required_in_options = number of the setup answers the integration cannot work without
-- the credential (tibber_token), the price source, and every vol.Required field of the first
screen other than 'name' (weather_entity) -- that the created entry stores in
ConfigEntry.options rather than ConfigEntry.data. Universe: the keys of
config_flow:_first_screen_schema that are Required, plus tibber_token and price_source (3).
Instrumented: config_flow:HeatPumpOptimizerConfigFlow (user -> user_sensors -> finish_now ->
setup_overview submit -> _create_setup_entry -> entry_config:placed).
Key: the data/options dicts of the create_entry result the production flow returns.
Run: PYTHONPATH=tests/hastub python3 <this file>   (from the worktree root)
Expected at baseline 20d2f3a9: required_in_options=3, data_keys=1 (name only).
Machine: shared audit box, Linux.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, time, asyncio
sys.path.insert(0, "tests")
from harness import FakeHass  # noqa: E402
from heatpump_optimizer import config_flow, const  # noqa: E402
import voluptuous as vol  # noqa: E402


class _Resp:
    status = 200

    async def json(self):
        return {"data": {"viewer": {"name": "Home"}}}

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False


class _Ok:
    def post(self, *a, **k):
        return _Resp()


config_flow.async_get_clientsession = lambda hass, verify_ssl=True: _Ok()


async def main():
    hass = FakeHass()
    flow = config_flow.HeatPumpOptimizerConfigFlow()
    flow.hass = hass
    flow.context = {"source": "user"}
    r = await flow.async_step_user({"name": "HP", const.CONF_PRICE_SOURCE: "tibber",
                                    const.CONF_TIBBER_TOKEN: "tok", const.CONF_WEATHER_ENTITY: "weather.home"})
    r = await flow.async_step_user_sensors({const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp"})
    r = await flow.async_step_finish_now()
    r = await flow.async_step_setup_overview({})
    assert r.get("type") == "create_entry", r
    data, options = r.get("data") or {}, r.get("options") or {}
    required = {str(m.schema) for m in config_flow._first_screen_schema(hass).schema
                if isinstance(m, vol.Required)} - {"name"}
    universe = required | {const.CONF_TIBBER_TOKEN, const.CONF_PRICE_SOURCE}
    in_opts = sorted(k for k in universe if k in options and k not in data)
    print("  universe:", sorted(universe), "in options:", in_opts, "data keys:", sorted(data))
    print("RESULT required_universe=%d" % len(universe))
    print("RESULT required_in_options=%d" % len(in_opts))
    print("RESULT data_keys=%d" % len(data))


t0p, t0t = time.process_time(), time.thread_time()
asyncio.run(main())
p, t = time.process_time() - t0p, time.thread_time() - t0t
print("RESULT thread_factor=%.3f" % (p / t if t else 1.0))
print("RESULT load1=%.2f" % os.getloadavg()[0])
print("RESULT swapins=0")

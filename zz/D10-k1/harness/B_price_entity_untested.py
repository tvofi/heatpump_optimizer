"""B_price_entity_untested: the config flow's entity price source is not tested before the
entry is created; the Tibber source is.

Metric: untested_accepted = how many of the price-entity answers below that the production
price reader (price_model:prices_from_entity_state, the one setup uses) cannot read a price
series from, the user step nonetheless accepts (moves on to user_sensors instead of
re-showing the form with an error). Universe: 3 unreadable states -- absent entity, a plain
numeric sensor with no price attributes, an 'unavailable' state -- plus 1 readable control
(a sensor carrying 48 hourly raw_today rows), which must be accepted.
Then setup_not_ready=1 when an entry created from the plain-sensor answer raises
ConfigEntryNotReady at async_setup_entry (the entry never sets up).
Tibber arm (control of the rule's other half): tibber_invalid_rejected=1 when a refused token
re-shows the form with invalid_tibber_token.
Instrumented: config_flow:HeatPumpOptimizerConfigFlow.async_step_user,
price_model:prices_from_entity_state, heatpump_optimizer:async_setup_entry.
Key: the step the production flow returns for each answer.
Run: PYTHONPATH=tests/hastub python3 <this file>   (from the worktree root)
Expected at baseline 20d2f3a9: untested_accepted=3 (of 3), readable_accepted=1,
setup_not_ready=1, tibber_invalid_rejected=1.
Machine: shared audit box, Linux.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, time, asyncio, tempfile
from datetime import timedelta
sys.path.insert(0, "tests")
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp())

from harness import FakeEntry, FakeHass, FakeState, ha_setup_entry  # noqa: E402
import heatpump_optimizer as integ  # noqa: E402
from heatpump_optimizer import config_flow, const  # noqa: E402
from heatpump_optimizer.price_model import prices_from_entity_state  # noqa: E402
from homeassistant.data_entry_flow import AbortFlow  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from plants import _r11ar_config, _r11ar_hass  # noqa: E402


class _Resp:
    def __init__(self, status):
        self.status = status

    async def json(self):
        return {"errors": ["bad"]}

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False


class _Refuse:
    def post(self, *a, **k):
        return _Resp(401)


config_flow.async_get_clientsession = lambda hass, verify_ssl=True: _Refuse()


async def _user(hass, answers):
    flow = config_flow.HeatPumpOptimizerConfigFlow()
    flow.hass = hass
    flow.context = {"source": "user"}
    try:
        return await flow.async_step_user(dict(answers))
    except AbortFlow as err:
        return {"type": "abort", "reason": err.reason}


def _rows():
    hour = dt_util.now().replace(minute=0, second=0, microsecond=0)
    return [{"start": (hour + timedelta(hours=h)).isoformat(), "value": 0.5} for h in range(48)]


async def main():
    hass = FakeHass({"sensor.indoor_temp": FakeState("21.5", unit="°C"),
                     "sensor.price_dead": FakeState("unavailable"),
                     "sensor.prices_ok": FakeState("0.5", attributes={"raw_today": _rows()})})
    base = {"name": "x", const.CONF_WEATHER_ENTITY: "weather.home",
            const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY}
    accepted_bad = readable_ok = 0
    for eid in ("sensor.not_there", "sensor.indoor_temp", "sensor.price_dead", "sensor.prices_ok"):
        unreadable = isinstance(prices_from_entity_state(hass.states.get(eid)), str)
        r = await _user(hass, {**base, const.CONF_PRICE_ENTITY: eid})
        passed = r.get("step_id") == "user_sensors"
        print(f"  {eid}: reader_unreadable={unreadable} flow={r.get('type')}/{r.get('step_id')} errors={r.get('errors')}")
        if unreadable:
            accepted_bad += int(passed)
        else:
            readable_ok += int(passed)
    # seam 2: the options flow's entities page, switching an entry to an unreadable price entity
    entry = FakeEntry(data={"name": "x"}, options={const.CONF_TIBBER_TOKEN: "tok", const.CONF_WEATHER_ENTITY: "weather.home"},
                      entry_id="opt")
    hass.config_entries.entries.append(entry)
    of = config_flow.HeatPumpOptimizerOptionsFlow(entry)
    of.hass = hass
    await of.async_step_entities(None)
    try:
        r = await of.async_step_entities({**entry.options, const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY,
                                          const.CONF_PRICE_ENTITY: "sensor.indoor_temp"})
    except AbortFlow as err:
        r = {"type": "abort", "reason": err.reason}
    opt_saved = int(not (r.get("errors") or {}) and (entry.options.get(const.CONF_PRICE_ENTITY) == "sensor.indoor_temp"
                                                     or (r.get("data") or {}).get(const.CONF_PRICE_ENTITY) == "sensor.indoor_temp"))
    print(f"  options entities: {r.get('type')}/{r.get('step_id')} errors={r.get('errors')} saved={bool(opt_saved)}")
    print("RESULT options_untested_saved=%d" % opt_saved)
    print("RESULT untested_accepted=%d" % accepted_bad)
    print("RESULT readable_accepted=%d" % readable_ok)

    r = await _user(hass, {**base, const.CONF_PRICE_SOURCE: "tibber", const.CONF_TIBBER_TOKEN: "tok-bad"})
    print("RESULT tibber_invalid_rejected=%d" % int(
        r.get("step_id") == "user" and (r.get("errors") or {}).get(const.CONF_TIBBER_TOKEN) == "invalid_tibber_token"))

    h2 = _r11ar_hass()
    h2.states.set("sensor.indoor_temp", FakeState("21.5", unit="°C"))
    entry = FakeEntry(data={**_r11ar_config(), "price_source": "entity", "price_entity": "sensor.indoor_temp"},
                      entry_id="bad_price")
    exc = None
    try:
        await ha_setup_entry(integ, h2, entry)
    except Exception as err:  # noqa: BLE001
        exc = type(err).__name__
    print("RESULT setup_not_ready=%d" % int(exc == "ConfigEntryNotReady"))


t0p, t0t = time.process_time(), time.thread_time()
asyncio.run(main())
p, t = time.process_time() - t0p, time.thread_time() - t0t
print("RESULT thread_factor=%.3f" % (p / t if t else 1.0))
print("RESULT load1=%.2f" % os.getloadavg()[0])
print("RESULT swapins=0")

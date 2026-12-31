"""D17 k2 slice A: user.price_source / price_entity / tibber_token / weather_entity and
reauth_confirm.tibber_token do what strings.json config.step.user / reauth_confirm say:
the entity source prices from the picked sensor, the Tibber source reads prices with the token,
the weather entity is where the forecast comes from, a refused token opens reauth, and the
token entered on reauth_confirm is the one the next coordinator (after the reload) uses.

Metric: per arm the observable at the production seam: coordinator._prices first value (entity
  arm), the Bearer token in the Tibber POST (tibber arms), the entity_id of weather.get_forecasts
  (weather arm), entry.reauth_starts on a 401, and the Bearer token after reauth_confirm.
Run:   PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D17/k2/a_price_reauth.py
Expected: RESULT mismatches=0 (tolerance 0)
Perturb: --perturb makes reauth_confirm keep the stored token (placed() fed the old token)
  -> token_after_reauth=tok-old, mismatches=1.
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux sandbox. Counts only.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, sys, time, tempfile, itertools
from datetime import timedelta
sys.path.insert(0, "tests"); sys.path.insert(0, "custom_components")
TMP = tempfile.mkdtemp()
from harness import FakeHass, FakeEntry, FakeState  # noqa
from homeassistant.util import dt as dt_util  # noqa
from heatpump_optimizer import const as c, config_flow, coordinator as cm, price_model  # noqa
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa
_IDS = itertools.count()
POSTS = []


class Resp:
    def __init__(self, status):
        self.status = status
    async def json(self):
        now = dt_util.now().replace(minute=0, second=0, microsecond=0)
        rows = [{"total": 0.5, "startsAt": (now + timedelta(hours=h)).isoformat(), "level": "NORMAL"} for h in range(24)]
        return {"data": {"viewer": {"name": "x", "homes": [{"currentSubscription": {"priceInfo": {"today": rows, "tomorrow": [], "current": rows[0]}}}]}}}
    async def __aenter__(self):
        return self
    async def __aexit__(self, *a):
        return False


class Session:
    def __init__(self, status):
        self.status = status
    def post(self, url, data=None, headers=None, **k):
        POSTS.append((headers or {}).get("Authorization"))
        return Resp(self.status)


def coord(hass, entry):
    return HeatPumpOptimizerCoordinator(hass, entry)


async def main():
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    res = {}
    # entity source
    hass = FakeHass()
    hass.states.set("sensor.np", FakeState("1.23", unit="SEK/kWh", attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": 1.23 + h / 100} for h in range(24)]}))
    co = coord(hass, FakeEntry(data={c.CONF_PRICE_SOURCE: c.PRICE_SOURCE_ENTITY, c.CONF_PRICE_ENTITY: "sensor.np",
                                     c.CONF_TIBBER_TOKEN: ""}, entry_id=f"a_pr_{next(_IDS)}"))
    await co._fetch_tibber_prices()
    res["entity_first_price"] = round(co._prices[0]["total"], 4) if co._prices else None
    # tibber source
    cm.async_get_clientsession = lambda hass, *a, **k: Session(200)
    POSTS.clear()
    co = coord(FakeHass(), FakeEntry(data={c.CONF_TIBBER_TOKEN: "tok-A"}, entry_id=f"a_pr_{next(_IDS)}"))
    await co._fetch_tibber_prices()
    res["tibber_token_sent"] = POSTS[0] if POSTS else None
    # weather entity
    hass = FakeHass()
    calls = []
    async def acall(domain, service, data=None, **k):
        calls.append((domain, service, (data or {}).get("entity_id")))
        return {}
    hass.services.async_call = acall
    co = coord(hass, FakeEntry(data={c.CONF_WEATHER_ENTITY: "weather.mine"}, entry_id=f"a_pr_{next(_IDS)}"))
    await co._fetch_weather_forecast()
    res["weather_entity_called"] = calls[0][2] if calls else None
    # refused token -> reauth, then reauth_confirm, reload, new coordinator
    cm.async_get_clientsession = lambda hass, *a, **k: Session(401)
    hass = FakeHass()
    entry = FakeEntry(data={c.CONF_TIBBER_TOKEN: "tok-old", c.CONF_WEATHER_ENTITY: "weather.home"}, entry_id="a_reauth")
    hass.config_entries.entries.append(entry)
    co = coord(hass, entry)
    co._prices = []
    try:
        await co._fetch_tibber_prices()
    except Exception as err:  # ConfigEntryAuthFailed / UpdateFailed
        res["refused_raises"] = type(err).__name__
    res["reauth_starts"] = entry.reauth_starts
    flow = config_flow.HeatPumpOptimizerConfigFlow(); flow.hass = hass
    flow.context = {"source": "reauth", "entry_id": "a_reauth"}
    config_flow.async_get_clientsession = lambda hass, *a, **k: Session(200)
    async def ok(hass, token):
        return "ok"
    config_flow.validate_tibber_token = ok
    await flow.async_step_reauth(dict(entry.data))
    if "--perturb" in sys.argv:
        orig = config_flow._in_force
        config_flow.placed = (lambda f: (lambda d: f({**d, c.CONF_TIBBER_TOKEN: "tok-old"})))(config_flow.placed)
    r = await flow.async_step_reauth_confirm({c.CONF_TIBBER_TOKEN: "tok-new"})
    res["reauth_result"] = r.get("reason") if isinstance(r, dict) else r
    cm.async_get_clientsession = lambda hass, *a, **k: Session(200)
    POSTS.clear()
    co2 = coord(FakeHass(), entry)  # the reload builds a new coordinator from the updated entry
    await co2._fetch_tibber_prices()
    res["token_after_reauth"] = POSTS[0] if POSTS else None
    exp = {"entity_first_price": 1.23, "tibber_token_sent": "Bearer tok-A", "weather_entity_called": "weather.mine",
           "reauth_starts": 1, "reauth_result": "reauth_successful", "token_after_reauth": "Bearer tok-new"}
    for k, v in res.items():
        print(f"RESULT {k}={v}")
    print("RESULT mismatches=%d count" % sum(res.get(k) != v for k, v in exp.items()))


t0p, t0t = time.process_time(), time.thread_time()
asyncio.run(main())
print("RESULT thread_factor=%.3f" % ((time.process_time() - t0p) / max(1e-9, time.thread_time() - t0t)))
print("RESULT load1=%.2f" % os.getloadavg()[0])

"""D1 R12-pre k3 pa1: hostile bodies through the external-response seams (non-finding evidence).

Metric: escapes = calls that raised out of the seam's documented contract, over
hostile Tibber / Open-Meteo / token-check bodies and ECL110 MQTT payloads;
plus warn_logs = WARNING+ records over 3 consecutive failing cycles per feed
(must be <= 1 per feed), prices_kept = the last good prices survive a hostile fetch.
Seams: price_model.pull_prices/_tibber_post via coordinator._fetch_tibber_prices,
open_meteo.OpenMeteoSolar.async_refresh (_get_json, _parse_block),
config_flow.validate_tibber_token, coordinator._async_handle_ecl110_state_message
(_parse_ecl110_state), coordinator._async_setup_ecl110_state_subscription.
Command:  PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round12pre/D1/k3/pa1/response_fuzz.py [--perturb]
Expected: escapes=0, open_meteo_warn_logs=1, tibber_warn_logs=1, prices_kept=1, ecl110_nonfinite_published=0.
Perturbation (--perturb): the ECL110 handler's except narrowed to ValueError
only (in memory: _parse_ecl110_state wrapped to re-raise TypeError as KeyError),
under which escapes rises -- showing the count sees an escape.
Baseline sha: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared audit sandbox (linux).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, asyncio, json, logging, math, sys, tempfile, time
from datetime import timedelta
from types import SimpleNamespace

sys.path.insert(0, "tests")
_TMP = tempfile.mkdtemp(prefix="pa1_resp_")
ap = argparse.ArgumentParser(); ap.add_argument("--perturb", action="store_true"); args = ap.parse_args()
t_proc0, t_thr0 = time.process_time(), time.thread_time()

import golden
from golden import START
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from heatpump_optimizer import config_flow, open_meteo, coordinator as cm, const

records = []
class H(logging.Handler):
    def emit(self, r): records.append(r)
logging.getLogger("custom_components").addHandler(H()); logging.getLogger("heatpump_optimizer").addHandler(H())
logging.getLogger().setLevel(logging.DEBUG)
for n in ("custom_components", "heatpump_optimizer"):
    logging.getLogger(n).propagate = False

class Resp:
    def __init__(self, status, body): self.status, self.body = status, body
    async def json(self, content_type="application/json"):
        if isinstance(self.body, Exception): raise self.body
        return json.loads(self.body) if isinstance(self.body, str) else self.body
    async def __aenter__(self): return self
    async def __aexit__(self, *a): return False
class Session:
    def __init__(self, bodies): self.bodies = list(bodies)
    def _next(self):
        b = self.bodies.pop(0) if len(self.bodies) > 1 else self.bodies[0]
        if isinstance(b, BaseException) and not isinstance(b, ValueError): raise b
        return b if isinstance(b, Resp) else Resp(200, b)
    def post(self, *a, **k): return self._next()
    def get(self, *a, **k): return self._next()

HOSTILE = [None, [], "str", 5, {"data": None}, {"data": {"viewer": None}}, {"data": {"viewer": {"homes": [None]}}},
           {"data": {"viewer": {"homes": "abc"}}}, {"data": {"viewer": {"homes": [{"currentSubscription": "x"}]}}},
           {"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {"today": [{"total": float("nan"), "startsAt": "2026-01-15T00:00"},
            {"total": "1e400", "startsAt": "2026-01-15T01:00"}, {"total": 1.0, "startsAt": "0001-01-01T00:00:00+05:00"}]}}}]}}},
           '{"a": NaN}', ValueError("bad json"), Resp(500, None), Resp(200, ValueError("ctype")), "[" * 5000 + "]" * 5000]
escapes = 0
dt_util.DEFAULT_TIME_ZONE = golden.SCENARIO_ZONE
dt_util.freeze(START)

# --- Tibber through the coordinator's fetch
cfg = dict(golden.coordinator_scenarios()["coord_minimal"]); cfg[const.CONF_TIBBER_TOKEN] = "t"
hass = FakeHass(); coord = cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
good = [{"total": 1.0, "starts_at": (START + timedelta(hours=h)).isoformat(), "level": "NORMAL"} for h in range(48)]
coord._prices = list(good)
tibber_warn = 0
for i, body in enumerate(HOSTILE):
    cm.async_get_clientsession = lambda h, _b=body: Session([_b])
    before = len(records)
    try:
        asyncio.run(coord._fetch_tibber_prices())
    except cm.UpdateFailed:
        pass
    except Exception as err:  # noqa: BLE001
        escapes += 1; print("tibber ESCAPE", i, type(err).__name__, err)
    tibber_warn += sum(r.levelno >= logging.WARNING for r in records[before:])
    print(f"  tibber body {i}: cycles={coord._tibber_outage_cycles} n_prices={len(coord._prices)} warn={[r.getMessage()[:70] for r in records[before:] if r.levelno >= logging.WARNING]}")
prices_kept = int(coord._prices == good)
print(f"tibber: outage_cycles={coord._tibber_outage_cycles} warn_logs={tibber_warn} prices_kept={prices_kept}")

# --- token check
for body in HOSTILE:
    config_flow.async_get_clientsession = lambda h, _b=body: Session([_b])
    try:
        v = asyncio.run(config_flow.validate_tibber_token(hass, "t"))
        assert v in ("ok", "invalid_auth", "cannot_connect"), v
    except Exception as err:  # noqa: BLE001
        escapes += 1; print("token ESCAPE", type(err).__name__)

# --- Open-Meteo: 3 failing cycles of each hostile body, then a good one
OM_HOSTILE = HOSTILE + [{"hourly": {"time": ["2026-01-15T00:00+05:00", "0001-01-01T00:00+05:00"], "shortwave_radiation": [1, 2]}},
                        {"hourly": {"time": "x", "shortwave_radiation": [1]}}, {"hourly": [1, 2]}, {"error": True, "reason": "r"},
                        {"hourly": {"time": ["2026-01-15T00:00", "2026-01-15T01:00"], "shortwave_radiation": [float("nan"), float("inf")]}}]
om_warn = 0
for body in OM_HOSTILE:
    solar = open_meteo.OpenMeteoSolar(hass, 59.3, 18.0)
    open_meteo.async_get_clientsession = lambda h, _b=body: Session([_b])
    before = len(records)
    for c in range(3):
        try:
            asyncio.run(solar.async_refresh(START, force=True))
        except Exception as err:  # noqa: BLE001
            escapes += 1; print("open-meteo ESCAPE", type(err).__name__)
    w = sum(r.levelno >= logging.WARNING for r in records[before:])
    om_warn = max(om_warn, w)
    if any(not math.isfinite(v) for v in solar._forecast.values + solar._observed.values):
        escapes += 1; print("open-meteo non-finite kept")

# --- ECL110 MQTT payloads
cfg2 = dict(cfg); cfg2[const.CONF_ECL110_STATE_TOPIC] = "ecl/state" if hasattr(const, "CONF_ECL110_STATE_TOPIC") else None
coord2 = cm.HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data=cfg2))
if args.perturb:
    _orig = cm._parse_ecl110_state
    def _p(payload, window=None):
        try:
            return _orig(payload, window)
        except TypeError as err:
            raise KeyError(str(err)) from err
    cm._parse_ecl110_state = _p
ECL = [b"\xff\xfe", "NaN", "Infinity", "1e999", '{"displace": "nan"}', '{"displace": [1]}', '{"displace": {}}', "[" * 100000,
       '{"command": {"displace": 1e308}}', '{"displace": true}', "", "null", '{"effective_displace": "-inf"}', 12, None, {"displace": object()},
       '{"displace": 3}', "9" * 5000]
nonfinite = 0
for p in ECL:
    try:
        coord2._async_handle_ecl110_state_message(SimpleNamespace(payload=p))
    except Exception as err:  # noqa: BLE001
        escapes += 1; print("ecl110 ESCAPE", repr(p)[:30], type(err).__name__)
    d = coord2._ecl110_current_displace
    nonfinite += not math.isfinite(d)
print(f"ecl110: last displace={coord2._ecl110_current_displace}")

# --- subscription: async_subscribe raising once
sub_calls = []
async def _raise(*a, **k):
    sub_calls.append(1); raise RuntimeError("MQTT not set up")
cm.mqtt.async_subscribe = _raise
coord2._ecl110_state_topic = coord2._ecl110_state_topic or "ecl/state"
try:
    asyncio.run(coord2._async_setup_ecl110_state_subscription())
except Exception as err:  # noqa: BLE001
    escapes += 1; print("subscribe ESCAPE", type(err).__name__)
print(f"subscribe: calls={len(sub_calls)} unsub={coord2._unsub_ecl110_state}")

proc, thr = time.process_time() - t_proc0, time.thread_time() - t_thr0
print(f"RESULT escapes={escapes} calls")
print(f"RESULT tibber_warn_logs={tibber_warn} records")
print(f"RESULT open_meteo_warn_logs={om_warn} records")
print(f"RESULT prices_kept={prices_kept} flag")
print(f"RESULT ecl110_nonfinite_published={nonfinite} payloads")
print(f"RESULT thread_factor={proc / thr if thr else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
try:
    swapins = int(next(l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin")))
except Exception:  # noqa: BLE001
    swapins = -1
print(f"RESULT swapins={swapins}")

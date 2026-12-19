"""D1 R12-pre k3 pa1: a successful price fetch that covers no step replaces prices that did.

Metric: known_steps = sum over the two price ingress seams of the plan steps
covered by published prices (coordinator._forecast_arrays().price_known) after
ONE fetch whose reply parses cleanly but whose rows all lie outside the
horizon (yesterday's 24 hours), starting from a series that covers 96 steps.
Keyed on what the solve reads (price_known), plus the solve's return code.
  seam T: Tibber -- price_model.pull_prices/_tibber_post/prices_from_tibber_payload,
          HTTP 200 whose today block holds only yesterday's rows
  seam E: price entity -- price_model.prices_from_entity_state, raw_today
          still yesterday's, raw_tomorrow empty
  both through coordinator._fetch_tibber_prices then async_run_optimization.
Command:  PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round12pre/D1/k3/pa1/stale_price_replace.py [--perturb] [--null]
Expected: baseline known_steps=0, solves_skipped=2, outage_cycles=0;
--perturb known_steps=192, solves_skipped=0; --null (reply rows are today's) known_steps=192.
Perturbation (--perturb, in memory): coordinator.pull_prices wrapped so an
"ok" reply none of whose rows starts within the hour up to now is a failed
fetch (the one-condition fix in _fetch_tibber_prices), so the bridge keeps
the last covering series.
Baseline sha: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared audit sandbox (linux).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, asyncio, logging, sys, tempfile, time
from datetime import datetime, timedelta

sys.path.insert(0, "tests")
_TMP = tempfile.mkdtemp(prefix="pa1_stale_")
logging.disable(logging.CRITICAL)
ap = argparse.ArgumentParser()
ap.add_argument("--perturb", action="store_true"); ap.add_argument("--null", action="store_true")
args = ap.parse_args()
t_proc0, t_thr0 = time.process_time(), time.thread_time()

import golden
from golden import START
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from heatpump_optimizer import coordinator as cm, const
from heatpump_optimizer.price_model import PriceFailure

dt_util.DEFAULT_TIME_ZONE = golden.SCENARIO_ZONE
dt_util.freeze(START)
NOW = dt_util.now()

if args.perturb:
    _orig_pull = cm.pull_prices

    async def pull_prices(session, config, entity_state=None):
        verdict, payload = await _orig_pull(session, config, entity_state)
        if verdict == "ok" and payload:
            starts = [datetime.fromisoformat(r["starts_at"]) for r in payload]
            starts = [s if s.tzinfo else s.replace(tzinfo=NOW.tzinfo) for s in starts]
            if not any(NOW - timedelta(hours=1) < s <= NOW for s in starts):
                return "fail", PriceFailure("price reply covers no step from now", "no_prices")
        return verdict, payload

    cm.pull_prices = pull_prices

base = START if args.null else START - timedelta(hours=26)
reply_rows = [{"total": 2.0, "startsAt": (base + timedelta(hours=h)).isoformat()} for h in range(24)]


class Resp:
    status = 200
    def __init__(self, body): self.body = body
    async def json(self, content_type=None): return self.body
    async def __aenter__(self): return self
    async def __aexit__(self, *a): return False


class Session:
    def __init__(self, body): self.body = body
    def post(self, *a, **k): return Resp(self.body)


def coordinator(cfg, hass):
    coord = cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
    coord._prices = [{"total": 1.0 + (h % 5) * 0.1, "starts_at": (START + timedelta(hours=h)).isoformat(),
                      "level": "NORMAL"} for h in range(-2, 40)]
    coord._weather_forecast = [{"datetime": (START + timedelta(hours=h)).isoformat(), "temperature": -2.0,
                                "wind_speed": 3.0, "precipitation": 0.0} for h in range(48)]
    return coord


known = skipped = outage = before_total = 0
base_cfg = dict(golden.coordinator_scenarios()["coord_minimal"])
# seam T
cfg_t = {**base_cfg, const.CONF_TIBBER_TOKEN: "t"}
hass_t = FakeHass()
coord_t = coordinator(cfg_t, hass_t)
body = {"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {"today": reply_rows, "tomorrow": []}}}]}}}
cm.async_get_clientsession = lambda h: Session(body)
# seam E
cfg_e = {**base_cfg, const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY, const.CONF_PRICE_ENTITY: "sensor.nordpool"}
hass_e = FakeHass()
hass_e.states.set("sensor.nordpool", FakeState("1.0", attributes={
    "unit_of_measurement": "SEK/kWh",
    "raw_today": [{"start": r["startsAt"], "value": r["total"]} for r in reply_rows], "raw_tomorrow": []}))
coord_e = coordinator(cfg_e, hass_e)

for name, coord in (("T", coord_t), ("E", coord_e)):
    before_total += int(sum(coord._forecast_arrays().price_known))
    try:
        asyncio.run(coord._fetch_tibber_prices())
    except cm.UpdateFailed as err:
        print(f"seam {name}: UpdateFailed {err}")
    k = int(sum(coord._forecast_arrays().price_known))
    rc = asyncio.run(coord.async_run_optimization())
    print(f"seam {name}: rows held={len(coord._prices)} known_steps={k} solve rc={rc!r} outage_cycles={coord._tibber_outage_cycles}")
    known += k
    skipped += rc == "no_prices"
    outage += coord._tibber_outage_cycles

proc, thr = time.process_time() - t_proc0, time.thread_time() - t_thr0
print(f"RESULT known_steps_before={before_total} steps")
print(f"RESULT known_steps={known} steps")
print(f"RESULT solves_skipped={skipped} solves")
print(f"RESULT outage_cycles={outage} cycles")
print(f"RESULT thread_factor={proc / thr if thr else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
try:
    swapins = int(next(l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin")))
except Exception:  # noqa: BLE001
    swapins = -1
print(f"RESULT swapins={swapins}")

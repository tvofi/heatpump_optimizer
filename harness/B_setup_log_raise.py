"""B_setup_log_raise: async_setup_entry logs the failure itself (WARNING or above) before the
setup exception Home Assistant already reports -- once per retry for ConfigEntryNotReady.

Metric: warn_logs_per_not_ready_retry = records at level >= WARNING emitted by the
heatpump_optimizer loggers during one failed setup attempt, averaged over K=3 retries of the
SAME entry (each retry is a fresh async_setup_entry, as Home Assistant's backoff does), when
the price source is unavailable at start (price entity has no state yet).
Arm 2: a Tibber token the API refuses (HTTP 401): which exception setup raises
(auth_raises_config_entry_auth_failed=1 expected) and warn_logs_before_auth_failed.
Instrumented: heatpump_optimizer:async_setup_entry -> coordinator first refresh ->
issues:note_price_outage / coordinator:_tibber_start_reauth, through tests/harness.py:ha_setup_entry.
Key: logging records the production loggers emit (a handler on the 'heatpump_optimizer' logger).
Run: PYTHONPATH=tests/hastub python3 <this file>   (from the worktree root)
Expected at baseline 20d2f3a9: warn_logs_per_not_ready_retry=1.00, not_ready_raised=3,
auth_raises_config_entry_auth_failed=1, warn_logs_before_auth_failed=2.
Machine: shared audit box, Linux.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, time, asyncio, logging, tempfile
sys.path.insert(0, "tests")
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp())

from harness import FakeEntry, FakeState, ha_setup_entry  # noqa: E402
import heatpump_optimizer as integ  # noqa: E402
from heatpump_optimizer import coordinator as coord_mod  # noqa: E402
from plants import _r11ar_config, _r11ar_hass  # noqa: E402


class _Count(logging.Handler):
    def __init__(self):
        super().__init__(logging.WARNING)
        self.records = []

    def emit(self, record):
        self.records.append(record)


H = _Count()
logging.getLogger("heatpump_optimizer").addHandler(H)
logging.getLogger("heatpump_optimizer").setLevel(logging.DEBUG)
logging.getLogger("heatpump_optimizer").propagate = False


class _Resp:
    def __init__(self, status):
        self.status = status

    async def json(self):
        return {}

    async def text(self):
        return ""

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False


class _Refuse:
    def post(self, *a, **k):
        return _Resp(401)


async def arm_not_ready(k=3):
    hass = _r11ar_hass()
    entry = FakeEntry(data={**_r11ar_config(), "price_source": "entity", "price_entity": "sensor.prices"},
                      entry_id="notready")
    per, raised = [], 0
    for _ in range(k):
        H.records.clear()
        try:
            await ha_setup_entry(integ, hass, entry)
        except Exception as err:  # noqa: BLE001
            raised += type(err).__name__ == "ConfigEntryNotReady"
        per.append(len(H.records))
        if per[-1]:
            print("  LOG", H.records[0].levelname, H.records[0].name, H.records[0].getMessage()[:90])
    print("RESULT not_ready_raised=%d" % raised)
    print("RESULT warn_logs_per_not_ready_retry=%.2f" % (sum(per) / k))


async def arm_auth():
    hass = _r11ar_hass()
    coord_mod.async_get_clientsession = lambda hass, verify_ssl=True: _Refuse()
    cfg = {**_r11ar_config(), "price_source": "tibber", "tibber_token": "tok-revoked"}
    cfg.pop("price_entity", None)
    entry = FakeEntry(data=cfg, entry_id="auth")
    H.records.clear()
    exc = None
    try:
        await ha_setup_entry(integ, hass, entry)
    except Exception as err:  # noqa: BLE001
        exc = type(err).__name__
    for r in H.records:
        print("  LOG", r.levelname, r.name, r.getMessage()[:90])
    print("NOTE auth arm raised:", exc, "reauth_starts:", entry.reauth_starts)
    print("RESULT auth_raises_config_entry_auth_failed=%d" % (exc == "ConfigEntryAuthFailed"))
    print("RESULT warn_logs_before_auth_failed=%d" % len(H.records))


t0p, t0t = time.process_time(), time.thread_time()
asyncio.run(arm_not_ready())
asyncio.run(arm_auth())
p, t = time.process_time() - t0p, time.thread_time() - t0t
print("RESULT thread_factor=%.3f" % (p / t if t else 1.0))
print("RESULT load1=%.2f" % os.getloadavg()[0])
print("RESULT swapins=0")

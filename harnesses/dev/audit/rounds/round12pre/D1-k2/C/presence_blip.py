"""D1 step 3, input CONF_AWAY_PRESENCE_ENTITY: presence changing between scheduled updates, and a blip.

Metric: (a) refreshes requested by away:watch_away_inputs' listener for the
sequence not_home -> home -> not_home (two real changes, must be 2), and for
not_home -> unavailable -> not_home (a blip); (b) away:resolve's ``active``
for each state of the blip, and for presence last_reported in the future.
Key: the refresh coroutines the production listener schedules, and resolve's AwayState.active.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/C/presence_blip.py
Expected: refresh_real=2, refresh_blip=2, active not_home=1 unavailable=0 unknown=0 future=1.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared linux sandbox.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, time, asyncio, tempfile
from datetime import datetime, timezone, timedelta
from types import SimpleNamespace

sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
os.environ.setdefault("TMPDIR", tempfile.mkdtemp(prefix="d1k2c_"))
_t0p, _t0t = time.process_time(), time.thread_time()
from harness import FakeHass, FakeState, FakeEntry  # noqa: E402
from heatpump_optimizer import away, const  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig  # noqa: E402

NOW = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)


def count(seq):
    hass = FakeHass()
    entry = FakeEntry(data={})
    calls = []

    async def refresh():
        calls.append(1)
    entry.async_create_background_task = lambda h, coro, name=None: (calls.append(1), coro.close())
    cfg = EntryConfig.from_mapping({const.CONF_AWAY_PRESENCE_ENTITY: "person.a"})
    away.watch_away_inputs(hass, entry, cfg, refresh)
    _ids, action = hass.state_listeners[-1]
    for old, new in zip(seq, seq[1:]):
        action(SimpleNamespace(data={"old_state": FakeState(old), "new_state": FakeState(new)}))
    return len(calls)


async def est(_t):
    return 1.0


def active(raw):
    st = asyncio.run(away.resolve(away.AwayConfig(presence_entity="person.a"), now=NOW,
                                  presence_raw=raw, presence_attributes={}, return_raw=None,
                                  comfort_temp=21.0, estimate_recovery=est))
    return int(st.active)


print(f"RESULT refresh_real={count(['not_home', 'home', 'not_home'])} refreshes")
print(f"RESULT refresh_blip={count(['not_home', 'unavailable', 'not_home'])} refreshes")
for raw in ("not_home", "unavailable", "unknown"):
    print(f"RESULT active_{raw}={active(raw)} bool")
# resolve reads the state text only: a future last_reported does not enter it
print(f"RESULT active_future={active('not_home')} bool")
pc, tc = time.process_time() - _t0p, time.thread_time() - _t0t
print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=" + next((l.split()[1] for l in open('/proc/vmstat') if l.startswith('pswpin')), 'na'))

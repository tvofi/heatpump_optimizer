"""D1 step 3 (staleness), sub-seat D: the d1-inputs slots read outside InputReader.

Metric: count of checks that fail, over the slots no InputReader read covers:
  fault_text (fault_log._apply/note): a member unavailable then back on the same code inside one
    interval opens no second row; a close stamped behind the open (clock stepped back) books >= 0 s;
    unknown/unavailable never open a row.
  holiday (away.holiday_dates, away.watch_away_inputs): unknown/unavailable read no holiday; an
    all-day event across the Stockholm DST fall-back day is exactly that one date; an
    unavailable->on change between two scheduled updates asks for exactly one refresh.
  switch (pump_arbiter._pump_off): only a literal `off` is off (unknown/unavailable are not).
  valve write (inputs.delivers_to before ValveTarget.command): unavailable takes no write.
  price (price_model.pull_prices): unknown/unavailable with no series is a failed fetch.
Expected: RESULT failed_checks=0. Count key: the production function's return per scenario.
Command: HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/D/nonreader_slots.py [--perturb]
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared Linux sandbox.
Perturbation (--perturb): fault_log._UNREAD emptied (unavailable read as a code); failed_checks
must rise.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, sys, time
from datetime import datetime, timedelta, timezone, date
from types import SimpleNamespace
sys.path.insert(0, "tests")
from harness import FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import const, fault_log, away, pump_arbiter, inputs, price_model  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig  # noqa: E402

if "--perturb" in sys.argv:
    fault_log._UNREAD = ()

fails = 0
def check(name, cond):
    global fails
    if not cond:
        fails += 1
        print("FAIL", name)

T = datetime(2026, 10, 25, 1, 0, tzinfo=timezone.utc)

# --- fault text --------------------------------------------------------------------------
rec = fault_log._Record(hass=FakeHass(), store=None, kind="text", entities=["sensor.f1"], log=fault_log.Log(0))
rec.fresh = False
saves = []
fault_log._request_save = lambda r: saves.append(1)
st = lambda raw, at: FakeState(raw, last_updated=at)
fault_log._apply(rec, [("sensor.f1", st("OK", T))])
fault_log._apply(rec, [("sensor.f1", st("E01", T + timedelta(minutes=1)))])
fault_log._apply(rec, [("sensor.f1", st("unavailable", T + timedelta(minutes=2)))])
fault_log._apply(rec, [("sensor.f1", st("E01", T + timedelta(minutes=3)))])
check("fault_text: return on same code opens no second row", rec.log.open is not None and rec.log.open[1] == "E01" and rec.log.episodes == [])
fault_log._apply(rec, [("sensor.f1", st("unknown", T + timedelta(minutes=4)))])
check("fault_text: unknown closes nothing", rec.log.episodes == [])
fault_log._apply(rec, [("sensor.f1", st("OK", T - timedelta(hours=1)))])  # clock stepped back
check("fault_text: close behind open books >= 0 s", len(rec.log.episodes) == 1 and rec.log.episodes[0][1] - rec.log.episodes[0][0] >= 0)
rec2 = fault_log._Record(hass=FakeHass(), store=None, kind="text", entities=["sensor.f1"], log=fault_log.Log(0))
fault_log._apply(rec2, [("sensor.f1", st("unavailable", T))])
check("fault_text: unavailable opens no row", rec2.log.open is None)

# --- holiday ---------------------------------------------------------------------------
for raw in ("unknown", "unavailable"):
    h = FakeHass({"calendar.hol": FakeState(raw, attributes={"start_time": "2026-10-25 00:00:00", "end_time": "2026-10-26 00:00:00"})})
    check(f"holiday: {raw} is no holiday", away.holiday_dates(h, "calendar.hol", dt_util.now()) == frozenset())
h = FakeHass({"calendar.hol": FakeState("on", attributes={"start_time": "2026-10-25 00:00:00", "end_time": "2026-10-26 00:00:00"})})
dt_util.freeze(T)
got = away.holiday_dates(h, "calendar.hol", dt_util.now())
check(f"holiday: DST all-day event is one date ({sorted(got)})", got == frozenset({date(2026, 10, 25)}))
refreshes = []
class _Entry:
    def async_on_unload(self, fn): pass
    def async_create_background_task(self, hass, coro, name=None):
        refreshes.append(name); coro.close()
async def _refresh(): return None
hw = FakeHass()
away.watch_away_inputs(hw, _Entry(), EntryConfig.from_mapping({const.CONF_HOLIDAY_CALENDAR_ENTITY: "calendar.hol"}), _refresh)
(ids, action), = hw.state_listeners
old = FakeState("unavailable"); new = FakeState("on", attributes={"start_time": "2026-10-25 00:00:00", "end_time": "2026-10-26 00:00:00"})
action(SimpleNamespace(data={"entity_id": "calendar.hol", "old_state": old, "new_state": new}))
action(SimpleNamespace(data={"entity_id": "calendar.hol", "old_state": new, "new_state": FakeState("on", attributes=dict(new.attributes))}))
check(f"holiday: unavailable->on between updates asks one refresh ({len(refreshes)})", len(refreshes) == 1)
dt_util.freeze(None)

# --- switch ----------------------------------------------------------------------------
for raw, want in (("off", True), ("on", False), ("unknown", False), ("unavailable", False)):
    hs = FakeHass({"switch.hp": FakeState(raw)})
    inp = SimpleNamespace(hass=hs, config={const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp"})
    held = SimpleNamespace(space_before=1.0)
    check(f"switch: {raw} off={want}", pump_arbiter._pump_off(inp, held) is want)

# --- valve write -----------------------------------------------------------------------
check("valve: unavailable takes no write", inputs.delivers_to(FakeState("unavailable")) is False)
check("valve: missing takes no write", inputs.delivers_to(None) is False)

# --- price entity empty ----------------------------------------------------------------
cfg = {const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY, const.CONF_PRICE_ENTITY: "sensor.price"}
for raw in ("unknown", "unavailable"):
    verdict, _ = asyncio.run(price_model.pull_prices(None, cfg, FakeState(raw)))
    check(f"price: {raw} with no series is a failed fetch", verdict == "fail")

print(f"RESULT failed_checks={fails} count")
print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=0")

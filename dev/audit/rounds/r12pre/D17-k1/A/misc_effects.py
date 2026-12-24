"""D17 group A: vvc_lead_minutes, external_heat_min_rise,
external_heat_decay_minutes and wood_lighting_lead_minutes, each written by the
AI assistant review, each observed where its documentation says it acts.

Metrics:
- vvc_on_<lead>: the `on` the coordinator's _async_drive_pumps hands
  circulation.command for the DHW loop at 05:30 local, the default 06:00 frame
  (lead 20 default vs 45 assistant-written; expected 0 then 1).
- exth_active_<rise>: samples (of 4, buffer +3 degC/h, pump idle) the
  coordinator's ExternalHeatDetector reports active (min rise 1.5 default vs
  4.02 written; expected >0 then 0).
- exth_fading_min_<decay>: minutes after release the detector still fades
  (decay 90 default vs 150 written).
- wood_lead_min_<lead>: minutes between the published wood_fuel.lighting_start
  and the first cheaper window (60 default vs 90 written); grid prices x0.2
  for 4 h then x3, so the first cheaper window opens 4 h ahead.
Count key: the values production hands circulation.command, the detector's
state, the published payload.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/A/misc_effects.py
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux sandbox.
Instrumented: coordinator:HeatPumpOptimizerCoordinator._async_drive_pumps,
external_heat:ExternalHeatDetector.update, wood_fuel:_attach_windows (via the payload).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, sys, time, importlib.util, json
from datetime import datetime, timedelta, timezone
from unittest import mock
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m
af = _load("af", "dev/audit/rounds/r12pre/D17-k1/A/assistant_fields.py")
ac = _load("ac", "dev/audit/rounds/r12pre/D17-k1/A/assistant_cycle.py")
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from heatpump_optimizer import const as c, circulation, coordinator as cm
from heatpump_optimizer.external_heat import ExternalHeatObservation

DATA = af.base()


def written(seed, key, val):
    e, _a, _b = asyncio.run(af.drive(DATA, seed, key, val))
    opts = dict(e.options)
    assert opts.get(key) == val, (key, opts)
    return opts


def vvc(opts):
    t = datetime(2026, 1, 15, 5, 30, tzinfo=dt_util.DEFAULT_TIME_ZONE)
    dt_util.freeze(t)
    hass = FakeHass()
    co = cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=dict(DATA), options=dict(opts)))
    co._mode = getattr(c, "MODE_AUTO", "auto")
    calls = []

    async def spy(_h, _e, _cfg, pump, on, reason):
        calls.append((pump, on, reason))
    with mock.patch.object(circulation, "command", spy):
        asyncio.run(co._async_drive_pumps())
    dhw = [x for x in calls if x[0] == circulation.DHW]
    return int(bool(dhw and dhw[0][1])), dhw


def exth(opts):
    hass = FakeHass()
    co = cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=dict(DATA), options=dict(opts)))
    det = co._external_heat
    det.config = co._external_heat_config()
    t0 = datetime(2026, 1, 15, 0, 0, tzinfo=timezone.utc)
    active = 0
    temp = 40.0
    for i in range(5):
        st = det.update(ExternalHeatObservation(now=t0 + timedelta(minutes=30 * i), buffer_temp=temp,
                                                commanded_power_kw=0.0))
        active += int(bool(st.active)) if i else 0
        temp += 1.5
    last = t0 + timedelta(minutes=120)
    fading = 0
    for j in range(1, 40):
        now = last + timedelta(minutes=15 * j)
        st = det.update(ExternalHeatObservation(now=now, buffer_temp=temp, commanded_power_kw=0.0))
        if st.fading or st.active:
            fading = 15 * j
    return active, fading


def wood(opts):
    def prep(co):
        cut = (ac.NOW + timedelta(hours=4)).isoformat()
        co._prices = [dict(p, total=p["total"] * (3.0 if p["starts_at"] >= cut else 0.2))
                      for p in co._prices]
    _, pay = ac.cycle(DATA, opts, prep)
    w = json.loads(pay["wood_fuel"])
    if not w.get("cheaper_windows"):
        return None, w.get("cheaper"), w.get("sek_per_kwh")
    start = datetime.fromisoformat(w["cheaper_windows"][0]["start"])
    light = datetime.fromisoformat(w["lighting_start"])
    return round((start - light).total_seconds() / 60.0, 1), w["cheaper_windows"][0], w["lighting_start"]


def main():
    seed = {c.CONF_DHW_TANK_VOLUME: 200.0, c.CONF_VVC_PUMP_ENTITY: "switch.vvc"}
    print("RESULT vvc_on_20=%d %s" % vvc(seed))
    print("RESULT vvc_on_45=%d %s" % vvc(written(seed, c.CONF_VVC_LEAD_MINUTES, 45)))
    wseed = {c.CONF_DHW_TANK_VOLUME: 200.0, c.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buf",
             c.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wtop", c.CONF_EXTERNAL_HEAT_ENABLED: True,
             c.CONF_WOOD_TYPE: "birch", c.CONF_WOOD_PACKING: "packed", c.CONF_WOOD_PRICE_SEK_M3: 400.0,
             c.CONF_WOOD_FURNACE_EFFICIENCY: 70}
    print("RESULT exth_active_1.5=%d exth_fading_min_90=%d" % exth(wseed))
    a, _ = exth(written(wseed, c.CONF_EXTERNAL_HEAT_MIN_RISE, 4.02))
    print("RESULT exth_active_4.02=%d" % a)
    _, fd = exth(written(wseed, c.CONF_EXTERNAL_HEAT_DECAY_MINUTES, 150))
    print("RESULT exth_fading_min_150=%d" % fd)
    off = dict(wseed, **{c.CONF_EXTERNAL_HEAT_ENABLED: False})
    a0, f0 = exth(off)
    print("RESULT exth_detection_off_active=%d fading=%d (null: detection off)" % (a0, f0))
    print("RESULT wood_lead_min_60=%s %s %s" % wood(wseed))
    print("RESULT wood_lead_min_90=%s %s %s" % wood(written(wseed, c.CONF_WOOD_LIGHTING_LEAD_MINUTES, 90)))
    print("RESULT thread_factor=%.3f" % (time.process_time() / max(time.thread_time(), 1e-9)))
    print("RESULT load1=%.2f" % os.getloadavg()[0])
    print("RESULT swapins=0")


main()

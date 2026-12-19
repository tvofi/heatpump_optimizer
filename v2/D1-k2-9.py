"""V2 for D1-k2-9: (1) the integration's own freshness rule, InputReader.read, applied to the
outdoor-temperature key with the same timestamps as a dead/future frequency source -> is it
refused (ok_value None)? (2) the real coordinator._observe_frequency, observe mode with sensor
only, run 20 times with the frequency frozen at 30 Hz (dead: lu now-7h, lr now-6h) while measured
power walks 1.0..4.8 kW: samples folded into _freq_map, and the learned kW/Hz spread across buckets.
Live control: same with the sensor stamped 1 min ago."""
import os, sys
from datetime import datetime, timezone, timedelta
sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
from harness import FakeHass, FakeState, FakeEntry
from homeassistant.util import dt as dt_util
from heatpump_optimizer import const, coordinator as cm
from heatpump_optimizer.inputs import InputReader
NOW = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc); dt_util.freeze(NOW)
H = timedelta(hours=1)
ARMS = {"live": dict(last_updated=NOW - timedelta(minutes=1)),
        "dead": dict(last_updated=NOW - 7 * H, last_reported=NOW - 6 * H),
        "future": dict(last_updated=NOW - H, last_reported=NOW + 2 * H)}
for arm, ts in ARMS.items():
    hass = FakeHass()
    hass.states.set("sensor.outdoor", FakeState("-3.0", unit="°C", **ts))
    hass.states.set("sensor.indoor", FakeState("21.0", unit="°C", last_updated=NOW))
    hass.states.set("sensor.hz", FakeState("30", unit="Hz", **ts))
    cfg = {const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
           const.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.hz",
           const.CONF_COMPRESSOR_FREQ_MIN_HZ: 20.0, const.CONF_COMPRESSOR_FREQ_MAX_HZ: 90.0}
    rd = InputReader(hass, cfg, now=lambda: NOW).read(const.CONF_OUTDOOR_TEMP_ENTITY)
    c = cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
    c._spawn = lambda coro: coro.close()
    for i in range(20):
        c._measured_power = 1.0 + 0.2 * i
        c._observe_frequency()
    n = sum(int(v[1]) for v in c._freq_map.buckets.values())
    ratios = {k: round(v[0], 4) for k, v in c._freq_map.buckets.items()}
    print(f"V2 {arm}: outdoor_via_InputReader ok_value={rd.ok_value} problem={getattr(rd, 'problem', None)}; "
          f"freq folds={n} buckets={ratios} reported_hz={c._freq_view()['reported_hz']}")

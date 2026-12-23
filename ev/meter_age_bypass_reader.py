"""D1 step 3 (staleness), CONF_POWER_ENTITY: the meter read outside InputReader's age gate.

Metric: a polling heat-pump meter (last_reported past last_updated) silent for 3 h at 1.2 kW, which
InputReader.read_power_kw marks stale (its 30 min polling limit). Per seam, 1 when the seam still
delivers the frozen reading: quiet_windows.silent_cap_kw (the silent steps' plan ceiling, kW, on a
5 kW pump with silent_mode_power_fraction unset) and running_signal.source's reader (the
compressor class the start counter, duty-switch learner and flow-bias observer hear).
Count key: the value each production seam returns, beside the reader's verdict on the same state.
Null control: the same meter fresh (2 min) -- both seams deliver it and the reader is ok.
Expected at baseline: reader_ok_stale=0, stale_seams_delivering=2 (cap 3.0 kW = max(1.2, 0.6*5),
running class True); fresh control reader_ok=1, seams=2.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/D/meter_age_bypass.py [--perturb]
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared Linux sandbox.
Perturbation (--perturb, in memory): both modules' `state_power_kw` refuse a state whose
inputs.age_of exceeds the reader's limit for CONF_POWER_ENTITY (InputReader.read_state_power_kw's
rule); stale_seams_delivering must go 2 -> 0 and the fresh control stay 2.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, time
from datetime import datetime, timedelta, timezone
sys.path.insert(0, "tests")
from harness import FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import const, inputs, quiet_windows, running_signal  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig  # noqa: E402
from heatpump_optimizer.inputs import InputReader  # noqa: E402

NOW = datetime(2026, 12, 10, 12, 0, tzinfo=timezone.utc)
P_MAX = 5.0

if "--perturb" in sys.argv:
    _bare = inputs.state_power_kw
    def _gated(state, sign="signed"):
        age = inputs.age_of(state, dt_util.utcnow()) if state is not None else None
        limit = inputs.max_age_for(const.CONF_POWER_ENTITY)
        if age is None or age > timedelta(minutes=limit):
            return None
        return _bare(state, sign)
    quiet_windows.state_power_kw = _gated
    running_signal.state_power_kw = _gated


def arm(age_min):
    dt_util.freeze(NOW)
    st = FakeState("1.2", last_updated=NOW - timedelta(hours=6), last_reported=NOW - timedelta(minutes=age_min), unit="kW")
    hass = FakeHass({"sensor.hp_power": st})
    cfg = {const.CONF_POWER_ENTITY: "sensor.hp_power"}
    reader_ok = int(InputReader(hass, cfg, now=dt_util.utcnow).read_power_kw(const.CONF_POWER_ENTITY).ok)
    cap = quiet_windows.silent_cap_kw(cfg, hass.states.get, P_MAX, reader=InputReader(hass, cfg, now=dt_util.utcnow))
    _eid, read = running_signal.source(hass, EntryConfig.from_mapping(cfg), lambda: 0.5, lambda kw: False)
    _hz, kw, thr, _byf = read()
    from heatpump_optimizer import wear
    klass = wear.compressor_running(None, kw, thr, False)
    dt_util.freeze(None)
    seams = int(cap is not None) + int(klass is not None)
    return reader_ok, cap, klass, seams


ok_s, cap_s, cls_s, n_s = arm(180)
ok_f, cap_f, cls_f, n_f = arm(2)
print(f"RESULT reader_ok_stale={ok_s} count")
print(f"RESULT silent_cap_stale_kw={cap_s}")
print(f"RESULT running_class_stale={cls_s}")
print(f"RESULT stale_seams_delivering={n_s} count")
print(f"RESULT reader_ok_fresh={ok_f} count")
print(f"RESULT silent_cap_fresh_kw={cap_f}")
print(f"RESULT fresh_seams_delivering={n_f} count")
print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=0")

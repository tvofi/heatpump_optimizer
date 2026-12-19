"""V2 for D1-k2-11: stale polling heat-pump meter through production compose_with_silent and running_signal.
Metric A: number of silent steps (of 96 quarter-hour steps, window 22:00-06:00) whose cap in the solve's
power_caps_extra equals a value derived from the meter (i.e. != None/p_max), for a meter InputReader refuses.
Metric B: running_signal Signal settled class after attach+refresh across debounce, stale 1.2 kW meter.
"""
import os, sys
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(v,"1")
sys.path.insert(0,"tests")
from datetime import datetime, timedelta, timezone
import numpy as np
from harness import FakeHass, FakeState
from homeassistant.util import dt as dt_util
from heatpump_optimizer import const, quiet_windows, running_signal
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.inputs import InputReader
NOW = datetime(2026,12,10,18,0,tzinfo=timezone.utc)
def run(age_min):
    dt_util.freeze(NOW)
    st = FakeState("unavailable" if age_min<0 else "1.2", last_updated=NOW-timedelta(hours=8), last_reported=NOW-timedelta(minutes=abs(age_min)), unit="kW")
    hass = FakeHass({"sensor.hp_power": st, "switch.silent": FakeState("off")})
    cfg = {const.CONF_POWER_ENTITY:"sensor.hp_power", const.CONF_QUIET_SILENT_WINDOWS:"22:00-06:00",
           const.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY:"switch.silent"}
    ok = InputReader(hass, cfg, now=dt_util.utcnow).read_power_kw(const.CONF_POWER_ENTITY)
    q = quiet_windows.compose_with_silent(None, cfg, hass.states.get, NOW, 96, 0.25, 5.0)
    capped = 0 if q.caps is None else int(np.sum(np.asarray(q.caps) < 5.0))
    capval = None if q.caps is None else float(np.min(q.caps))
    class C: pass
    c = C(); c.hass = hass
    sig = running_signal.Signal(hass)
    eid, rd = running_signal.source(hass, EntryConfig.from_mapping(cfg), lambda: 0.5, lambda kw: False)
    running_signal.attach(sig, eid, rd)
    t = NOW
    for i in range(4):
        t = t + timedelta(minutes=5); dt_util.freeze(t)
        running_signal.refresh(sig, t)
        running_signal.confirm(sig, t)
    cls = running_signal.running_now(sig)
    running_signal.detach(sig)
    dt_util.freeze(None)
    return ok.ok, getattr(ok,'problem',None), capped, capval, cls
for age in (180, 2, -1):
    ok, prob, capped, capval, cls = run(age)
    print(f"V2 age={age}min reader_ok={int(ok)} problem={prob} silent_steps_capped_from_meter={capped} cap_kw={capval} running_now={cls}")

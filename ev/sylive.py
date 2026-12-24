"""Section C, driven: a real coordinator runs _async_update_data through an experiment; each cycle starts 5 s after the
interval the coordinator itself asks for. Prints, per cycle, the phase, the minutes until the next cycle, and what the readers
of the interval in force say. MISMATCH counts reader values that are not the minutes to the next cycle.
From the repository root: PYTHONPATH=tests/hastub:custom_components:tests python3 <this file> <minutes> <finish|abort|freeze>"""
import asyncio, os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ.setdefault(v, "1")
from datetime import datetime, timedelta, timezone
from unittest.mock import patch
import plants as P
from harness import FakeState
from heatpump_optimizer import coordinator as co, sysid as S, early_cutoff as ec, draw_range
from homeassistant.util import dt as dt_util
M, HOW = float(sys.argv[1]), sys.argv[2]
START = datetime(2026, 1, 15, 21, 0, tzinfo=timezone.utc)
P._R9F13_NOW = START
hass, entry, c = P._r9f13_make("live", {"optimization_interval": M, "comfort_learning_enabled": True, "dhw_enabled": False,
    "heat_pump_power_entity": "sensor.p", "heat_pump_max_power": 5.0})
dt_util.DEFAULT_TIME_ZONE = timezone.utc
c._prices = [{"total": 0.1 if (t := START + timedelta(hours=h - 2)).hour >= 22 or t.hour < 6 else 0.5, "starts_at": t.isoformat(), "level": "NORMAL"} for h in range(72)]
credit = []
c._comfort_learner.observe_quiet_period = lambda *a, days, **k: credit.append(days * 1440)
now, bad, seen, days = START, 0, [], 0.0
async def go():
    global now, bad, days
    for i in range(36):
        dt_util.freeze(now); hass._now = now
        for e, v, u in (("sensor.indoor", "21.0", "°C"), ("sensor.outdoor", "0.0", "°C"), ("sensor.p", "1.5", "kW")):
            st = FakeState(v, attributes={"unit_of_measurement": u} if u else {}); st.last_updated = st.last_changed = st.last_reported = now
            hass.states.set(e, st)
        if i == 0:
            c._sysid.arm(now, c._thermal_params, 0, draw_range.DrawRange()); c._sysid.kind = S.KIND_FIT if HOW != 'probe' else S.KIND_PROBE
        if HOW == "abort" and c._sysid.phase == S.PHASE_STEP: c._sysid.abort("test")
        credit.clear()
        frozen = HOW == "freeze" and c._sysid.phase == S.PHASE_STEP
        with patch.object(S, "hold_reason", (lambda *a, **k: "frozen") if frozen else S.hold_reason):
            data = await c._async_update_data()
        ahead = (c.update_interval.total_seconds()) / 60
        pend = c._pending_prediction or {}
        cut = ec.state_for(c).cycle_end
        row = dict(power=None, next=(dt_util.as_utc(data["next_optimization"]) - now).total_seconds() / 60, cutoff=cut and (cut - now).total_seconds() / 60,
                   quiet=credit[0] if credit else None)
        bad += sum(v is not None and abs(v - ahead) > 1e-6 for v in row.values())
        print("%s %-9s next cycle in %5.1f  %s  predicted_temp %s  %s" % (now.strftime("%H:%M"), c._sysid.phase, ahead, row, pend.get("predicted_temp") is not None, c._sysid.held or c._sysid.result.reason[:50]))
        print("        commanded power %.2f kW" % c._current_action.get("power", -1)); days += sum(credit); seen.append(c._sysid.phase)
        now += timedelta(minutes=ahead, seconds=5)
        if i > 4 and not c._sysid.active and seen[-3:].count(seen[-1]) == 3: break
with patch.object(co, "_solve_off_loop", P._r9f13_inline) if hasattr(co, "_solve_off_loop") else patch.object(S.SystemIdentification, "_unadoptable", lambda *a, **k: None):
    S.SystemIdentification._unadoptable = lambda *a, **k: None
    asyncio.run(go())
print("RESULT interval", M, HOW, "MISMATCH", bad, "credited/elapsed %.2f" % (days / max((now - START).total_seconds() / 60, 1)), "result:", c._sysid.result.reason)

"""Real minutes until a waiting reader acts, with the clock steady and set back right after its stamp.

Run from the tree under test: PYTHONPATH=tests/hastub python3 <path>/step_back.py
"""
import asyncio, importlib, logging, os, sys
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
from unittest import mock

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "tests")]
logging.disable(logging.CRITICAL)
T = datetime(2026, 1, 10, 12, 5, tzinfo=timezone.utc)
MIN = timedelta(minutes=1)


def mod(n):
    return importlib.import_module("custom_components.heatpump_optimizer." + n)


def wait(make, back, step=1, limit=60 * 24 * 12):
    """`make()` gives a reader stamped at T; it is asked every `step` minutes until it acts."""
    acts = make()
    for m in range(0, limit, step):
        if acts(T - timedelta(minutes=back) + m * MIN):
            return m
    return f">{limit}"


def allow_on():
    ec = mod("early_cutoff")
    held = ec.CutoffState(cut_at=T)
    held.wiring = NS(inputs=lambda: None, boosts=None)
    def acts(now):
        with mock.patch.object(ec, "_exempt", lambda *a: None):
            return ec.allow_on(held, True, now)
    return acts


def probe_waits():
    probe = NS(learned_max_kw=lambda s: None, probe_since=lambda: T.timestamp())
    return lambda now: mod("sysid")._probe_waits(probe, None, now.timestamp()) is None


def fit_waits():
    cfg = NS(converged_samples=9, min_days_between_runs=7.0)
    return lambda now: mod("sysid")._fit_waits(cfg, now, T, 0) is None


def silence():
    p = [{"input": mod("const").CONF_FLOOR_RETURN_TEMP_ENTITY}]
    return lambda now: mod("notifier").floor_return_silence(p, T, now)[1] is not None


def return_heating():
    sh = mod("supply_hold")
    held = NS(cooling_returned=T, return_unheld=True)
    inp = NS(config={}, hass=NS(states=NS(get=lambda e: None)), mode="auto", entry_released=False)
    cfg = NS(heat_pump_mode_entity="select.m", no_cooling_circuit=True)
    async def write(*a):
        return True
    def acts(now):
        with mock.patch.object(sh, "EntryConfig", NS(from_mapping=lambda c: cfg)), \
             mock.patch.object(sh.pump_mode, "capability", lambda s: NS(cooling=True, key="c", text_key="c", label="c")), \
             mock.patch.object(sh.pump_mode, "heating_for", lambda *a: "heat"), \
             mock.patch.object(sh.pump_mode, "write_mode", write), \
             mock.patch.object(sh.fault_hold, "consult", lambda *a: False):
            return asyncio.run(sh.return_heating(None, held, inp, now))
    return acts


def arbiter_hold():
    pa = mod("pump_arbiter")
    held = NS(written={"space_setpoint": (40.0, T)}, misses={}, retry={})
    coord = NS(arbiter_inputs=lambda: NS(config={}), hass=None)
    def acts(now):
        with mock.patch.object(pa, "state_for", lambda c: held), mock.patch.object(pa, "_observed", lambda *a: 30.0), \
             mock.patch.object(pa, "_differs", lambda *a: True), mock.patch.object(pa, "_clamp_cut", lambda *a: False):
            pa.hold(coord, now)
        return not held.written
    return acts


def throttled():
    g = mod("power_guard").GuardState()
    g._last_event = T
    return lambda now: not g.throttled(now)


def what_if():
    held = mod("whatif").WhatIfState(last_at=T)
    return lambda now: mod("whatif").limited_answer(held, now) is None


def snapshot_due():
    ring = mod("snapshots").SnapshotRing(snapshots=[{"taken_at": T.isoformat()}])
    return ring.due


def plan_stale():
    c = mod("coordinator")
    K = next(k for k in vars(c).values() if isinstance(k, type) and "_plan_is_stale" in vars(k))
    self_ = NS(_last_optimization=T, effective_config=NS(optimization_interval=30))
    self_._plan_age_minutes = lambda: K._plan_age_minutes(self_)
    def acts(now):
        with mock.patch.object(c.dt_util, "now", lambda *a: now):
            return K._plan_is_stale(self_)
    return acts


def last_good_mode():
    """The age `read` is handed, against its limit; the branch in `read` itself is read, not run."""
    age, limit = mod("coordinator")._utc_age_seconds, mod("const").MODE_LAST_GOOD_MAX_AGE_MINUTES
    return lambda now: not age(now, T) / 60.0 <= limit


def legionella_elastic():
    """`hours_since` against an elastic minimum interval of 5 days, as `_dhw_legionella_due` compares them."""
    m = mod("legionella")
    K = next(k for k in vars(m).values() if isinstance(k, type) and "hours_since" in vars(k))
    self_ = NS(last_cycle=T, _pending_attempt=lambda: None)
    def acts(now):
        with mock.patch.object(m.dt_util, "now", lambda *a: now):
            return K.hours_since(self_) >= 5 * 24.0
    return acts


def cycle_guard():
    ec = mod("early_cutoff")
    held = NS(cut_this_cycle=False, cycle_end=T + timedelta(days=9))
    def acts(now):
        with mock.patch.object(ec, "supply_switch", lambda i: NS(state="on", last_changed=T)):
            return ec._cycle_guard(None, held, now) is None
    return acts


def heat_span(back):
    """A 4 kW counter read every 5 min, its span opened at T: (real minutes, booked hours, kWh) at the close."""
    meter, fl = mod("heat_energy").HeatEnergyMeter(), mod("coordinator")
    kw = dict(configured=True, cadence_h=5 / 60, max_heat_kw=10.0,
              bounds_h=(fl.HOUSE_LOSS_MIN_SAMPLE_HOURS, fl.HOUSE_LOSS_MAX_SAMPLE_HOURS))
    meter.observe_counters(T, 100.0, None, **kw)
    for m in range(5, 60 * 48, 5):
        meter.observe_counters(T + (m - back) * MIN, 100.0 + m / 15, None, **kw)
        if meter.closed or meter.refusal:
            return m, meter.refusal or (round(meter.closed.hours, 2), round(m / 15, 1))


for name, make, step in (
    ("early_cutoff.allow_on", allow_on, 1), ("sysid._probe_waits", probe_waits, 60), ("sysid._fit_waits", fit_waits, 60),
    ("supply_hold.return_heating", return_heating, 1), ("pump_arbiter.hold", arbiter_hold, 1),
    ("notifier.floor_return_silence", silence, 1), ("power_guard.throttled", throttled, 1),
    ("whatif.limited_answer", what_if, 1), ("snapshots.due", snapshot_due, 60),
    ("coordinator._plan_is_stale", plan_stale, 1), ("pump_signals.read last good mode", last_good_mode, 1),
    ("dhw_planner elastic legionella", legionella_elastic, 60), ("early_cutoff._cycle_guard", cycle_guard, 1),
):
    out = {}
    for back in (0, 60, 1440):
        try:
            out[back] = wait(make, back, step)
        except Exception as e:  # report, never hide
            out[back] = f"RAISED {type(e).__name__}: {e}"
    print(f"{name}: real minutes to act, clock set back by {out}")

print("heat_energy._close: (real minutes, (booked hours, kWh) or refusal), clock set back by",
      {b: heat_span(b) for b in (0, 60, 1440)})
# duty_ledger.observe takes `start` from the same `now`, so its elapsed time is never negative.
start = mod("plan_step").plan_step_start
print("duty_ledger.observe: smallest now - start over a day",
      min((T + m * MIN - start(T + m * MIN)).total_seconds() for m in range(-1440, 1440)))
probe = NS(learned_max_kw=lambda s: None, probe_since=lambda: T.timestamp())
print("sysid text, clock set back a day:", mod("sysid")._probe_waits(probe, None, (T - timedelta(days=1)).timestamp()),
      "|", mod("sysid")._fit_waits(NS(converged_samples=9, min_days_between_runs=7.0), T - timedelta(days=1), T, 0))
after = T - timedelta(days=1)  # the store still holds T, and a probe ran under the new clock at `after`
print("sysid._probe_waits: a second probe an hour after that one is",
      "allowed" if mod("sysid")._probe_waits(probe, after, (after + 60 * MIN).timestamp()) is None else "refused")

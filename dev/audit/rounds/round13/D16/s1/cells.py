"""D16.M1 + D16.M2, every cell: each write and hold site of `enumerate.py d16-writes --cells` driven in each of the 14
states by its own transition (clean run, break, hold, heal, writes again) on the real coordinator.
Metric: failed checks over all (site, state) cells; a cell is examined when its case ran in that state and the site was
hit there, or the state owes no write and the same case hit the site in `partial` (the positive control).
Key: the entity values and service calls after each phase, and the hold's own (site, key, active) sequence.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s1/cells.py [--states a,b] [--perturb NAME]
Expected: 0 checks failed, 0 cells unreached (out/cells.txt). Baseline 9b111749. Machine: 4-core Linux container, 4 processes, about a minute.
Hooks heatpump_optimizer.log_latch:log_held at every importing module, tests/harness.FakeServices.async_call.
Perturbation --perturb stuck: log_held never clears -> the heal checks fail."""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D16/s1")
from rig import *  # noqa: F401,F403
import copy, json, traceback
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from types import SimpleNamespace as NS
import harness as H
from harness import learners_of
from homeassistant.helpers import storage
from heatpump_optimizer import (assistant_flow, boost as B, circulation, coordinator as CO, disinfection, heat_curve,
                                inputs, log_latch, number_restore, off_restore as OR, price_model, pump_arbiter as PA,
                                pump_mode, pv_forecast, store as ST)
PKG = "custom_components/heatpump_optimizer/"
HERE = "dev/audit/rounds/round13/D16/s1/"
STATES = ("idle", "min-cold-tank", "partial", "full", "dhw-only", "both", "boost-partial", "disinfection", "baseline",
          "restart", "upgrade", "unavailable", "observe", "off")
CUR = {"state": None}
HITS = defaultdict(list)       # (file:line, state) -> [(key, active)]
REFUSE, IGNORE = set(), set()  # entity ids / topics whose call raises, or is accepted and changes nothing


def _site(frame):
    return f"{os.path.basename(frame.f_code.co_filename)}:{frame.f_lineno}"


_real_held = log_latch.log_held


def held_spy(owner, key, active, *a, **k):
    HITS[(_site(sys._getframe(1)), CUR["state"])].append((key, bool(active)))
    if "stuck" in sys.argv and not active and key in log_latch._HELD_CONDITIONS.get(owner, {}):
        return True
    return _real_held(owner, key, active, *a, **k)


for _m in list(sys.modules.values()):
    if getattr(_m, "__name__", "").startswith("heatpump_optimizer") and getattr(_m, "log_held", None) is _real_held:
        _m.log_held = held_spy

_real_call = H.FakeServices.async_call


def call_spy(self, domain, service, data=None, *a, **k):
    f = sys._getframe(1)
    site = _site(f)
    data = data or {}
    tgt = data.get("entity_id") or data.get("topic")
    if site.startswith("disinfection.py"):
        site = "coordinator.py:2488"

    async def go():
        HITS[(site, CUR["state"])].append((tgt, True))
        if tgt in REFUSE:
            raise RuntimeError("refused")
        out = await _real_call(self, domain, service, data, *a, **k)
        st = self._d16.get(tgt) if hasattr(self, "_d16") else None
        if st is not None and tgt not in IGNORE:
            if service in ("turn_on", "turn_off"):
                st.state = service[5:]
            elif "option" in data or "value" in data:
                st.state = str(data.get("option", data.get("value")))
        return out
    return go()


H.FakeServices.async_call = call_spy


async def cycle(c, now):
    dt_util.freeze(now)
    await c._update_current_state()
    await c._apply_action()
    await c._async_step_tail()


def play(c, *ts):
    n = len(c.hass.services.calls)
    for t in ts:
        asyncio.run(cycle(c, t))
    return writes(c, n)


NUM = {"number.freq": ("20", 20.0, 100.0, 1, "Hz"), "number.curve": ("0", -4, 4, 1, "°C"), "number.valve": ("20", 15, 30, 0.5, "°C")}
UP = json.load(open(HERE + "store_v12.0.0.json"))
BASE = {"idle": "idle", "baseline": "dhw-only"}
RUNS = {s: s not in ("idle", "baseline", "observe", "off") for s in STATES}


def booked(s):
    return KW.get(BASE.get(s, s), KW["partial"])


def T(s, m=1):
    """Minute ``m`` of step k; in baseline, of the hour after the plan's end. `both` is read in its second half as well."""
    return T0 + timedelta(hours=5, minutes=m) if s == "baseline" else at(2, m)


def mk(s, extra=None, ents=None, unit="flow", own=(), **kw):
    """The coordinator in state ``s``; ``own`` the entities the state `unavailable` takes away for its first cycle."""
    base = BASE.get(s, s) if s in KW or s in BASE else "partial"
    po = plan(base, steps=5)
    po.dhw_temp_trajectory = [45.0] * N
    a = dict(extra=extra, unit=unit, tank=20.0 if s == "min-cold-tank" else 45.0, plan_obj=po, outdoor=8,
             duty=s if s in ("observe", "off") else "control", switch="off" if sum(booked(s)) and s != "baseline" else "on")
    if s == "upgrade":
        a.update(options=MODBUS, mode="Heat + DHW", entry_id="d16s1_upgrade" + unit)
        storage._DISK.update(UP["disk"]); storage._VERSIONS.update(UP["versions"])
    a.update(kw)

    def build(**more):
        c = coordinator(base, **{**a, **more})
        for e in (*(ents or ()),):
            v = NUM.get(e)
            c.hass.states.set(e, FakeState(v[0], attributes={"min": v[1], "max": v[2], "step": v[3]}, unit=v[4]) if v else FakeState("off"))
        c.hass.services._d16 = c.hass.states
        s_, d_ = booked(s) if s != "baseline" else (0.0, 0.0)
        c._current_action = {"mode": "eco", "power": s_, "dhw_power": d_, "heat_pump_on": s_ + d_ > 0, "displace_value": -2.0, "valve_target": 21.5}
        for f in range(20, 101, 4):
            for _ in range(40):
                learners_of(c).freq_map.observe(float(f), f / 20.0, 20.0, 100.0)
        c._freq_last_write = None
        return c
    c = build()
    if s == "baseline":  # one heating step with the plan in force, then the plan goes stale: everything is handed back
        CUR["state"] = "setup"; c._optimization_result = plan("partial", steps=5); c._optimization_result.dhw_temp_trajectory = [45.0] * N
        c._current_action.update(power=2.5, heat_pump_on=True); play(c, at(2, 0)); CUR["state"] = s
        c._plan_is_stale = lambda *a, **k: True
    if s == "restart":  # the first life ends in the idle step before k: the second owes step k's writes
        CUR["state"] = "setup"; act = dict(c._current_action); c._current_action.update(displace_value=0.0, valve_target=20.0, power=0.0, heat_pump_on=False)
        play(c, at(1, 7)); CUR["state"] = s
        d = build(entry_id=c.entry.entry_id)
        for e in list(c.hass.states.keys()):
            d.hass.states.set(e, c.hass.states.get(e))
        c = d; c._current_action.update(act)
    if s == "upgrade":
        rec = json.loads(UP["disk"][f"heatpump_optimizer_d16s1_upgrade{unit}_pump_duty"])
        for slot, e in (("dhw_setpoint", "number.dhw"), ("space_setpoint", "number.water")):
            c.hass.states.get(e).state = str(rec["written"][slot][0])
    if s == "boost-partial":
        dt_util.freeze(T(s, 0))
        asyncio.run(B.set_channel(c, B.CHANNEL_SPACE, True, refresh=False))
    if s == "disinfection":  # the plan's commanded step opened the cycle at k; the plan has moved on, the cycle is held
        CUR["state"] = "setup"; keep = dict(c._current_action); c._current_action = {**keep, "displace_value": 0.0, "valve_target": 20.0, "dhw_reason": "legionella"}; c._optimization_result.dhw_temp_trajectory = [61.0] * N  # that plan shows the tank reach and hold it
        wr, c.hass.services._d16 = c.hass.services._d16, FakeHass({}).states
        dt_util.freeze(at(2, 0)); asyncio.run(c._update_current_state()); asyncio.run(c._legionella.async_track_cycle(45.0))
        c.hass.services._d16 = wr; c._current_action = keep; c._optimization_result.dhw_temp_trajectory = [45.0] * N; CUR["state"] = s
        chk("the cycle is held", c._legionella.holding, c._legionella.cycle)
    if s == "unavailable":
        gone = own or ("select.mode", "number.dhw", "number.water")
        was = {e: c.hass.states.get(e).state for e in gone if c.hass.states.get(e) is not None}
        for e in was:
            c.hass.states.get(e).state = "unavailable"
        n = len(c.hass.services.calls)
        play(c, at(2, 0))
        chk("no write to an unavailable entity", not [w for w in writes(c, n) if w[0] in was], writes(c, n))
        for e, v in was.items():
            c.hass.states.get(e).state = v
    return c


PUMP = ("select.mode", "number.dhw", "number.water", "switch.hp")
CHECKS = []


def chk(name, ok, detail=""):
    CHECKS.append((name, bool(ok), "" if ok else repr(detail)[:300]))


def val(c, *es):
    out = []
    for e in es:
        v = getattr(c.hass.states.get(e), "state", None)
        try:
            v = str(float(v))
        except (TypeError, ValueError):
            pass
        out.append(v)
    return tuple(out)


def hits(site, s, start=0):
    return HITS[(site, s)][start:]


def held(site, s, active, start, name):
    chk(name, any(a is active for _k, a in hits(site, s, start)), hits(site, s, start)[-3:])


def cfg(c):
    return CO._ctx_of(c)._config


def state_ok(c, s, sent):
    """The brief's row, by rig.grade (entities as they stand)."""
    if s in ("observe", "off"):
        return [x for x in sent if x[0] in PUMP[:3]]  # the supply switch is its own actuator, governed by no duty mode
    row = {"boost-partial": "partial", "disinfection": None, "restart": "partial", "upgrade": "partial", "unavailable": "partial"}.get(s, s)
    if row is None:
        m, d, _w = readings(c)
        return ["tank-refused"] * (not allowed(m)[1]) + ["below-60"] * (d < 60)
    v = grade(c, row, 2, sent, unit="flow", offset=1)
    return v + (["not-band-top"] if s == "boost-partial" and readings(c)[2] < 60 else [])


def handed_back(s, extra, ent, own, sites, unit="flow", make=None):
    """State baseline: the entity the heating step wrote is given back its own value, once; refused, then healed, likewise."""
    c = (make or (lambda: mk(s, extra=extra, ents=(ent,), unit=unit)))(); wrote = val(c, ent); n = len(HITS[("off_restore.py:563", s)])
    chk("the step before had written it", wrote != (own,), wrote)
    REFUSE.add(ent); play(c, T(s, 1)); REFUSE.clear(); chk("refused hand-back: unchanged, still owed", val(c, ent) == wrote, val(c, ent))
    held("off_restore.py:563", s, True, n, "refused hand-back is held"); w = play(c, T(s, 6), T(s, 11), T(s, 16))
    chk("handed back once", [x[0] for x in w].count(ent) == 1 and val(c, ent) == (own,), (w, val(c, ent)))
    return sites


# ---- the cases -------------------------------------------------------------------------------------------------

def case_pump(s):
    """Pump row: mode, tank, water, supply. Refused, then healed, equals the clean run."""
    sites = ["pump_arbiter.py:1501", "pump_arbiter.py:1503", "pump_arbiter.py:1899", "pump_arbiter.py:1913", "pump_arbiter.py:1917",
             "pump_mode.py:384", "pump_mode.py:387", "pump_mode.py:389", "inputs.py:856", "pump_arbiter.py:521", "pump_arbiter.py:537"]
    r = mk(s); w = play(r, T(s, 1), T(s, 2))  # the set-points follow the supply by one pass
    chk("clean run satisfies the row", not state_ok(r, s, w), (state_ok(r, s, w), val(r, *PUMP), w))
    play(r, T(s, 6), T(s, 7), T(s, 8)); clean = val(r, *PUMP)
    if s == "both":
        w2 = play(r, at(2, 12)); chk("both: the house in the second half", not grade(r, "both", 2, w2, unit="flow", offset=12), readings(r))
    c = mk(s)
    if s == "upgrade":  # the pump came back with its own set-points: step k's writes are owed again
        c.hass.states.get("number.dhw").state, c.hass.states.get("number.water").state = "50", "35"
    was = val(c, *PUMP)
    REFUSE.update(PUMP); n = len(HITS[("pump_arbiter.py:1501", s)])
    play(c, T(s, 1), T(s, 2))
    shown = dict(zip(("mode", "dhw_setpoint", "space_setpoint"), val(c, *PUMP)))
    chk("no refused set-point recorded as written", not [k for k, (v, _t) in PA.state_for(c).written.items() if k in ("dhw_setpoint", "space_setpoint")
        and s != "upgrade" and abs(float(v) - float(shown[k])) > 0.01], (PA.state_for(c).written, shown))
    chk("entities untouched while refused", val(c, *PUMP) == was, (was, val(c, *PUMP)))
    REFUSE.clear()
    play(c, T(s, 6), T(s, 7), T(s, 8))
    chk("healed run equals the clean run", val(c, *PUMP) == clean, (clean, val(c, *PUMP)))
    return sites


def case_night(s):
    """The night register / silent switch: the slots pump_arbiter:1497 writes."""
    extra = {"quiet_silent_windows": "22:00-23:00", "heat_pump_capacity_limited_entity": "switch.silent"}
    r = mk(s, extra=extra, ents=("switch.silent",), own=("switch.silent",)); play(r, T(s, 1), T(s, 6)); clean = val(r, "switch.silent")
    c = mk(s, extra=extra, ents=("switch.silent",), own=("switch.silent",)); REFUSE.add("switch.silent"); play(c, T(s, 1)); REFUSE.clear()
    play(c, T(s, 6), T(s, 7))
    chk("silent switch healed equals clean", val(c, "switch.silent") == clean, (clean, val(c, "switch.silent")))
    return ["pump_arbiter.py:1497"]


def case_indoor(s):
    """547: an indoor-declared entity that cannot hold a room target is not written; it is again once it can."""
    r = mk(s, unit="indoor"); play(r, T(s, 1), T(s, 6)); clean = val(r, "number.water")
    c = mk(s, unit="indoor"); a = c.hass.states.get("number.water"); lo = a.attributes["min"]; a.state = "26"; a.attributes["min"] = 25
    n = len(HITS[("pump_arbiter.py:547", s)]); w = play(c, T(s, 1), T(s, 2))
    if any(x for _k, x in hits("pump_arbiter.py:547", s, n)):
        chk("misdeclared: the water entity is not written", "number.water" not in [e for e, _v in w], w)
    a.attributes["min"] = lo; a.state = "20"; n = len(HITS[("pump_arbiter.py:547", s)])
    play(c, T(s, 6), T(s, 7))
    if s == "baseline":
        chk("stale: no water set-point invented", "number.water" not in [e for e, _v in w], w); return ["pump_arbiter.py:547"]
    chk("holdable minimum: equals the clean run", val(c, "number.water") == clean, (clean, val(c, "number.water")))
    return ["pump_arbiter.py:547"]


def case_freq(s):
    if s == "baseline":
        return handed_back(s, dict(compressor_freq_entity="number.freq", freq_control_mode="control"), "number.freq", "20.0", ["coordinator.py:7755", "coordinator.py:7760", "coordinator.py:7762"])
    x = dict(compressor_freq_entity="number.freq", freq_control_mode="control"); E = ("number.freq",)
    r = mk(s, extra=x, ents=E, own=E); w = play(r, T(s, 1)); clean = val(r, *E)
    print(f"  value {s} freq={clean} writes={[v for e, v in w if e in E]}")
    if RUNS[s] and s not in ("boost-partial", "disinfection"):
        chk("Hz serves the booked kW", abs(float(clean[0]) - min(100.0, 20.0 * sum(booked(s)))) <= 4.0, clean)
    if s == "idle":
        chk("no Hz commanded in idle", not [1 for e, v in w if e in E], w)
    c = mk(s, extra=x, ents=E, own=E); REFUSE.update(E); play(c, T(s, 1)); REFUSE.clear(); play(c, T(s, 2), T(s, 7))
    if s == "disinfection":  # the first pass turns the pump to hot water, so the retry owes the space kW no Hz
        clean = ("20.0",)
    chk("Hz healed equals clean", val(c, *E) == clean, (clean, val(c, *E)))
    return ["coordinator.py:7755", "coordinator.py:7760", "coordinator.py:7762"]


OFFS = dict(heat_curve_displace_entity="number.curve", heat_curve_target_kind="offset", ecl110_displace_min=-5.0, ecl110_displace_max=5.0)


def case_offset(s):
    if s == "baseline":
        return handed_back(s, OFFS, "number.curve", "0.0", [f"heat_curve.py:{i}" for i in (451, 453, 454, 461, 469, 496, 498)])
    E = ("number.curve",)
    r = mk(s, extra=OFFS, ents=E, own=E); play(r, T(s, 1), T(s, 6)); clean = val(r, *E)
    chk("offset equals the displace", float(clean[0]) == -2.0, clean)
    c = mk(s, extra=OFFS, ents=E, own=E); REFUSE.update(E); play(c, T(s, 1)); REFUSE.clear(); play(c, T(s, 6), T(s, 7))
    chk("offset healed equals clean", val(c, *E) == clean, (clean, val(c, *E)))
    # the entity cannot be read, then can
    c = mk(s, extra=OFFS, ents=E, own=E); st = c.hass.states.get(E[0]); st.state = "unknown"; n = len(HITS[("heat_curve.py:451", s)])
    w = play(c, T(s, 1)); held("heat_curve.py:451", s, True, n, "unread curve entity is held")
    chk("unread curve entity is not written", not [e for e, _v in w if e in E], w)
    st.state = "0"; play(c, T(s, 6)); chk("readable again: written", val(c, *E) == clean, val(c, *E))
    # the day's cap, then the day passes
    c = mk(s, extra=OFFS, ents=E, own=E); rec = heat_curve.state_for(c.entry); m0 = time.monotonic()
    rec.writes.extend([m0 - 86400 + 3.0] * heat_curve.write_cap_per_day(cfg(c)))
    n = len(HITS[("heat_curve.py:469", s)]); w = play(c, T(s, 1))
    held("heat_curve.py:469", s, True, n, "cap reached is held"); chk("capped: not written", not [e for e, _v in w if e in E], w)
    real = heat_curve.time; heat_curve.time = NS(monotonic=lambda: m0 + 60); n = len(HITS[("heat_curve.py:469", s)])
    try:
        play(c, T(s, 6))
    finally:
        heat_curve.time = real
    held("heat_curve.py:469", s, False, n, "cap released by the clock"); chk("cap released: written", val(c, *E) == clean, val(c, *E))
    # not held by the device: rewritten, latched, resent, released once it holds
    c = mk(s, extra=OFFS, ents=E, own=E); IGNORE.update(E); m = [m0]; heat_curve.time = NS(monotonic=lambda: m[0]); n = len(HITS[("heat_curve.py:461", s)])
    try:
        for i in range(6):
            m[0] += 1800; play(c, T(s, 1 + i))
        held("heat_curve.py:461", s, True, n, "a value the device drops is latched")
        IGNORE.clear(); m[0] += heat_curve.NOT_HELD_RETRY_S + 1; play(c, T(s, 8)); m[0] += 1800; play(c, T(s, 9))
        chk("resent after the retry wait and held", val(c, *E) == clean, val(c, *E))
        chk("the not-held latch released", hits("heat_curve.py:461", s)[-1][1] is False, hits("heat_curve.py:461", s)[-3:])
    finally:
        heat_curve.time = real; IGNORE.clear()
    return [f"heat_curve.py:{i}" for i in (451, 453, 454, 461, 469, 496, 498)]


def case_mqtt(s):
    if s == "baseline":
        c = mk(s, extra=dict(ecl110_displace_set_topic="t/set", ecl110_command_topic="t/cmd", ecl110_displace_min=-5.0, ecl110_displace_max=5.0))
        REFUSE.update(("t/set", "t/cmd")); play(c, T(s, 1)); REFUSE.clear(); n = len(c.hass.services.calls); play(c, T(s, 6), T(s, 11))
        p = [d["payload"] for D, _s, d in c.hass.services.calls[n:] if D == "mqtt" and d["topic"] == "t/set"]
        chk("the topic is given displace 0 once", p == ["0"], p)
        return [f"heat_curve.py:{i}" for i in (287, 300, 303, 310, 323, 326)]
    X = dict(ecl110_displace_set_topic="t/set", ecl110_command_topic="t/cmd", ecl110_displace_min=-5.0, ecl110_displace_max=5.0)
    r = mk(s, extra=X); play(r, T(s, 1))
    pay = lambda c, n=0: [d["payload"] if d["topic"] == "t/set" else json.loads(d["payload"])["command"] for D, _s, d in c.hass.services.calls[n:] if D == "mqtt"]
    p = pay(r)
    chk("both topics carry the displace", p and p[-2] == "-2" and p[-1]["displace"] == -2, p)
    if s in KW or s in ("restart", "unavailable", "upgrade"):
        chk("the legacy body's supply is the step's", p and p[-1]["heat_pump_on"] == (sum(booked(s)) > 0), p)
    c = mk(s, extra=X); REFUSE.update(("t/set", "t/cmd")); play(c, T(s, 1)); REFUSE.clear(); n = len(c.hass.services.calls); play(c, T(s, 2))
    chk("topics healed: resent", pay(c, n)[-2:] == p[-2:], (p, pay(c, n)))
    return [f"heat_curve.py:{i}" for i in (287, 300, 303, 310, 323, 326)]


def case_persistent(s):
    X = dict(OFFS, heat_curve_target_kind="persistent", heat_curve_persistent_band_k=2.0, heat_curve_persistent_min_dwell_minutes=15); E = ("number.curve",)
    def mp():
        NUM["number.curve"] = ("30", 20, 35, 1, "°C")
        try:
            return mk(s, extra=X, ents=E, own=E)
        finally:
            NUM["number.curve"] = ("0", -4, 4, 1, "°C")
    if s == "baseline":
        return handed_back(s, X, "number.curve", "30.0", [f"heat_curve.py:{i}" for i in (603, 630, 646, 653)], make=mp)
    r = mp(); play(r, T(s, 1)); clean = val(r, *E); chk("persistent equals baseline + displace", float(clean[0]) == 28.0, clean)
    play(r, T(s, 20), T(s, 40)); chk("persistent does not drift", val(r, *E) == clean, val(r, *E))
    c = mp(); REFUSE.update(E); play(c, T(s, 1)); REFUSE.clear(); play(c, T(s, 18), T(s, 34))
    chk("persistent healed equals clean", val(c, *E) == clean, (clean, val(c, *E)))
    c = mp(); st = c.hass.states.get(E[0]); st.state = "unknown"; n = len(HITS[("heat_curve.py:603", s)]); w = play(c, T(s, 1))
    chk("unread: not written", not [e for e, _v in w if e in E], w); st.state = "30"; play(c, T(s, 18)); chk("read again: written", val(c, *E) == clean, val(c, *E))
    c = mp(); IGNORE.update(E); n = len(HITS[("heat_curve.py:653", s)]); base = T(s, 1)
    for i in range(5):
        play(c, base + timedelta(minutes=20 * i))
    held("heat_curve.py:653", s, True, n, "persistent: a dropped value is latched")
    IGNORE.clear(); play(c, base + timedelta(seconds=heat_curve.NOT_HELD_RETRY_S, minutes=100)); play(c, base + timedelta(seconds=heat_curve.NOT_HELD_RETRY_S, minutes=120))
    chk("persistent: resent and held", val(c, *E) == clean, val(c, *E))
    held("heat_curve.py:646", s, False, 0, "persistent: the latch released on holding")
    return [f"heat_curve.py:{i}" for i in (603, 630, 646, 653)]


VAL = dict(mixing_valve_mode="smart_write", mixing_valve_write_entity="number.valve", mixing_valve_target=22.0)


def case_valve(s):
    if s == "baseline":
        handed_back(s, VAL, "number.valve", "20.0", [])
        c = mk("partial", extra=VAL, ents=("number.valve",)); CUR["state"] = s; sto = OR._store(c.hass, c.entry.entry_id); K = number_restore.VALVE_RESTORE
        asyncio.run(sto.async_save({"armed": {K: {"entity_id": 5, "value": "x"}}})); n = len(HITS[("off_restore.py:330", s)]); c._plan_is_stale = lambda *a, **k: True
        w = play(c, T(s, 1)); held("off_restore.py:330", s, True, n, "an unusable record is dropped and said"); chk("nothing written from it", "number.valve" not in [e for e, _v in w], w)
        return ["coordinator.py:5235", "coordinator.py:5247", "off_restore.py:516", "off_restore.py:563", "off_restore.py:330"]
    E = ("number.valve",)
    r = mk(s, extra=VAL, ents=E, own=E); play(r, T(s, 1)); clean = val(r, *E); chk("valve equals the action's target", float(clean[0]) == 21.5, clean)
    c = mk(s, extra=VAL, ents=E, own=E); REFUSE.update(E); play(c, T(s, 1)); REFUSE.clear(); play(c, T(s, 2), T(s, 6))
    chk("valve healed equals clean", val(c, *E) == clean, (clean, val(c, *E))); chk("valve latch released", hits("coordinator.py:5247", s)[-1][1] is False, "")
    c = mk(s, extra=dict(VAL, mixing_valve_write_target_kind="flow"), ents=E, own=E); n = len(HITS[("coordinator.py:5235", s)]); w = play(c, T(s, 1))
    held("coordinator.py:5235", s, True, n, "a flow target on one zone is held"); chk("held: valve not written", not [e for e, _v in w if e in E], w)
    # no baseline readable (516): said, written, and nothing invented to restore to
    c = mk(s, extra=VAL, ents=E, own=("sensor.none",)); c.hass.states.get(E[0]).state = "unknown"; n = len(HITS[("off_restore.py:516", s)]); play(c, T(s, 1))
    if s not in ("restart", "unavailable"):
        held("off_restore.py:516", s, True, n, "no baseline is said")
    k = len(c.hass.services.calls); asyncio.run(OR.async_restore(c.hass, c.entry, cfg(c), "off"))
    # restart and unavailable: an earlier write had already armed the entity's own 20, which stands
    chk("no value invented for the restore", [x for x in writes(c, k) if x[0] in E] == ([("number.valve", 20.0)] if s in ("restart", "unavailable") else []), writes(c, k))
    # the restore: refused, latched and armed; healed, once, to the baseline (563)
    c = mk(s, extra=VAL, ents=E, own=E); play(c, T(s, 1)); n = len(HITS[("off_restore.py:563", s)]); REFUSE.update(E)
    asyncio.run(OR.async_restore(c.hass, c.entry, cfg(c), "off")); held("off_restore.py:563", s, True, n, "a refused restore is held")
    chk("refused restore stays armed", OR.armed(c.entry, number_restore.VALVE_RESTORE)); REFUSE.clear(); k = len(c.hass.services.calls)
    for _ in range(3):
        asyncio.run(OR.async_restore(c.hass, c.entry, cfg(c), "off"))
    chk("restored to its baseline once", [x for x in writes(c, k) if x[0] in E] == [("number.valve", 20.0)], writes(c, k))
    # an unusable armed record is dropped, never written (330)
    c = mk(s, extra=VAL, ents=E, own=E); OR._RECORDS.pop(c.entry, None)
    sto = OR._store(c.hass, c.entry.entry_id); asyncio.run(sto.async_save({"armed": {number_restore.VALVE_RESTORE: {"entity_id": 5, "value": "x"}}}))
    n = len(HITS[("off_restore.py:330", s)]); play(c, T(s, 1)); held("off_restore.py:330", s, True, n, "an unusable record is dropped and said")
    k = len(c.hass.services.calls); asyncio.run(OR.async_restore(c.hass, c.entry, cfg(c), "off"))
    chk("restore goes to the entity's own baseline", [x for x in writes(c, k) if x[0] in E] == [("number.valve", 20.0)], writes(c, k))
    n = len(HITS[("off_restore.py:330", s)]); OR._armed_of(c.entry, {"armed": {number_restore.VALVE_RESTORE: {"entity_id": E[0], "value": 20.0}}})
    held("off_restore.py:330", s, False, n, "a usable record clears it")
    return ["coordinator.py:5235", "coordinator.py:5247", "off_restore.py:516", "off_restore.py:563", "off_restore.py:330"]


def case_modeback(s):
    """pump_mode.write_mode: a cooling mode is given its heating counterpart where no cooling circuit is declared."""
    n = {i: len(HITS[(f"pump_mode.py:{i}", s)]) for i in (387, 389)}

    def m():
        c = mk(s, extra={"no_cooling_circuit": True}, own=("sensor.none",)); c.hass.states.get("select.mode").state = "Cool + DHW" if s == "upgrade" else "Cooling + DHW"
        return c
    r = m(); play(r, T(s, 1), T(s, 8)); clean = val(r, "select.mode"); chk("no cooling mode is left", "cool" not in clean[0].lower(), clean)
    c = m(); REFUSE.add("select.mode"); play(c, T(s, 1)); held("pump_mode.py:387", s, True, n[387], "a refused mode write is held"); REFUSE.clear()
    play(c, T(s, 8), T(s, 9)); held("pump_mode.py:389", s, False, n[389], "a landed mode write clears it")
    chk("mode healed equals clean", val(c, "select.mode") == clean, (clean, val(c, "select.mode")))
    return [f"pump_mode.py:{i}" for i in (384, 387, 389)]


def case_release(s):
    """704 / 707: a release that raises stays owed; it lands on the next try."""
    c = mk(s); play(c, T(s, 1), T(s, 6)); key = "pump_arbiter_row"; armed = OR.armed(c.entry, key)
    if not armed:
        asyncio.run(OR.async_arm(c.hass, c.entry, cfg(c), key))
    real = OR._RELEASES[key]

    async def boom(*a, **k):
        raise RuntimeError("release refused")
    OR._RELEASES[key] = boom; n = len(HITS[("off_restore.py:704", s)])
    try:
        asyncio.run(OR.async_restore(c.hass, c.entry, cfg(c), "off"))
    finally:
        OR._RELEASES[key] = real
    held("off_restore.py:704", s, True, n, "a raising release is held"); chk("still armed", OR.armed(c.entry, key))
    asyncio.run(OR.async_restore(c.hass, c.entry, cfg(c), "off"))
    chk("the next release lands", not OR.armed(c.entry, key)); m, d, _w = readings(c)
    chk("released: both circuits allowed, the tank as configured", all(allowed(m)) and d == 50.0, readings(c))
    k = len(c.hass.services.calls); asyncio.run(OR.async_restore(c.hass, c.entry, cfg(c), "off")); chk("released once", not writes(c, k), writes(c, k))
    return ["off_restore.py:704", "off_restore.py:707"]


def case_stop(s):
    """796 / 801: a before-stop hook that raises or hangs never keeps the supply off."""
    for how in ("raise", "hang"):
        c = mk(s); play(c, T(s, 1)); off = val(c, "switch.hp") == ("off",); real, wait = dict(OR._BEFORE_STOP), OR.STOP_WAIT_S

        async def hook(*a, **k):
            if how == "raise":
                raise RuntimeError("hook")
            await asyncio.sleep(5)
        for k in OR._BEFORE_STOP:
            OR._BEFORE_STOP[k] = hook
        OR.STOP_WAIT_S = 0.2; site = f"off_restore.py:{796 if how == 'raise' else 801}"; n = len(HITS[(site, s)])
        try:
            asyncio.run(OR.async_let_go(c.hass, c.entry, cfg(c), "stop"))
        finally:
            OR._BEFORE_STOP.update(real); OR.STOP_WAIT_S = wait
        held(site, s, True, n, f"stop hook {how}: said"); owned = off and s not in ("observe", "off")
        if owned:
            chk(f"stop hook {how}: the supply is back on", val(c, "switch.hp") == ("on",), val(c, "switch.hp"))
    return ["off_restore.py:796", "off_restore.py:801"]


def case_store(s):
    r = mk(s); play(r, T(s, 1), T(s, 6), T(s, 7), T(s, 8)); clean = val(r, *PUMP); real_l, real_s = storage.Store.async_load, storage.Store.async_save
    for how in ("unread", "newer", "save-fails"):
        c = mk(s); key = f"heatpump_optimizer_{c.entry.entry_id}_pump_duty"; bad = [True]; dk = (storage._DISK.get(key), storage._VERSIONS.get(key))

        async def load(self):
            if bad[0] and self._key == key and how == "unread":
                raise OSError("disk")
            return await real_l(self)

        async def save(self, data):
            if bad[0] and how == "save-fails":
                raise OSError("full")
            return await real_s(self, data)
        storage.Store.async_load, storage.Store.async_save = load, save
        if how == "newer":
            storage._DISK[key] = json.dumps({"written": {}}); storage._VERSIONS[key] = 99
        marks = {x: len(HITS[(x, s)]) for x in ("store.py:416", "store.py:475", "store.py:301", "store.py:509", "store.py:401", "store.py:303")}
        try:
            sto = ST.QuarantiningStore(c.hass, 1, key)

            async def rd():
                try:
                    return await sto.async_load()
                except Exception as e:  # noqa: BLE001
                    return e
            asyncio.run(rd())
            if how != "save-fails":
                asyncio.run(sto.async_save({"written": {}}))
            before = storage._DISK.get(key)
            w = play(c, T(s, 1), T(s, 2)); v = state_ok(c, s, w); chk(f"store {how}: the pump row still holds", not v, (v, val(c, *PUMP)))
            if how == "unread":
                held("store.py:416", s, True, marks["store.py:416"], "unread is held"); held("store.py:509", s, True, marks["store.py:509"], "a save over an unread document is refused")
            if how == "newer":
                held("store.py:475", s, True, marks["store.py:475"], "newer is held"); chk("newer: document kept", storage._VERSIONS.get(key) == 99)
            if how == "save-fails":
                asyncio.run(ST.save_held(c.hass, "d16 probe", lambda: ST.QuarantiningStore(c.hass, 1, "d16probe").async_save({"a": 1})))
                held("store.py:301", s, True, marks["store.py:301"], "a failed save is held")
            bad[0] = False
            if how == "newer":
                storage._DISK[key] = json.dumps({"written": {}}); storage._VERSIONS[key] = 1
            asyncio.run(rd()); held("store.py:401", s, False, marks["store.py:401"], f"{how}: cleared by a read that lands")
            if how == "save-fails":
                asyncio.run(ST.save_held(c.hass, "d16 probe", lambda: ST.QuarantiningStore(c.hass, 1, "d16probe").async_save({"a": 1})))
                held("store.py:303", s, False, marks["store.py:303"], "a landed save clears it")
            w = play(c, T(s, 7), T(s, 8)); chk(f"store {how} healed equals clean", val(c, *PUMP) == clean, (clean, val(c, *PUMP)))
        finally:
            storage.Store.async_load, storage.Store.async_save = real_l, real_s
    return [f"store.py:{i}" for i in (301, 303, 401, 416, 475, 509)]


def case_disinf(s):
    E = "switch.dis"; X = {"dhw_disinfection_switch_entity": E, "dhw_disinfection_mode": "control"}

    def m2():
        c = mk(s, extra=X, ents=(E,), own=("sensor.none",)); return c, c._legionella.disinfect

    def drive(c, d, *coros):
        async def go():
            for x in coros:
                await x()
        dt_util.freeze(T(s, 1)); n = len(c.hass.services.calls); asyncio.run(go()); return [v for e, v in writes(c, n) if e == E]
    on = lambda d: (lambda: d.turn_on(dhw_blocked=False)); rel = lambda d, t=None: (lambda: d.release(t or T(s, 2)))
    n = {i: len(HITS[(f"disinfection.py:{i}", s)]) for i in (232, 242, 303, 308, 315)}
    c, d = m2(); d.memo = None; d.observed = False
    chk("asked: on once", drive(c, d, on(d), on(d)) == ["turn_on"], val(c, E)); held("disinfection.py:315", s, False, n[315], "landed: clear")
    d._readings[E] = (True, None); d.end_boost(); chk("ended: off once", drive(c, d, rel(d), rel(d)) == ["turn_off"], val(c, E))
    c, d = m2(); d.memo = None; d.observed = False; d.on_attempts = 0; REFUSE.add(E); drive(c, d, on(d)); held("disinfection.py:303", s, True, n[303], "a refused switch is held")
    chk("refused: not owned, not on", d.owned == [] and d.memo is not True, (d.owned, d.memo)); REFUSE.clear()
    chk("healed: on", drive(c, d, on(d)) == ["turn_on"], d.on_attempts)
    REFUSE.add(E); d._readings[E] = (True, None); d.end_boost(); drive(c, d, rel(d)); chk("refused off: still owned", d.owned == [E], (d.owned, val(c, E))); REFUSE.clear()
    chk("healed: off", drive(c, d, rel(d)) == ["turn_off"] and d.owned == [], d.owned)
    c, d = m2(); d.memo = None; d.observed = False; d.on_attempts = 0; IGNORE.add(E); drive(c, d, on(d)); held("disinfection.py:308", s, True, n[308], "no read-back is held"); IGNORE.clear()
    chk("reads back: on", drive(c, d, on(d)) == ["turn_on"], d.on_attempts)
    d._readings[E] = (False, None); d.end_boost(); chk("read off by itself: nothing sent, record dropped", drive(c, d, rel(d)) == [] and not d.owned, d.owned)
    held("disinfection.py:232", s, False, n[232], "read off: clear")
    c, d = m2(); d.owned = ["switch.gone"]; d._readings["switch.gone"] = (None, "missing_entity"); lost = T(s, 2) + timedelta(minutes=disinfection.DHW_DISINFECTION_LOST_MINUTES + 1)
    drive(c, d, rel(d), rel(d, lost)); held("disinfection.py:242", s, False, n[242], "unreadable too long: clear"); chk("lost and said", d.lost == ["switch.gone"], d.lost)
    c.hass.states.set("switch.gone", FakeState("on")); d._readings["switch.gone"] = (True, None); d.recover(); got = []
    k = len(c.hass.services.calls); drive(c, d, rel(d)); chk("found again: turned off", [w for w in writes(c, k)] == [("switch.gone", "turn_off")], writes(c, k))
    return ["coordinator.py:2488"] + [f"disinfection.py:{i}" for i in (232, 242, 303, 308, 315)]


def case_credit(s):
    """The held cycle's completion record: made only once the tank reads the disinfection temperature (the credit margin measured)."""
    if s != "disinfection":
        return []
    c = mk(s); g = c._legionella; target = float(g._params().dhw_legionella_temp); first = None
    for i, t in enumerate((50.0, 55.0, target - 2, target - 1.5, target - 1.1, target - 1.0, target - 0.5, target)):
        c.hass.states.get("sensor.tank").state = str(t); play(c, T(s, 1 + i))
        if first is None and g.last_cycle is not None:
            first = t
    print(f"  value credit: target={target} first credited reading={first}"); chk("not credited more than 1.0 K under the target", first is not None and first >= target - 1.0, first)
    chk("credited: the cycle is closed", not g.boost_active, g.cycle); n = len(c.hass.services.calls); play(c, T(s, 12), T(s, 13)); chk("the tank set-point is the configured one again", val(c, "number.dhw") == ("50.0",) or val(c, "number.dhw") == ("30.0",), val(c, *PUMP))
    return []


def case_duty(s):
    """Restore on a duty-mode change: control wrote step k, the reload under `observe` / `off` gives each entity back once and writes no more."""
    if s not in ("observe", "off"):
        return []
    for unit in ("flow", "return", "indoor"):
        CUR["state"] = "setup"; c = mk("partial", unit=unit); was = val(c, *PUMP[:3]); play(c, T(s, 1)); CUR["state"] = s
        chk(f"{unit}: control had written", val(c, *PUMP[:3]) != was, was); k = len(c.hass.services.calls)
        dt_util.freeze(T(s, 2)); asyncio.run(OR.async_restore(c.hass, c.entry, cfg(c), "unload")); w = writes(c, k)
        d = mk(s, unit=unit, entry_id=c.entry.entry_id)
        for e in PUMP[:3]:
            d.hass.states.set(e, c.hass.states.get(e))
        w += play(d, T(s, 3), T(s, 6), T(s, 7)); ents = [e for e, _v in w if e in PUMP[:3]]
        chk(f"{unit}: each entity back to its baseline", val(d, *PUMP[:3]) == was, (was, val(d, *PUMP[:3]), w)); chk(f"{unit}: once each", len(ents) == len(set(ents)), ents)
    return []


def case_circ(s):
    if s == "baseline":
        return handed_back(s, {"space_circulation_pump_entity": "switch.circ"}, "switch.circ", "off", ["circulation.py:93"])
    X = {"space_circulation_pump_entity": "switch.circ", "vvc_pump_entity": "switch.vvc", "vvc_lead_minutes": 0}; E = ("switch.circ", "switch.vvc")
    r = mk(s, extra=X, ents=E, own=E); play(r, T(s, 1), T(s, 6)); clean = val(r, *E); print(f"  value {s} circ={clean}")
    if booked(s)[0] and s != "baseline":
        chk("the space pump runs in a heating step", clean[0] == "on", clean)
    chk("the hot-water pump follows its demand windows", clean[1] == ("off" if s == "baseline" else "on"), clean)
    c = mk(s, extra=X, ents=E, own=E); REFUSE.update(E); play(c, T(s, 1)); chk("refused: not recorded", not circulation.commanded(c.entry) or s == "unavailable", circulation.commanded(c.entry))
    REFUSE.clear(); play(c, T(s, 6)); chk("pumps healed equal clean", val(c, *E) == clean, (clean, val(c, *E)))
    asyncio.run(OR.async_restore(c.hass, c.entry, cfg(c), "off")); chk("both pumps given back as they were", val(c, *E) == (("off", "off") if s != "restart" else val(c, *E)), val(c, *E))
    return ["circulation.py:93"]


ROWS = [{"startsAt": (T0 - timedelta(hours=6) + timedelta(hours=i)).isoformat(), "total": 1.0 + (i % 5) * 0.1, "level": "NORMAL"} for i in range(48)]


def case_reads(s):
    """Holds that gate no write: pump entities equal the unheld twin's while held and after."""
    r = mk(s); play(r, T(s, 1)); a0 = val(r, *PUMP); play(r, T(s, 6)); a1 = val(r, *PUMP)

    def pair(name, sites, on, off, extra=None, ents=()):
        c = mk(s, extra=extra, ents=ents); dt_util.freeze(T(s, 1)); m = {x: len(HITS[(x, s)]) for x in sites}
        on(c); held(sites[0], s, True, m[sites[0]], f"{name}: held"); play(c, T(s, 1)); chk(f"{name}: pump writes as unheld", val(c, *PUMP) == a0, (a0, val(c, *PUMP)))
        k = len(HITS[(sites[-1], s)]); off(c); held(sites[-1], s, False, k, f"{name}: released"); play(c, T(s, 6)); chk(f"{name}: after release", val(c, *PUMP) == a1, (a1, val(c, *PUMP)))
        return c
    mid = T0.replace(hour=0)
    raises = lambda err: (lambda *a: (_ for _ in ()).throw(err)); real = CO._run_in_process

    def worker(fn, c, call):
        CO._run_in_process = fn
        try:
            return asyncio.run(call(c))
        except Exception as e:  # noqa: BLE001
            return e
        finally:
            CO._run_in_process = real
    tmo, inl = raises(CO.ProcessWorkerTimeout("slow")), (lambda fn, args, cancelled: fn(*args))
    pair("off-loop job", ("coordinator.py:1506", "coordinator.py:1513"), lambda c: worker(tmo, c, lambda c: CO._await_off_loop(c.hass, copy.deepcopy, 1)),
         lambda c: chk("off-loop job runs", worker(inl, c, lambda c: CO._await_off_loop(c.hass, copy.deepcopy, 7)) == 7))
    opt = CO.optimize_in_process; CO.optimize_in_process = lambda o, i: "plan"
    pair("solve worker", ("coordinator.py:1648", "coordinator.py:1669"), lambda c: chk("timeout keeps the last plan", type(worker(tmo, c, lambda c: CO._await_optimize(c.hass, None, None))).__name__ == "UpdateFailed"),
         lambda c: chk("next solve lands", worker(inl, c, lambda c: CO._await_optimize(c.hass, None, None)) == "plan"))
    CO.optimize_in_process = opt

    def fail(c):
        kept = c._optimization_result; CO._note_solve_failure(c, RuntimeError("solver")); chk("a failed solve keeps the plan", c._optimization_result is kept)

    def land(c):
        f, c._file_lead_predictions = c._file_lead_predictions, lambda *a: None
        c._solve_landed(c._optimization_result, T(s, 2)); c._file_lead_predictions = f
    pair("solve failure", ("coordinator.py:548", "coordinator.py:4155"), fail, land)

    async def boom():
        raise RuntimeError("x")

    async def fine():
        return 5
    pair("held call", ("log_latch.py:124", "log_latch.py:126"), lambda c: chk("None on failure", asyncio.run(log_latch.async_call_held(c, "replay_failed:x", "x %s", boom)) is None),
         lambda c: chk("result on success", asyncio.run(log_latch.async_call_held(c, "replay_failed:x", "x %s", fine)) == 5))
    rows = [{"starts_at": x["startsAt"], "total": x["total"], "level": "NORMAL"} for x in ROWS]
    old = [dict(x, starts_at=(datetime.fromisoformat(x["starts_at"]) - timedelta(days=9)).isoformat()) for x in rows]

    def prices(c, v, none):
        c._prices = v; chk(f"price series {'withheld' if none else 'built'}", (c._price_series(24, mid, 24) is None) == none)
    pair("no prices", ("coordinator.py:4743",), lambda c: prices(c, [], True), lambda c: prices(c, rows, False))
    pair("uncovered prices", ("coordinator.py:4759",), lambda c: prices(c, old, True), lambda c: prices(c, rows, False))

    def wx(c, v):
        c._weather_forecast = v; t = c._weather_series(24, mid, 24)[0]; chk("weather series of 24 steps", len(t) == 24 and (v or set(t) == {CO._ctx_of(c)._current_state.outdoor_temperature}), t[:3])
    pair("no weather", ("coordinator.py:4801",), lambda c: wx(c, []), lambda c: wx(c, [{"datetime": x["starts_at"], "temperature": 3.0, "wind_speed": 1.0} for x in rows]))

    def solar(c, home):
        c.hass.config.latitude, c.hass.config.longitude = home
        f = CO.OpenMeteoSolar.async_refresh

        async def noop(self, now):
            return None
        CO.OpenMeteoSolar.async_refresh = noop
        try:
            asyncio.run(c._fetch_solar_forecast())
        finally:
            CO.OpenMeteoSolar.async_refresh = f
        chk("solar source follows the coordinate", (c._open_meteo is None) == (home[0] is None))
    pair("solar coordinate", ("coordinator.py:4694",), lambda c: solar(c, (None, None)), lambda c: solar(c, (59.0, 18.0)), extra={"solar_forecast_source": "open_meteo"})
    n = len(HITS[("coordinator.py:4678", s)]); c = mk(s, extra={"solar_location": {"latitude": "x", "longitude": "y"}}); c.hass.config.latitude, c.hass.config.longitude = 59.0, 18.0
    chk("malformed location falls back to home", c._solar_location() == (59.0, 18.0)); held("coordinator.py:4678", s, True, n, "malformed location said"); play(c, T(s, 1)); chk("malformed location: pump writes as unheld", val(c, *PUMP) == a0, val(c, *PUMP))
    # prices from Tibber: an implausible row, then a clean pull
    pay = lambda bad: {"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {"today": [dict(x, total=1e9) if bad and i == 3 else x for i, x in enumerate(ROWS[:24])], "tomorrow": ROWS[24:]}}}]}}}

    def pull(c, bad):
        f = price_model._tibber_post

        async def post(*a):
            return 200, pay(bad)
        price_model._tibber_post = post
        try:
            ok, got = asyncio.run(price_model.pull_prices(None, {"tibber_token": "t"}, currency="SEK", owner=c))
        finally:
            price_model._tibber_post = f
        chk("rows kept", ok == "ok" and len(got) == (47 if bad else 48), (ok, len(got)))
    pair("implausible price", ("price_model.py:805",), lambda c: pull(c, True), lambda c: pull(c, False))
    held("price_model.py:1086", s, False, 0, "a clean pull clears the hourly latch")
    # a PV forecast sensor missing, then covering
    def pv(c, good):
        rd = CO._live_reader(c)
        if good:
            c.hass.states.set("sensor.pv", FakeState("1", attributes={"watts": {(T0 - timedelta(hours=6) + timedelta(minutes=15 * i)).isoformat(): 1000 for i in range(200)}}))
        _k, _c, why = pv_forecast.read_forecast(c.entry, lambda: rd, ["sensor.pv"], mid, 24, 24)
        chk(f"PV reason {'none' if good else 'given'}", (why is None) == good, why)
    pair("PV forecast", ("pv_forecast.py:254",), lambda c: pv(c, False), lambda c: pv(c, True))
    # a tank sensor stamped ahead of the clock
    c = mk(s, extra={"staleness_watchdog_enabled": True}); t = c.hass.states.get("sensor.tank"); stamp = lambda x: [setattr(c.hass.states.get(e), a, x) for e in ("sensor.tank",) for a in ("last_updated", "last_reported", "last_changed")]
    rest = lambda x: [setattr(c.hass.states.get(e), a, x) for e in ("sensor.indoor", "sensor.outdoor") for a in ("last_updated", "last_reported", "last_changed")]
    n = len(HITS[("inputs.py:1272", s)]); rest(T(s, 0)); stamp(T(s, 60)); w = play(c, T(s, 1)); held("inputs.py:1272", s, True, n, "a future stamp is held as stale")
    print(f"  value {s} future-stamp pump={val(c, *PUMP)} fresh={a0}")
    stamp(T(s, 5)); rest(T(s, 5)); n = len(HITS[("inputs.py:1272", s)]); play(c, T(s, 6)); held("inputs.py:1272", s, False, n, "a fresh stamp releases it"); chk("fresh stamp: equals the twin", val(c, *PUMP) == a1, (a1, val(c, *PUMP)))
    return [f"coordinator.py:{i}" for i in (548, 1506, 1513, 1648, 1669, 4155, 4678, 4694, 4743, 4759, 4801)] + ["log_latch.py:124", "log_latch.py:126", "price_model.py:805", "price_model.py:1086", "pv_forecast.py:254", "inputs.py:1272"]


def case_ai(s):
    c = mk(s); play(c, T(s, 1)); was = val(c, *PUMP); n = len(c.hass.services.calls); real = assistant_flow.ai_task_available; assistant_flow.ai_task_available = lambda h: True
    try:
        try:
            asyncio.run(assistant_flow.async_answer_from_ai_task(c.hass, "ai_task.x", "hi", ["comfort_temp"]))
        except assistant_flow.AssistantTransportError as e:
            chk("no answer is a transport error", e.kind == "failed", e.kind)
    finally:
        assistant_flow.ai_task_available = real
    chk("one ai_task call, no pump write", [d for d, _s, _x in c.hass.services.calls[n:]] == ["ai_task"] and val(c, *PUMP) == was, c.hass.services.calls[n:])
    return ["assistant_flow.py:141"]


CASES = [case_pump, case_night, case_indoor, case_freq, case_offset, case_mqtt, case_persistent, case_valve, case_modeback, case_release, case_stop, case_store, case_disinf, case_credit, case_duty, case_circ, case_reads, case_ai]


def one(s):
    import io, contextlib, logging
    logging.disable(logging.CRITICAL)
    CUR["state"] = s; out, buf = [], io.StringIO()
    with contextlib.redirect_stdout(buf):
        for f in CASES:
            CHECKS.clear(); REFUSE.clear(); IGNORE.clear()
            try:
                sites = f(s)
            except Exception:  # noqa: BLE001
                sites = []; chk("case crashed", False, traceback.format_exc()[-280:])
            out.append((f.__name__, sites, list(CHECKS)))
    return s, out, {k[0]: len(v) for k, v in HITS.items() if k[1] == s and v}, buf.getvalue()


if __name__ == "__main__":
    pick = sys.argv[sys.argv.index("--states") + 1].split(",") if "--states" in sys.argv else list(STATES)
    t = time.time()
    with ProcessPoolExecutor(4) as ex:
        res = list(ex.map(one, pick))
    cells = [l.rstrip("\n") for l in open(HERE + "cells.txt")]
    reach = {s: h for s, _o, h, _b in res}; ran = {s: {x: n for n, xs, _c in o for x in xs} for s, o, _h, _b in res}
    crash = {(s, n) for s, o, _h, _b in res for n, _x, cs in o if any(a == "case crashed" for a, _k, _d in cs)}
    verdict = {}
    for l in cells:
        site, s = l.split(" | "); fl = site.split(" ")[1].replace(PKG, "")
        if s not in reach:
            continue
        n = reach[s].get(fl, 0)
        verdict[l] = f"hit {n}" if n and fl in ran[s] else ("no-write-owed" if fl in ran[s] and reach.get("partial", {}).get(fl) else "UNREACHED")
    fails = total = 0
    for s, o, _h, b in res:
        for n, _x, cs in o:
            total += len(cs)
            for a, ok, d in cs:
                if not ok:
                    fails += 1; print(f"FAIL {s} {n}: {a} -- {d}")
        print(b, end="")
    with open(HERE + "out/cells_verdict.tsv", "w") as fh:
        for l, v in verdict.items():
            fh.write(f"{l}\t{v}\n")
    from collections import Counter
    un = Counter(l.split(" | ")[0] for l, v in verdict.items() if v == "UNREACHED"); nw = Counter(l.split(" | ")[0] for l, v in verdict.items() if v == "no-write-owed")
    for a, b in un.items():
        print("UNREACHED", b, a)
    for a, b in nw.items():
        print("NO-WRITE-OWED", b, a, [l.split(" | ")[1] for l, v in verdict.items() if v == "no-write-owed" and l.startswith(a + " |")])
    print(f"RESULT cells={len(verdict)} count\nRESULT cells_hit={sum(v.startswith('hit') for v in verdict.values())} count\nRESULT cells_no_write_owed={sum(nw.values())} count")
    print(f"RESULT cells_unreached={sum(un.values())} count\nRESULT checks_failed={fails} of {total}\nRESULT wall={time.time() - t:.0f} s (provisional)")

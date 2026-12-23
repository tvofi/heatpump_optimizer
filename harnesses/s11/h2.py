"""Verifier's own checks for D6-s11-01..13. Run from a tree root:
PYTHONPATH=tests/hastub:tests:custom_components python3 <path>/h2.py [name ...]
FALSE = the sentence/behaviour claim of the finding is reproduced; TRUE = it is not."""
import asyncio, inspect, json, sys, traceback, types, logging
from datetime import datetime, timedelta, timezone
from unittest import mock
import numpy as np
from harness import FakeHass, FakeEntry, FakeState
from homeassistant.helpers import issue_registry as ir
from homeassistant.util import dt as dt_util
from heatpump_optimizer import (const as K, thermal_model as tm, coordinator as cm, services as svc, grid_fee as gf,
    topology, legionella as leg, supply_hold as sh, pump_arbiter as pa, quiet_windows as qw, silent_mode as sm,
    device_prefill as dp, modbus_prefill as mp, name_match as nm, sysid as Y, store as st, ledger, defrost, tariff, price_model as pm)
C = cm.HeatPumpOptimizerCoordinator
BASE = {"tibber_token": "x", "weather_entity": "weather.home"}
CHECKS = {}
def check(f): CHECKS[f.__name__] = f; return f
def run(c): return asyncio.run(c)
def coord(cfg=None, hass=None, **kw): return C(hass or FakeHass(), FakeEntry(data={**BASE, **(cfg or {})}, **kw))
def S(v, **a): return FakeState(v, attributes=a)
def issues(h):
    return sorted(i[1] for i in getattr(h, "issues", []))
def src(o): return inspect.getsource(o)

# ---------------- s11-01 notices: instance A raises, fresh instance B sees the condition ended
@check
def n_price():
    h = FakeHass(); why = types.SimpleNamespace(price_suffix="", price_placeholders=lambda: {"error": "x"})
    def fail(c):
        with mock.patch.object(cm.issues, "note_price_outage", lambda hass, reason, cycles, *a, **k: (cm.issues.set_issue(hass, "price_feed_stale", True, placeholders={"error": "x"}), True)[1]):
            try: c._tibber_fetch_failed(why)
            except Exception as e: return repr(e)
    a = coord(hass=h); e = fail(a); raised = issues(h); a._tibber_fetch_recovered(); same = issues(h)
    fail(a); b = coord(hass=h); b._tibber_fetch_recovered()
    return "price_feed_stale" in issues(h), f"raised={raised} {e or ''}; same instance cleared={same}; fresh instance after success leaves {issues(h)}"

@check
def n_mode():
    h = FakeHass()
    a = coord(hass=h); a._pump_signals = types.SimpleNamespace(mode_source=cm.pump_signals.MODE_SOURCE_EXPIRED); a._pump_mode_last_good = None
    a._check_pump_mode_expired(); raised = issues(h)
    b = coord(hass=h); b._pump_signals = types.SimpleNamespace(mode_source="live"); b._check_pump_mode_expired()
    return "pump_mode_unreadable" in issues(h), f"raised={raised}; after reload, mode readable: {issues(h)}"

@check
def n_cooling():
    h = FakeHass(); inp = types.SimpleNamespace(hass=h, config={"heat_pump_mode_entity": "select.m"}, mode="auto", entry_released=False)
    cooling = types.SimpleNamespace(text_key="cool", label="Cooling")
    with mock.patch.object(sh, "cooling_mode", lambda *a: cooling): sh.note_cooling(pa.ArbiterState(), inp, None, True)
    raised = issues(h)
    with mock.patch.object(sh, "cooling_mode", lambda *a: None): sh.note_cooling(pa.ArbiterState(), inp, None)
    return bool(issues(h)) and bool(raised), f"raised={raised}; fresh arbiter state, mode not cooling: {issues(h)}"

def guard(h, due):
    cls = [c for n, c in inspect.getmembers(leg, inspect.isclass) if hasattr(c, "check_mode_block")][0]
    o = object.__new__(cls); o.hass = h; o.mode_block_notice = None
    o._params = lambda: types.SimpleNamespace(dhw_enabled=True, legionella_cycle_active=due is not None)
    o.due_in_hours = lambda: due
    def notice(i, k, v, p): cm.issues.set_issue(h, i, v is not None, placeholders={k: str(v), "interval_days": "7"})
    o._interval_notice = notice
    return o
@check
def n_blocked():
    h = FakeHass(); guard(h, -5.0).check_mode_block(True); raised = issues(h)
    guard(h, None).check_mode_block(True)
    return "dhw_legionella_mode_blocked" in issues(h), f"raised={raised}; fresh guard with the cycle turned off: {issues(h)}"

@check
def n_off_step():
    h = FakeHass(); cls = leg.OffStepNotice
    cm.issues.set_issue(h, "dhw_legionella_off_step", True, placeholders={})
    o = cls.__new__(cls); o.hass = h; o.signature = None
    o.check(types.SimpleNamespace(dhw_legionella_temp=60.0, dhw_enabled=False, legionella_cycle_active=False), {})
    return "dhw_legionella_off_step" in issues(h), f"fresh instance, condition ended: {issues(h)}"

# ---------------- s11-02
@check
def zone_curve():
    def flow(**kw):
        p = tm.ThermalParameters.from_config({"two_zone_mode": "off", "mixing_valve_mode": "none", **kw})
        return p.two_zone_enabled, tm.ThermalModel(p).flow_target_for_indoor(21.0, -10.0)
    a = flow(); b = flow(upper_floor_heat_loss=0.25, lower_floor_heat_loss=0.25); c = flow(house_heat_loss_coefficient=0.4)
    return abs(b[1] - a[1]) > 1 and abs(c[1] - a[1]) < 0.01, f"one zone {not a[0]}: curve default={a[1]:.2f}, floor losses 0.25={b[1]:.2f}, house loss 0.4={c[1]:.2f}"

# ---------------- s11-03
@check
def fee_newline():
    out = []
    firsts = ["06:00-22:00 = 0.25", "Nov-Mar = 0.25", "= 0.1"]
    seconds = ["22:00-06:00 = 0.10", "Nov-Mar 06:00-22:00 = 0.3", "= 0.05"]
    for a in firsts:
        for b in seconds:
            out.append((b[0].isdigit(), gf.spec_problem(a + "\n" + b)))
    dig = [p for d, p in out if d]; other = [p for d, p in out if not d]
    return all(dig) and not any(other), f"second line opens with a digit: refused {sum(map(bool,dig))}/{len(dig)}; otherwise refused {sum(map(bool,other))}/{len(other)}"

# ---------------- s11-04
@check
def layout_english():
    h = FakeHass(); h.config.language = "nb"
    c = coord(hass=h); e = FakeEntry(data=dict(BASE)); e.runtime_data = c
    h.config_entries.async_entries = lambda *a, **k: [e]
    from homeassistant.config_entries import ConfigEntryState
    e.state = ConfigEntryState.LOADED
    keys = [k for k in topology.LAYOUTS]
    nb = json.load(open("custom_components/heatpump_optimizer/translations/nb.json"))
    got = None
    for k in keys:
        try: run(svc.handle_apply_topology(h, types.SimpleNamespace(data={"layout": k}, context=None)))
        except Exception as ex:
            ph = getattr(ex, "translation_placeholders", None)
            if ph and "requirement" in ph: got = (k, ph); break
            err = repr(ex)
    return bool(got) and got[1]["requirement"] == topology.LAYOUTS[got[0]].requirement, f"nb install, refusal placeholders={got if got else err}"

# ---------------- s11-06
def services_world(stored):
    h = FakeHass(); e = FakeEntry(data={**BASE, **stored}); c = C(h, e); e.runtime_data = c
    from homeassistant.config_entries import ConfigEntryState
    e.state = ConfigEntryState.LOADED; h.config_entries.async_entries = lambda *a, **k: [e]
    return h, e, c
@check
def off_overlap():
    res = {}
    for name in ("handle_set_thermal_params", "handle_apply_schedule"):
        h, e, c = services_world({"quiet_off_windows": "06:00-08:00", "dhw_enabled": True})
        fn = getattr(svc, name)
        data = {"dhw_windows": "07:00-09:00"}
        c.async_request_refresh = mock.AsyncMock(); c.async_update_config = mock.AsyncMock()
        try: run(fn(h, types.SimpleNamespace(data=data, context=None, return_response=True))); res[name] = "accepted"
        except Exception as ex: res[name] = f"{type(ex).__name__}: {str(ex)[:80]}"
        res[name + ":stored"] = {**e.data, **e.options}.get("dhw_windows")
    try:
        svc._refuse_quiet_conflicts({"quiet_off_windows": "07:00-09:00"}, [FakeEntry(data={"dhw_windows": "06:00-08:00"})]); control = "accepted"
    except Exception as ex: control = "refused"
    return res["handle_set_thermal_params"] == "accepted" and res["handle_apply_schedule"] == "accepted", f"{res}; control (quiet field sent)={control}"

# ---------------- s11-07
@check
def silent_floor_text():
    from heatpump_optimizer import config_flow as cf
    row = [f for f in cf._FIELDS] if hasattr(cf, "_FIELDS") else []
    s = src(cf)
    lo = "_number(CAPACITY_FLOOR_FRACTION, 1.0, 0.05" in s
    return not lo, f"the form that shows the refusal bounds the fraction to >= {K.CAPACITY_FLOOR_FRACTION} (selector min), so 'fraction x max' equals ceiling_kw for every enterable value: {sm.ceiling_kw(0.6,5.0)} = {0.6*5.0}"
@check
def silent_measured():
    st_ = {"sensor.p": S("0.02", unit_of_measurement="kW", device_class="power")}
    cfg = {"silent_mode_power_fraction": 0.9, "heat_pump_power_entity": "sensor.p"}
    a = qw.silent_cap_kw({"silent_mode_power_fraction": 0.9}, st_.get, 4.0)
    b = qw.silent_cap_kw(cfg, st_.get, 4.0)
    st_["sensor.p"] = S("3.9", unit_of_measurement="kW", device_class="power")
    c = qw.silent_cap_kw(cfg, st_.get, 4.0)
    return a != b, f"fraction 0.9 of 4 kW: no meter cap {a}; meter idle 0.02 kW cap {b}; meter 3.9 kW (not in silent mode) cap {c}"

# ---------------- s11-08 wizard
@check
def wizard_source():
    from heatpump_optimizer import config_flow as cf
    body = src(cf.HeatPumpOptimizerConfigFlow.async_step_device_prefill)
    roles = ("r404", "r405", "r406", "unit_capacity", "compressor_freq_sensor", "heat_pump_capacity_limited_entity")
    reach = {r: (r in nm.ROLE_FILTERS) or any(r == x for t, _s, _p in dp._SOURCES.values() for x, _sc in t.values()) for r in roles}
    sug = mp.infer({"r404": ("sensor.a", "55", 1.0), "r405": ("sensor.b", "60", 1.0), "r406": ("sensor.c", "45", 1.0),
                    "unit_capacity": ("sensor.d", "12", 1.0), "compressor_freq_sensor": ("sensor.zzz_frequency", "50", 1.0),
                    "heat_pump_capacity_limited_entity": ("binary_sensor.zzz_night", "off", 1.0)}, {})
    scales = {sc for t, _s, _p in dp._SOURCES.values() for _x, sc in t.values()}
    return "candidates(" not in body and scales == {1.0} and all(reach.values()), f"wizard uses register-prefix route={'candidates(' in body}; table scales={scales}; reachable={reach}; suggestions at scale 1={sug}"

# ---------------- s11-09
def svc_multi(handler, answers, data=None):
    coords = []
    for i, a in enumerate(answers):
        c = types.SimpleNamespace(); coords.append((f"e{i}", c)); c.answer = a
    return coords
def text_of(coro):
    try: run(coro); return "no error"
    except Exception as ex: return str(ex)
@check
def r_runopt_no_prices():
    h = FakeHass(); cs = svc_multi(None, ["no_prices", "solve_failed"])
    async def now_(c): return c.answer
    with mock.patch.object(svc, "_loaded_coordinators", lambda *a: cs), mock.patch.object(svc, "async_optimize_now", now_):
        t = text_of(svc.handle_run_optimization(h, types.SimpleNamespace(data={})))
    return "e0, e1: fewer than four" in t, t
@check
def r_runopt_auth():
    from heatpump_optimizer import solve_gate
    from heatpump_optimizer.price_model import PriceFailure
    c = coord(); c._mode = "auto"; c._tibber_start_reauth = lambda: None
    async def refresh():
        try:
            c._tibber_fetch_failed(PriceFailure("Tibber refused the token"), auth=True)
        except Exception as ex:
            c.last_update_success = False; c.last_exception = ex
    c.async_refresh = refresh
    reason = run(solve_gate.async_optimize_now(c))
    return reason == "solve_failed", f"refused token raises {type(c.last_exception).__name__} key={getattr(c.last_exception, 'translation_key', None)} -> reason {reason!r}, no solve ran"
def simulate(answers):
    h = FakeHass(); cs = svc_multi(None, answers)
    for _i, c in cs:
        async def sim(*a, _c=c, **k): return {"error": _c.answer}
        c.async_simulate = sim
    body = src(svc)
    fn = svc.handle_simulate if hasattr(svc, "handle_simulate") else svc.handle_simulate_plan
    names = set(__import__("re").findall(r"coord\.(\w+)\(", src(fn)))
    for _i, c in cs:
        for n in names: setattr(c, n, getattr(c, "async_simulate"))
        c.thermal_params = types.SimpleNamespace(dhw_setpoint=55.0, dhw_min_temp=45.0)
    with mock.patch.object(svc, "_loaded_coordinators", lambda *a: cs):
        return text_of(fn(h, types.SimpleNamespace(data={}, return_response=True)))
@check
def r_sim_no_plan():
    t = simulate(["no_plan", "no_prices"]); return "e0, e1: no plan exists" in t, t
@check
def r_sim_no_prices():
    t = simulate(["no_prices", "no_plan"]); return "e0, e1: fewer than four" in t, t
@check
def r_restore_undo():
    async def go():
        h = FakeHass(); e = FakeEntry(data=dict(BASE)); c = C(h, e)
        for s_ in (*cm._restored_stores(c), c._snapshot_store): s_.async_wait_for_read = mock.AsyncMock()
        c._snapshot_ring.snapshots.append({"before_reset": True, "taken_at": "x", "stores": {}, "entry_data": {}, "entry_options": {}})
        with mock.patch.object(cm, "_async_undo_factory_reset", mock.AsyncMock(return_value=False)), mock.patch.object(svc, "_manual_targets", lambda *a: [("e0", c)]):
            await svc.handle_restore_snapshot(h, types.SimpleNamespace(data={}))
    t = text_of(go())
    return "No learner snapshot qualifies" in t, t

# ---------------- s11-10 sysid
UTC = timezone.utc
T0 = datetime(2026, 1, 10, 23, 0, tzinfo=UTC)
def sweep(interval_min, kind="sweep"):
    x = Y.SystemIdentification(); probe = types.SimpleNamespace(learned_max_kw=lambda s: None, probe_since=lambda: None)
    x.arm(T0 - timedelta(hours=1), probe=probe, sweep=tuple((0, k) for k in (0.5, 1.0, 1.5, 2.0, 2.5)) if kind == "sweep" else None)
    armed = x.result.reason
    p = tm.ThermalParameters.from_config({})
    house = Y.HousePlant(ua=0.1, capacity=60.0, gains=0.3, slab_mass=20.0, slab_transfer=1.0)
    prices = np.ones(192); prices[96:] = 3.0
    cmds = []
    for i in range(16):
        v = x.step(T0 + timedelta(minutes=interval_min * i), 21.0, 2.0, 1.0, prices, 0, 2.5, 3.0, 1.0, house)
        if v is not None: cmds.append(round(float(v), 2))
        if not x.active: break
    return armed, cmds, x.result.reason
@check
def sy_minutes():
    a, cmds, r = sweep(60)
    return "30 minutes" in a, f"interval option 10..120; at 60 min cycles armed text={a!r}; {len(cmds)} commands lasting 60 min each"
@check
def sy_held():
    a, cmds, r = sweep(60)
    return f"held {len(cmds)} of" not in r, f"commands sent={cmds}; published={r!r}"
@check
def sy_probe():
    a, cmds, r = sweep(90, "probe")
    return f"ran {len(cmds)*1.5:.1f} h" not in r, f"{len(cmds)} commands x 90 min = {len(cmds)*1.5} h; published={r!r}"
@check
def sy_warm():
    cfg = {"pump_duty_mode": "control", "heat_pump_power_entity": "sensor.p", "space_setpoint_unit": "flow", "space_setpoint_entity": "number.f", "flow_heat_c": 40.0}
    inp = types.SimpleNamespace(config=cfg, hass=FakeHass(), state=types.SimpleNamespace(space_start_hysteresis_k=None))
    band = pa.sweep_band_k(inp)
    return band is not None and band < Y.SWEEP_MIN_BAND_K, f"ceiling 40 C configured, no water reading: band={band} K -> {Y.SWEEP_WARM_REASON!r}"
@check
def sy_drift():
    ua, c, g, dt = 0.2, 10.0, 0.3, 0.5
    def series(bump):
        room, rows = 21.0, []
        for i in range(12):
            ph = Y.PHASE_SETTLING if i < 4 else (Y.PHASE_STEP if i < 8 else Y.PHASE_RELAX)
            q = 3.9 if i < 4 else (6.0 if i < 8 else 0.0)
            rows.append([i, room, q, ph]); room += dt * (q + g - ua * room) / c
        rows[3][2] += bump
        x = Y.SystemIdentification()
        x.samples = [Y.SysIdSample(T0 + timedelta(hours=i * dt), r, 0.0, q, ph) for i, r, q, ph in rows]
        return x.identify().reason
    got = {b: series(b) for b in (0.0, -2.0, 2.0)}
    return "sensor drift collapsed into heat-loss" in got.values(), f"exact sensors, one settle power sample off by kW: {got}"

# ---------------- s11-11
@check
def dhw_fallback():
    seen = []
    class Hd(logging.Handler):
        def emit(s, r): seen.append(r.getMessage())
    lg = logging.getLogger("heatpump_optimizer.thermal_model"); hd = Hd(); lg.addHandler(hd)
    p = tm.ThermalParameters.from_config({"dhw_enabled": True, "dhw_windows": "7 till 9"})
    lg.removeHandler(hd)
    c = coord({"dhw_enabled": True, "dhw_windows": "7 till 9"}); w = c._dhw_effective_windows()
    from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
    from heatpump_optimizer import dhw_planner as dpl
    cls = [c for n, c in inspect.getmembers(dpl, inspect.isclass) if "_effective_dhw_windows" in vars(c)][0]
    o = cls.__new__(cls); o.model = tm.ThermalModel(p)
    wins, learned = o._effective_dhw_windows()
    return any("always-available" in m for m in seen) and wins != [(0.0, 24.0)], f"warning logged={bool(seen)}; planner then plans {wins} (learned={learned})"

# ---------------- s11-12 store
def price_payload():
    m = pm.PriceShapeModel(); return m.as_dict()
@check
def st_row():
    base = price_payload(); d = json.loads(json.dumps(base)); d["quarter_factors"][0][3] = 50.0
    got = pm.PriceShapeModel.from_dict(d).as_dict()["quarter_factors"][0]
    n = sum(abs(a - b) > 1e-9 for a, b in zip(got, base["quarter_factors"][0]))
    d2 = json.loads(json.dumps(base)); d2["shapes"][0][3] = "x"
    for r in d2["shapes"]: r[10] = r[10] if r[10] != "x" else r[10]
    d2["shapes"][1][5] = 2.0
    g2 = pm.PriceShapeModel.from_dict(d2).as_dict()["shapes"]
    return n != 96 or set(g2[1]) == {1.0}, f"quarter_factors: one cell 50.0 changes {n}/96 cells of the row (sentence: the whole row); unreadable shape cell: both rows flat={all(set(r)=={1.0} for r in g2)}"
@check
def st_pair():
    seen = []
    class Hd(logging.Handler):
        def emit(s, r): seen.append(r.getMessage())
    lg = logging.getLogger("heatpump_optimizer.price_model"); hd = Hd(); lg.addHandler(hd)
    d = price_payload(); d["days"] = ["x", 3]
    got = pm.PriceShapeModel.from_dict(d).as_dict()["days"]; lg.removeHandler(hd)
    return got == [0, 0] and not seen, f"unreadable day count: days={got}, warnings={seen}"
@check
def st_receipt():
    rep = {"2025-12": {"month": "2025-12", "lines": {"spot": {"kwh": 1.0, "sek": 2.0}}, "reasons": {}, "total_kwh": 1.0, "total_sek": "x", "reasons_reconcile": True}}
    admit = lambda k, rec: all(v != "x" for v in rec.values())
    got = ledger.stored_reports(rep, admit)
    return "2025-12" in got, f"unreadable total_sek: receipt kept={'2025-12' in got}, total_sek={got.get('2025-12',{}).get('total_sek')}"
@check
def st_bucket():
    d = defrost.DefrostDerate(); base = d.as_dict()
    for g in ("factors", "counts", "duty", "duty_counts", "duty_events"):
        base[g][2][1] = {"factors": 0.8, "counts": 7, "duty": 0.2, "duty_counts": 5, "duty_events": 3}[g]
    out = {}
    for f in ("factors", "duty"):
        x = json.loads(json.dumps(base)); x[f][2][1] = "x"
        got = defrost.DefrostDerate.from_dict(x).as_dict()
        out[f] = [g for g in ("factors", "counts", "duty", "duty_counts", "duty_events") if got[g][2][1] != base[g][2][1]]
    return any(len(v) < 5 for v in out.values()), f"grids restarted by one unreadable cell: {out}"
@check
def st_window():
    t = tariff.PeakTracker(); base = t.as_dict()
    base.update(window_sum=3.0, window_samples=2, window_wsum=5.0, window_weight=2.0, window_factor=0.5)
    keys = ("window_sum", "window_samples", "window_wsum", "window_weight", "window_factor")
    ref = tariff.PeakTracker.from_dict(dict(base)).as_dict(); out = {}
    for f in keys:
        got = tariff.PeakTracker.from_dict({**base, f: "x"}).as_dict()
        out[f] = [k for k in keys if got.get(k) != ref.get(k)]
    return any(len(v) < 5 for v in out.values()), f"accumulators restarted per bad cell: {out}"
@check
def st_message():
    seen = []
    class Hd(logging.Handler):
        def emit(s, r): seen.append(r.getMessage())
    lg = logging.getLogger("heatpump_optimizer.store"); lg.setLevel(10); hd = Hd(); lg.addHandler(hd)
    st._log_off_domain(types.SimpleNamespace(key="heatpump_optimizer_e_energy"), {"bogus": 1})
    lg.removeHandler(hd)
    return bool(seen) and " 1 stored field" not in seen[0], f"one undeclared field: {seen}"

# ---------------- s11-13
@check
def combi_heading():
    cfg = {"mixing_valve_mode": "smart_write", "buffer_tank_volume": 500.0, "dhw_enabled": True, "dhw_combi_tank_enabled": True}
    setup = topology.describe_setup(cfg, "en")
    out = {}
    for lang in ("en", "sv", "nb", "da", "de", "fi"):
        s = topology.describe_setup(cfg, lang)
        fn = topology.render_text_summary
        params = list(inspect.signature(fn).parameters)
        txt = fn(s, lang) if len(params) > 1 else fn(s)
        out[lang] = [l for l in txt.splitlines() if any(w in l.lower() for w in ("hot water", "varmtvann", "varmvatten", "varmt vand", "brugsvand", "bereder", "beholder", "warmwasser", "käyttövesi", "tappvarm"))][:4]
    return "Hot water tank" in "\n".join(out["en"]), f"dhw_source={setup.get('dhw_source', setup.get('dhw', {}))!s:.120}; heading lines={out}"

if __name__ == "__main__":
    for n in (sys.argv[1:] or list(CHECKS)):
        try:
            bad, ev = CHECKS[n](); print(n, "FALSE" if bad else "TRUE", ev)
        except Exception as e:
            print(n, "ERR", type(e).__name__, str(e)[:200], " | ".join(traceback.format_exc().splitlines()[-5:-1])[:300])

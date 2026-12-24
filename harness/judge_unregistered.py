#!/usr/bin/env python3
"""The judge's own harness for the round-12 findings without a register row.

Run from a checkout root:
    PYTHONPATH=tests/hastub:tests:custom_components python3 judge_unregistered.py <arm>
Arms: s2_07 s3_01 s3_03 s3_04 s1_02 s2_04 s2_05 s2_06 skips. Each prints its number,
its perturbation (`pert_`) and its null control (`null_`).
Count keys: the values production delivers (a restored window, a sample, a state field).
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
import ast, asyncio, contextlib, inspect, io, json, pathlib, re, subprocess, sys, tempfile, time
from datetime import datetime, timedelta, timezone
ROOT = pathlib.Path.cwd()
for p in ("tools/audit/classes", "tests", "tests/hastub", "custom_components"):
    sys.path.insert(0, str(ROOT / p))
T0 = datetime(2026, 1, 15, 10, tzinfo=timezone.utc)
OPT = {"topology_layout": "two_tank_4way", "two_zone_mode": "on", "mixing_valve_mode": "smart_write",
       "wood_furnace_enabled": True, "external_heat_enabled": True, "tank_coupling": "joined",
       "pump_inlet": "joining_pipe", "wood_tank_volume": 500, "buffer_tank_volume": 200,
       "buffer_tank_temp_entity": "sensor.buf", "wood_tank_top_entity": "sensor.wt",
       "wood_tank_bottom_entity": "sensor.wb", "heat_pump_supply_temp_entity": "sensor.sup",
       "heat_pump_power_entity": "sensor.pwr", "optimization_interval": 15}


def out(k, v):
    print(f"RESULT {k}={v}")


def s2_07():
    from heatpump_optimizer import flow_lift as fl
    def drive(supply, store, dhw=True, fixed=False, direct=False):
        b = fl.FlowCurveBias()
        ch = b.charge_dhw if dhw else b.charge_space
        orig = fl.ChargeOffset.observe
        if fixed:
            def obs(self, s, t, *a, **k):
                if s is not None and t is not None and 0.0 <= s - t <= fl.FLOW_SUPPLY_MAX_C:
                    orig(self, s, t, *a, **k)
            fl.ChargeOffset.observe = obs
        try:
            for s, t in [(60.0, 45.0)] * 20 + [(supply, store)]:
                if direct:
                    ch.observe(s, t)
                else:
                    b.observe_temps(s, returned=t - 5)
                    b.fold_charge(1.0 if dhw else 0.0, 0.2, None if dhw else t, t if dhw else None, None)
        finally:
            fl.ChargeOffset.observe = orig
        r = fl.FlowCurveBias.from_dict(json.loads(json.dumps(b.as_dict())))
        rc = r.charge_dhw if dhw else r.charge_space
        return len(ch.samples), len(rc.samples), ch.offset_k(10.0), rc.offset_k(10.0)
    for name, a in {"dhw_95_over_12": dict(supply=95, store=12), "space_95_over_12": dict(supply=95, store=12, dhw=False),
                    "null_60_over_45": dict(supply=60, store=45),
                    "production_supply_below_store": dict(supply=35, store=45),
                    "direct_call_supply_below_store": dict(supply=35, store=45, direct=True),
                    "pert_95_over_12_bounded_at_observe": dict(supply=95, store=12, fixed=True)}.items():
        n, m, o0, o1 = drive(**a)
        out(f"{name}", f"held {n} restored {m} lost {n-m} offset_k {o0:.1f}->{o1:.1f}")
    cells = [(s, t) for s in range(20, 101, 5) for t in range(5, 96, 5) if s > t]
    out("reachable_cells_over_75K", f"{sum(s - t > 75 for s, t in cells)} of {len(cells)} (supply 20..100, store 5..95)")


def _coord():
    from harness import FakeEntry, FakeHass
    from heatpump_optimizer import coordinator as cm
    c = cm.HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data={}, options=dict(OPT)))
    c._measured_power = 2.5
    c._current_state.outdoor_temperature = 0.0
    c._current_state.buffer_tank_temperature = 50.0
    c._current_action = {"power": 2.5, "dhw_power": 0.0}
    c._thermal_params.charge_offset_space_k = 5.0
    return c


def _day(skip, advance=False, linear=False, n=24):
    from homeassistant.util import dt as dt_util
    c, seen = _coord(), []
    try:
        for k in range(1, n + 1):
            now = T0 + timedelta(minutes=15 * k)
            dt_util.freeze(now)
            wood = 30.0 + (0.25 * k if linear else (0.5 if k % 2 else 0.0) + 0.1 * k)
            c._current_state.wood_tank_temperature = wood
            c._flow_bias.observe_temps(55.0, heat_output_kw=8.0, returned=40.0)
            gone = k in skip
            c._pending_prediction = None if gone else {"when": now - timedelta(minutes=15), "split": (2.5, 0.0), "power": 2.5}
            if gone and advance:
                c._flow_bias.advance_coupling(now, wood)
            before = len(c._flow_bias.coupling.samples)
            c._record_accuracy()
            if len(c._flow_bias.coupling.samples) > before:
                seen.append((k, c._flow_bias.coupling.samples[-1], c._flow_bias.coupling.rate[0]))
    finally:
        dt_util.freeze(None)
    return {k: (s, d) for k, s, d in seen}, c._flow_bias.coupling.phi()


def s3_04():
    for name, skips in {"one_gap_in_24": {8}, "four_gaps_in_24": {6, 10, 14, 18}}.items():
        ref, phi0 = _day(set())
        for arm, kw in {"": {}, "pert_advance_": {"advance": True}}.items():
            got, phi = _day(skips, **kw)
            off = [k for k in got if abs(got[k][0] - ref[k][0]) > 1e-6]
            out(arm + name, f"wrong samples {len(off)} of {len(got)}, spans {sorted({round(v[1], 2) for v in got.values()})} h, "
                f"worst {max([abs(got[k][0]-ref[k][0]) for k in off] or [0]):.4f}, phi {phi0:.4f}->{phi:.4f}")
    ref, _ = _day(set(), linear=True)
    got, _ = _day({8}, linear=True)
    out("null_linear_rise_worst_error", round(max(abs(got[k][0] - ref[k][0]) for k in got), 5))


def s3_01():
    from heatpump_optimizer import flow_lift as fl, thermal_model as tm
    c = _coord()
    c._current_state.wood_tank_temperature = 31.0
    n = [0]; real = tm.ThermalModel.simulate_step
    def spy(self, *a, **k):
        n[0] += 1
        return real(self, *a, **k)
    def once():
        return fl.coupling_sample(c._thermal_params, c._thermal_model, c._current_state, 2.5, 8.0, (0.25, 4.0))
    tm.ThermalModel.simulate_step = spy; once(); tm.ThermalModel.simulate_step = real
    out("kernel_steps_per_cycle", n[0])
    ts = []
    for _ in range(3000):
        a = time.thread_time_ns(); once(); ts.append(time.thread_time_ns() - a)
    ts.sort()
    out("loop_cpu_ms_per_cycle_median", round(ts[1500] / 1e6, 4)); out("loop_cpu_ms_p99", round(ts[2970] / 1e6, 4))
    c._thermal_params.tank_coupling = "separate"
    a = time.thread_time_ns(); r = once()
    out("null_separate_ms", f"{(time.thread_time_ns()-a)/1e6:.4f} sample {r}")
    c = _coord(); c._current_state.wood_tank_temperature = 31.0
    a = time.thread_time_ns(); s = c._current_state
    for _ in range(96):
        s = c._thermal_model.simulate_step(s, 2.0, 0.0, dt_hours=0.25)
        s = s[0] if isinstance(s, tuple) else s
    out("pert_96_steps_in_the_same_place_ms", round((time.thread_time_ns() - a) / 1e6, 3))


def s3_03():
    from heatpump_optimizer import external_heat as eh
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, pump_heat_now_kw
    def run(gap, hold=False, coupled=True, active=True, hours=6):
        p = ThermalParameters.from_config(dict(OPT, **({} if coupled else {"tank_coupling": "separate", "pump_inlet": "buffer_bottom"})))
        p.charge_offset_space_k = 5.0
        m = ThermalModel(p)
        d = eh.ExternalHeatDetector(eh.ExternalHeatConfig(enabled=True, wood_tank_volume_l=500.0))
        real = eh.account_provenance
        if hold:
            def held(e, o, prev, obs):
                got = real(e, o, prev, obs)
                miss = e is not None and obs.pump_heat_kw is None
                return (min(o, e), eh.fire_share_of(min(o, e), e), got[2]) if miss else got
            eh.account_provenance = held
        rows = []
        try:
            for k in range(8 + 4 * hours):
                power = None if gap and k == 8 else (2.5 if k < 8 else 0.4)
                heat = pump_heat_now_kw(m, None, 0.0, power)
                if active:
                    d.state.active = True
                d.update(eh.ExternalHeatObservation(now=T0 + timedelta(minutes=15 * k), wood_top=60.0, wood_bottom=45.0,
                         buffer_temp=58.0, hp_tank_temp=35.0, outlet_temp=50.0, space_demand_kw=4.0, plant=p, pump_heat_kw=heat))
                if active and not d.state.active:
                    d.state.active = True
                rows.append((d.state.pump_origin_kwh, d.state.fire_share, d.state.free_heat_kw))
        finally:
            eh.account_provenance = real
        return rows
    def show(name, a, b):
        ex = sum(y[2] - x[2] for x, y in zip(a[8:], b[8:])) * 0.25
        rec = next((k * 15 for k, (x, y) in enumerate(zip(a[8:], b[8:])) if k and abs(x[0] - y[0]) < 0.05), None)
        out(name, f"origin before {b[7][0]:.2f} at gap {b[8][0]:.2f} kWh, fire share {b[7][1]:.2f}->{b[8][1]:.2f}, "
            f"free heat {b[7][2]:.2f}->{b[8][2]:.2f} kW, excess free heat over 6 h {ex:.2f} kWh, minutes to recover {rec}")
    base = run(False)
    show("one_cycle_no_power_reading", base, run(True))
    show("pert_hold_when_heat_unknown", base, run(True, hold=True))
    show("null_no_gap", base, run(False))
    show("null_separate_tanks", run(False, coupled=False), run(True, coupled=False))


def s1_02():
    from heatpump_optimizer import services as sv
    fns = [f for _, f in inspect.getmembers(sv, inspect.isfunction)
           if f.__module__ == sv.__name__ and "simulate_plan_no_plan" in inspect.getsource(f)]
    f = min(fns, key=lambda f: len(inspect.getsource(f)))
    raw = "RAW ENGLISH EXCEPTION TEXT"
    def leak(fn):
        try:
            e = fn({"error": raw, "rate_limited": False})
        except TypeError:
            e = fn(None, {"error": raw, "rate_limited": False})
        except Exception as x:  # noqa: BLE001
            e = x
        key, ph = getattr(e, "translation_key", None), getattr(e, "translation_placeholders", None) or {}
        return key, int(any(raw in str(v) for v in ph.values()))
    key, n = leak(f)
    out("translator", f.__name__); out("translation_key", key); out("raw_text_in_placeholders", n)
    def bad(h, a):
        e = f(h, a) if len(inspect.signature(f).parameters) > 1 else f(a); e.translation_placeholders = {"error": a["error"]}; return e
    try:
        out("pert_text_passed_as_placeholder", leak(bad)[1])
    except Exception as x:  # noqa: BLE001
        out("pert_text_passed_as_placeholder", f"not run {x!r}")
    bare = tot = 0
    for n_ in ast.walk(ast.parse(inspect.getsource(sv))):
        if isinstance(n_, ast.Raise) and isinstance(n_.exc, ast.Call) and getattr(n_.exc.func, "id", "") in ("HomeAssistantError", "ServiceValidationError"):
            tot += 1; bare += not any(k.arg == "translation_key" for k in n_.exc.keywords)
    out("service_raises_without_translation_key", f"{bare} of {tot}")


def s2_04():
    import n_uncleared_issue as n
    issues, seams = n.enumerate_pkg(ROOT / "custom_components/heatpump_optimizer")
    ext = {k: (len(v["raises"]), len(v["clears"])) for k, v in issues.items() if "external_offer" in k.lower()}
    out("external_offer_ids", ext); out("external_offer_false_no_clear", sum("external_offer" in s["issue_id"].lower() and "no_clear" in s["reasons"] for s in seams))


def s2_05():
    import class_ratchet as cr
    ratchet = cr.ratchet
    def ran(classes, argv=()):
        got = []
        keep = {k: getattr(ratchet, k) for k in ("load", "count", "self_test", "refusals")}
        own = {k: getattr(cr, k) for k in ("judge_controls", "reads_controls", "exit_controls")}
        try:
            for k in own: setattr(cr, k, lambda: [])
            ratchet.load = lambda *a, **k: classes
            ratchet.count = lambda e: (e["count"], [], "")
            ratchet.self_test = lambda c, e, tree=None: (got.append(c), ([], []))[1]
            ratchet.refusals = lambda c, e: ([], [])
            with contextlib.redirect_stdout(io.StringIO()): cr.main(list(argv))
        finally:
            for k, v in keep.items(): setattr(ratchet, k, v)
            for k, v in own.items(): setattr(cr, k, v)
        return sorted(set(classes) - set(got))
    cl = ratchet.load()
    out("gate_runs_no_control_for", ran(cl)); out("null_with_self_test_flag", ran(cl, ["--self-test"]))
    out("pert_gate_self_test_true", ran({k: dict(v, gate_self_test=True) for k, v in cl.items()}))
    g = subprocess.run(["git", "grep", "-nE", r"ratchet\.py[^|]*--(self-test|controls)", "--", ".github", "tests/*.sh", "tools/*.sh", "tools/ci", "tools/pr", ".githooks"], capture_output=True, text=True).stdout
    out("callers_passing_self_test_to_the_class_ratchet", [l[:140] for l in g.splitlines() if "class_ratchet" in l or "classes/ratchet" in l])


def s2_06():
    src = (ROOT / "tests/run.sh").read_text()
    body = src[src.index("lane_stress() {"):]; body = body[:body.index("# #817")] + "}\n"
    def go(event, diff, scope="auto"):
        sh = f'GATE_SCOPE={scope}; PYTHON=py; skip(){{ echo SKIPPED; }}; run(){{ echo RUN; }}; git(){{ echo {diff}; }}\n{body}\nlane_stress'
        return subprocess.run(["bash", "-c", sh], capture_output=True, text=True, env=dict(os.environ, HPO_CI_EVENT=event)).stdout.split()[0]
    solve = "custom_components/heatpump_optimizer/optimizer.py"
    out("pull_request_diff_reaching_the_solve", go("pull_request", solve)); out("pert_push", go("push", solve))
    out("null_pull_request_touching_stress", go("pull_request", "tests/stress.py")); out("pull_request_full_gate", go("pull_request", solve, "full"))
    t = (ROOT / "dev/audit/config/bugclasses.json").read_text()
    out("record_says_every_pull_request", len(re.findall(r"runs on every pull request whose closure reaches the solve", t)))


def skips():
    import i2_scope_divergence as i2, n_silent_zero as nz, p2_fact_twice as p2
    good, bad = "X = 1\n", "X = (\n"
    def n(which, text):
        d = pathlib.Path(tempfile.mkdtemp()); err = io.StringIO(); raised = 0; got = None
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(err):
            try:
                if which == "i2":
                    (d / "tools").mkdir(); f = d / "dev/audit/rounds/round9/x.json"; f.parent.mkdir(parents=True); f.write_text("{}")
                    (d / "tools/a.py").write_text(f"P = 'dev/audit/rounds/round9/x.json'\n{text}"); got = len(i2._required_round_files(d))
                else:
                    (d / "a.py").write_text(text); got = len(nz.load([d]) if which == "nz" else list(p2._trees(d)))
            except Exception as x:  # noqa: BLE001
                raised = type(x).__name__
        return f"read {got}, raised {raised}, message {len(err.getvalue())} bytes"
    for w, name in (("i2", "i2_scope_divergence"), ("nz", "n_silent_zero"), ("p2", "p2_fact_twice")):
        out(name + "_unparsable", n(w, bad)); out(name + "_null_parsable", n(w, good))


globals()[sys.argv[1]]()
out("load1", round(os.getloadavg()[0], 2))

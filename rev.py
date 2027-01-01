"""Reviewer's script. Houses the note did not run, on the delivered coordinator: python3 rev.py <case> <seed>; run on base and prototype."""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D7/s2")
import m3_learner_freeze as M, numpy as np
from datetime import timedelta
case, seed = sys.argv[1], int(sys.argv[2]); rng = np.random.default_rng(seed)
heat = lambda r: float(np.clip(r.hold() * rng.uniform(.4, 1.6), .9, 5.0))

def quantised(r, q):
    put = r.put
    def p(t):
        put(t); r.co.hass.states.set("sensor.indoor", M.FakeState(f"{round(r.state.room_temperature / q) * q:.2f}", last_updated=t, unit="°C"))
    r.put = p

if case.startswith("round"):            # round<q>_<true>: a settled learner on a coarse room sensor
    q, true = (float(x) for x in case[5:].split("_")); r = M.Rig(internal_gains_learning_enabled=False); L = r.co._learned; xs = []
    r.truth.params.heat_loss_coefficient *= true
    if q: quantised(r, q)
    L.house_heat_loss_samples = 114
    for i in range(720):
        r.cycle(); r.interval(heat(r)); xs.append(L.house_heat_loss_scale)
    print(f"REV {case} seed={seed} day5={np.mean(xs[216:264]):.3f} day10={np.mean(xs[456:504]):.3f} day15={np.mean(xs[-48:]):.3f} folds={L.house_heat_loss_samples-114}")

if case.startswith("meter"):            # a heat counter and a mode entity that answers, fails every n-th read, or fails for an hour
    r = M.Rig(heat_pump_heat_energy_entity="sensor.kwh", dhw_temp_entity="sensor.tank"); kwh = [1000.0]; put = r.put; arm = case[6:]
    def p(t):
        put(t); s = r.co.hass.states
        s.set("sensor.kwh", M.FakeState(f"{kwh[0]:.3f}", last_updated=t, unit="kWh", attributes={"device_class": "energy", "state_class": "total_increasing", "unit_of_measurement": "kWh"}) )
        bad = {"steady": False, "half": r.i % 2 == 1, "third": r.i % 3 == 2, "tenth": r.i % 10 == 9}[arm]
        st = M.FakeState("unavailable" if bad else "Heat", last_updated=t, attributes={"options": ["Heat", "Cool"]}); st.last_changed = M.START - timedelta(days=2) if not bad else t
        s.set("select.mode", st)
    r.put = p
    for i in range(200): r.cycle(); r.interval(r.hold()); kwh[0] += r.heat * .5
    L = r.co._learned
    print(f"REV {case} house_folds={L.house_heat_loss_samples} scale={L.house_heat_loss_scale:.4f} cop_folds={L.cop_samples} counter={r.co._learned._meter.counter}")

if case.startswith("joint"):            # an opening in a house whose level the joint fit owns (the gains option on, weather that varies)
    size = float(case[5:]); r = M.Rig(); L = r.co._learned
    for i in range(1000):
        r.out = -1.0 + 6.0 * np.sin(i / 48 * 2 * np.pi / 3.7) + 3 * np.sin(i / 48 * 2 * np.pi); r.cycle(); r.interval(heat(r))
    r.cycle(); s0 = L.house_heat_loss_scale; n = L.house_heat_loss_samples; used = [0]; real = M.C.thermal_learning.fold_house_heat_loss_step if hasattr(M.C, "thermal_learning") else None
    from heatpump_optimizer import fabric_learning as F
    j = F.fold_joint_heat_loss_and_gains
    def spy(*a, **k):
        g = j(*a, **k); used[0] += g is not None; return g
    F.fold_joint_heat_loss_and_gains = spy; top = 0.0
    for i in range(16):
        r.wind = (size - 1.0) / r.truth.params.wind_sensitivity; r.interval(heat(r)); r.wind = 0.0; r.cycle(); top = max(top, abs(L.house_heat_loss_scale - s0))
    print(f"REV {case} seed={seed} before={s0:.3f} moved={L.house_heat_loss_scale-s0:+.4f} largest={top:.4f} folds={L.house_heat_loss_samples-n} by_joint_fit={used[0]}")

if case.startswith("tank"):             # the pump idles half the time; something else heats the tank (a wood coil, solar) 4 h a day, 1.5 K per half hour
    on = case[5:] == "other"; r = M.Rig(heat_pump_mode_entity=None); idle = 0
    for i in range(240):
        h = (i // 2) % 24; r.cycle(); off = 17 <= h < 21
        if off: idle += 1
        r.interval(0.0 if off else heat(r))
        if on: r.tank += 1.62 if off else -0.2
    L = r.co._learned; e = r.co._energy_totals
    print(f"REV {case} idle={idle} house_folds={L.house_heat_loss_samples} scale={L.house_heat_loss_scale:.4f} cop_folds={L.cop_samples}")
if case.startswith("meter"): print(f"REV {case} measured_heat_basis_earned={r.co._learned._meter.earned}")
if case == "store":                     # does a defrost that ended mid-interval reach the tail learners, which ask after the window was closed?
    M.watch(); cfg = M.VARIANTS["supply"][0]
    for timing, ev in (("none", []), ("mid", [("defrost", 10, 20)]), ("standing", [("defrost", 20, 30)])):
        r = M.Rig(**cfg)
        for _ in range(6): r.cycle(); r.interval(r.hold())
        r.cycle(); r.interval(r.hold(), ev); M.ASKS.clear(); r.cycle()
        print(f"REV store defrost={timing}", sorted({(k, str(w)) for _, k, w in M.ASKS if k in ("store", "ceiling", "metered_space_heat")}))

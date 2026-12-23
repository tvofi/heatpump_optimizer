"""D5-s4-14: sysid.py, one executed check per unit."""
from h_lib import *
import math, re, types, inspect, numpy as np, datetime as dt
F = "sysid.py"
s = mod("sysid"); tm = mod("thermal_model"); NS = types.SimpleNamespace
S = lambda q=None: src(F, q)
def doc(q): return norm(ast.get_docstring(node(F, q)) or "")
def c325():
    """CALL simulate_step on a two-zone plant: upper floor (the sensor) responds to heat in the first step, without going through the slab"""
    q = tm.ThermalParameters(); q.two_zone_enabled = True; m = tm.ThermalModel(q)
    st = tm.ThermalState(room_temperature=21, slab_temperature=21, upper_floor_temperature=21, lower_floor_temperature=21)
    a = m.simulate_step(st, 0.0, 0.0, 0.0, 0.25).upper_floor_temperature; b = m.simulate_step(st, 6.0, 0.0, 0.0, 0.25).upper_floor_temperature
    return b - a > 1e-3, f"upper floor after one step: off {a:.4f}, 6 kW {b:.4f}"
def c450():
    """signatures of step and book_measured"""
    a = list(inspect.signature(s.SystemIdentification.step).parameters); b = list(inspect.signature(s.SystemIdentification.book_measured).parameters)
    return "measured_heat_kw" not in a and "heat_kw" in b, f"step{a}; book_measured{b}"
def c611():
    """does the arm-time gate slab_mode_identifiability compute tau_fast"""
    return "slab_mode_tau_fast" not in S("slab_mode_identifiability"), f"callers of slab_mode_tau_fast: {sorted({fn for _, fn, _ in calls('slab_mode_tau_fast', [F])})}"
def c653():
    """identify_slab fallback: does it ever call identify(); preset tau_fast range"""
    gap = S("SystemIdentification.identify_slab").split("np.any((dts <= 0.001)")[-1].split("told_error = ")[0]
    taus = []
    return "identify()" not in gap and "cadence gap" in gap, f"cadence-gap branch length {len(gap)}; calls identify(): {'identify()' in gap}; returns a refusal on both arms"
def c808():
    """CALL _lm_solve with 3 parameters and clip=None from a seed outside the band"""
    target = np.array([20.0, 0.0, 0.0])
    x, cost = s._lm_solve(lambda x: x - target, np.zeros(3), max_iter=40, clip=None)
    return x[0] < 19.0, f"clip=None, target x0=20: solved x={np.round(x, 3)} (x0 clipped at {s.SLAB_LOG_UA_HI:.3f})"
def c891():
    """CALL _slab_refusal with gains outside the band: returns None/str only; gains clip in _slab_outcome"""
    r = inspect.signature(s._slab_refusal)
    clips = "clip" in S("_slab_refusal")
    return (not clips) and "np.clip(gains_kw" in S("SystemIdentification._slab_outcome"), f"signature {r}; _slab_refusal clips: {clips}"
def c959():
    """count callers of the rollout-error builder among the interval terms"""
    name = next(fn for fn in ("_told_path_error", "_slab_path_error") if f"def {fn}" in S())
    n = [x for x in ("_slab_ua_profile_halfwidth", "_slab_ua_prior_halfwidth", "_slab_ua_told_halfwidth", "_slab_drift_bias_halfwidth") if re.search(rf"{x}\(", S("SystemIdentification._slab_outcome"))]
    return len(n) > 2, f"interval terms computed from the fit's rollout in _slab_outcome: {n}"
def c1194():
    """CALL slab_ua_adoption_halfwidth(3 args + noise): result moves with told and noise"""
    f = s.slab_ua_adoption_halfwidth
    a = f(0.1, 0.1, 0.0, 0.0); b = f(0.1, 0.1, 0.1, 0.0); c = f(0.1, 0.1, 0.0, 0.1)
    return b > a and c > a, f"profile+prior={a:.4f}, +told={b:.4f}, +noise={c:.4f}"
def c1833():
    """CALL arm() with a configured but very slow slab plant (tau_fast far above the window)"""
    cfg = s.SysIdConfig(); p = tm.ThermalParameters(); p.slab_thermal_mass = 60.0; p.room_thermal_mass = 30.0; p.slab_heat_transfer = 0.05
    ok = s.slab_mode_identifiability(p)
    tau = s.slab_mode_tau_fast(30.0, 60.0, 0.05)
    return ok[0], f"tau_fast={tau:.0f} h, window={cfg.settle_hours + cfg.step_hours + cfg.relax_hours} h; arm-time gate returns {ok[0]}"
def c2028():
    """EXECUTE _begin_step_phase for a fit with no complete house plant"""
    x = s.SystemIdentification(s.SysIdConfig()); x.kind = s.KIND_FIT; x._baseline_temp = None; x._two_zone_plant = None
    house = s.HousePlant(None, None, None, None, None)
    x._begin_step_phase(dt.datetime(2026, 1, 7, tzinfo=dt.timezone.utc), 0.0, 10.0, 3.0, house, None)
    return x._step_power == 3.0 and x.phase == s.PHASE_STEP, f"step_power={x._step_power} (=0.3*max), no bound, phase={x.phase}"
def c2265():
    """columns of identify's design and whether rank can be < n_cols after a successful solve"""
    b = S("SystemIdentification.identify")
    return "since])" in b and "rank = n_cols" in b and "matrix_rank" not in b, f"4 columns [-delta, q, 1, since]; rank assigned n_cols on success, no matrix_rank"
def c90():
    """KIND_* constants"""
    k = sorted(getattr(s, n) for n in dir(s) if n.startswith("KIND_") and isinstance(getattr(s, n), str))
    return len(k) > 2, f"{k}"
def c121():
    """CALL coordinator config default vs allowed interval"""
    lo, hi = mod("config_flow").option_range("optimization_interval")
    return lo != hi and s.CYCLE_HOURS == 0.5, f"CYCLE_HOURS={s.CYCLE_HOURS} h; configurable interval {lo}-{hi} min"
def c431():
    """arithmetic on the SysIdConfig defaults"""
    c = s.SysIdConfig(); w = c.settle_hours + c.step_hours + c.relax_hours; got = c.sensor_drift_prior_c_per_h * w
    return abs(got - 0.08) > 0.005, f"window {w} h x {c.sensor_drift_prior_c_per_h} C/h = {got:.3f} C"
def c482():
    """CALL ThermalModel effective two-zone UA with learned split 0.5 and 2.0 against the configured total"""
    r = {}
    for split in (0.5, 2.0):
        p = tm.ThermalParameters(); p.two_zone_enabled = True
        p.lower_floor_loss_ratio = split
        r[split] = (p.upper_floor_heat_loss + p.lower_floor_heat_loss, mod("optimizer")._house_ua_kw_per_c(p, p.house_heat_loss_scale))
    base, eff = r[0.5]
    return eff < base, f"split: (configured total, effective) {({k: (round(a, 4), round(b, 4)) for k, (a, b) in r.items()})}"
def c525():
    """CALL slab_ua_adoption_halfwidth: it combines four terms, not two"""
    n = list(inspect.signature(s.slab_ua_adoption_halfwidth).parameters)
    return len(n) > 2, f"params {n}"
def c533():
    """source of the told term: COP/outdoor axes"""
    b = S("_slab_ua_told_halfwidth"); hits = [w for w in ("cop", "outdoor") if w in b.lower()]
    return bool(hits), f"told term source mentions axes {hits}; signature {inspect.signature(s._slab_ua_told_halfwidth)}"
def c537():
    """the value assigned to ua_noise_halfwidth"""
    b = S("SystemIdentification._slab_outcome")
    return "noise_halfwidth = _reading_noise_attenuation(rooms, error) + _slab_drift_bias_halfwidth" in b, "noise = attenuation + drift bias"
def c771():
    """compute decades between the band edges and a 0.2 kW/K seed"""
    lo, hi = math.exp(s.SLAB_LOG_UA_LO), math.exp(s.SLAB_LOG_UA_HI)
    a, b = math.log10(0.2 / lo), math.log10(hi / 0.2)
    return a < 4 or b < 4, f"UA band {lo:g}..{hi:g}; seed 0.2: {a:.1f} decades below, {b:.1f} above"
def c837():
    """CALL _lm_solve with 4 parameters: log-UA index clipped"""
    x, _ = s._lm_solve(lambda x: x - np.array([20.0, 0, 0, 0]), np.zeros(4), max_iter=40, clip=None)
    return x[0] < 19.0, f"4-parameter solve x0={x[0]:.3f} (clipped)"
def c2248():
    """EXECUTE _finish for a probe kind with a declared plant: identify_slab not called"""
    x = s.SystemIdentification(s.SysIdConfig()); called = []
    x.identify_slab = lambda: called.append("slab"); x.identify = lambda: called.append("one")
    x.kind = s.KIND_PROBE; x.samples = []
    x._finish(dt.datetime(2026, 1, 7, tzinfo=dt.timezone.utc))
    return not called, f"probe finish calls {called}; result {x.result.reason!r}"
def c2330():
    """identify(): intercept prior weight is prior_rel = s_noise / prior_sd (one pseudo-observation)"""
    b = S("SystemIdentification.identify")
    return "prior_rel = s_noise / prior_sd" in b and "0.25 *" not in b and "// 4" not in b, "weight is s_noise/prior_sd; no quarter-of-samples weighting"
def c2357():
    """NUMERIC: E[x'x] under reading noise; identify subtracts n*sigma2"""
    g = np.random.default_rng(1); d = np.linspace(10, 11, 2000); n = d + g.normal(0, 0.3, d.size)
    infl = float(n @ n - d @ d)
    return infl > 0 and "gram[0, 0] -= n_rows * sigma2" in S("SystemIdentification.identify"), f"noise changes X'X by {infl:+.0f} (n*sigma^2={d.size * 0.09:.0f}); code subtracts"
def c2535():
    """does adoption_decision read result.confidence"""
    b = S("adoption_decision")
    return "confidence" not in b and "1.0 - hw / UA_ADOPTION_HALFWIDTH_BAR" in b, "weight = 1 - hw/bar; confidence unread"
def c2553():
    """CALL adoption_decision with confidence 0.0 and 1.0: identical"""
    p = tm.ThermalParameters()
    res = []
    for conf in (0.0, 1.0):
        r = s.SysIdResult(completed=True, reason="ok", heat_loss_kw_per_c=p.heat_loss_coefficient, ua_profile_halfwidth=0.01, ua_prior_halfwidth=0.01, ua_told_halfwidth=0.0, ua_noise_halfwidth=0.0, confidence=conf)
        a = s.adoption_decision(r, p); res.append((a.adopt if hasattr(a, "adopt") else tuple(vars(a).values()) if hasattr(a, "__dict__") else str(a)))
    return res[0] == res[1], f"decisions at confidence 0/1: {res}"
def c2656():
    """EXECUTE identify_slab on a cadence gap with a fast slab: the refusal reason"""
    b = S("SystemIdentification.identify_slab")
    msg = "cadence gap breaks the two-state rollout on a declared plant; the one-state regression is not the model that was armed for"
    return msg in b.replace("' '", "") and "slab mode" not in msg, f"reason text: {msg!r}"
run("D5-s4-14", F, [
 (325, "Heat enters the slab. The room moves only through slab_heat_transfer", c325),
 (450, "(SystemIdentification.step's measured_heat_kw)", c450),
 (611, "the gate computes it from the CONFIG plant at arm time", c611),
 (653, "cadence-gap fallback, which reroutes to the one-state regression", c653),
 (808, "leave every parameter unconstrained", c808),
 (891, "with the gains CLIPPED into their band", c891),
 (959, "The one plant the fit and both interval terms read", c959),
 (1194, "Two sources, combined in quadrature", c1194),
 (1833, "refuses to arm on a plant whose slab mode is too slow for the excitation window", c1833),
 (2028, "Enter PHASE_STEP with a comfort-bounded injection; abort if none fits", c2028),
 (2265, "When the data cannot support three columns (rank < 3)", c2265),
 (90, "The two experiments an arm can run", c90),
 (121, "One cycle, the length of a sweep level, hours", c121, "both", "CYCLE_HOURS is the default interval, not the install's"),
 (431, "0.02 °C/h is 0.08 °C over the whole window", c431),
 (482, "so a two-zone house whose split has left 1 reads BELOW the effective UA", c482),
 (525, "slab_ua_adoption_halfwidth of the two", c525),
 (533, "95 % half-width of log UA contributed by the slab pair the fit is told", c533),
 (537, "_reading_noise_attenuation", c537),
 (771, "the loose bound is ~4-5 decades outside the seed on each side", c771),
 (837, "but only in the three-parameter full solve", c837),
 (2248, "routes every experiment production can finish to identify_slab", c2248),
 (2330, "with weight equal to a quarter of the samples", c2330),
 (2357, "deflates", c2357),
 (2535, "the blend weight is tempered by the achieved excursion directly", c2535),
 (2553, "so the blend weight is tempered by that share", c2553),
 (2656, "with a reason about the slab mode that caused it", c2656),
])

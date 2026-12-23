"""D5-s4-04: optimizer.py, one executed check per unit."""
from h_lib import *
import types, math, re, numpy as np, datetime as dt
from functools import partial
F = "optimizer.py"
o = mod("optimizer"); tm = mod("thermal_model"); dl = mod("duty_legs")
NS = types.SimpleNamespace
def S(q=None): return src(F, q)
def mk(params=None, **cfg):
    p = params or tm.ThermalParameters()
    return o.HeatPumpOptimizer(tm.ThermalModel(p), o.OptimizationConfig(**cfg))
def doc_of_module(): return norm(ast.get_docstring(ast.parse(text(F))))
def c1():
    """module docstring's objective list vs terms the objective adds (fuel_cost_of, switch cost)"""
    d = doc_of_module(); a = d[d.index("actually minimizes"):d.index("Every term but")]
    have = [t for t in ("fuel_cost_of(", "switch") if t in S()]
    return bool(have) and "fuel" not in a and "switch" not in a, f"code has {have}; docstring list names neither"
def c347():
    """CALL availability(lost=0, floor, 10 min DHW minimum leg) then _shipped_and_received on a clamped opt: received < shipped with zero priced stop"""
    sp = np.array([2.0, 2.0]); dhw = np.array([0.2, 0.2]); rule = dl.LegRule(first="dhw", extra=None, heat_min=0.0, dhw_min=10.0, before=0, stopped=False)
    for s, d in ((a, b) for a in (0.5, 1.0, 1.5, 3.0) for b in (0.2, 1.0, 1.5)):
        sp = np.array([s, s]); dhw = np.array([d, d]); av = dl.availability(sp, dhw, 0.0, 1.0, rule)
        if av is not None: break
    opt = NS(config=NS(clamp_planned_levels=True, dt_hours=0.25), _approach=None, model=NS(params=NS(min_electrical_power=1.0, max_electrical_power=4.0)))
    old = o._duty_floor; o._duty_floor = lambda x: 1.0
    try:
        got = None if av is None else o._shipped_and_received(opt, sp, dhw, av)
    finally:
        o._duty_floor = old
    return got is not None and bool(np.any(got[2] < got[0] - 1e-9)), f"avail={av}; shipped={sp} received={None if got is None else got[2]}"

def c893():
    """OptimizationResult has a wood_temp_trajectory field"""
    f = o.OptimizationResult.__dataclass_fields__
    return "wood_temp_trajectory" in f, "wood_temp_trajectory is a result field, filled in _build_result"
def _twotank():
    p = tm.ThermalParameters.from_config({"two_zone_enabled": True, "upper_floor_area": 80, "lower_floor_area": 80, "mixing_valve_mode": "manual", "buffer_tank_volume": 500, "wood_tank_volume": 500, "wood_tank_temp_entity": "sensor.w", "plumbing_layout": "two_tank_4way", "topology_layout": "two_tank_4way"})
    p.topology_layout_override = "two_tank_4way"; p.mixing_valve_mode = "manual"; p.two_zone_enabled = True; p.wood_tank_temp_entity = "sensor.w"; p.wood_tank_volume = 500.0; p.wood_tank_configured = True
    return p
def c1063():
    """CALL _thermostat_held_state on a two-tank model with a 60 degC wood tank"""
    p = _twotank()
    st = tm.ThermalState(room_temperature=21, slab_temperature=23, upper_floor_temperature=21, lower_floor_temperature=21, buffer_tank_temperature=40, wood_tank_temperature=60.0)
    z = np.zeros(4); w = o.WeatherSeries(outdoor_temps=z, wind_speeds=z, precipitation=z, solar_radiation=z)
    got = o._thermostat_held_state(tm.ThermalModel(p), st, w, 21.0).wood_tank_temperature
    return p.two_tank_modelled and got != 60.0, f"two_tank={p.two_tank_modelled}; measured 60.0 -> held {got}"

def c1622():
    """callers of _lbfgsb_run by function; any relaxed duty-cycle run among them"""
    c = sorted({fn for f, fn, _ in calls("_lbfgsb_run", [F])})
    return "_resolved_runs" in c and len(c) >= 4, f"_lbfgsb_run callers {c}"
def c1733():
    """CALL _bounds_supported_by_batch with infinite bounds, and scipy L-BFGS-B with the same"""
    from scipy.optimize import minimize
    r = minimize(lambda x: float((x[0] - 1) ** 2), [0.0], method="L-BFGS-B", bounds=[(-np.inf, np.inf)])
    ref = o._bounds_supported_by_batch([(-np.inf, np.inf)])
    return (not ref) and r.success, f"batch refuses={not ref}; L-BFGS-B success={r.success} x={r.x}"
def c1813():
    """callers of _lbfgsb_restart"""
    c = sorted({fn for f, fn, _ in calls("_lbfgsb_restart", [F])})
    return "_resolved_runs" in c, f"_lbfgsb_restart callers {c}"
def c1864():
    """search the seed-constant comment block for the referenced note about the removed fixed refinement cut"""
    ls = text(F).split("\n")
    a = next(i for i, l in enumerate(ls) if "_LOW_ENERGY_START_FRACTION =" in l or "_LOW_ENERGY_START_FRACTION:" in l)
    b = next(i for i, l in enumerate(ls) if l.startswith("_DEEP_LOW_ENERGY_START_FRACTION"))
    block = " ".join(ls[max(0, a - 40):b + 1]).lower()
    hits = re.findall(r".{0,40}refinement (?:cut|slice|cap).{0,40}", block)
    return not hits, f"lines {a-39}..{b+1}: mentions of a removed refinement cut: {hits}"
def c2489():
    """solver that produces the space plan: callee names in _solve_space/_optimize_space_only"""
    c = {fn for f, fn, _ in calls("minimize", [F])}
    return "_scoped_minimize" in c and "linprog" not in S("HeatPumpOptimizer._optimize_space_only"), f"scipy minimize called in {sorted(c)}; the classified space plan is L-BFGS-B's, not an LP's"
def c3131():
    """count _Horizon fields"""
    n = len(o._Horizon.__dataclass_fields__)
    return n != 18, f"_Horizon has {n} fields"
def c3906():
    """ast: per-row Python loops inside _cost_terms_batch and _terminal_cost's batch"""
    a = "for row in traj['source']" in S("HeatPumpOptimizer._cost_terms_batch"); b = "for b in range(n_rows)" in S("HeatPumpOptimizer._terminal_cost")
    return a or b, f"fuel per-row comprehension={a}; terminal per-row loop={b}"
def _co(combi, status_of_candidate, better):
    """EXECUTE HeatPumpOptimizer._co_optimize with a stub optimizer"""
    called = []
    me = NS(model=NS(params=NS(dhw_store=NS(combi=combi), max_electrical_power=4.0, min_electrical_power=1.0)), _space_avail=None, _dhw_requirement=None, _combi_dhw_fraction=None)
    olds = o._duty_floor, o._combi_flux_exchange, o._hot_water_better, o._dhw_build, dl.space_headroom
    o._duty_floor = lambda s: None; dl.space_headroom = lambda *a: np.full(2, 1.0)
    o._combi_flux_exchange = lambda *a: (called.append("combi"), np.array([0.5, 0.5]))[1]
    o._hot_water_better = lambda *a: (called.append("ranked"), better)[1]
    o._dhw_build = lambda *a, **k: (NS(schedule=np.array([0.0, 1.0])), None)
    try:
        got = o.HeatPumpOptimizer._co_optimize(me, NS(step_hours=[0, 0.25]), space_power=np.array([1.0, 1.0]), dhw_power=np.array([1.0, 0.0]), status="optimal", best_score=1.0,
            solve_space=lambda d, s: (np.array([0.3, 0.3]), status_of_candidate, 0.5), p_max=2.0,
            planner=NS(_dhw_coil_wood_forecast=lambda *a: None), draw_rates=np.zeros(2) if combi else None)
    finally:
        o._duty_floor, o._combi_flux_exchange, o._hot_water_better, o._dhw_build, dl.space_headroom = olds
    return got, called
def c4326():
    """EXECUTE _co_optimize on a combi store: is _hot_water_better ever called before returning the re-plan"""
    got, called = _co(True, "optimal", False)
    return "ranked" not in called and "combi" in called, f"calls {called}; returned dhw {got[1]} space {got[0]}"
def c5281():
    """EXECUTE _co_optimize with a candidate whose status is failed and which ranks better"""
    got, called = _co(False, "failed (boom)", True)
    return got[2].startswith("failed"), f"returned status {got[2]!r}"
def c4575():
    """CALL _power_to_displace_schedule with solar factor 0.6 vs 1.0; does _anticipatory_weights read the analysis"""
    m = mk(); pw = np.full(96, 2.0); out = np.full(96, 5.0)
    a = m._power_to_displace_schedule(pw, out, {"solar_reduction_factor": 1.0}); b = m._power_to_displace_schedule(pw, out, {"solar_reduction_factor": 0.6})
    reads = "forecast_analysis" in S("HeatPumpOptimizer._anticipatory_weights")
    return a != b, f"published displace step0 {a[0]} -> {b[0]}, step8 {a[8]} -> {b[8]}; initial-guess builder reads analysis: {reads}"
def c5006():
    """ast of coordinator._warm_seeded: does it construct an optimizer"""
    b = src("coordinator.py", "_warm_seeded")
    return "HeatPumpOptimizer(" not in b and ".optimizer()" not in b and "_prev_shipped_plan" in b, "_warm_seeded only assigns _prev_shipped_plan"
def c6206():
    """CALL _settlement_caps with a buffer store hot at the start: caps vs comfort target"""
    p = tm.ThermalParameters.from_config({"mixing_valve_mode": "manual", "buffer_tank_volume": 800})
    m = mk(p); m._initial_buffer_temp = 65.0
    caps = m._settlement_caps(np.zeros(8))
    return p.buffer_is_store and caps["buffer"] >= 65.0, f"target 21, caps {({k: round(float(v),1) for k, v in caps.items()})}"
def c6654():
    """CALL simulate_trajectory: the returned series beyond room and slab"""
    m = tm.ThermalModel(tm.ThermalParameters()); z = np.zeros(4)
    r = m.simulate_trajectory(tm.ThermalState(room_temperature=21, slab_temperature=23), z, o.WeatherSeries(outdoor_temps=z, wind_speeds=z, precipitation=z, solar_radiation=z))
    return len(r) > 2, f"simulate_trajectory returns {len(r)} series"

def c518():
    """ast of _best_runs: the rescope branch scores candidates one by one"""
    return "scores = np.array([float(sc[1](x, *args)) for x, sc in scoped])" in S("_best_runs"), "rescope branch: per-candidate scalar scoring"
def c1383():
    """CALL _dhw_space_starts single-zone: is the 0.20 x reference start present; where is the space-only anchor appended"""
    g = np.full(96, 1.0); ref = np.full(96, 2.0); pr = np.linspace(1, 2, 96)
    st = o._dhw_space_starts(g, g, ref, np.full(96, 4.0), pr, 4.0, 0.25, False)
    e = [round(float(x.sum() * 0.25), 2) for x in st]
    anchor = "_DEEP_LOW_ENERGY_START_FRACTION" in S("_space_only_starts")
    return any(abs(v - 48 * 0.20) < 0.3 for v in e), f"single-zone start energies {e} (0.2x ref = 9.6); space-only anchor in _space_only_starts={anchor}"
def c1528():
    """CALL _fd_steps at a (0,0) bound"""
    h, free = o._fd_steps(np.array([0.0]), 1e-4, [(0.0, 0.0)])
    zero_step = (0.0 + 1e-4) - 0.0 == 0.0
    return not zero_step, f"x0+eps==x0: {zero_step}; step h={h} free={free}"

def c2289():
    """does the reference power builder read power_caps / off pins that cut the bounds"""
    b = S("HeatPumpOptimizer._compute_baseline_power")
    return "power_caps" not in b and "off" not in b.split("def ")[1].split(":")[0], f"_compute_baseline_power reads power_caps: {'power_caps' in b}; bounds apply h.power_caps: {'power_caps' in S('HeatPumpOptimizer._optimize_space_only')}"
def c2608():
    """import _MANUAL_KEEP_REASONS"""
    return o.REASON_IDLE in o._MANUAL_KEEP_REASONS, f"{sorted(o._MANUAL_KEEP_REASONS)}"
def c2722():
    """CALL _baseline_targets with a day/night schedule: the thermostat follows it, not one constant"""
    t = np.r_[np.full(48, 21.0), np.full(48, 18.0)]; got = o._baseline_targets(t, 96, 21.0)
    used = "_baseline_targets(comfort_targets" in S("HeatPumpOptimizer._compute_baseline_power")
    return used and len(set(np.round(got, 2))) > 1, f"distinct baseline targets {sorted(set(np.round(got, 2).tolist()))}"

def c2766():
    """EXECUTE a space-only optimize() with the multi-start made to raise: objective_value of the failed result"""
    old = o._multi_start_minimize
    def boom(*a, **k): raise RuntimeError("boom")
    o._multi_start_minimize = boom
    try:
        n = 96; m = mk(); z = np.zeros(n)
        fc = o.SolveInputs.__dataclass_fields__["forecast"].type
        H = mod("optimizer")
        ft = getattr(H, str(fc).strip("'").split(".")[-1])
        import dataclasses
        kw = {}
        for f in dataclasses.fields(ft):
            if f.default is dataclasses.MISSING and f.default_factory is dataclasses.MISSING:
                kw[f.name] = np.linspace(0.5, 1.5, n) if "price" in f.name else z
        r = m.optimize(inputs=o.SolveInputs(state=tm.ThermalState(room_temperature=21, slab_temperature=23), forecast=ft(**kw), start_time=dt.datetime(2026, 1, 7, tzinfo=dt.timezone.utc)))
    finally:
        o._multi_start_minimize = old
    return r.status.startswith("failed") and math.isfinite(r.objective_value), f"status={r.status!r} objective_value={r.objective_value}"

def c2826():
    """CALL _grid_report: starts counted on total (space+dhw) draw; result assigns compressor_starts=grid['starts']"""
    m = mk(); sp = np.zeros(8); dhw = np.array([0, 2.0, 0, 0, 2.0, 0, 0, 0])
    z = np.zeros(8); g = m._grid_report(sp + dhw, z, 0.25, dt.datetime(2026, 1, 7, tzinfo=dt.timezone.utc), False)
    used = "_grid_report(total_power" in S()
    return used and g["starts"] == 2, f"space all zero, two hot-water blocks -> compressor_starts={g['starts']}"

def c3535():
    """CALL: exp(-700) is not 0.0; uncapped exp underflows without raising"""
    return math.exp(-700.0) != 0.0 and math.exp(-1e6) == 0.0, f"exp(-700)={math.exp(-700.0)!r}; exp(-1e6)={math.exp(-1e6)}; stored_heat_survival(1,100,1e-9)={o.stored_heat_survival(1.0,100.0,1e-9)!r}"
def c3733():
    """count places that assign _dhw_requirement from a kept (earlier) build"""
    ls = [l.strip() for l in S().split("\n") if re.search(r"_dhw_requirement\b.*= .*(kept|shipped)", l)]
    return bool(ls), f"restores: {ls[:4]}"
def c4033():
    """CALL slab_settlement_cap at -15 degC outdoor vs target 21"""
    v = o.slab_settlement_cap(tm.ThermalParameters(), 21.0, -15.0)
    return v > 21.0, f"slab cap {v:.2f} > comfort target 21"
def c4043():
    """CALL compute_cop at cap=35 with and without a 5 K charging offset"""
    m = tm.ThermalModel(tm.ThermalParameters.from_config({"mixing_valve_mode": "manual", "buffer_tank_volume": 500, "heating_curve_flow_temp": 35}))
    a = float(m.compute_cop(0.0, flow_temp=35.0)); b = float(m.compute_cop(0.0, flow_temp=mod("valve_store").charging_outlet_c(35.0, 5.0, None)))
    used = "charge_offset_space_k" in src("thermal_model.py")
    return b != a and used, f"cop(35)={a:.3f} cop(35+5)={b:.3f}; buffer priced via charging_outlet_c"
def _an(solar):
    return mk()._analyze_forecast_trajectory(solar, np.zeros(96), np.zeros(96), np.full(96, -5.0), 0.25)
def c4604():
    """CALL _analyze_forecast_trajectory with sun only at 6-9 h, only at 9-12 h, only at 12-24 h"""
    r = []
    for a, b in ((24, 36), (36, 48), (48, 96)):
        s = np.zeros(96); s[a:b] = 400.0; r.append(round(_an(s)["solar_reduction_factor"], 4))
    return r[2] == 1.0 and r[0] == r[1], f"factor for sun at 6-9h/9-12h/12-24h = {r}"
def c4626():
    """CALL _power_to_displace_schedule: does the solar factor lower step 0 (immediate heating) even with full space power"""
    m = mk(); pw = np.full(96, 2.0); out = np.full(96, 5.0)
    a = m._power_to_displace_schedule(pw, out, {"solar_reduction_factor": 1.0}); b = m._power_to_displace_schedule(pw, out, {"solar_reduction_factor": 0.6})
    return b[0] < a[0], f"step0 displace {a[0]} -> {b[0]}; settled step 20: {a[20]} -> {b[20]}"
def c4643():
    """signature of the analysis: no price argument"""
    import inspect
    p = list(inspect.signature(o.HeatPumpOptimizer._analyze_forecast_trajectory).parameters)
    return not any("price" in x for x in p), f"params {p}"
def c5134():
    """CALL _build_space_power_caps on a no-valve install with space_blocked, and with off steps"""
    m = mk(); a = m._build_space_power_caps(4, None, True)[1]; b = m._build_space_power_caps(4, None, False, np.array([1, 0, 0, 0]))[1]; c = m._build_space_power_caps(4, None, False)[1]
    return a is not None and b is not None and c is None, f"blocked {a}, off {b}, neither {c}"
def c5256():
    """ast of _solve_space starts"""
    b = S("HeatPumpOptimizer._solve_space")
    return "*(h.extra_starts or ()), *([guess] if warm_start is not None" in b, "starts = extra_starts + [guess] under a warm start"
def c5985():
    """idle floor outside demand windows in the planner"""
    b = src("dhw_planner.py")
    return "dhw_idle_min_temp" in b and "np.full" in b, f"planner requirement uses dhw_idle_min_temp: {'dhw_idle_min_temp' in b}"
rows = [
 (1, "What the space objective actually minimizes:", c1),
 (347, "With neither, the received draw is the shipped array itself, the same object", c347),
 (893, "The wood tank, whose trajectory the result does not carry per boundary", c893),
 (1063, "Every other field stays as measured", c1063),
 (1622, "and the two runs that move a start (the relaxed duty-cycle candidate and the two-zone continuation)", c1622),
 (1733, "L-BFGS-B could not solve those on any path", c1733),
 (1813, "memo is the calling _multi_start_minimize's evaluation memo", c1813),
 (1864, "see the note beside the seed constants above", c1864),
 (2489, "there is no point in the LP at which one term", c2489),
 (3131, "These eighteen values were previously threaded", c3131, "text", "past-tense sentence about the values that were threaded"),
 (3906, "here each term is one reduction over the whole batch", c3906),
 (4326, "so this pass can never make the plan worse", c4326, "text", "combi branch is labelled a feasibility repair in code"),
 (4575, "these scalars only shape the solver's *initial guess* and give the log a one-line summary", c4575, "text", "they bias the published curve displace"),
 (5006, "coordinator._warm_seeded, which rebuilds this optimizer every solve", c5006),
 (6206, "Cap every store at what the comfort target and the hot water requirement genuinely call for", c6206),
 (6654, "The optimizer's own trajectories only carry the room and slab", c6654),
 (518, "candidate is scored as it stands in one batch", c518),
 (1383, "leaves every single-zone solve byte-identical", c1383),
 (1528, "a zero-range bound, which the with-DHW", c1528),
 (2289, "The reference's own schedule is inside the bounds: it never passes the pump", c2289),
 (2608, "they are hard requirements it would have run for regardless of the pin", c2608),
 (2722, "cost with constant-temp strategy", c2722),
 (2766, "NaN when a solve failed", c2766),
 (2826, "Off→on transitions in the space heating schedule", c2826),
 (3535, "so a near-zero demand underflows to 0.0 cleanly", c3535),
 (3733, "so the last build of a solve wins", c3733),
 (4033, "Every building store settles at 1.0: their cap IS the comfort target", c4033),
 (4043, "Equal to cop_end bit for bit whenever no valve throttles", c4043),
 (4604, "Weight more heavily the solar coming in the next 6-12 hours", c4604),
 (4626, "Only reduce slab pre-heating, not immediate comfort heating", c4626, "both", "published displace is lowered for immediate steps"),
 (4643, "cheap electricity now", c4643, "text", "urgency is an attribute only; comment may state intent never implemented"),
 (5134, "It exists only when a valve can charge the tank OR extra caps were supplied", c5134),
 (5256, "A warm start is a genuinely good lead and the only start", c5256),
 (5281, "a failed _co_optimize candidate pass keeps the first pass's status", c5281, "both", "failed candidate's status is returned"),
 (5985, "outside it there is no requirement", c5985),
]
run("D5-s4-04", F, rows)

"""Standalone unit checks for spike.patch (R12-SEAM-actuation-feedback part 2, r4).

Command (repository root, with spike.patch applied to TREE):
  PYTHONPATH=TREE/tests/hastub:TREE/tests:TREE/custom_components python3 dev/audit/harnesses/m6_feedback_checks.py
"""
import argparse
import os
import sys
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS

T0 = datetime(2026, 1, 15, 0, 0, tzinfo=timezone.utc)
SET = "number.chk_set"
RET = "sensor.chk_ret"
SUP = "sensor.chk_sup"
POW = "sensor.chk_pow"
MODE = "select.chk_mode"
TANK = "sensor.chk_tank"
DHW = "number.chk_dhw"


def _setup_imports(tree):
    for p in (os.path.join(tree, "tests", "hastub"), os.path.join(tree, "tests"), os.path.join(tree, "custom_components")):
        if p not in sys.path:
            sys.path.insert(0, p)
    from harness import FakeEntry, FakeHass, FakeState
    from heatpump_optimizer import arbiter_record, boost, duty_switch, pump_arbiter
    from heatpump_optimizer.const import MODE_AUTO
    from heatpump_optimizer.entry_config import EntryConfig
    return FakeEntry, FakeHass, FakeState, arbiter_record, boost, duty_switch, pump_arbiter, MODE_AUTO, EntryConfig


def _make_coord(deps, *, unit="flow", water=47.0, flow_heat_c=45.0, high_limit_c=44.0, step=0.5,
                entity_min=15.0, entity_max=65.0, space=None, dhw=None, floor_kw=1.0, p_max=6.0,
                heat_min=None, dhw_min=None, tank=42.0, power_kw=2.0, entry_id="chk1"):
    FakeEntry, FakeHass, FakeState, _ar, _boost, _ds, pa, MODE_AUTO, EntryConfig = deps
    space = [2.0, 2.0] if space is None else space
    dhw = [0.0] * len(space) if dhw is None else dhw
    states = {
        SET: FakeState("35.0", attributes={"min": entity_min, "max": entity_max, "step": step}),
        RET: FakeState(f"{water:.2f}", unit="°C"),
        SUP: FakeState(f"{water:.2f}", unit="°C"),
        POW: FakeState(f"{power_kw:.2f}", unit="kW"),
        MODE: FakeState("Heating", attributes={"options": ["Heating", "DHW (Hot Water)", "Heating + DHW"]}),
        TANK: FakeState(f"{tank:.2f}", unit="°C"),
        DHW: FakeState("48.0", attributes={"min": 40.0, "max": 63.0, "step": 1.0}),
    }
    raw = {
        "pump_duty_mode": "control",
        "space_setpoint_entity": SET,
        "space_setpoint_unit": unit,
        "heat_pump_return_temp_entity": RET,
        "heat_pump_supply_temp_entity": SUP,
        "heat_pump_power_entity": POW,
        "heat_pump_mode_entity": MODE,
        "dhw_setpoint_entity": DHW,
        "dhw_temp_entity": TANK,
        "space_setpoint_power_feedback": True,
        "flow_heat_c": flow_heat_c,
        "space_setpoint_high_limit_c": high_limit_c,
    }
    if heat_min is not None:
        raw["mode_leg_heat_min_minutes"] = heat_min
    if dhw_min is not None:
        raw["mode_leg_dhw_min_minutes"] = dhw_min
    cfg = EntryConfig.from_mapping(raw)
    plan = NS(
        timestamps=[T0 + timedelta(minutes=15 * i) for i in range(len(space))],
        power_schedule=list(space),
        dhw_power_schedule=list(dhw),
        optimal_setpoints=[21.0] * len(space),
        room_temp_trajectory=[21.0] * len(space),
        duty_floor_kw=floor_kw,
        solve_band={"planned_min_kw": floor_kw, "planned_max_kw": p_max},
    )
    params = NS(dhw_setpoint=45.0, dhw_max_temp=55.0, dhw_cycle_temp=None,
                min_electrical_power=floor_kw, max_electrical_power=p_max, dhw_enabled=True)
    hass = FakeHass(states)
    entry = FakeEntry(entry_id=entry_id)
    state = NS(outdoor_temperature=2.0, room_temperature=21.0, dhw_temperature=tank,
               dhw_start_hysteresis_k=5.0, space_start_hysteresis_k=None)
    class _Coord:
        def __init__(self):
            self.hass = hass
            self.entry = entry
            self.config = cfg
            self.params = params
            self.plan = plan
            self.state = state

        def arbiter_inputs(self, measured=power_kw):
            return pa.ArbiterInputs(
                hass=hass, config=cfg, mode=MODE_AUTO, plan=plan, plan_stale=False,
                entry_released=False, state=state,
                thermal=NS(params=params, curve_flow_temp=lambda _o: 34.0),
                params=params, action={"mode": "eco", "power": 0.0},
                measured_power_kw=measured, disinfecting=False, draw=None,
            )

    return _Coord()


def test_point1_ceiling_outer_clamp(deps):
    _FE, _FH, _FS, ar, _boost, _ds, pa, _AUTO, _EC = deps
    coord = _make_coord(deps, water=47.0, flow_heat_c=45.0, high_limit_c=44.0, step=0.5, power_kw=2.0)
    inp = coord.arbiter_inputs(measured=2.0)
    held = ar.ArbiterState()
    held.feedback = ar.FeedbackRun(T0 - timedelta(minutes=1), 40.0, T0 - timedelta(minutes=1), running=True)
    bounds = pa._feedback_bounds(held.feedback, inp, 47.0)
    assert bounds == (46.7, 44.0), f"expected bounds=(46.7, 44.0), got {bounds}"
    out = pa._feedback(held, inp, T0, 40.0, True)
    assert out == 44.0, f"expected _feedback out=44.0, got {out}"
    assert held.feedback.w_c == 44.0, f"expected w_c=44.0, got {held.feedback.w_c}"
    print("PASS point1_ceiling_outer_clamp: bounds=(46.7, 44.0) out=44.0")

    # Also check when level - 0.3 > min(highs) due to positive offset_k and rounding step.
    coord2 = _make_coord(deps, water=44.5, flow_heat_c=45.0, high_limit_c=44.0, step=0.5, power_kw=1.5)
    inp2 = coord2.arbiter_inputs(measured=1.5)
    held2 = ar.ArbiterState(offset_k=1.0)
    bounds2 = pa._feedback_bounds(ar.FeedbackRun(T0, 40.0, T0, running=True), inp2, 45.5)
    assert bounds2 == (45.2, 44.0), f"expected (45.2, 44.0), got {bounds2}"
    out2 = pa._feedback(held2, inp2, T0, 40.0, True)
    assert out2 == 44.0, f"expected 44.0 with offset_k=1.0, got {out2}"
    # Also check fractional high limit (44.2 on 0.5 step -> 44.0, never 44.5).
    coord3 = _make_coord(deps, water=47.0, flow_heat_c=45.0, high_limit_c=44.2, step=0.5, power_kw=2.0)
    out3 = pa._feedback(ar.ArbiterState(), coord3.arbiter_inputs(measured=2.0), T0, 40.0, True)
    assert out3 == 44.0, f"expected 44.0 on hi=44.2 step=0.5, got {out3}"
    print("PASS point1_ceiling_outer_clamp_offset_and_step")


def test_point1_m5_bound_matches(deps, harness_dir):
    if harness_dir not in sys.path:
        sys.path.insert(0, harness_dir)
    _FE, _FH, _FS, ar, _boost, _ds, pa, _AUTO, _EC = deps
    orig_fb = pa._feedback
    try:
        import m5_level
        coord = _make_coord(deps, water=47.0, flow_heat_c=45.0, high_limit_c=44.0, step=0.5, power_kw=2.0)
        inp = coord.arbiter_inputs(measured=2.0)
        held = ar.ArbiterState()
        out = m5_level.LAWS["bound"](held, inp, T0, 40.0, True)
        assert out == 44.0, f"expected m5_level bound out=44.0, got {out}"
    finally:
        pa._feedback = orig_fb
    print("PASS point1_m5_bound_matches: out=44.0")


def test_point2_step_kw_default_and_latch(deps):
    _FE, _FH, _FS, ar, boost, ds, pa, _AUTO, EntryConfig = deps
    # Default config sets mode_leg_dhw_min_minutes=10.0, mode_leg_heat_min_minutes=10.0.
    coord = _make_coord(deps, water=35.0, space=[2.0, 2.0], dhw=[1.5, 1.5], floor_kw=1.0, p_max=6.0, entry_id="p2def")
    rec = ds.record_for(coord)
    rec.loaded = True
    inp = coord.arbiter_inputs(measured=2.0)
    ec = EntryConfig.from_mapping(inp.config)
    assert ec.mode_leg_dhw_min_minutes == 10.0 and ec.mode_leg_heat_min_minutes == 10.0

    # With default 10-min minimums, step 0 (15 min) collapses to ('dhw', 15.0) -> heating_level_kw is 2.0, not 3.5.
    assert ds.heating_level_kw(inp.plan, 0, rec, ec) == 2.0
    assert pa._step_kw(inp.plan, T0, rec, ec) == 2.0
    assert pa._step_kw(inp.plan, T0, None, ec) == 2.0  # cfg honoured even when rec is None
    assert pa._level_kw(inp, T0, False, rec) == 2.0
    assert pa._served_split_kw(rec, boost.held_for(coord), inp, (2.0, 0.0), T0) == 2.0
    # And with top=3.0, _feedback_on must agree on 2.0 < 3.0 (True), whereas DEFAULT_RULE gives 3.5 >= 3.0 (False).
    coord_top3 = _make_coord(deps, water=35.0, space=[2.0, 2.0], dhw=[1.5, 1.5], floor_kw=1.0, p_max=3.0, entry_id="p2top3")
    rec_top3 = ds.record_for(coord_top3)
    rec_top3.loaded = True
    assert pa._feedback_on(coord_top3.arbiter_inputs(measured=2.0), "space", T0, boost.BoostState(), rec_top3) is True
    # Check _feedback uses 2.0 (not 3.5): water=35.0, draw=2.0 -> 35.0 + 1.0*(2.0 - 2.0) = 35.0, not 36.5.
    out_fb = pa._feedback(ar.ArbiterState(), inp, T0, 40.0, True, rec)
    assert out_fb == 35.0, f"expected _feedback out=35.0 with default 10-min collapse, got {out_fb}"
    # And desired() threads rec automatically.
    out_des = pa.desired(coord, inp, "space", T0).space_setpoint
    assert out_des == 35.0, f"expected desired().space_setpoint=35.0, got {out_des}"
    print("PASS point2_default_10min_collapse: 2.0 (not 3.5) across _step_kw/_level_kw/_feedback_on/_feedback/desired/_served_split_kw")

    # collapsed_latch: heat_min=0, dhw_min=0 would split [2.0]/[1.0] -> 3.0, but rec.order latched ('dhw', 15.0) -> 2.0.
    coord_cl = _make_coord(deps, water=35.0, space=[2.0, 2.0], dhw=[1.0, 1.0], floor_kw=1.0, p_max=6.0,
                           heat_min=0.0, dhw_min=0.0, tank=38.0, entry_id="p2cl")
    rec_cl = ds.record_for(coord_cl)
    rec_cl.loaded = True
    rec_cl.order = (T0, (("dhw", 15.0),))
    inp_cl = coord_cl.arbiter_inputs(measured=2.0)
    ec_cl = EntryConfig.from_mapping(inp_cl.config)
    assert ds.heating_level_kw(inp_cl.plan, 0, None, ec_cl) == 3.0
    assert pa._step_kw(inp_cl.plan, T0, rec_cl, ec_cl) == 2.0
    assert pa._level_kw(inp_cl, T0, False, rec_cl) == 2.0
    assert pa._served_split_kw(rec_cl, boost.held_for(coord_cl), inp_cl, (2.0, 0.0), T0) == 2.0
    assert pa._feedback(ar.ArbiterState(), inp_cl, T0, 40.0, True, rec_cl) == 35.0
    assert pa.desired(coord_cl, inp_cl, "space", T0).space_setpoint == 35.0
    print("PASS point2_collapsed_latch: 2.0 (vs unlatched 3.0)")

    # split_latch: default dhw_min=10.0 would collapse [2.0]/[0.4] -> 2.0, but rec.order latched split -> 2.4.
    # Use floor_kw=0.2 so step_duty sees dhw=0.4 >= floor_kw ("both"), and tank=38.0 (< 45 - 5) so _effective is open.
    coord_sl = _make_coord(deps, water=35.0, space=[2.0, 2.0], dhw=[0.4, 0.4], floor_kw=0.2, p_max=6.0,
                           heat_min=10.0, dhw_min=10.0, tank=38.0, entry_id="p2sl")
    rec_sl = ds.record_for(coord_sl)
    rec_sl.loaded = True
    rec_sl.order = (T0, (("dhw", 7.5), ("space", 7.5)))
    inp_sl = coord_sl.arbiter_inputs(measured=2.0)
    ec_sl = EntryConfig.from_mapping(inp_sl.config)
    assert ds.heating_level_kw(inp_sl.plan, 0, None, ec_sl) == 2.0
    assert abs(pa._step_kw(inp_sl.plan, T0, rec_sl, ec_sl) - 2.4) < 1e-9
    assert abs(pa._level_kw(inp_sl, T0, False, rec_sl) - 2.4) < 1e-9
    assert abs(pa._served_split_kw(rec_sl, boost.held_for(coord_sl), inp_sl, (2.0, 0.0), T0) - 2.4) < 1e-9
    # water=35.0, aim=2.4, draw=2.0 -> 35.4 rounded up on 0.5 step = 35.5 (vs 35.0 without latch).
    assert pa._feedback(ar.ArbiterState(), inp_sl, T0, 40.0, True, rec_sl) == 35.5
    assert pa.desired(coord_sl, inp_sl, "space", T0).space_setpoint == 35.5
    print("PASS point2_split_latch: 2.4 (vs unlatched 2.0)")


def test_served_split_kw_invariants(deps):
    _FE, _FH, _FS, _ar, boost, ds, pa, _AUTO, _EC = deps
    # Open tank (38 < 45 - 5), heat_min=0, dhw_min=0 so [2.0, 0.0]/[1.5, 0.0] splits on step 0.
    coord = _make_coord(deps, water=35.0, space=[2.0, 0.0], dhw=[1.5, 0.0], floor_kw=1.0, p_max=6.0,
                        heat_min=0.0, dhw_min=0.0, tank=38.0, entry_id="sskw")
    rec = ds.record_for(coord)
    rec.loaded = True
    held = boost.held_for(coord)
    inp = coord.arbiter_inputs(measured=2.0)
    assert pa._served_split_kw(rec, held, inp, (2.0, 0.0), T0) == 3.5
    assert pa._served_split_kw(rec, held, inp, (0.0, 1.5), T0) == 3.5
    assert pa._served_split_kw(rec, held, inp, (2.0, 1.5), T0) == 3.5
    assert pa._served_split_kw(rec, held, inp, (0.0, 0.0), T0) == 0.0
    # Closed tank (52 >= 45).
    coord_closed = _make_coord(deps, water=35.0, space=[2.0, 0.0], dhw=[1.5, 0.0], floor_kw=1.0, p_max=6.0,
                               heat_min=0.0, dhw_min=0.0, tank=52.0, entry_id="sskw_c")
    rec_c = ds.record_for(coord_closed)
    rec_c.loaded = True
    assert pa._served_split_kw(rec_c, boost.held_for(coord_closed), coord_closed.arbiter_inputs(), (2.0, 0.0), T0) == 2.0
    print("PASS served_split_kw_invariants")


def test_pass_origin_and_gap_reset(deps):
    _FE, _FH, _FS, ar, _boost, _ds, pa, _AUTO, _EC = deps
    coord = _make_coord(deps, water=35.0, flow_heat_c=45.0, high_limit_c=45.0, step=0.5, power_kw=2.0, entry_id="orig")
    inp = coord.arbiter_inputs(measured=2.0)
    held = ar.ArbiterState()
    got = []
    for m in (0, 2, 4, 6):
        t = T0 + timedelta(minutes=m)
        pa._feedback(held, inp, t, 40.0, True)
        got.append((m, pa.pass_origin(inp, "space", False, held.feedback, t)))
    assert got == [(0, "feedback_start"), (2, "feedback_start"), (4, "feedback_start"), (6, "feedback")], got
    # Mutate offset, then leave a 4-minute gap (> 3 min FEEDBACK_WINDOW): run resets to feedback_start while offset_k persists.
    held.offset_k = 0.06
    t_gap = T0 + timedelta(minutes=10)
    pa._feedback(held, inp, t_gap, 40.0, True)
    assert pa.pass_origin(inp, "space", False, held.feedback, t_gap) == "feedback_start"
    assert held.feedback.start == t_gap
    assert held.offset_k == 0.06
    print(f"PASS pass_origin_and_gap_reset: {got}")


def test_learn_offset_hold_expiry(deps):
    _FE, _FH, _FS, ar, _boost, _ds, pa, _AUTO, _EC = deps
    coord = _make_coord(deps, water=35.0, flow_heat_c=45.0, high_limit_c=45.0, step=0.5, power_kw=2.0, entry_id="hold")
    held = ar.ArbiterState()
    # Run once at t=0 so rec.ask_k is set, then stop at t=1..29 (lift=40.0 < base=42.0).
    pa._feedback(held, coord.arbiter_inputs(measured=2.0), T0, 42.0, True)
    trace = []
    for m in range(1, 30):
        t = T0 + timedelta(minutes=m)
        out = pa._feedback(held, coord.arbiter_inputs(measured=0.0), t, 42.0, True)
        trace.append((m, out, round(held.offset_k, 4)))
    at_5 = trace[4][2]
    at_6 = trace[5][2]
    at_15 = trace[14][2]
    at_29 = trace[28][2]
    assert at_5 == 0.3, f"expected offset_k=0.3 at min 5, got {trace[:8]}"
    assert at_6 == at_15 == at_29 == 0.3, f"offset_k kept climbing past min 5: min5={at_5} min6={at_6} min15={at_15} min29={at_29}"
    assert trace[0][1] == 40.0 and trace[4][1] == 40.0 and trace[5][1] == 42.0 and trace[28][1] == 42.0, trace[4:6]
    assert held.feedback.ask_k is None
    print(f"PASS learn_offset_hold_expiry: min1={trace[0]} min5={trace[4]} min6={trace[5]} min15={trace[14]} min29={trace[28]}")



def test_clock_step_back(deps, harness_dir):
    _FE, _FH, _FS, ar, _boost, _ds, pa, _AUTO, _EC = deps
    coord = _make_coord(deps, water=35.0, flow_heat_c=45.0, high_limit_c=45.0, step=0.5, power_kw=2.0, entry_id="clk")
    held = ar.ArbiterState()
    pa._feedback(held, coord.arbiter_inputs(measured=2.0), T0, 42.0, True)
    t1 = T0 + timedelta(minutes=1)
    pa._feedback(held, coord.arbiter_inputs(measured=0.0), t1, 42.0, True)
    before = held.offset_k
    assert before == 0.06, f"expected 0.06 before clock step-back, got {before}"
    # Backward jump of 1 minute must clamp elapsed time to 0.0 (never drive offset_k negative).
    pa._feedback(held, coord.arbiter_inputs(measured=0.0), T0, 42.0, True)
    assert held.offset_k == before, f"clock step-back changed offset_k: before={before} after={held.offset_k}"
    # Also verify m5_level.LAWS["bound"] clamps backward clock jumps identically.
    if harness_dir not in sys.path:
        sys.path.insert(0, harness_dir)
    orig_fb = pa._feedback
    try:
        import m5_level
        law = m5_level.LAWS["bound"]
        held_m5 = ar.ArbiterState()
        law(held_m5, coord.arbiter_inputs(measured=2.0), T0, 42.0, True)
        law(held_m5, coord.arbiter_inputs(measured=0.0), t1, 42.0, True)
        m5_before = held_m5.__dict__["_offset"]
        assert m5_before == 0.06, f"expected m5 offset 0.06, got {m5_before}"
        law(held_m5, coord.arbiter_inputs(measured=0.0), T0, 42.0, True)
        m5_after = held_m5.__dict__["_offset"]
        assert m5_after == m5_before, f"m5 clock step-back changed offset: before={m5_before} after={m5_after}"
    finally:
        pa._feedback = orig_fb
    print(f"PASS clock_step_back: spike={held.offset_k} m5={m5_after} (clamped at 0.0 min)")


def test_latched_split_dhw_below_floor(deps):
    _FE, _FH, _FS, ar, boost, ds, pa, _AUTO, EntryConfig = deps
    # Re-solve shrinks dhw=0.4 below duty_floor_kw=1.0 while rec.order still holds a latched two-leg tuple.
    coord = _make_coord(deps, water=35.0, space=[2.0, 2.0], dhw=[0.4, 0.4], floor_kw=1.0, p_max=6.0,
                        heat_min=10.0, dhw_min=10.0, tank=38.0, entry_id="p2dbf")
    rec = ds.record_for(coord)
    rec.loaded = True
    rec.order = (T0, (("dhw", 7.5), ("space", 7.5)))
    inp = coord.arbiter_inputs(measured=2.0)
    ec = EntryConfig.from_mapping(inp.config)
    assert pa.step_duty(inp.plan, T0) == "space"
    assert ds.heating_level_kw(inp.plan, 0, rec, ec) == 2.0
    assert pa._step_kw(inp.plan, T0, rec, ec) == 2.0
    assert pa._level_kw(inp, T0, False, rec) == 2.0
    assert pa._served_split_kw(rec, boost.held_for(coord), inp, (2.0, 0.0), T0) == 2.0
    assert pa._feedback(ar.ArbiterState(), inp, T0, 40.0, True, rec) == 35.0
    assert pa.desired(coord, inp, "space", T0).space_setpoint == 35.0
    # Unloaded record must ignore rec.order even when dhw >= duty_floor_kw.
    coord_ul = _make_coord(deps, water=35.0, space=[2.0, 2.0], dhw=[0.4, 0.4], floor_kw=0.2, p_max=6.0,
                           heat_min=10.0, dhw_min=10.0, tank=38.0, entry_id="p2ul")
    rec_ul = ds.record_for(coord_ul)
    rec_ul.loaded = False
    rec_ul.order = (T0, (("dhw", 7.5), ("space", 7.5)))
    inp_ul = coord_ul.arbiter_inputs(measured=2.0)
    ec_ul = EntryConfig.from_mapping(inp_ul.config)
    assert ds.heating_level_kw(inp_ul.plan, 0, rec_ul, ec_ul) == 2.0
    assert pa._step_kw(inp_ul.plan, T0, rec_ul, ec_ul) == 2.0
    # Unloaded record with a collapsed latch must also ignore rec.order (returns 3.5, not 2.0).
    coord_ul2 = _make_coord(deps, water=35.0, space=[2.0, 2.0], dhw=[1.5, 1.5], floor_kw=1.0, p_max=6.0,
                            heat_min=0.0, dhw_min=0.0, tank=38.0, entry_id="p2ul2")
    rec_ul2 = ds.record_for(coord_ul2)
    rec_ul2.loaded = False
    rec_ul2.order = (T0, (("dhw", 15.0),))
    inp_ul2 = coord_ul2.arbiter_inputs(measured=2.0)
    ec_ul2 = EntryConfig.from_mapping(inp_ul2.config)
    assert ds.heating_level_kw(inp_ul2.plan, 0, rec_ul2, ec_ul2) == 3.5
    print("PASS latched_split_dhw_below_floor: loaded_dbf=2.0 unloaded_split=2.0 unloaded_collapsed=3.5")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", default=os.getcwd(), help="path to checkout with spike.patch applied")
    args = ap.parse_args()
    deps = _setup_imports(os.path.abspath(args.tree))
    harness_dir = os.path.dirname(os.path.abspath(__file__))
    test_point1_ceiling_outer_clamp(deps)
    test_point2_step_kw_default_and_latch(deps)
    test_served_split_kw_invariants(deps)
    test_pass_origin_and_gap_reset(deps)
    test_learn_offset_hold_expiry(deps)
    test_point1_m5_bound_matches(deps, harness_dir)
    test_clock_step_back(deps, harness_dir)
    test_latched_split_dhw_below_floor(deps)
    print("ALL_CHECKS_PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())

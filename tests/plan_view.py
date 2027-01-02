import os, sys, json, types
sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
import numpy as np
from datetime import datetime
from profiles import prices, weather, house, DT
from profiles import solve_inputs  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
import solve_state  # noqa: E402,F401  (setters for the pipeline's read-only names)
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
from heatpump_optimizer.entity import action_heating_channels
from heatpump_optimizer import plan_rows
from heatpump_optimizer.published_plan import plan_horizon, plan_views

START = datetime(2026,1,15,0,0)
# Single-zone by default, which is what every gate lane wants: a one-zone house
# publishes `upper` and `lower` as step-by-step copies of `room`, so the card
# drops them and the payload exercises the duplicate rule. `HPO_PLAN_TWO_ZONE`
# asks for the other house, whose zones genuinely diverge -- the only way to
# render the card's house-zone dashes at all. It exists so a figure generator
# does not have to keep its own copy of the `plan_views` call below;
# that copy is exactly the drift #101 cost the card harnesses once already.
_two_zone = os.environ.get("HPO_PLAN_TWO_ZONE") == "1"
cfg = house(two_zone=_two_zone, dhw=True)
p = ThermalParameters.from_config(cfg); p.dhw_enabled = True
oc = OptimizationConfig(horizon_hours=24, time_step_minutes=15,
    target_temp=cfg["target_temperature"], min_temp=cfg["min_temperature"],
    max_temp=cfg["max_temperature"])
opt = HeatPumpOptimizer(ThermalModel(p), oc)
pr = prices("winter_typical", START)
ot, wind, rain, sol = weather("winter_cold", START)
st = ThermalState(room_temperature=21.0, slab_temperature=22.0,
    outdoor_temperature=float(ot[0]), dhw_temperature=50.0,
    dhw_hours_since_legionella=20.0, buffer_tank_temperature=40.0)
r = opt.optimize(inputs=solve_inputs(
    initial_state=st,
    prices=pr,
    outdoor_temps=ot,
    wind_speeds=wind,
    precipitation=rain,
    solar_radiation=sol,
    start_time=START,
))

# v5.2.0: the DHW expected-error band comes off the tank's own accuracy
# record. Seeded here with a widening-with-lead sigma so the payload
# card.mjs renders actually carries a band; a fresh record publishes
# nulls, which the card test covers separately by nulling these out.
from heatpump_optimizer.accuracy import AccuracyTracker
from heatpump_optimizer import pump_mode
dhw_acc = AccuracyTracker()
for lead, err in ((1.0, 0.4), (3.0, 0.9), (6.0, 1.5), (12.0, 2.2), (24.0, 3.0)):
    dhw_acc.lead_sigma[lead] = err
    dhw_acc.lead_counts[lead] = 20

# The action a solve at START cuts: what the coordinator publishes at the
# solve instant, so the plan views' active_now is the climate's own reading.
horizon = plan_horizon(r, params=p, dt_hours=oc.dt_hours, dhw_accuracy=dhw_acc, source_field={}, cooling=False)
views = plan_views(horizon, r, active=action_heating_channels(opt.get_current_action(r, START)), dt_hours=oc.dt_hours)
# The payload holds the horizon once; the plan sensors publish it as rows, and this
# file stands for what they publish.
for _key, _rows in plan_rows.FORECASTS.items():
    views[_key] = {"forecast": _rows(horizon), **views[_key]}

for key in ("space_plan","dhw_plan"):
    v = views[key]
    print("==", key, "points", len(v["forecast"]), "slots", len(v["slots"]),
          "kWh", v["total_energy_kwh"], "cost", v["total_cost"], "active", v["active_now"])
    print("  first fc:", json.dumps(v["forecast"][0]))
    if v["slots"]:
        print("  first slot:", json.dumps(v["slots"][0]))
        print("  last slot :", json.dumps(v["slots"][-1]))

# What the narrative sensor publishes beside this plan: the coordinator's own text and items.
views["narrative"] = Coord._narrative_view(types.SimpleNamespace(
    _optimization_result=r, _opt_config=oc, currency="SEK",
    hass=types.SimpleNamespace(config=types.SimpleNamespace(language="en"))))

# ---- a solar day (#4707) ----------------------------------------------------
# The same house with surplus at noon and a low export compensation, published
# through the real plan sensors: card.mjs prices the editor on these attributes
# and compares it with the published totals.
import dataclasses
from harness import FakeCoordinator, FakeEntry
from heatpump_optimizer.sensor import DHWHeatingPlanSensor, SpaceHeatingPlanSensor
_pv_oc = dataclasses.replace(oc, pv_export_price=0.1)
_pv_opt = HeatPumpOptimizer(ThermalModel(p), _pv_oc)
_pv_surplus = np.zeros(len(pr))
_pv_surplus[36:68] = 3.0 * np.sin(np.linspace(0.0, np.pi, 32))
_pv_r = _pv_opt.optimize(inputs=solve_inputs(
    initial_state=st, prices=pr, outdoor_temps=ot, wind_speeds=wind,
    precipitation=rain, solar_radiation=sol, start_time=START, pv_surplus=_pv_surplus,
))
_pv_horizon = plan_horizon(_pv_r, params=p, dt_hours=oc.dt_hours, dhw_accuracy=dhw_acc, source_field={}, cooling=False)
_pv_views = plan_views(
    _pv_horizon, _pv_r, active=action_heating_channels(_pv_opt.get_current_action(_pv_r, START)), dt_hours=oc.dt_hours)
_pv_data = FakeCoordinator({**_pv_views, "horizon": _pv_horizon, "dhw_enabled": True})
views["solar_plan"] = {
    key: {name: value for name, value in sensor(_pv_data, FakeEntry()).extra_state_attributes.items()
          if name in ("forecast", "total_cost", "total_energy_kwh", "pv_export_price")}
    for key, sensor in (("space", SpaceHeatingPlanSensor), ("dhw", DHWHeatingPlanSensor))
}

# ---- reason codes and price provenance (items 16, 7) ---------------------
#
# The plan sensors used to publish which slots were chosen but never why, which
# made an unexpected slot indistinguishable from a bug. Check the codes survive
# the whole path from the optimizer to the sensor payload the card reads.
issues = []
for key, power_key in (("space_plan", "space_power"), ("dhw_plan", "dhw_power")):
    forecast = views[key]["forecast"]
    heating = [p for p in forecast if (p.get(power_key) or 0.0) > 0.05]
    if heating and any(p.get("reason") in (None, "idle") for p in heating):
        issues.append(f"{key}: heating steps with no reason code")
    if any("price_known" not in p for p in forecast):
        issues.append(f"{key}: forecast points missing price provenance")
    slots = views[key]["slots"]
    if slots and any("reason" not in s for s in slots):
        issues.append(f"{key}: slots missing a dominant reason")

# v5.2.0: the hot-water band. Every step must carry both keys (the card
# reads them by name), and where both are present they must bracket the
# curve they belong to — a band that does not contain its own centre is
# worse than no band.
_dhw_fc = views["dhw_plan"]["forecast"]
if any("dhw_temp_lo" not in p or "dhw_temp_hi" not in p for p in _dhw_fc):
    issues.append("dhw_plan: forecast points missing the expected-error band")
_banded = [
    p for p in _dhw_fc
    if p.get("dhw_temp_lo") is not None and p.get("dhw_temp") is not None
]
if not _banded:
    issues.append("dhw_plan: the seeded accuracy record produced no band")
if any(
    not (p["dhw_temp_lo"] <= p["dhw_temp"] <= p["dhw_temp_hi"]) for p in _banded
):
    issues.append("dhw_plan: band does not bracket dhw_temp")
if _banded:
    _widths = [p["dhw_temp_hi"] - p["dhw_temp_lo"] for p in _banded]
    print(
        "dhw band width: first %.2f last %.2f °C over %d steps"
        % (_widths[0], _widths[-1], len(_widths))
    )
    if not _widths[-1] > _widths[0]:
        issues.append("dhw_plan: band does not widen with lead time")

reasons = sorted({p.get("reason") for p in views["space_plan"]["forecast"]} - {None})
print("space reasons:", reasons)
print("dhw reasons  :", sorted({p.get("reason") for p in views["dhw_plan"]["forecast"]} - {None}))
# `scheduled` joined the list in v5.1.7: it is the neutral fall-through, so a
# plan made entirely of ordinary slots carries nothing else — leaving it out
# would have this check call a perfectly labelled plan unrecognisable.
if not any(
    r in reasons
    for r in ("cheap_price", "comfort_floor", "preheat_weather", "scheduled")
):
    issues.append("space plan produced no recognisable reason codes")

# cross-check totals against the raw schedule: the slot summaries the card
# shows must account for the same energy the optimizer scheduled.
sp = np.asarray(r.power_schedule).sum()*DT
dw = np.asarray(r.dhw_power_schedule).sum()*DT
print("raw space kWh", round(sp,2), "raw dhw kWh", round(dw,2))
slot_e = sum(s["energy_kwh"] for s in views["space_plan"]["slots"])
print("slot-sum space kWh", round(slot_e,2))
slot_d = sum(s["energy_kwh"] for s in views["dhw_plan"]["slots"])
print("slot-sum dhw kWh", round(slot_d,2))
if abs(slot_e - sp) > 0.01:
    issues.append(f"space slot energy {slot_e:.3f} kWh != schedule {sp:.3f} kWh")
if abs(slot_d - dw) > 0.01:
    issues.append(f"dhw slot energy {slot_d:.3f} kWh != schedule {dw:.3f} kWh")

# #2492, the owner's acceptance: the card's Savings tab equals
# ``ledger.savings_months`` cell for cell. The tab reads the monthly-savings
# sensor's attributes, so the payload carries what that sensor publishes over
# a ledger settled through the production path -- a closed month whose meter
# exceeds the plan's model by a fixed factor, and an open one priced over a
# varying profile -- beside the ledger's own rows, which card.mjs compares.
# The closed month's booked reference stays above ledger.METER_FLOOR of its
# meter (0.6 kW against 1.56 x a 0.65 kW plan), so its saving publishes.
from harness import FakeCoordinator, FakeEntry
from heatpump_optimizer.ledger import MonthlyLedger
from heatpump_optimizer.sensor import MonthlySavingsSensor
_ledger = MonthlyLedger()
for _h in range(48):
    for _month, _spot in ((9, 1.0 + 0.5 * (_h % 4)), (10, 0.8 + 0.3 * (_h % 3))):
        _ledger.observe_spot_and_settle_savings(
            datetime(2026, _month, 3 + _h // 24, _h % 24, 0), _spot,
            {"baseline_kw": 0.6 if _month == 9 else 1.2, "power": 0.9 if _h % 2 else 0.4, "grid_fee": 0.3},
            1.56 * (0.9 if _h % 2 else 0.4), 1.0,
        )
_savings_now = datetime(2026, 10, 5, 0, 0)
_savings_rows = _ledger.savings_months(_savings_now)
views["savings"] = {
    "attributes": MonthlySavingsSensor(
        FakeCoordinator({"savings_months": _savings_rows, "receipts": []}), FakeEntry()
    ).extra_state_attributes,
    "ledger_rows": _savings_rows,
}

# R11-OWNER-STATUS-PILL. The card's pill reads the plan sensors' active_now,
# and the climate entity's hvac_action reads the live action. Between solves
# the action is re-cut at each step boundary (_cut_action), and boost and the
# fixed modes rewrite it. So active_now taken from step 0 of the last solve
# said Idle while the climate said heating. A real coordinator runs a plan
# [off, on]. It publishes at the solve instant, the null control: no advance
# and no boost, so the verdict is step 0's either way. It publishes again past
# the boundary, past the step back off, under a space boost, on a hot-water
# step and under the fixed comfort mode. Each row compares the pill's two
# inputs with the climate's own verdict.
import homeassistant.util.dt as _sp_dt
from datetime import timedelta, timezone
from harness import FakeHass, FakeState
from heatpump_optimizer import boost as _sp_boost
from heatpump_optimizer.climate import HeatPumpOptimizerClimate
from heatpump_optimizer.const import MODE_COMFORT
from heatpump_optimizer.optimizer import OptimizationResult

_SP_T0 = datetime(2026, 1, 15, 0, 0, tzinfo=timezone.utc)
_sp_space = [0.0, 2.0] + [0.0] * 6
_sp_dhw = [0.0] * 4 + [2.0] + [0.0] * 3
_sp_n = len(_sp_space)
_sp_entry = FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home",
                            "indoor_temp_entity": "sensor.indoor"})
_sp_coord = Coord(FakeHass({"sensor.indoor": FakeState("21.0", unit="°C", last_updated=_SP_T0)}), _sp_entry)
_sp_coord._optimization_result = OptimizationResult(
    power_schedule=_sp_space, room_temp_trajectory=[21.0] * (_sp_n + 1),
    slab_temp_trajectory=[22.0] * (_sp_n + 1),
    timestamps=[_SP_T0 + timedelta(minutes=15 * k) for k in range(_sp_n)], prices=[1.0] * _sp_n,
    predicted_cost=0.0, baseline_cost=0.0, predicted_savings=0.0, savings_percentage=0.0,
    optimal_setpoints=[21.0] * _sp_n, status="optimal", dhw_power_schedule=_sp_dhw,
    dhw_temp_trajectory=[50.0] * (_sp_n + 1),
    heat_pump_on_schedule=[s + d > 0 for s, d in zip(_sp_space, _sp_dhw)])
_sp_climate = HeatPumpOptimizerClimate(_sp_coord, _sp_entry)


def _sp_publish(minutes, recut=True):
    """Re-cut the running plan at T0 + ``minutes`` (a fixed mode only re-lays the
    overlay on its adopted action) and republish without a solve."""
    real = _sp_dt.now
    _sp_dt.now = lambda *a, **k: _SP_T0 + timedelta(minutes=minutes)
    try:
        _sp_coord._cut_action() if recut else _sp_coord._overlay_boost()
        _sp_coord.data = _sp_coord._build_data_dict()
    finally:
        _sp_dt.now = real
    data = _sp_coord.data
    return (str(_sp_climate.hvac_action), data["space_plan"]["active_now"], data["dhw_plan"]["active_now"])


_sp_rows = {"solve instant, step 0 off": (_sp_publish(5), ("idle", False, False)),
            "past the boundary, step 1 on": (_sp_publish(20), ("heating", True, False)),
            "past the next boundary, off again": (_sp_publish(35), ("idle", False, False))}
_sp_boost.held_for(_sp_coord).until[_sp_boost.CHANNEL_SPACE] = _SP_T0 + timedelta(hours=3)
_sp_rows["space boost on an off step"] = (_sp_publish(40), ("heating", True, False))
_sp_boost.held_for(_sp_coord).until.clear()
_sp_rows["hot-water step"] = (_sp_publish(65), ("heating", False, True))
_sp_coord._mode = MODE_COMFORT
_sp_boost.adopt_plan(_sp_coord, _sp_coord._fixed_mode_action())
_sp_rows["fixed comfort mode on an off step"] = (_sp_publish(80, recut=False), ("heating", True, False))
for _sp_name, (_sp_got, _sp_want) in _sp_rows.items():
    print("status pill:", _sp_name, _sp_got)
    if _sp_got != _sp_want:
        issues.append(f"status pill {_sp_name}: (hvac_action, space active_now, dhw active_now) "
                      f"{_sp_got} != {_sp_want}")
# card.mjs renders each row's two active_now through the card's own pill and
# compares it with the row's climate verdict.
views["status_pill"] = [{"case": _sp_name, "hvac_action": got[0], "space": got[1], "dhw": got[2]}
                        for _sp_name, (got, _) in _sp_rows.items()]

# The predicate's input domain: every action over a grid straddling each
# threshold (the 0.1 power fraction, the 0.05 kW channel share, an absent,
# False or True switch, an absent hot-water share), published through the
# coordinator to the real climate entity. A channel never heats where the
# climate is not heating; the climate heats with no channel only where both
# shares sit at or under CHANNEL_ACTIVE_KW (the residual the body states).
import itertools
from heatpump_optimizer.entity import action_heating_channels
from heatpump_optimizer.thermal_model import CHANNEL_ACTIVE_KW
_sp_grid = []
for _on, _norm, _kw, _dkw in itertools.product((None, False, True), (None, 0.0, 0.1, 0.11, 1.0),
                                               (0.0, 0.05, 0.06, 2.0), (None, 0.0, 0.05, 0.06)):
    _act = {k: v for k, v in (("heat_pump_on", _on), ("power_normalized", _norm), ("power", _kw),
                              ("dhw_power", _dkw)) if v is not None}
    _sp_coord.data = {**_sp_coord.data, "current_action": _act}
    _heats = str(_sp_climate.hvac_action) == "heating"
    _ch = action_heating_channels(_act)
    _sp_grid.append((_act, _heats, _ch))
_sp_bad = [(a, h, c) for a, h, c in _sp_grid
           if (any(c) and not h) or (h and not any(c) and (a["power"] > CHANNEL_ACTIVE_KW
                                                          or (a.get("dhw_power") or 0.0) > CHANNEL_ACTIVE_KW))]
_sp_resid = sum(1 for _, h, c in _sp_grid if h and not any(c))
print("status pill grid: actions", len(_sp_grid), "climate heating", sum(h for _, h, _ in _sp_grid),
      "residual (heating, no channel over the share)", _sp_resid, "parted", len(_sp_bad))
# The shared rule's own values, since parity alone holds for any rule both
# sides read: the power-fraction arm (#1683, an action with no switch) heats
# over 0.1 and not at it; the switch alone heats.
_sp_val = {(a.get("heat_pump_on"), a.get("power_normalized")): h for a, h, _ in _sp_grid
           if a["power"] == 2.0 and "dhw_power" not in a}
if _sp_val != {(on, n): bool(on) or (n or 0.0) > 0.1
               for on in (None, False, True) for n in (None, 0.0, 0.1, 0.11, 1.0)}:
    issues.append(f"status pill grid: the climate's heating rule moved: {_sp_val}")
# A share exactly at CHANNEL_ACTIVE_KW is idle, as channel_heating_steps
# grades it; no action is no run, as hvac_action reads an empty one.
from heatpump_optimizer.entity import action_heating
_sp_edge = (action_heating_channels({"heat_pump_on": True, "power": CHANNEL_ACTIVE_KW,
                                     "dhw_power": CHANNEL_ACTIVE_KW + 0.01}),
            action_heating_channels({"heat_pump_on": True, "power": CHANNEL_ACTIVE_KW + 0.01,
                                     "dhw_power": CHANNEL_ACTIVE_KW}),
            action_heating(None), action_heating_channels(None))
if _sp_edge != ((False, True), (True, False), False, (False, False)):
    issues.append(f"status pill rule at its edges: {_sp_edge}")
if _sp_bad or not _sp_resid or not any(any(c) for _, _, c in _sp_grid):
    issues.append(f"status pill grid: climate and channels part on {_sp_bad[:3]}")

# The null control's census: at a solve instant (no step advance, no boost)
# the fix changes nothing. Every step i of the 24 h solve above is cut at its
# own start. The rule active_now used to read grades it (step i's draws
# through channel_heating_steps), and so does the action's rule
# (action_heating_channels). The two must agree on every step and channel. This is also the step-schedule
# (heat_pump_on_schedule) versus draw-threshold (planned_draws_run) question:
# a step where the two on-rules part would show here.
from heatpump_optimizer.thermal_model import channel_heating_steps
_sp_old = list(zip(channel_heating_steps(r.power_schedule, r.dhw_power_schedule),
                   channel_heating_steps(r.dhw_power_schedule, r.power_schedule)))
_sp_new = [action_heating_channels(opt.get_current_action(r, ts)) for ts in r.timestamps]
_sp_parted = [i for i, (a, b) in enumerate(zip(_sp_old, _sp_new)) if a != b]
print("status pill census: steps", len(_sp_new), "heating steps", sum(any(a) for a in _sp_old),
      "parted", _sp_parted)
if not _sp_new or not any(any(a) for a in _sp_old) or _sp_parted:
    issues.append(f"status pill census: the solve-instant rules part at steps {_sp_parted} "
                  f"of {len(_sp_new)} (or the solve heats nowhere, a vacuous census)")

# next_slot_start used to infer "slot 0 is running" from active_now, which now
# follows the running action; it reads the plan instead (slot 0 opens at step
# 0). Checked over the 24 h solve's own space plan, under either active_now.
# It is slot 1 when slot 0 opens the plan, and the first slot when none does
# (the same plan with its opening slot dropped). It never moves with active_now.
from heatpump_optimizer.sensor import SpaceHeatingPlanSensor
def _sp_next(plan, active):
    return SpaceHeatingPlanSensor(FakeCoordinator({"space_plan": {**plan, "active_now": active}, "horizon": horizon}),
                                  FakeEntry()).extra_state_attributes["next_slot_start"]
_sp_plan = views["space_plan"]
_sp_late = {**_sp_plan, "slots": _sp_plan["slots"][1:]}
_sp_one = {**_sp_plan, "slots": _sp_plan["slots"][:1]}
_sp_none = {**_sp_plan, "slots": []}
_sp_ns = {(name, a): _sp_next(pl, a) for name, pl in (("opens", _sp_plan), ("late", _sp_late),
                                                     ("opens alone", _sp_one), ("no slot", _sp_none))
          for a in (True, False)}
print("status pill next_slot_start:", _sp_ns)
_sp_slots = _sp_plan["slots"]
if not (len(_sp_slots) > 1 and _sp_slots[0]["start"] == _sp_plan["forecast"][0]["t"]
        and _sp_ns[("opens", True)] == _sp_ns[("opens", False)] == _sp_slots[1]["start"]
        and _sp_ns[("late", True)] == _sp_ns[("late", False)] == _sp_slots[1]["start"]
        and {_sp_ns[(k, a)] for k in ("opens alone", "no slot") for a in (True, False)} == {None}):
    issues.append(f"next_slot_start does not follow the plan's own first slot: {_sp_ns}")

# The rendered-plan payload for card.mjs. The path is shared via HPO_PLANDATA,
# defaulting to a name derived from this checkout's tests/ directory so a run
# here can never satisfy (or be satisfied by) a stale file another checkout
# wrote. card.mjs derives the identical default.
import hashlib
import pathlib
import tempfile
_tests_dir = os.path.dirname(os.path.abspath(__file__))
_default = os.path.join(
    "/tmp", "plandata-%s.json" % hashlib.sha256(_tests_dir.encode()).hexdigest()[:12]
)
plandata_path = os.environ.get("HPO_PLANDATA", _default)
# The payload is scratch shared with card.mjs, and every documented path
# lives in the temp area (the default hardcodes /tmp, which is not always
# tempfile.gettempdir() on every platform, so both roots are allowed).
# Normalize, then confine: an override that escapes both roots -- via ..
# or an absolute path elsewhere -- is a mistake worth refusing, not writing.
_resolved = pathlib.Path(plandata_path).resolve()
_roots = [pathlib.Path(r).resolve() for r in ("/tmp", tempfile.gettempdir())]
if not any(_resolved.is_relative_to(r) for r in _roots):
    raise SystemExit(
        f"HPO_PLANDATA must live under a temp root ({', '.join(str(r) for r in _roots)}): {plandata_path}"
    )
# The duty entity's words, which the card reads through its own copy.
views["duty_words"] = pump_mode._DUTY_WORDS
# The zone groups' setups, rows and series (zone_rows.py says whose shape they are).
import zone_rows
from heatpump_optimizer.topology import describe_setup
views["zone_groups"] = zone_rows.cases(describe_setup, len(views["space_plan"]["forecast"]))
from heatpump_optimizer import room_history, zone_learning
views["zone_codes"] = zone_rows.codes(*(pathlib.Path(m.__file__).read_text(encoding="utf-8") for m in (room_history, zone_learning)))
_resolved.write_text(json.dumps(views))
print("wrote", _resolved)

if issues:
    print("PLAN VIEW ISSUES:")
    for i in issues:
        print("  -", i)
else:
    print("plan reason codes, price provenance and slot energy OK")

sys.exit(1 if issues else 0)

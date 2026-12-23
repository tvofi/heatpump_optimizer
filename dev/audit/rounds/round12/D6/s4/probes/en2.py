"""Batch en2: for each card string judged false, is it shown while the executed production code says otherwise?

Command (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s4/probes/en2.py
Expected: 21 keys, each "arm=false misleads=1" and "arm=control misleads=0" (42 PROBE lines).
Baseline SHA 3b7bae2f984dbdc4b29666e326816db30af4c2ce. Linux x86_64, 4 cores.
Card text is rendered by en2.mjs (tests/card_rig.mjs, strings through L()).
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json
import re
import subprocess
import sys
from datetime import timedelta
from types import SimpleNamespace as NS

sys.path.insert(0, os.getcwd())
sys.dont_write_bytecode = True

from homeassistant.util import dt as dt_util

from custom_components.heatpump_optimizer import (
    accuracy as acc, boost, const, coordinator as co, cop_law, defrost, flow_meter,
    heat_energy, learner_progress as lp, learning_freeze as lf, pump_arbiter as pa,
    sensor, thermal_model as tm, topology,
)

NOW = dt_util.now()
HERE = os.path.dirname(os.path.abspath(__file__))


def render(fn, states=None, space=None):
    req = [{"fn": fn, "states": states or {}, "space": space or {}}]
    p = subprocess.run(["node", os.path.join(HERE, "en2.mjs")], input=json.dumps(req),
                       capture_output=True, text=True, timeout=30)
    if p.returncode:
        raise SystemExit(p.stderr)
    return json.loads(p.stdout)[0]


def state(value, **attrs):
    return {"state": value, "attributes": attrs}


def say(key, arm, misleads, facts):
    print(f"PROBE {key} arm={arm} misleads={int(bool(misleads))} {facts}")


def entity(cls, data, **coord):
    e = object.__new__(cls)
    e.coordinator = NS(data=data, **coord)
    return e


def model_status(data):
    return state("learned", **entity(sensor.ModelStatusSensor, data).extra_state_attributes)


def model_html(data, space=None):
    return render("healthModelHtml", {"_learning_model_status": model_status(data)}, space)


def slots(*keys):
    return {"setup_topology": {"slots": [{"key": k, "entity": "sensor.x"} for k in keys]}}


# health.learn_accuracy_why: an unavailable sensor after intervals were scored
for arm, ok, mae in (("false", False, 0.3), ("control", True, None)):
    data = {"accuracy": {"temperature_mae": mae}}
    e = entity(sensor.PredictionAccuracySensor, data, last_update_success=ok)
    st = state("unavailable") if not e.available and not ok else state("unknown", waiting_for=e._waiting_for)
    shown = "Waiting for the first scored interval" in render("healthLearningHtml", {"_prediction_accuracy": st})
    waiting = e._waiting_for == "first_scored_interval"
    say("health.learn_accuracy_why", arm, shown and not waiting,
        f"shown={shown} available={e.available} backend_waiting_for={e._waiting_for}")

# health.model_faster / model_slower / model_as_set: the lower floor
for key, scale, ratio, phrase in (("health.model_faster", 0.8, 1.2, "% faster than"),
                                  ("health.model_slower", 1.2, 0.9, "% slower than"),
                                  ("health.model_as_set", 0.8, 1.0, "loses heat as the settings estimated")):
    for arm, s in (("false", scale), ("control", 1.0)):
        p = tm.ThermalParameters.from_config({"lower_floor_temp_entity": "sensor.l"})
        p.two_zone_enabled, p.house_heat_loss_scale, p.lower_floor_loss_ratio = True, s, ratio
        u = tm.ThermalModel(p).effective_heat_loss_coefficient(p.lower_floor_heat_loss_learned)
        true_pct = round((u / p.lower_floor_heat_loss - 1) * 100)
        text = model_html({"lower_floor_loss_ratio": ratio, "lower_floor_loss_samples": 40,
                           "lower_floor_loss_learned": True})
        m = re.search(r"The lower floor loses heat (?:(\d+) % (faster|slower) than|as) the settings estimated", text)
        said = 0 if not m.group(1) else int(m.group(1)) * (1 if m.group(2) == "faster" else -1)
        say(key, arm, phrase in text and abs(said - true_pct) >= 2,
            f"shown={phrase in text} card_pct={said:+d} model_pct={true_pct:+d} house_scale={s} ratio={ratio}")

# health.check_control: a set-point the arbiter writes, no switch
for arm, cfg in (("false", {"space_setpoint_entity": "number.room", "pump_duty_mode": "control"}),
                 ("control", {})):
    class Hass:
        pass
    hass = Hass()
    hass.__dict__.update(states=dict({"number.room": NS(state="20", attributes={"min": 5, "max": 30, "step": 0.5})}),
                         data={}, config=NS(units=NS(temperature_unit="°C")))
    plan = NS(optimal_setpoints=[21.0], timestamps=[NOW - timedelta(minutes=1)], time_step_minutes=15,
              power_schedule=[1.0])
    target = None
    if cfg:
        inp = pa.ArbiterInputs(hass=hass, config=cfg, mode="auto", plan=plan, plan_stale=False,
                               entry_released=False, state=None, thermal=None, params=None, action={},
                               measured_power_kw=None, disinfecting=False)
        target = pa._space_target(inp, plan, NOW, "space", boosted=False)
    text = render("healthChecklistHtml", space=slots(*cfg.keys() & {"space_setpoint_entity"}))
    ticked = "\u2713 Heat pump control connected" in text
    writes = sorted(tm.probe_install(cfg).writes)
    say("health.check_control", arm, "Heat pump control connected" in text and not ticked and bool(writes),
        f"ticked={ticked} install_writes={writes} arbiter_space_setpoint={target}")

# health.learner_frozen: a space Block, no boost
for arm in ("false", "control"):
    coord = type("C", (), {})()
    held = boost.held_for(coord)
    if arm == "false":
        held.extend(boost.CHANNEL_SPACE, NOW, timedelta(hours=2), block=True)
    else:
        held.settle(NOW - timedelta(minutes=5), NOW - timedelta(hours=2))
    frozen = boost.learning_freeze(coord, boost.FREEZE_REASON if boost.space_learning_frozen(coord) else None)
    boosted = held.space_settle_until is not None or boost.CHANNEL_SPACE in held.until
    prog = lp.learner_progress(lp.LearnerInputs(True, 5, lambda n: n >= 30, None, None, None), frozen)
    text = model_html({"house_heat_loss_effective": 0.15, "learner_progress": {"house": prog}},
                      slots("heat_pump_power_entity"))
    shown = "Paused after a boost until" in text
    say("health.learner_frozen", arm, shown and not boosted,
        f"shown={shown} boost_ran={boosted} block_set={boost.CHANNEL_SPACE in held.blocked} reason={frozen[0]}")

# health.learner_frozen_other: open window, every input healthy
for arm, facts, keys in (("false", lf.Facts(ventilation=True), ("indoor_temp_entity",)),
                         ("control", lf.Facts(unusable={"indoor_temp_entity": "stale"}), ("indoor_temp_entity",))):
    reason = lf.reason(facts, keys, lf.Sample.ROOM_AIR)
    prog = lp.learner_progress(lp.LearnerInputs(True, 5, lambda n: n >= 30, None, None, None), (reason, None))
    text = model_html({"house_heat_loss_effective": 0.15, "learner_progress": {"house": prog}},
                      slots("heat_pump_power_entity"))
    shown = "Paused until its inputs are usable again" in text
    say("health.learner_frozen_other", arm, shown and not facts.unusable,
        f"shown={shown} reason={reason} unusable_inputs={len(facts.unusable)}")

# health.learner_eta: the day figure runs to the sample gate, not to "learned"
params = tm.ThermalParameters.from_config({})
cfg_obj = NS(lower_floor_temp_entity=None, solar_aperture_learning_enabled=True,
             internal_gains_learning_enabled=False)
for arm, name in (("false", "solar"), ("control", "house")):
    def view(n_house, n_solar, before):
        snap = [{"taken_at": (NOW - timedelta(days=2)).isoformat(), "learners": {"thermal_learning": {
            "house_heat_loss_samples": before[0], "solar_aperture": {"n": before[1]}}}}]
        st = tm.ThermalState()
        st.room_temperature, st.outdoor_temperature, st.solar_radiation = 21.0, -5.0, 0.0
        if name == "solar":
            st.solar_radiation = 400.0
        return co.learner_progress_view(st, params, cfg_obj, snap, (n_house, 0, n_solar))[name]
    n = 10
    first = view(n, n, (n - 4, n - 4))
    at_gate = first["samples_needed"]
    later = view(at_gate, at_gate, (at_gate - 4, at_gate - 4))
    if name == "solar":
        data = {"solar_aperture": {"scale": 1.0, "samples": n}, "learner_progress": {"solar": first}}
    else:
        data = {"house_heat_loss_effective": 0.15, "house_heat_loss_samples": n,
                "learner_progress": {"house": first}}
    text = model_html(data, slots("heat_pump_power_entity"))
    shown = "days until learned" in text
    learned = co.house_loss_converged(at_gate) if name == "house" else (later["progress"] or 0) > 0
    say("health.learner_eta", arm, shown and not learned,
        f"shown={shown} row={name} eta_days={first['eta_days']} at_eta_phase={later['phase']} "
        f"at_eta_progress={later['progress']} learned_at_eta={learned}")

# health.model_unobservable: a thermal power meter measures the heat
for arm, cfg in (("false", {"heat_pump_thermal_power_entity": "sensor.q", "heat_pump_switch_entity": "switch.a",
                            "space_setpoint_entity": "number.b"}),
                 ("control", {"heat_pump_switch_entity": "switch.a", "space_setpoint_entity": "number.b"})):
    raw = tm.learner_unmetered(cfg)
    lifted = flow_meter.replay_freeze(raw, cfg, 3.0)
    basis = tm.heat_loss_basis(cfg, earned=True)
    text = model_html({"house_heat_loss_effective": 0.15, "house_heat_loss_samples": 90,
                       "house_heat_loss_learned": co.house_loss_converged(90), "house_heat_loss_scale": 1.1})
    shown = "Not observable without a power meter" in text
    say("health.model_unobservable", arm, shown and lifted is None,
        f"shown={shown} replay_freeze={lifted} basis={basis}")


def observability(cfg):
    i = tm.probe_install(cfg)
    return acc.cop_observability(electric=i.cop_electric(), measured_heat=i.measured_heat,
                                 estimated=i.cop_estimated, sensor=i.cop_sensor)


def cop_html(**cop):
    data = {"cop_scale": 1.0, "cop_health": {}, **cop}
    return model_html(data)


PWR, HEAT, ELEC = "heat_pump_power_entity", "heat_pump_heat_energy_entity", "heat_pump_energy_entity"

# health.cop_reason_not_measurable: follow "A heat energy meter ... would measure it"
for arm, base in (("false", {PWR: "sensor.p"}), ("control", {PWR: "sensor.p", ELEC: "sensor.e"})):
    before = observability(base)
    after = observability({**base, HEAT: "sensor.h"})
    shown = "A heat energy meter or a thermal power meter" in cop_html(cop_observability=before)
    say("health.cop_reason_not_measurable", arm, shown and after != "heat_metered",
        f"shown={shown} now={before} after_adding_heat_energy_meter={after}")

# health.cop_reason_no_electric_meter: a power meter is already there
for arm, cfg in (("false", {PWR: "sensor.p", HEAT: "sensor.h"}), ("control", {})):
    obs = observability(cfg)
    shown = "Needs a power or energy meter" in cop_html(cop_observability=obs)
    has = bool(cfg.get(PWR) or cfg.get(ELEC))
    say("health.cop_reason_no_electric_meter", arm, shown and has,
        f"shown={shown} has_power_or_energy_meter={has} observability={obs}")

# health.cop_reason_sensor_estimate: COP learning turned off
for arm, on in (("false", False), ("control", True)):
    cfg = {PWR: "sensor.p", "heat_pump_cop_entity": "sensor.cop", const.CONF_COP_SOURCE: const.METER_SOURCE_ESTIMATE,
           const.CONF_COP_LEARNING_ENABLED: on}
    stub = NS(_ctx=NS(_config=cfg), _measured_cop=acc.MeasuredCop(), _fold_measured_cop=lambda draw: None)
    co.HeatPumpOptimizerCoordinator._learn_measured_cop(stub)
    obs = observability(cfg)
    shown = "It still trains the efficiency correction" in cop_html(
        cop_observability=obs, cop_refusal=stub._measured_cop.refusal)
    trains = flow_meter.learns_cop(cfg)
    say("health.cop_reason_sensor_estimate", arm, shown and not trains,
        f"shown={shown} observability={obs} refusal={stub._measured_cop.refusal} trains={trains}")

# health.cop_map_learns / cop_map_fixed: the defrost derate learns beside a map that lacks defrost
for key, learning, phrase in (("health.cop_map_learns", True, "what is learned is one correction factor"),
                              ("health.cop_map_fixed", False, "and nothing is learned")):
    for arm, includes in (("false", False), ("control", True)):
        derate = defrost.DefrostDerate()
        stub = NS(_ctx=NS(_config={const.CONF_COP_LEARNING_ENABLED: learning}), _measured_cop=acc.MeasuredCop(),
                  _fold_measured_cop=lambda draw: None, _defrost=derate)
        co.HeatPumpOptimizerCoordinator._learn_measured_cop(stub)
        stub._ctx = NS(_config=NS(optimization_interval=30))
        mp = cop_law.CopMap((-15.0, 10.0), (30.0, 50.0), ((3.0, 4.0), (2.0, 3.0)), includes)
        p = NS(cop_flow_reference_temp=35.0, cop_map=mp, cop_reference_temp=7.0, cop_scale=1.0,
               defrost_derate=derate)
        price = lambda: float(cop_law.priced(p, 1.0, None, False, lambda: derate.factor(1.0, 90.0)))
        before = price()
        for _ in range(40):
            co.HeatPumpOptimizerCoordinator._settle_defrost(
                stub, NS(outdoor_temp=1.0, humidity=90.0), NS(observed=True, seconds=1800.0, duty=0.2, events=2))
        after = price()
        text = cop_html(cop_basis="map", cop_refusal=stub._measured_cop.refusal)
        shown = phrase in text
        say(key, arm, shown and abs(after - before) > 0.01,
            f"shown={shown} planned_cop_before={before:.3f} after_defrost_learning={after:.3f} "
            f"map_includes_defrost={includes}")

# health.cop_reason_duty_floor: the pump ran, the plan asked for nothing
floor = params.nameplate_power_floor_kw
for arm, asked, drawn in (("false", 0.0, 2.0), ("control", 0.2, 0.2)):
    code = acc.MeasuredCop.judge_floor(asked, drawn, params, None)
    shown = "The heat pump ran too little" in cop_html(cop_refusal=code)
    say("health.cop_reason_duty_floor", arm, shown and drawn >= floor,
        f"shown={shown} asked_kw={asked} drawn_kw={drawn} floor_kw={floor} code={code}")

# health.cop_reason_draw_off_ask: an identification experiment drawing exactly its ask
for arm, drawn, exp, approach in (("false", 2.0, True, False), ("control", 3.0, False, True)):
    code = acc.MeasuredCop.judge_floor(2.0, drawn, params, None, exp, approach)
    shown = "The power draw departed from what the plan asked for" in cop_html(cop_refusal=code)
    say("health.cop_reason_draw_off_ask", arm, shown and drawn == 2.0,
        f"shown={shown} asked_kw=2.0 drawn_kw={drawn} experiment={exp} wind_down={approach} code={code}")

# health.cop_reason_counter_rollover: the counter jumped up, it did not wrap
for arm, second, text_of in (("false", 1100.0, "counter rolled over"), ("control", 0.0, "counter was reset")):
    meter = heat_energy.HeatEnergyMeter()
    for at, kwh in ((NOW - timedelta(hours=1, minutes=30), 100.0), (NOW, second)):
        meter.observe_counters(at, kwh, None, configured=True, cadence_h=0.5, bounds_h=(0.25, 2.0), max_heat_kw=10.0)
    text = cop_html(cop_refusal=meter.refusal, cop_observability="heat_metered")
    rolled_shown = "counter rolled over" in text
    wrapped = second < 100.0
    say("health.cop_reason_counter_rollover", arm, rolled_shown and not wrapped,
        f"rollover_text_shown={rolled_shown} {text_of!r}_shown={text_of in text} reads=100->{second:g} code={meter.refusal}")

# advisor.empty: the six ranked slots are set, a supply temperature sensor is not
SIX = dict.fromkeys(topology._ADVISOR_CANDIDATES, "sensor.x")
from custom_components.heatpump_optimizer import setup_slots
TEMP_KEYS = [k for k, *_ in setup_slots.SLOTS if k.endswith("_temp_entity")]
for arm, cfg in (("false", SIX), ("control", {**SIX, **dict.fromkeys(TEMP_KEYS, "sensor.x")})):
    ranking = topology.rank_sensor_advisor(cfg)
    attrs = sensor._sensor_advisor_attribute(NS(data={"sensor_advisor": ranking}))
    shown = "Every optional temperature sensor on this system is already configured" in render(
        "advisorPageHtml", space=attrs)
    missing = [k for k in TEMP_KEYS if not cfg.get(k)]
    say("advisor.empty", arm, shown and missing,
        f"shown={shown} unconfigured_temperature_slots={len(missing)} e.g.={missing[:2]}")


def sweep(draw_kwh, setpoint=None):
    p = tm.ThermalParameters.from_config({"dhw_temp_entity": "sensor.d"})
    p.dhw_enabled = True
    if setpoint:
        p.dhw_setpoint = setpoint
    st = tm.ThermalState()
    stub = NS(_ctx=NS(_thermal_params=p, _current_state=st), _prices=[{"total": 1.0}],
              _dhw_learner=NS(draw_stats=NS(quantile=lambda label, q: draw_kwh)),
              _thermal_model=tm.ThermalModel(p))
    return co.HeatPumpOptimizerCoordinator._dhw_setpoint_sweep(stub)


# advisor.dhw_detail: no candidate covers the heaviest window
for arm, draw in (("false", 100.0), ("control", 2.0)):
    adv = sweep(draw)
    st = state(str(adv["recommended_setpoint"]), **adv)
    shown = "Cheapest setpoint that still covers your heaviest draw" in render(
        "advisorInboxHtml", {"_dhw_setpoint_advisor": st})
    say("advisor.dhw_detail", arm, shown and not adv["covers_heaviest_window"],
        f"shown={shown} recommended={adv['recommended_setpoint']} covers={adv['covers_heaviest_window']} "
        f"heaviest_kwh={adv['heaviest_window_kwh']}")

# advisor.inbox_empty: the advisor entities are disabled or missing while a cheaper setting exists
for arm, setpoint in (("false", 58.0), ("control", 54.0)):
    adv = sweep(2.0, setpoint)
    cost = {c["setpoint"]: c["cost_per_day"] for c in adv["candidates"]}
    saving = cost[int(setpoint)] - cost[adv["recommended_setpoint"]]
    shown = "the plan is already as cheap as your settings allow" in render("advisorInboxHtml")
    say("advisor.inbox_empty", arm, shown and saving > 0,
        f"shown={shown} advisor_entities=absent current={setpoint:g} cheaper_setpoint={adv['recommended_setpoint']} "
        f"saving_per_day={saving:.2f}")

# advisor.optin_heading: the frequency advisor is already on and answering
for arm, on in (("false", True), ("control", False)):
    data = {"freq_control": {"mode": "observe", "recommended_hz": 42.0}} if on else {"freq_control": {"mode": "unconfigured"}}
    e = entity(sensor.FrequencyAdvisorSensor, data, last_update_success=True)
    states = {"_compressor_frequency_advisor": state("42.0" if e.available else "unavailable")}
    text = render("advisorInboxHtml", states)
    shown = "More advice, once turned on" in text and "Compressor frequency" in text.split("More advice, once turned on")[1]
    say("advisor.optin_heading", arm, shown and e.available,
        f"frequency_listed_under_heading={shown} frequency_advisor_on={e.available} value={e.native_value}")

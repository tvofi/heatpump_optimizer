#!/usr/bin/env python3
"""D6.M2 catch-up, round 12: re-measure documentation claims that production contradicts.

Metric: per finding, a count (or the value named in its unit) keyed on what production DELIVERS when driven. Each
measurement first asserts the quoted sentence is still in its file; if not, RESULT <name>=0 with a note. Claimed
numbers and lists are read from the document at run time.
RUN (export root):  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/catchup-m2/findings.py [--only NAME ...] [--perturb]
--perturb applies each finding's IN-MEMORY production change that makes production agree with the sentence (restored
in finally) and prints PERTURB <name>: <base> -> <perturbed> OK|NOT-MOVED.
Expected (RESULT, baseline): fee_rules_refused=4 (null 0); lag_fraction_error=0.5 ratio (mismatched intervals 2);
learners_not_restored=5 (controls 0); currency_label=10 (money units and placeholders reported; null: no issue);
lower_floor_page_missing=1; factory_reset_survivors=7; supply_on_without_plan=2 (auto 0); idle_reasons_missing=1;
card_partload_note=1.1 (derate 0: 1.002); box_step_rows=54; off_mode_displace=1; single_step_actuated=2 (15 min: 1);
fire_confirmations=1.0 (documented below 1); cop_floor=60; finish_menu_answers=4; hold_ceiling=30 (ceiling 40: 35);
preheat_tag=24 (calm flat 0; real_drop_tagged=0).
A sentence that is gone prints GONE <name> and RESULT <name>=0; no live finding has value 0.
Baseline: d8af6f3341834f62e33cd4fb592d1e2929ca4a17."""
import argparse, asyncio, contextlib, dataclasses, functools, io, json, logging, os, re, sys, time, types
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib  # thread pins and sys.path, before numpy
import numpy as np
from datetime import timedelta, timezone
from unittest.mock import patch

sys.path.append(str(__import__("pathlib").Path.home() / ".local/lib/python3.13/site-packages"))
import jinja2, yaml
import r12_d6_flow_claims as F
import r12_d6_coordinator_claims as C
from homeassistant.util import dt as dt_util
from homeassistant.helpers import issue_registry as ir
from heatpump_optimizer import (accuracy, boost, config_flow as cf, const as c, currency as cur, duty_switch,
    entry_config as ec, external_heat, grid_fee, heat_price, optimizer as opt, payload, pump_arbiter as pa,
    quick_setup as q, quiet_windows, cop_law, scenario_offer, room_source as rs, thermal_model as tm, dhw_approach, coordinator as co)

logging.disable(logging.CRITICAL)
PKG = lib.ROOT / "custom_components/heatpump_optimizer"
STR = json.loads((PKG / "strings.json").read_text())
STRF = "custom_components/heatpump_optimizer/strings.json"
CARD = "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"
CFG, HIW, HC = "docs/configuration.md", "docs/how-it-works.md", "docs/heat-curve.md"


class Gone(Exception):
    pass


def norm(s):
    return " ".join(s.split())


def say(file, *quotes):
    """Assert each quoted sentence is still in the file; return the file's text."""
    text = (lib.ROOT / file).read_text(encoding="utf-8")
    hay = norm(json.dumps(json.loads(text), ensure_ascii=False)) if file.endswith(".json") else norm(text)
    for quote in quotes:
        want = norm(json.dumps(quote, ensure_ascii=False)[1:-1]) if file.endswith(".json") else norm(quote)
        if want not in hay:
            raise Gone(f"{file}: sentence gone: {quote[:60]!r}")
    return text


@contextlib.contextmanager
def clock():
    saved = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(C.NOW)
    try:
        yield
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = saved


def seed(cfg=None, states=None, preset="minimal"):
    return C._seed_coordinator(preset, cfg or {}, states)


def record(hass):
    calls = []

    async def rec(domain, service, data=None, *a, **k):
        calls.append((domain, service, data or {}))
    hass.services.async_call = rec
    return calls


def note(msg):
    print("NOTE " + msg)


FINDINGS = {}


def finding(name, unit):
    def deco(fn):
        FINDINGS[name] = (unit, fn)
        return fn
    return deco


# Each function takes nothing and returns (value, perturbation) where perturbation() is a context manager.

# 1 ---------------------------------------------------------------------------
@finding("fee_rules_refused", "rule_texts")
def fee_rules():
    say(STRF, "One rule per line")
    say(CFG, "| Time-of-use fee rules | empty | one rule per line |")
    texts = [f"{a} = {r1}\n{b} = {r2}" for a in ("Mon-Fri", "Jan-Dec Thu")
             for b in ("06:00-22:00", "Sat", "Jan") for r1, r2 in (("0.25", "0.10"), ("0,25", "0,10"))]

    def refused(join):
        flow_n = price_n = 0
        for t in texts:
            t = t.replace("\n", join)
            r = F.submit_step("options", "grid_fees", {c.CONF_GRID_FEE_MODE: "rules", c.CONF_GRID_FEE_RULES: t})
            flow_n += bool(r["errors"])
            sched = grid_fee.GridFeeSchedule.from_config({c.CONF_GRID_FEE_MODE: "rules", c.CONF_GRID_FEE_RULES: t,
                                                          c.CONF_GRID_FEE_FIXED: 0.0})
            price_n += sched.current_fee(C.NOW) == 0.0
        return flow_n, price_n

    def measure():
        flow_n, price_n = refused("\n")
        note(f"fee_rules: {len(texts)} texts, refused by options page {flow_n}, priced 0 at 12:00 {price_n}; "
             f"'; ' joined null {refused('; ')}")
        return flow_n

    def parse(spec):
        if not spec:
            return []
        return [grid_fee._parse_rule(p.strip()) for line in re.split(r"[\n;]", str(spec))
                for p in re.split(r"(?<!\d),|,(?!\d)", line) if p.strip()]
    return measure, lambda: patch.object(grid_fee, "parse_rules", parse)


# 2 ---------------------------------------------------------------------------
@finding("lag_fraction_error", "delivered/documented_at_30min")
def lag():
    say(HC, "each interval, the effective displace moves a fraction `interval / time constant` of the remaining distance")
    current = [30]

    def measure():
        ratios = {}
        for iv in (15, 30, 60):
            with clock():
                hass, entry, coord = seed({"optimization_interval": iv, "ecl110_pid_time_constant_hours": 1.5,
                                           "ecl110_displace_set_topic": "x/set"})
                record(hass)
                current[0] = iv
                coord.adopt_action({"mode": "idle", "heat_pump_on": False, "displace_value": 12.0})
                asyncio.run(coord._update_current_state())
                got = coord._ctx._current_state.ecl110_effective_displace / 12.0
            ratios[iv] = got / min(iv / 60 / 1.5, 1.0)
        bad = sum(abs(v - 1) > 1e-3 for v in ratios.values())
        note(f"lag ratios {({k: round(v, 3) for k, v in ratios.items()})}, intervals mismatching {bad} (15 min is the null)")
        return round(ratios[30], 3)
    orig = tm.ThermalModel.update_ecl110_displace_state

    def fixed(self, state, cmd, dt_hours=0.25):
        return orig(self, state, cmd, current[0] / 60)
    return measure, lambda: patch.object(tm.ThermalModel, "update_ecl110_displace_state", fixed)


# 3 ---------------------------------------------------------------------------
@finding("learners_not_restored", "learned_quantities")
def learners():
    say(STRF, "Roll every learner back to the most recent weekly snapshot")

    def measure():
        with clock():
            hass, entry, coord = seed({"room_source_a_kind": "stove", "heat_curve_displace_entity": "number.x",
                                       "ecl110_displace_set_topic": "x/set", "wood_furnace_enabled": True})
            record(hass)

            def put(v):
                L = duty_switch.record_for(coord).learner
                L.directions["dhw_space"].k = 3.0 * v
                L.approach = dhw_approach.Approach(samples=(dhw_approach.Sample(10.0 * v, True, False),),
                                                   raised=(v == 2), short=v)
                slots = rs.states_for(coord)
                slots["a"] = dataclasses.replace(slots.get("a") or rs.SlotState(), coeff_kw_per_k=0.1 * v,
                                                 coeff_samples=10 * v, tau_h=2.0 * v, tau_samples=5 * v)
                coord._cop_baseline = {(5, False): [3.0 + v / 10, 7 * v]}
                coord._house_heat_loss_scale, coord._house_heat_loss_samples = 1.0 + 0.1 * v, 10 * v
                coord._solar_aperture = {"n": 5.0 * v, "mx": 1.0 * v, "my": 1.0 * v, "cov": 1.0 * v,
                                         "var": 1.0 * v, "scale": 1.0 + 0.1 * v}
                coord._curve_learner = co.CurveLearner.from_dict(
                    {**coord._curve_learner.as_dict(), "bias": -0.5 * v, "samples": 5 * v})
                d = coord._dhw_learner
                d.hourly_profile = d.normalize_profile([1.0] * 12 + [1.0 + v] * 12)

            def values():
                L = duty_switch.record_for(coord).learner
                st = rs.states_for(coord)["a"]
                return ({"duty_switch_direction": L.directions["dhw_space"].k, "dhw_approach": L.approach.stored(),
                         "room_surface_coeff": st.coeff_kw_per_k, "room_decay": st.tau_h,
                         "cop_baseline_measured": dict(coord._cop_baseline)},
                        {"loss_scale": coord._house_heat_loss_scale, "solar_aperture": dict(coord._solar_aperture),
                         "curve_bias": coord._curve_learner.as_dict()["bias"],
                         "dhw_profile": [round(float(x), 6) for x in coord._dhw_learner.hourly_profile]})

            async def nop(*a, **k):
                pass
            put(1)
            before = values()
            coord._snapshot_ring.take(C.NOW, coord._learner_snapshot_payloads(),
                                      {"temperature_bias": 0.0, "samples": 100}, True)
            put(2)
            drifted = values()
            coord.async_request_refresh = nop
            coord._snapshots_loaded = True
            assert asyncio.run(coord.async_restore_learned_snapshot()) is True
            after = values()
        kept = [[k for k in before[i] if before[i][k] != drifted[i][k] and after[i][k] == drifted[i][k]] for i in (0, 1)]
        assert all(before[i][k] != drifted[i][k] for i in (0, 1) for k in before[i]), "a quantity was not perturbed"
        note(f"not restored: {kept[0]}; controls not restored: {len(kept[1])} {kept[1]}")
        return len(kept[0])
    cls = co.HeatPumpOptimizerCoordinator
    take, apply = cls._learner_snapshot_payloads, cls._apply_learner_payloads

    def payloads(self):
        return {**take(self),
                "duty_switch": duty_switch.record_for(self).learner.stored_record(),
                "room_source": {k: rs._dump_learned(v) for k, v in rs.states_for(self).items()}}

    def restore(self, learners):
        apply(self, learners)
        duty_switch.record_for(self).learner = duty_switch.DutySwitchLearner.from_record(learners["duty_switch"])
        slots = rs.states_for(self)
        for k, rec in learners["room_source"].items():
            slots[k] = dataclasses.replace(slots[k], **rs._restore_learned(rec))
        self._cop_baseline = {cop_law.baseline_bucket(k): co._learned_pair(v)
                              for k, v in learners["thermal_learning"]["cop_baseline_measured"].items()}

    @contextlib.contextmanager
    def perturb():
        with patch.object(cls, "_learner_snapshot_payloads", payloads), patch.object(cls, "_apply_learner_payloads", restore):
            yield
    return measure, perturb


# 4 ---------------------------------------------------------------------------
@finding("currency_label", "money_labels_not_configured")
def currency():
    say(STRF, "The money fields in the options dialog are labelled {configured}")
    stored = {c.CONF_PRICE_ENTITY: "sensor.price", c.CONF_PRICE_SOURCE: c.PRICE_SOURCE_ENTITY,
              c.CONF_WOOD_FURNACE_ENABLED: True, c.CONF_HYBRID_SOURCE_ENABLED: True,
              c.CONF_SCENARIO_SAVINGS_ENABLED: True, c.CONF_PEAK_TARIFF_ENABLED: True, c.CONF_PV_ENABLED: True}

    def run(feed):
        states = {"sensor.price": {"state": "0.1", "attributes": {"unit_of_measurement": f"{feed}/kWh"}}}
        hass = F._make_hass(states)
        configured = cur.resolve_currency(hass)
        with patch.object(ir, "async_create_issue") as made:
            co._audit_price_units(hass, stored)
        raised = any(k.kwargs.get("translation_key") == "price_currency_mismatch" for k in made.call_args_list)
        labels = []
        for page in F.walk_menu_tree()["reachable_pages"]:
            r = F.inspect_step("options", page, stored=stored, states=states)
            for f in r["fields"]:
                m = re.match(r"([A-Z]{3})(/|$)", str((f["selector_config"] or {}).get("unit_of_measurement", "")))
                if m:
                    labels.append((page, f["key"], m.group(1)))
            if "currency" in r["description_placeholders"]:
                labels.append((page, "{currency}", r["description_placeholders"]["currency"]))
        return configured, raised, labels

    def measure():
        configured, raised, labels = run("EUR")
        wrong = [x for x in labels if x[2] != configured]
        null = run(configured)
        note(f"configured {configured}, issue raised {raised}, money labels {len(labels)}; null feed={configured}: "
             f"raised {null[1]}, labels not {configured} {sum(x[2] != configured for x in null[2])}")
        ph = sum(x[1] == "{currency}" for x in wrong)
        print(f"RESULT currency_label_money_units={len(wrong) - ph} labels")
        print(f"RESULT currency_label_placeholders={ph} labels")
        return len(wrong) if raised else 0

    def ha_currency(hass, *a, **k):
        return cur.resolve_currency(hass)

    @contextlib.contextmanager
    def perturb():
        with patch.object(cf, "figure_currency", ha_currency), patch.object(scenario_offer, "figure_currency", ha_currency):
            yield
    return measure, perturb


# 5 ---------------------------------------------------------------------------
@finding("lower_floor_page_missing", "zone_page_named_by_text_lacks_field")
def lower_floor():
    say(STRF, "under the zone options closes that loop")
    key = c.CONF_LOWER_FLOOR_TEMP_ENTITY
    zone = ("thermal_model_zones", "thermal_model")

    def measure():
        stored = {c.CONF_TWO_ZONE_MODE: c.TWO_ZONE_MODE_ON, "tibber_token": "x", "weather_entity": "weather.home"}
        pages = [p for p in F.walk_menu_tree()["reachable_pages"]
                 if any(f["key"] == key for f in F.inspect_step("options", p, stored=stored)["fields"])]
        lacking = [p for p in zone if p not in pages]
        note(f"lower-floor sensor field is on {pages}; zone pages lacking it {len(lacking)} of {len(zone)}")
        return int(not set(pages) & set(zone))
    row = next(r for r in cf._OPTION_FIELDS if r.key == key)
    return measure, lambda: patch.object(cf, "_OPTION_FIELDS", (*cf._OPTION_FIELDS, row._replace(step=zone[0], group=None)))


# 6 ---------------------------------------------------------------------------
@finding("factory_reset_survivors", "fields")
def factory():
    say(STRF, "Your sensors and other assigned entities, the zones and emitters, the hot water tank, valve and furnace layout, the price source and the main fuse are kept")
    named = {c.CONF_PRICE_SOURCE, c.CONF_TIBBER_TOKEN, c.CONF_TWO_ZONE_MODE, c.CONF_UPPER_EMITTER, c.CONF_LOWER_EMITTER,
             c.CONF_DHW_ENABLED, c.CONF_WOOD_FURNACE_ENABLED, c.CONF_DHW_WOOD_COIL_ENABLED, c.CONF_MIXING_VALVE_MODE,
             c.CONF_MIXING_VALVE_WRITE_TARGET_KIND, c.CONF_MAIN_FUSE_A, c.CONF_MAIN_FUSE_PHASES,
             c.CONF_HEAT_CURVE_TARGET_KIND, c.CONF_SPACE_SETPOINT_UNIT}  # the last two say what an assigned entity is
    extra = (c.CONF_ECL110_QOS, c.CONF_ECL110_RETAIN, c.CONF_ECL110_COMMAND_TOPIC, c.CONF_ECL110_STATE_TOPIC,
             c.CONF_ECL110_DISPLACE_SET_TOPIC, c.CONF_SOLAR_FORECAST_SOURCE, c.CONF_MODBUS_PREFILL_PREFIX)

    def measure():
        keys = {r.key: "X" for r in cf._OPTION_FIELDS if r.key}
        data, options = ec.factory_settings({}, keys, two_zone=False, dhw=True, wood=False)
        left = sorted(k for k in keys if (options.get(k) == "X" or data.get(k) == "X") and k not in named
                      and not k.endswith("_entity") and not ec.FACTORY_KEPT.get(k, "").startswith(("an entity", "entity")))
        note(f"survivors not named: {left}")
        return len(left)

    @contextlib.contextmanager
    def perturb():
        wiring = {k: v for k, v in ec._WIRING.items() if k not in extra}
        kept = {k: v for k, v in ec.FACTORY_KEPT.items() if k not in extra}
        with patch.object(ec, "_WIRING", wiring), patch.object(ec, "FACTORY_KEPT", kept):
            yield
    return measure, perturb


# 7 ---------------------------------------------------------------------------
@finding("supply_on_without_plan", "actuator_writes")
def supply_on():
    say("docs/dashboard-card.md", "Neither plan sensor has a plan, so the optimizer actuates nothing and the pump follows its own heating curve.")
    say(CARD, "The integration has no plan yet, so the pump runs on its own curve.")

    def writes(mode):
        with clock():
            hass, entry, coord = seed({c.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp"}, {"switch.hp": "off"})
            calls = record(hass)
            coord._mode = mode

            async def nosolve():
                return "no"
            coord.async_run_optimization = nosolve
            with contextlib.redirect_stdout(io.StringIO()):
                d = asyncio.run(coord._async_update_data())
        assert not d.get("space_plan") and not d.get("dhw_plan")
        return sum(d != "weather" for d, _, _ in calls)  # get_forecasts is a read

    def measure():
        got = {m: writes(m) for m in (c.MODE_BOOST, c.MODE_COMFORT, c.MODE_AUTO)}
        note(f"writes with both plans empty {got} (auto is the null)")
        return got[c.MODE_BOOST] + got[c.MODE_COMFORT]
    orig = boost.adopt_plan

    def adopt(coord, action):
        if action.get("mode") not in ("boost", "comfort"):
            orig(coord, action)
    return measure, lambda: patch.object(boost, "adopt_plan", adopt)


# 8 ---------------------------------------------------------------------------
@finding("idle_reasons_missing", "reasons")
def idle_reasons():
    text = norm(say("docs/dashboard-card.md", "When the plan publishes an exact reason for that step the heading says"))
    sentence = re.search(r"the list is that reason: (.*?)\. Otherwise", text)
    assert sentence, "list not found"
    phrases = {"idle_other_channel": r"other channel", "idle_fuse": r"fuse", "idle_silent_mode": r"silent",
               "idle_capacity": r"learned|capacity (envelope|limit)", "idle_solar": r"solar",
               "idle_dearer": r"expensive", "idle_coasting": r"coasting"}

    def codes(power, level, other=None, surplus=None, caps=None, prices=None):
        n = len(power)
        return opt.idle_codes(n, np.array(power), np.array(prices or [1.0] * n), np.array(level), np.array([17.0] * n),
                              surplus, other, caps, 0.05)

    def solved(extra):
        # a clamped pump (on/off, 4-5 kW), so a cap under 4 kW leaves no level to run at
        with clock(), contextlib.redirect_stdout(io.StringIO()):
            hass, entry, coord = seed({"heat_pump_min_power": 4.0, "heat_pump_max_power": 5.0, "compressor_modulation": "on_off", **extra},
                                      {"switch.q": "off"})
            coord._capacity_envelope = {i: [0.1, 200] for i in range(-20, 20)}

            async def go():
                await coord._update_current_state()
                await coord.async_run_optimization()
            asyncio.run(go())
            return set(coord._optimization_result.space_reasons)

    def measure():
        controls = {codes([0.0], [17, 17], caps=np.array([0.0]))[0], codes([0.0], [17, 17], other=np.array([2.0]))[0],
                    codes([0, 0, 1.0], [17] * 4, surplus=np.array([0, 1.0, 0]))[0],
                    codes([1, 0, 0], [17.0] * 4, prices=[1.0, 2.0, 0.5])[1], codes([0, 0], [20, 20, 17.0])[0]}
        silent = solved({"quiet_silent_windows": "00:00-24:00", "heat_pump_capacity_limited_entity": "switch.q",
                         "silent_mode_power_fraction": 0.6})
        capacity = solved({"capacity_curve_enabled": True})
        pub = {p for p in controls | silent | capacity if p in payload.IDLE_REASONS}
        missing = sorted(p for p in pub if not re.search(phrases[p], sentence.group(1)))
        note(f"silent-window solve published {sorted(silent)}; learned-capacity solve published {sorted(capacity)} "
             f"(idle_capacity {'reached' if 'idle_capacity' in capacity else 'NOT reached: the cap is floored at the pump minimum'})")
        note(f"controls (listed) {sorted(controls)}; published but missing from the sentence {missing}")
        return len(missing)
    orig = quiet_windows.tighten_caps
    # perturbation: production no longer publishes the two unlisted codes (their caps are labelled as the fuse's)
    return measure, lambda: patch.object(quiet_windows, "tighten_caps", lambda a, b, o, reason: orig(a, b, o, "idle_fuse"))


# 9 ---------------------------------------------------------------------------
@finding("card_partload_note", "published/stated_price")
def partload():
    say(CARD, "Electricity price ÷ planned COP at the start of the step, before part-load losses.")

    def ratio(derate):
        with clock(), contextlib.redirect_stdout(io.StringIO()):
            hass, entry, coord = seed({c.CONF_HEAT_PUMP_COP_PARTLOAD_DERATE: derate, c.CONF_HEAT_PUMP_MIN_POWER: 1,
                                       c.CONF_HEAT_PUMP_MAX_POWER: 5})

            async def go():
                await coord._update_current_state()
                await coord.async_run_optimization()
            asyncio.run(go())
            r = coord._optimization_result
            fc = coord._build_data_dict()["space_plan"]["forecast"]
        i = next(i for i in range(len(fc)) if r.power_schedule[i] > 1.5)
        return fc[i]["heat_price"] / (r.prices[i] / r.space_cop[i])

    def measure():
        v = ratio(0.3)
        note(f"derate 0 null ratio {ratio(0.0):.3f}")
        return round(v, 2)
    orig = heat_price.space_heat_cops
    return measure, lambda: patch.object(heat_price, "space_heat_cops",
                                         lambda res, params, factor: orig(res, params, lambda p, x: np.ones_like(x, dtype=float)))


# 11 --------------------------------------------------------------------------
def _labels(node, out):
    if isinstance(node, dict):
        for k, v in node.items():
            if k == "data" and isinstance(v, dict):
                for key, label in v.items():
                    out.setdefault(norm(str(label)).lower(), set()).add(key)
            _labels(v, out)
    return out


# doc row labels that differ from the form's own field label
ALIASES = {"Heated floor area": {c.CONF_HEATED_AREA}, "Heat pump max power": {c.CONF_HEAT_PUMP_MAX_POWER},
           "Heat pump min power": {c.CONF_HEAT_PUMP_MIN_POWER}, "House thermal mass": {c.CONF_HOUSE_THERMAL_MASS},
           "Heat loss coefficient": {c.CONF_HOUSE_HEAT_LOSS_COEFFICIENT}, "Slab floor thermal mass": {c.CONF_SLAB_THERMAL_MASS},
           "Slab-to-room heat transfer": {c.CONF_SLAB_HEAT_TRANSFER}}


@finding("box_step_rows", "doc_rows")
def box_steps():
    text = say(CFG)
    rows = []
    for line in text.splitlines():
        m = line.startswith("|") and re.search(r"([\d.]+) steps\b", line)
        if m:
            rows.append((line.split("|")[1].strip(), float(m.group(1))))
    labels = _labels(STR, {})
    box = [cf]

    def measure():
        mod = box[0]
        widgets = {}
        for r in mod._OPTION_FIELDS:
            w = r.widget
            if type(w).__name__ == "_ByHass":
                w = w.of(F._make_hass(), {})
            cfg = getattr(w, "config", None)
            if r.key and cfg and "mode" in cfg:
                widgets.setdefault(r.key, cfg)
        any_n = slider = unmatched = 0
        for label, step in rows:
            code = re.search(r"\(`(\w+)`\)", label)
            keys = {code.group(1)} if code else ALIASES.get(label) or labels.get(norm(label).lower(), set())
            cfgs = [widgets[k] for k in sorted(keys) if k in widgets]
            if not cfgs:
                unmatched += 1
            elif str(cfgs[0]["mode"]).lower().endswith("box") and cfgs[0]["step"] == "any":
                any_n += 1
            elif str(cfgs[0]["mode"]).lower().endswith("slider") and cfgs[0]["step"] == step:
                slider += 1
        note(f"{len(rows)} rows state 'N steps': box/any {any_n}, matching slider (control) {slider}, unmatched {unmatched}, "
             f"other {len(rows) - any_n - slider - unmatched}")
        return any_n

    @contextlib.contextmanager
    def perturb():
        src = (PKG / "config_flow.py").read_text()
        new = src.replace('"step": step if slider else "any",', '"step": step,')
        assert new != src
        mod = types.ModuleType(cf.__name__)
        mod.__package__, mod.__file__ = cf.__package__, cf.__file__
        with patch.dict(sys.modules, {cf.__name__: mod}):
            exec(compile(new, cf.__file__, "exec"), mod.__dict__)
            box[0] = mod
            try:
                yield
            finally:
                box[0] = cf
    return measure, perturb


# 12 --------------------------------------------------------------------------
@finding("off_mode_displace", "off_commands_not_minimum")
def off_displace():
    say(HC, "boost commands your maximum, off your minimum.")

    def fixed(mode):
        with clock():
            hass, entry, coord = seed({"ecl110_displace_set_topic": "x/set"})
            calls = record(hass)
            coord._mode = mode
            coord.adopt_action(coord._fixed_mode_action())
            asyncio.run(coord.async_publish_current_action("cycle"))
            return [d["payload"] for dom, s, d in calls if dom == "mqtt"], int(coord._ecl110_displace_max)

    def measure():
        with clock():
            hass, entry, coord = seed({"ecl110_displace_set_topic": "x/set"})
            calls = record(hass)
            coord.adopt_action({"mode": "heating", "heat_pump_on": True, "displace_value": 6.0})
            asyncio.run(coord.async_publish_current_action("cycle"))
            n = len(calls)
            asyncio.run(coord.async_set_mode(c.MODE_OFF, refresh=False))
            coord.adopt_action(coord._fixed_mode_action())
            asyncio.run(coord.async_publish_current_action("cycle"))
            sent = [d["payload"] for dom, s, d in calls[n:] if dom == "mqtt"]
            minimum = str(int(coord._ecl110_displace_min))
        note(f"MQTT payloads in Off {sent}, minimum {minimum}; controls {({m: fixed(m) for m in (c.MODE_BOOST, c.MODE_COMFORT)})}")
        return int(not sent or sent[-1] != minimum)
    cls = co.HeatPumpOptimizerCoordinator
    orig = cls.async_publish_current_action

    async def publish(self, reason="optimizer", *, boundary=False):
        if self._mode == c.MODE_OFF:
            await self.async_publish_ecl110_command(self._current_action["displace_value"], False, reason)
        else:
            await orig(self, reason, boundary=boundary)
    return measure, lambda: patch.object(cls, "async_publish_current_action", publish)


# 13 --------------------------------------------------------------------------
@finding("single_step_actuated", "steps_written_per_solve")
def single_step():
    say(HIW, "Only the first step is ever acted on")

    def per_solve(interval, solves=4):
        with clock(), contextlib.redirect_stdout(io.StringIO()):
            hass, entry, coord = seed({"ecl110_displace_set_topic": "x/set", "heat_pump_switch_entity": "switch.hp",
                                       "optimization_interval": interval}, {"switch.hp": "off"})
            calls = record(hass)
            out = []

            async def go():
                for i in range(solves):
                    start = C.NOW + timedelta(minutes=interval * i)
                    dt_util.freeze(start)
                    n = len(calls)
                    await coord._update_current_state()
                    await coord.async_run_optimization()
                    await coord._actuate_plan()
                    held, steps = pa.state_for(coord), {0} if len(calls) > n else set()
                    for k in range(1, interval // 15):
                        dt_util.freeze(start + timedelta(minutes=15 * k))
                        n = len(calls)
                        await pa.supply_tick(held, held.wiring, dt_util.now())
                        if len(calls) > n:
                            steps.add(k)
                    out.append(sorted(steps))
            asyncio.run(go())
        return out

    def measure():
        got, null = per_solve(c.DEFAULT_OPTIMIZATION_INTERVAL), per_solve(15)
        note(f"plan steps written after each solve: interval {c.DEFAULT_OPTIMIZATION_INTERVAL} min {got}; null 15 min {null}")
        return max(len(x) for x in got)

    async def nothing(*a, **k):
        pass
    return measure, lambda: patch.object(pa, "supply_tick", nothing)


# 14 --------------------------------------------------------------------------
@finding("fire_confirmations", "release_over_activate_samples")
def fire():
    say(HIW, "So activation needs several consecutive confirmations, release is quicker")

    def measure():
        d = external_heat.ExternalHeatDetector(external_heat.ExternalHeatConfig(enabled=True))
        t, temp, on, off = C.NOW, 40.0, 0, 0

        def obs():
            return external_heat.ExternalHeatObservation(now=t, dhw_temp=temp, buffer_temp=None,
                                                         commanded_power_kw=0.0, measured_power_kw=0.0)
        d.update(obs())
        while not d.state.active and on < 50:
            t += timedelta(minutes=30)
            temp += 3.0
            d.update(obs())
            on += 1
        while d.state.active and off < 50:
            t += timedelta(minutes=30)
            d.update(obs())
            off += 1
        note(f"samples to activate {on}, to release {off} (the sentence states a ratio below 1)")
        return off / on
    orig = external_heat.ExternalHeatConfig
    return measure, lambda: patch.object(external_heat, "ExternalHeatConfig", functools.partial(orig, release_samples=1))


# 15 --------------------------------------------------------------------------
@finding("cop_floor", "percent_of_configured_minimum")
def cop_floor():
    text = norm(say(HIW, "the draw and the plan's ask must both reach"))
    stated = int(re.search(r"must both reach (\d+) % of the configured minimum", text).group(1))
    from heatpump_optimizer import draw_range

    def lowest(window):
        p = tm.ThermalParameters(min_electrical_power=2.0, max_electrical_power=6.0)
        for i in range(1, 250):
            if accuracy.MeasuredCop.judge_floor(2.0, i / 100, p, window) != "duty_floor":
                return i / 100 / 2.0 * 100

    def measure():
        d = draw_range.DrawRange()
        for i in range(60):
            d.observe(1.2 + 0.001 * i, 2.0, 2.0, 6.0)
        got, none = lowest(d), lowest(None)
        note(f"stated {stated} %; lowest accepted draw: full window {got:.0f} %, no window {none:.0f} %")
        return round(got)
    return measure, lambda: patch.object(accuracy, "power_floor_kw", lambda rng, params: params.flow_lift_power_floor_kw)


# 16 --------------------------------------------------------------------------
@finding("finish_menu_answers", "menu_options")
def finish_menu():
    say("docs/setup.md", "each of the three answers still ends with a working entry")
    cls = cf.HeatPumpOptimizerConfigFlow

    def measure():
        flow, _ = F._make_flow("config")
        got = list(asyncio.run(flow.async_step_finish_setup(None))["menu_options"])
        note(f"stated 3; live finish menu {got}")
        return len(got)
    orig = cls.async_step_finish_setup

    async def three(self, user_input=None):
        r = await orig(self, user_input)
        r["menu_options"] = dict(list(r["menu_options"].items())[:3]) if isinstance(r["menu_options"], dict) else r["menu_options"][:3]
        return r
    return measure, lambda: patch.object(cls, "async_step_finish_setup", three)


# 18 --------------------------------------------------------------------------
@finding("hold_ceiling", "degC_written_under_30_ceiling")
def hold_ceiling():
    text = norm(say(CFG, "The curve is never written above the heating ceiling; the bare 35 °C is, if you set the ceiling below it."))
    stated = int(re.search(r"the bare (\d+) °C is", text).group(1))
    import plants as P
    from heatpump_optimizer.entry_config import EntryConfig

    def written(ceiling):
        co_ = P._PaCoord(P._PA_TUYA, "s")
        co_._config = EntryConfig.from_mapping({**dict(co_._config.raw), "flow_heat_c": ceiling})
        co_._thermal_model = tm.ThermalModel(tm.ThermalParameters())
        co_.stale = True
        co_.hass.states.get("number.water_set").state = "50"
        P._pa_run(co_, 1)
        got = [d.get("value") for _, _, d in co_.hass.services.calls if d["entity_id"] == "number.water_set"]
        return got[-1]

    def measure():
        got = written(30.0)
        note(f"stated {stated} written above a 30 ceiling; delivered {got}; null ceiling 40: {written(40.0)}")
        return got
    return measure, lambda: patch.object(tm.ThermalModel, "curve_flow_temp", lambda self, t: None)


# 19 --------------------------------------------------------------------------
@finding("preheat_tag", "steps_tagged_flat_temp_wind")
def preheat():
    say(STRF, "Pre-heating before colder weather")

    def tagged(temp, wind):
        with clock(), contextlib.redirect_stdout(io.StringIO()):
            hass, entry, coord = seed()
            coord._prices = [{"total": 1.0, "starts_at": (C.NOW + timedelta(hours=i)).isoformat(), "level": "NORMAL"} for i in range(48)]
            hass.states.set("sensor.indoor", C.FakeState("19.5"))
            hass.states.set("sensor.outdoor", C.FakeState(str(temp(0))))
            coord._weather_forecast = [{"datetime": (C.NOW + timedelta(hours=i)).isoformat(), "temperature": temp(i),
                                        "wind_speed": wind(i), "precipitation": 0.0, "humidity": 85.0} for i in range(48)]

            async def go():
                await coord._update_current_state()
                await coord.async_run_optimization()
            asyncio.run(go())
            return [i for i, r in enumerate(coord._optimization_result.space_reasons) if r == "preheat_weather"]

    def measure():
        windy = tagged(lambda i: -20.0, lambda i: 12.0 if 6 <= i < 12 else 0.0)
        drop = tagged(lambda i: 2.0 if i < 12 else -20.0, lambda i: 0.0)
        calm = tagged(lambda i: -20.0, lambda i: 0.0)
        note(f"flat -20, wind burst in steps 24-47: tagged steps {windy}; null calm flat: {len(calm)}")
        print(f"RESULT real_drop_tagged={len(drop)} steps")
        return len(windy)

    @contextlib.contextmanager
    def perturb():
        # the solve runs in a worker process: run it in this one so the in-memory change reaches it
        with patch.object(co, "_run_in_process", lambda fn, args, cancelled=None: fn(*args)), \
                patch.object(opt, "_weather_loss_factors", lambda model, wind, rain, n: np.ones(n)):
            yield
    return measure, perturb


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="+", choices=list(FINDINGS))
    ap.add_argument("--perturb", action="store_true")
    a = ap.parse_args()
    os.chdir(lib.ROOT)
    c0, t0 = time.process_time(), time.thread_time()
    broken = 0
    for name, (unit, build) in FINDINGS.items():
        if a.only and name not in a.only:
            continue
        try:
            measure, perturb = build()
            base = measure()
            print(f"RESULT {name}={base} {unit}", flush=True)
            if a.perturb:
                with perturb():
                    moved = measure()
                print(f"PERTURB {name}: {base} -> {moved} {'OK' if moved != base else 'NOT-MOVED'}", flush=True)
        except Gone as e:
            print(f"NOTE {e}\nGONE {name}\nRESULT {name}=0 {unit}")
        except Exception as e:  # noqa: BLE001
            broken += 1
            print(f"ERROR {name} {type(e).__name__}: {e}"[:300], flush=True)
    swp = sum(int(l.split()[1]) for l in open("/proc/vmstat") if l.startswith("pswpin"))
    print(f"RESULT thread_factor={(time.process_time() - c0) / max(time.thread_time() - t0, 1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins={swp}")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())

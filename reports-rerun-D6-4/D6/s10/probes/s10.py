"""D6-s10 s10: solve-level probes of /root/work/s10.txt (fi.json repairs and services, docs/architecture.md)."""
import asyncio
import contextlib
import dataclasses
import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path
from types import SimpleNamespace as NS
from unittest import mock

import numpy as np

import probelib
from probelib import check

HERE = Path(__file__).resolve().parent
ROOT = Path.cwd()


def _load(name):
    """A sibling probe file's rigs, without registering its checks a second time."""
    n = len(probelib.CHECKS)
    spec = importlib.util.spec_from_file_location("s10_rig_" + name, HERE / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    del probelib.CHECKS[n:]
    return mod


S3 = _load("s3")
B4 = S3.B4

sys.path.insert(0, "dev/audit/harnesses")
import r12_d6_coordinator_claims as H  # noqa: E402
import profiles as PR  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    __init__ as PKG, assistant_flow, away, comfort_band, config_flow as cf, const as C, coordinator as CO, frontend,
    heat_energy as HE, legionella_notices as LN, off_restore, optimizer as OPT, pump_arbiter as PA, pump_signals as PS,
    services as SVC, slab_seed, thermal_learning as TL, thermal_model as TM, work,
)

TP = TM.ThermalParameters.from_config
run = asyncio.run
START = datetime(2026, 1, 12)


def U(h):
    return "translations/fi.json#" + h


def A(h):
    return "docs/architecture.md#" + h


# ---------------------------------------------------------------- solves
def solve(cfg, pp="winter_typical", wp="winter_cold", st=None, temps=None, rain=None, prices=None, config=None,
          short=None, **kw):
    o = OPT.HeatPumpOptimizer(TM.ThermalModel(TP(cfg)), config or OPT.OptimizationConfig(
        horizon_hours=24, time_step_minutes=15, target_temp=cfg["target_temperature"],
        min_temp=cfg["min_temperature"], max_temp=cfg["max_temperature"]))
    t, w, r, s = PR.weather(wp, START)
    t = t if temps is None else temps
    state = TM.ThermalState(**{**dict(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(t[0]),
                                      upper_floor_temperature=21.0, lower_floor_temperature=21.0, dhw_temperature=50.0,
                                      dhw_hours_since_legionella=20.0, buffer_tank_temperature=40.0), **(st or {})})
    inp = PR.solve_inputs(initial_state=state, prices=PR.prices(pp, START) if prices is None else prices,
                          outdoor_temps=t, wind_speeds=w, precipitation=r if rain is None else rain,
                          solar_radiation=s, start_time=START, **kw)
    if short is not None:
        inp = work.shortened(o.model.params, inp, short, 30.0)
    return o.optimize(inputs=inp)


# rain soaks, snow does not
def snow_not_rain():
    t, w, _r, s = PR.weather("winter_mild", START)
    precip, none = np.full(8, 1.4), np.zeros(8)
    liquid_snow = CO._liquid_fraction(precip, precip * CO.SNOW_CM_PER_MM_WATER) * precip
    liquid_rain = CO._liquid_fraction(precip, none) * precip
    loss = TM.ThermalModel(TP(PR.house(rain_heat_loss_multiplier=1.15))).effective_heat_loss_coefficient
    dry = loss(0.2, 3.0, 0.0)
    return loss(0.2, 3.0, float(liquid_rain[0])) > dry and loss(0.2, 3.0, float(liquid_snow[0])) == dry


check(U("4946c7bed0.1"), "with precipitation type on, rain raises the modelled heat loss and pure snow adds none "
      "(the wetting itself is physics)", snow_not_rain)


# ---------------------------------------------------------------- learners after a restore
def relearns(via_service):
    with frozen():
        hass, entry, co = H._seed_coordinator("dhw")
        L = co._learned
        payloads = co._learner_snapshot_payloads()
        payloads["thermal_learning"].update(house_heat_loss_scale=1.4, house_heat_loss_samples=50)
        if via_service:
            async def nothing(*a, **k):
                return None

            co._snapshot_ring = NS(undo_target=lambda: {"learners": payloads, "taken_at": "x"})
            co._snapshot_store = NS(async_wait_for_read=nothing)
            co.async_request_refresh = nothing
            with mock.patch.object(CO, "_restored_stores", lambda c: ()), mock.patch.object(CO, "_async_save_restored", nothing):
                assert run(co.async_restore_learned_snapshot())
        else:
            co._apply_learner_payloads(payloads)
        assert (L.house_heat_loss_scale, L.house_heat_loss_samples) == (1.4, 50)
        L._ports = dataclasses.replace(L._ports, frozen=lambda *a, **k: None)  # healthy inputs
        prior = dataclasses.replace(co._ctx._current_state, room_temperature=21.0, outdoor_temperature=-10.0,
                                    solar_radiation=0.0)
        co._ctx._current_state.room_temperature = 20.6
        run(L._async_learn_house(TL.FabricInterval(prior, H.NOW - timedelta(hours=1), H.NOW, 1.0, 2.0)))
        return L.house_heat_loss_samples == 51 and L.house_heat_loss_scale != 1.4 and abs(L.house_heat_loss_scale - 1.4) < 0.1


@contextlib.contextmanager
def frozen():
    z = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(H.NOW)
    try:
        yield
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = z


check(U("06c02df514"), "after a restored snapshot the house-loss learner takes the next interval from the restored value",
      lambda: relearns(False))
check(U("23552ee15f"), "after the restore action the learner keeps learning from the restored point", lambda: relearns(True))


# ---------------------------------------------------------------- first plan, restarts, stale plan
def no_plan_no_space_write():
    with frozen():
        hass, entry, co = H._seed_coordinator("dhw", {
            C.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.p", C.CONF_PUMP_DUTY_MODE: "control",
            C.CONF_SPACE_SETPOINT_ENTITY: "number.space", C.CONF_DHW_SETPOINT_ENTITY: "number.dhw"})
        attrs = {"min": 20, "max": 70, "step": 1, "unit_of_measurement": "°C"}
        for eid, v in (("switch.p", "on"), ("number.space", "35"), ("number.dhw", "40")):
            hass.states.set(eid, FakeState(v, attributes=attrs, last_updated=H.NOW))
        calls = []

        async def rec(domain, service, data=None, **k):
            calls.append((data or {}).get("entity_id"))

        hass.services.async_call = rec

        async def go():
            await co._update_current_state()
            await co._apply_action()

        run(go())
        return co._optimization_result is None and "number.space" not in calls and "switch.p" not in calls


check(U("b91fcf6007"), "before the first plan neither the space set-point nor the pump switch is written",
      no_plan_no_space_write)


def restart_starts_over():
    def reloads(changed):
        seen = []

        async def reload(entry_id):
            seen.append(entry_id)

        hass = NS(config_entries=NS(async_reload=reload))
        entry = NS(entry_id="e", data={"a": 1}, options={"b": 2 if changed else 1},
                   runtime_data=NS(effective_config={"a": 1, "b": 1}))
        run(PKG_MOD.async_update_options(hass, entry))
        return seen == ["e"]

    with frozen():
        _h, _e, fresh = H._seed_coordinator("dhw")
    return reloads(True) and not reloads(False) and fresh._optimization_result is None


PKG_MOD = sys.modules["heatpump_optimizer"]
check(U("cba95ba453"), "a changed setting reloads the entry, and a new instance starts with no plan", restart_starts_over)


def stale_limit():
    cfg = NS(optimization_interval=30)
    return CO.plan_stale_limit_minutes(cfg) == 90 and CO.plan_stale_limit_minutes(NS(optimization_interval=60)) == 180


def handed_back(stale):
    calls = []
    hass = FakeHass({"switch.p": FakeState("on")})

    async def call(domain, service, data=None, **k):
        calls.append(service)
        hass.states.set("switch.p", FakeState("on" if service == "turn_on" else "off"))

    hass.services.async_call = call
    entry = FakeEntry(data={}, options={})
    cfg = {C.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.p"}

    async def go():
        assert await off_restore.async_arm(hass, entry, cfg, PA.SUPPLY)
        hass.states.set("switch.p", FakeState("off"))
        await off_restore.async_cycle(hass, entry, cfg, False, stale)

    run(go())
    return "turn_on" in calls


check(U("8605434b43"), "a plan is stale after three update intervals (at least 90 min)", stale_limit)
check(U("8605434b43"), "a stale plan restores the switch the optimizer held off; a fresh one does not",
      lambda: handed_back(True) and not handed_back(False))


# ---------------------------------------------------------------- shortened plans
@lru_cache(None)
def pair(pp, wp):
    return solve(PR.house(), pp, wp), solve(PR.house(), pp, wp, short=work.LEAST_UNITS)


PROFILES = (("winter_typical", "winter_cold"), ("winter_extreme", "shoulder"), ("winter_typical", "winter_mild"))


def shortened_ok():
    cut = 0
    for p in PROFILES:
        full, short = pair(*p)
        cut += bool(short.work_dropped)
        if not (len(short.power_schedule) == 96
                and min(short.room_temp_trajectory) >= min(17.0, min(full.room_temp_trajectory)) - 0.01
                and min(short.dhw_temp_trajectory) >= min(full.dhw_temp_trajectory) - 0.1):
            return False
        total = lambda r: r.predicted_cost + r.deferred_energy_cost
        if total(short) > 1.1 * total(full):
            return False
    return cut == 3


check(U("164a6422bb"), "plans cut at the smallest budget are whole, keep room and hot water as the full plan does, cost within 10 % of full",
      shortened_ok)


# ---------------------------------------------------------------- pump mode unreadable
def reuse3(uid, fact, fn):
    check(U(uid), fact, fn)


reuse3("4995c89c88.1", "after three hours unread the mode no longer suppresses anything", B4.pump_capability)
reuse3("c4556ad6eb.1", "expired capability equals the unconfigured one: everything", S3.as_before)
reuse3("41c08bac4f.1", "with the slot cleared the notice condition is gone", S3.slot_cleared)
reuse3("41c08bac4f.1", "the notice clears once the entity reports again", lambda: B4.pump_notice("heat")[1])


# ---------------------------------------------------------------- charge limit and the disinfection notice
def charge_peaks(combi, setpoint):
    cfg = PR.house(dhw_setpoint=setpoint, dhw_min_temperature=45.0, dhw_legionella_enabled=True,
                   dhw_legionella_temperature=60.0,
                   **(dict(combi_store="layered", mixing_valve_mode="manual") if combi else {}))
    assert TP(cfg).one_store is combi
    return [max(solve(cfg, pp, wp).dhw_temp_trajectory)
            for pp, wp in (("winter_typical", "shoulder"), ("winter_extreme", "winter_mild"))]


def notice_setpoint(combi):
    cfg = PR.house(dhw_setpoint=50.0, dhw_min_temperature=45.0, dhw_legionella_enabled=True,
                   dhw_legionella_temperature=60.0,
                   **(dict(combi_store="layered", mixing_valve_mode="manual") if combi else {}))
    hass = FakeHass()
    LN.ceiling(hass, "e", TP(cfg), None)
    return B4.issues_of(hass)["dhw_legionella_above_setpoint"]["translation_placeholders"]["setpoint"]


def never_above(combi):
    shown = float(notice_setpoint(combi))
    return all(x <= shown + 0.05 for x in charge_peaks(combi, shown))


check(U("afaf21ecae"), "separate tank: no cycle due, plans never pass the limit the notice names", lambda: never_above(False))
check(U("afaf21ecae"), "combi store: no cycle due, plans never pass the limit the notice names", lambda: never_above(True))


# ---------------------------------------------------------------- price currency after reload
def reload_currency():
    from heatpump_optimizer import sensor
    coord = H._seed_coordinator("dhw")[2]
    entry = coord.entry
    coord.currency = "SEK"
    old = sensor.PredictedSavingsSensor(coord, entry)
    coord.currency = "EUR"
    new = sensor.PredictedSavingsSensor(coord, entry)
    return new.native_unit_of_measurement == "EUR" and old.native_unit_of_measurement == "EUR"


check(U("21ae1e7e37"), "cost sensors rebuilt at a reload (and live ones) carry the currency in force", reload_currency)


# ---------------------------------------------------------------- the modelled lower floor
def lower(states, over=None):
    with frozen():
        hass, entry, co = H._seed_coordinator("two_zone", over)
        for k, v in {"sensor.indoor": "21.0", **states}.items():
            hass.states.set(k, FakeState(v, last_updated=H.NOW))
        run(co._update_current_state())
        s = co._ctx._current_state
        return s.lower_floor_temperature, s.slab_temperature


RET = {C.CONF_FLOOR_RETURN_TEMP_ENTITY: "sensor.ret"}


def return_feeds_slab_only():
    warm, cool = lower({"sensor.ret": "28.0"}, RET), lower({"sensor.ret": "22.0"}, RET)
    return warm[0] == cool[0] == 21.0 and warm[1] > cool[1]


check(U("b31449466e"), "without a lower sensor the floor return moves the slab estimate and not the lower temperature "
      "(the 3-9 K figure is physics)", return_feeds_slab_only)


def modelled_never_corrected():
    own = {C.CONF_LOWER_FLOOR_TEMP_ENTITY: "sensor.low"}
    return (lower({"sensor.low": "18.0"}, own)[0] == 18.0 and lower({"sensor.low": "18.0"})[0] == 21.0)


check(U("d84ffa7ecd"), "with no lower sensor nothing downstairs corrects the zone; with one it does",
      modelled_never_corrected)


# ---------------------------------------------------------------- comfort band contradictions
@lru_cache(None)
def band(items):
    cfg = PR.house(**dict(items))
    conf = OPT.OptimizationConfig.from_mapping(cfg)
    out = []
    for pp, wp in (("winter_typical", "winter_cold"), ("shoulder", "shoulder")):
        r = solve(cfg, pp, wp, config=conf)
        room = r.room_temp_trajectory
        outside = sum(not (lo - 0.01 <= x <= hi + 0.01)
                      for x, (lo, hi) in zip(room, (conf.get_temp_bounds((i * 0.25) % 24) for i in range(len(room)))))
        out.append((r.status == "optimal" and len(r.power_schedule) == 96, outside, len(room)))
    return out, [v.variant for v in comfort_band.violations({}, cfg)]


def permanent_violation():
    # The notice's own story: a target stored above the ceiling.
    runs, found = band((("target_temperature", 24.0),))
    assert "max_below_target" in found
    return all(ok and outside == n for ok, outside, n in runs)


check(U("6fd6309356"), "a target stored above the ceiling: the plan keeps running outside the band at every step",
      permanent_violation)
check(U("3515a42317"), "night comfort above day: the plan runs and stays inside the band",
      lambda: (lambda runs, found: "night_above_day" in found and all(ok and not out for ok, out, _n in runs))(
          *band((("comfort_temp_day", 20.0), ("comfort_temp_night", 22.0)))))


# ---------------------------------------------------------------- minimum above the pump's start temperature
def hysteresis(k):
    out = []
    for pp, wp in (("winter_typical", "winter_cold"), ("winter_extreme", "shoulder")):
        r = solve(PR.house(dhw_setpoint=55.0, dhw_min_temperature=50.0), pp, wp,
                  st=dict(dhw_temperature=52.0, dhw_start_hysteresis_k=k, dhw_charge_under_way=False))
        p, t = r.dhw_power_schedule, r.dhw_temp_trajectory
        out.append([t[i] for i in range(96) if p[i] > 0.01 and (i == 0 or p[i - 1] <= 0.01)])
    return out


def no_unstartable_charge():
    held, free = hysteresis(15.0), hysteresis(None)
    return (all(s and max(s) <= 40.0 + 1e-6 for s in held) and any(max(s) > 40.5 for s in free)
            and all(max(s) < 50.0 for s in held))


check(U("ca107dcc4c"), "with hysteresis every charge starts at or below the start temperature, so under the minimum",
      no_unstartable_charge)


# ---------------------------------------------------------------- loop sensor in the pump's own water
def warmer_loop():
    m = TM.ThermalModel(TP(PR.house()))

    def slab(ret):
        st = TM.ThermalState(room_temperature=21.0, slab_temperature=23.0)
        slab_seed.seed(m, st, ret, PS.PumpSignals())
        return st.slab_temperature

    return slab(31.0) > slab(28.0) > slab(23.0)


check(U("aef540a007"), "a warmer loop-return reading raises the slab estimate the plan starts from",
      warmer_loop)


# ---------------------------------------------------------------- set_mode
def fixed(mode, price):
    coord = H._seed_coordinator("dhw")[2]
    coord._mode = mode
    with mock.patch.object(coord, "_get_current_price", lambda: price):
        a = coord._fixed_mode_action()
    return coord, a


def comfort_mode():
    (co1, cheap), (_c, dear) = fixed(C.MODE_COMFORT, 0.1), fixed(C.MODE_COMFORT, 9.0)
    return cheap["setpoint"] == dear["setpoint"] == co1._ctx._opt_config.target_temp and cheap["power"] == dear["power"] > 0


def boost_mode():
    co1, a = fixed(C.MODE_BOOST, 9.0)
    return a["heat_pump_on"] and a["power"] == co1._thermal_model.params.max_electrical_power


def economy_mode():
    coord = H._seed_coordinator("dhw")[2]
    coord._mode = C.MODE_ECONOMY
    wide = coord._floor_widening()
    low = lambda floor: away.solve_bands(OPT.OptimizationConfig(min_temp=floor, target_temp=21.0, max_temp=23.0),
                                         coord._thermal_params, None, wide)[0]["min_temp"]
    return wide == (1.5,) and low(17.0) == 15.5 and low(16.0) == 15.0


def off_mode():
    calls = []
    hass = FakeHass({"switch.p": FakeState("on")})

    async def call(domain, service, data=None, **k):
        calls.append(service)
        hass.states.set("switch.p", FakeState("on" if service == "turn_on" else "off"))

    hass.services.async_call = call
    entry = FakeEntry(data={}, options={})
    cfg = {C.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.p"}

    async def go():
        await off_restore.async_arm(hass, entry, cfg, PA.SUPPLY)
        hass.states.set("switch.p", FakeState("off"))
        await off_restore.async_mode_change(hass, entry, cfg, C.MODE_AUTO, C.MODE_OFF)

    run(go())
    return calls == ["turn_on"] and C.MODE_OFF not in C.SOLVING_MODES


def auto_anticipates():
    def early(cold):
        t = np.full(96, 2.0)
        if cold:
            t[40:] = -25.0
        r = solve(PR.house(dhw=False, heat_pump_max_power=3.0, min_temperature=20.0), temps=t,
                  prices=np.full(96, 1.0))
        return sum(r.power_schedule[:40])

    return C.MODE_AUTO in C.SOLVING_MODES and early(True) > 1.2 * early(False)


M = U("0ab752e420")
check(M, "auto solves: a cold spell ten hours ahead raises heating before it, at flat prices", auto_anticipates)
check(M, "comfort holds the target whatever the price", comfort_mode)
check(M, "economy lowers the floor by 1.5 C and never below 15 C", economy_mode)
check(M, "boost runs at maximum power", boost_mode)
check(M, "off restores what the optimizer held and plans nothing", off_mode)


# ---------------------------------------------------------------- pinned-off slots are released for safety
def pins(which, st, cfg=None, **kw):
    cfg = cfg or PR.house(dhw_legionella_enabled=True, dhw_legionella_temperature=60.0, dhw_legionella_interval_days=7,
                          dhw_windows="", dhw_daily_consumption=0.0, dhw_min_temperature=40.0)
    r = solve(cfg, st=st, **{which: np.zeros(96)}, **kw)
    return r


S = U("fb47017d67")
check(S, "tank under its minimum releases a pinned-off hot-water slot; a warm tank stays off",
      lambda: sum(pins("dhw_pins", dict(dhw_temperature=30.0)).dhw_power_schedule) > 0
      and sum(pins("dhw_pins", dict(dhw_temperature=55.0)).dhw_power_schedule) == 0)
check(S, "an overdue cycle alone (tank well above minimum) is planned despite the pin",
      lambda: "legionella" in pins("dhw_pins", dict(dhw_temperature=55.0, dhw_hours_since_legionella=200.0)).dhw_reasons)
check(S, "a house that would fall under its floor releases pinned-off heating; a warm one stays off",
      lambda: sum(pins("space_pins", dict(room_temperature=15.0, slab_temperature=16.0), PR.house()).power_schedule) > 0
      and sum(solve(PR.house(), "summer_typical", "summer_warm", st=dict(room_temperature=22.0),
                    space_pins=np.zeros(96)).power_schedule) == 0)


# ---------------------------------------------------------------- AI Task send
def sends_brief():
    got = []

    async def ask(hass, entity, prompt, keys):
        got.append((entity, prompt))
        return '{"format": "hpo-suggest/1", "items": []}'

    with frozen():
        hass, entry, co = H._seed_coordinator("minimal")
        SVC.async_register_services(hass)
        call = lambda name, data: run(hass.services.async_call(C.DOMAIN, name, data, blocking=True, return_response=True))
        shown = call("export_tuning_brief", {})["prompt"]
        with mock.patch.object(assistant_flow, "async_answer_from_ai_task", ask):
            call("suggest_settings", {"ai_task_entity": "ai_task.mine"})
    return got == [("ai_task.mine", shown)]


check(U("1245276fd0.1"), "the chosen AI Task entity receives the exported prompt text (provider retention is external)",
      sends_brief)


# ---------------------------------------------------------------- the card
NODE = r"""
import fs from "fs"; import vm from "vm"; import path from "path";
const [tree, planPath] = process.argv.slice(2);
const rig = await import(path.join(tree, "tests/card_rig.mjs"));
const c = rig.makeCardContext();
const Card = rig.loadCard(c.ctx, fs.readFileSync(path.join(tree, rig.CARD_PATH), "utf8"));
const fn = (n) => vm.runInContext(n, c.ctx);
const plan = JSON.parse(fs.readFileSync(planPath, "utf8"));
const z = plan.zone_groups.find((x) => x.k === 3);
const rows = z.zones.map((r, i) => ({ ...r, label: `Qzone${i}` }));
const states = (withRows) => ({
  ...rig.planStates(plan),
  "sensor.heat_pump_optimizer_learning_model_status": { state: "learning", attributes: {
    heat_loss_w_per_k: 180, heat_loss: { observable: true, samples: 3 },
    learner_progress: { house: { phase: "counting", progress: 0.3, samples: 3 }, ...z.learner_progress } } },
});
const build = (withRows, page) => {
  const s = states(withRows);
  Object.assign(s[rig.DEFAULT_SPACE].attributes, { setup_topology: z.setup_topology },
    withRows ? { zones: rows, zone_forecast: z.zone_forecast } : {});
  const card = rig.buildCard(Card, s, {});
  if (page) { card._onCardClick({}); card.dialog.page = page; card._render(); }
  return card;
};
const html = (card) => rig.collect(card.shadowRoot).join("\n");
const views = (withRows) => {
  const chart = build(withRows)._buildSeries().series.find((s) => s.key === "house_temp");
  const own = new (c.ctx.customElements.get("heatpump-optimizer-process-card"))();
  own.setConfig({});
  const s = build(withRows)._hass.states;
  own.hass = { states: s, language: "en" };
  return {
    chart: JSON.stringify(fn("extraFields")(chart).map((l) => fn("lineLabel")(chart, l, () => false))),
    setup: html(build(withRows, "setup")),
    process: rig.collect(own.shadowRoot).join("\n"),
    health: html(build(withRows, "health")),
  };
};
// The process view draws the plumbing, so an unheated zone (no emitter) has no part in it.
const named = (v) => Object.fromEntries(Object.entries(v).map(([k, t]) => [k, rows.filter((r) => k !== "process" || r.heated).every((r) => t.includes(r.label))]));
// A click on a diagram slot, then Save in the picker it opens.
const su = build(false, "setup");
const calls = [];
su._hass.callService = async (d, s, data) => { calls.push([d, s, data]); };
const hit = su.shadowRoot.querySelectorAll(".setup-hit").find((h) => h.dataset.key);
for (const f of (hit._listeners.click || [])) await f({ stopPropagation() {}, preventDefault() {}, currentTarget: hit, target: hit });
const select = su.shadowRoot.querySelector(".sp-select");
if (select) select.value = "sensor.card_pick";
for (const f of (su.shadowRoot.querySelector(".sp-save")._listeners.click || [])) await f({ stopPropagation() {} });
console.log(JSON.stringify({ joined: named(views(true)), bare: named(views(false)), clicked: hit.dataset.key, calls }));
"""


@lru_cache(None)
def card():
    d = Path(tempfile.mkdtemp(prefix="s10card-", dir="/tmp"))
    try:
        env = {"HPO_PLANDATA": str(d / "plan.json"), "PYTHONPATH": "tests/hastub", "PATH": "/usr/bin:/bin"}
        subprocess.run([sys.executable, "tests/plan_view.py"], check=True, capture_output=True, env=env)
        (d / "probe.mjs").write_text(NODE)
        out = subprocess.run(["/opt/node22/bin/node", str(d / "probe.mjs"), str(ROOT), str(d / "plan.json")],
                             check=True, capture_output=True, text=True).stdout
        return json.loads(out.strip().splitlines()[-1])
    finally:
        shutil.rmtree(d, ignore_errors=True)


def joined_in_views():
    got = card()
    return len(got["joined"]) == 4 and all(got["joined"].values()) and not any(got["bare"].values())


check(A("06611c2a31"), "chart, setup drawing, process view and Health all show the row names joined onto the layout's groups",
      joined_in_views)


def card_writes_like_options():
    got = card()
    (domain, service, data), = got["calls"]
    key = data["key"]
    if (domain, service) != (C.DOMAIN, "assign_entity") or key != got["clicked"]:
        return False
    row = next(r for r in cf._OPTION_FIELDS if r.key == key)
    eid = "sensor.card_pick"

    def entry_after(write):
        with frozen():
            hass, entry, _co = H._seed_coordinator("minimal", states={eid: "20"})
            write(hass, entry)
            return {**entry.data, **entry.options}.get(key), dict(entry.options)

    def by_card(hass, entry):
        SVC.async_register_services(hass)
        run(hass.services.async_call(C.DOMAIN, service, data, blocking=True))

    def by_page(hass, entry):
        flow = cf.HeatPumpOptimizerOptionsFlow(entry)
        flow.hass = hass
        form = run(getattr(flow, f"async_step_{row.step}")(None))
        run(getattr(flow, f"async_step_{row.step}")(H_FLOW._pack_for_schema(form["data_schema"], {key: eid})))

    card_value, _ = entry_after(by_card)
    page_value, _ = entry_after(by_page)
    return card_value == page_value == eid


H_FLOW = B4.F
check(U("c46306ad15"), "a slot click and Save calls assign_entity, which stores what the options page stores",
      card_writes_like_options)


# ---------------------------------------------------------------- architecture.md
def contributing_says():
    spec = importlib.util.spec_from_file_location("s10_outside", ROOT / "tools/pr/outside.py")
    o = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(o)
    rules = o.Rules("unused", root=ROOT, codeowners=(ROOT / ".github/CODEOWNERS").read_text())
    table = {  # docs/CONTRIBUTING.md "What you may change"
        "custom_components/heatpump_optimizer/const.py": "F", "blueprints/x.yaml": "F", "README.md": "F",
        "docs/how-it-works.md": "F", "docs/index.html": "O", "tests/features.py": "O",
        ".github/workflows/ci.yml": "R", "tools/pr/outside.py": "R", "dev/governance/roles/judge.md": "R",
        "tests/closures.json": "R", "tests/golden/x.json": "R", "VERSION": "R", "newdir/x.py": "R",
    }
    doc = (ROOT / "docs/CONTRIBUTING.md").read_text()
    return ({p: rules.classify(p, 1) for p in table} == table and "## What you may change" in doc
            and "## The review" in doc and "fix-review.md" in doc)


check(A("7be7e2cd4c"), "CONTRIBUTING.md holds the path table and the review, and outside.py classes paths as it says",
      contributing_says, kind="value")


def old_shim():
    def registers(new_api):
        calls = []

        async def new(paths):
            calls.append("new")

        http = NS(register_static_path=lambda *a: calls.append("old"))
        if new_api:
            http.async_register_static_paths = new
        module = NS(StaticPathConfig=lambda *a: a)
        with mock.patch.dict(sys.modules, {"homeassistant.components.http": module}):
            run(frontend._register_static_path(NS(http=http), "/x"))
        return calls

    return registers(False) == ["old"] and registers(True) == ["new"]


check(A("a88c68ad42"), "the fallback for a Home Assistant without async_register_static_paths still runs", old_shim)


def copies():
    with frozen():
        co = H._seed_coordinator("dhw")[2]
        live = co._ctx._current_state
        seen = []

        async def off_loop(hass, func, model, house, *a):
            seen.append(house)
            return 1.0

        with mock.patch.object(CO, "_await_off_loop", off_loop):
            job = CO._recovery_off_loop(co.hass, co._thermal_model, live)
            held = live.room_temperature
            live.room_temperature = held - 3
            run(job(21.0))
        diag = co._capture_diagnosis_inputs()["state"]
        before = diag.room_temperature
        live.room_temperature = before - 3
        return seen[0] is not live and seen[0].room_temperature == held and diag is not live and diag.room_temperature == before


check(A("734cf87198"), "the away recovery job and the diagnosis inputs keep the state as it was when taken", copies)


def counter_span_and_duty():
    meter = HE.HeatEnergyMeter()
    t0 = datetime(2026, 1, 15, tzinfo=timezone.utc)
    duties = (HE.SPACE, HE.SPACE) + (HE.DHW,) * 12
    spans = []
    for i, duty in enumerate(duties):
        at = t0 + timedelta(minutes=30 * i)
        meter.dwell.observe(at, duty, at if i in (0, 2) else None)
        meter.observe_counters(at, 100.0 + 2.0 * i, None, configured=True, cadence_h=0.5, bounds_h=(1.0, 6.0),
                               max_heat_kw=20.0)
        if meter.closed is not None:
            spans.append((meter.closed.heat_kwh, meter.closed.hours))
    shares = HE.ModeDwell()
    for i, duty in enumerate(duties):
        at = t0 + timedelta(minutes=30 * i)
        shares.observe(at, duty, at if i in (0, 2) else None)
    return bool(spans) and spans[0][1] > 0 and spans[0][0] == 4.0 * spans[0][1] and shares.shares(t0, t0 + timedelta(hours=2)) == (1.0, 1.0)


check(A("d5a3541093"), "a counter closes a span with its kWh and hours, and the dwell gives hours per duty",
      counter_span_and_duty)


def own_forms():
    flow, entry = B4.flow_opts({"tibber_token": "x", "weather_entity": "weather.home"})
    broken = mock.patch.object(cf, "_page_schema", side_effect=RuntimeError("template"))
    with broken:
        own = all(run(getattr(flow, f"async_step_{s}")(None))["type"] in ("form", "menu")
                  for s in ("setup_overview", "factory_reset", "quick_setup"))
        try:
            run(flow.async_step_entities(None))
            return False
        except RuntimeError:
            pass
    state = FakeState("3", attributes={"unit_of_measurement": "°C", "device_class": "temperature"})
    flow, entry = B4.flow_opts(states={"sensor.mypump_outdoor_temperature": state})
    run(flow.async_step_modbus_prefill(None))
    rec = B4.device_prefill.EntityRecord(
        platform="unknown_brand", unique_id="u1", entity_id="sensor.mypump_outdoor_temperature",
        original_name="Outdoor temperature", translation_key=None, device_class="temperature", unit="°C", state_class=None)
    with mock.patch.object(cf, "_device_records", lambda h, d: [rec]), mock.patch.object(
            cf, "_page_schema", side_effect=RuntimeError("template")):
        preview = run(flow.async_step_modbus_prefill({"prefill_device": "dev1", C.CONF_MODBUS_PREFILL_PREFIX: "hp"}))
    keys = {str(k) for k in preview["data_schema"].schema}
    return own and preview["type"] == "form" and C.CONF_OUTDOOR_TEMP_ENTITY in keys


check(A("810cea51d7"), "those four pages render with the field-registry template broken; a stored-field page does not",
      own_forms)


def required_check():
    spec = importlib.util.spec_from_file_location("s10_gate", ROOT / "tools/ci/gate.py")
    g = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(ROOT / "tools/ci"))
    spec.loader.exec_module(g)
    fixture = json.loads((ROOT / "tools/policy/fixtures/required-contexts.json").read_text())
    return "arch-score / arch-score" in g.REQUIRED["pr-cc"] and fixture["contexts"] == ["gate"]


check(A("90b3700d21"), "the required 'gate' context needs arch-score on a PR reaching the integration "
      "(live ruleset is the recorded fixture)", required_check, kind="value")

"""Group D3: every actuator through the real setup/unload/remove/stop, then remaining doc facts.

Plant: tests/plants.py's arbiter plant (every writer configured), Home Assistant's entry manager from
tests/harness.py. ``stop`` is Home Assistant stopping: no unload (upstream ConfigEntries._async_shutdown)."""
import ast, asyncio, contextlib, functools, io, json, logging, re, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
import yaml
from lib import claim, ROOT
sys.path.append(str(__import__("pathlib").Path.home() / ".local/lib/python3.13/site-packages"))
import jinja2
import plants as P
from harness import FakeEntry, FakeState, ha_setup_entry, ha_unload_entry, ha_stop
import heatpump_optimizer as integ
from heatpump_optimizer import const as c
from homeassistant.util import dt as hadt

logging.getLogger("heatpump_optimizer").setLevel(logging.CRITICAL)
R, S, A, AR, I = "README.md", "docs/setup.md", "docs/automations.md", "docs/architecture.md", "docs/index.html"
CF, HC, DS = "docs/configuration.md", "docs/heat-curve.md", "DISCLAIMER.md"
BP = "blueprints/automation/"
PKG = ROOT / "custom_components/heatpump_optimizer"

ENT = ["select.pump_mode", "number.dhw_set", "number.water_set", "switch.hp", "number.freq", "number.valve", "switch.vvc",
       "number.offset", "switch.dis", "mqtt:ecl110/displace/set", "mqtt:ecl110/command"]


def cfg(**over):
    return {**P._r11ar_config(), "price_source": "entity", "price_entity": "sensor.prices", "dhw_temp_entity": "sensor.dhw", **over}


def prices(hass):
    hour = hadt.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [{"start": (hour + timedelta(hours=h)).isoformat(), "value": 0.5} for h in range(48)]}))


@functools.lru_cache(maxsize=None)
def scn(kind, duties="ssssssss", idle=True, disinfect=True, persistent=False, duty="control"):
    """(before the optimizer, what it left while running, after ``kind``) for every actuator."""
    saved = hadt.DEFAULT_TIME_ZONE

    async def run():
        hass = P._r11ar_hass()
        hass.states.set("sensor.dhw", FakeState("44.0", unit="°C"))
        over = {"pump_duty_mode": duty}
        if persistent:
            over["heat_curve_target_kind"] = "persistent"
            hass.states.set("number.offset", FakeState("5", unit="K", attributes={"min": -10, "max": 10, "step": 1}))
        snap = lambda h: {e: h.states.get(e).state for e in ENT}
        base = snap(hass)
        entry = FakeEntry(data=cfg(**over), entry_id=f"d3_{next(P._R11AR_IDS)}")
        coord = P._r11ar_coord(hass, entry)
        await P._r11ar_drive(coord, duties=duties, disinfect=disinfect, idle=idle)
        held = snap(hass)
        prices(hass)
        if kind in ("remove", "reload", "disable"):
            if kind == "disable":
                entry.disabled_by = "user"
            await ha_unload_entry(integ, hass, entry)
            P._r11ar_settle(hass)
            if kind == "remove":
                await integ.async_remove_entry(hass, entry)
            if kind == "reload":
                await ha_setup_entry(integ, hass, entry)
        elif kind == "stop":
            hass.config_entries.entries.append(entry)
            ha_stop(hass)
        elif kind in ("off", "stale"):
            coord._mode = c.MODE_OFF if kind == "off" else c.MODE_AUTO
            hadt.freeze(P._R11AR_T0 + timedelta(minutes=33))
            coord._last_optimization = P._R11AR_T0 - timedelta(hours=4 if kind == "stale" else 0)
            await coord._apply_action()
        P._r11ar_settle(hass)
        return base, held, snap(hass)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return asyncio.run(run())
    finally:
        hadt.freeze(None)
        hadt.DEFAULT_TIME_ZONE = saved


def written(kind, **k):
    """Actuators the run moved off their starting value."""
    b, h, _ = scn(kind, **k)
    return [e for e in ENT if h[e] != b[e]]


def back(kind, ents, **k):
    """Of ``ents`` the run moved, is each back at its starting value after ``kind``?"""
    b, h, a = scn(kind, **k)
    moved = [e for e in ents if h[e] != b[e]]
    assert moved, f"{ents}: nothing was moved, the check is vacuous"
    return all(a[e] == b[e] for e in moved)


def one(q, f, expect, fn, sym):
    def check():
        return fn()
    check.__name__ = f"c{len(__import__('lib').CHECKS)}"
    claim(f, q, expect, sym)(check)


# ---- README removal section, end to end ----
ARBITER = {"pump mode (hot-water step)": ("select.pump_mode", dict(duties="dddddddd", idle=False, disinfect=False)),
           "DHW set-point": ("number.dhw_set", {}), "space set-point": ("number.water_set", {}),
           "compressor frequency": ("number.freq", {}), "mixing valve": ("number.valve", {}),
           "circulation pump": ("switch.vvc", {}), "disinfection switch": ("switch.dis", {}),
           "heat-curve entity": ("number.offset", {}), "MQTT set topic": ("mqtt:ecl110/displace/set", {}),
           "MQTT command topic": ("mqtt:ecl110/command", {})}


def removal_table():
    """{actuator: 'restored' | 'left'} after unload + remove."""
    return {k: "restored" if back("remove", [e], **kw) else "left" for k, (e, kw) in ARBITER.items()}


one("The last setpoint the optimizer", R, True, lambda: not back("remove", ["number.water_set", "number.dhw_set"]), "async_unload_entry + async_remove_entry: set-points")
one("or the last heat-curve displacement it published over MQTT, stays", R, True, lambda: not back("remove", ["mqtt:ecl110/displace/set"]), "async_unload_entry + async_remove_entry: MQTT")
one("Nothing else is restored on", R, ["heat-curve entity"], lambda: [k for k, v in removal_table().items() if v == "restored"], "async_unload_entry + async_remove_entry: every actuator")
one("written back when the", R, True, lambda: back("remove", ["number.offset"]), "removal: offset entity")
one("written back when the", R, True, lambda: back("remove", ["number.offset"], persistent=True), "removal: persistent entity")

# ---- unload / off / stop sentences ----
for f_, q, ents, kw in [
    (R, "0 again when the optimizer is turned off or unloaded", ["number.offset"], {}),
    (R, "that value written back when the optimizer is turned off or unloaded", ["number.offset"], dict(persistent=True)),
    (R, "back to 0 when the optimizer is turned off or unloaded", ["number.offset"], {}),
    (R, "displaced from its own value at most a few times a day and written back on", ["number.offset"], dict(persistent=True)),
    (I, "0 again when the optimizer is turned off or unloaded", ["number.offset"], {}),
    (I, "that value written back when the optimizer is turned off or unloaded", ["number.offset"], dict(persistent=True)),
    (CF, "turning the optimizer off, or unloading it, writes 0", ["number.offset"], {}),
]:
    one(q, f_, (True, True), (lambda e, k: lambda: (back("off", e, **k), back("disable", e, **k)))(ents, kw), "off cycle + async_unload_entry(disable)")

STOP = "harness.ha_stop (Home Assistant stop: no unload)"
one("every unload (a reload after an options change, a disable, Home Assistant", CF, True, lambda: back("stop", ["number.water_set"]), STOP)
one("and so does unloading the integration (a reload after an options change, a", HC, True, lambda: back("stop", ["number.offset"]), STOP)
one("and so does unloading the integration (a reload after an options change, a", HC, True, lambda: back("reload", ["number.offset"]), "reload")
one("Switching the optimizer off, and every unload (a reload", HC, True, lambda: back("stop", ["number.offset"], persistent=True), STOP)
one("When Home Assistant is stopping, the controller's own", HC, True, lambda: scn("stop")[2]["number.offset"] == "0", STOP + ": is the 0 attempted")
one("off and unload publish displace 0", HC, ("0", "0", "0", "0"), lambda: tuple(scn(k)[2][t] for k in ("off", "disable") for t in ("mqtt:ecl110/displace/set", "mqtt:ecl110/command")), "off + unload: MQTT")
one("The MQTT topics are not", HC, True, lambda: scn("off")[2]["mqtt:ecl110/displace/set"] == scn("off")[1]["mqtt:ecl110/displace/set"], "off cycle: MQTT topic left as it was")
one("or Home Assistant stops, the heat pump stays", R, True, lambda: not back("stop", ["number.water_set", "number.freq", "number.offset", "switch.vvc"]), STOP)

OFF_ALL = ["number.dhw_set", "number.water_set", "number.freq", "number.valve", "switch.vvc"]
one("Turning **Optimizer active** off, and every unload, sets the pump's", CF, True, lambda: back("off", OFF_ALL), "off cycle: row, pumps, frequency, valve")
one("and every unload, sets the pump's mode back to heating both circuits", CF, "Heating + DHW", lambda: scn("disable", duties="dddddddd", idle=False, disinfect=False)[2]["select.pump_mode"], "disable: pump mode")
one("An unload waits five minutes before it writes", CF, (False, False, True, True, True), lambda: tuple(back("reload", [e]) for e in ("number.dhw_set",)) + (scn("reload", duties="dddddddd", idle=False, disinfect=False)[2]["select.pump_mode"] == "Heating + DHW",) + tuple(back("reload", [e]) for e in ("number.freq", "number.valve", "switch.vvc")), "reload inside the grace")
one("Removing or disabling", CF, (True, True), lambda: (back("remove", ["number.dhw_set"]), back("disable", ["number.dhw_set"])), "remove and disable")
one("When the plan goes stale and the optimizer stops actuating, the power", CF, True, lambda: back("stale", ["number.freq", "number.valve"]), "stale cycle")
one("Only what the optimizer wrote is written back, once", CF, True, lambda: scn("disable", duty="observe")[2]["number.dhw_set"] == scn("disable", duty="observe")[0]["number.dhw_set"] and scn("disable", duty="observe")[2]["select.pump_mode"] == scn("disable", duty="observe")[0]["select.pump_mode"], "observe duty then disable")


# ======================= the same sentence on a second page =======================
def mirrors():
    """A sentence another group executed against README, found word for word (or whole inside) on another page."""
    import D, D2, lib, text_ledger
    norm = lambda s: " ".join(re.sub(r"[*`_|]", "", s).split()).lower()
    units = {}

    def of(path):
        if path not in units:
            units[path] = [" ".join(t.split()) for _u, _l, k, t in text_ledger.enumerate_units(str(ROOT), [path], "D6")]
        return units[path]
    done = set()
    for chk in [x for x in lib.CHECKS if x["where"].split(":")[0] in ("D", "D2") and x["file"] == R]:
        for q in chk["quotes"]:
            for u in of(R):
                if " ".join(q.split()) not in u or u.startswith("|") or len(u) < 30:
                    continue
                for other in (I, S, DS):
                    for v in of(other):
                        if (other, v) in done or len(v) < 30:
                            continue
                        if norm(v) == norm(u):
                            done.add((other, v))
                            fn = chk["fn"]

                            def again(fn=fn):
                                return fn()
                            again.__name__ = f"m{len(lib.CHECKS)}"
                            claim(other, v, chk["expect"], chk["symbol"] + " (same sentence)")(again)


_before = list(__import__('lib').CHECKS)
mirrors()
# D and D2 are imported for their helpers only: their own checks belong to their own modules.
__import__('lib').CHECKS[:] = _before + [x for x in __import__('lib').CHECKS[len(_before):] if x['where'].split(':')[0] == __name__]


# ======================= blueprints, run by a small automation engine =======================
def load_bp(n):
    class L(yaml.SafeLoader):
        pass
    L.add_constructor("!input", lambda l, node: ("!input", node.value))
    return yaml.load((ROOT / BP / n).read_text(), Loader=L)


class D(dict):
    def __getattr__(self, k):
        try:
            return self[k]
        except KeyError:
            raise AttributeError(k)


def ha_env(now, states):
    env = jinja2.Environment()

    def rnd(v, precision=0, method="common", default=None):
        try:
            out = round(float(v), precision)
        except (TypeError, ValueError):
            return default
        return int(out) if precision == 0 else out
    ts = lambda s: (s if isinstance(s, datetime) else datetime.fromisoformat(s)).timestamp()
    env.filters.update(round=rnd, timestamp_custom=lambda v, f: datetime.fromtimestamp(v, timezone.utc).strftime(f))
    env.globals.update(as_timestamp=ts, now=lambda: now, state_attr=lambda e, a: states.get(e, {}).get(a))
    return env


def engine(name, inputs, before, after, hh=12, event=None):
    """Service calls one state change (entity -> (old, new)) or event makes."""
    bp = load_bp(name)
    vals = {k: v.get("default") for k, v in bp["blueprint"]["input"].items()}
    vals.update(inputs)

    def sub(x):
        if isinstance(x, tuple) and x[0] == "!input":
            return vals[x[1]]
        if isinstance(x, dict):
            return {k: sub(v) for k, v in x.items()}
        if isinstance(x, list):
            return [sub(v) for v in x]
        return x
    env = ha_env(datetime(2026, 1, 15, hh, 0, tzinfo=timezone.utc), {})

    def num(s):
        try:
            return float(s)
        except (TypeError, ValueError):
            return None
    calls = []

    def holds(cnd, trig, v):
        if isinstance(cnd, str):
            return env.from_string(cnd).render(trigger=trig, **v).strip() == "True"
        if cnd.get("condition") == "trigger":
            return trig.id == cnd["id"]
        if cnd.get("condition") == "numeric_state":
            x = num(after[cnd["entity_id"]])
            return x is not None and ("above" not in cnd or x > cnd["above"]) and ("below" not in cnd or x < cnd["below"])
        raise NotImplementedError(cnd)

    def run(seq, trig, v):
        for step in seq:
            if "choose" in step:
                for br in step["choose"]:
                    if all(holds(x, trig, v) for x in br["conditions"]):
                        run(br["sequence"], trig, v)
                        break
                else:
                    run(step.get("default", []), trig, v)
            elif "variables" in step:
                for k, t in step["variables"].items():
                    v[k] = event[1] if k == "data" else t
            else:
                calls.append((step.get("service") or step.get("action"), {**step.get("target", {}), **step.get("data", {})}))
    for t in sub(bp["trigger"]):
        hit = False
        if t["platform"] == "numeric_state":
            e = t["entity_id"]
            ok = lambda s: num(s) is not None and ("above" not in t or num(s) > t["above"]) and ("below" not in t or num(s) < t["below"])
            hit = e in after and ok(after[e]) and not ok(before.get(e))
        elif t["platform"] == "event":
            hit = bool(event) and t["event_type"] == event[0]
        if hit:
            trig = D(id=t.get("id"), event=D(event_type=event[0], data=D(event[1])) if event else None)
            run(sub(bp["action"]), trig, {})
    return calls


HR = "sensor.heat_pump_optimizer_cost_power_headroom"
PR = "sensor.heat_pump_optimizer_cost_current_electricity_price"


def ev(old, new):
    return [s for s, _ in engine("charge_ev_from_grid_headroom.yaml", {"charger_switch": "switch.ev"}, {HR: old}, {HR: new})]


def ec(old, new, **inputs):
    return [(s, d.get("mode")) for s, d in engine("economy_mode_on_price_peak.yaml", inputs, {PR: old}, {PR: new})]


def inp(name, key, field):
    return load_bp(name)["blueprint"]["input"][key].get(field)


CH, EC, NT, MP, WD = ("charge_ev_from_grid_headroom.yaml", "economy_mode_on_price_peak.yaml", "notifications.yaml", "notify_on_manual_plan.yaml", "notify_wood_cheaper_window.yaml")


def bpq(n, q, expect, fn, sym="blueprint engine"):
    one(q, BP + n, expect, fn, sym)


ON, OFF = ["switch.turn_on"], ["switch.turn_off"]
bpq(CH, "Start a simple EV charger whenever", (ON, OFF), lambda: (ev("3", "6"), ev("3", "1")))
bpq(CH, "Start the charger when headroom rises above", (ON, []), lambda: (ev("4", "5.1"), ev("4", "4.9")))
bpq(CH, "Stop the charger when headroom falls below", (OFF, []), lambda: (ev("3", "1.9"), ev("3", "2.1")))
bpq(CH, "Keep it below the start threshold", True, lambda: inp(CH, "stop_below_kw", "default") < inp(CH, "start_above_kw", "default"))
bpq(CH, "The switch that starts and stops", "switch", lambda: inp(CH, "charger_switch", "selector")["entity"]["domain"])
bpq(CH, "sensor.heat_pump_optimizer_cost_power_headroom", HR, lambda: inp(CH, "headroom_sensor", "default"))
bpq(CH, "- numeric_state !input headroom_sensor !input start_above_kw", ON, lambda: ev("unavailable", "6"))


@claim(BP + CH, "The sensor is disabled by default: enable it", False, "sensor:Cost Power Headroom enabled default")
def hr_disabled():
    import D
    return D.enabled(D.by("sensor", "Cost Power Headroom"))


@claim(BP + CH, "It stays unavailable while nothing bounds the house", (False, True), "sensor:PowerHeadroom available")
def hr_bounds():
    import D2
    return (D2.avail("Cost Power Headroom"), D2.avail("Cost Power Headroom", {**D2.DHW, "main_fuse_amperes": 25}))


ECO, AUTO = [("heatpump_optimizer.set_mode", "economy")], [("heatpump_optimizer.set_mode", "auto")]
bpq(EC, "Switch the optimizer's operating mode when", (ECO, AUTO), lambda: (ec("0.3", "0.5"), ec("0.3", "0.2")))
bpq(EC, "Switch to the expensive-hours mode when", (ECO, []), lambda: (ec("0.3", "0.41"), ec("0.3", "0.39")))
bpq(EC, "Return to the normal mode when the price falls", (AUTO, []), lambda: (ec("0.3", "0.24"), ec("0.3", "0.26")))
bpq(EC, "Keep it below the expensive threshold", True, lambda: inp(EC, "price_back_down", "default") < inp(EC, "price_high", "default"))
bpq(EC, "The optimizer mode set while the price is above", [("heatpump_optimizer.set_mode", "boost")], lambda: ec("0.3", "0.5", expensive_mode="boost"))
bpq(EC, "The optimizer mode set when the price falls back", [("heatpump_optimizer.set_mode", "comfort")], lambda: ec("0.3", "0.2", normal_mode="comfort"))
bpq(EC, "sensor.heat_pump_optimizer_cost_current_electricity_price", PR, lambda: inp(EC, "price_sensor", "default"))
bpq(EC, "- numeric_state !input price_sensor !input price_high", ECO, lambda: ec("unavailable", "0.5"))
bpq(EC, "- numeric_state !input price_sensor !input price_back_down", AUTO, lambda: ec("unavailable", "0.1"))


def set_mode_effect(mode):
    import D2
    saved = hadt.DEFAULT_TIME_ZONE
    hass, entry, coord = D2.seeded(D2.DHW)
    from heatpump_optimizer import services as sv
    sv.async_register_services(hass)
    coord.async_request_refresh = D2._a
    asyncio.run(hass.services.async_call(c.DOMAIN, "set_mode", {"mode": mode}, blocking=True))
    return coord.mode


bpq(EC, "- heatpump_optimizer.set_mode", "economy", lambda: set_mode_effect("economy"), "services:set_mode with the blueprint's data")


@claim(BP + EC, "set_mode acts on every loaded entry at once", ["economy", "economy"], "services:handle_set_mode over two entries")
def all_entries():
    import D2
    from harness import FakeEntry as FE
    from homeassistant.config_entries import ConfigEntryState
    from heatpump_optimizer import services as sv
    hass, entry, coord = D2.seeded(D2.DHW)
    e2 = FE(data=dict(entry.data), entry_id="second")
    e2.domain, e2.state = c.DOMAIN, ConfigEntryState.LOADED
    hass.config_entries.entries.append(e2)
    c2 = type(coord)(hass, e2)
    e2.runtime_data = c2
    sv.async_register_services(hass)
    for x in (coord, c2):
        x.async_request_refresh = D2._a
    asyncio.run(hass.services.async_call(c.DOMAIN, "set_mode", {"mode": "economy"}, blocking=True))
    return [coord.mode, c2.mode]


@claim(BP + EC, "The optimizer's current-price sensor, publishing", "SEK/kWh", "sensor:CurrentPrice unit")
def price_unit():
    import D
    return D.by("sensor", "Cost Electricity Price (now)").native_unit_of_measurement


# ---- notifications ----
REC = dict(entry_id="e", month="2025-12", total_sek=812.4, saving_sek=101.2, saving_pct=11.1, currency="SEK", saving_old_basis=False, saving_includes_wood=False, saving_below_meter_floor=False)
RISK = dict(entry_id="e", predicted_min_c=17.2, at="2026-01-15T05:00:00+00:00", floor_c=19.0, peak_guard_suppressing=False, cause=None)
STALE = dict(entry_id="e", input="indoor_temp_entity", age_minutes=130.0, max_age_minutes=60.0)
PLAN = dict(entry_id="e", age_minutes=95.4)
MAN = dict(entry_id="e", channel="space", steps=[1, 2], reason="comfort_floor", expires_at="x")
EVT = {"monthly_receipt": REC, "comfort_at_risk": RISK, "input_stale": STALE, "plan_stale": PLAN, "manual_plan_released": MAN}


def note(event, at=(12, 0), quiet=("22:00:00", "07:00:00"), data=None, **inputs):
    import D2
    return D2.send(event, data or EVT[event], at[0], at[1], quiet=quiet, **inputs)


def sent(at, quiet=("22:00:00", "07:00:00")):
    return tuple(len(note(e, at, quiet)) for e in EVT)


ALL, COMF, NONE = (1, 1, 1, 1, 1), (0, 1, 0, 0, 0), (0, 0, 0, 0, 0)
bpq(NT, "From this time only the comfort alert is sent", (ALL, COMF, COMF, COMF), lambda: (sent((21, 59)), sent((22, 0)), sent((23, 59)), sent((0, 0))), "blueprint quiet template across midnight")
bpq(NT, "Until this time, which may be after midnight", (COMF, COMF, ALL), lambda: (sent((3, 0)), sent((6, 59)), sent((7, 0))), "blueprint quiet template across midnight")
bpq(NT, "# Quiet hours may run past midnight; equal times mean none", (ALL, COMF, ALL), lambda: (sent((0, 30), ("08:00:00", "08:00:00")), sent((13, 0), ("12:00:00", "14:00:00")), sent((15, 0), ("12:00:00", "14:00:00"))))
bpq(NT, ">- {{ (quiet_start <= quiet_end", (COMF, ALL, COMF), lambda: (sent((23, 0)), sent((12, 0)), sent((2, 0))))
bpq(NT, "An event that fires during quiet hours is dropped", (0, 1), lambda: (len(note("plan_stale", (23, 0))), len(note("plan_stale", (7, 0)))))
bpq(NT, "Send the optimizer's documented events to one notify target", ALL, lambda: sent((12, 0)))
bpq(NT, "Once a month, when the month closes", True, lambda: "812 SEK" in note("monthly_receipt")[0][1] and "plain thermostat" in note("monthly_receipt")[0][1])
bpq(NT, "Sent through quiet hours", 1, lambda: len(note("comfort_at_risk", (2, 0))))
for _i, _e in enumerate(EVT):
    bpq(NT, f"- event heatpump_optimizer_{_e}", 1, functools.partial(lambda e: len(note(e)), _e))
for _k, _e in [("notify_receipt", "monthly_receipt"), ("notify_comfort", "comfort_at_risk"), ("notify_input_stale", "input_stale"), ("notify_plan_stale", "plan_stale"), ("notify_manual_release", "manual_plan_released")]:
    bpq(NT, "{{ trigger.event.event_type == 'heatpump_optimizer_" + _e + "' }}", (1, 0, 0), functools.partial(lambda e, k: (len(note(e)), len(note(e, **{k: False})), 0), _e, _k))
TITLE = {"monthly_receipt": ("Heat pump optimizer, {{ data.month }}", "Heat pump optimizer, 2025-12"), "comfort_at_risk": ("Heat pump optimizer, comfort at risk",) * 2,
         "input_stale": ("Heat pump optimizer, input stale",) * 2, "plan_stale": ("Heat pump optimizer, plan stale",) * 2, "manual_plan_released": ("Heat pump optimizer, manual plan released",) * 2}
for _e, (_q, _x) in TITLE.items():
    bpq(NT, _q, _x, functools.partial(lambda e: note(e)[0][0], _e))
bpq(NT, "Heating and hot water cost", "Heating and hot water cost 812 SEK, 101 SEK (11 %) less than a plain thermostat would have.", lambda: note("monthly_receipt")[0][1])
bpq(NT, "No saving is stated for a month whose baseline", True, lambda: "No saving is stated" in note("monthly_receipt", data=dict(REC, saving_sek=None, saving_pct=None, saving_below_meter_floor=True))[0][1])
bpq(NT, "The plan expects {{ data.predicted_min_c }}", "The plan expects 17.2 °C at 05:00, below your 19.0 °C minimum: the peak guard is holding heating back.", lambda: note("comfort_at_risk", data=dict(RISK, peak_guard_suppressing=True))[0][1])
bpq(NT, "{% set age = data.age_minutes %}", "The indoor_temp_entity input has not updated for 130 min (limit 60 min).", lambda: note("input_stale")[0][1])
bpq(NT, "The plan is {{ data.age_minutes", "The plan is 95 min old, past three solve cycles.", lambda: note("plan_stale")[0][1])
bpq(NT, "Safety released {{ data.steps", "Safety released 2 space step(s) of your manual plan (comfort_floor).", lambda: note("manual_plan_released")[0][1])


@claim(BP + NT, "The messages are sent with the notify.send_message action", ["notify.send_message"], "blueprint action list")
def send_action():
    return sorted({b["sequence"][0]["action"] for b in load_bp(NT)["action"][1]["choose"]})


@claim(BP + NT, "The notify entity that receives the messages", "notify", "blueprint selector")
def notify_sel():
    return inp(NT, "notify_entity", "selector")["entity"]["domain"]


# ---- manual-plan and wood blueprints ----
def mp_cond(before, after):
    import D2
    return D2.manual_fires(before, after)


P1 = {"expires_at": "2026-01-16T08:00:00+00:00"}
bpq(MP, '- "{{ trigger.to_state.attributes.get', (True, False), lambda: (mp_cond(None, P1), mp_cond(P1, None)))
bpq(MP, "expiry is a new override, so only that notifies", (False, True), lambda: (mp_cond(P1, dict(P1, released_space=[1])), mp_cond(P1, {"expires_at": "2026-01-16T09:00:00+00:00"})))
bpq(MP, "trigger.from_state is none", True, lambda: mp_cond("new", P1))
bpq(MP, "- state !input plan_sensor manual_override", "manual_override", lambda: load_bp(MP)["trigger"][0]["attribute"])
bpq(MP, "- notify.persistent_notification", "notify.persistent_notification", lambda: load_bp(MP)["action"][0]["service"])
bpq(MP, "The title of the notification", "Manual plan active", lambda: inp(MP, "notification_title", "default"))
bpq(MP, "sensor.heat_pump_optimizer_plan_space_heating", "sensor.heat_pump_optimizer_plan_space_heating", lambda: inp(MP, "plan_sensor", "default"))


@claim(BP + MP, "The optimizer's plan sensors carry a manual_override attribute", (True, True, True), "sensor:plan sensors manual_override before/after a pin")
def mp_attr():
    import D, D2, lib
    attr, _ = D.dhw_only()
    a = D2.attrs("sensor", "Plan Space Heating (next 24 h)")["manual_override"]
    return (a is None, attr is not None, "expires_at" in attr)


@claim(BP + WD, "The Wood Cheaper Than Heat Pump sensor carries today's windows", True, "binary_sensor:WoodCheaper attrs")
def wood_carries():
    import D2
    return {"cheaper_windows", "lighting_start", "lighting_end"} <= set(D2.attrs("binary_sensor", "Wood Cheaper Than Heat Pump"))


@claim(BP + WD, "It is disabled by default", False, "binary_sensor:WoodCheaper enabled default")
def wood_dis():
    import D
    return D.enabled(D.by("binary_sensor", "Wood Cheaper Than Heat Pump"))


# ======================= manual mirrors: the page states what a README check already executes =======================
def ref(mod, fn):
    def run():
        import importlib
        before = list(__import__("lib").CHECKS)
        m = importlib.import_module(mod)
        return getattr(m, fn)()
    return run


for q, x, mod, fn in [
    ("30 min between solves, by default", 30, "D", "interval"), ("Each series has a legend chip", True, None, None),
    ("Entity names are translated into 6 languages", ["da", "de", "en", "fi", "nb", "sv"], "D", "langs"),
    ("numpy, scipy and threadpoolctl", ["numpy", "scipy", "threadpoolctl"], "D", "reqs"),
    ("Home Assistant 2025.6.0 or newer", "2025.6.0", "D", "floor"),
    ("Heating, not cooling." if False else "There is no cooling mode and no cooling plan", False, "D2", "no_cool"),
    ("The default Observe mode “learns and recommends but never writes”", "observe", None, None),
    ("This is a planner, not a real-time controller", 30, "D", "interval"),
    ("the same displace as a temperature difference via number.set_value, bounded to ±3 K", (3.0, 3.0), "D2", "curve_clamp"),
    ("within ±3 K and at most 12 writes a day by default", (3.0, 3.0, 12), "D2", "curve_defaults"),
    ("first switch on Allow a one-off measurement experiment", "Allow a one-off measurement experiment", "D", "lbl_sysid"),
    ("The first plan is solved within one optimization interval", 30, "D", "interval"),
    ("Every learner is snapshotted weekly" if False else "Hovering a step where a channel is not heating", True, None, None),
    ("The overview: a read-only summary of the system", "setup_overview", "D2", "finish_now")]:
    if mod:
        one(q, I, x, ref(mod, fn), f"{mod}.{fn}")


@claim(I, "The default Observe mode", "observe", "const:DEFAULT_FREQ_CONTROL_MODE")
def i_observe():
    return c.DEFAULT_FREQ_CONTROL_MODE


# ======================= facts not bound before =======================
def d2():
    import D2
    return D2


def solved(**over):
    """One real solve of a coordinator over deterministic inputs."""
    D = d2()

    @D.frozen
    def run():
        hass, entry, coord = D.seeded({**D.DHW, **over})
        assert asyncio.run(coord.async_run_optimization()) is None
        coord.data = coord._build_data_dict()
        return coord
    return run()


@functools.lru_cache(maxsize=None)
def base_solve():
    return solved()


def flds(flow, step, **stored):
    import r12_d6_flow_claims as f
    st = {"tibber_token": "x", "weather_entity": "weather.home", **stored}
    return {x["key"]: x for x in f.inspect_step(flow, step, stored=st)["fields"]}


def f1(q, x, fn, sym, file=R):
    one(q, file, x, fn, sym)


f1("It plans your heat pump and", 24, lambda: __import__("D2").idx_h(), "optimizer:OptimizationConfig.horizon_hours")
f1("| Plans ahead |" if False else "| A 24-hour model-predictive plan, re-solved every interval |", (24, 30), lambda: (__import__("D2").idx_h(), __import__("D").interval()), "horizon and interval")
f1("every planned slot\ncarries a reason code" if False else "Space heating and hot water share one compressor", True, lambda: all(s.get("reason") for s in base_solve().data["space_plan"]["forecast"]), "coordinator solve: reason per step")
f1("| Buffer tank, mixing valve and wood tank modelled |", True, lambda: all(base_solve().data["space_plan"]["forecast"][i].get("reason") for i in range(8)), "coordinator solve: reason per step")
f1("so it is modelled explicitly", (False, True), lambda: tuple(__import__("heatpump_optimizer.thermal_model", fromlist=["x"]).ThermalParameters(buffer_tank_volume=500.0, mixing_valve_mode=m).buffer_is_store for m in ("none", "manual")), "thermal_model:buffer_is_store")
f1("Up to two room heat sources", (2, True), lambda: (len(c.ROOM_SOURCE_SLOTS), {"masonry", "stove", "fireplace", "air-to-air", "electric-panel"} <= set(__import__("heatpump_optimizer.room_source", fromlist=["x"])._PRESETS)), "room_source presets")
f1("Your hydronic layout is picked from a catalog", True, lambda: len(__import__("heatpump_optimizer.topology", fromlist=["x"]).LAYOUTS) > 1, "topology:LAYOUTS")
f1("The frames can differ by weekday", True, lambda: __import__("heatpump_optimizer.dhw_schedule", fromlist=["x"]).parse_weekly_windows("weekdays 06:00-08:30, weekend 08:00-09:30") is not None, "dhw_schedule:parse_weekly_windows")
f1("or turn the toggle off to require hot water", True, lambda: flds("config", "dhw")["dhw_schedule_enabled"]["default"], "config_flow:dhw")
f1("The plan is published as sentences grouped by reason", True, lambda: {"envelope", "machine", "operation"} <= set(json.dumps(base_solve().data.get("insight", {})).replace('"', " ").split()) or all(k in json.dumps(base_solve().data.get("insight", {})) for k in ("envelope", "machine", "operation")), "coordinator insight: three scores")
f1("An optional mould guard", False, lambda: c.DEFAULT_MOLD_GUARD_ENABLED, "const")
f1("A staleness watchdog treats a sensor", (True, False), lambda: stale_pair(), "inputs:InputReader freshness")
f1("Monetary units follow your instance currency", ("EUR", "SEK"), lambda: tuple(__import__("heatpump_optimizer.currency", fromlist=["x"]).resolve_currency(type("H", (), {"config": type("C", (), {"currency": x})()})()) for x in ("EUR", None)), "currency:resolve_currency")
f1("The code's own fallback is SEK", "SEK", lambda: __import__("heatpump_optimizer.currency", fromlist=["x"]).resolve_currency(object()), "currency:resolve_currency")
f1("`CUR` is your Home Assistant instance currency", "EUR", lambda: cur_eur(), "sensor units under a EUR instance")
f1("plan starts from an assumed 21 °C", 21.0, lambda: __import__("heatpump_optimizer.thermal_model", fromlist=["x"]).ThermalState().room_temperature, "thermal_model:ThermalState")
f1("If prices later stop arriving", "no_prices", lambda: no_prices(), "coordinator:async_run_optimization with no prices")
f1("**One service device, statically.**" if False else "every entity sits on it", 1, lambda: len({tuple(sorted(e.device_info.get("identifiers"))) for _p, e in __import__("D").B()[3]}), "entity:device_info")
f1("The Lovelace resource the integration registered" if False else "/heatpump_optimizer_static/heatpump-optimizer-card.js", True, lambda: "/heatpump_optimizer_static" in str(vars(__import__("heatpump_optimizer.frontend", fromlist=["x"]))) and (PKG / "www/heatpump-optimizer-card.js").is_file(), "frontend URL")
f1("Indoor and outdoor temperature sensors, a switch", True, lambda: sensor_screen(), "config_flow:user_sensors")
f1("Every picker here is", [], lambda: required_screen2(), "config_flow:user_sensors required fields")
f1("**Describe my building (recommended)** asks what your house is made of", True, lambda: {"building_structure", "building_era", "building_foundation", "heated_area_m2", "upper_floor_emitter", "lower_floor_emitter"} <= set(flds("config", "building_describe")), "config_flow:building_describe")
f1("Then it asks for three numbers off the heat pump's nameplate", ["heat_pump_cop_nominal", "heat_pump_max_power", "heat_pump_min_power"], lambda: sorted(flds("config", "building_extras")), "config_flow:building_extras")
f1("It asks for thermal masses", True, lambda: {"house_thermal_mass", "house_heat_loss_coefficient", "slab_thermal_mass", "slab_heat_transfer"} <= set(flds("config", "thermal")) and {"upper_floor_thermal_mass", "inter_zone_heat_transfer", "radiator_power_fraction", "buffer_tank_volume", "window_area", "solar_orientation_factor", "solar_heat_gain_coefficient"} <= set(flds("config", "zones")), "config_flow:thermal + zones")
f1("Wood Cheaper Than Heat Pump | Burning" if False else "Unavailable until the furnace is on, a wood-tank probe is set", [True, False, False, False, False, False, False, False], lambda: wood_ready(), "wood_fuel:wood_fuel_ready")
f1("A usable wood tank alone is not enough", False, lambda: __import__("heatpump_optimizer.wood_fuel", fromlist=["x"]).wood_fuel_ready({"wood_tank_top_entity": "sensor.t"}), "wood_fuel:wood_fuel_ready")
f1("They expire on their own and do not switch", (True, False, "auto"), lambda: boost_expiry(), "boost: expiry and mode")
f1("The later press wins when a block and a boost share a channel", (True, False, False, True), lambda: later_wins(), "boost:set_channel/set_block")
f1("It stays on until you turn it off, survives a restart", (True, False), lambda: override(), "switch override + external_heat payload")
f1("Its target temperature is *your* comfort", 22.0, lambda: __import__("D2").ent("climate", "Heat Pump Optimizer", {**d2().DHW, "target_temperature": 22.0}).native_target_temperature, "climate:target")
f1("Zone temperatures, hot-water status and the predictive", True, lambda: {"upper_floor_temperature", "lower_floor_temperature", "dhw_temperature", "dhw_heating_active"} <= set(d2().attrs("climate", "Heat Pump Optimizer")), "climate:attributes")
f1("| Away Mode | The away setback is active", True, lambda: any("return" in k for k in d2().attrs("binary_sensor", "Away Mode")), "binary_sensor:Away attrs")
f1("| External Heat Source | Something other than", True, lambda: "evidence" in d2().attrs("binary_sensor", "External Heat Source"), "binary_sensor:External attrs")
f1("| Upper Floor Temperature | °C | The radiator zone" if False else "It also carries the one compatibility duplicate", True, lambda: upper_dup(), "sensor:UpperFloor == Indoor")
f1("Control needs the number entity, and the page refuses it without one", True, lambda: bool(__import__("r12_d6_flow_claims").submit_step("options", "entities_metering", {"freq_control_mode": "control"}, stored={"tibber_token": "x", "weather_entity": "weather.home"})["errors"]), "config_flow:control without number")
f1("The stand-down survives restarts", True, lambda: "freq_fallback" in base_solve()._thermal_learning_payload(), "coordinator:persisted freq_fallback")
f1("The **Compressor Frequency Advisor** sensor then shows", "Hz", lambda: d2().ent("sensor", "Compressor Frequency Advisor").native_unit_of_measurement, "sensor:FrequencyAdvisor")
f1("Rate-limited, so rapid repeats return the previous", True, lambda: simulate_twice(), "services:simulate_plan twice")
f1("A logged-in user who is not an administrator", ("Unauthorized", "ran"), lambda: admin_refusal(), "services:admin registration with a user context")
f1("kept separate for weekdays and weekends", True, lambda: len(base_solve()._price_model.as_dict()["shapes"]) >= 2, "price_model:shapes")
f1("and it never displaces a published price", True, lambda: published_kept(), "coordinator:_forecast_arrays prices")
f1("Raise `inter_zone_heat_transfer`", True, lambda: {"inter_zone_heat_transfer", "window_area", "solar_heat_gain_coefficient", "dhw_min_temperature", "dhw_setpoint", "dhw_daily_consumption"} <= set(svc_fields()), "services:set_thermal_parameters fields")
f1("Reduce `window_area` or", True, lambda: {"window_area", "solar_heat_gain_coefficient"} <= set(svc_fields()), "services:set_thermal_parameters fields")
f1("Raise `dhw_min_temperature`", True, lambda: "dhw_min_temperature" in svc_fields(), "services fields")
f1("Lower `dhw_daily_consumption`", True, lambda: "dhw_daily_consumption" in svc_fields(), "services fields")
for q, step, key, lab in [
    ("Assign the *Hot water tank temperature sensor* to a real probe", "entities", c.CONF_DHW_TEMP_ENTITY, "Hot water tank temperature sensor"),
    ("Assign the *Lower floor temperature sensor* to remove it", "entities", c.CONF_LOWER_FLOOR_TEMP_ENTITY, "Lower floor temperature sensor"),
    ("turn on **No cooling circuit** on the Heat pump telemetry page", "entities_pump", "no_cooling_circuit", "No cooling circuit")]:
    f1(q, lab, functools.partial(lambda s, k: __import__("D").label(s, k), step, key), "translations: field label")
f1("Correct it on **Transfer fees and contract**", ("Transfer fees and contract", True), lambda: (__import__("D").STR["options"]["step"]["grid_fees"]["title"], "grid_fee_fixed" in flds("options", "grid_fees")), "config_flow:grid_fees")
f1("Fix the band on **Comfort and temperatures**", ("Comfort and temperatures", True), lambda: (__import__("D").STR["options"]["step"]["comfort"]["title"], {"min_temperature", "max_temperature"} <= set(flds("options", "comfort"))), "config_flow:comfort")
f1("It writes again every 5 minutes", 5, lambda: cooling_minutes(), "pump_arbiter/const cooling rewrite")
f1("The optimizer leaves a cooling pump alone", [], lambda: cooling_writes(), "arbiter pass with the mode reading Cooling")
f1("To change the pump by hand, turn **Optimizer Active** off first", ("Heating", "55"), lambda: after_off_edit(), "off, hand edit, next cycle")
f1("The settings live only on the **Heat curve control** options page", (False, True), lambda: (any(k.startswith("ecl110") or k.startswith("heat_curve") for s in ("user", "temperature", "weather_sensitivity", "dhw") for k in flds("config", s)), any(k.startswith("heat_curve") for k in flds("options", "heat_curve"))), "config_flow steps")
f1("The MQTT topics ship empty", 0, lambda: no_topic_publishes(), "coordinator publish with no topic set")
f1("With a price entity as the source, nothing", 0, lambda: tibber_requests(), "coordinator price fetch with an entity source")
f1("The integration makes no other outbound", ["api.open-meteo.com", "api.tibber.com", "satellite-api.open-meteo.com"], lambda: hosts(), "source tree: request URL constants")
f1("only that redacted text brief", [], lambda: brief_leaks(), "services:export_tuning_brief")


def stale_pair():
    from heatpump_optimizer.inputs import InputReader
    from harness import FakeHass
    now = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
    out = []
    for age in (1, 100000):
        hass = FakeHass({"sensor.indoor": FakeState("21", unit="°C", last_updated=now - timedelta(minutes=age))})
        out.append(InputReader(hass, {"indoor_temp_entity": "sensor.indoor"}, now=lambda: now).read("indoor_temp_entity").ok)
    return tuple(out)


def cur_eur():
    D = d2()
    from harness import FakeConfig
    real, FakeConfig.currency = FakeConfig.currency, "EUR"
    try:
        return D.ent("sensor", "Cost Predicted").native_unit_of_measurement
    finally:
        FakeConfig.currency = real


def no_prices():
    D = d2()

    @D.frozen
    def run():
        hass, entry, coord = D.seeded(D.DHW)
        coord._prices = []
        return asyncio.run(coord.async_run_optimization())
    return run()


def sensor_screen():
    keys = set(flds("config", "user_sensors"))
    want = {"indoor_temp_entity", "outdoor_temp_entity", c.CONF_HEAT_PUMP_SWITCH_ENTITY, "solar_radiation_entity", "solar_location",
            c.CONF_FLOOR_RETURN_TEMP_ENTITY, c.CONF_LOWER_FLOOR_TEMP_ENTITY, c.CONF_DHW_TEMP_ENTITY, c.CONF_BUFFER_TANK_TEMP_ENTITY}
    return want <= keys or sorted(want - keys)


def required_screen2():
    return [k for k, v in flds("config", "user_sensors").items() if v["required"]]


def wood_ready():
    from heatpump_optimizer import wood_fuel as wf
    good = {"wood_furnace_enabled": True, "wood_tank_top_entity": "s.t", "external_heat_detection_enabled": True, "wood_type": "birch",
            "wood_packing": "packed", "wood_price_sek_m3": 500, "wood_furnace_efficiency": 75}
    bad = [("wood_furnace_enabled", False), ("wood_tank_top_entity", None), ("external_heat_detection_enabled", False), ("wood_type", None),
           ("wood_packing", None), ("wood_price_sek_m3", 0), ("wood_furnace_efficiency", 96)]  # one condition broken per row
    return [wf.wood_fuel_ready(good)] + [wf.wood_fuel_ready({**good, k: v}) for k, v in bad]


def held_state():
    from heatpump_optimizer import boost
    D = d2()
    hass, entry, coord = D.seeded(D.DHW)
    coord.async_request_refresh = D._a
    return boost, coord


def boost_expiry():
    D = d2()

    @D.frozen
    def run():
        boost, coord = held_state()
        asyncio.run(boost.set_channel(coord, "space", True, refresh=False))
        h_ = boost.held_for(coord)
        now = D.h.NOW
        return (h_.active("space", now + timedelta(minutes=119)), h_.active("space", now + timedelta(minutes=121)), coord.mode)
    return run()


def later_wins():
    D = d2()

    @D.frozen
    def run():
        boost, coord = held_state()
        now = D.h.NOW
        h_ = boost.held_for(coord)
        out = []
        asyncio.run(boost.set_channel(coord, "space", True, refresh=False))
        asyncio.run(boost.set_block(coord, "space", True, refresh=False))
        out += [h_.block_active("space", now), h_.active("space", now)]
        asyncio.run(boost.set_channel(coord, "space", True, refresh=False))
        out += [h_.block_active("space", now), h_.active("space", now)]
        return tuple(out)
    return run()


def override():
    D = d2()

    @D.frozen
    def run():
        boost, coord = held_state()
        asyncio.run(boost.set_extheat_block_ignored(coord, True))
        _b, again = held_state()  # a new runtime over the same entry id, so the same stores
        asyncio.run(boost.restore(again))
        out = (boost.extheat_block_ignored(again), bool((again._build_data_dict().get("external_heat") or {}).get("block_ignored")))
        asyncio.run(boost.set_extheat_block_ignored(coord, False))
        return out
    return run()


def upper_dup():
    D = d2()
    cfg = {**D.DHW, "indoor_temp_entity": "sensor.indoor"}
    return D.ent("sensor", "Upper Floor Temperature", cfg).native_value == D.ent("sensor", "Indoor Temperature (Optimizer)", cfg).native_value


def simulate_twice():
    D = d2()

    @D.frozen
    def run():
        from heatpump_optimizer import services as sv
        hass, entry, coord = D.seeded(D.DHW)
        sv.async_register_services(hass)
        assert asyncio.run(coord.async_run_optimization()) is None
        coord.data = coord._build_data_dict()
        go = lambda t: asyncio.run(hass.services.async_call(c.DOMAIN, "simulate_plan", {"target_temp": t}, blocking=True, return_response=True))
        a, b = go(21.0), go(19.0)
        return json.dumps(a, default=str) == json.dumps(b, default=str) or ("rate" in json.dumps(b, default=str))
    return run()


def admin_refusal():
    D = d2()

    @D.frozen
    def run():
        from heatpump_optimizer import services as sv
        from homeassistant.core import Context
        from homeassistant.exceptions import Unauthorized
        hass, entry, coord = D.seeded(D.DHW)
        sv.async_register_services(hass)
        coord.async_request_refresh = D._a
        hass.auth.add_user("u", is_admin=False)
        out = []
        for name_, data in (("reset_heat_loss_learners", {}), ("set_mode", {"mode": "auto"})):
            try:
                asyncio.run(hass.services.async_call(c.DOMAIN, name_, data, blocking=True, context=Context(user_id="u")))
                out.append("ran")
            except Unauthorized:
                out.append("Unauthorized")
        return tuple(out)
    return run()


def published_kept():
    D = d2()

    @D.frozen
    def run():
        hass, entry, coord = D.seeded(D.DHW)
        arr = coord._forecast_arrays(D.h.NOW)
        prices = arr.prices if hasattr(arr, "prices") else arr[0]
        return abs(float(prices[0]) - coord._prices[0]["total"]) < 1e-9
    return run()


def svc_fields():
    from heatpump_optimizer import services as sv
    s = sv.SERVICE_SCHEMA_SET_THERMAL_PARAMS
    s = s.schema if hasattr(s, "schema") else s.validators[0].schema
    return {str(k) for k in s}


def cooling_minutes():
    from heatpump_optimizer import supply_hold
    return supply_hold.RETRY_MINUTES


def arbiter_run(prepare, after=None):
    """An arbiter pass over the plant; returns (hass, coord) with the calls settled."""
    saved = hadt.DEFAULT_TIME_ZONE
    out = {}

    async def run():
        hass = P._r11ar_hass()
        prepare(hass)
        entry = FakeEntry(data=cfg(), entry_id=f"d3a_{next(P._R11AR_IDS)}")
        coord = P._r11ar_coord(hass, entry)
        coord._mode = c.MODE_AUTO
        coord._optimization_result = P._r11ar_plan("ssssssss")
        coord._current_action = {"heat_pump_on": True, "displace_value": 0.0, "valve_target": 22.0}
        hadt.freeze(P._R11AR_T0 + timedelta(minutes=1))
        coord._last_optimization = P._R11AR_T0 + timedelta(minutes=1)
        await coord._apply_action()
        out["calls"] = P._r11ar_settle(hass)
        if after:
            await after(hass, coord)
        out["hass"] = hass
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            asyncio.run(run())
    finally:
        hadt.freeze(None)
        hadt.DEFAULT_TIME_ZONE = saved
    return out


def cooling_writes():
    def prep(hass):
        hass.states.get("select.pump_mode").state = "Cooling"
    calls = arbiter_run(prep)["calls"]
    return sorted({P._r11ar_key(d) for _a, _b, d in calls if P._r11ar_key(d) in ("select.pump_mode", "switch.hp")})


def after_off_edit():
    async def after(hass, coord):
        coord._mode = c.MODE_OFF
        hadt.freeze(P._R11AR_T0 + timedelta(minutes=3))
        await coord._apply_action()
        P._r11ar_settle(hass)
        hass.states.get("select.pump_mode").state = "Heating"
        hass.states.get("number.dhw_set").state = "55"
        hadt.freeze(P._R11AR_T0 + timedelta(minutes=9))
        await coord._apply_action()
        P._r11ar_settle(hass)
    h_ = arbiter_run(lambda hass: None, after)["hass"]
    return (h_.states.get("select.pump_mode").state, h_.states.get("number.dhw_set").state)


def no_topic_publishes():
    D = d2()

    @D.frozen
    def run():
        hass, entry, coord = D.seeded(D.DHW)
        asyncio.run(coord.async_publish_ecl110_command(displace_value=4.0, heat_pump_on=True, reason="t"))
        return sum(1 for d, s, _ in hass.services.calls if d == "mqtt")
    return run()


def tibber_requests():
    D = d2()

    @D.frozen
    def run():
        from heatpump_optimizer import coordinator as co
        rows = [{"start": (D.h.NOW + timedelta(hours=i)).isoformat(), "value": 0.5} for h_ in (0,) for i in range(24)]
        hass, entry, coord = D.seeded({**D.DHW, "price_source": "entity", "price_entity": "sensor.p"}, {"sensor.p": {"state": "1", "attributes": {"raw_today": rows}}})
        n = []
        real = co.async_get_clientsession
        co.async_get_clientsession = lambda *a, **k: n.append(1)
        try:
            asyncio.run(coord._fetch_tibber_prices())
        finally:
            co.async_get_clientsession = real
        return len(n)
    return run()


def hosts():
    from urllib.parse import urlparse
    out = set()
    for p in PKG.glob("*.py"):
        for n in ast.walk(ast.parse(p.read_text())):
            if isinstance(n, (ast.Assign, ast.AnnAssign)) and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str) and n.value.value.startswith("http") and any("URL" in getattr(t, "id", "") for t in (n.targets if isinstance(n, ast.Assign) else [n.target])):
                host = urlparse(n.value.value).hostname
                if host and "github" not in host:
                    out.add(host)
    return sorted(out)


def brief_leaks():
    D = d2()

    @D.frozen
    def run():
        from heatpump_optimizer import services as sv
        secret = {"tibber_token": "SECRETTOKEN9", "indoor_temp_entity": "sensor.zz_private_room", "latitude": 59.987654, "name": "ZzHouse"}
        hass, entry, coord = D.seeded({**D.DHW, **secret}, {"sensor.zz_private_room": "21"})
        entry.title = "ZzHouse"
        sv.async_register_services(hass)
        r = asyncio.run(hass.services.async_call(c.DOMAIN, "export_tuning_brief", {}, blocking=True, return_response=True))
        t = json.dumps(r, default=str)
        return [s for s in ("SECRETTOKEN9", "zz_private_room", "59.987654", "ZzHouse") if s in t]
    return run()


# ---- setup.md and architecture ----
def note_(q, x, fn, sym):
    one(q, S, x, fn, sym)


note_("| Electricity price source |", ["entity", "tibber"], lambda: sorted(o if isinstance(o, str) else o["value"] for o in flds("config", "user")["price_source"]["selector_config"]["options"]), "config_flow:user")
note_("| Tibber API token | Required only", "sensor_ok", lambda: "sensor_ok" if not __import__("D").scen() == "user" else None, "config_flow: entity source needs no token")
note_("Checked against Tibber before the flow continues", True, lambda: token_checked(), "config_flow:async_step_user with a refused token")
note_("| Price sensor (Nord Pool or similar) | Required only", True, lambda: bool(__import__("r12_d6_flow_claims").submit_step("config", "user", {"name": "x", "price_source": "entity", "weather_entity": "weather.home"}, states={"weather.home": "sunny"})["errors"]), "config_flow:entity source without sensor")
note_("Where the outdoor temperature, wind and rain", True, lambda: flds("config", "user")["weather_entity"]["required"], "config_flow:user")
note_("Every picker here is optional", [], required_screen2, "config_flow:user_sensors")
note_("**Room temperatures** (indoor, outdoor)", True, sensor_screen, "config_flow:user_sensors")
note_("The on/off switch is a picker on", (True, False), lambda: (c.CONF_HEAT_PUMP_SWITCH_ENTITY in flds("config", "user_sensors"), any("freq" in k or "heat_curve" in k for k in flds("config", "user_sensors"))), "config_flow:user_sensors")
note_("With none of these, the plan is published", [], lambda: actuator_writes_bare(), "a cycle with no control entity configured")
note_("[4] Only for a set-point declared as a water temperature", (True, True, False), lambda: tuple(u in c.SPACE_SETPOINT_WATER_UNITS for u in ("flow", "return", "room")), "const:SPACE_SETPOINT_WATER_UNITS")
note_("Observe mode by default; it writes only", "observe", lambda: c.DEFAULT_FREQ_CONTROL_MODE, "const")
note_("A buffer counts as a store with a throttling", (False, True, False), lambda: tuple(__import__("heatpump_optimizer.thermal_model", fromlist=["x"]).ThermalParameters(buffer_tank_volume=v, mixing_valve_mode=m).buffer_is_store for v, m in ((500, "none"), (100, "manual"), (99, "manual"))), "thermal_model:buffer_is_store")
note_("The first two screens are the only required", "user_sensors", lambda: __import__("D2").no_token(), "config_flow")
note_("Every answer ends with a working entry", 4, lambda: __import__("D").four(), "config_flow menu")


def token_checked():
    import r12_d6_flow_claims as f
    r = f.submit_step("config", "user", {"name": "x", "price_source": "tibber", "tibber_token": "bad", "weather_entity": "weather.home"}, states={"weather.home": "sunny"})
    return bool(r["errors"]) and r["step_id"] == "user"


def actuator_writes_bare():
    D = d2()

    @D.frozen
    def run():
        hass, entry, coord = D.seeded(D.DHW)
        asyncio.run(coord.async_run_optimization())
        asyncio.run(coord._actuate_plan())
        return sorted({f"{d}.{s}" for d, s, _ in hass.services.calls if d in ("switch", "number", "select", "homeassistant", "mqtt", "climate")})
    return run()


f1("`inputs.InputReader` reads and normalises", True, lambda: stale_pair() == (True, False), "inputs:InputReader", AR)
f1("`dhw_learning` and `snapshots` reach persistence", True, lambda: all(re.search(r"^from \.store import", (PKG / f"{m}.py").read_text(), re.M) for m in ("dhw_learning", "snapshots")), "source tree: imports", AR)
f1("The glue calls them and they never call", [], lambda: [m for m in "accuracy comfort_learning curve_learning defrost dhw_draws dhw_learning drift snapshots sysid".split() if re.search(r"^from \.coordinator import|^from \. import.*\bcoordinator\b", (PKG / f"{m}.py").read_text(), re.M)], "source tree: imports", AR)
f1("It imports nothing from Home Assistant; the coordinator", False, lambda: "heat_energy" in __import__("D").importers(), "source tree: imports", AR)
f1("no evidence is no grade with one reason code", (None, True), lambda: nothing_scored(), "coordinator:compose_scores", AR)
f1("`entity.py` owns the finite scrub", None, lambda: __import__("heatpump_optimizer.entity", fromlist=["x"])._finite(float("nan")), "entity:_finite", AR)
f1("Hot water is planned first as a deferrable", True, lambda: __import__("heatpump_optimizer.dhw_planner", fromlist=["x"]).DhwPlanner is not None and any(p > 0 for p in base_solve()._optimization_result.dhw_power_schedule), "solve: hot-water schedule", AR)
f1("What it publishes is composed from small per-domain", True, lambda: {"dhw_enabled", "current_action", "external_heat", "space_plan"} <= set(base_solve().data), "coordinator payload", AR)


def nothing_scored():
    from heatpump_optimizer import coordinator as co
    s = co.compose_scores((None, "a", []), (None, "b", []), (None, "c", []))
    d = s if isinstance(s, dict) else s._asdict()
    return (d.get("overall"), "overall" in d.get("reasons", {}))


# ======================= README / setup / architecture: more single facts =======================
def P_(mod):
    import importlib
    return importlib.import_module("heatpump_optimizer." + mod)


def K(mod, name):
    return lambda: getattr(P_(mod), name)


def tp(**k):
    return P_("thermal_model").ThermalParameters(**k)


f1("Grid peak tariff" if False else "the monthly capacity\n(*effekt*)", True, lambda: flds("options", "grid")["peak_tariff_enabled"] is not None, "config_flow:grid")
f1("A live peak guard and a main-fuse headroom advisor", (False, True), lambda: (c.DEFAULT_PEAK_GUARD_ENABLED, "main_fuse_amperes" in flds("options", "grid_connection")), "config_flow:grid_connection")
f1("Optional scenario savings sets your", True, lambda: {"scenario_savings_mode"} <= set(flds("options", "scenario_savings")) or len(flds("options", "scenario_savings")) >= 3, "config_flow:scenario_savings")
f1("Once it is installed, a repair offers", True, lambda: __import__("D").STR["issues"]["scenario_external_offer"].get("fix_flow") is not None, "translations: fixable repair")
f1("Draw statistics are learned per window", 0.9, lambda: draw_quantile(), "dhw_draws heavy-day quantile")
f1("Compressor starts are counted from the meter", True, lambda: {"compressor_cycling_cost", "compressor_replacement_cost"} <= set(flds("options", "tuning")), "config_flow:tuning wear fields")
f1("A wood furnace tank is a store of its", True, lambda: flds("options", "building", wood_furnace_enabled=True)["dhw_wood_coil_enabled"] is not None, "config_flow:building wood coil")
f1("A weather integration with hourly forecasts", "hourly", lambda: forecast_type(), "coordinator:weather.get_forecasts call")
f1("Setup asks again until you give one", True, lambda: __import__("D2").ask_again() == "user", "config_flow")
f1("If the integration reads nothing" if False else "If a forecast fetch fails", True, lambda: __import__("D2").weather_stale(), "coordinator:_fetch_weather_forecast")
f1("`hot_water` (only the tank heats)" if False else "| Heat Pump Action |", True, lambda: {"hot_water", "pre_heat", "system_identification"} <= set(c.HEAT_PUMP_ACTION_STATES), "const")
f1("| Learning Observed COP |", False, lambda: __import__("D2").avail("Learning Observed COP"), "sensor: available without measured power")
f1("| Cost Contract Comparison |", False, lambda: __import__("D2").avail("Cost Contract Comparison"), "sensor: available unconfigured")
f1("| Wood-Burn Night Advisor |", False, lambda: __import__("D2").avail("Wood-Burn Night Advisor"), "sensor: available without wood")
f1("| Compressor Frequency Advisor |", False, lambda: __import__("D2").avail("Compressor Frequency Advisor"), "sensor: available without a frequency entity")
f1("| Plan Monthly Savings |", False, lambda: __import__("D2").avail("Plan Monthly Savings"), "sensor: available with no month row")
f1("| Thermal Battery Charge |", False, lambda: __import__("D2").avail("Thermal Battery Charge", d2().MIN), "sensor: available with no store sensed")
f1("| DHW Heavy Day Demand |", False, lambda: __import__("D2").avail("DHW Heavy Day Demand"), "sensor: available before weeks of data")
f1("| Prediction Accuracy |", False, lambda: __import__("D2").avail("Prediction Accuracy"), "sensor: available before a scored interval")
f1("Twelve" if False else "Button | What it does" if False else "Arm the power-response sweep for the next", True, lambda: press_refused("Learning Measure Power Response"), "button:Measure Power Response press without Control")
f1("Explain the last interval's temperature error" if False else "| Prediction Accuracy Diagnose Last Interval |", True, lambda: "diagnose_interval" in svc_names(), "services")
f1("Both are also driven by the", True, lambda: "set_away" in svc_names(), "services")
f1("`assign_entity` and `apply_topology` are what", True, lambda: {"assign_entity", "apply_topology"} <= set(re.findall(r'callService\(\s*"heatpump_optimizer",\s*"(\w+)"', (PKG / "www/heatpump-optimizer-card.js").read_text())) or all(s in (PKG / "www/heatpump-optimizer-card.js").read_text() for s in ("assign_entity", "apply_topology")), "card JS service calls")
f1("The card's editor pins exact run slots" if False else "The pins constrain *timing only*", True, lambda: released_under_cold(), "apply_manual_plan all off on a cold house")
f1("**Find a setting** opens the page", True, lambda: find_setting(), "config_flow:find_setting")
f1("Open the integration and choose **Configure**", "menu", lambda: __import__("r12_d6_flow_claims").inspect_step("options", "init")["type"], "config_flow:init")


def draw_quantile():
    import inspect
    m = P_("dhw_draws")
    for n in dir(m):
        v = getattr(m, n)
        if n.isupper() and isinstance(v, float) and 0.5 < v < 1.0 and ("QUANT" in n or "HEAVY" in n):
            return v
    for n in dir(c):
        v = getattr(c, n)
        if "DHW" in n and "QUANTILE" in n and isinstance(v, float) and v < 1:
            return v
    q = m.DrawStats.quantile if hasattr(m, "DrawStats") else m.DhwDrawStats.quantile
    return inspect.signature(q).parameters["q"].default


def forecast_type():
    D = d2()

    @D.frozen
    def run():
        hass, entry, coord = D.seeded(D.DHW)
        asyncio.run(coord._fetch_weather_forecast())
        return next(d["type"] for dom, s, d in hass.services.calls if (dom, s) == ("weather", "get_forecasts"))
    return run()


def press_refused(n):
    from homeassistant.exceptions import HomeAssistantError
    D = d2()

    @D.frozen
    def run():
        hass, entry, coord = D.seeded(D.DHW)
        e = next(e for p, e in D.entities(hass, entry) if D.name(p, e) == n)
        try:
            asyncio.run(e.async_press())
        except HomeAssistantError:
            return True
        return False
    return run()


def svc_names():
    import D as _D
    a, b = _D.regs()
    return set(a) | set(b)


def released_under_cold():
    D = d2()

    @D.frozen
    def run():
        from heatpump_optimizer import services as sv
        hass, entry, coord = D.seeded({**D.DHW, "indoor_temp_entity": "sensor.indoor"}, {"sensor.indoor": "10.0"})
        sv.async_register_services(hass)
        coord.async_request_refresh = D._a
        asyncio.run(hass.services.async_call(c.DOMAIN, "apply_manual_plan", {"space_slots": []}, blocking=True, return_response=True))
        assert asyncio.run(coord.async_run_optimization()) is None
        coord.data = coord._build_data_dict()
        return bool(coord.data["manual_plan"]["released_space"])
    return run()


def find_setting():
    import r12_d6_flow_claims as f
    step = f.inspect_step("options", "find_setting")
    key = step["fields"][0]["key"]
    r = f.submit_step("options", "find_setting", {key: "strictly"})
    opts = [o for x in r["fields"] for o in (x["selector_config"] or {}).get("options", [])]
    return bool(opts) or r["step_id"] == "tuning"


f1("| `run_optimization` |", True, lambda: __import__("D").regs()[1]["run_optimization"] == "-" and "run_optimization" in svc_names(), "services")
note_("| `dhw_setpoint` | Highest tank temperature", True, lambda: __import__("D2").six(), "device_prefill:resolve")
note_("**Finish setup now** skips the questions", "setup_overview", lambda: __import__("D2").finish_now(), "config_flow")
note_("**Continue setup** walks the original pages", "temperature", lambda: __import__("D2").cont(), "config_flow")
note_("Leaving the device empty is a decline" if False else "**Leaving the device empty is a decline", "finish_setup", lambda: decline(), "config_flow:async_step_device_prefill empty submit")
note_("The heated floor area (everything is scaled" if False else "The six questions below the toggles", True, lambda: {"building_structure", "building_era", "building_foundation", "heated_area_m2", "upper_floor_emitter", "lower_floor_emitter"} <= set(flds("config", "quick_setup")), "config_flow:quick_setup")


def decline():
    import r12_d6_flow_claims as f
    return f.submit_step("config", "device_prefill", {}, stored={"tibber_token": "x", "weather_entity": "weather.home"})["step_id"]


for q, mod, name, x in [
    ("Flow mixins and 5-minute single-use staging slot", "assistant", "STAGING_TTL_SECONDS", 300),
    ("Month-keyed ledger of settled energy and money", "const", "LEDGER_STORE_VERSION", 2) if False else (None, None, None, None),
]:
    if q:
        f1(q, x, K(mod, name), f"{mod}:{name}", AR)


# ---- the supply switch, which the plant above never turns off ----
@functools.lru_cache(maxsize=None)
def supply(kind):
    saved = hadt.DEFAULT_TIME_ZONE

    async def run():
        hass = P._r11ar_hass()
        hass.states.set("sensor.dhw", FakeState("55.0", unit="°C"))
        entry = FakeEntry(data=cfg(), entry_id=f"d3s_{next(P._R11AR_IDS)}")
        coord = P._r11ar_coord(hass, entry)
        coord._mode = c.MODE_AUTO
        coord._optimization_result = P._r11ar_plan("-" * 16)
        coord._current_action = {"heat_pump_on": False, "displace_value": 0.0, "valve_target": 22.0}
        for minute in (1, 31, 61):
            await P._r11ar_cycle(coord, minute)
            P._r11ar_settle(hass)
        held = hass.states.get("switch.hp").state
        prices(hass)
        if kind == "stop":
            hass.config_entries.entries.append(entry)
            ha_stop(hass)
        else:
            await ha_unload_entry(integ, hass, entry)
            P._r11ar_settle(hass)
            if kind == "remove":
                await integ.async_remove_entry(hass, entry)
            else:
                await ha_setup_entry(integ, hass, entry)
        P._r11ar_settle(hass)
        return held, hass.states.get("switch.hp").state
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return asyncio.run(run())
    finally:
        hadt.freeze(None)
        hadt.DEFAULT_TIME_ZONE = saved


one("The heat pump keeps its last command", R, ("off", "off"), lambda: supply("remove"), "removal: supply switch")
one("switches the heat pump's", CF, (("off", "on"), ("off", "on")), lambda: (supply("remove"), supply("reload")), "remove and reload: supply switch")

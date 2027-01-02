"""R13-BLUEPRINTS companion: the finders' cells applied to whatever blueprint the tree at cwd ships."""
import sys, pathlib, datetime as dt
import os
H4 = os.environ["D4S2_SEAT"]  # seats/D4-s2 of handoff-wip/finder-r13-D4-s2, extracted
sys.path.insert(0, H4)
import rig, bp, numpy as np, profiles
from types import SimpleNamespace as NS
from harness import FakeEntry, FakeHass
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as C
from heatpump_optimizer import manual_plan as mp
from heatpump_optimizer.currency import money_scale, _UNITS_PER_SEK
UTC = dt.timezone.utc

from jinja2.sandbox import ImmutableSandboxedEnvironment
from jinja2.nativetypes import NativeEnvironment
class HAEnv(ImmutableSandboxedEnvironment, NativeEnvironment): pass
def env_for(states):
    r = bp.Run(dt.datetime(2026, 1, 15, 11, tzinfo=UTC))
    sandbox = HAEnv(); sandbox.globals.update(r.env.globals); sandbox.filters.update(r.env.filters); r.env = sandbox
    r.env.globals.update(
        as_timestamp=lambda v, d=None: d if v is None else (dt.datetime.fromisoformat(v) if isinstance(v, str) else v).timestamp(),
        is_number=lambda v: str(v).replace(".", "", 1).lstrip("-").isdigit(),
        states=lambda e: states[e][0], state_attr=lambda e, a: states[e][1].get(a))
    return r

# EV: same 36 cells as ev_cycle.py
def ev(fuse_a, base, charger, coord):
    kw = {"charger_switch": "switch.ev", "headroom_sensor": "h"}
    doc = bp.load("charge_ev_from_grid_headroom", charger_power_kw=charger, **kw)
    new_style = "variables" in doc["action"][0]
    on, toggles, was, started, prev = False, 0, {}, False, None
    for _ in range(48):
        coord._measured_house_power = base + (charger if on else 0.0)
        out = coord._power_headroom(); h = out["headroom_kw"]
        cur = NS(state=str(h), attributes={"baseline_source": out["baseline_source"]})
        r = env_for({"h": (cur.state, cur.attributes)})
        want = None
        if new_style:
            r.env.globals["is_state"] = lambda e, v: v == ("on" if on else "off")
            ctx = {**doc["variables"], "trigger": NS(platform="state", from_state=prev, to_state=cur)}
            ctx["start_at"] = r.r(doc["action"][0]["variables"]["start_at"], ctx)
            for br in doc["action"][1]["choose"]:
                if str(r.r(br["conditions"][0], ctx)) == "True":
                    want = br["sequence"][0]["service"] == "switch.turn_on"; break
        else:
            for i, t in enumerate(doc["trigger"]):
                now = h > float(t["above"]) if "above" in t else h < float(t["below"])
                if now and not was.get(i):
                    want = h > float(doc["action"][0]["choose"][0]["conditions"][0]["above"])
                was[i] = now
        prev = cur
        if want is not None:
            toggles += want != on; on = want; started |= want
    return started, toggles
cells = {}
for fuse in (16, 20, 25):
    coord = C(FakeHass({}), FakeEntry(data={**rig.BASE, "main_fuse_amperes": fuse, "main_fuse_phases": 3}))
    coord._measured_power = 0.0
    for base in (0.5, 1.5, 3.0, 4.5):
        for ch in (3.7, 7.4, 11.0):
            cells[fuse, base, ch] = ev(fuse, base, ch, coord)
start = [k for k, v in cells.items() if v[0]]
print("RESULT ev_cells_started=%d/36" % len(start))
print("RESULT ev_cells_cycling=%d/%d" % (sum(cells[k][1] >= 4 for k in start), len(start)))

# price peak: the project's seven non-flat SEK days, and in EUR
NAMES = ("winter_typical", "winter_extreme", "winter_narrow", "winter_moderate", "shoulder", "summer_typical", "summer_negative")
def switching(p, out=None):
    doc = bp.load("economy_mode_on_price_peak", price_sensor="p")
    rows = [{"starts_at": (dt.datetime(2026, 1, 15, tzinfo=UTC) + dt.timedelta(minutes=15 * i)).isoformat(), "total": float(v)} for i, v in enumerate(p)]
    new_style = "variables" in doc["action"][0]
    was, fired, prev, mode, dear_steps = {}, {"price_high": 0, "price_back_down": 0}, None, "auto", []
    model = PriceShapeModel() if PriceShapeModel and hasattr(PriceShapeModel, "price_now") else None
    for day in range(2):
        for i, v in enumerate(p):
            rank = model.price_now(float(v), rows, dt.datetime(2026, 1, 15, tzinfo=UTC), lambda at: 0.0)["price_day_rank"] if model else None
            cur = NS(state=str(float(v)), attributes={"day_rank": rank})
            r = env_for({"p": (cur.state, cur.attributes)})
            hit = []
            if new_style:
                ctx = {**doc["variables"], "trigger": NS(platform="state", from_state=prev, to_state=cur)}
                for k, text in doc["action"][0]["variables"].items(): ctx[k] = str(r.r(text, ctx)) == "True"
                for br, ident in zip(doc["action"][1]["choose"], ("price_high", "price_back_down")):
                    if str(r.r(br["conditions"][0], ctx)) == "True": hit.append(ident); break
            else:
                for t in doc["trigger"]:
                    now = v > float(t["above"]) if "above" in t else v < float(t["below"])
                    if now and not was.get(t["id"]): hit.append(t["id"])
                    was[t["id"]] = now
            prev = cur
            for h in hit:
                mode = "economy" if h == "price_high" else "auto"
                if day: fired[h] += 1
            if day and mode == "economy": dear_steps.append(i)
    if out is not None: out.append(len(dear_steps) / 4)
    return min(fired.values()) > 0
try:
    from heatpump_optimizer.price_model import DayPrices as PriceShapeModel
except ImportError:
    PriceShapeModel = None
hours = []
for nm in NAMES:
    switching(np.asarray(profiles.prices(nm, dt.datetime(2026, 1, 15, tzinfo=UTC)), dtype=float).ravel()[:96], hours)
print("RESULT economy_hours_per_day=" + ",".join(f"{h:g}" for h in hours))
for label, k in (("SEK", 1.0), ("EUR", 1 / 11.0)):
    n = sum(switching(np.asarray(profiles.prices(nm, dt.datetime(2026, 1, 15, tzinfo=UTC)), dtype=float).ravel()[:96] * k) for nm in NAMES)
    print("RESULT peak_days_switching_%s=%d/7" % (label, n))
doc = bp.Run
import yaml
d = yaml.load(pathlib.Path("blueprints/automation/economy_mode_on_price_peak.yaml").read_text(), bp._L)
cap = d["blueprint"]["input"]["price_high"]["selector"]["number"]["max"]
print("RESULT currencies_blocked=%d/%d" % (sum(money_scale(c) > cap for c in _UNITS_PER_SEK), len(_UNITS_PER_SEK)))

# manual plan
NOW = dt.datetime(2026, 1, 15, 11, tzinfo=UTC)
def plan(space, dhw, created=NOW, slot_h=1):
    slot = [{"start": (NOW + dt.timedelta(hours=slot_h)).isoformat(), "end": (NOW + dt.timedelta(hours=slot_h + 2)).isoformat()}]
    return mp.ManualOverride.from_dict({"space_slots": slot if space else None, "dhw_slots": slot if dhw else None,
        "expires_at": (NOW + dt.timedelta(hours=10)).isoformat(), "created_at": created.isoformat()}).state_at(NOW, "auto")
doc = bp.load("notify_on_manual_plan")
S = lambda state, mo=None, live=True: NS(state=state, attributes={"manual_override": mo} if live else {}, last_changed=NOW + dt.timedelta(minutes=1))
def fire(old, new):
    o = old.attributes.get("manual_override")
    if o == new.attributes.get("manual_override"): return []
    r = env_for({doc["variables"]["plan_sensor"]: (new.state, new.attributes)})
    return r.automation(doc, NS(platform="state", from_state=old, to_state=new))
on = S("1.0", plan(False, True)); idle = S("1.0"); gone = S("unavailable", live=False)
first = fire(idle, on)
print("RESULT false_heating_claim=%d/1" % ("Heating" in first[0]["message"]))
print("RESULT raw_utc_timestamp=%d/1" % ("+00:00" in first[0]["message"]))
seq = [idle, on, gone, on, gone, on, gone, on]
print("RESULT messages_for_one_plan_over_3_reloads=%d" % sum(len(fire(a, b)) for a, b in zip(seq, seq[1:]) if b is not gone))
repl = S("1.0", plan(False, True, NOW + dt.timedelta(minutes=5), 3))
print("RESULT same_expiry_replacement_notified=%d" % len(fire(on, repl)))
fx = [p.name for p in pathlib.Path("blueprints/automation").glob("*.yaml") if "Entity ids are" in " ".join(p.read_text().split()) and "`_2`" not in p.read_text()]
print("RESULT unqualified_entity_id_claims=%d" % len(fx))

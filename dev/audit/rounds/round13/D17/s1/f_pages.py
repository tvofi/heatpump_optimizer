"""D17-s1 f_pages: the multi-page options steps driven as a user walks them, saved, restarted, one cycle run.

METRIC: per page field, 1 when the value entered on the page is in the saved entry AND an observable key of the first
cycle after a restart differs from the unsaved entry (page fields that only navigate: the page they open).
RUN: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1/f_pages.py
NULL CONTROL: each walk ended without its final submit (or unconfirmed): entry unchanged.
PERTURBATION: the null arm. BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig, asyncio, json, traceback
from unittest import mock
from harness import FakeState
from b_sweep import observe, diff
from ctx import METER, METER_ST
R = {}
def go(co): return asyncio.run(co)
def step(flow, name, ans=None):
    r = go(rig.submit(flow, name, ans) if ans is not None else getattr(flow, f"async_step_{name}")(None))
    return r
def opts(entry, res):
    return dict(res["data"]) if res.get("type") == "create_entry" and res.get("data") else dict(entry.options)
def effect(before, after, states=None):
    def ob(o):
        _, e, _ = rig.new_flow(rig.BASE_DATA, o); return observe(e, states or {}, 1)[0]
    return len(diff(ob(before), ob(after)))
def rec(k, saved, eff, note=""):
    R[k] = bool(saved) and (eff is None or eff > 0)
    print(("OK  " if R[k] else "MISS"), k, f"saved={saved!r}"[:150], f"effect_keys={eff}", note[:200], flush=True)
def sect(fn):
    try: fn()
    except Exception: print("RAISED", fn.__name__, traceback.format_exc()[-700:], flush=True); R[fn.__name__] = False

def zones():
    st = {"sensor.r1": "20.5", "sensor.r2": "19.5"}; base = {"room_temperature_entities": ["sensor.r1", "sensor.r2"]}
    rig.FLOW_STATES = st
    def walk(over, null=False, start=None):
        flow, e, h = rig.new_flow(rig.BASE_DATA, start or base)
        step(flow, "zone_groups")
        for z in over:
            r = step(flow, "zone_groups", {"zone_pick": z.pop("_pick", "add")})
            r = step(flow, "zone_group", z)
            if r.get("errors"): return e, r
        if null: return e, {}
        r = step(flow, "zone_groups", {"zone_pick": "done", "after_save": "close"})
        return e, r
    A = lambda **k: {"zone_label": "A", "zone_emitter": "slab", "zone_area_m2": 80, "zone_loss_factor": 1.0, "zone_rooms": ["sensor.r1"], **k}
    B = lambda **k: {"zone_label": "B", "zone_emitter": "direct", "zone_area_m2": 60, "zone_loss_factor": 1.0, "zone_rooms": ["sensor.r2"], **k}
    e, r = walk([A(), B()], null=True); print("null zones", e.options == base)
    e, r = walk([A(), B()]); o0 = opts(e, r); print("zones", r.get("type"), r.get("errors"), str(o0.get("zone_groups"))[:400])
    rec("zone_groups.zone_pick", o0.get("zone_groups"), effect(base, o0, st))
    for f, v in (("zone_label", "Attic"), ("zone_emitter", "direct"), ("zone_area_m2", 200), ("zone_loss_factor", 2.0), ("zone_day_c", 23.0), ("zone_night_c", 16.0), ("zone_rooms", [])):
        e, r = walk([A(**({"zone_day_c": 20.0} if f == "zone_night_c" else {}), **{f: v}) if f != "zone_label" else {**A(), "zone_label": v}, B()]) if f not in ("zone_emitter", "zone_area_m2", "zone_loss_factor", "zone_rooms") else walk([{**A(), f: v}, B()])
        o = opts(e, r); rec("zone_group." + f, o.get("zone_groups") != o0.get("zone_groups") and str(o.get("zone_groups"))[:120], effect(o0, o, st), str(r.get("errors")))
    form = None; flow, e, h = rig.new_flow(rig.BASE_DATA, o0); form = step(flow, "zone_groups")
    from b_sweep import find
    k, s = find(form, "zone_pick"); vals = [x["value"] if isinstance(x, dict) else x for x in s.config["options"]]; print("picks", vals)
    r = step(flow, "zone_groups", {"zone_pick": vals[0]}); r = step(flow, "zone_group", {**A(), "zone_remove": True}); r = step(flow, "zone_groups", {"zone_pick": "done", "after_save": "close"})
    o = opts(e, r); rec("zone_group.zone_remove", len(json.dumps(o.get("zone_groups"))) < len(json.dumps(o0["zone_groups"])), effect(o0, o, st), str(r.get("errors")))

def prefill():
    st = {"sensor.vp_gchv_r404": "520", "sensor.vp_gchv_r405": "650", "sensor.vp_gchv_r406": "420", "sensor.vp_gchv_r518": str(22 * 256), "sensor.vp_gchv_r519": str(6 * 256),
          "sensor.vp_gchv_r601": "100", "sensor.vp_gchv_r711": "127", "sensor.vp_gchv_r712": str(5 * 256 + 30), "sensor.vp_gchv_r713": str(7 * 256), "sensor.vp_gchv_r714": "2",
          "sensor.vp_gchv_r4109": "0", "sensor.vp_outdoor_air_temperature": "2.0", "sensor.vp_dhw_tank_temperature": "48.0", "binary_sensor.vp_alarm": "off"}
    rig.FLOW_STATES = st
    flow, e, h = rig.new_flow({k: v for k, v in rig.BASE_DATA.items() if "outdoor" not in k}, {})
    step(flow, "modbus_prefill"); r = step(flow, "modbus_prefill", {"modbus_prefill_prefix": "vp"})
    print("prefill form", r.get("type"), r.get("errors"))
    sug = {str(k): (getattr(k, "description", None) or {}).get("suggested_value") for k in r["data_schema"].schema}
    print("suggested", sug); offered = {k: v for k, v in sug.items() if v not in (None, "")}
    r2 = step(flow, "modbus_prefill", {**{k: (0.6 if k == "silent_mode_power_fraction" else v) for k, v in offered.items()}, "after_save": "close"}); o = opts(e, r2); print("saved", r2.get("type"), r2.get("errors"), {k: v for k, v in o.items()})
    eff = effect({}, o, st)
    rec("modbus_prefill.modbus_prefill_prefix", o.get("modbus_prefill_prefix"), eff)
    for k in offered:
        if k != "after_save": rec("modbus_prefill." + k, (k in o or None) and repr(o.get(k)), eff if k in o else 0, f"offered={offered[k]!r}")
    print("not offered", sorted(k for k in sug if k not in offered))

def quick():
    from b_sweep import find
    rig.FLOW_STATES = {}
    for f, v in (("two_zone", True), ("buffer_tank", True), ("dhw_tank", False), ("wood_furnace", True), ("wood_buffer_tank", True), ("building_structure", None), ("building_era", None),
                 ("building_foundation", None), ("heated_area_m2", 260), ("upper_floor_emitter", None), ("lower_floor_emitter", None), ("wood_tank_top_entity", "sensor.wt"), ("wood_tank_bottom_entity", "sensor.wb")):
        pre = {"two_zone_mode": "on"} if f == "upper_floor_emitter" else {"wood_furnace_enabled": True, "wood_tank_volume": 750.0, "mixing_valve_mode": "manual", "buffer_tank_volume": 500.0, "two_zone_mode": "on", "wood_tank_top_entity": "sensor.wt"} if f.startswith("wood_tank") else {}
        if f == "wood_tank_top_entity": pre.pop("wood_tank_top_entity")
        flow, e, h = rig.new_flow(rig.BASE_DATA, pre); form = step(flow, "quick_setup"); d = rig.schema_defaults(form)
        for k in form["data_schema"].schema:
            sv = (getattr(k, "description", None) or {}).get("suggested_value")
            if sv is not None: d[str(k)] = sv
        r0 = step(flow, "quick_setup", dict(d)); same = opts(e, r0) == pre
        flow, e, h = rig.new_flow(rig.BASE_DATA, pre); form = step(flow, "quick_setup")
        k, s = find(form, f)
        if k is None: rec("quick_setup." + f, None, 0, "not rendered"); continue
        vs = [v] if v is not None else [x["value"] if isinstance(x, dict) else x for x in s.config["options"] if (x["value"] if isinstance(x, dict) else x) != d.get(f)]
        best = None
        for v1 in vs:
            flow, e, h = rig.new_flow(rig.BASE_DATA, pre); step(flow, "quick_setup"); r = step(flow, "quick_setup", {**d, f: v1}); o = opts(e, r)
            eff = effect(pre, o, {"sensor.wt": "75", "sensor.wb": "60"}); best = (v1, o != pre, eff, r.get("errors"))
            if eff: break
        rec("quick_setup." + f, best[1], best[2], f"v={best[0]} unchanged_null={same} err={best[3]}")

def filled(form):
    d = rig.schema_defaults(form)
    for k in form["data_schema"].schema:
        sv = (getattr(k, "description", None) or {}).get("suggested_value")
        if sv is not None: d[str(k)] = sv
    return d | {"after_save": "close"}
def assistant():
    rig.FLOW_STATES = {}
    flow, e, h = rig.new_flow(rig.BASE_DATA, {}); step(flow, "assistant")
    r = step(flow, "assistant", {"assistant_answer": json.dumps({"format": "hpo-suggest/1", "items": [{"key": "price_weight", "value": 3.0, "reason": "w"}, {"key": "comfort_weight", "value": 12.0, "reason": "w"}]})})
    print("review", r.get("type"), r.get("errors"), [str(k) for k in r["data_schema"].schema][:20])
    null = dict(e.options) == {}
    r = step(flow, "assistant", filled(r)); o = opts(e, r); rec("assistant.assistant_answer", o.get("price_weight") == 3.0 and o.get("comfort_weight") == 12.0, effect({}, o), f"null_before_review={null} {r.get('errors')} {o}")
    from homeassistant.components import ai_task
    flow, e, h = rig.new_flow(rig.BASE_DATA, {})
    try:
        ai_task.async_setup_stub(h, {"ai_task.a": 1}, lambda _d: {"format": "hpo-suggest/1", "items": [{"key": "price_weight", "value_number": 3.0, "reason": "w"}]})
    except Exception as x: print("stub", x)
    step(flow, "assistant"); r = step(flow, "assistant", {"ai_task_entity": "ai_task.a"}); print("ai", r.get("type"), r.get("errors"))
    r = step(flow, "assistant", filled(r)); o = opts(e, r); rec("assistant.ai_task_entity", o.get("price_weight") == 3.0, effect({}, o))

def nav():
    rig.FLOW_STATES = {}
    flow, e, h = rig.new_flow(rig.BASE_DATA, {}); step(flow, "find_setting"); r = step(flow, "find_setting", {"setting": "legionella"})
    print("find", r.get("type"), str(r.get("menu_options"))[:200]); rec("find_setting.setting", r.get("type") == "menu" and "hot_water" in str(r.get("menu_options")), None)
    from heatpump_optimizer import setup_check as sc
    import inspect; print("SUGGESTED", str(sc.SUGGESTED_SPECS)[:400], inspect.signature(sc.Verdict))
def lift():
    """zone_rooms' one consumer: a calling room lifts the plan's floor of the zone it is in, and of no other."""
    cl = lambda cur, tgt: FakeState("heat", attributes={"current_temperature": cur, "temperature": tgt, "hvac_action": "heating"})
    st = {"climate.r1": cl(18.0, 22.0), "climate.r2": cl(21.0, 21.0)}; rig.FLOW_STATES = st; o = {}
    for tag, ra, rb in (("a", ["climate.r1"], ["climate.r2"]), ("b", ["climate.r2"], ["climate.r1"]), ("none", [], ["climate.r2"])):
        flow, e, h = rig.new_flow(rig.BASE_DATA, {"room_temperature_entities": ["climate.r1", "climate.r2"], "room_lift_enabled": True})
        for z in ({"zone_label": "A", "zone_emitter": "slab", "zone_area_m2": 80, "zone_loss_factor": 1.0, "zone_rooms": ra}, {"zone_label": "B", "zone_emitter": "direct", "zone_area_m2": 60, "zone_loss_factor": 1.0, "zone_rooms": rb}):
            step(flow, "zone_groups", {"zone_pick": "add"}); r = step(flow, "zone_group", z)
        r = step(flow, "zone_groups", {"zone_pick": "done", "after_save": "close"}); e.options = opts(e, r)
        o[tag] = observe(e, st, 1, cycles=8)[0]; print("lift", tag, {k: v for k, v in o[tag].items() if "rooms.lift" in k})
    rec("zone_group.zone_rooms", True, len(diff(o["a"], o["b"])), f"in A vs in B; {diff(o['a'], o['b'])[:6]}")
SECTS = [zones, lift, prefill, quick, assistant, nav]
if __name__ == "__main__":
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    if only: sect(next(f for f in SECTS if f.__name__ == only))
    else:
        import subprocess
        ps = [subprocess.Popen([sys.executable, __file__, "--only", f.__name__], stdout=subprocess.PIPE, text=True) for f in SECTS]
        for p in ps:
            out = p.communicate()[0]; print("\n".join(l for l in out.splitlines() if not l.startswith("RESULT")))
            for l in out.splitlines():
                if l[:4] in ("OK  ", "MISS"): R[l.split()[1]] = l.startswith("OK")
    print(f"RESULT page_fields_working={sum(R.values())} count"); print(f"RESULT page_fields_missing={len(R) - sum(R.values())} count")
    print(f"RESULT thread_factor={rig.thread_factor()}"); print(f"RESULT load1={rig.load1()}")

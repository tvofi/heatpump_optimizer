"""D17-s1 t_zones: a zone proposal driven through the assistant's review, and whether comfort temperatures can be proposed there.

METRIC: targets_changed = stored zone comfort targets (day_c, night_c) that differ after an assistant reply is approved at the review page's defaults.
KEY: entry.options after the save and the plan of a coordinator built from it, never the reply's text.
RUN: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1/t_zones.py
EXPECTED: targets_changed=2, exact. Hooks zone_answers.suggested_answers through the options flow.
PERTURBATION: day_c and night_c taken out of zone_answers._SUGGESTED_KEYS and SUGGESTED_RANGES: to zero (reply refused).
NULL CONTROL: the same reply with the zones' own targets: 0; the house's own comfort temperature proposed: refused, 0.
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: Linux x86_64, 4 CPU.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig, json
from f_pages import step, opts, filled
from heatpump_optimizer import zone_answers as za
ROOMS = {"room_temperature_entities": ["sensor.r1", "sensor.r2"]}; ST = {"sensor.r1": "21.0", "sensor.r2": "21.0"}; rig.FLOW_STATES = dict(ST)
def reply(key, value): return {"assistant_answer": json.dumps({"format": "hpo-suggest/1", "items": [{"key": key, "value": value, "reason": "w"}]})}
def propose(options, value, key="zone_groups", tick=None):
    """(options after the review, review text, errors, the page's own text)"""
    flow, e, h = rig.new_flow(rig.BASE_DATA, options); f0 = step(flow, "assistant"); r = step(flow, "assistant", reply(key, value))
    ph = str(r.get("description_placeholders")); ans = filled(r); shown = key in ans
    if not shown: return dict(opts(e, r)), ph, (r.get("errors"), "not offered"), str(f0.get("description_placeholders"))
    if tick is not None: ans[key] = tick
    r2 = step(flow, "assistant", ans); return dict(opts(e, r2)), ph, (r2.get("errors"), r2.get("type")), str(f0.get("description_placeholders"))
def by_hand(zones):
    flow, e, h = rig.new_flow(rig.BASE_DATA, ROOMS); step(flow, "zone_groups")
    for z in zones: step(flow, "zone_groups", {"zone_pick": "add"}); step(flow, "zone_group", z)
    return dict(opts(e, step(flow, "zone_groups", {"zone_pick": "done", "after_save": "close"})))
def plan(o):
    _, e, _ = rig.new_flow(rig.BASE_DATA, o); h, c = rig.build_coord(e, ST); d = rig.run_cycles(c, 1)
    return dict(kwh=round(sum(d["horizon"]["space_power"]) / 4, 2), cost=round(d["predicted_cost"], 3), zones=len(c._thermal_model.params.zone_groups))
tg = lambda o: [(z.get("comfort_day_c"), z.get("comfort_night_c")) for z in o.get("zone_groups") or []]
moved = lambda a, b: sum(x != y for p, q in zip(tg(a), tg(b)) for x, y in zip(p, q))
ok = {}
def rec(k, v, note=""): ok[k] = bool(v); print("OK  " if v else "FAIL", k, str(note)[:600], flush=True)
NEW = [{"label": "Down", "rooms": [1], "emitter": "slab", "area_m2": 80}, {"label": "Up", "rooms": [2], "emitter": "direct", "area_m2": 60, "loss_factor": 1.5}]
HAND = by_hand([{"zone_label": "Down", "zone_emitter": "slab", "zone_area_m2": 80, "zone_loss_factor": 1.0, "zone_rooms": ["sensor.r1"]}, {"zone_label": "Up", "zone_emitter": "direct", "zone_area_m2": 60, "zone_loss_factor": 1.5, "zone_rooms": ["sensor.r2"]}])
o, ph, err, _ = propose(ROOMS, NEW); rec("ticked_saves_as_by_hand", o.get("zone_groups") and o["zone_groups"] == HAND.get("zone_groups"), (err, o.get("zone_groups")))
base, pa, ph_ = plan(ROOMS), plan(o), plan(HAND); rec("plan_after_restart_as_by_hand", pa == ph_ and pa["zones"] == 2 and pa != base, (base, pa, ph_))
u, _, err, _ = propose(ROOMS, NEW, tick=False); rec("unticked_keeps_house", not u.get("zone_groups"), err)
THREE = [{"label": "All", "rooms": [1, 2], "area_m2": 100}]
k, _, err, _ = propose(o, THREE, tick=False); rec("unticked_keeps_stored_zones", k["zone_groups"] == o["zone_groups"], err)
w, _, err, _ = propose(o, THREE); rec("ticked_replaces_whole_list", len(w["zone_groups"]) == 1, err)
b, t, err, _ = propose(ROOMS, [{"label": "x", "rooms": [], "emitter": "none", "area_m2": 9, "day_c": 12}]); rec("unusable_list_writes_nothing", not b.get("zone_groups"), (err, t[:200]))
n, _, err, _ = propose({}, [{"label": "x", "area_m2": 9}]); rec("no_room_thermometers_not_offered", not n.get("zone_groups"), err)
_, _, _, txt = propose(o, THREE, tick=False); rec("prompt_has_no_room_ids", len(txt) > 200 and "zone_groups" in txt and "sensor.r1" not in txt and "Down" not in txt, len(txt))
# comfort temperatures "are never proposed"
S = by_hand([{"zone_label": "Down", "zone_emitter": "slab", "zone_area_m2": 80, "zone_loss_factor": 1.0, "zone_rooms": ["sensor.r1"], "zone_day_c": 21.0, "zone_night_c": 19.0}, {"zone_label": "Up", "zone_emitter": "direct", "zone_area_m2": 60, "zone_loss_factor": 1.0, "zone_rooms": ["sensor.r2"], "zone_day_c": 21.0, "zone_night_c": 19.0}])
Z = lambda **k: [{"zone": 1, "rooms": [1], "emitter": "slab", "area_m2": 80, "day_c": 21, "night_c": 19, **k}, {"zone": 2, "rooms": [2], "emitter": "direct", "area_m2": 60, "day_c": 21, "night_c": 19}]
print("stored targets", tg(S)); same, _, err, _ = propose(S, Z()); null = moved(S, same)
c, t, err, txt = propose(S, Z(day_c=25, night_c=24)); hit = moved(S, c); print("COMFORT", tg(c), err, t[-420:]); print("plan before", plan(S), "after", plan(c))
drop = [{q: v for q, v in z.items() if q not in ("day_c", "night_c")} for z in Z()]; m, t2, err, _ = propose(S, drop); lost = moved(S, m); print("OMITTED", tg(m), err, t2[-300:])
house = "comfort_temp_day"; from heatpump_optimizer import const
house = getattr(const, "CONF_COMFORT_TEMP_DAY", house); hc, t3, err, _ = propose(ROOMS, 25.0, key=house); print("HOUSE", house, hc.get(house), err, t3[-200:]); rec("house_comfort_refused", hc.get(house) is None, err)
import re; print("PROMPT on day_c:", [txt[max(0, i.start() - 200):i.end() + 200] for i in re.finditer("day_c|comfort temp", txt)][:4])
K, R = za._SUGGESTED_KEYS, dict(za.SUGGESTED_RANGES); za._SUGGESTED_KEYS = K - {"day_c", "night_c"}
for q in ("day_c", "night_c"): za.SUGGESTED_RANGES.pop(q)
p, _, err, _ = propose(S, Z(day_c=25, night_c=24)); pert = moved(S, p); print("PERTURBED", tg(p), err); za._SUGGESTED_KEYS = K; za.SUGGESTED_RANGES.update(R)
print(f"RESULT zones_held={sum(ok.values())} count"); print(f"RESULT zones_failed={len(ok) - sum(ok.values())} count")
print(f"RESULT targets_changed={hit} count"); print(f"RESULT targets_changed_perturbed={pert} count"); print(f"RESULT targets_changed_null={null} count"); print(f"RESULT targets_dropped_when_omitted={lost} count")
print(f"RESULT thread_factor={rig.thread_factor()}"); print(f"RESULT load1={rig.load1()}"); print("RESULT swapins=0 count (not sampled: count metric)")

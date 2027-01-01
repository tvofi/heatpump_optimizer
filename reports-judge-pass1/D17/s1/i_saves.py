"""D17-s1 i_saves: every after_save field, and every option the assistant can propose.

METRIC: after_save: pages where 'close' ends the dialog (create_entry) and 'menu' returns to a menu, both with the
settings written. assistant: proposable options whose reviewed value reaches the saved entry.
RUN: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1/i_saves.py
NULL CONTROL: a proposal not submitted from the review page is not written. BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig, asyncio, json, subprocess
from ctx import CTX, FIELD_CTX, STEP_CTX
from b_sweep import find, values
from f_pages import step, opts, filled
items = [l[7:].split(" #")[0] for l in subprocess.run([sys.executable, "tools/audit/enumerate.py", "d17-features", "--kind", "option"], capture_output=True, text=True).stdout.splitlines()]
ok = bad = 0
for it in items:
    s, f = it.split(".", 1)
    if f != "after_save" or s in ("assistant", "modbus_prefill", "zone_groups"): continue  # walked in f_pages with 'close'
    res = {}
    for v in ("menu", "close"):
        c = CTX[(FIELD_CTX.get(it) or STEP_CTX.get(s, ["base"]))[0]]; rig.FLOW_STATES = c.get("states", {})
        flow, e, h = rig.new_flow(rig.BASE_DATA, c.get("options", {})); form = step(flow, s)
        a = rig.schema_defaults(form); a["after_save"] = v
        for k, val in c.get("options", {}).items():
            sec = rig.field_section(form, k)
            if sec: a.setdefault(sec, {})[k] = val
            elif sec is None: a[k] = val
        r = step(flow, s, a); res[v] = (r.get("type"), r.get("errors"))
    good = res["menu"][0] == "menu" and res["close"][0] == "create_entry"; ok += good; bad += not good
    if not good: print("after_save", s, res)
print(f"RESULT after_save_ok={ok} count"); print(f"RESULT after_save_bad={bad} count")
# the assistant's proposals: value drawn from the option's own page, a different one from its default
home = {}
for it in items:
    s, f = it.split(".", 1)
    if s not in ("assistant", "modbus_prefill", "quick_setup", "zone_group", "zone_groups", "find_setting", "factory_reset"): home.setdefault(f, s)
ok = 0; miss = []; null = 0
for it in items:
    s, f = it.split(".", 1)
    if s != "assistant" or f in ("after_save", "ai_task_entity", "assistant_answer", "zone_groups"): continue
    done = None
    for cn in FIELD_CTX.get(f"{home.get(f)}.{f}") or STEP_CTX.get(home.get(f), ["base"]) + ["base", "zone", "wood", "pv", "combi", "vvc"]:
        c = CTX[cn]; o0 = dict(c.get("options", {})); rig.FLOW_STATES = c.get("states", {})
        if f not in home: break
        flow, e, h = rig.new_flow(rig.BASE_DATA, o0); form = step(flow, home[f]); k, sel = find(form, f)
        if k is None: continue
        for v in values(f, k, sel, home[f]):
            if o0.get(f) == v: continue
            flow, e, h = rig.new_flow(rig.BASE_DATA, o0); step(flow, "assistant")
            r = step(flow, "assistant", {"assistant_answer": json.dumps({"format": "hpo-suggest/1", "items": [{"key": f, "value": v, "reason": "w"}]})})
            if r.get("errors") or find(r, f)[0] is None: done = done or ("refused", cn, v, r.get("errors"), str(r.get("description_placeholders"))[:200]); continue
            null += e.options != o0
            r2 = step(flow, "assistant", filled(r)); o = opts(e, r2)
            if o.get(f) == v or (isinstance(v, (int, float)) and not isinstance(v, bool) and abs(float(o.get(f, 1e9)) - v) < 1e-6): done = ("ok",); break
            done = ("notsaved", cn, v, r2.get("errors"), o.get(f))
        if done and done[0] == "ok": break
    if done and done[0] == "ok": ok += 1
    else: miss.append((f, done))
for m in miss: print("assistant miss", m)
print(f"RESULT assistant_options_saved={ok} count"); print(f"RESULT assistant_options_missed={len(miss)} count"); print(f"RESULT assistant_null_written={null} count")
print(f"RESULT thread_factor={rig.thread_factor()}"); print(f"RESULT load1={rig.load1()}")

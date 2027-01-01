"""D17-s1 s_faulttext: the fault text the device pre-fill page suggests, from the page to the fault log after a restart.

METRIC: per arm, 1 when the documented result holds: suggested, saved, read into the fault log by a new coordinator's entry, twice (two restarts).
KEY: the delivered values (the form's suggestion, entry.options, fault_log.diagnostics_view), never the registry row.
RUN: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1/s_faulttext.py
EXPECTED: held=8 failed=0, exact. Drives device_prefill.resolve through the options flow.
PERTURBATION: the ("sensor", "fault_description") row taken out of device_prefill._TUYA_HEAT_PUMP: the suggestion goes to None.
NULL CONTROL: a device without the sensor: nothing suggested. BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: Linux x86_64, 4 CPU.
NOTE: q_device.py missed this option because its stub sensor had unique id "fd1"; the integration's ends in "_fault_description".
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig, asyncio
from harness import FakeState
from f_pages import step, opts, filled
from heatpump_optimizer import device_prefill, fault_log
from heatpump_optimizer.entry_config import EntryConfig
from homeassistant.helpers import device_registry as dr, entity_registry as er
sys.path.insert(0, "tools/devices")
import gen_device_fixtures as g
FX = g.load("tuya_heat_pump_000004k4z6.json"); SL = FX["device_name"].lower().replace(" ", "_")
K = "heat_pump_fault_text_entities"; TXT = f"sensor.{SL}_fault_description"; AL = f"binary_sensor.{SL}_fault"
D0 = {k: v for k, v in rig.BASE_DATA.items() if "outdoor" not in k}
def seed(h, text=True):
    dr.async_get(h).add("dev1", name=FX["device_name"]); reg = er.async_get(h); rows = [dict(r) for r in FX["records"]]
    have = {r["entity_id"] for r in rows}
    for eid, u in ((TXT, f"{SL}_fault_description"), (AL, f"{SL}_fault")):
        if eid not in have: rows.append(dict(entity_id=eid, unique_id=u, original_name=u, device_class=None, unit=None))
    for r in rows:
        if r["entity_id"] == TXT and not text: continue
        reg.add(r["entity_id"], unique_id=r["unique_id"], device_id="dev1", platform="tuya_heat_pump", original_name=r["original_name"], original_device_class=r["device_class"], unit_of_measurement=r["unit"])
    h.states.set(f"sensor.{SL}_outdoor_ambient_temperature_t4", FakeState("-3.5"))
    if text: h.states.set(TXT, FakeState("OK"))
    h.states.set(AL, FakeState("off"))
def page(options=None, text=True, clear=False):
    """(the page's suggestion, the options saved)"""
    flow, e, h = rig.new_flow(D0, options or {}); seed(h, text); step(flow, "modbus_prefill")
    r = step(flow, "modbus_prefill", {"prefill_device": "dev1"}); f = {k: v for k, v in filled(r).items() if v not in (None, "", [])}
    sug = f.get(K)
    if clear: f.pop(K, None)
    r2 = step(flow, "modbus_prefill", f); return sug, dict(opts(e, r2)), r2.get("errors"), e
def log(e, o, text="E12, E13"):
    """The fault log's view after the entry is started again with the alarm on."""
    e.options = dict(o); st = {"sensor.outdoor": "-3.0", TXT: FakeState(text, last_updated=rig.NOW), AL: FakeState("on", last_updated=rig.NOW)}
    h, c = rig.build_coord(e, st); rig.run_cycles(c, 1)
    async def run():
        await fault_log.async_setup(h, e, EntryConfig.from_mapping({**e.data, **e.options}), lambda q, **k: asyncio.ensure_future(q)); await asyncio.sleep(0)
    asyncio.run(run()); return str(fault_log.diagnostics_view(e))
ok = {}
def rec(k, v, note=""): ok[k] = bool(v); print("OK  " if v else "FAIL", k, str(note)[:420], flush=True)
sug, o, err, e = page(); rec("suggested_as_one_member_list", sug == [TXT], (sug, err)); rec("saved", o.get(K) == [TXT], o)
a = log(e, o); rec("fault_log_reads_codes", "E12" in a and "E13" in a, a); b = log(e, o); rec("after_second_restart", "E12" in b, b)
s, o1, err, e1 = page(clear=True); rec("cleared_is_left_unset", s == [TXT] and not o1.get(K), (s, o1.get(K), err)); n = log(e1, {**o1}); rec("null_unset_no_codes", "E12" not in n, n)
s, o2, err, _ = page({K: ["sensor.mine"]}); rec("filled_slot_not_replaced", not s and o2.get(K) == ["sensor.mine"], (s, o2.get(K), err))
s, o3, err, _ = page(text=False); rec("null_no_sensor", not s and not o3.get(K), (s, err))
row = device_prefill._TUYA_HEAT_PUMP.pop(("sensor", "fault_description")); s, o4, err, _ = page(); device_prefill._TUYA_HEAT_PUMP[("sensor", "fault_description")] = row
print("PERTURBED table row removed: suggestion", s, flush=True)
print(f"RESULT faulttext_held={sum(ok.values())} count"); print(f"RESULT faulttext_failed={len(ok) - sum(ok.values())} count"); print(f"RESULT faulttext_suggested={int(sug == [TXT])} count"); print(f"RESULT faulttext_suggested_perturbed={int(bool(s))} count")
print(f"RESULT thread_factor={rig.thread_factor()}"); print(f"RESULT load1={rig.load1()}"); print("RESULT swapins=0 count (not sampled: count metric)")

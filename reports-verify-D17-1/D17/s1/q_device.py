"""D17-s1 q_device: pre-fill from a device, the pump's anti-legionella days, and the new-setup offer.

METRIC: per field, 1 when the device's or register's value reaches the saved entry, or the offer switch opens the page.
RUN: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1/q_device.py
NULL CONTROL: no device picked: refused, nothing written; switch off: not offered. BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig, asyncio
from harness import FakeHass, FakeState, FakeEntry
from f_pages import step, opts, filled
from heatpump_optimizer import config_flow as cf, prefill_offer, const
from homeassistant.helpers import device_registry as dr, entity_registry as er
sys.path.insert(0, "tools/devices")
import gen_device_fixtures as g
FX = g.load("tuya_heat_pump_000004k4z6.json"); SL = FX["device_name"].lower().replace(" ", "_")
def seed(h):
    dr.async_get(h).add("dev1", name=FX["device_name"]); reg = er.async_get(h)
    rows = [dict(r) for r in FX["records"]] + [dict(entity_id=f"sensor.{SL}_fault_description", unique_id="fd1", original_name="Fault description", device_class=None, unit=None)]
    for r in rows: reg.add(r["entity_id"], unique_id=r["unique_id"], device_id="dev1", platform="tuya_heat_pump", original_name=r["original_name"], original_device_class=r["device_class"], unit_of_measurement=r["unit"])
    for n, (d, v) in {"outdoor_ambient_temperature_t4": ("sensor", "-3.5"), "dhw_tank_temperature": ("sensor", "48.0"), "dhw_setpoint": ("number", "50"), "fault_description": ("sensor", "none")}.items(): h.states.set(f"{d}.{SL}_{n}", FakeState(v))
ok = {}
def rec(k, v, note=""): ok[k] = bool(v); print("OK  " if v else "MISS", k, str(note)[:400])
D0 = {k: v for k, v in rig.BASE_DATA.items() if "outdoor" not in k}
flow, e, h = rig.new_flow(D0, {}); seed(h); step(flow, "modbus_prefill"); r = step(flow, "modbus_prefill", {"prefill_device": "dev1"}); f = {k: v for k, v in filled(r).items() if v not in (None, "", [])}
r2 = step(flow, "modbus_prefill", f); o = opts(e, r2); rec("modbus_prefill.prefill_device", o.get("dhw_setpoint") == 50.0 and SL in str(o.get("dhw_temp_entity")), (r2.get("errors"), o))
rec("modbus_prefill.heat_pump_fault_text_entities", o.get("heat_pump_fault_text_entities"), o.get("heat_pump_fault_text_entities"))
flow, e, h = rig.new_flow(D0, {}); seed(h); step(flow, "modbus_prefill"); r = step(flow, "modbus_prefill", {}); print("null no device:", r.get("errors"), dict(e.options))
rig.FLOW_STATES = {"sensor.vp_gchv_r714": "65535", "sensor.vp_gchv_r404": "520"}
flow, e, h = rig.new_flow(D0, {}); step(flow, "modbus_prefill"); r = step(flow, "modbus_prefill", {"modbus_prefill_prefix": "vp"}); r2 = step(flow, "modbus_prefill", filled(r)); o = opts(e, r2)
rec("modbus_prefill.dhw_legionella_interval_days", o.get("dhw_legionella_interval_days") == 1.0, (r2.get("errors"), o))
rig.FLOW_STATES = {}; got = {}
for on in (False, True):
    flow, e, h = rig.new_flow(rig.BASE_DATA, {}); r = step(flow, "modbus_prefill", None); r = step(flow, "modbus_prefill", {"prefill_offer": on, "after_save": "close"}); e.options = opts(e, r); seed(h)
    got[on] = (e.options.get("prefill_offer"), bool(cf._prefill_offer_stored(h)), bool(prefill_offer.offered(cf._records_by_device(h))))
rec("modbus_prefill.prefill_offer", got[True][1] and got[True][2] and not got[False][1], got)
print(f"RESULT device_ok={sum(ok.values())} count"); print(f"RESULT device_missed={len(ok) - sum(ok.values())} count"); print(f"RESULT thread_factor={rig.thread_factor()}"); print(f"RESULT load1={rig.load1()}")

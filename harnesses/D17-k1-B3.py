"""Lens-2 harness for D17-k1-B3 (own metric).

Doc promise: strings.json options.step.modbus_prefill.data_description.after_save "Saving writes
through immediately; this chooses where the dialog goes next." -- a control shown to the user
promises to choose where the dialog goes after saving. The page description: "submit: the next
form suggests values ... only what you keep is saved".
User path: open Pre-fill, on form 1 type the prefix and pick After saving = Close, submit;
on the preview change nothing except what the frontend posts by itself (each field's shown
value: suggested_value else default), save.
Metrics: form1_has_after_save (control rendered where nothing is saved);
preview_after_save_shown = the value the preview form shows for after_save (what the user sees);
honoured = 1 if the save closes the dialog (create_entry) after choosing Close on form 1.
Control: choosing Close on the preview itself closes (honoured_on_preview).
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import sys, asyncio
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
from harness import FakeHass, FakeEntry, FakeState
from homeassistant.data_entry_flow import AbortFlow
from heatpump_optimizer import config_flow, const as c


def pump_states():
    raw = {404: ("0194h", "520"), 711: ("02c7h", str(0b11111110)), 712: ("02c8h", str(5 * 256 + 30)),
           713: ("02c9h", str(7 * 256))}
    st = {f"sensor.hp_gchv_r{a}_{h}": FakeState(v) for a, (h, v) in raw.items()}
    st["sensor.indoor"] = FakeState("21.0")
    return st


def shown_values(schema):
    out = {}
    for k in schema.schema:
        key = str(getattr(k, "schema", k))
        sv = (getattr(k, "description", None) or {}).get("suggested_value")
        d = k.default() if callable(getattr(k, "default", None)) else None
        v = sv if sv is not None else d
        if v is not None:
            out[key] = v
    return out


async def run(close_on_first):
    hass = FakeHass(states=pump_states())
    e = FakeEntry(data={c.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor"})
    hass.config_entries.entries.append(e)
    f = config_flow.HeatPumpOptimizerOptionsFlow(e)
    f.hass = hass
    first = await f.async_step_modbus_prefill(None)
    f1keys = [str(getattr(k, "schema", k)) for k in first["data_schema"].schema]
    post1 = {c.CONF_MODBUS_PREFILL_PREFIX: "hp"}
    if close_on_first:
        post1[c.CONF_AFTER_SAVE] = c.AFTER_SAVE_CLOSE
    prev = await f.async_step_modbus_prefill(post1)
    post2 = shown_values(prev["data_schema"])
    shown = post2.get(c.CONF_AFTER_SAVE)
    if not close_on_first:
        post2[c.CONF_AFTER_SAVE] = c.AFTER_SAVE_CLOSE
    try:
        r = await f.async_step_modbus_prefill(post2)
    except AbortFlow as ex:
        r = {"type": "abort", "reason": ex.reason}
    return int(c.CONF_AFTER_SAVE in f1keys), shown, r.get("type"), r.get("step_id")


a = asyncio.run(run(True))
print(f"RESULT form1_has_after_save={a[0]}")
print(f"RESULT preview_after_save_shown={a[1]!r} (after Close picked on form 1)")
print(f"RESULT honoured={int(a[2] == 'create_entry')} result={a[2]}/{a[3]}")
b = asyncio.run(run(False))
print(f"RESULT honoured_on_preview={int(b[2] == 'create_entry')} result={b[2]}/{b[3]} (control)")

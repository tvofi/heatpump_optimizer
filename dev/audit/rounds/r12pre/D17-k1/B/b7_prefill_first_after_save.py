"""D17-k1 B7: the Pre-fill page's first form offers "After saving", and the
choice made there is dropped: the save that follows routes by the preview
form's own default.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/B/b7_prefill_first_after_save.py [--perturb]
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, Linux sandbox.

Oracle (strings.json options.step.modbus_prefill.data_description.after_save
"Saving writes through immediately; this chooses where the dialog goes next";
docs/configuration.md "After saving ... *Close* saves and closes"): a user who
picks Close on the page and then saves sees the dialog close.
Walk, as the frontend posts it: form 1 (device empty, prefix "hp", after_save
"close"); the preview form posted untouched (its rendered defaults and
suggestions, after_save included); the result.
Metric: closes = 1 when the save returns create_entry (the dialog closes),
0 when it returns the section menu; offers_on_first = 1 when form 1 renders
an after_save field. Key: the flow result type production returns.
Null control: the prefill_offer switch posted on the same form 1 IS carried to
the save (printed as offer_carried), so the page does carry form-1 choices.
--perturb: an in-memory wrapper carries form 1's after_save into the save
(the shape of a fix): closes -> 1.
"""
import asyncio
import sys

sys.path.insert(0, "dev/audit/rounds/r12pre/D17-k1/B")
from _common import FakeEntry, FakeHass, FakeState, config_flow, const, options_flow, submit, tail  # noqa: E402

import voluptuous as vol  # noqa: E402

C = const
Flow = config_flow.HeatPumpOptimizerOptionsFlow
if "--perturb" in sys.argv:
    _orig = Flow.async_step_modbus_prefill

    async def _carry(self, user_input=None):
        if user_input is not None and self._prefill is None:
            self._first_after_save = user_input.get(C.CONF_AFTER_SAVE)
        elif user_input is not None and getattr(self, "_first_after_save", None):
            user_input = {**user_input, C.CONF_AFTER_SAVE: self._first_after_save}
        return await _orig(self, user_input)
    Flow.async_step_modbus_prefill = _carry


def untouched(schema):
    out = {}
    for marker in schema.schema:
        key = str(getattr(marker, "schema", marker))
        default = getattr(marker, "default", vol.UNDEFINED)
        if default is not vol.UNDEFINED:
            out[key] = default() if callable(default) else default
            continue
        sug = (getattr(marker, "description", None) or {}).get("suggested_value")
        if sug is not None:
            out[key] = sug
    return out


def states():
    s = {"sensor.hp_gchv_r404_0194h": FakeState("520"), "sensor.hp_dhw_tank_temperature": FakeState("48.0")}
    return s


async def main():
    entry = FakeEntry(data={C.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor"}, entry_id="d17b7")
    hass = FakeHass(states=states())
    hass.config_entries.entries.append(entry)
    flow = options_flow(entry, hass)
    first = await flow.async_step_modbus_prefill(None)
    keys = [str(getattr(k, "schema", k)) for k in first["data_schema"].schema]
    print(f"RESULT offers_on_first={int(C.CONF_AFTER_SAVE in keys)}")
    preview = await submit(flow, "modbus_prefill", {C.CONF_MODBUS_PREFILL_PREFIX: "hp", C.CONF_PREFILL_OFFER: True,
                                                    C.CONF_AFTER_SAVE: C.AFTER_SAVE_CLOSE})
    post = untouched(preview["data_schema"])
    print(f"# preview posts {post}")
    res = await submit(flow, "modbus_prefill", post)
    closed = res.get("type") == "create_entry"
    saved = dict(res.get("data") or entry.options)
    print(f"# save -> {res.get('type')}/{res.get('step_id')} stored={saved}")
    print(f"RESULT closes={int(closed)}")
    print(f"RESULT offer_carried={int(saved.get(C.CONF_PREFILL_OFFER) is True)}")


asyncio.run(main())
tail()

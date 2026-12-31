# Metric: which step the second setup screen (user_sensors) opens, over the four
#   states of the pre-fill offer: offer switched on in another entry or not, a
#   qualifying heat-pump device present or not. Oracle: README.md step 2 /
#   docs/configuration.md "Initial setup": the pre-fill page appears right after
#   the optional sensors "only when another entry has switched the pre-fill offer
#   on (off by default) and a device qualifies"; otherwise the finish menu.
#   Also: leaving the device empty on the page skips it (strings.json
#   config.step.device_prefill.data_description.prefill_device) and writes nothing.
#   Count key: the step_id the flow returns; the flow's data before/after.
# Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D17/k2/b_offer.py [--offer-default-on]
# Expected (baseline): offer_states_correct=4 of 4, empty_pick_writes=0, preview_writes=0,
#   cleared_suggestion_stored=0, edited_suggestion_stored=1.
#   --offer-default-on (DEFAULT_PREFILL_OFFER patched True) prints offer_states_correct=3.
# Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: shared CI sandbox (Linux).
# Instrumented: config_flow:HeatPumpOptimizerConfigFlow.async_step_user_sensors,
#   config_flow:_prefill_offer_stored, prefill_offer:offered.
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import sys  # noqa: E402
from unittest import mock  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b_common import (  # noqa: E402
    FakeEntry, FakeHass, config_flow, const, env_results, first_two, new_flow,
    presented, run, seed_device, step,
)

DEFAULT_ON = "--offer-default-on" in sys.argv


async def opened(offer, device):
    hass = FakeHass()
    if device:
        seed_device(hass)
    other = FakeEntry(data={}, options={const.CONF_PREFILL_OFFER: True} if offer else {},
                      entry_id="other")
    hass.config_entries.entries.append(other)
    flow = new_flow(hass)
    r = await first_two(flow)
    return r.get("step_id"), flow, r


def main():
    ctx = mock.patch.object(config_flow, "DEFAULT_PREFILL_OFFER", DEFAULT_ON)
    with ctx:
        correct = 0
        for offer in (False, True):
            for device in (False, True):
                got, _f, _r = run(opened(offer, device))
                want = "device_prefill" if (offer and device) else "finish_setup"
                print(f"# offer={offer} device={device}: opened {got} (doc {want})")
                correct += got == want
        got, flow, _ = run(opened(True, True))
        before = dict(flow._data)
        after = run(step(flow, "device_prefill", {}))
        writes = len(set(flow._data.items()) ^ set(before.items()))
        print(f"# empty pick -> {after.get('step_id')}; keys changed={writes}")
        # Preview writes nothing; a cleared suggestion is not stored; an edited one is.
        got, flow, _ = run(opened(True, True))
        before = dict(flow._data)
        preview = run(step(flow, "device_prefill", {"prefill_device": "dev_pump"}))
        preview_writes = len(set(map(repr, flow._data.items())) ^ set(map(repr, before.items())))
        kept = presented(preview)
        kept.pop(const.CONF_OUTDOOR_TEMP_ENTITY, None)
        kept[const.CONF_DHW_SETPOINT] = 54.0
        second = run(step(flow, "device_prefill", kept))
        print(f"# second submit -> {second.get('step_id')} errors={second.get('errors')}")
        cleared_stored = int(const.CONF_OUTDOOR_TEMP_ENTITY in flow._data)
        edited_stored = int(flow._data.get(const.CONF_DHW_SETPOINT) == 54.0)
        print(f"# preview writes={preview_writes}; cleared outdoor stored={cleared_stored}; edited dhw_setpoint stored={edited_stored}")
    print(f"RESULT preview_writes={preview_writes} keys")
    print(f"RESULT cleared_suggestion_stored={cleared_stored} bool")
    print(f"RESULT edited_suggestion_stored={edited_stored} bool")
    print(f"RESULT offer_states_correct={correct} of_4")
    print(f"RESULT empty_pick_writes={writes} keys")
    print(f"RESULT empty_pick_next_is_menu={int(after.get('step_id') == 'finish_setup')} bool")
    env_results()


main()

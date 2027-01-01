"""D16.M2, state `unavailable` at the supply switch: what is sent and recorded while the switch entity is unavailable.
Metric: switch-on calls sent to, and duty-ledger writes noted for, an unavailable supply switch over 4 cycles of a heating step.
Key: the delivered service calls and duty_ledger.note_write calls. Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s1/supply_gone.py
Expected: 4 calls, 4 noted. Baseline 9b111749. Machine: 4-core Linux container. Hooks heatpump_optimizer.pump_arbiter:switch_supply.
Perturbation --skip: switch_supply returns where delivers_to() refuses the state (as every other pump writer does) -> 0."""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D16/s1")
from cells import *  # noqa: F401,F403
import cells, logging
from heatpump_optimizer import duty_ledger
logging.disable(logging.CRITICAL)
c0, t0 = time.process_time(), time.thread_time()
notes = []; real = duty_ledger.note_write
duty_ledger.note_write = lambda *a, **k: (notes.append(a[1:]), real(*a, **k))[1]
if getattr(PA, "duty_ledger", None) is not duty_ledger and hasattr(PA, "note_write"):
    PA.note_write = duty_ledger.note_write
if "--skip" in sys.argv:
    sw = PA.switch_supply

    async def skip(hass, entry, config, entity_id, on, reason):
        if inputs.delivers_to(hass.states.get(entity_id)):
            await sw(hass, entry, config, entity_id, on, reason)
    PA.switch_supply = skip
for gone in (True, False):
    cells.CUR["state"] = "unavailable"; c = mk("partial"); st = c.hass.states.get("switch.hp"); notes.clear()
    if gone:
        st.state = "unavailable"; IGNORE.add("switch.hp")
    w = play(c, *(at(2, m) for m in (1, 3, 5, 6))); n = sum(e == "switch.hp" for e, _v in w); k = sum(a[1] != "mode" for a in notes)
    print(f"gone={gone}: sent {n}, noted {k} {notes[-1:]}"); IGNORE.clear()
    if gone:
        print(f"RESULT calls_to_unavailable_switch={n} count of 4 cycles\nRESULT writes_noted_while_unavailable={k} count"); st.state = "off"
        play(c, at(2, 8)); print(f"RESULT minutes_after_return_until_on={0 if st.state == 'on' else 'never'} min")
footer(c0, t0)

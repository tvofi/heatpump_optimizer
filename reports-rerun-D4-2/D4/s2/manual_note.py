"""D4-s2: what the manual-plan blueprint says and how often, against real manual-plan states.

METRIC: notifications sent whose words are false or repeated: 'Heating slots are pinned' for a plan that pins hot water only,
  a raw UTC timestamp where a local time belongs, and one more message after each reload of an unchanged plan.
COMMAND: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/manual_note.py
EXPECTED: the RESULT lines in REPORT.md, exact. BASELINE 9b111749abb5. MACHINE: cloud box B6, 4 cores.
INSTRUMENTED: manual_plan:ManualOverride.state_at, blueprints/automation/notify_on_manual_plan.yaml
PERTURBATION: --perturb makes the plan pin heating too -> false_heating_claim goes to zero.
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import rig, bp
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
from heatpump_optimizer import manual_plan as mp
NOW = datetime(2026, 1, 15, 11, 0, tzinfo=timezone.utc)
def plan(space, dhw):
    slot = lambda a: [{"start": (NOW + timedelta(hours=a)).isoformat(), "end": (NOW + timedelta(hours=a + 2)).isoformat()}]
    o = mp.ManualOverride.from_dict({"space_slots": slot(1) if space else None, "dhw_slots": slot(3) if dhw else None,
                                     "expires_at": (NOW + timedelta(hours=10)).isoformat(), "created_at": NOW.isoformat()})
    return o.state_at(NOW, "auto")
SENSOR = "sensor.heat_pump_optimizer_plan_space_heating"
auto = bp.load("notify_on_manual_plan")
def fire(old, new):
    """Home Assistant's state trigger with ``attribute``: fires when that attribute's value changed; None old state included."""
    o = old.attributes.get("manual_override") if old else None
    if old is not None and o == new.attributes.get("manual_override"): return []
    return bp.Run(NOW, {SENSOR: new.attributes}).automation(auto, NS(from_state=old, to_state=new))
S = lambda state, mo=None, live=True: NS(state=state, attributes=({"manual_override": mo} if live else {}))
dhw_only = plan("--perturb" in sys.argv, True)
idle, on, gone = S("1.0"), S("1.0", dhw_only), S("unavailable", live=False)
first = fire(idle, on); print("MESSAGE", first)
false = sum("Heating slots" in m["message"] and not dhw_only["space_slots"] for m in first)
raw = sum("T" in m["message"].split("until")[-1] and "+00:00" in m["message"] for m in first)
seq = [idle, on, gone, on, gone, on, gone, on]
again = [m for a, b in zip(seq, seq[1:]) if b is not gone for m in fire(a, b)]
steady = [m for a, b in zip([idle, on, on, on], [on, on, on]) for m in fire(a, b)]
print(f"RESULT false_heating_claim={false}/{len(first)} count")
print(f"RESULT raw_utc_timestamp={raw}/{len(first)} count")
print(f"RESULT messages_for_one_plan_over_3_reloads={len(again)} count")
print(f"RESULT messages_for_one_plan_no_reload={len(steady)} count")
rig.tail()

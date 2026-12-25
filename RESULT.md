VERDICT: INCOMPLETE (scripts run so far: see the list)
head=8ddde99af53744278ed3fa97a22652e512f0be38
base=57ec0ec716c147909e3b89b72167431607a68a48 (red scripts only)
tree=7579e60700fca9098c782e320e64cc25004cb472
branch=refs/heads/handoff/r12-fix-nzone-config-flow, detached, full history, no merge
scope: each script run whole, one at a time, PYTHONPATH=tests/hastub, homeassistant not installed

## Planned commands: rc at head, rc at base, seconds
- tests/config_flow_steps.py: head rc=0, base rc=-, 39s
- tests/entities.py: NOT RUN
- tests/features.py: NOT RUN
- tests/features_surface.py: NOT RUN
- tests/features_inputs.py: NOT RUN
- tests/guard_pins.py: NOT RUN
- tests/env_drift.py --all: NOT RUN
- tests/structure.py: NOT RUN
- tests/class_ratchet.py: NOT RUN
- tests/doc_claims.py: NOT RUN

## Red scripts at head: FAIL lines with the 3 lines after, and the last 40 lines
## Red scripts at base 57ec0ec: FAIL lines with the 3 lines after
